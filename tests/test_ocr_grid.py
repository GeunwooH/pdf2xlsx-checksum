import importlib.util
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pdf2xlsx", ROOT / "pdf2xlsx.py")
pdf2xlsx = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pdf2xlsx)


def ruled_page(rule_gray):
    img = Image.new("RGB", (1200, 900), "white")
    d = ImageDraw.Draw(img)
    xs, ys = [100, 400, 700, 1000], [200, 260, 320, 380]
    for y in ys:
        d.line([(xs[0], y), (xs[-1], y)], fill=(rule_gray,) * 3, width=3)
    for x in xs:
        d.line([(x, ys[0]), (x, ys[-1])], fill=(rule_gray,) * 3, width=3)
    for r, y in enumerate(ys[:-1]):
        for c, x in enumerate(xs[:-1]):
            d.rectangle([x + 20, y + 22, x + 80, y + 38], fill="black")
    words = [{"x0": x + 20, "x1": x + 120, "top": y + 15, "bottom": y + 45, "text": f"{r}{c}"}
             for r, y in enumerate(ys[:-1]) for c, x in enumerate(xs[:-1])]
    return img, words


def grid(rule_gray, monkeypatch):
    img, words = ruled_page(rule_gray)
    monkeypatch.setattr(pdf2xlsx, "ocr_words", lambda pil, lang: words)
    return [t["grid"] for t in pdf2xlsx.ocr_tables(img, "eng")]


def test_ocr_grid_dark_rules(monkeypatch):
    assert grid(40, monkeypatch) == [[["00", "01", "02"], ["10", "11", "12"], ["20", "21", "22"]]]


def test_ocr_grid_light_gray_rules(monkeypatch):
    assert grid(190, monkeypatch) == [[["00", "01", "02"], ["10", "11", "12"], ["20", "21", "22"]]]


def test_ocr_tables_uses_given_words_without_native_ocr(monkeypatch):
    img, words = ruled_page(40)

    def fail(pil, lang):
        raise AssertionError("ocr_words must not be called when words= is given")

    monkeypatch.setattr(pdf2xlsx, "ocr_words", fail)
    tables = pdf2xlsx.ocr_tables(img, "eng", words=words)
    assert [t["grid"] for t in tables] == [[["00", "01", "02"], ["10", "11", "12"], ["20", "21", "22"]]]
