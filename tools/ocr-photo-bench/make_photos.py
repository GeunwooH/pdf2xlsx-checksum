"""Make 5 'photocopy' / 'phone photo' style image-only PDFs (150 dpi) from public text PDFs.

usage: python make_photos.py <src dir> <out dir>
<src dir> holds gi.pdf, ibk25.pdf, ibk26.pdf, khs.pdf (public bid-result PDFs, 1 page each) and census.pdf
(2024 인구주택총조사 보도자료, page 14 is used). Writes <tag>-<copy|photo>.pdf (degraded), <tag>-clean.pdf
(same render, no damage) and <tag>-text.pdf (the original page, for the truth run with --ocr off).
"""
import sys, io, random
from pathlib import Path
import numpy as np, pypdfium2 as pdfium
from PIL import Image, ImageFilter, ImageOps
SRC = [  # (tag, pdf, page index, kind, angle, persp, shadow)
 ("gi", "gi.pdf", 0, "copy", 1.5, 0.0, 0.25),
 ("ibk25", "ibk25.pdf", 0, "photo", -2.5, 0.03, 0.45),
 ("ibk26", "ibk26.pdf", 0, "copy", -1.0, 0.0, 0.2),
 ("khs", "khs.pdf", 0, "photo", 3.5, 0.04, 0.5),
 ("census14", "census.pdf", 13, "photo", -4.0, 0.025, 0.4),
]
def coeffs(src, dst):
    m = []
    for (x, y), (u, v) in zip(dst, src):
        m += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]
    A = np.array(m, float); b = np.array([c for p in src for c in p], float)
    return np.linalg.solve(A, b).tolist()
def degrade(img, kind, angle, persp, shadow, rnd):
    g = img.convert("L")
    W, Hh = g.size
    if persp:
        d = persp
        dst = [(W*d*rnd.uniform(.5,1.5), Hh*d*.3), (W*(1-d*.4), 0), (W, Hh), (0, Hh*(1-d*.5))]
        g = g.transform((W, Hh), Image.Transform.PERSPECTIVE, coeffs([(0,0),(W,0),(W,Hh),(0,Hh)], dst), Image.Resampling.BICUBIC, fillcolor=235)
    g = g.rotate(angle, resample=Image.Resampling.BICUBIC, expand=False, fillcolor=235 if kind=="photo" else 255)
    a = np.asarray(g, float)
    yy, xx = np.mgrid[0:Hh, 0:W]
    # shadow: smooth light falloff from one corner (phone) or a dark band along the binding (copy)
    if kind == "photo":
        light = 1 - shadow * ((xx / W) * 0.6 + (yy / Hh) * 0.4)
        a = a * light * 0.92 + 8
    else:
        band = np.exp(-((xx - W*0.03) / (W*0.05))**2)
        a = a * (1 - shadow * band)
        a = np.where(a > 200, np.minimum(255, a + 15), a * 0.85)  # copier contrast
    a += np.random.default_rng(rnd.randrange(1<<30)).normal(0, 6 if kind=="photo" else 4, a.shape)
    g = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    g = g.filter(ImageFilter.GaussianBlur(0.8 if kind == "photo" else 0.5))
    buf = io.BytesIO(); g.save(buf, "JPEG", quality=55 if kind=="photo" else 70); buf.seek(0)
    return Image.open(buf).convert("L")
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
rnd = random.Random(1221)
for tag, pdf, pi, kind, angle, persp, shadow in SRC:
    doc = pdfium.PdfDocument(str(src / pdf))
    pdfium_page = doc[pi]
    clean = pdfium_page.render(scale=150/72).to_pil()
    clean.convert("L").save(out/f"{tag}-clean.pdf", resolution=150, quality=92)
    deg = degrade(clean, kind, angle, persp, shadow, rnd)
    deg.save(out/f"{tag}-{kind}.pdf", resolution=150, quality=90)
    deg.resize((deg.width//3, deg.height//3)).save(out/f"{tag}-{kind}-thumb.jpg", quality=70)
    # text-only page for the truth run
    nd = pdfium.PdfDocument.new(); nd.import_pages(doc, [pi]); nd.save(str(out/f"{tag}-text.pdf"))
    print(tag, kind, clean.size, angle, persp, shadow)
