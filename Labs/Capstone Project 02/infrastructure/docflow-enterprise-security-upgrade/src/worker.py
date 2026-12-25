import datetime
import json
import os

import boto3
from botocore.exceptions import ClientError

TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE"])
S3 = boto3.client("s3")
TEXTRACT = boto3.client("textract")
SNS = boto3.client("sns")
INPUT = os.environ["INPUT_BUCKET"]
OUTPUT = os.environ["OUTPUT_BUCKET"]
ALERTS = os.environ["ALERTS_TOPIC"]
MAX_BYTES = 10 * 1024 * 1024
MAX_LINES = 25000
RETRY_CODES = {"ThrottlingException", "ProvisionedThroughputExceededException",
               "LimitExceededException", "InternalServerError", "InternalServerErrorException",
               "ServiceUnavailable", "ServiceUnavailableException",
               "RequestLimitExceeded", "TooManyRequestsException"}
PERMANENT_TEXTRACT = {"BadDocumentException", "UnsupportedDocumentException",
                      "DocumentTooLargeException", "InvalidParameterException"}
PERMANENT_FAILURE = {"ValidationFailure", "PermanentTextractError", "ResultLimitExceeded",
                     "MalwareDetected", "MalwareScanUnsupported"}
SCAN_TAG = "GuardDutyMalwareScanStatus"
SCAN_RESULTS = {"NO_THREATS_FOUND", "THREATS_FOUND", "UNSUPPORTED", "ACCESS_DENIED", "FAILED"}


class ValidationFailure(Exception):
    pass


class MalwareScanNotClean(Exception):
    pass


class PermanentTextractError(Exception):
    pass


class RetryableError(Exception):
    pass


class InjectedFailure(Exception):
    pass


