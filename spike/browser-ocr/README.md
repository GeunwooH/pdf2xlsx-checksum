# Browser OCR spike (issue #1) — not for merge

Question: can the browser demo OCR a scanned page without uploading it, and feed the result into the
existing grid code through an optional `words=` argument of `ocr_tables()`?

## Files

- `make_scan.py` — synthetic scanned page: ruled 4×8 income statement (Korean labels, numbers with
  thousands separators), rotated 0.6°, salt noise, slight blur, A4 at 200 dpi. Writes `scan-fin.png`,
  `scan-fin-deskewed.png` (after `pdf2xlsx.deskew`) and `truth.json`.
- `index.html` — Tesseract.js 7 (WebAssembly) with `kor+eng` traineddata served from the same origin
  (no third-party CDN, no upload). Ruling lines are erased on a canvas first, then words come back in the
  `ocr_words()` shape: `x0, x1, top, bottom, text` in page pixels.
- `measure.ts` — downloads the assets once into `.cache/` (git-ignored), serves the folder and runs the page
  in `Bun.WebView` three times; writes `words.json`.
- `grid.py` — `ocr_tables(page, "kor+eng", words=words)` and a cell-by-cell score against `truth.json`.

```
python spike/browser-ocr/make_scan.py
bun spike/browser-ocr/measure.ts
python spike/browser-ocr/grid.py
```

## Result (2026-12-21, M4 Mac, system WebKit via Bun.WebView, warm local server)

| | value |
|---|---|
| worker + `kor+eng` load | 277–296 ms per run (assets from local disk; first visit over the network adds the download below) |
| recognize one A4 page, 200 dpi | 470–572 ms |
| numeric cells exact (word tokens) | 21/21 |
| grid from `ocr_tables(words=...)` | 8×4, same shape as the truth |
| cells exact, raw Tesseract words | 24/32 (the 8 misses are Korean labels split per syllable, e.g. `매 출 총 이익`) |
| cells exact, after joining adjacent Hangul-only words (gap < half a glyph height) | 30/32 (left: `2024 년`, `2025 년` — digit + Hangul) |
| cells exact ignoring spaces | 32/32 |
| without erasing ruling lines | 1/32 cell tokens — the line-erase step is required |
| `kor` only (no `eng`) | 18/21 numeric cells, load 148 ms |

Harder variant (not committed; same script with rotation 1.5°, 3× salt noise, blur 1.0, downscaled to 75 % and back up): same result, 30/32 exact cells, 32/32 ignoring spaces, numbers 21/21, recognize 498 ms.

Download cost for a first visit: `tesseract.min.js` 63 KB + `worker.min.js` 111 KB + one core build
(`tesseract-core-simd-lstm.wasm.js`, ~3.9 MB) + `kor.traineddata.gz` 6.9 MB + `eng.traineddata.gz` 10.9 MB
≈ 22 MB, so it must load only when a scanned page is found and the user opts in.

Not measured here: real scans (photocopies, phone photos), multi-page timing, Chrome/Firefox/mobile Safari.
This is one synthetic page; it shows feasibility, not production accuracy.
