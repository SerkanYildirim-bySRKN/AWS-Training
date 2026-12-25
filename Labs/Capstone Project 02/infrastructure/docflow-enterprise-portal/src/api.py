import base64
import datetime
import json
import os
import re
import uuid
from decimal import Decimal

import boto3
from botocore.config import Config

REGION = os.environ.get("AWS_REGION", "us-east-1")
TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE"])
S3 = boto3.client("s3", region_name=REGION, config=Config(signature_version="s3v4"))
SQS = boto3.client("sqs")
INPUT = os.environ["INPUT_BUCKET"]
OUTPUT = os.environ["OUTPUT_BUCKET"]
QUEUE = os.environ["QUEUE_URL"]
PORTAL_ISSUER = os.environ.get("PORTAL_ISSUER", "")
PORTAL_CLIENT_ID = os.environ.get("PORTAL_CLIENT_ID", "")
PORTAL_SCOPE = "docflow/documents"
OWNER_INDEX = "OwnerCreatedIndex"
MAX_BYTES = 10 * 1024 * 1024
MAX_ATTEMPTS = 3
URL_TTL = 300
TYPES = {"application/pdf": (".pdf",), "image/png": (".png",),
         "image/jpeg": (".jpg", ".jpeg")}
DOC_ID = re.compile(r"^[0-9a-f]{32}$")
SAFE_NAME = re.compile(r"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,119}$")


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def response(code, data):
    return {"statusCode": code, "headers": {"Content-Type": "application/json",
                                             "Cache-Control": "no-store"},
            "body": json.dumps(data, default=lambda x: int(x) if isinstance(x, Decimal) else str(x))}


VISIBLE = ("documentId", "filename", "contentType", "sizeBytes", "status",
           "attempt", "createdAt", "updatedAt", "completedAt",
           "pageCount", "lineCount", "scanStatus", "failureCode", "failureStage", "retryable")


def public_item(item):
    return {k: item[k] for k in VISIBLE if k in item}


def portal_owner(event):
    # API Gateway JWT authorizer validates the signature, expiration and audience.
    # Also require the expected access-token claims, not an ID token or an IAM identity.
    claims = event.get("requestContext", {}).get("authorizer", {}).get("jwt", {}).get("claims", {})
    subject = claims.get("sub", "")
    if (not PORTAL_ISSUER or not PORTAL_CLIENT_ID or claims.get("iss") != PORTAL_ISSUER
            or claims.get("client_id") != PORTAL_CLIENT_ID or claims.get("token_use") != "access"
            or PORTAL_SCOPE not in str(claims.get("scope", "")).split()
            or not isinstance(subject, str)
            or not re.fullmatch(r"[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}", subject)):
        return None
    return "cognito:" + PORTAL_ISSUER + ":" + subject


def owner(event):
    # Use stable IAM principal ID (not temporary assumed-role session name).
    iam = event.get("requestContext", {}).get("authorizer", {}).get("iam", {})
    account = iam.get("accountId")
    uid = iam.get("userId") or iam.get("callerId")
    arn = iam.get("userArn")
    if account and uid:
        return account + ":" + uid.split(":", 1)[0]
    if arn:
        return arn.rsplit("/", 1)[0] if ":assumed-role/" in arn else arn
    return None


def submit(event, principal):
    try:
        raw = event.get("body") or "{}"
        if event.get("isBase64Encoded"):
            raw = base64.b64decode(raw).decode("utf-8")
        body = json.loads(raw)
        name, mime, size = body["filename"], body["contentType"], body["sizeBytes"]
        if (not isinstance(name, str) or not SAFE_NAME.fullmatch(name)
                or mime not in TYPES or not name.lower().endswith(TYPES[mime])
                or type(size) is not int or not 1 <= size <= MAX_BYTES):
            raise ValueError()
    except (KeyError, TypeError, ValueError, UnicodeError):
        return response(400, {"message": "Provide filename, matching PDF/PNG/JPEG contentType, and integer sizeBytes (1 to 10485760)."})
    doc = uuid.uuid4().hex
    key = "incoming/" + doc + "/" + name
    upload = S3.generate_presigned_post(
        Bucket=INPUT, Key=key,
        Fields={"Content-Type": mime},
        Conditions=[{"Content-Type": mime}, ["content-length-range", 1, MAX_BYTES]],
        ExpiresIn=URL_TTL)
    stamp = now()
    TABLE.put_item(Item={"documentId": doc, "owner": principal, "filename": name,
                         "contentType": mime, "sizeBytes": size, "uploadKey": key,
                         "status": "PENDING_UPLOAD", "attempt": 0,
                         "createdAt": stamp, "updatedAt": stamp},
                   ConditionExpression="attribute_not_exists(documentId)")
    return response(201, {"documentId": doc, "status": "PENDING_UPLOAD",
                          "upload": {**upload, "expiresIn": URL_TTL}})


