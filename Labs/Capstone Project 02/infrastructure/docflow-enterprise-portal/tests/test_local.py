"""Local contract tests; no AWS credentials or network required."""
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import types
import unittest
from unittest.mock import MagicMock, patch

ROOT = Path(__file__).resolve().parents[1]
DOC = "a"*32
EVENT = {"requestContext":{"authorizer":{"iam":{
          "accountId":"000000000000","userId":"ROLEID:session-a"}}}}
OWNER = "000000000000:ROLEID"


class FakeClientError(Exception):
    def __init__(self, code="ConditionalCheckFailedException"):
        self.response = {"Error":{"Code":code}}


def load_module(name):
    fake = types.ModuleType("boto3")
    fake.client = MagicMock(side_effect=lambda *a, **kw: MagicMock())
    fake.resource = MagicMock()
    config = types.ModuleType("botocore.config")
    config.Config = MagicMock()
    exceptions = types.ModuleType("botocore.exceptions")
    exceptions.ClientError = FakeClientError
    botocore = types.ModuleType("botocore")
    env = {"TABLE":"documents","INPUT_BUCKET":"input","OUTPUT_BUCKET":"output",
           "QUEUE_URL":"queue","STATE_MACHINE_ARN":"machine","ALERTS_TOPIC":"topic",
           "INJECT_DISPATCH_FAILURE":"false","INJECT_WORKFLOW_FAILURE":"false"}
    spec = importlib.util.spec_from_file_location(name, ROOT/"src"/(name+".py"))
    module = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"boto3":fake,"botocore":botocore,
            "botocore.config":config,"botocore.exceptions":exceptions}), patch.dict(os.environ, env):
        spec.loader.exec_module(module)
    return module


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.api = load_module("api")

    def test_unauthenticated(self):
        self.assertEqual(self.api.handler({},None)["statusCode"],403)

    def test_submit_rejects_over_limit_and_mismatched_type(self):
        for body in ({"filename":"test.pdf","contentType":"application/pdf","sizeBytes":10485761},
                     {"filename":"test.png","contentType":"application/pdf","sizeBytes":100}):
            event = {**EVENT,"routeKey":"POST /documents","body":json.dumps(body)}
            self.assertEqual(self.api.handler(event,None)["statusCode"],400)
        self.api.TABLE.put_item.assert_not_called()

    def test_create_returns_id_and_presigned_policy(self):
        self.api.S3.generate_presigned_post.return_value = {"url":"https://example.invalid","fields":{}}
        data = {"filename":"sample.pdf","contentType":"application/pdf","sizeBytes":123}
        response = self.api.handler({**EVENT,"routeKey":"POST /documents","body":json.dumps(data)},None)
        self.assertEqual(response["statusCode"],201)
        body = json.loads(response["body"])
        self.assertEqual(body["status"],"PENDING_UPLOAD")
        item = self.api.TABLE.put_item.call_args.kwargs["Item"]
        self.assertEqual(item["owner"],OWNER)
        self.assertIn(body["documentId"],item["uploadKey"])
        self.assertIn(["content-length-range",1,10485760],
                      self.api.S3.generate_presigned_post.call_args.kwargs["Conditions"])

    def test_retrieval_ownership(self):
        self.api.TABLE.get_item.return_value = {"Item":{"owner":"other","status":"COMPLETED"}}
        event = {**EVENT,"routeKey":"GET /documents/{id}/results","pathParameters":{"id":DOC}}
        self.assertEqual(self.api.handler(event,None)["statusCode"],404)
        self.api.S3.generate_presigned_url.assert_not_called()

    def test_failure_retry_eligibility(self):
        self.api.TABLE.get_item.return_value = {"Item":{"owner":OWNER,"status":"FAILED",
            "retryable":False,"attempt":1,"versionId":"version"}}
        event = {**EVENT,"routeKey":"POST /documents/{id}/retry","pathParameters":{"id":DOC}}
        self.assertEqual(self.api.handler(event,None)["statusCode"],409)
        self.api.TABLE.get_item.return_value["Item"]["retryable"] = True
        self.assertEqual(self.api.handler(event,None)["statusCode"],202)
        msg = json.loads(self.api.SQS.send_message.call_args.kwargs["MessageBody"])
        self.assertEqual(msg["attempt"],2)


