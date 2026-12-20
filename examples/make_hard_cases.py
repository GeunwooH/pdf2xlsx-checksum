"""Build examples/hard-cases.pdf: IDs with leading zeros, a wrapped cell, a negative in parentheses.

Needs reportlab (not a runtime dependency): pip install reportlab
"""
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle

rl_config.invariant = 1

ROWS = [
    ["ID", "Item", "Qty", "Amount"],
    ["00123", "Steel bolt M8, zinc plated, long description that wraps onto a second line", "1,200", "4,560,000"],
    ["00045", "Nut", "30", "(12,000)"],
    ["01000", "Washer", "7", "1,050"],
    ["00007", "Total", "1,237", "4,550,050"],
]

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("hard-cases.pdf")
style = getSampleStyleSheet()["Normal"]
data = [[Paragraph(c, style) if j == 1 and i else c for j, c in enumerate(r)] for i, r in enumerate(ROWS)]
table = Table(data, colWidths=[60, 220, 60, 90])
table.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.7, colors.black), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
SimpleDocTemplate(str(out), pagesize=A4).build([table])
