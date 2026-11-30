#!/usr/bin/env python3
"""Parallel run: one fresh data set through the old client and the new flow, then reconcile."""
import os
import pathlib
import subprocess
import sys
import time

import camel_e2e as e2e
import generate_data
import reconcile

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_env() -> dict:
    pairs = (line.split("=", 1) for line in (ROOT / ".env").read_text().splitlines()
             if "=" in line and not line.startswith("#"))
    return {**os.environ, **dict(pairs)}


def main() -> None:
    os.chdir(ROOT)
    e2e.wait("camel is ready", lambda: "Started" in e2e.compose("logs", "camel"), 120)
    e2e.call("/_admin/journal", "DELETE")
    e2e.call("/_admin/faults?count=0", "POST")
    # A new row count and seed each time, so the new flow never sees it as a duplicate.
    seed = int(time.time())
    rows = 20 + seed % 500
    batch = ROOT / "legacy-itk/data/incremental-masterdata/InDir/batch0"
    files = generate_data.write(batch, rows, seed)
    for f in files:
        text = f.read_text().splitlines()
        text.append(",".join([f"RUN{seed}"] + ["x"] * (len(text[0].split(",")) - 1)))
        f.write_text("\n".join(text) + "\n")
    zipped = pathlib.Path(batch.parent.parent) / "parallel.zip"
    with e2e.zipfile.ZipFile(zipped, "w") as z:
        for f in files:
            z.write(f, f.name)
    subprocess.run(["legacy-itk/bin/aribafiletransfer.sh", "legacy-itk/options/incremental-masterdata.sh"],
                   check=True, env=load_env())
    name = f"parallel-{seed}.zip"
    e2e.compose("cp", str(zipped), f"sftp:/home/itk/indir/{name}.part")
    e2e.compose("exec", "-T", "sftp", "mv", f"/home/itk/indir/{name}.part", f"/home/itk/indir/{name}")
    e2e.wait("new flow delivered", lambda: any(x["client"] == "CamelLocal" for x in e2e.call("/_admin/journal")))
    zipped.unlink()
    problems = reconcile.compare(e2e.call("/_admin/journal"), "LegacyITK", "CamelLocal")
    print("\n".join(problems) if problems else "RECONCILED: CamelLocal matches LegacyITK")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
