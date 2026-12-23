"""Build tests/data/ruled-and-unruled.pdf: one small ruled table, then a yearly table set without any cell lines
under it (like a local statistics yearbook where only the first table on the page has rules). pdf2xlsx finds the
ruled table only; the 30 unruled rows must not let the checksum say OK. Synthetic numbers.

Needs reportlab (not a runtime dependency): pip install reportlab
"""
import random
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Spacer, Table, TableStyle

rl_config.invariant = 1
random.seed(20261223)
ruled = [["Year", "Households", "Population"], ["2024", "12,410", "30,112"], ["2025", "12,388", "29,870"]]
unruled = [["Village", "Households", "Total", "Male", "Female"]]
for i in range(30):
    m, f = random.randrange(80, 900), random.randrange(80, 900)
    unruled.append([f"Village {i + 1}", f"{random.randrange(60, 700):,}", f"{m + f:,}", f"{m:,}", f"{f:,}"])
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("ruled-and-unruled.pdf")
t1 = Table(ruled, colWidths=[80, 90, 90])
t1.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
t2 = Table(unruled, colWidths=[90, 80, 70, 70, 70])
t2.setStyle(TableStyle([("ALIGN", (1, 1), (-1, -1), "RIGHT"), ("FONTSIZE", (0, 0), (-1, -1), 9)]))
SimpleDocTemplate(str(out), pagesize=A4).build([t1, Spacer(1, 18), t2])