class PortalApiTests(unittest.TestCase):
    def setUp(self):
        self.api = load_module("api")
        self.api.PORTAL_ISSUER = "https://cognito-idp.us-east-1.amazonaws.com/us-east-1_example"
        self.api.PORTAL_CLIENT_ID = "exampleclientid"
        self.sub = "12345678-1234-4321-1234-1234567890ab"
        self.claims = {"iss": self.api.PORTAL_ISSUER, "client_id":self.api.PORTAL_CLIENT_ID,
                       "sub":self.sub,"scope":"openid docflow/documents","token_use":"access"}
        self.principal = "cognito:"+self.api.PORTAL_ISSUER+":"+self.sub

    def event(self, route, **kwargs):
        return {"requestContext":{"authorizer":{"jwt":{"claims":self.claims.copy()}}},
                "routeKey":route, **kwargs}

    def test_portal_rejects_id_token_wrong_client_or_scope(self):
        for change in ({"token_use":"id"},{"client_id":"other"},{"scope":"openid"},{"iss":"other"},{"sub":"bad"}):
            event = self.event("GET /portal/documents")
            event["requestContext"]["authorizer"]["jwt"]["claims"].update(change)
            self.assertEqual(self.api.handler(event,None)["statusCode"],403)
        self.api.TABLE.query.assert_not_called()

    def test_portal_rejects_iam_identity_and_iam_routes_reject_jwt(self):
        self.assertEqual(self.api.handler({**EVENT,"routeKey":"GET /portal/documents"},None)["statusCode"],403)
        self.assertEqual(self.api.handler(self.event("GET /documents/{id}",pathParameters={"id":DOC}),None)["statusCode"],403)

    def test_portal_list_is_owner_query_and_hides_internal_fields(self):
        owned = {"owner":self.principal,"documentId":DOC,"filename":"invoice.pdf","createdAt":"2026-12-25","uploadKey":"private","jobId":"secret","status":"COMPLETED"}
        other = {"owner":"not_me","documentId":"b"*32,"filename":"other.pdf"}
        self.api.TABLE.query.return_value={"Items":[owned,other]}
        r=self.api.handler(self.event("GET /portal/documents"),None)
        data=json.loads(r["body"])
        self.assertEqual(r["statusCode"],200)
        self.assertEqual(len(data["documents"]),1)
        self.assertNotIn("owner",data["documents"][0])
        self.assertNotIn("uploadKey",data["documents"][0])
        args=self.api.TABLE.query.call_args.kwargs
        self.assertEqual(args["IndexName"],"OwnerCreatedIndex")
        self.assertEqual(args["ExpressionAttributeValues"][":owner"],self.principal)

    def test_portal_cursor_rejects_cross_owner(self):
        import base64
        token=base64.urlsafe_b64encode(json.dumps({"owner":"different","documentId":DOC,"createdAt":"date"}).encode()).decode()
        r=self.api.handler(self.event("GET /portal/documents",queryStringParameters={"cursor":token}),None)
        self.assertEqual(r["statusCode"],400)
        self.api.TABLE.query.assert_not_called()

    def test_portal_cursor_roundtrip_and_limit(self):
        key={"owner":self.principal,"documentId":DOC,"createdAt":"2026-12-25"}
        self.api.TABLE.query.return_value={"Items":[],"LastEvaluatedKey":key}
        r=self.api.handler(self.event("GET /portal/documents"),None)
        cursor=json.loads(r["body"])["nextCursor"]
        result=self.api.handler(self.event("GET /portal/documents",queryStringParameters={"cursor":cursor}),None)
        self.assertEqual(result["statusCode"],200)
        self.assertEqual(self.api.TABLE.query.call_args.kwargs["ExclusiveStartKey"],key)
        self.assertEqual(self.api.TABLE.query.call_args.kwargs["Limit"],50)

    def test_portal_upload_owner_is_stable_cognito_sub(self):
        self.api.S3.generate_presigned_post.return_value={"url":"https://example.invalid","fields":{}}
        r=self.api.handler(self.event("POST /portal/documents",body=json.dumps({"filename":"invoice.pdf","contentType":"application/pdf","sizeBytes":10})),None)
        self.assertEqual(r["statusCode"],201)
        self.assertEqual(self.api.TABLE.put_item.call_args.kwargs["Item"]["owner"],self.principal)

    def test_portal_denies_other_employee_result_and_source(self):
        self.api.TABLE.get_item.return_value={"Item":{"owner":"other","status":"COMPLETED"}}
        for path in ("","/results","/source","/retry"):
            method="POST" if path=="/retry" else "GET"
            r=self.api.handler(self.event(method+" /portal/documents/{id}"+path,pathParameters={"id":DOC}),None)
            self.assertEqual(r["statusCode"],404)
        self.api.S3.generate_presigned_url.assert_not_called()
        self.api.SQS.send_message.assert_not_called()

    def test_portal_blocks_malware_download_and_retry(self):
        self.api.TABLE.get_item.return_value={"Item":{"owner":self.principal,"status":"FAILED","scanStatus":"THREATS_FOUND","attempt":1,"retryable":False,"versionId":"bad"}}
        for route in ("GET /portal/documents/{id}/source","GET /portal/documents/{id}/results","POST /portal/documents/{id}/retry"):
            self.assertEqual(self.api.handler(self.event(route,pathParameters={"id":DOC}),None)["statusCode"],409)
        self.api.S3.generate_presigned_url.assert_not_called()
        self.api.SQS.send_message.assert_not_called()

    def test_portal_clean_original_requires_exact_version_and_attachment(self):
        self.api.TABLE.get_item.return_value={"Item":{"owner":self.principal,"status":"COMPLETED","scanStatus":"NO_THREATS_FOUND","versionId":"accepted-v1","uploadKey":"incoming/key","filename":"invoice.pdf"}}
        self.api.S3.generate_presigned_url.return_value="https://example.invalid"
        r=self.api.handler(self.event("GET /portal/documents/{id}/source",pathParameters={"id":DOC}),None)
        self.assertEqual(r["statusCode"],200)
        params=self.api.S3.generate_presigned_url.call_args.kwargs["Params"]
        self.assertEqual(params["VersionId"],"accepted-v1")
        self.assertIn("attachment",params["ResponseContentDisposition"])


