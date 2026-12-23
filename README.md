# pdf2xlsx-checksum

PDF 안의 표를 깔끔한 엑셀(.xlsx)로 옮기고, **옮긴 숫자가 원문과 같은지 확인하는 `검산` 시트**를 함께 만드는 파이썬 스크립트입니다.

[English below](#english)

**설치 없이 해 보기:** [브라우저 데모](https://geunwooh.github.io/data-portfolio/demo/)에 PDF를 끌어다 놓으면 같은 코드가 브라우저 안(Pyodide)에서 돌아 검산 시트가 붙은 .xlsx를 내려받을 수 있습니다. 파일은 어떤 서버에도 올라가지 않습니다. PDF가 없어도 "공개 예제로 바로 변환" 버튼 한 번으로 이 저장소의 예제 결과와 검산을 볼 수 있습니다. 칸 선 없는 거래내역은 '칸 선 없는 표도 찾기'(`--unruled`)를 켜면 됩니다. 스캔본은 '스캔본 OCR (베타, 약 22MB 내려받기)'를 켜면 칸 선이 그어진 표를 브라우저 안의 Tesseract.js로 읽습니다(합성 스캔 3쪽에서 숫자 54/54, 쪽당 약 0.4~0.6초). OCR 표는 검산 시트에서 항상 `확인 필요`로 표시되고, 흐린 사진이나 칸 선 없는 스캔은 아래 명령줄 도구가 더 낫습니다.

**관련 도구:** 여러 엑셀·CSV 파일을 한 파일로 합치고 원본별 행 수·합계 검산 시트를 붙이는 [xlmerge-checksum](https://github.com/GeunwooH/xlmerge-checksum) ([브라우저에서 해 보기](https://geunwooh.github.io/data-portfolio/merge/)), 공개 웹 페이지의 표를 robots.txt를 지켜 엑셀로 모으는 [webxl-checksum](https://github.com/GeunwooH/webxl-checksum)

## 1분 안에 해 보기

공개 통계 PDF 2쪽(`examples/census-2024-tables.pdf`)을 엑셀로 옮깁니다. 빈 폴더에서 아래 네 줄을 그대로 붙여 넣으세요(macOS·Linux, Python 3.10 이상). 맥(M4, Python 3.15, pip 캐시 없음)에서 가상환경 만들기부터 결과 파일까지 7.6초 걸렸습니다(2026-12-23 측정). Windows는 아래 [설치](#설치)의 zip을 쓰세요.

```bash
python3 -m venv .venv
.venv/bin/pip install -q https://github.com/GeunwooH/pdf2xlsx-checksum/releases/download/v0.1.19/pdf2xlsx_checksum-0.1.19-py3-none-any.whl
curl -sLO https://raw.githubusercontent.com/GeunwooH/pdf2xlsx-checksum/v0.1.19/examples/census-2024-tables.pdf
.venv/bin/pdf2xlsx census-2024-tables.pdf census.xlsx
# tables=2 check_ok=2/2 -> census.xlsx
```

![빈 폴더에서 위 명령을 실행한 결과 엑셀의 앞부분](docs/quickstart.png)

## 누구를 위한 도구인가요

- 공공기관·회사가 PDF로만 내놓은 통계표, 개찰결과표, 견적서, 재무제표를 엑셀로 다시 쳐야 하는 사무·회계·연구 담당자
- 복사·붙여넣기로 옮긴 숫자가 맞는지 한 칸씩 대조하느라 시간이 드는 사람: `검산` 시트가 표마다 숫자 개수와 합계를 원문과 비교해 줍니다.
- 한국어 PDF(`△1,234`, `1,234원`, 괄호 음수)를 다루는 사람

이럴 때는 맞지 않습니다: 괘선이 전혀 없는 표, 품질이 나쁜 스캔본을 사람 확인 없이 자동으로 믿고 써야 하는 경우(아래 [정확도와 한계](#정확도와-한계)를 보세요).

## 무엇을 하나요

- 표 하나를 시트 하나로 옮깁니다(`T01_p3`처럼 표 번호와 페이지를 시트 이름에 씁니다).
- 머리글 행과 병합 셀을 엑셀 병합으로 그대로 유지합니다.
- `1,234`, `-1,234`, `(1,234)`, `△1,234`, `1,234원`, `12.5%`를 엑셀 숫자로 저장합니다. 첫 행(머리글)과 `001` 같은 코드는 글자로 둡니다.
- 텍스트 PDF는 pdfplumber로 괘선 표를 찾습니다. 텍스트 층이 없는 스캔 PDF는 이미지로 렌더한 뒤 기울기를 보정하고 OCR로 읽습니다(macOS Vision, 없으면 tesseract).
- `검산` 시트에 표마다 숫자 개수와 합계를 원문과 나란히 적고, 다르면 `확인 필요`로 표시합니다.

## 설치

**파이썬 없이 Windows에서:** [릴리스](https://github.com/GeunwooH/pdf2xlsx-checksum/releases/latest)의 `pdf2xlsx-<버전>-windows-x64.zip`을 풀고 PDF를 `drop-pdf-here.bat` 위에 끌어다 놓으면 PDF 옆에 같은 이름의 `.xlsx`가 생깁니다(스캔본 OCR은 들어 있지 않습니다). 서명하지 않은 exe라 처음 실행할 때 SmartScreen 경고가 뜰 수 있습니다. 함께 올린 `.sha256` 값과 `Get-FileHash` 결과가 같은지 확인한 뒤 **추가 정보 → 실행**을 누르세요. 그림과 함께 [docs/windows.md](docs/windows.md)에 정리했습니다.

파이썬으로 쓰려면 3.10 이상이 필요합니다.

```bash
git clone https://github.com/GeunwooH/pdf2xlsx-checksum.git
cd pdf2xlsx-checksum
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

clone 없이 명령만 설치할 수도 있습니다. 아직 PyPI에는 올리지 않았고, GitHub 태그에서 바로 설치합니다. `@v0.1.19`처럼 태그를 붙이면 같은 버전이 설치되고, 버전별 변경 사항은 [CHANGELOG.md](CHANGELOG.md)에 있습니다. 설치하면 `pdf2xlsx` 명령이 생깁니다.

```bash
pip install "git+https://github.com/GeunwooH/pdf2xlsx-checksum@v0.1.19"
pdf2xlsx --version   # pdf2xlsx 0.1.19
pdf2xlsx 입력.pdf 결과.xlsx
# 스캔본 OCR까지 한 번에 (macOS)
pip install "pdf2xlsx-checksum[ocr-mac] @ git+https://github.com/GeunwooH/pdf2xlsx-checksum@v0.1.19"
```

git이 없는 PC에서는 릴리스에 올려 둔 wheel 파일 주소로 설치합니다.

```bash
pip install https://github.com/GeunwooH/pdf2xlsx-checksum/releases/download/v0.1.19/pdf2xlsx_checksum-0.1.19-py3-none-any.whl
```

스캔 PDF까지 다루려면 OCR 패키지를 하나 더 설치합니다. 텍스트 PDF만 쓴다면 필요 없습니다.

```bash
# macOS (권장: 한국어 표 인식이 훨씬 정확합니다)
.venv/bin/pip install ocrmac
# 그 밖의 OS: tesseract와 한국어 데이터(kor)를 시스템에 설치한 뒤
.venv/bin/pip install pytesseract
```

## 사용법

```bash
.venv/bin/python pdf2xlsx.py 입력.pdf 결과.xlsx
.venv/bin/python pdf2xlsx.py 보고서.pdf 결과.xlsx --pages 7-11,20
.venv/bin/python pdf2xlsx.py 스캔본.pdf 결과.xlsx --ocr force --dpi 300
```

| 옵션 | 기본값 | 뜻 |
|---|---|---|
| `--pages` | 전체 | 변환할 쪽. `1-3,7`처럼 씁니다. |
| `--ocr` | `auto` | `auto`는 텍스트가 없는 쪽만 OCR, `force`는 모든 쪽 OCR, `off`는 OCR을 쓰지 않습니다. |
| `--dpi` | `300` | OCR용 렌더 해상도입니다. |
| `--lang` | `kor+eng` | OCR 언어입니다. |
| `--labels ko\|en` | `ko` | `en`을 선택하면 검산 시트의 이름·머리글·상태·참고 문구와 단일 시트 모드의 이름·제목을 영어로 표시합니다. 추출한 표 데이터와 OCR 언어는 바뀌지 않습니다. |
| `--single-sheet` | 꺼짐 | 모든 표를 `표` 시트 하나에 위아래로 이어 붙입니다. 표마다 `T01_p3 (3쪽)` 같은 제목 행이 들어갑니다. 검산 시트는 그대로입니다. |
| `--unruled` | 꺼짐 | 괘선 표를 못 찾은 텍스트 쪽에서, 은행 거래내역처럼 머리글 아래 가로선 하나만 있고 칸 선이 없는 표를 찾습니다. 열은 글자 사이의 빈 간격으로 나눕니다. 데이터 행 절반 이상에 숫자가 있어야 표로 보고, 두 줄로 접힌 적요는 윗행에 붙이며, 머리글 없이 다음 쪽으로 이어지는 행도 같은 표로 읽습니다(이어지는 쪽만 `--pages`로 고르면 앞쪽 머리글이 없어 찾지 못하니 앞쪽부터 함께 고르세요). 검산 시트 `방식` 칸에 `unruled`로 표시됩니다. |

실행이 끝나면 `tables=2 check_ok=2/2 pages_need_review=0/2 -> 결과.xlsx`처럼 표 개수, 검산 통과 표 개수, 확인이 필요한 쪽 수를 출력합니다.

## `검산` 시트 읽는 법

변환 결과의 첫 시트가 `검산`입니다. 표마다 한 행이 있습니다.

| 열 | 뜻 |
|---|---|
| 표, 페이지, 방식 | 시트 이름, 원본 쪽 번호, `text`(텍스트 PDF) 또는 `ocr` |
| 행 수, 열 수 | 엑셀로 옮긴 표의 크기 |
| 숫자 셀 수, 숫자 셀 합계 | 엑셀에서 숫자형으로 저장된 셀의 개수와 합계 |
| 표 숫자 토큰 수, 합계 | 엑셀 표 안의 모든 글자에서 찾은 숫자의 개수와 합계(글자로 남은 숫자 포함) |
| 원문 숫자 수, 합계 | PDF의 같은 표 영역에서 직접 읽은 숫자의 개수와 합계 |
| 일치 | 표 숫자와 원문 숫자가 개수와 값까지 모두 같으면 `OK`, 하나라도 다르면 `확인 필요` |
| 열별 합계 | 열마다 숫자 합계. 원본의 합계 행과 대조할 때 씁니다. |
| 참고 | 숫자가 하나도 없는 4행×3열 이하의 작은 표에 `제목 상자일 수 있음`을 적습니다. 재무제표 머리 상자처럼 표가 아닌 상자를 지울 때 참고하세요. |

표 행 아래에는 쪽마다 한 행이 있습니다. 표 상자만 보는 검산은 표를 통째로 놓친 경우를 잡지 못하므로(#33), 쪽 전체의 숫자와 표로 옮긴 숫자를 비교합니다.

| 열 | 뜻 |
|---|---|
| 쪽, 방식 | 원본 쪽 번호, `text` 또는 `ocr` |
| 쪽 전체 숫자 수, 표로 옮긴 숫자 수, 표에 없는 숫자 수, 비율 | 쪽 번호·날짜·각주·본문 숫자는 원래 표 밖에 있으므로 이 값만으로는 실패로 보지 않습니다. |
| 표 밖 표 모양 줄 | 표 상자 밖에서 숫자가 2개 이상이고 단어의 3분의 1 이상이 숫자인 줄의 수 |
| 쪽 상태 | `OK`, `표 없음`, `확인 필요: 표를 놓치거나 잘랐을 수 있음`(표 모양 줄 3개 이상), `확인 필요: OCR 쪽은 원문과 대조할 수 없음` |

기준값(표 모양 줄 3개)은 잰 값에서 골랐습니다. 회귀 세트와 리허설 텍스트 PDF 11개 186쪽(본문에 숫자가 많은 보도자료 포함)에서는 한 쪽에 많아야 1줄이었고, 표를 놓친 쪽(칸 선 없는 연보 표 100쪽)은 모두 3줄 이상이었습니다.

**검산이 보증하는 것과 보증하지 못하는 것.** 표 행의 `OK`는 "찾아낸 표 상자 안의 PDF 숫자가 하나도 빠지거나 바뀌지 않고 표 안에 들어갔다"는 뜻입니다. 쪽 행의 `OK`는 그 쪽에서 표 모양인데 표로 옮기지 않은 줄이 3줄 미만이라는 뜻입니다. 두 가지 모두 셀 위치까지 보증하지는 않으므로, 열이 밀린 곳이 없는지는 열별 합계로 한 번 더 확인하세요. 표 밖에 숫자 한두 개만 남은 줄이나 표 상자 밖으로 나간 열 하나는 쪽 검산도 잡지 못할 수 있습니다(아래 한계 참고). OCR 쪽은 원문도 OCR 결과라 스스로를 확인할 수 없으므로, 숫자 개수가 맞아도 표와 쪽 모두 `OK`가 나오지 않습니다.

## 손으로 쓰는 빈 검산 템플릿

PDF가 아닌 CSV·엑셀 취합 작업에도 같은 검산을 하고 싶다면 `templates/`의 빈 템플릿을 쓰세요. 원본마다 행 수와 합계를 적으면 행 수·합계 일치 열이 자동으로 `OK` 또는 `확인 필요`가 됩니다(합계는 소수 둘째 자리까지 비교, 맨 아래에 전체 비교 줄).

- [templates/checksum-template-ko.xlsx](templates/checksum-template-ko.xlsx) (한국어)
- [templates/checksum-template-en.xlsx](templates/checksum-template-en.xlsx) (영어)

## 예제 (공공데이터)

`examples/census-2024-tables.pdf`는 국가데이터처의 「2024년 인구주택총조사 결과」 보도자료(2025-07-29) 중 〈표 1〉 총인구 규모 및 변동 추이, 〈표 2〉 성·연령별 인구가 실린 2쪽을 발췌한 파일입니다. 국가기관이 업무상 작성해 공표한 저작물이며, 출처를 밝혀 그대로 싣습니다.

```bash
.venv/bin/python pdf2xlsx.py examples/census-2024-tables.pdf census.xlsx
# tables=2 check_ok=2/2 -> census.xlsx
```

| 표 | 행×열 | 숫자 셀 | 원문 숫자 | 일치 |
|---|---|---|---|---|
| T01_p1 (표 1) | 28×10 | 206 | 206 | OK |
| T02_p2 (표 2) | 36×17 | 351 | 351 | OK |

![예제의 검산 시트와 첫 표](docs/checksum-sheet.png)

두 표 모두 왼쪽 바깥 세로 테두리가 없지만, 가로 괘선이 이어지는 범위까지 표 상자를 넓혀 행 제목 열(`연 도`, `연령`)도 함께 옮깁니다.

`examples/hard-cases.pdf`(만드는 스크립트: `examples/make_hard_cases.py`)는 앞자리가 0인 ID(`00123`), 두 줄로 접힌 품명, 괄호 음수(`(12,000)`)가 들어 있는 작은 표입니다. 변환하면 ID는 0이 살아 있는 글자로, 품명은 한 칸으로, `(12,000)`은 숫자 -12000으로 들어가고 검산은 `1/1 OK`입니다.

## 정확도와 한계

검산이 `OK`인데 행 제목 열이 빠졌던 사례와 고친 과정: [검산이 OK인데 열이 빠졌다](https://geunwooh.github.io/data-portfolio/checksum-ok-but-column-missing.html). 검산 시트가 무엇을 잡고 무엇을 못 잡는지는 [PDF 표를 엑셀로 옮길 때 검산 시트가 필요한 이유](https://geunwooh.github.io/data-portfolio/why-checksum-sheet.html)에 정리했습니다. 복사·붙여넣기, 엑셀 365의 "PDF에서 가져오기"와 비교한 글: [PDF 표 엑셀 변환 방법](https://geunwooh.github.io/data-portfolio/pdf-table-to-excel-howto.html).

실제 공공기관 PDF 사례: IBK서비스가 공개한 개찰결과표 PDF 1쪽을 변환하면 표 3개가 시트 3개로 나뉘고, 개찰순위표 45개 업체의 숫자 135개가 원문과 모두 일치합니다(검산 3/3 OK). 결과와 한계는 [포트폴리오 사례 I](https://geunwooh.github.io/data-portfolio/#i)에 있습니다.

직접 시험한 결과입니다(2026-12). 자세한 표는 [ACCURACY.md](ACCURACY.md)에 있습니다.

- **텍스트 PDF**: 견적서(6쪽), 감사보고서(84쪽), 인구총조사 보도자료(137쪽 중 9쪽)에서 검산이 모두 `OK`였습니다. 숫자 1,192개 중 1,192개가 원문과 같았고(v0.1.7 기준), 84쪽 전체 변환에 약 2초가 걸렸습니다.
- **스캔 PDF는 자동으로 `OK`가 나오지 않습니다.** 원문 텍스트 층이 없어 OCR 결과끼리만 비교하므로, 검산 시트는 항상 `확인 필요`로 표시됩니다. 합성 스캔본(200dpi, 기울기·잡음·흐림)에서는 숫자 118개 중 108개(91.5%), 상태가 좋은 스캔본(300dpi)에서는 114개(96.6%)가 정확했습니다. **스캔본은 사람이 합계 행을 대조해야 합니다.**
- 스캔 시험은 텍스트 PDF를 이미지로 바꿔 만든 합성 스캔본으로만 했습니다. 복사본·휴대폰 사진처럼 기울고(1~4°) 그림자·원근·JPEG 손상이 있는 공개 표 5쪽에서는 **표 모양이 맞은 쪽이 0개**였고, 숫자는 명령줄(Vision)에서 많아야 83%(15/18), 큰 표는 22~43%, 브라우저 데모에서는 많아야 42%만 맞았습니다([ACCURACY.md](ACCURACY.md)). 이런 쪽은 원본 PDF나 엑셀을 구하는 편이 낫습니다.
- tesseract는 같은 스캔본에서 표 안 글자를 대부분 깨뜨렸습니다. macOS가 아닌 환경에서는 스캔 품질이 크게 떨어집니다.
- 바깥 세로 테두리가 없는 열은 가로 괘선이 그 열까지 이어질 때만 살립니다. 가로 괘선도 없이 글자만 표 밖에 있는 열은 빠질 수 있고, 검산은 찾아낸 표 상자 안만 비교하므로 이를 잡지 못합니다. 행 제목 열이 있는지 원본과 한 번 대조하세요.
- 괘선이 전혀 없는 표(공백으로만 정렬된 표)는 기본으로 찾지 못합니다. 머리글 아래 가로선 하나가 있는 거래내역 모양은 `--unruled`로 찾을 수 있고(합성 거래내역 3쪽 90행에서 합계 일치, 137쪽 보도자료에서 오탐 0, 추가 시간 1% 남짓), 가로선조차 없는 표는 여전히 찾지 못합니다.
- 세로 괘선이 없는 하위 열은 행마다 값 개수가 같을 때만 나눕니다. 다르면 한 칸에 두 값이 남습니다.
- 표 제목을 감싼 상자도 표로 잡혀 별도 시트가 생길 수 있습니다. 이런 시트는 검산 시트 `참고` 열에 `제목 상자일 수 있음`으로 표시됩니다.
- 머리글 행 안의 금액은 첫 행 규칙 때문에 글자로 남습니다.

## 대신 맡기고 싶다면

PDF가 많거나 스캔본이라 검수가 필요하면 변환과 검수까지 맡아 드립니다.

- 포트폴리오와 사례: https://geunwooh.github.io/data-portfolio/
- 의뢰(Contra): https://contra.com/s/7ARNssZQ-pdf-tables-to-clean-excel-with-a-checksum-sheet

## 기여

버그 신고와 수정 제안을 환영합니다. 개발 환경과 규칙은 [CONTRIBUTING.md](CONTRIBUTING.md)에 있고, 처음이라면 [good first issue](https://github.com/GeunwooH/pdf2xlsx-checksum/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22)부터 보세요.

감사: [@pawanshrivas7](https://github.com/pawanshrivas7) (읽을 수 없는 PDF의 명령줄 오류 안내, [#5](https://github.com/GeunwooH/pdf2xlsx-checksum/pull/5)), [@smrdhe](https://github.com/smrdhe) (검산 시트 영어 라벨 `--labels en`, [#7](https://github.com/GeunwooH/pdf2xlsx-checksum/pull/7))

## 라이선스

MIT. [LICENSE](LICENSE)를 보세요.

---

<a id="english"></a>
# English

**Try it in a minute** (PDF → xlsx): run the four lines under [1분 안에 해 보기](#1분-안에-해-보기) in an empty folder; measured 7.6 s on a Mac from an empty folder with no pip cache.

`pdf2xlsx.py` moves tables from a PDF into a clean `.xlsx` and adds a **`검산` (checksum) sheet** that compares the numbers in Excel with the numbers in the PDF.

**Try it without installing:** drop a PDF into the [browser demo](https://geunwooh.github.io/data-portfolio/demo/); the same code runs inside your browser (Pyodide) and nothing is uploaded. No PDF at hand? One click on the sample button converts this repo's public example and shows the checksum result. For statements without cell lines, tick "칸 선 없는 표도 찾기" (same as `--unruled`). For scanned pages, tick "스캔본 OCR (베타, 약 22MB 내려받기)" (OCR beta, about 22 MB download): ruled tables are read with Tesseract.js inside the browser (54/54 numbers on a 3-page synthetic scan, about 0.4-0.6 s per page) and always marked `확인 필요` (needs review); for blurry photos or scans without cell lines the command-line tool is better.

**Related tool:** [xlmerge-checksum](https://github.com/GeunwooH/xlmerge-checksum) merges many Excel/CSV files into one workbook with a checksum sheet ([try it in your browser](https://geunwooh.github.io/data-portfolio/merge/)); [webxl-checksum](https://github.com/GeunwooH/webxl-checksum) collects public web tables into Excel the same way, respecting robots.txt.

## Who is this for

- Office, accounting and research staff who get statistics tables, bid results, quotes or financial statements only as PDF and have to retype them into Excel.
- Anyone who copy-pastes numbers from a PDF and then checks them cell by cell: the `검산` (checksum) sheet compares the count and sum of numbers in every table with the PDF.
- People working with Korean PDFs (`△1,234`, `1,234원`, negatives in parentheses).

Not a fit: tables with no ruling lines at all, or poor scans whose numbers must be trusted without a person checking them (see [Accuracy and limits](#accuracy-and-limits)).

## What it does

- One sheet per table (`T01_p3` = table 1, page 3). Header rows and merged cells are kept as Excel merges.
- `1,234`, `-1,234`, `(1,234)`, `△1,234`, `1,234원`, `12.5%` become real Excel numbers. The header row and codes like `001` stay text.
- Text PDFs: ruled-table detection with pdfplumber. Scanned PDFs (no text layer): render, deskew, OCR (macOS Vision via `ocrmac`, tesseract as fallback).

## Install

**Windows without Python:** unzip `pdf2xlsx-<version>-windows-x64.zip` from the [latest release](https://github.com/GeunwooH/pdf2xlsx-checksum/releases/latest) and drop PDFs on `drop-pdf-here.bat`; the `.xlsx` appears next to each PDF (no scan OCR in this build). The exe is not code-signed, so SmartScreen may warn on first run: compare `Get-FileHash <zip> -Algorithm SHA256` with the `.sha256` file from the same release, then choose More info → Run anyway. Guide with screenshots (Korean): [docs/windows.md](docs/windows.md).

With Python: 3.10+.

```bash
git clone https://github.com/GeunwooH/pdf2xlsx-checksum.git
cd pdf2xlsx-checksum
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
# optional, only for scanned PDFs:
.venv/bin/pip install ocrmac        # macOS (recommended)
.venv/bin/pip install pytesseract   # elsewhere; needs tesseract + kor data installed
```

Or install just the command. It is not on PyPI yet; pip installs it straight from a GitHub tag, so `@v0.1.19` pins the version (changes per version: [CHANGELOG.md](CHANGELOG.md)).

```bash
pip install "git+https://github.com/GeunwooH/pdf2xlsx-checksum@v0.1.19"
pdf2xlsx --version   # pdf2xlsx 0.1.19
# with scan OCR on macOS:
pip install "pdf2xlsx-checksum[ocr-mac] @ git+https://github.com/GeunwooH/pdf2xlsx-checksum@v0.1.19"
# no git on the machine? install the wheel attached to the release:
pip install https://github.com/GeunwooH/pdf2xlsx-checksum/releases/download/v0.1.19/pdf2xlsx_checksum-0.1.19-py3-none-any.whl
```

## Usage

```bash
.venv/bin/python pdf2xlsx.py in.pdf out.xlsx [--pages 1-3,7] [--ocr auto|force|off] [--dpi 300] [--lang kor+eng] [--labels ko|en] [--single-sheet] [--unruled]
```

`--single-sheet` stacks every table into one sheet named `표`, each under a `T01_p3 (3쪽)` title row. The checksum sheet is the same.

Use `--labels en` for English workbook labels: the checksum sheet, headers, statuses and notes, plus the stacked sheet name and title rows. Korean labels remain the default (`--labels ko`). This does not translate extracted data or change the OCR language (`--lang`).

`--unruled` (off by default): on text pages where no ruled table is found, look for statement-style tables with one rule under the header and no cell lines (many bank statements). Columns are split at the empty gaps between words, at least half the data rows must contain numbers, wrapped memo lines join the row above, and rows that continue on the next page without a header are read as the same table (select the page with the header too; a continuation page picked alone with `--pages` is not found). Such tables show `unruled` in the checksum sheet's method column. Example: `examples/unruled-statement.pdf`.

It prints `tables=N check_ok=K/N pages_need_review=R/P -> out.xlsx`.

## The checksum sheet

One row per table: rows/columns, count and sum of numeric cells, count and sum of every number found in the table text, count and sum of the numbers read directly from the PDF inside the table box, a match flag (`OK` or `확인 필요` = "needs review"), per-column sums, and a note column that marks tiny number-free tables as possible title boxes (`제목 상자일 수 있음`). Below the table rows there is one row per page, because a table that was missed entirely never gets a table row (#33): numbers on the whole page, numbers that reached a table, numbers not in any table and their share, the count of table-like lines outside every table box (2+ numbers making up at least a third of the line), and a page status. Page numbers, dates, footnotes and prose stay outside tables legitimately, so the share alone is not a failure. A page with 3 or more table-like lines outside tables reads `확인 필요: 표를 놓치거나 잘랐을 수 있음` (a table may be missed or cut); on 186 pages of 11 good text PDFs (regression set and rehearsal files) no page had more than 1 such line, while every page of a missed no-ruling yearbook table had 3 or more.

**What the checksum proves and what it does not.** A table-row `OK` means no number inside the detected table box was lost or changed. A page-row `OK` means fewer than 3 table-like lines on that page stayed out of the tables. Neither proves every value sits in the right cell; use the column sums against the PDF's total rows for that. A stray line with one or two numbers, or one column outside the table box, can still slip past the page check. OCR pages can never confirm themselves, because the source numbers are the OCR result too: they never show `OK`, neither per table (`OCR: 확인 필요`) nor per page.

## Blank checksum template

For CSV or spreadsheet merges, `templates/checksum-template-en.xlsx` (and the Korean `templates/checksum-template-ko.xlsx`) is a blank checksum sheet: enter rows and totals per source and per result, and the match columns turn `OK` or `CHECK` (totals compared to 2 decimals, plus a grand-total line).

## Example (public data)

`examples/census-2024-tables.pdf` is two pages (Table 1 and Table 2) from Statistics Korea's "2024 Population and Housing Census" press release (2025-07-29), a public-sector work republished with attribution.

```bash
.venv/bin/python pdf2xlsx.py examples/census-2024-tables.pdf census.xlsx
# tables=2 check_ok=2/2 -> census.xlsx   (206 + 351 numbers, all matched)
```

Both tables have no left outer border; the table box is widened to where the horizontal rules end, so the row-label column (years / age groups) is kept.

`examples/hard-cases.pdf` (built by `examples/make_hard_cases.py`) is a small table with leading-zero IDs (`00123`), an item name wrapped onto two lines, and a negative in parentheses (`(12,000)`). The IDs stay text with their zeros, the wrapped name stays in one cell, `(12,000)` becomes the number -12000, and the check is `1/1 OK`.

## Accuracy and limits

Write-up of a case where the checksum said OK while a column was missing: [The checksum said OK. A column was missing.](https://geunwooh.github.io/data-portfolio/checksum-ok-but-column-missing.html) Both OK-but-wrong cases (missing column, numbers left as text) and what OK does and does not prove, in one English article: [A checksum sheet for PDF-to-Excel and CSV merges](https://dev.to/geunwooh/a-checksum-sheet-for-pdf-to-excel-and-csv-merges-5fbg). Comparison with copy-paste and Excel 365 "From PDF" (Korean, English summary at the end): [pdf-table-to-excel-howto](https://geunwooh.github.io/data-portfolio/pdf-table-to-excel-howto.html).

Real public-sector PDF case: a one-page bid-result table published by IBK Service converts into 3 sheets; all 135 numbers of the 45-bidder ranking match the PDF text (3/3 checks OK). Result and limits: [portfolio case I](https://geunwooh.github.io/data-portfolio/#i).

Tested 2026-12; details in [ACCURACY.md](ACCURACY.md).

- Text PDFs (a quote, an 84-page audit report, a census press release): every table `OK`, 1,192 of 1,192 numbers matched (v0.1.7). 84 pages took about 2 seconds.
- **Scans never auto-pass.** With no text layer the checksum can only compare OCR with OCR, so every scanned table is flagged for review. On synthetic scans, 108/118 numbers (91.5%) were right at 200 dpi with noise, 114/118 (96.6%) at 300 dpi. A person has to check the totals.
- Only synthetic scans were tested. On 5 public tables damaged like photocopies or phone photos (1-4° tilt, shadow, perspective, JPEG) **no page got the right table shape**; the command line (Vision) got at most 83% of numbers (15/18), 22-43% on large tables, the browser demo at most 42% ([ACCURACY.md](ACCURACY.md)). For such pages get the original PDF or spreadsheet. tesseract failed badly on the same scans, so quality off macOS is much lower.
- A column with no outer vertical border is kept only when the horizontal rules extend over it. Text outside any rule can be dropped, and the checksum will not notice (it compares inside the detected box only).
- Tables with no ruling lines at all are not detected by default. Statement-style tables with one rule under the header are found with `--unruled` (totals matched on a 3-page, 90-row synthetic statement; no false hits on a 137-page press release; about 1% extra time); tables without even that rule are still missed. Title boxes can show up as extra sheets. Amounts in the header row stay text.

## Want it done for you?

For a large batch or scans that need checking by a person:

- Portfolio: https://geunwooh.github.io/data-portfolio/
- Hire on Contra: https://contra.com/s/7ARNssZQ-pdf-tables-to-clean-excel-with-a-checksum-sheet

## Contributing

Bug reports and fixes are welcome. Setup and rules: [CONTRIBUTING.md](CONTRIBUTING.md). New here? Start with a [good first issue](https://github.com/GeunwooH/pdf2xlsx-checksum/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).

Thanks: [@pawanshrivas7](https://github.com/pawanshrivas7) (plain CLI errors for unreadable PDFs, [#5](https://github.com/GeunwooH/pdf2xlsx-checksum/pull/5)), [@smrdhe](https://github.com/smrdhe) (English checksum-sheet labels with `--labels en`, [#7](https://github.com/GeunwooH/pdf2xlsx-checksum/pull/7))

## License

MIT, see [LICENSE](LICENSE).
