"""Build ruled-statement.pdf: a synthetic 90-row bank statement with full cell lines over 3 pages.

Two merged header rows repeated on every page and a total row. Synthetic data, not a real account.
Needs reportlab (not a runtime dependency): pip install reportlab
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
random.seed(20261221)

rows: list[list] = [["거래일자", "적요", "거래금액", "", "잔액", "거래점"], ["", "", "출금", "입금", "", ""]]
balance, total_out, total_in = 1_250_000, 0, 0
memos = ["급여", "카드대금", "관리비", "이체 홍길동", "통신요금", "보험료", "이자", "편의점", "주유", "배달"]
for i in range(90):
    day = f"2026-11-{1 + i * 29 // 90:02d}"
    if random.random() < 0.35:
        amount = random.randrange(50_000, 3_500_000, 10)
        balance += amount
        total_in += amount
        rows.append([day, random.choice(["급여", "이체 홍길동", "이자"]), "", f"{amount:,}", f"{balance:,}", "인터넷"])
    else:
        amount = random.randrange(1_000, 400_000, 10)
        balance -= amount
        total_out += amount
        rows.append([day, random.choice(memos), f"{amount:,}", "", f"{balance:,}", "모바일"])
rows.append(["합계", "", f"{total_out:,}", f"{total_in:,}", f"{balance:,}", ""])

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("ruled-statement.pdf")
style = ParagraphStyle("k", fontName=FONT, fontSize=12)
table = Table(rows, repeatRows=2, colWidths=[70, 110, 75, 75, 85, 55])
table.setStyle(TableStyle([
    ("FONT", (0, 0), (-1, -1), FONT, 9), ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
    ("SPAN", (0, 0), (0, 1)), ("SPAN", (1, 0), (1, 1)), ("SPAN", (2, 0), (3, 0)),
    ("SPAN", (4, 0), (4, 1)), ("SPAN", (5, 0), (5, 1)),
    ("ALIGN", (2, 2), (4, -1), "RIGHT"), ("BACKGROUND", (0, 0), (-1, 1), colors.lightgrey),
]))
SimpleDocTemplate(str(out), pagesize=A4).build([
    Paragraph("거래내역 조회 (합성 자료, 실제 계좌 아님)", style), Spacer(1, 8),
    Paragraph("계좌 123-456-789012 / 조회기간 2026-11-01 ~ 2026-11-30", style), Spacer(1, 8), table,
])
print(out, total_out, total_in, balance)
