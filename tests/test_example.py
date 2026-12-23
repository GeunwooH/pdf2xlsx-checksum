import os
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
        ("T01_p1", 206, 206, "OK"),
        ("T02_p2", 351, 351, "OK"),
    ]



def test_output_path_outside_console_codepage_still_succeeds(tmp_path):
    # Windows consoles and redirected output often use cp1252/cp949; a Korean output name must not crash after saving.
    out = tmp_path / "인구 통계.xlsx"
    run = subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "census-2024-tables.pdf"), str(out)],
        capture_output=True, env={**os.environ, "PYTHONIOENCODING": "cp1252"},
    )
    assert run.returncode == 0, run.stderr.decode("cp1252", "replace")
    assert b"check_ok=2/2" in run.stdout
    assert out.exists()


def test_hard_cases_keep_ids_wrapped_text_and_negatives(tmp_path):
    out = tmp_path / "hard.xlsx"
    run = subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "hard-cases.pdf"), str(out)],
        capture_output=True, text=True, check=True,
    )
    assert "check_ok=1/1" in run.stdout
    rows = list(openpyxl.load_workbook(out)["T01_p1"].iter_rows(values_only=True))
    assert rows == [
        ("ID", "Item", "Qty", "Amount"),
        ("00123", "Steel bolt M8, zinc plated, long description that wraps onto a second line", 1200, 4560000),
        ("00045", "Nut", 30, -12000),
        ("01000", "Washer", 7, 1050),
        ("00007", "Total", 1237, 4550050),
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
    assert parse_number("(2.9)", paren_negative=False) == (2.9, False)
    assert parse_number("-2.9", paren_negative=False) == (-2.9, False)


def test_bracketed_secondary_value_stays_positive(tmp_path):
    # Statistics Korea prints the seasonally adjusted rate in brackets after the rate ("2.8 (2.9)"); the page note
    # says so. Before the fix the split column read -2.9 and the checksum still said OK.
    out = tmp_path / "rate.xlsx"
    run = subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "tests" / "data" / "bracketed-secondary.pdf"), str(out)],
        capture_output=True, text=True, check=True,
    )
    assert "check_ok=1/1" in run.stdout
    rows = list(openpyxl.load_workbook(out)["T01_p1"].iter_rows(min_row=4, values_only=True))
    assert [r[3:] for r in rows] == [(3.4, 2.8), (2.8, 2.7), (2.5, 2.7), (2.6, 2.9)]


def test_bracket_secondary_needs_note_and_value_pair():
    sys.path.insert(0, str(ROOT))
    from pdf2xlsx import bracket_secondary_values

    note = "주: 2) 실업자/경제활동인구×100, ( )내는 계절조정 실업률"
    paired = [["2025.1/4", "3.4 (2.8)"], ["2/4", "2.8 (2.7)"]]
    assert bracket_secondary_values(note, paired)
    # Without the note, or with only a lone accounting negative, brackets keep meaning negative.
    assert not bracket_secondary_values("(단위: 천원)", paired)
    assert not bracket_secondary_values(note, [["Nut", "30", "(12,000)"]])


def test_table_box_starting_with_a_data_row_keeps_numbers():
    # Statistics Korea PDFs draw the header in its own box, so the next box starts with
    # "C. 제조업 537,580 504,728 -32,852 -6.1"; that row was written as text like a header.
    sys.path.insert(0, str(ROOT))
    from openpyxl import Workbook
    from pdf2xlsx import write_table

    ws = Workbook().active
    grid = [[None, "C. 제조업", "537,580", "504,728", "-32,852", "-6.1"],
            [None, "금형 제조업", "14,520", "13,328", "-1,192", "-8.2"]]
    nums, _ = write_table(ws, {"grid": grid, "merges": []})
    assert [c.value for c in ws[1]][2:] == [537580, 504728, -32852, -6.1]
    assert len(nums) == 8
    # A header of years stays a header.
    ws = Workbook().active
    write_table(ws, {"grid": [[None, "2023", "2024"], ["계", "1,000", "1,200"]], "merges": []})
    assert [c.value for c in ws[1]] == [None, "2023", "2024"]


def test_control_characters_between_words_do_not_crash():
    # A real invoice PDF put \x01 between words ("A4\x01복사용지\x0180g"); openpyxl refused the cell
    # and the whole conversion crashed with IllegalCharacterError.
    sys.path.insert(0, str(ROOT))
    from openpyxl import Workbook
    from pdf2xlsx import write_table

    ws = Workbook().active
    write_table(ws, {"grid": [["품명", "수량"], ["A4\x01복사용지\x0180g", "10"]], "merges": []})
    assert [c.value for c in ws[2]] == ["A4 복사용지 80g", 10]

