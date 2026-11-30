#!/usr/bin/env python3
"""Parallel-run check: did the new client deliver exactly what the legacy client delivered?"""
import argparse
import json
import sys
import urllib.request


def latest(journal: list, client: str) -> dict:
    """Latest delivery per (site, event, file) for one client type."""
    seen = {}
    for entry in journal:
        if entry["client"] == client:
            for f in entry["files"]:
                seen[(entry["site"], entry["event"], f["name"])] = (f["rows"], f["digest"])
    return seen


def compare(journal: list, old: str, new: str) -> list[str]:
    a, b = latest(journal, old), latest(journal, new)
    problems = []
    if not a:
        problems.append(f"no deliveries from {old}")
    for key in sorted(a.keys() | b.keys()):
        label = " / ".join(key)
        if key not in b:
            problems.append(f"MISSING in {new}: {label}")
        elif key not in a:
            problems.append(f"EXTRA in {new}: {label}")
        elif a[key] != b[key]:
            problems.append(f"DIFFERENT: {label} ({old} rows={a[key][0]}, {new} rows={b[key][0]})")
    return problems


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--url", default="http://localhost:8085")
    p.add_argument("--old", default="LegacyITK")
    p.add_argument("--new", default="BTP")
    a = p.parse_args()
    with urllib.request.urlopen(f"{a.url}/_admin/journal", timeout=10) as r:
        problems = compare(json.load(r), a.old, a.new)
    print("\n".join(problems) if problems else f"RECONCILED: {a.new} matches {a.old}")
    sys.exit(1 if problems else 0)
