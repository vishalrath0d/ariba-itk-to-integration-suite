#!/usr/bin/env python3
"""Write deterministic demo CSVs. Columns are illustrative, not Ariba's real templates."""
import argparse
import csv
import pathlib
import random
import zipfile

SPEC = {
    "Departments.csv": (["UniqueName", "Description"], lambda i, r: [f"D{i:03}", f"Department {i}"]),
    "CommodityCode.csv": (["UniqueName", "Name", "Domain"], lambda i, r: [f"{44000000 + i}", f"Commodity {i}", "unspsc"]),
    "SupplierOrganization.csv": (["SupplierID", "Name", "Country"],
                                 lambda i, r: [f"S{10000 + i}", f"Nimbus Supplier {i}", r.choice(["IN", "DE", "NL", "US"])]),
}


def write(out: pathlib.Path, rows: int, seed: int) -> list[pathlib.Path]:
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    paths = []
    for name, (header, row) in SPEC.items():
        path = out / name
        with path.open("w", newline="") as fh:
            writer = csv.writer(fh, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(row(i, rng) for i in range(1, rows + 1))
        paths.append(path)
    return paths


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=pathlib.Path, required=True)
    p.add_argument("--rows", type=int, default=25)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--zip", action="store_true", help="also write BTP.zip next to the CSVs")
    a = p.parse_args()
    files = write(a.out, a.rows, a.seed)
    if a.zip:
        with zipfile.ZipFile(a.out / "BTP.zip", "w") as z:
            for f in files:
                z.write(f, f.name)
    print(f"wrote {len(files)} CSV files to {a.out}")
