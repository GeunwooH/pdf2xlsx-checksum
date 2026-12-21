"""Preprocessing candidates tried on the photo pages (none adopted; see ACCURACY.md).

flat: divide by a blurred max-filtered background (removes shadows), then stretch contrast.
desk: deskew over +-5 degrees (pdf2xlsx.deskew searches +-2).
both: flat, then desk.
adapt: adaptive threshold, black where darker than 0.88 x the 15 px box-blurred neighbourhood.

usage: python make_variants.py <photos dir> <tag> [tag ...]   (reads <tag>.pdf, writes <tag>~<variant>.pdf)
"""
import io
import sys
from pathlib import Path

import numpy as np
import pdfplumber
from PIL import Image, ImageFilter


def page_image(path):
    with pdfplumber.open(path) as pdf:
        page = pdf.pages[0]
        im = max(page.images, key=lambda m: m["width"] * m["height"])
        pil = Image.open(io.BytesIO(im["stream"].get_rawdata()))
        dpi = pil.width / (float(im["width"]) / 72)
        target = min(max(dpi, 200), 300)
        return pil.resize((round(pil.width * target / dpi), round(pil.height * target / dpi)), Image.Resampling.LANCZOS).convert("L")


def flatten(g):
    small = g.resize((g.width // 8, g.height // 8), Image.Resampling.BOX)
    bg = small.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(3)).resize(g.size, Image.Resampling.BILINEAR)
    a = np.asarray(g, float) / np.maximum(np.asarray(bg, float), 1) * 255
    lo = np.percentile(a, 1)
    return Image.fromarray(np.clip((a - lo) / max(255 - lo, 1) * 255, 0, 255).astype(np.uint8))


def wide_deskew(g):
    small = g.resize((g.width // 4, g.height // 4))
    best, best_score = 0.0, -1.0
    for a in np.arange(-5.0, 5.01, 0.1):
        score = float(np.var((np.asarray(small.rotate(a, fillcolor=255)) < 160).sum(axis=1)))
        if score > best_score:
            best, best_score = float(a), score
    return g.rotate(best, resample=Image.Resampling.BICUBIC, fillcolor=255) if abs(best) > 0.05 else g


def adaptive(g, radius=15, k=0.88):
    mean = np.asarray(g.filter(ImageFilter.BoxBlur(radius)), float)
    return Image.fromarray(np.where(np.asarray(g, float) < mean * k, 0, 255).astype(np.uint8))


VARIANTS = {"flat": flatten, "desk": wide_deskew, "both": lambda g: wide_deskew(flatten(g)), "adapt": adaptive}

if __name__ == "__main__":
    root = Path(sys.argv[1])
    for tag in sys.argv[2:]:
        g = page_image(root / f"{tag}.pdf")
        for name, fn in VARIANTS.items():
            fn(g).save(root / f"{tag}~{name}.pdf", resolution=200, quality=90)
