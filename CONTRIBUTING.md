# 기여 안내 / Contributing

고맙습니다. 작은 수정도 환영합니다. 처음이라면 [`good first issue`](https://github.com/GeunwooH/pdf2xlsx-checksum/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) 라벨이 붙은 이슈부터 보세요.

## 개발 환경

파이썬 3.10 이상이 필요합니다.

```bash
git clone https://github.com/GeunwooH/pdf2xlsx-checksum.git
cd pdf2xlsx-checksum
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt pytest
.venv/bin/python -m pytest -q
.venv/bin/python pdf2xlsx.py examples/census-2024-tables.pdf out.xlsx   # tables=2 check_ok=2/2
```

## 바꿀 때 지킬 것

- 코드는 `pdf2xlsx.py` 한 파일에 있습니다. 새 의존성은 꼭 필요할 때만 추가해 주세요.
- 동작을 바꾸면 `tests/`에 테스트를 하나 넣어 주세요. `tests/test_example.py`처럼 공개 예제 PDF의 숫자 개수·합계를 손으로 센 값과 비교하는 방식이 좋습니다. 그 테스트는 고치기 전 코드에서 실패해야 합니다.
- 검산 결과(`OK`/`확인 필요`)는 이 도구의 약속입니다. 확신할 수 없는 값을 `OK`로 만드는 변경은 받지 않습니다.
- README의 한국어·영어 설명을 함께 고쳐 주세요. 한쪽만 써도 괜찮고, 나머지는 제가 채웁니다.
- CI(GitHub Actions)가 파이썬 3.10과 3.13에서 테스트를 돌립니다. 첫 PR은 제가 실행을 승인해야 돌기 시작합니다.

## 버그 신고

어떤 파일에서 어떤 결과가 나왔는지(명령, 출력, 가능하면 공개해도 되는 작은 예제 파일)를 적어 주세요. 개인정보가 든 파일은 올리지 마세요.

---

## English

Thanks, small fixes are welcome. Issues labelled [`good first issue`](https://github.com/GeunwooH/pdf2xlsx-checksum/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) are a good place to start.

Setup: Python 3.10+, then the commands above (`pip install -r requirements.txt pytest`, `python -m pytest -q`).

- All code lives in `pdf2xlsx.py`; please avoid new dependencies unless needed.
- A behaviour change needs a test in `tests/` that fails on the old code.
- Never turn an uncertain value into `OK` on the checksum sheet; that promise is the point of the tool.
- Update the README in Korean and/or English; I can fill in the other language.
- CI runs on Python 3.10 and 3.13; I approve the first run of a first-time contributor's PR.

Bug reports: the command, its output, and if possible a small file that can be shared publicly. Please don't attach files with personal data.
