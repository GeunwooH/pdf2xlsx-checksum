"""The 검산 sheet must not say OK when numbers on the page never reached a table (#33)."""
import subprocess
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parent.parent


def convert(tmp_path, pdf, *options):
    out = tmp_path / "out.xlsx"
    run = subprocess.run([sys.executable, str(ROOT / "pdf2xlsx.py"), str(pdf), str(out), *options],
                         capture_output=True, text=True, check=True)
    rows = list(openpyxl.load_workbook(out)["검산"].iter_rows(values_only=True))
    tables = rows[1:rows.index((None,) * len(rows[0]))] if (None,) * len(rows[0]) in rows else rows[1:]
    pages = rows[len(tables) + 3:]
    return run.stdout, tables, pages


def test_table_without_rules_under_a_ruled_one_is_not_ok(tmp_path):
    # tests/data/make_ruled_and_unruled.py: a 3-row ruled table, then 30 rows with no cell lines.
    stdout, tables, pages = convert(tmp_path, ROOT / "tests" / "data" / "ruled-and-unruled.pdf", "--ocr", "off")
    assert [t[11] for t in tables] == ["OK"]
    assert [(p[0], p[2], p[3], p[6]) for p in pages] == [(1, 156, 6, 30)]
    assert pages[0][7] == "확인 필요: 표를 놓치거나 잘랐을 수 있음"
    assert "pages_need_review=1/1" in stdout


def test_ocr_page_never_says_ok(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    import pdf2xlsx

    # A scanned page whose OCR text agrees with itself: before #33 this printed OK.
    table = {"grid": [["Item", "Qty"], ["Bolt", "1,200"]], "merges": [], "bbox": (0, 0, 1, 1),
             "src_words": ["Item", "Qty", "Bolt", "1,200"], "mode": "ocr(+0.0°)"}

    def fake_ocr(pil, lang, page_words=None):
        page_words.extend(["Item", "Qty", "Bolt", "1,200", "38"])
        return [table]

    monkeypatch.setattr(pdf2xlsx, "ocr_tables", fake_ocr)
    out = tmp_path / "scan.xlsx"
    monkeypatch.setattr(sys, "argv", ["pdf2xlsx", str(ROOT / "examples" / "hard-cases.pdf"), str(out), "--ocr", "force"])
    assert pdf2xlsx.main() is None
    rows = list(openpyxl.load_workbook(out)["검산"].values)
    assert rows[1][11] == "OCR: 확인 필요"
    assert rows[4][:6] == (1, "ocr", 2, 1, 1, 0.5)
    assert rows[4][7] == "확인 필요: OCR 쪽은 원문과 대조할 수 없음"


def test_good_files_stay_ok(tmp_path):
    for pdf, options in (
        (ROOT / "examples" / "census-2024-tables.pdf", ()),
        (ROOT / "examples" / "hard-cases.pdf", ()),
        (ROOT / "examples" / "unruled-statement.pdf", ("--unruled",)),
        (ROOT / "tests" / "regression" / "files" / "ruled-statement.pdf", ()),
        (ROOT / "tests" / "regression" / "files" / "census-newresconst-202611.pdf", ()),
    ):
        stdout, tables, pages = convert(tmp_path, pdf, *options)
        assert all(t[11] == "OK" for t in tables), pdf.name
        assert {p[7] for p in pages} <= {"OK", "표 없음"}, (pdf.name, pages)
        assert "pages_need_review=0/" in stdout
