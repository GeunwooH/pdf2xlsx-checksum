"""Build the blank checksum templates in templates/ (KR and EN).

usage: python templates/build_templates.py
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

HERE = Path(__file__).resolve().parent
THIN = Side(style="thin", color="D0D5DD")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEAD = PatternFill("solid", fgColor="E8F0E9")
GOOD = PatternFill("solid", fgColor="D9F2DF")
BAD = PatternFill("solid", fgColor="FDE2E1")
ROWS = 50

TEXT = {
    "ko": {
        "file": "checksum-template-ko.xlsx",
        "sheet": "검산",
        "head": ["원본 (파일 / 쪽 / 표)", "원본 행 수", "원본 합계", "결과 행 수", "결과 합계", "행 수 일치", "합계 일치"],
        "ok": "OK",
        "bad": "확인 필요",
        "total": "전체",
        "guide": "사용법",
        "notes": [
            "1. 원본(PDF 쪽, CSV 파일, 시트)마다 한 줄씩 적습니다.",
            "2. B·C열에 원본의 행 수와 금액 합계를, D·E열에 엑셀로 옮긴 결과의 행 수와 합계를 적습니다.",
            "3. F·G열은 자동으로 OK 또는 확인 필요가 됩니다. 합계는 소수 둘째 자리까지 비교합니다.",
            "4. 맨 아래 '전체' 줄은 모든 원본과 결과를 더해 한 번 더 비교합니다.",
            "5. '확인 필요'가 나온 줄만 원본과 대조하면 됩니다.",
            "자동 변환 도구: https://github.com/GeunwooH/pdf2xlsx-checksum",
        ],
    },
    "en": {
        "file": "checksum-template-en.xlsx",
        "sheet": "Checksum",
        "head": ["Source (file / page / table)", "Rows in source", "Total in source", "Rows in result", "Total in result", "Row match", "Total match"],
        "ok": "OK",
        "bad": "CHECK",
        "total": "All",
        "guide": "How to use",
        "notes": [
            "1. One line per source (PDF page, CSV file, sheet).",
            "2. Columns B-C: row count and amount total in the source. D-E: the same in your converted result.",
            "3. Columns F-G turn OK or CHECK by themselves. Totals are compared to 2 decimals.",
            "4. The 'All' line at the bottom compares the grand totals once more.",
            "5. Only lines marked CHECK need to be compared with the source.",
            "Automatic conversion tool: https://github.com/GeunwooH/pdf2xlsx-checksum",
        ],
    },
}


def build(lang):
    t = TEXT[lang]
    wb = Workbook()
    ws = wb.create_sheet(str(t["sheet"]))
    wb.remove(wb.worksheets[0])
    ws.append(t["head"])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = HEAD
        c.border = BORDER
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ok, bad = t["ok"], t["bad"]
    for r in range(2, ROWS + 2):
        ws.cell(row=r, column=6, value=f'=IF(B{r}="","",IF(B{r}=D{r},"{ok}","{bad}"))')
        ws.cell(row=r, column=7, value=f'=IF(C{r}="","",IF(ROUND(C{r},2)=ROUND(E{r},2),"{ok}","{bad}"))')
        for c in range(1, 8):
            ws.cell(row=r, column=c).border = BORDER
        for c in (3, 5):
            ws.cell(row=r, column=c).number_format = "#,##0.##"
    last, tr = ROWS + 1, ROWS + 2
    ws.cell(row=tr, column=1, value=t["total"]).font = Font(bold=True)
    for c, col in ((2, "B"), (3, "C"), (4, "D"), (5, "E")):
        ws.cell(row=tr, column=c, value=f"=SUM({col}2:{col}{last})").font = Font(bold=True)
    ws.cell(row=tr, column=6, value=f'=IF(B{tr}=D{tr},"{ok}","{bad}")')
    ws.cell(row=tr, column=7, value=f'=IF(ROUND(C{tr},2)=ROUND(E{tr},2),"{ok}","{bad}")')
    for c in range(1, 8):
        ws.cell(row=tr, column=c).border = BORDER
        ws.cell(row=tr, column=c).fill = HEAD
    rng = f"F2:G{tr}"
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{ok}"'], fill=GOOD))
    ws.conditional_formatting.add(rng, CellIsRule(operator="equal", formula=[f'"{bad}"'], fill=BAD))
    for col, w in zip("ABCDEFG", [34, 12, 16, 12, 16, 12, 12]):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "A2"
    g = wb.create_sheet(str(t["guide"]))
    for line in t["notes"]:
        g.append([line])
    g.column_dimensions["A"].width = 90
    wb.properties.creator = "pdf2xlsx-checksum"
    out = HERE / str(t["file"])
    wb.save(out)
    return out


if __name__ == "__main__":
    for lang in TEXT:
        print(build(lang))