class DispatcherTests(unittest.TestCase):
    def setUp(self):
        self.dispatcher = load_module("dispatcher")

    def test_deterministic_dispatch_and_claim(self):
        key = "incoming/"+DOC+"/sample.pdf"
        initial = {"uploadKey":key,"status":"PENDING_UPLOAD","attempt":0}
        queued = {"uploadKey":key,"status":"QUEUED","attempt":1,"versionId":"v1"}
        self.dispatcher.TABLE.get_item.side_effect = [{"Item":initial},{"Item":queued},
                                                     {"Item":queued},{"Item":queued}]
        self.dispatcher.dispatch(DOC,"v1",1,key)
        self.dispatcher.dispatch(DOC,"v1",1,key)
        self.dispatcher.TABLE.update_item.assert_called_once()
        calls = self.dispatcher.SFN.start_execution.call_args_list
        self.assertEqual(calls[0].kwargs,calls[1].kwargs)
        self.assertEqual(calls[0].kwargs["name"],DOC+"-a1")

    def test_stale_version_does_not_start(self):
        self.dispatcher.TABLE.get_item.return_value = {"Item":{"uploadKey":"key",
            "status":"QUEUED","attempt":1,"versionId":"accepted"}}
        self.dispatcher.dispatch(DOC,"different",1,"key")
        self.dispatcher.SFN.start_execution.assert_not_called()

    def test_injected_queue_failure(self):
        with patch.dict(os.environ,{"INJECT_DISPATCH_FAILURE":"true"}):
            with self.assertRaises(RuntimeError):
                self.dispatcher.handler({"Records":[]},None)


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.worker = load_module("worker")
        self.data = {"documentId":DOC,"versionId":"v1","attempt":1}
        self.item = {"documentId":DOC,"uploadKey":"incoming/"+DOC+"/sample.pdf",
                     "versionId":"v1","status":"PROCESSING","attempt":1,
                     "sizeBytes":11,"contentType":"application/pdf"}

    def test_scan_waits_for_missing_tag_on_accepted_version(self):
        item = {**self.item, "status":"QUEUED"}
        self.worker.TABLE.get_item.return_value = {"Item":item}
        self.worker.S3.get_object_tagging.return_value = {"TagSet":[]}
        result = self.worker.check_scan(self.data)
        self.assertEqual(result["scanStatus"],"PENDING")
        self.assertEqual(result["scanPollCount"],1)
        self.assertEqual(self.worker.S3.get_object_tagging.call_args.kwargs["VersionId"],"v1")
        self.worker.S3.get_object.assert_not_called()
        self.worker.TEXTRACT.start_document_text_detection.assert_not_called()

    def test_scan_statuses_are_read_and_recorded(self):
        item = {**self.item, "status":"QUEUED"}
        self.worker.TABLE.get_item.return_value = {"Item":item}
        for status in ("NO_THREATS_FOUND", "THREATS_FOUND", "UNSUPPORTED", "ACCESS_DENIED", "FAILED", "something_else"):
            with self.subTest(status=status):
                self.worker.S3.get_object_tagging.return_value = {"TagSet":[{"Key":self.worker.SCAN_TAG,"Value":status}]}
                result = self.worker.check_scan(self.data)
                expected = status if status != "something_else" else "UNRECOGNIZED"
                self.assertEqual(result["scanStatus"], expected)
                self.assertEqual(self.worker.TABLE.update_item.call_args.kwargs["ExpressionAttributeValues"][":scan"],expected)
        self.worker.TEXTRACT.start_document_text_detection.assert_not_called()
        self.worker.S3.get_object.assert_not_called()

    def test_start_cannot_bypass_scan(self):
        self.worker.TABLE.get_item.return_value = {"Item":{**self.item,"status":"QUEUED"}}
        for value in (None, "THREATS_FOUND", "UNSUPPORTED", "ACCESS_DENIED", "FAILED"):
            with self.subTest(value=value):
                tags = [{"Key":self.worker.SCAN_TAG,"Value":value}] if value else []
                self.worker.S3.get_object_tagging.return_value = {"TagSet":tags}
                with self.assertRaises(self.worker.MalwareScanNotClean):
                    self.worker.start(self.data)
        self.worker.S3.head_object.assert_not_called()
        self.worker.S3.get_object.assert_not_called()
        self.worker.TEXTRACT.start_document_text_detection.assert_not_called()

    def test_start_allows_clean_version(self):
        self.worker.TABLE.get_item.return_value = {"Item":{**self.item,"status":"QUEUED"}}
        self.worker.S3.get_object_tagging.return_value = {"TagSet":[{"Key":self.worker.SCAN_TAG,"Value":"NO_THREATS_FOUND"}]}
        self.worker.S3.head_object.return_value = {"ContentLength":11,"ContentType":"application/pdf"}
        self.worker.S3.get_object.return_value = {"Body":io.BytesIO(b"%PDF-1.4\nxx")}
        self.worker.TEXTRACT.start_document_text_detection.return_value = {"JobId":"job"}
        result = self.worker.start(self.data)
        self.assertEqual(result["jobId"],"job")
        self.assertEqual(self.worker.TEXTRACT.start_document_text_detection.call_args.kwargs["DocumentLocation"]["S3Object"]["Version"],"v1")

    def test_malware_is_permanent_failure_and_security_alert(self):
        queued = {**self.item,"status":"QUEUED","scanStatus":"THREATS_FOUND"}
        failed = {**queued,"status":"FAILED","failureCode":"MalwareDetected",
                  "failureStage":"MALWARE_SCAN","retryable":False,"failureNotified":False}
        self.worker.TABLE.get_item.side_effect = [{"Item":queued},{"Item":failed}]
        result = self.worker.fail(self.data,{"Error":"MalwareDetected"},"MALWARE_SCAN")
        self.assertEqual(result["status"],"FAILED")
        self.assertFalse(self.worker.TABLE.update_item.call_args_list[0].kwargs["ExpressionAttributeValues"][":r"])
        self.assertEqual(self.worker.SNS.publish.call_args.kwargs["Subject"],"DocFlow security alert: malware detected")
        self.assertEqual(json.loads(self.worker.SNS.publish.call_args.kwargs["Message"])["scanStatus"],"THREATS_FOUND")

    def test_signature_rejects_fake_pdf(self):
        self.worker.S3.head_object.return_value = {"ContentLength":11,"ContentType":"application/pdf"}
        self.worker.S3.get_object.return_value = {"Body":io.BytesIO(b"not a PDF!!")}
        with self.assertRaises(self.worker.ValidationFailure):
            self.worker.validate(self.item)
        self.worker.TEXTRACT.start_document_text_detection.assert_not_called()

    def test_validation_accepts_pdf_header(self):
        self.worker.S3.head_object.return_value = {"ContentLength":11,"ContentType":"application/pdf"}
        self.worker.S3.get_object.return_value = {"Body":io.BytesIO(b"%PDF-1.4\nxx")}
        self.worker.validate(self.item)
        self.assertEqual(self.worker.S3.get_object.call_args.kwargs["VersionId"],"v1")

    def test_poll_advances(self):
        self.worker.TEXTRACT.get_document_text_detection.return_value = {"JobStatus":"IN_PROGRESS"}
        output = self.worker.poll({**self.data,"jobId":"id","pollCount":4})
        self.assertEqual(output["pollCount"],5)
        self.assertEqual(output["textractStatus"],"IN_PROGRESS")

    def test_paginated_results(self):
        self.worker.TABLE.get_item.return_value = {"Item":self.item}
        self.worker.TEXTRACT.get_document_text_detection.side_effect = [
            {"JobStatus":"SUCCEEDED","DocumentMetadata":{"Pages":2},"NextToken":"page2",
             "Blocks":[{"BlockType":"LINE","Text":"TEST ONE","Page":1,"Confidence":99.1}]},
            {"JobStatus":"SUCCEEDED","DocumentMetadata":{"Pages":2},
             "Blocks":[{"BlockType":"LINE","Text":"TEST TWO","Page":2,"Confidence":98.1}]}]
        context = MagicMock()
        context.get_remaining_time_in_millis.return_value = 80000
        result = self.worker.finish({**self.data,"jobId":"job"},context)
        self.assertEqual(result["status"],"COMPLETED")
        self.assertEqual(result["lineCount"],2)
        body = json.loads(self.worker.S3.put_object.call_args.kwargs["Body"])
        self.assertEqual(body["text"],"TEST ONE\nTEST TWO")
        self.assertEqual(body["pageCount"],2)
        self.assertEqual(self.worker.TEXTRACT.get_document_text_detection.call_args.kwargs["NextToken"],"page2")

    def test_failure_notification(self):
        failed = {**self.item,"status":"FAILED","failureCode":"ValidationFailure",
                  "failureStage":"VALIDATE_OR_START","retryable":False,"failureNotified":False}
        self.worker.TABLE.get_item.side_effect = [{"Item":self.item},{"Item":failed}]
        result = self.worker.fail(self.data,{"Error":"ValidationFailure"},"VALIDATE_OR_START")
        self.assertEqual(result["status"],"FAILED")
        self.assertFalse(self.worker.TABLE.update_item.call_args_list[0].kwargs["ExpressionAttributeValues"][":r"])
        alert = json.loads(self.worker.SNS.publish.call_args.kwargs["Message"])
        self.assertEqual(alert["documentId"],DOC)
        self.assertFalse(alert["retryable"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
