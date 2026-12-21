"""Feed browser word boxes (words.json) into ocr_tables(words=...) and score the grid against truth.json."""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from PIL import Image
import pdf2xlsx

words = json.load(open(HERE / "words.json"))
truth = json.load(open(HERE / "truth.json"))
pil = Image.open(HERE / "scan-fin-deskewed.png").convert("RGB")
tables = pdf2xlsx.ocr_tables(pil, "kor+eng", words=words)
grid = tables[0]["grid"] if tables else []
for row in grid:
    print(row)
flat_t = [c for r in truth for c in r]
flat_g = [c for r in grid for c in r]
same_shape = len(grid) == len(truth) and all(len(r) == len(truth[0]) for r in grid)
exact = sum(a == b for a, b in zip(flat_t, flat_g)) if same_shape else 0
loose = sum(a.replace(" ", "") == b.replace(" ", "") for a, b in zip(flat_t, flat_g)) if same_shape else 0
print(f"shape {'ok' if same_shape else 'WRONG'}; exact cells {exact}/{len(flat_t)}; ignoring spaces {loose}/{len(flat_t)}")
