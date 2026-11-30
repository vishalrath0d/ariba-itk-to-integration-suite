"""Exports Cloud Integration message processing logs (OData MessageProcessingLogs) to Prometheus.

Needs a service key of the Process Integration Runtime `api` plan with monitoring read access.
"""
import base64
import json
import os
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

from prometheus_client import Gauge, start_http_server

MESSAGES = Gauge("cpi_messages", "Messages in the look-back window", ["flow", "status"])
UP = Gauge("cpi_exporter_up", "1 if the last poll succeeded")


def get_token(token_url: str, client_id: str, secret: str) -> str:
    auth = base64.b64encode(f"{client_id}:{secret}".encode()).decode()
    request = urllib.request.Request(token_url, data=b"grant_type=client_credentials",
                                     headers={"Authorization": f"Basic {auth}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["access_token"]


def count(rows: list) -> Counter:
    return Counter((r.get("IntegrationFlowName", "?"), r.get("Status", "?")) for r in rows)


def fetch(base: str, token: str, minutes: int) -> list:
    since = (datetime.now(timezone.utc) - timedelta(minutes=minutes)).strftime("%Y-%m-%dT%H:%M:%S")
    query = urllib.parse.urlencode({"$format": "json", "$top": "1000",
                                    "$filter": f"LogEnd gt datetime'{since}'"}, quote_via=urllib.parse.quote)
    request = urllib.request.Request(f"{base}/api/v1/MessageProcessingLogs?{query}",
                                     headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)["d"]["results"]


def main() -> None:
    env = os.environ
    start_http_server(9400)
    while True:
        try:
            token = get_token(env["CPI_TOKEN_URL"], env["CPI_CLIENT_ID"], env["CPI_CLIENT_SECRET"])
            rows = fetch(env["CPI_API_URL"].rstrip("/"), token, int(env.get("LOOKBACK_MINUTES", "60")))
            MESSAGES.clear()
            for (flow, status), n in count(rows).items():
                MESSAGES.labels(flow, status).set(n)
            UP.set(1)
        except Exception as exc:  # keep polling; surface the failure as a metric
            print(f"poll failed: {type(exc).__name__}: {exc}", flush=True)
            UP.set(0)
        time.sleep(int(env.get("POLL_SECONDS", "60")))


if __name__ == "__main__":
    main()