class ResultLimitExceeded(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def read(doc):
    return TABLE.get_item(Key={"documentId": doc}, ConsistentRead=True).get("Item")


def current(data):
    item = read(data["documentId"])
    if (not item or int(item["attempt"]) != int(data["attempt"])
            or item.get("versionId") != data["versionId"]):
        raise RuntimeError("Stale or unknown workflow attempt")
    return item


def processing_update(data, expression, values):
    TABLE.update_item(Key={"documentId":data["documentId"]},
        UpdateExpression=expression,
        ConditionExpression="attempt=:a AND versionId=:v AND #s=:processing",
        ExpressionAttributeNames={"#s":"status"},
        ExpressionAttributeValues={**values, ":a":int(data["attempt"]),
                                  ":v":data["versionId"], ":processing":"PROCESSING"})


def read_scan_status(item):
    # Query the immutable uploaded version, never the latest object at this key.
    tags = S3.get_object_tagging(Bucket=INPUT, Key=item["uploadKey"],
                                 VersionId=item["versionId"])["TagSet"]
    for tag in tags:
        if tag["Key"] == SCAN_TAG:
            return tag["Value"] if tag["Value"] in SCAN_RESULTS else "UNRECOGNIZED"
    return "PENDING"


def check_scan(data):
    item = current(data)
    if item["status"] != "QUEUED":
        raise RuntimeError("Document is no longer awaiting its scan")
    scan = read_scan_status(item)
    if item.get("scanStatus") != scan:
        TABLE.update_item(Key={"documentId": data["documentId"]},
            UpdateExpression="SET scanStatus=:scan, updatedAt=:t",
            ConditionExpression="attempt=:a AND versionId=:v AND #s=:q",
            ExpressionAttributeNames={"#s":"status"},
            ExpressionAttributeValues={":scan":scan,":t":now(),":a":int(data["attempt"]),
                                       ":v":data["versionId"],":q":"QUEUED"})
        print(json.dumps({"event":"malware_scan_status", "documentId":data["documentId"],
                          "attempt":data["attempt"], "scanStatus":scan}))
    return {**data, "scanStatus":scan, "scanPollCount":int(data.get("scanPollCount",0))+1}


def validate(item):
    obj = {"Bucket":INPUT, "Key":item["uploadKey"], "VersionId":item["versionId"]}
    head = S3.head_object(**obj)
    length = head["ContentLength"]
    if not 1 <= length <= MAX_BYTES or length != int(item["sizeBytes"]):
        raise ValidationFailure("Document byte length is outside the declared limit")
    mime = item["contentType"]
    if head.get("ContentType") != mime:
        raise ValidationFailure("Uploaded Content-Type does not match the submission")
    stream = S3.get_object(**obj, Range="bytes=0-15")["Body"]
    try:
        header = stream.read()
    finally:
        stream.close()
    matching = ((mime == "application/pdf" and header.startswith(b"%PDF-")) or
                (mime == "image/png" and header.startswith(b"\x89PNG\r\n\x1a\n")) or
                (mime == "image/jpeg" and header.startswith(b"\xff\xd8\xff")))
    if not matching:
        raise ValidationFailure("File signature does not match the declared document type")


def start(data):
    item = current(data)
    if item["status"] not in ("QUEUED", "PROCESSING"):
        raise RuntimeError("Document is no longer queued or processing")
    # Defense in depth: recheck the actual S3 tag before any document read or Textract call.
    if read_scan_status(item) != "NO_THREATS_FOUND":
        raise MalwareScanNotClean("Document has no clean scan result")
    TABLE.update_item(Key={"documentId":data["documentId"]},
        UpdateExpression="SET #s=:processing, updatedAt=:t",
        ConditionExpression="attempt=:a AND versionId=:v AND #s IN (:queued,:processing)",
        ExpressionAttributeNames={"#s":"status"},
        ExpressionAttributeValues={":a":int(data["attempt"]),":v":data["versionId"],
                                   ":queued":"QUEUED",":processing":"PROCESSING",":t":now()})
    print(json.dumps({"event":"document_processing","documentId":data["documentId"],"attempt":data["attempt"]}))
    if item.get("jobId"):
        job = item["jobId"]
    else:
        validate(item)
        if os.environ.get("INJECT_WORKFLOW_FAILURE") == "true":
            raise InjectedFailure("Controlled workflow failure after validation")
        token = f'{data["documentId"]}-a{data["attempt"]}'
        try:
            job = TEXTRACT.start_document_text_detection(
                DocumentLocation={"S3Object":{"Bucket":INPUT, "Name":item["uploadKey"],
                                               "Version":data["versionId"]}},
                ClientRequestToken=token)["JobId"]
        except ClientError as e:
            code = e.response["Error"]["Code"]
            if code in PERMANENT_TEXTRACT:
                raise PermanentTextractError(code) from None
            raise
        processing_update(data, "SET jobId=:j, updatedAt=:t", {":j":job,":t":now()})
    print(json.dumps({"event":"textract_started", "documentId":data["documentId"],
                      "attempt":data["attempt"]}))
    return {**data, "jobId":job, "pollCount":0}


def poll(data):
    result = TEXTRACT.get_document_text_detection(JobId=data["jobId"], MaxResults=1)
    return {**data, "textractStatus":result["JobStatus"],
            "pollCount":int(data["pollCount"])+1}


def finish(data, context):
    item = current(data)
    if item["status"] == "COMPLETED":
        return {"documentId":data["documentId"], "status":"COMPLETED", "attempt":data["attempt"]}
    if item["status"] != "PROCESSING":
        raise RuntimeError("Document is no longer processing")
    lines = []
    token = None
    page_count = 0
    while True:
        if context.get_remaining_time_in_millis() < 5000:
            raise RetryableError("Result retrieval exceeded the invocation time budget")
        request = {"JobId":data["jobId"], "MaxResults":1000}
        if token:
            request["NextToken"] = token
        result = TEXTRACT.get_document_text_detection(**request)
        if result["JobStatus"] != "SUCCEEDED":
            raise RetryableError("Textract result is not complete")
        page_count = max(page_count, int(result.get("DocumentMetadata", {}).get("Pages", 0)))
        for block in result.get("Blocks", []):
            if block.get("BlockType") == "LINE":
                lines.append({"page":int(block.get("Page", 1)), "text":block["Text"],
                              "confidence":round(float(block.get("Confidence", 0)), 2)})
                if len(lines) > MAX_LINES:
                    raise ResultLimitExceeded("Line limit for portfolio deployment exceeded")
        token = result.get("NextToken")
        if not token:
            break
    key = f'results/{data["documentId"]}/attempt-{data["attempt"]}.json'
    output = {"documentId":data["documentId"], "attempt":int(data["attempt"]),
              "pageCount":page_count, "lineCount":len(lines), "lines":lines,
              "text":"\n".join(line["text"] for line in lines)}
    S3.put_object(Bucket=OUTPUT, Key=key, Body=json.dumps(output, ensure_ascii=False).encode(),
                  ContentType="application/json")
    processing_update(data, ("SET #s=:done, resultKey=:k, pageCount=:p, lineCount=:l, "
                             "completedAt=:t, updatedAt=:t"),
                      {":done":"COMPLETED",":k":key,":p":page_count,":l":len(lines),":t":now()})
    print(json.dumps({"event":"document_completed", "documentId":data["documentId"],
                      "pages":page_count, "lines":len(lines)}))
    return {"documentId":data["documentId"], "status":"COMPLETED", "attempt":data["attempt"],
            "pageCount":page_count, "lineCount":len(lines)}


def fail(data, failure, stage):
    doc, attempt = data["documentId"], int(data["attempt"])
    code = str(failure.get("Error", "WorkflowError"))[:120]
    item = read(doc)
    if not item or int(item["attempt"]) != attempt or item.get("versionId") != data["versionId"]:
        return {"ignored":True}
    if item["status"] in ("QUEUED", "PROCESSING"):
        try:
            TABLE.update_item(Key={"documentId":doc},
                UpdateExpression=("SET #s=:f, failureCode=:c, failureStage=:g, "
                                  "retryable=:r, updatedAt=:t, failureNotified=:n"),
                ConditionExpression="attempt=:a AND versionId=:v AND #s IN (:q,:p)",
                ExpressionAttributeNames={"#s":"status"},
                ExpressionAttributeValues={":f":"FAILED",":c":code,":g":stage,
                    ":r":code not in PERMANENT_FAILURE,":t":now(),":n":False,":a":attempt,
                    ":v":data["versionId"],":q":"QUEUED",":p":"PROCESSING"})
        except ClientError as e:
            if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
                raise
    item = read(doc)
    if (not item or int(item["attempt"]) != attempt or item["status"] != "FAILED"
            or item.get("failureNotified")):
        return {"ignored":True}
    # At-least-once failure notification: no document text or presigned URLs.
    notice = {"event":"document_failed","documentId":doc,"attempt":attempt,
              "failureCode":item["failureCode"],"stage":item["failureStage"],
              "retryable":item["retryable"]}
    if item.get("scanStatus"):
        notice["scanStatus"] = item["scanStatus"]
    subject = ("DocFlow security alert: malware detected" if item["failureCode"] == "MalwareDetected"
               else "DocFlow document processing failure")
    SNS.publish(TopicArn=ALERTS, Subject=subject, Message=json.dumps(notice))
    try:
        TABLE.update_item(Key={"documentId":doc},
            UpdateExpression="SET failureNotified=:yes",
            ConditionExpression="attempt=:a AND #s=:f",
            ExpressionAttributeNames={"#s":"status"},
            ExpressionAttributeValues={":yes":True,":a":attempt,":f":"FAILED"})
    except ClientError as e:
        if e.response["Error"]["Code"] != "ConditionalCheckFailedException":
            raise
    print(json.dumps(notice))
    return {"documentId":doc,"status":"FAILED","attempt":attempt}


def handler(event, context):
    try:
        # EventBridge terminal-state backstop for abort/timeout or failed failure handling.
        if event.get("source") == "aws.states":
            detail = event["detail"]
            if not detail.get("input"):
                SNS.publish(TopicArn=ALERTS, Subject="DocFlow execution terminal error",
                            Message=json.dumps({"status":detail.get("status"),
                                                "executionArn":detail.get("executionArn")}))
                return {"inputUnavailable":True}
            return fail(json.loads(detail["input"]),
                        {"Error":"Execution" + detail["status"]}, "WORKFLOW_TERMINAL")
        action, data = event["action"], event["document"]
        if action == "scan":
            return check_scan(data)
        if action == "start":
            return start(data)
        if action == "poll":
            return poll(data)
        if action == "finish":
            return finish(data, context)
        if action == "fail":
            return fail(data, event["failure"], event["stage"])
        raise ValueError("Unknown workflow action")
    except ClientError as e:
        if e.response["Error"]["Code"] in RETRY_CODES:
            raise RetryableError(e.response["Error"]["Code"]) from None
        raise
