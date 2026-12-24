import importlib.util
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageDraw, ImageFont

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


def test_ocr_tables_tesseract_ruled_grid(monkeypatch):
    pytesseract = pytest.importorskip("pytesseract")

    try:
        pytesseract.get_tesseract_version()
        languages = pytesseract.get_languages(config="")
    except Exception as exc:
        pytest.skip(f"Tesseract is not available: {exc}")

    if not {"kor", "eng"}.issubset(languages):
        pytest.skip("Tesseract kor and eng traineddata are required")

    # Force ocr_words() to use the Tesseract fallback.
    monkeypatch.setitem(sys.modules, "ocrmac", None)

    img = Image.new("RGB", (1200, 900), "white")
    draw = ImageDraw.Draw(img)
    font = ImageFont.load_default(size=28)

    xs = [100, 400, 700, 1000]
    ys = [200, 260, 320, 380]

    for y in ys:
        draw.line(
            [(xs[0], y), (xs[-1], y)],
            fill="black",
            width=3,
        )

    for x in xs:
        draw.line(
            [(x, ys[0]), (x, ys[-1])],
            fill="black",
            width=3,
        )

    expected = [
        ["123", "456", "789"],
        ["234", "567", "890"],
        ["345", "678", "901"],
    ]

    for r, y in enumerate(ys[:-1]):
        for c, x in enumerate(xs[:-1]):
            draw.text(
                (x + 110, y + 18),
                expected[r][c],
                fill="black",
                font=font,
            )

    tables = pdf2xlsx.ocr_tables(img, "kor+eng")

    assert len(tables) == 1
    assert tables[0]["grid"] == expected