def test_number_split_by_space_before_comma():
    # Some PDFs (e.g. bid-result tables) render "1,850,582" as "1 ,850,582" or as two words "1" ",850,582".
    sys.path.insert(0, str(ROOT))
    from pdf2xlsx import numeric_tokens, parse_number

    assert parse_number("1 ,850,582") == (1850582, False)
    assert parse_number("12, 345") == (12345, False)
    assert numeric_tokens(["1", ",850,582", "7"]) == [1850582, 7]
    assert numeric_tokens(["3", "1,234"]) == [3, 1234]


def test_number_split_by_touching_space_is_joined():
    # Census Bureau PDFs draw "412.6" as "4", a space and "12.6" with the glyphs touching (gap -0.08 pt);
    # pdfplumber splits on the space, so the cell became the text "4 12.6" while the checksum still said OK.
    sys.path.insert(0, str(ROOT))
    from pdf2xlsx import join_touching_numbers

    def w(text, x0, x1, top=404.0):
        return {"text": text, "x0": x0, "x1": x1, "top": top, "bottom": top + 7.7}

    words = [w("51.2", 236.0, 250.6), w("4", 265.8, 269.7), w("12.6", 269.6, 284.9), w("1", 300.1, 304.0), w("2", 319.0, 322.9)]
    assert [x["text"] for x in join_touching_numbers(words)] == ["51.2", "412.6", "1", "2"]
    # A real gap, a different line, or a non-number join stays apart.
    assert [x["text"] for x in join_touching_numbers([w("4", 265.8, 269.7), w("12.6", 273.0, 288.3)])] == ["4", "12.6"]
    assert [x["text"] for x in join_touching_numbers([w("4", 265.8, 269.7), w("12.6", 269.6, 284.9, top=420.0)])] == ["4", "12.6"]
    assert [x["text"] for x in join_touching_numbers([w("Total", 240.0, 260.0), w("12.6", 260.1, 275.4)])] == ["Total", "12.6"]
    # Statistics Korea tables draw "3.7" as "3" and ".7" at the same x (gap 0); the cell stayed the text "3 .7".
    assert [x["text"] for x in join_touching_numbers([w("3", 484.0, 488.9), w(".7", 488.9, 495.0)])] == ["3.7"]
    assert [x["text"] for x in join_touching_numbers([w("3", 484.0, 488.9), w(".7", 492.0, 498.0)])] == ["3", ".7"]


def test_row_label_column_without_outer_border_is_kept(tmp_path):
    out = tmp_path / "census.xlsx"
    subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "census-2024-tables.pdf"), str(out)],
        check=True, capture_output=True,
    )
    ws = openpyxl.load_workbook(out)["T01_p1"]
    first_col = [r[0] for r in ws.iter_rows(values_only=True)]
    assert "1949년" in first_col and "2024년R" in first_col


def test_stacked_row_labels_stay_on_their_rows(tmp_path):
    out = tmp_path / "census.xlsx"
    subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "census-2024-tables.pdf"), str(out)],
        check=True, capture_output=True,
    )
    ws = openpyxl.load_workbook(out)["T02_p2"]
    first = {}
    for r in ws.iter_rows(values_only=True):
        if r[1] and r[1] not in first:
            first[r[1]] = r[2]
    assert first["0~9세"] == 3342
    assert first["90세 이상"] is not None


def test_single_sheet_stacks_tables_and_keeps_counts(tmp_path):
    out = tmp_path / "one.xlsx"
    subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "census-2024-tables.pdf"), str(out), "--single-sheet"],
        check=True, capture_output=True,
    )
    wb = openpyxl.load_workbook(out)
    assert wb.sheetnames == ["검산", "표"]
    ws = wb["표"]
    numbers = sum(isinstance(v, (int, float)) for row in ws.iter_rows(values_only=True) for v in row)
    assert numbers == 206 + 351
    first_col = [r[0] for r in ws.iter_rows(values_only=True)]
    assert "T01_p1 (1쪽)" in first_col and "T02_p2 (2쪽)" in first_col


def test_title_box_note(tmp_path):
    sys.path.insert(0, str(ROOT))
    from pdf2xlsx import looks_like_title_box

    header_box = [["재 무", "상 태 표"], ["제 26(당) 기", "2025년 12월 31일 현재"], ["브이피 주식회사", "(단위 : 원)"]]
    assert looks_like_title_box(header_box, [])
    assert not looks_like_title_box(header_box, [1970299621])

    out = tmp_path / "census.xlsx"
    subprocess.run(
        [sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "examples" / "census-2024-tables.pdf"), str(out)],
        check=True, capture_output=True,
    )
    ws = openpyxl.load_workbook(out)["검산"]
    assert ws.cell(row=1, column=14).value == "참고"
    assert [r[13] for r in ws.iter_rows(min_row=2, values_only=True)] == [None, None]


