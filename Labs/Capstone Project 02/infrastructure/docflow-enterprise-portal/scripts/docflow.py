#!/usr/bin/env python3
"""CloudShell/CLI test client. Uses the current AWS credential provider; prints no signed URLs or keys."""
import argparse
import json
import sys
import time
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import boto3
from botocore.auth import SigV4Auth
from botocore.awsrequest import AWSRequest

REGION = "us-east-1"


def output(data):
    print(json.dumps(data, indent=2, default=str), flush=True)


def stack_outputs(session, stack):
    cfn = session.client("cloudformation", region_name=REGION)
    data = cfn.describe_stacks(StackName=stack)["Stacks"][0]
    return {x["OutputKey"]: x["OutputValue"] for x in data["Outputs"]}


def request(session, method, url, body=None, signed=True):
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json"} if data is not None else {}
    if signed:
        credentials = session.get_credentials()
        if credentials is None:
            raise RuntimeError("No AWS credentials available through the current AWS CLI/CloudShell session.")
        prepared = AWSRequest(method=method, url=url, data=data, headers=headers)
        SigV4Auth(credentials.get_frozen_credentials(), "execute-api", REGION).add_auth(prepared)
        headers = dict(prepared.headers.items())
    try:
        with urlopen(Request(url, data=data, headers=headers, method=method), timeout=30) as resp:
            raw = resp.read()
            return resp.status, json.loads(raw) if raw else {}
    except HTTPError as exc:
        try:
            return exc.code, json.loads(exc.read())
        except (ValueError, UnicodeError):
            return exc.code, {"message":"Request failed."}


def check(status, data, expected):
    if status not in expected:
        # Do not disclose presigned authorization or query strings.
        output({"httpStatus": status, "message": data.get("message", "Unexpected response.")})
        raise SystemExit(1)
    return data


def upload(post, file, mime):
    boundary = "docflow-" + uuid.uuid4().hex
    chunks = []
    for key, value in post["fields"].items():
        chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
    chunks.append(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{file.name}"\r\nContent-Type: {mime}\r\n\r\n'.encode())
    chunks.extend([file.read_bytes(), f"\r\n--{boundary}--\r\n".encode()])
    body = b"".join(chunks)
    req = Request(post["url"], data=body, method="POST",
                  headers={"Content-Type":f"multipart/form-data; boundary={boundary}"})
    try:
        with urlopen(req, timeout=45) as resp:
            return resp.status
    except HTTPError as exc:
        # The response might include signed form fields; print only status.
        raise SystemExit(f"S3 upload failed: HTTP {exc.code}") from None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stack", default="docflow-enterprise")
    args = parser.add_subparsers(dest="command", required=True)
    submit = args.add_parser("submit")
    submit.add_argument("file", type=Path)
    status = args.add_parser("status")
    status.add_argument("id")
    wait = args.add_parser("wait")
    wait.add_argument("id")
    wait.add_argument("--timeout", type=int, default=900)
    wait.add_argument("--attempt", type=int, default=1, help="Wait for this attempt or later.")
    result = args.add_parser("result")
    result.add_argument("id")
    result.add_argument("--output", type=Path)
    retry = args.add_parser("retry")
    retry.add_argument("id")
    args.add_parser("unsigned")
    opts = parser.parse_args()
    session = boto3.Session(region_name=REGION)
    base = stack_outputs(session, opts.stack)["ApiEndpoint"].rstrip("/")
    if opts.command == "unsigned":
        code, data = request(session, "POST", base+"/documents", {}, signed=False)
        output({"httpStatus":code, "unsignedRejected":code in (401,403)})
        if code not in (401,403):
            raise SystemExit(1)
    elif opts.command == "submit":
        file = opts.file
        mime = {".pdf":"application/pdf",".png":"image/png",".jpg":"image/jpeg",
                ".jpeg":"image/jpeg"}.get(file.suffix.lower())
        if not mime or not file.is_file():
            raise SystemExit("Select a PDF, PNG, or JPEG file.")
        body = {"filename":file.name, "contentType":mime, "sizeBytes":file.stat().st_size}
        code, data = request(session, "POST", base+"/documents", body)
        check(code, data, {201})
        print(json.dumps({"documentId":data["documentId"],"status":data["status"],
                          "uploadExpiresIn":data["upload"]["expiresIn"]}), flush=True)
        upload_code = upload(data["upload"], file, mime)
        output({"documentId":data["documentId"],"uploadHTTPStatus":upload_code})
    elif opts.command == "status":
        code, data = request(session, "GET", base+"/documents/"+opts.id)
        output(check(code, data, {200}))
    elif opts.command == "wait":
        deadline = time.monotonic()+opts.timeout
        previous = None
        while time.monotonic() < deadline:
            code, data = request(session, "GET", base+"/documents/"+opts.id)
            check(code, data, {200})
            snapshot = (data["status"], data["attempt"], data.get("scanStatus"))
            if snapshot != previous:
                output(data)
                previous = snapshot
            if data["status"] in ("COMPLETED","FAILED") and int(data["attempt"]) >= opts.attempt:
                return
            time.sleep(3)
        raise SystemExit("Wait timed out. Check status, SQS and Step Functions before retrying.")
    elif opts.command == "result":
        code, data = request(session, "GET", base+"/documents/"+opts.id+"/results")
        check(code, data, {200})
        with urlopen(data["downloadUrl"], timeout=30) as resp:
            result_data = json.loads(resp.read())
        if opts.output:
            opts.output.parent.mkdir(parents=True, exist_ok=True)
            opts.output.write_text(json.dumps(result_data, indent=2, ensure_ascii=False)+"\n")
        output(result_data)
    elif opts.command == "retry":
        code, data = request(session, "POST", base+"/documents/"+opts.id+"/retry", {})
        output(check(code, data, {202}))


if __name__ == "__main__":
    main()
