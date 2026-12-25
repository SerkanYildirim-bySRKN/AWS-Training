"""Headless local browser contract test using mocked network endpoints only, not AWS.
Requires Python Playwright and Chromium. The deployed website contains no fixtures."""
import base64
import functools
import hashlib
import http.server
import json
import pathlib
import os
import shutil
import tempfile
import threading
import time
import urllib.parse
from playwright.sync_api import sync_playwright, expect

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
ARTIFACTS = pathlib.Path(os.environ.get("PORTAL_TEST_ARTIFACTS", str(ROOT / "local-test-artifacts")))
ARTIFACTS.mkdir(parents=True, exist_ok=True)
DOC = "a" * 32
BAD = "b" * 32
NEW = "c" * 32
STAMP = "2026-12-25T16:38:26.387198+00:00"

def b64(x):
    return base64.urlsafe_b64encode(x).decode().rstrip("=")

def record(doc_id, filename, scan, status, **kw):
    return dict(documentId=doc_id, filename=filename, contentType="application/pdf",sizeBytes=4125,
                status=status, attempt=1, createdAt=STAMP, updatedAt=STAMP, scanStatus=scan, **kw)

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_): pass

server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(WEB)))
threading.Thread(target=server.serve_forever, daemon=True).start()
origin=f"http://127.0.0.1:{server.server_port}"
portal=origin+"/"
cfg=dict(apiUrl="https://api.example.test",authUrl="https://auth.example.test",clientId="mock-public-client",portalUrl=portal)
records={
    DOC:record(DOC,"purchase-order.pdf","NO_THREATS_FOUND","COMPLETED",pageCount=2,lineCount=4,completedAt=STAMP),
    BAD:record(BAD,"eicar-test.pdf","THREATS_FOUND","FAILED",failureCode="MalwareDetected",failureStage="MALWARE_SCAN",retryable=False)
}
result={"documentId":DOC,"pageCount":2,"lineCount":4,"lines":[{"page":1,"text":"AITS PURCHASE ORDER"},{"page":1,"text":"$1,240.00"},{"page":2,"text":"AITS DELIVERY DETAILS"},{"page":2,"text":"Managed endpoint protection"}]}
result["text"]="\n".join(x["text"] for x in result["lines"])
pkce={}
calls=[]
headers={"Access-Control-Allow-Origin":origin,"Access-Control-Allow-Methods":"GET,POST,OPTIONS","Access-Control-Allow-Headers":"authorization,content-type","Cache-Control":"no-store"}

def respond(route, body, status=200, extra=None):
    route.fulfill(status=status, json=body,headers={**headers,**(extra or {})})

