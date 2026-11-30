#!/usr/bin/env python3
"""End-to-end checks of the Camel upload against the running containers."""
import json
import pathlib
import subprocess
import sys
import tempfile
import time
import urllib.request
import uuid
import zipfile

STUB = "http://localhost:8085"


def call(path: str, method: str = "GET"):
    with urllib.request.urlopen(urllib.request.Request(STUB + path, method=method), timeout=10) as r:
        return json.load(r)


def compose(*args: str) -> str:
    return subprocess.run(["docker", "compose", *args], check=True, capture_output=True, text=True).stdout


def drop(name: str, member: str = "Departments.csv", marker: str = "") -> bytes:
    """Put a batch into indir. Unique rows per marker keep runs independent of earlier ones."""
    with tempfile.TemporaryDirectory() as tmp:
        path = pathlib.Path(tmp) / name
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(member, f"Id,Name\n{marker},Finance\n")
        # Upload under a temporary name, then rename, so a half-written file is never picked up.
        compose("cp", str(path), f"sftp:/home/itk/indir/{name}.part")
        compose("exec", "-T", "sftp", "mv", f"/home/itk/indir/{name}.part", f"/home/itk/indir/{name}")


def listing(folder: str) -> list[str]:
    return compose("exec", "-T", "sftp", "ls", f"/home/itk/{folder}").split()


def wait(what: str, condition, seconds: int = 60) -> None:
    end = time.time() + seconds
    while time.time() < end:
        if condition():
            print(f"ok   {what}")
            return
        time.sleep(1)
    print(f"FAIL {what}\n" + compose("logs", "--tail", "40", "camel"))
    sys.exit(1)


def main() -> None:
    run = uuid.uuid4().hex[:6]
    wait("camel is ready", lambda: "Started" in compose("logs", "camel"), 120)
    call("/_admin/journal", "DELETE")
    call("/_admin/faults?count=0", "POST")
    count = lambda: len(call("/_admin/journal"))
    gone = lambda name: name not in listing("indir")

    drop(f"good-{run}.zip", marker=f"good-{run}")
    wait("success: uploaded once and file removed", lambda: count() == 1 and gone(f"good-{run}.zip"))

    drop(f"dup-{run}.zip", marker=f"good-{run}")
    wait("duplicate: file consumed, nothing sent", lambda: gone(f"dup-{run}.zip"))
    time.sleep(2)
    assert count() == 1, "duplicate reached Ariba"

    drop(f"bad-{run}.zip", member="Evil.csv", marker=run)
    wait("bad file: moved to logdir", lambda: f"bad-{run}.zip" in listing("logdir") and gone(f"bad-{run}.zip"))
    assert count() == 1
    reason = lambda name: compose("exec", "-T", "sftp", "cat", f"/home/itk/logdir/{name}.error.txt")
    assert "PERMANENT" in reason(f"bad-{run}.zip") and "Unknown file" in reason(f"bad-{run}.zip"), "reason missing"

    call("/_admin/faults?count=1&status=401", "POST")
    drop(f"auth-{run}.zip", marker=f"auth-{run}")
    wait("401: permanent, moved to logdir", lambda: f"auth-{run}.zip" in listing("logdir"))
    assert count() == 1
    assert "status=401" in reason(f"auth-{run}.zip"), "status missing"
    drop(f"auth2-{run}.zip", marker=f"auth-{run}")
    wait("same data after fixing the cause is NOT treated as duplicate", lambda: count() == 2)

    call("/_admin/faults?count=1&status=503", "POST")
    drop(f"blip-{run}.zip", marker=f"blip-{run}")
    wait("single 503: redelivered and accepted", lambda: count() == 3)

    call("/_admin/faults?count=4&status=503", "POST")
    drop(f"out-{run}.zip", marker=f"out-{run}")
    wait("outage: later poll delivers, file removed", lambda: count() == 4 and gone(f"out-{run}.zip"), 90)
    logs = compose("logs", "camel")
    assert "TRANSIENT, file stays in indir: TRANSIENT status=503" in logs, "outage was not classified TRANSIENT"
    print("camel e2e: all checks passed")


if __name__ == "__main__":
    main()