def list_documents(event, principal):
    # An owner-partition query (no table scan); never accept an owner from the browser.
    query = dict(IndexName=OWNER_INDEX, KeyConditionExpression="#owner=:owner",
                 ExpressionAttributeNames={"#owner":"owner"},
                 ExpressionAttributeValues={":owner":principal},
                 ScanIndexForward=False, Limit=50)
    token = (event.get("queryStringParameters") or {}).get("cursor")
    if token:
        try:
            if not isinstance(token, str) or len(token) > 2048:
                raise ValueError()
            key = json.loads(base64.urlsafe_b64decode(token + "=" * (-len(token) % 4)))
            if (set(key) != {"documentId", "owner", "createdAt"} or key["owner"] != principal
                    or not isinstance(key["documentId"], str) or not DOC_ID.fullmatch(key["documentId"])
                    or not isinstance(key["createdAt"], str) or len(key["createdAt"]) > 60):
                raise ValueError()
            query["ExclusiveStartKey"] = key
        except (ValueError, TypeError, KeyError, UnicodeError):
            return response(400, {"message": "Invalid document cursor."})
    result = TABLE.query(**query)
    # Defense in depth against accidental data exposure from an unexpected index result.
    items = [public_item(i) for i in result.get("Items", []) if i.get("owner") == principal]
    data = {"documents": items}
    if result.get("LastEvaluatedKey"):
        data["nextCursor"] = base64.urlsafe_b64encode(json.dumps(
            result["LastEvaluatedKey"], separators=(",", ":")).encode()).decode().rstrip("=")
    return response(200, data)


def handler(event, context):
    route = event.get("routeKey", "")
    portal = " /portal/" in route
    principal = portal_owner(event) if portal else owner(event)
    if not principal:
        return response(403, {"message": "Authenticated principal required."})
    if portal:
        route = route.replace(" /portal/", " /", 1)
        if route == "GET /documents":
            return list_documents(event, principal)
    if route == "POST /documents":
        return submit(event, principal)
    doc = (event.get("pathParameters") or {}).get("id", "")
    if not DOC_ID.fullmatch(doc):
        return response(404, {"message": "Document not found."})
    item = TABLE.get_item(Key={"documentId": doc}, ConsistentRead=True).get("Item")
    if not item or item["owner"] != principal:
        return response(404, {"message": "Document not found."})
    if route == "GET /documents/{id}":
        return response(200, public_item(item))
    if portal and route == "GET /documents/{id}/source":
        if item["status"] != "COMPLETED" or item.get("scanStatus") != "NO_THREATS_FOUND" or not item.get("versionId"):
            return response(409, {"message": "Original file is not approved for download."})
        # Return an attachment, not an executable browser preview. The S3 policy also
        # requires a clean tag on this exact immutable version at read time.
        url = S3.generate_presigned_url("get_object", Params={
            "Bucket": INPUT, "Key": item["uploadKey"], "VersionId": item["versionId"],
            "ResponseContentType":"application/octet-stream",
            "ResponseContentDisposition": 'attachment; filename="' + item["filename"] + '"'
        }, ExpiresIn=URL_TTL)
        return response(200, {"documentId": doc, "downloadUrl":url, "expiresIn":URL_TTL})
    if route == "GET /documents/{id}/results":
        if item["status"] != "COMPLETED":
            return response(409, {"message": "Results are not ready.", "status": item["status"]})
        url = S3.generate_presigned_url("get_object",
                 Params={"Bucket": OUTPUT, "Key": item["resultKey"],
                         "ResponseContentType": "application/json"}, ExpiresIn=URL_TTL)
        return response(200, {"documentId": doc, "downloadUrl": url, "expiresIn": URL_TTL})
    if route == "POST /documents/{id}/retry":
        attempt = int(item["attempt"])
        if (item["status"] != "FAILED" or not item.get("retryable")
                or not item.get("versionId") or attempt >= MAX_ATTEMPTS):
            return response(409, {"message": "This document is not eligible for retry.",
                                  "status": item["status"]})
        SQS.send_message(QueueUrl=QUEUE, MessageBody=json.dumps({
            "kind": "retry", "documentId": doc, "versionId": item["versionId"],
            "attempt": attempt + 1}))
        return response(202, {"documentId": doc, "retryRequested": True,
                              "nextAttempt": attempt + 1})
    return response(404, {"message": "Route not found."})
