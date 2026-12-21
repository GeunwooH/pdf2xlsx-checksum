"""Build examples/unruled-statement.pdf: a bank-statement layout with no cell lines (issue #6).

Two header rows on a grey box with one rule under them, 70 rows aligned by position only
that run onto a second page without a repeated header (one memo wraps onto a second line), a title and an account line above. Needs reportlab (not a runtime dependency): pip install reportlab
"""
import random
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

rl_config.invariant = 1
pdfmetrics.registerFont(UnicodeCIDFont("HYSMyeongJo-Medium"))
FONT = "HYSMyeongJo-Medium"
random.seed(6)

rows: list[list] = [["거래일자", "적요", "거래금액", "", "잔액", "거래점"], ["", "", "출금", "입금", "", ""]]
balance = 1_250_000
wrap = ParagraphStyle("memo", fontName=FONT, fontSize=9, leading=11)
memos = ["급여", "카드대금", "관리비", "이체 홍길동", "통신요금", "보험료", "이자", "편의점", "주유", "배달"]
for i in range(70):
    day = f"2026-11-{1 + i * 29 // 70:02d}"
    if random.random() < 0.35:
        amount = random.randrange(50_000, 3_500_000, 10)
        balance += amount
        rows.append([day, random.choice(["급여", "이체 홍길동", "이자"]), "", f"{amount:,}", f"{balance:,}", "인터넷"])
    else:
        amount = random.randrange(1_000, 400_000, 10)
        balance -= amount
        memo = random.choice(memos)
        if i == 4:
            memo = Paragraph("카드대금 (12월 결제분, 할부 3개월 중 2회차)", wrap)
        rows.append([day, memo, f"{amount:,}", "", f"{balance:,}", "모바일"])

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("unruled-statement.pdf")
style = ParagraphStyle("k", fontName=FONT, fontSize=12)
table = Table(rows, colWidths=[70, 110, 75, 75, 85, 55])
table.setStyle(TableStyle([
    ("FONT", (0, 0), (-1, -1), FONT, 9),
    ("LINEBELOW", (0, 1), (-1, 1), 0.5, colors.black),
    ("SPAN", (0, 0), (0, 1)), ("SPAN", (1, 0), (1, 1)), ("SPAN", (2, 0), (3, 0)),
    ("SPAN", (4, 0), (4, 1)), ("SPAN", (5, 0), (5, 1)),
    ("ALIGN", (2, 2), (4, -1), "RIGHT"), ("VALIGN", (0, 2), (-1, -1), "TOP"), ("BACKGROUND", (0, 0), (-1, 1), colors.lightgrey),
]))
SimpleDocTemplate(str(out), pagesize=A4).build([
    Paragraph("거래내역 조회 (합성 자료, 실제 계좌 아님)", style), Spacer(1, 8),
    Paragraph("계좌 123-456-789012 / 조회기간 2026-11-01 ~ 2026-11-30", style), Spacer(1, 8), table,
])
