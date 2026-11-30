"""Ariba file-channel stand-in.

Why it exists: there is no free Ariba buyer realm with an Integration Toolkit shared secret.
It accepts the two wire formats seen in SAP material, so old and new clients can be compared:
  - legacy toolkit protocol: multipart/form-data (SAP Ariba integration toolkit guide)
  - ITK-on-BTP standard flow: SOAP envelope (SAP's published iFlow package)
Response bodies are OUR assumption. Point ARIBA_BASE_URL at a real realm to drop this stub.
"""
import base64
import hashlib
import io
import os
import time
import zipfile
from datetime import datetime, timezone

from defusedxml import ElementTree
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest

app = FastAPI(title="Ariba file-channel stand-in")

SECRET = os.environ.get("ARIBA_SHARED_SECRET", "local-demo-secret")
REALM = os.environ.get("ARIBA_REALM", "nimbus-T")
MAX_BYTES = int(os.environ.get("MAX_UPLOAD_BYTES", 20 * 1024 * 1024))

# Batch event names and file names as listed in the toolkit guide.
EVENTS = {
    "Buyer": {"Import Batch Data", "Import Remittance Data", "Import Requisitions",
              "Import Budgets", "Load Budget Adjustments"},
    "Sourcing": {"Import Master Data", "Import Master Batch Data"},
}
KNOWN_FILES = {n.lower() for n in (
    "CommodityCode.csv", "ClassificationCodeMap.csv", "CustomSharedUser.csv",
    "CurrencyConversionRate.csv", "Departments.csv", "Regions.csv", "UnitsOfMeasure.csv",
    "Products.csv", "SupplierOrganization.csv", "SupplierOrganizationOrganizationIDPart.csv",
)}

UPLOADS = Counter("ariba_uploads_total", "Upload requests", ["site", "client", "status"])
ROWS = Counter("ariba_rows_loaded_total", "CSV data rows accepted", ["file", "client"])
LATENCY = Histogram("ariba_upload_seconds", "Upload handling time")

journal: list[dict] = []
faults = {"remaining": 0, "status": 503}


def reply(site: str, client: str, status: int, message: str, **extra):
    UPLOADS.labels(site, client, str(status)).inc()
    return JSONResponse({"status": status, "message": message, **extra}, status_code=status)


def parse_soap(body: bytes) -> tuple[dict, bytes]:
    root = ElementTree.fromstring(body)
    fields, content = {}, b""
    for el in root.iter():
        tag = el.tag.rsplit("}", 1)[-1]
        if tag == "Parameter":
            value = next((c for c in el if c.tag.rsplit("}", 1)[-1] == "value"), None)
            fields[el.get("name", "").lower()] = (value.text or "") if value is not None else ""
        elif tag == "Content":
            text = (el.text or "").strip()
            try:
                content = base64.b64decode(text, validate=True)
            except ValueError:
                content = text.encode()
    return fields, content


async def parse_request(request: Request) -> tuple[dict, bytes]:
    if request.headers.get("content-type", "").startswith("multipart/form-data"):
        form = await request.form()
        fields, content = {}, b""
        for key, value in form.multi_items():
            if hasattr(value, "read"):
                content = await value.read()
            else:
                fields[key.lower()] = value
        return fields, content
    return parse_soap(await request.body())


def inspect_zip(content: bytes) -> list[dict]:
    files = []
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        if sum(i.file_size for i in archive.infolist()) > MAX_BYTES * 5:
            raise ValueError("archive expands beyond the size limit")
        for name in archive.namelist():
            if name.lower() not in KNOWN_FILES:
                raise ValueError(f"unknown file name: {name}")
            lines = [ln for ln in archive.read(name).decode("utf-8-sig").splitlines() if ln.strip()]
            if len(lines) < 2:
                raise ValueError(f"{name} has no data rows")
            # Order-independent digest, so reconciliation ignores row order.
            digest = hashlib.sha256("\n".join(sorted(lines[1:])).encode()).hexdigest()
            files.append({"name": name, "rows": len(lines) - 1, "digest": digest})
    if not files:
        raise ValueError("archive is empty")
    return files


@app.post("/{site}/fileupload")
async def upload(site: str, request: Request, realm: str = ""):
    started = time.perf_counter()
    if site not in EVENTS:
        return JSONResponse({"message": "unknown site"}, status_code=404)
    if faults["remaining"] > 0:
        faults["remaining"] -= 1
        return reply(site, "unknown", faults["status"], "injected fault")
    if int(request.headers.get("content-length") or 0) > MAX_BYTES:
        return reply(site, "unknown", 413, "file too large")
    try:
        fields, content = await parse_request(request)
    except Exception as exc:  # any malformed request is a permanent client error
        return reply(site, "unknown", 400, f"unreadable request: {type(exc).__name__}")

    client = fields.get("clienttype") or "unknown"
    if (realm or fields.get("realm")) != REALM:
        return reply(site, client, 404, "unknown realm")
    if fields.get("sharedsecret") != SECRET:
        return reply(site, client, 401, "integration password mismatch")
    event = fields.get("event", "")
    if event not in EVENTS[site]:
        return reply(site, client, 400, f"unknown batch event: {event}")
    try:
        files = inspect_zip(content)
    except (ValueError, zipfile.BadZipFile, UnicodeDecodeError) as exc:
        return reply(site, client, 400, str(exc))

    entry = {
        "id": len(journal) + 1,
        "at": datetime.now(timezone.utc).isoformat(),
        "site": site, "event": event, "client": client,
        "fullload": fields.get("fullload", ""), "operation": fields.get("operation", ""),
        "files": files,
    }
    journal.append(entry)
    for f in files:
        ROWS.labels(f["name"], client).inc(f["rows"])
    LATENCY.observe(time.perf_counter() - started)
    return reply(site, client, 200, "accepted", uploadId=entry["id"])


@app.post("/{site}/filedownload")
async def download(site: str, request: Request):
    form = await request.form()
    fields = {k.lower(): v for k, v in form.multi_items()}
    if fields.get("sharedsecret") != SECRET:
        return JSONResponse({"message": "integration password mismatch"}, status_code=401)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("Requisitions.csv", "RequisitionId,Status,Amount,Currency\nPR1001,Approved,1250.00,EUR\n")
    return Response(buffer.getvalue(), media_type="application/zip",
                    headers={"Content-Disposition": f'attachment; filename="{site}-export.zip"'})


@app.get("/health")
def health():
    return {"status": "ok", "realm": REALM}


@app.get("/metrics")
def metrics():
    return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/_admin/journal")
def get_journal():
    return journal


@app.delete("/_admin/journal")
def clear_journal():
    journal.clear()
    return {"cleared": True}


@app.post("/_admin/faults")
def set_faults(count: int = 1, status: int = 503):
    faults.update(remaining=count, status=status)
    return faults
