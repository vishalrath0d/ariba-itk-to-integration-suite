import pathlib

import assess
import reconcile

ITK = pathlib.Path(__file__).resolve().parent.parent / "legacy-itk"


def entry(client, digest="x", name="Departments.csv"):
    return {"site": "Buyer", "event": "Import Batch Data", "client": client,
            "files": [{"name": name, "rows": 1, "digest": digest}]}


def test_reconcile_match():
    assert reconcile.compare([entry("LegacyITK"), entry("BTP")], "LegacyITK", "BTP") == []


def test_reconcile_detects_difference_and_missing():
    assert "DIFFERENT" in reconcile.compare([entry("LegacyITK"), entry("BTP", "y")], "LegacyITK", "BTP")[0]
    assert "MISSING" in reconcile.compare([entry("LegacyITK")], "LegacyITK", "BTP")[0]


def test_assessment_lists_every_interface():
    text = assess.report(ITK)
    for name in ("incremental-masterdata", "full-masterdata", "budgets", "sourcing-masterdata"):
        assert f"| {name} |" in text
    assert "`0 2 * * 0`" in text
