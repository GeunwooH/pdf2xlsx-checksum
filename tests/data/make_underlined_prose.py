"""Build tests/data/underlined-prose.pdf: an underlined heading over two columns of prose (no amounts).

Needs reportlab (not a runtime dependency): pip install reportlab
"""
import sys
from pathlib import Path

from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle

rl_config.invariant = 1
rows = [["Population in the capital area", "Rising"], ["", "[By region]"],
        ["Capital and central regions grew,", ""], ["southern regions fell", ""],
        ["Households living in apartments", "[Household types]"]]
out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("underlined-prose.pdf")
table = Table(rows, colWidths=[250, 200])
table.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, 0), 0.7, colors.black)]))
SimpleDocTemplate(str(out), pagesize=A4).build([table])
