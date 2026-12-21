# 브라우저 OCR 베타: 복사본·사진 모양 쪽 측정 / photo-page bench

ACCURACY.md의 「브라우저 데모 OCR 베타: 복사본·휴대폰 사진 모양 5쪽」 표를 다시 만드는 스크립트입니다.

```sh
python make_photos.py <src dir> photos          # gi/ibk25/ibk26/khs/census.pdf -> photos/*-{copy,photo,clean,text}.pdf
for f in photos/*-text.pdf; do b=$(basename "$f" -text.pdf); python ../../pdf2xlsx.py "$f" truth/$b.xlsx --ocr off; done
bun measure-photos.ts <data-portfolio checkout> photos out webkit gi-copy.pdf gi-clean.pdf ...
BACKEND=chrome bun measure-photos.ts <data-portfolio checkout> photos out chrome gi-copy.pdf ...
python score_photos.py out truth webkit
python make_variants.py photos gi-copy ...      # preprocessing candidates (not adopted)
```

`measure-photos.ts` serves the demo locally, ticks the OCR beta and calls the page's own `useFile()`, so the
browser code path is the one users get. Needs Bun 1.4+ (`Bun.WebView`; `BACKEND=chrome` uses installed Chrome).
