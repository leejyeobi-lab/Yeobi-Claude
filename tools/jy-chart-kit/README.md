# jy-chart-kit — 종엽 개인 차트 양식 패키지

## 설치
```
pip install matplotlib numpy pillow python-pptx playwright
python -m playwright install chromium     # 표 PNG 만들 때만
```
- 덱 차트 숫자 뽑기에는 LibreOffice(`soffice`)가 필요 (macOS: `brew install --cask libreoffice`)
- 한글 글꼴: Noto Sans KR / 맑은 고딕 / Apple SD Gothic Neo 중 있는 것을 자동 사용

## 빠른 확인
```
python examples/make_examples.py     # out/examples/ 에 기준 차트 6장
```

## 직접 그리기
```python
import jychart as j
j.bar('out/재고', ['1Q24','2Q24','3Q24'], {'PC': [10, 10, 14]}, unit='(주)', size=j.SIZE['A'])
j.bar_line('out/DRAM', years, gb, growth, 'GB/Sys(좌)', '성장률(우)', unit='(GB)', unit_right='(YoY)', forecast_from=8)
j.stack('out/서버', years, {'기업향': a, '클라우드': b, '통신': c}, unit='(백만 대)')
j.line('out/가격', months, {'DRAM': d, 'NAND': n}, unit='(USD)')
```

## 덱 일괄 변환
```
python convert_deck.py 덱.pptx                    # 차트 PNG + data.json
python convert_deck.py 덱.pptx --swap --navy      # 덱에 바꿔 넣고 빨간 글씨 → 네이비 굵게
python convert_deck.py 덱.pptx --pages 3 4        # 특정 페이지만
```

## Codex / ChatGPT 에서 쓰기
- 이 폴더를 작업 폴더로 열면 Codex가 `AGENTS.md` 를 자동으로 읽는다.
- 요청 예: "AGENTS.md 규칙대로 덱.pptx 5페이지 차트를 차트만 PNG로 만들어줘"
- ChatGPT(코드 실행)에는 zip을 올리고 "AGENTS.md를 먼저 읽고 그 규칙대로 작업해"라고 시작.
