import subprocess
import sys
from pathlib import Path

import openpyxl


ROOT = Path(__file__).resolve().parent.parent


def convert(tmp_path, filename, *options):
    out = tmp_path / filename
    subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"),
         str(ROOT / "examples" / "hard-cases.pdf"), str(out), "--ocr", "off", *options],
        check=True, capture_output=True, text=True,
    )
    return openpyxl.load_workbook(out)


def test_english_checksum_labels_leave_extracted_data_unchanged(tmp_path):
    default = convert(tmp_path, "default.xlsx")
    english = convert(tmp_path, "english.xlsx", "--labels", "en")
    assert default.sheetnames == ["검산", "T01_p1"]
    assert english.sheetnames == ["Checksum", "T01_p1"]
    rows = list(english["Checksum"].values)
    assert rows[0] == (
        "Table", "Page", "Method", "Rows", "Columns", "Numeric cells",
        "Numeric cell sum", "Numeric tokens", "Numeric token sum",
        "Source numbers", "Source sum", "Match", "Column totals", "Note",
    )
    assert [row[11] for row in rows[1:2]] == ["OK"]
    assert rows[3][:8] == (
        "Page", "Method", "Numbers on page", "Numbers in tables", "Numbers not in tables",
        "Share not in tables", "Table-like lines outside tables", "Page status",
    )
    assert rows[4][7] == "OK"
    assert rows[1:3] == list(default["검산"].values)[1:3]
    assert rows[4][:7] == list(default["검산"].values)[4][:7]
    assert list(english["T01_p1"].values) == list(default["T01_p1"].values)


def test_stacked_labels_follow_language(tmp_path):
    english = convert(tmp_path, "en.xlsx", "--single-sheet", "--labels", "en")
    korean = convert(tmp_path, "ko.xlsx", "--single-sheet", "--labels", "ko")
    default = convert(tmp_path, "default.xlsx", "--single-sheet")
    assert english.sheetnames == ["Checksum", "Tables"]
    assert korean.sheetnames == default.sheetnames == ["검산", "표"]
    assert english["Tables"]["A1"].value == "T01_p1 (page 1)"
    assert korean["표"]["A1"].value == "T01_p1 (1쪽)"
    assert list(english["Tables"].values)[1:] == list(korean["표"].values)[1:]
    for name in default.sheetnames:
        assert list(korean[name].values) == list(default[name].values)
        assert korean[name].merged_cells == default[name].merged_cells


def test_english_warnings_are_localized_without_changing_checksum_logic(tmp_path, monkeypatch):
    monkeypatch.syspath_prepend(str(ROOT))
    import pdf2xlsx

    out = tmp_path / "warnings.xlsx"
    table = {"grid": [["Title"], ["Text"]], "merges": [], "mode": "text",
             "src_words": ["42"], "bbox": (0, 0, 1, 1)}
    monkeypatch.setattr(pdf2xlsx, "text_tables", lambda page: [table])
    monkeypatch.setattr(sys, "argv", [
        "pdf2xlsx", str(ROOT / "examples" / "hard-cases.pdf"), str(out),
        "--ocr", "off", "--labels", "en",
    ])
    assert pdf2xlsx.main() is None
    rows = list(openpyxl.load_workbook(out)["Checksum"].values)
    assert rows[1][11] == "Needs review"
    assert rows[1][13] == "Possible title box"


def test_scanned_page_without_ocr_engine_is_a_plain_error(tmp_path, monkeypatch, capsys):
    monkeypatch.syspath_prepend(str(ROOT))
    import pdf2xlsx

    def no_engine(pil, lang):
        raise ModuleNotFoundError("No module named 'pytesseract'")

    monkeypatch.setattr(pdf2xlsx, "ocr_words", no_engine)
    monkeypatch.setattr(sys, "argv", ["pdf2xlsx", str(ROOT / "examples" / "census-2024-tables.pdf"),
                                      str(tmp_path / "scan.xlsx"), "--ocr", "force", "--pages", "1"])
    assert pdf2xlsx.main() == 2
    assert "no OCR engine is installed" in capsys.readouterr().err
    assert not (tmp_path / "scan.xlsx").exists()
