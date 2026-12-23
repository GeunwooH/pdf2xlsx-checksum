# Changelog

이 프로젝트의 버전별 변경 사항입니다. 형식은 [Keep a Changelog](https://keepachangelog.com/ko/1.1.0/)를 따릅니다. 모든 버전은 PyPI가 아니라 GitHub 태그로 배포됩니다: `pip install "git+https://github.com/GeunwooH/pdf2xlsx-checksum@<태그>"`.

## [Unreleased]
### Changed
- 검산 시트: 표 행 아래에 쪽마다 한 행을 붙여, 쪽 전체의 숫자와 표로 옮긴 숫자를 비교합니다(쪽 전체 숫자 수, 표로 옮긴 숫자 수, 표에 없는 숫자 수와 비율, 표 밖 표 모양 줄 수, 쪽 상태). 표 밖에 표 모양 줄(숫자 2개 이상, 단어의 3분의 1 이상이 숫자)이 3줄 이상이면 `확인 필요: 표를 놓치거나 잘랐을 수 있음`입니다. 명령줄 마지막 줄에 `pages_need_review=R/P`가 붙습니다(#33). 진도군 통계연보 2016처럼 칸 선 없는 표를 놓친 쪽에서 표 검산만 26/26 OK로 나오던 문제입니다. 회귀 세트와 리허설 PDF 17개의 표 셀 값은 바뀌지 않았습니다.
- 스캔(OCR) 쪽은 원문도 OCR 결과라 스스로를 확인할 수 없으므로, 표 행은 `OCR: 확인 필요`, 쪽 행은 `확인 필요: OCR 쪽은 원문과 대조할 수 없음`으로 표시하고 `OK`를 내지 않습니다. 이전에는 OCR 결과끼리 개수가 맞으면 `OK`였습니다(한국은행 1970 연보 스캔 300쪽: 숫자 144개 중 38개가 빠지거나 틀렸는데 OK).

## [0.1.19] - 2026-12-22
### Fixed
- 결과 파일 이름에 콘솔 코드 페이지(cp1252·cp949 등)로 쓸 수 없는 글자가 있으면, 엑셀을 다 저장한 뒤 마지막 줄을 출력하다 `UnicodeEncodeError`로 종료 코드 1이 나던 문제를 고쳤습니다. 출력할 수 없는 글자는 `?`로 바뀌고 종료 코드는 0입니다(xlmerge와 같은 방식, 테스트 추가). Windows exe에서 출력을 파일로 넘길 때 생겼습니다.
- Windows `drop-pdf-here.bat`: 변환하지 못한 PDF가 있으면 마지막 줄이 "끝났습니다 … OK인지 확인하세요" 대신 "PDF N개를 변환하지 못했습니다"로 끝납니다. 여러 개를 한꺼번에 놓았을 때 실패를 놓치지 않게 하려는 것입니다. CI가 깨진 PDF와 정상 PDF를 함께 넣어 이 문구와 정상 PDF의 결과 파일을 확인합니다.

## [0.1.18] - 2026-12-22
### Fixed
- 스캔본 쪽이 있는데 OCR 패키지(ocrmac, pytesseract)가 없으면 traceback 대신 "OCR 엔진이 없다"는 안내와 함께 종료 코드 2로 끝납니다(테스트 추가). Windows exe에서 스캔 PDF를 넣었을 때 생기던 문제입니다.
- 스캔본 OCR: 칸 선이 연한 회색(밝기 150 이상)이라 표를 0개 찾던 쪽에서, 주변 배경보다 어두운 얇은 선을 칸 선으로 봅니다. 고정 기준으로 칸 선을 2줄 이상 찾은 쪽은 결과가 그대로입니다(#16). IBK 2025 개찰결과표 150dpi 이미지: 숫자 0/376 → 279/376(명령줄 Vision).

### Added
- 파이썬 없이 쓰는 Windows 실행 파일: 릴리스에 `pdf2xlsx-<버전>-windows-x64.zip`과 `.sha256`을 올립니다. PDF를 `drop-pdf-here.bat` 위에 끌어다 놓으면 옆에 `.xlsx`가 생깁니다. GitHub Actions windows-latest에서 PyInstaller로 만들고, 같은 작업에서 회귀 PDF 8개를 exe로 변환해 Linux 명령줄 결과와 셀 하나까지 같은지 확인합니다(`.github/workflows/windows-exe.yml`, `tests/regression/outputs.py`). 서명하지 않아 SmartScreen이 경고할 수 있고, 확인 방법은 [docs/windows.md](docs/windows.md)에 있습니다.
- 회귀 검사 `tests/regression/check.py`: PDF 8개(공개·합성 6개는 저장소 안, 국가데이터처 PDF 2개는 URL·sha256)를 직전 릴리스 태그와 지금 코드로 변환해 셀 하나라도 다르면 실패합니다. PR마다 CI에서 돕니다(#8).
- README에 "누구를 위한 도구인가요 / Who is this for" 절과 GitHub 태그 설치 안내(OCR 선택 패키지 포함)를 추가했습니다.
- `CITATION.cff`와 이 `CHANGELOG.md`, 한/영 기여 안내 `CONTRIBUTING.md`를 추가했습니다.
- v0.1.8 릴리스에 wheel과 sdist 파일을 올렸습니다. git이 없는 PC에서도 wheel 주소로 설치할 수 있습니다.

## [0.1.17] - 2026-12-21
### Added
- `--labels ko|en`: 검산 시트 이름·머리글·상태(`확인 필요`)·참고 문구와 `--single-sheet`의 시트 이름·표 제목을 영어로 씁니다. 기본은 한국어이고 출력은 v0.1.16과 셀 하나까지 같습니다(PDF 8개 × 기본·`--single-sheet`·`--unruled`). 표 데이터와 OCR 언어(`--lang`)는 바뀌지 않습니다. English workbook labels with `--labels en` (#2, #7, thanks @smrdhe).

## [0.1.16] - 2026-12-21
### Fixed
- `--unruled`: 밑줄 친 제목 아래 두 단으로 놓인 본문·그래프 설명(인구총조사 보도자료 137쪽 중 5곳)을 표로 잡던 문제를 고쳤습니다. 데이터 행의 절반 이상에 숫자가 있어야 표로 봅니다(테스트 추가). 그 보도자료는 이제 `--unruled`를 켜도 v0.1.11과 셀 하나까지 같습니다. Prose under an underlined heading is no longer taken as a statement table.

## [0.1.15] - 2026-12-21
### Fixed
- 낱말 사이에 제어 문자(`\x01`)를 넣은 PDF(실제 거래명세서에서 발견)에서 변환 전체가 `IllegalCharacterError`로 멈추던 문제를 고쳤습니다. 글자 칸의 제어 문자는 공백으로 바꿉니다(테스트 추가). 기존 시험 PDF 10개의 결과는 셀 하나까지 같습니다. Control characters between words no longer crash the conversion.

## [0.1.14] - 2026-12-21
### Fixed
- `--unruled`: 머리글과 가로선을 다시 그리지 않고 다음 쪽으로 이어지는 거래내역을 이어서 읽습니다. 앞쪽 표와 같은 가로 범위·열 위치이고, 첫 칸 값과 숫자가 있는 줄부터 표로 잡으며, 앞쪽 머리글을 다시 붙입니다(#6). 예제를 2쪽 70행으로 늘리고 테스트를 고쳤습니다. Continuation pages without a repeated header are read as part of the same table.

## [0.1.13] - 2026-12-21
### Fixed
- `--unruled`: 두 줄로 접힌 적요(메모)가 숫자 없는 빈 행으로 따로 나오던 문제를 고쳤습니다. 첫 칸이 비고 숫자가 없는 줄은 윗행에 이어 붙입니다(#6). Wrapped memo lines join the row above.

## [0.1.12] - 2026-12-21
### Added
- `--unruled`: 괘선 표가 없는 텍스트 쪽에서 머리글 아래 가로선 하나만 있는 표(은행 거래내역 모양)를 찾습니다(#6). 기본은 꺼져 있고, 옵션을 켜도 기존 시험 PDF 10개의 결과는 셀 하나까지 같습니다. 합성 예제 `examples/unruled-statement.pdf`와 생성기, 테스트를 추가했습니다. Opt-in detection of statement-style tables without cell lines; on a 3-page, 90-row synthetic statement every row and total matches.
- `tools/compare_xlsx.py`와 CONTRIBUTING의 "브라우저 데모와 명령줄 결과 비교하기" 절을 추가했습니다. 외부 PR도 데모와 명령줄 결과가 같은지 직접 확인할 수 있습니다. Browser-vs-CLI comparison for contributors.

## [0.1.11] - 2026-12-21
### Fixed
- 암호가 걸린 PDF, 빈 파일, PDF가 아닌 파일을 넣으면 파이썬 스택트레이스 대신 한 줄 오류와 종료 코드 2를 냅니다. `--ocr off`에서 글자층이 없는 쪽은 스캔본이라는 안내를 냅니다. CLI now reports unreadable, empty, and non-PDF inputs with a concise error and exit code 2 instead of a Python traceback (#4, #5, thanks @pawanshrivas7).

## [0.1.10] - 2026-12-21
### Fixed
- 머리글이 따로 그려진 표에서, 다음 표 상자의 첫 행이 데이터인데도 머리글로 취급돼 숫자가 글자로 남던 문제를 고쳤습니다. 국가데이터처 「2024년 전국사업체조사」 보도자료의 `C. 제조업 537,580 504,728 -32,852 -6.1` 같은 행(두 PDF에서 19칸)이 숫자 셀이 됩니다. 연도만 있는 머리글(`2023`, `2025.5`)은 그대로 글자로 둡니다(테스트 추가).

## [0.1.9] - 2026-12-21
### Fixed
- 첫 자리와 나머지 사이에 붙은 공백이 들어간 숫자(`4 12.6`, 글자 간격 0.5pt 이하)를 한 숫자(`412.6`)로 읽습니다. 미국 인구조사국 보도자료에서 검산은 `OK`인데 82칸이 글자로 남는 것을 발견했고(#3), 테스트를 추가했습니다. 기존 시험 PDF 8개의 결과는 바뀌지 않았습니다.

## [0.1.8] - 2026-12-21
### Fixed
- 쉼표 앞에 공백이 들어간 숫자(`1 ,850,582`)도 숫자 칸으로 변환합니다. 공공기관 개찰결과표에서 발견했고 테스트를 추가했습니다.

## [0.1.7] - 2026-12-21
### Added
- `--version`과 옵션별 도움말을 추가했습니다.

## [0.1.6] - 2026-12-21
### Added
- 손으로 쓰는 빈 검산 템플릿(한국어·영어 xlsx)과 생성 스크립트를 저장소에 넣었습니다.

## [0.1.5] - 2026-12-21
### Added
- 검산 시트에 `참고` 열을 추가했습니다. 숫자가 없는 작은 표는 `제목 상자일 수 있음`으로 표시합니다.

## [0.1.4] - 2026-12-21
### Added
- `--single-sheet`: 모든 표를 한 시트에 이어 붙입니다.

## [0.1.3] - 2026-12-21
### Fixed
- 글자 사이가 벌어진 행 제목도 각자의 행에 넣습니다.
### Added
- 변환 오류 신고용 이슈 양식을 추가했습니다.

## [0.1.2] - 2026-12-21
### Fixed
- 한 칸에 쌓인 행 제목을 각자의 숫자 행에 나눠 넣습니다. 세로로 한 글자씩 쓴 묶음 제목이 있어도 나눕니다.

## [0.1.1] - 2026-12-21
### Fixed
- 바깥 세로 테두리가 없는 표에서 행 제목 열이 빠지던 문제를 고쳤습니다.

## [0.1.0] - 2026-12-21
### Added
- 첫 공개: PDF 표를 엑셀로 옮기고 표마다 숫자 개수·합계를 원문과 비교하는 `검산` 시트를 만듭니다. pip 설치와 `pdf2xlsx` 명령, 예제 검산 테스트, 리눅스 CI.

[Unreleased]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.8...HEAD
[0.1.8]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.7...v0.1.8
[0.1.7]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.6...v0.1.7
[0.1.6]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.5...v0.1.6
[0.1.5]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.4...v0.1.5
[0.1.4]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.3...v0.1.4
[0.1.3]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/GeunwooH/pdf2xlsx-checksum/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/GeunwooH/pdf2xlsx-checksum/releases/tag/v0.1.0
