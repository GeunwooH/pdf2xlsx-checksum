import subprocess
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent


def test_census_example_matches_source(tmp_path):
    out = tmp_path / "census.xlsx"
    run = subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "census-2024-tables.pdf"), str(out)],
        capture_output=True, text=True, check=True,
    )
    assert "check_ok=2/2" in run.stdout
    rows = list(openpyxl.load_workbook(out)["검산"].iter_rows(min_row=2, values_only=True))
    assert [(r[0], r[5], r[9], r[11]) for r in rows] == [
        ("T01_p1", 182, 182, "OK"),
        ("T02_p2", 323, 323, "OK"),
    ]


def test_parse_number_formats():
    sys.path.insert(0, str(ROOT))
    from pdf2xlsx import parse_number

    assert parse_number("1,234") == (1234, False)
    assert parse_number("(1,234)") == (-1234, False)
    assert parse_number("△1,234") == (-1234, False)
    assert parse_number("1,234원") == (1234, False)
    assert parse_number("12.5%") == (0.125, True)
    assert parse_number("001") is None
    assert parse_number("abc") is None
