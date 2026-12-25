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


def handler(event, context):
    principal = owner(event)
    if not principal:
        return response(403, {"message": "IAM-authenticated principal required."})
    route = event.get("routeKey")
    if route == "POST /documents":
        return submit(event, principal)
    doc = (event.get("pathParameters") or {}).get("id", "")
    if not DOC_ID.fullmatch(doc):
        return response(404, {"message": "Document not found."})
    item = TABLE.get_item(Key={"documentId": doc}, ConsistentRead=True).get("Item")
    if not item or item["owner"] != principal:
        return response(404, {"message": "Document not found."})
    if route == "GET /documents/{id}":
        visible = ("documentId", "filename", "contentType", "sizeBytes", "status",
                   "attempt", "createdAt", "updatedAt", "completedAt",
                   "pageCount", "lineCount", "scanStatus", "failureCode", "failureStage", "retryable")
        return response(200, {k: item[k] for k in visible if k in item})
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
