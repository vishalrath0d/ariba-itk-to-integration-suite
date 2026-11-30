#!/usr/bin/env python3
"""Print what is running and where to verify it."""
import urllib.request

CHECKS = [
    ("Ariba stand-in", "http://localhost:8085/health"),
    ("Uploads received", "http://localhost:8085/_admin/journal"),
    ("Camel health", "http://localhost:9876/observe/health"),
    ("Prometheus targets", "http://localhost:9095/targets"),
    ("Prometheus alerts", "http://localhost:9095/alerts"),
    ("Grafana dashboard", "http://localhost:3300/d/integration  (admin / GRAFANA_PASSWORD in .env)"),
]

print("\nWhere to verify")
for label, url in CHECKS:
    try:
        urllib.request.urlopen(url.split()[0].replace("/d/integration", "/api/health"), timeout=3)
        state = "UP  "
    except OSError:
        state = "DOWN"
    print(f"  {state} {label:20} {url}")
print("\nGuide: docs/walkthrough.md    Stop: make down    Start clean: make reset")