def test_templates_build_with_match_formulas(tmp_path):
    import shutil

    shutil.copy(ROOT / "templates" / "build_templates.py", tmp_path)
    subprocess.run([sys.executable, str(tmp_path / "build_templates.py")], check=True, capture_output=True)
    for name, ok_word in (("checksum-template-ko.xlsx", "확인 필요"), ("checksum-template-en.xlsx", "CHECK")):
        ws = openpyxl.load_workbook(tmp_path / name).worksheets[0]
        assert ws["F2"].value == f'=IF(B2="","",IF(B2=D2,"OK","{ok_word}"))'
        assert ws["C52"].value == "=SUM(C2:C51)"


def test_shipped_templates_are_committed():
    for name in ("checksum-template-ko.xlsx", "checksum-template-en.xlsx"):
        ws = openpyxl.load_workbook(ROOT / "templates" / name).worksheets[0]
        assert ws["G52"].value.startswith("=IF(ROUND(C52,2)=ROUND(E52,2)")


def test_version_matches_package_metadata():
    import re as _re

    out = subprocess.run([sys.executable, str(ROOT / "pdf2xlsx.py"), "--version"], capture_output=True, text=True, check=True).stdout
    meta = _re.search(r'^version = "([^"]+)"', (ROOT / "pyproject.toml").read_text(), _re.M).group(1)
    assert out.strip() == f"pdf2xlsx {meta}"


def test_cli_rejects_empty_and_non_pdf_inputs_with_plain_error(tmp_path):
    for name, contents in (("empty.pdf", b""), ("not-a-pdf.pdf", b"this is not a PDF")):
        source = tmp_path / name
        source.write_bytes(contents)
        out = tmp_path / "out.xlsx"
        run = subprocess.run(
            [sys.executable, str(ROOT / "pdf2xlsx.py"), str(source), str(out)],
            capture_output=True, text=True,
        )
        assert run.returncode == 2
        assert "cannot read input PDF" in run.stderr
        assert "Traceback" not in run.stderr
        assert not out.exists()


def test_unruled_statement_needs_flag_and_keeps_every_amount(tmp_path):
    # Two header rows on a grey box, one rule under them, 70 rows with no cell lines that run onto
    # page 2 without a repeated header, one wrapped memo (#6).
    pdf = ROOT / "examples" / "unruled-statement.pdf"
    out = tmp_path / "plain.xlsx"
    run = subprocess.run([sys.executable, str(ROOT / "pdf2xlsx.py"), str(pdf), str(out), "--ocr", "off"],
                         capture_output=True, text=True, check=True)
    assert "tables=0" in run.stdout

    out = tmp_path / "unruled.xlsx"
    run = subprocess.run([sys.executable, str(ROOT / "pdf2xlsx.py"), str(pdf), str(out), "--ocr", "off", "--unruled"],
                         capture_output=True, text=True, check=True)
    assert "tables=2 check_ok=2/2" in run.stdout
    wb = openpyxl.load_workbook(out)
    head = ("거래일자", "적요", "출금", "입금", "잔액", "거래점")
    pages = [list(wb[name].iter_rows(values_only=True)) for name in ("T01_p1", "T02_p2")]
    assert [p[0] for p in pages] == [head, head]
    rows = pages[0][1:] + pages[1][1:]
    assert len(rows) == 70 and rows[0] == ("2026-11-01", "편의점", 53800, None, 1196200, "모바일")
    assert pages[1][1] == ("2026-11-15", "이체 홍길동", None, 1443660, 6528030, "인터넷")
    assert rows[-1] == ("2026-11-29", "배달", 313880, None, 16809760, "모바일")
    assert sum(r[2] or 0 for r in rows) == 11676180 and sum(r[3] or 0 for r in rows) == 27235940
    # A memo wrapped onto a second line stays in its own row instead of becoming an extra row.
    assert ("2026-11-02", "카드대금 (12월 결제분, 할부 3개월 중 2회차)", 179710, None, 3870670, "모바일") in rows


def test_unruled_skips_underlined_prose(tmp_path):
    # Press releases underline a heading and then set two columns of prose and chart captions;
    # those line up too, but rows without amounts are not a statement (tests/data/underlined-prose.pdf,
    # built by tests/data/make_underlined_prose.py).
    out = tmp_path / "prose.xlsx"
    run = subprocess.run([sys.executable, str(ROOT / "pdf2xlsx.py"), str(ROOT / "tests" / "data" / "underlined-prose.pdf"),
                          str(out), "--ocr", "off", "--unruled"], capture_output=True, text=True, check=True)
    assert "tables=0" in run.stdout