def intercept(route):
    req=route.request;url=urllib.parse.urlsplit(req.url)
    if url.hostname=="127.0.0.1" and url.path=="/config.js":
        route.fulfill(content_type="application/javascript",body="window.DOCFLOW_CONFIG="+json.dumps(cfg)+";")
        return
    if req.method=="OPTIONS":
        route.fulfill(status=204,headers=headers);return
    if url.hostname=="auth.example.test":
        if url.path=="/oauth2/authorize":
            q=urllib.parse.parse_qs(url.query)
            assert q["response_type"]==["code"] and q["code_challenge_method"]==["S256"]
            assert "docflow/documents" in q["scope"][0] and q["client_id"]==[cfg["clientId"]]
            pkce["challenge"]=q["code_challenge"][0]
            route.fulfill(status=302,headers={"Location":portal+"?code=mock-code&state="+q["state"][0]})
        elif url.path=="/oauth2/token":
            q=urllib.parse.parse_qs(req.post_data)
            assert q["code"]==["mock-code"] and q["redirect_uri"]==[portal]
            assert b64(hashlib.sha256(q["code_verifier"][0].encode()).digest())==pkce["challenge"]
            id_token="header."+b64(json.dumps({"email":"operations@aits.example"}).encode())+".signature"
            respond(route,{"access_token":"mock-access-token","id_token":id_token,"refresh_token":"discard-me","expires_in":1800})
        elif url.path=="/logout":
            route.fulfill(status=302,headers={"Location":portal})
        else: route.abort()
        return
    if url.hostname=="api.example.test":
        assert req.headers.get("authorization")=="Bearer mock-access-token"
        path=url.path.removeprefix("/portal/documents");calls.append((req.method,path))
        if not path and req.method=="GET":respond(route,{"documents":list(records.values())})
        elif not path and req.method=="POST":
            payload=json.loads(req.post_data)
            assert payload["filename"]=="inc-report.pdf" and payload["contentType"]=="application/pdf"
            records[NEW]=record(NEW,payload["filename"],"PENDING","PENDING_UPLOAD")
            respond(route,{"documentId":NEW,"upload":{"url":"https://storage.example.test/upload","fields":{"key":"mock-key"},"expiresIn":300}},201)
        elif path.endswith("/results"):
            respond(route,{"downloadUrl":"https://storage.example.test/result"})
        elif path.endswith("/source"):
            respond(route,{"downloadUrl":"https://storage.example.test/source"})
        elif path.endswith("/retry"):
            respond(route,{"message":"not retryable"},409)
        else:
            d=records.get(path[1:]);respond(route,d if d else {"message":"not found"},200 if d else 404)
        return
    if url.hostname=="storage.example.test":
        if url.path=="/upload":
            assert "multipart/form-data" in req.headers["content-type"]
            records[NEW].update(status="COMPLETED",scanStatus="NO_THREATS_FOUND",pageCount=2,lineCount=4,completedAt=STAMP)
            route.fulfill(status=204,headers=headers)
        elif url.path=="/result":
            assert "authorization" not in req.headers
            respond(route,result)
        elif url.path=="/source":
            route.fulfill(status=200,body=b"%PDF-local-test",headers={**headers,"Content-Type":"application/octet-stream","Content-Disposition":"attachment; filename=purchase-order.pdf"})
        return
    route.continue_()

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True,executable_path=shutil.which("chromium") or None,args=["--no-sandbox","--disable-dev-shm-usage"])
    page = browser.new_page(viewport={"width":1440,"height":900},accept_downloads=True)
    errors=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.route("**/*",intercept)
    page.goto(portal)
    expect(page.get_by_role("heading",name="Document workspace")).to_be_visible()
    page.get_by_role("button",name="Sign in",exact=True).click()
    expect(page.get_by_role("heading",name="Documents",exact=True)).to_be_visible()
    expect(page.locator("#accountName")).to_have_text("operations@aits.example")
    expect(page.locator("#documentRows tr")).to_have_count(2)
    # The code is stripped, and refresh token is not persisted.
    assert "code=" not in page.url
    assert "discard-me" not in page.evaluate("JSON.stringify(sessionStorage)")
    page.screenshot(path=str(ARTIFACTS/"portal-local-dashboard.png"))
    page.locator("#documentRows tr").filter(has_text="purchase-order.pdf").get_by_role("button",name="View").click()
    expect(page.get_by_text("AITS PURCHASE ORDER")).to_be_visible()
    expect(page.get_by_text("AITS DELIVERY DETAILS")).to_be_visible()
    page.locator("#pageFilter").select_option("2")
    expect(page.get_by_text("AITS PURCHASE ORDER")).to_have_count(0)
    page.locator("#resultSearch").fill("endpoint")
    expect(page.locator("mark")).to_have_text("endpoint")
    page.locator("#resultSearch").fill("")
    page.locator("#pageFilter").select_option("all")
    with page.expect_download() as dl:
        page.get_by_role("button",name="Download text",exact=True).click()
    assert dl.value.suggested_filename=="purchase-order-extracted.txt"
    page.screenshot(path=str(ARTIFACTS/"portal-local-detail.png"))
    page.get_by_role("button",name="Close details").click()
    page.locator("#documentRows tr").filter(has_text="eicar-test.pdf").get_by_role("button",name="View").click()
    expect(page.get_by_text("Threat detected — access blocked")).to_be_visible()
    expect(page.get_by_role("button",name="Download original")).to_have_count(0)
    expect(page.get_by_role("button",name="Retry processing")).to_have_count(0)
    page.get_by_role("button",name="Close details").click()
    page.locator("#searchInput").fill("purchase")
    expect(page.locator("#documentRows tr")).to_have_count(1)
    page.locator("#searchInput").fill("")
    page.locator("#uploadButton").click()
    page.locator("#fileInput").set_input_files({"name":"inc-report.pdf","mimeType":"application/pdf","buffer":b"%PDF-1.4\nlocal test"})
    expect(page.locator("#submitFile")).to_be_enabled()
    page.locator("#submitFile").click()
    expect(page.locator("#detailName")).to_have_text("inc-report.pdf")
    expect(page.get_by_text("Document completed",exact=True)).to_be_visible()
    expect(page.locator("#resultPages")).to_contain_text("AITS PURCHASE ORDER")
    page.get_by_role("button",name="Close details").click()
    expect(page.locator("#documentRows tr")).to_have_count(3)
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
    page.screenshot(path=str(ARTIFACTS/"portal-local-mobile.png"))
    page.get_by_role("button",name="Sign out",exact=True).click()
    expect(page.get_by_role("heading",name="Document workspace")).to_be_visible()
    expect(page.locator("#workspace")).to_be_hidden()
    assert not page.evaluate("sessionStorage.getItem('aits.docflow.session')")
    assert not errors, errors
    browser.close()
server.shutdown()
print("Local browser test passed: PKCE callback, session, list/search, upload, result pages/search/download, malware block, mobile layout, logout. Network endpoints were mocked.")
