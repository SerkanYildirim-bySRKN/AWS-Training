import datetime
import json
import os
import re
from urllib.parse import unquote_plus

import boto3
from botocore.exceptions import ClientError

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE"])
SFN = boto3.client("stepfunctions")
MACHINE = os.environ["STATE_MACHINE_ARN"]
INPUT = os.environ["INPUT_BUCKET"]
MAX_ATTEMPTS = 3
DOC_ID = re.compile(r"^[0-9a-f]{32}$")


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def read(doc):
    return TABLE.get_item(Key={"documentId": doc}, ConsistentRead=True).get("Item")


def dispatch(doc, version, attempt, source_key=None):
    if not DOC_ID.fullmatch(doc) or not isinstance(version, str) or version in ("", "null"):
        raise ValueError("Invalid document identity or missing S3 version")
    item = read(doc)
    if not item or (source_key is not None and source_key != item["uploadKey"]):
        print(json.dumps({"event": "ignored_unregistered_document", "documentId": doc}))
        return
    if attempt == 1 and item["status"] == "PENDING_UPLOAD":
        try:
            TABLE.update_item(Key={"documentId": doc},
                UpdateExpression="SET #s=:q, versionId=:v, attempt=:a, updatedAt=:t",
                ConditionExpression="#s=:p AND attempt=:zero",
                ExpressionAttributeNames={"#s":"status"},
                ExpressionAttributeValues={":q":"QUEUED",":v":version,":a":1,
                                           ":t":now(),":p":"PENDING_UPLOAD",":zero":0})
            print(json.dumps({"event":"document_queued","documentId":doc,"attempt":1}))
        except ClientError as e:
            if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
    elif 2 <= attempt <= MAX_ATTEMPTS and item["status"] == "FAILED":
        try:
            TABLE.update_item(Key={"documentId": doc},
                UpdateExpression=("SET #s=:q, attempt=:a, updatedAt=:t "
                                  "REMOVE jobId, failureCode, failureStage, retryable, failureNotified"),
                ConditionExpression="#s=:f AND attempt=:prev AND versionId=:v AND retryable=:yes",
                ExpressionAttributeNames={"#s":"status"},
                ExpressionAttributeValues={":q":"QUEUED",":a":attempt,":t":now(),
                                           ":f":"FAILED",":prev":attempt-1,":v":version,":yes":True})
            print(json.dumps({"event":"document_queued","documentId":doc,"attempt":attempt}))
        except ClientError as e:
            if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
    item = read(doc)
    if (not item or item["status"] != "QUEUED" or int(item["attempt"]) != attempt
            or item.get("versionId") != version):
        print(json.dumps({"event":"duplicate_or_stale", "documentId":doc, "attempt":attempt}))
        return
    # Standard workflows: deterministic name + identical JSON makes dispatch idempotent.
    payload = json.dumps({"documentId": doc, "versionId": version, "attempt": attempt},
                         separators=(",", ":"), sort_keys=True)
    try:
        SFN.start_execution(stateMachineArn=MACHINE, name=f"{doc}-a{attempt}", input=payload)
    except ClientError as e:
        if e.response["Error"]["Code"] != "ExecutionAlreadyExists":
            raise
    print(json.dumps({"event":"workflow_dispatched", "documentId":doc, "attempt":attempt}))


def handler(event, context):
    # Controlled fault injection for the queue/DLQ test; default is disabled.
    if os.environ.get("INJECT_DISPATCH_FAILURE") == "true":
        raise RuntimeError("Controlled dispatcher failure")
    for message in event["Records"]:
        body = json.loads(message["body"])
        if body.get("Event") == "s3:TestEvent":
            continue
        if body.get("kind") == "retry":
            dispatch(body["documentId"], body["versionId"], int(body["attempt"]))
            continue
        records = body.get("Records")
        if not records:
            raise ValueError("Unrecognized queue message")
        for record in records:
            s3 = record["s3"]
            if s3["bucket"]["name"] != INPUT:
                raise ValueError("Unexpected source bucket")
            obj = s3["object"]
            key = unquote_plus(obj["key"])
            parts = key.split("/", 2)
            if len(parts) != 3 or parts[0] != "incoming":
                raise ValueError("Unexpected input key")
            dispatch(parts[1], obj["versionId"], 1, key)
    return {"ok": True}
