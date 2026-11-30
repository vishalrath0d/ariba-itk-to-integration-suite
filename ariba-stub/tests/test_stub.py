import base64
import io
import zipfile

import pytest
from fastapi.testclient import TestClient

from app.main import app, journal

client = TestClient(app)
URL = "/Buyer/fileupload?realm=nimbus-T"


def make_zip(name="Departments.csv", body="Id,Name\nD1,Finance\n"):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr(name, body)
    return buf.getvalue()


def multipart(secret="local-demo-secret", content=None, event="Import Batch Data"):
    return client.post(URL, data={"sharedsecret": secret, "event": event, "clienttype": "T"},
                       files={"content": ("a.zip", content or make_zip())})


@pytest.fixture(autouse=True)
def reset():
    journal.clear()
    client.post("/_admin/faults?count=0")


def test_legacy_multipart_accepted():
    assert multipart().status_code == 200
    assert journal[0]["files"][0]["rows"] == 1


def test_btp_soap_envelope_accepted():
    params = {"sharedsecret": "local-demo-secret", "event": "Import Batch Data",
              "clienttype": "BTP", "operation": "Load"}
    xml = ('<soapenv:Envelope xmlns:soapenv="http://schemas.xmlsoap.org/soap/envelope/">'
           '<soapenv:Body><Header><Parameters>'
           + "".join(f'<Parameter name="{k}"><value>{v}</value></Parameter>' for k, v in params.items())
           + '</Parameters><AttachmentFolder><Content>'
           + base64.b64encode(make_zip()).decode()
           + '</Content></AttachmentFolder></Header></soapenv:Body></soapenv:Envelope>')
    r = client.post(URL, content=xml, headers={"content-type": "text/xml"})
    assert r.status_code == 200, r.text
    assert journal[0]["client"] == "BTP"


@pytest.mark.parametrize("kwargs,status", [
    ({"secret": "wrong"}, 401),
    ({"event": "Nope"}, 400),
    ({"content": b"not a zip"}, 400),
    ({"content": make_zip("Unknown.csv")}, 400),
    ({"content": make_zip(body="Id,Name\n")}, 400),
])
def test_permanent_failures(kwargs, status):
    assert multipart(**kwargs).status_code == status
    assert journal == []


def test_injected_503_then_success():
    client.post("/_admin/faults?count=1")
    assert multipart().status_code == 503
    assert multipart().status_code == 200
