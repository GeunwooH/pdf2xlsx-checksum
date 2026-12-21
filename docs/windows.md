# 파이썬 없이 Windows에서 쓰기 (pdf2xlsx)

파이썬을 설치하지 않아도 됩니다. 압축을 풀고 PDF를 `.bat` 파일 위에 끌어다 놓으면, PDF 옆에 검산 시트가 붙은 엑셀 파일이 생깁니다.

## 1. 내려받기

[릴리스 페이지](https://github.com/GeunwooH/pdf2xlsx-checksum/releases/latest)에서 `pdf2xlsx-<버전>-windows-x64.zip`을 내려받아 원하는 곳에 압축을 풉니다. 같은 이름의 `.sha256` 파일은 내려받은 zip이 올린 것과 같은지 확인할 때 씁니다(아래 4번).

![압축을 푼 폴더와 변환할 PDF](windows-1-before.png)

## 2. PDF를 끌어다 놓기

`drop-pdf-here.bat` 위에 PDF 파일을 끌어다 놓습니다. 여러 개를 한꺼번에 놓아도 됩니다. 검은 창에 표 개수와 검산 결과(`check_ok=2/2`처럼)가 나오고, 아무 키나 누르면 닫힙니다. 변환하지 못한 PDF가 있으면(깨진 파일, 스캔본 등) 그 PDF 아래에 이유가 나오고, 마지막 줄이 "PDF N개를 변환하지 못했습니다"로 끝납니다(v0.1.19부터). 나머지 PDF는 그대로 변환됩니다.

![검은 창에 나온 변환 결과](windows-2-console.png)

## 3. 결과 확인

PDF와 같은 폴더에 같은 이름의 `.xlsx`가 생깁니다(`인구 통계.pdf` → `인구 통계.xlsx`). 같은 이름의 파일이 이미 있으면 덮어쓰지 않고 `인구 통계-1.xlsx`처럼 번호를 붙입니다. 엑셀을 열면 첫 시트 `검산`에서 표마다 숫자 개수와 합계가 원문과 같은지(`OK` / `확인 필요`) 볼 수 있습니다.

![PDF 옆에 생긴 엑셀 파일](windows-3-after.png)

명령 프롬프트에 익숙하다면 옵션도 그대로 쓸 수 있습니다: `pdf2xlsx\pdf2xlsx.exe 입력.pdf 결과.xlsx --unruled`.

## 4. "Windows의 PC 보호" 경고가 뜨면

이 exe는 유료 코드 서명 인증서로 서명하지 않았습니다. 그래서 처음 실행할 때 SmartScreen이 "Windows의 PC 보호" 창을 띄울 수 있습니다. 내려받은 파일이 릴리스에 올린 파일과 같은지 먼저 확인한 뒤 **추가 정보 → 실행**을 누르세요. 확인 방법은 PowerShell에서 아래 명령을 실행하는 것입니다. 나온 값이 같은 릴리스의 `.sha256` 파일 안 값과 같아야 합니다.

```powershell
Get-FileHash .\pdf2xlsx-<버전>-windows-x64.zip -Algorithm SHA256
```

exe는 GitHub Actions(windows-latest)가 이 저장소의 코드로 직접 만들었습니다. 같은 작업에서 회귀 시험 PDF 8개를 exe로 변환해 Linux 명령줄 결과와 셀 하나까지 같은지 확인했습니다(`.github/workflows/windows-exe.yml`).

## 깨끗한 Windows PC에서 확인한 결과 (v0.1.18, 2026-12-22)

CI 러너가 아닌 개인 노트북(Windows 11, 파이썬 없이 exe만 사용)에서 한 번 더 확인했습니다.

- 릴리스 페이지에서 `pdf2xlsx-0.1.18-windows-x64.zip`과 `.sha256`을 `curl.exe`로 새로 내려받았습니다(다른 컴퓨터에서 복사하지 않음). `Get-FileHash` 값 `B0DF2215…6AB078`이 `.sha256` 안 값과 같았습니다.
- 회귀 시험 PDF 8개(저장소 안 6개 + 국가데이터처 PDF 2개, 체크섬 확인)를 한꺼번에 `drop-pdf-here.bat`에 넘겨 변환했습니다. 엑셀 8개가 PDF 옆에 생겼습니다.
- 그 8개를 같은 태그(96edc91)의 명령줄 도구 결과, 그리고 릴리스 CI의 Linux 결과와 `tools/compare_xlsx.py`로 비교했습니다. 시트·셀·병합 범위 차이가 8/8 모두 0이었습니다(셀 29,104개). 비교가 실제로 차이를 잡는지 보려고 결과 한 칸을 1 늘린 복사본도 비교했고, 그쪽은 `diff 1`로 실패했습니다.

v0.1.19에서도 같은 노트북으로 확인했습니다: 릴리스 zip의 `Get-FileHash` 값 `5D561D00…E76A4476A`가 `.sha256`과 같았습니다. 정상 PDF, 이름에 콘솔 코드 페이지 밖 글자(`é`, `ā`)가 든 PDF, 깨진 PDF를 한꺼번에 놓으면 정상 2개는 `check_ok=2/2`로 변환되고 마지막 줄이 "PDF 1개를 변환하지 못했습니다"로 끝났습니다(v0.1.18에서는 두 번째 PDF도 엑셀을 만든 뒤 종료 코드 1이 나서 실패로 보였습니다).

## 안 되는 것

- 스캔본(글자 층이 없는 PDF)의 OCR은 이 exe에 들어 있지 않습니다. 스캔본은 [브라우저 데모](https://geunwooh.github.io/data-portfolio/demo/)의 'OCR 베타'를 쓰세요.
- 64비트 Windows 10/11용입니다.
