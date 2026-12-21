"""Build examples/unruled-statement.pdf: a bank-statement layout with no cell lines (issue #6).

One rule under the header, rows aligned by position only, a title line above and a footer below.
Needs reportlab (not a runtime dependency): pip install reportlab
"""
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle

rl_config.invariant = 1
pdfmetrics.registerFont(UnicodeCIDFont("HYSMyeongJo-Medium"))
FONT = "HYSMyeongJo-Medium"

ROWS = [["거래일자", "적요", "출금", "입금", "잔액"]]
balance = 1_000_000
for day, memo, out_amt, in_amt in [
    ("2026-11-01", "급여 입금", 0, 3_200_000),
    ("2026-11-02", "카드 대금", 412_300, 0),
    ("2026-11-05", "관리비", 187_450, 0),
    ("2026-11-09", "이자", 0, 1_204),
    ("2026-11-12", "통신요금 자동이체", 65_890, 0),
    ("2026-11-15", "이체 홍길동", 300_000, 0),
    ("2026-11-20", "환불", 0, 12_000),
    ("2026-11-28", "보험료", 98_000, 0),
]:
    balance += in_amt - out_amt
    ROWS.append([day, memo, f"{out_amt:,}" if out_amt else "", f"{in_amt:,}" if in_amt else "", f"{balance:,}"])

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("unruled-statement.pdf")
title = ParagraphStyle("t", fontName=FONT, fontSize=12)
table = Table(ROWS, colWidths=[80, 150, 80, 80, 90])
table.setStyle(TableStyle([
    ("FONTNAME", (0, 0), (-1, -1), FONT),
    ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
    ("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black),
]))
foot = ParagraphStyle("f", fontName=FONT, fontSize=8)
SimpleDocTemplate(str(out), pagesize=A4).build([
    Paragraph("거래내역 조회 (2026-11-01 ~ 2026-11-30)", title), Spacer(1, 12), table, Spacer(1, 18),
    Paragraph("이 문서는 테스트용 합성 자료입니다. 계좌번호 123-456-789012", foot),
])
