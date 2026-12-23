"""Build tests/data/bracketed-secondary.pdf: a ruled statistics table whose rate column prints a seasonally
adjusted rate in brackets after the rate ("2.8 (2.9)"), with the page note that says so, like Statistics Korea
tables. The brackets are a second value, not an accounting negative.

Needs reportlab (not a runtime dependency): pip install reportlab
"""
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

rl_config.invariant = 1
rows = [["Period", "Labor force", "Employed", "Unemployment rate (%)"],
        ["2024", "29,399", "28,576", "2.8"],
        ["2025", "29,599", "28,769", "2.8"],
        ["2025.1/4", "29,196", "28,215", "3.4 (2.8)"],
        ["2/4", "29,890", "29,046", "2.8 (2.7)"],
        ["3/4", "29,927", "29,184", "2.5 (2.7)"],
        ["4/4", "29,384", "28,631", "2.6 (2.9)"]]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("bracketed-secondary.pdf")
table = Table(rows, colWidths=[80, 90, 90, 130])
table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
note = Paragraph("Note: the value in parentheses is the seasonally adjusted unemployment rate.",
                 getSampleStyleSheet()["Normal"])
SimpleDocTemplate(str(out), pagesize=A4).build([table, Spacer(1, 12), note])
