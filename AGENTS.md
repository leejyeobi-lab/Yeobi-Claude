# Lucyeobi Research — 리서치 보고서 작업 지침 (Codex / GPT-6.3 Astra / Claude 공통)

이 저장소에서 투자 리서치 보고서를 만들 때 따르는 규칙이다. Codex는 이 파일을, Claude Code는 `CLAUDE.md`를 읽는다. 두 파일의 규칙은 같다.

## 1. 역할 (한 세션에서 순서대로 수행)

| 단계 | 역할 | 하는 일 |
|---|---|---|
| 1 | 데이터 | 지표·재무 수치를 원자료에서 수집·정리 (공시, 중앙은행·통계기관 발표, 신뢰할 수 있는 보도) |
| 2 | 리서치 | 투자전략(매크로·금리·자산배분)과 기업분석(실적·재무·밸류에이션) |
| 3 | 운용 | 채권 운용역·주식 운용역 관점에서 전략으로 바꿈 (비중 확대/축소, 바꿀 조건) |
| 4 | 투자자 검증 | 경력 10년 차 투자자, 경력 6개월~1년 투자자 관점에서 질문·반응을 만들고 보고서에 반영 |
| 5 | 종합 | PDF + 마크다운 보고서를 `reports/`에 저장 |

각 역할의 상세 정의는 `.claude/agents/*.md`를 참고한다.

## 2. 수치 원칙

- 원자료로 **직접 확인한 수치만** 쓴다. 출처끼리 엇갈리면 더 찾아서 확정한다.
- 끝내 확인되지 않는 수치는 지어내지도, "확인 필요"로 남기지도 말고 **보고서에서 뺀다**.
- 결과물은 한국어. 참고용 분석이며 투자 권유가 아니다. 민감 정보는 파일에 저장하지 않는다.

## 3. 보고서 양식 (A4 가로 PDF)

- 구성: 표지 → 목차 → Executive Summary → 섹션 페이지(헤드라인 + 불릿 3~4개 + 차트·표 2개).
- PDF에 넣지 않는 것: 출처(Appendix), Compliance, 투자자 검증 페이지. 투자자 검증 결과는 사용자에게 대화로만 보고한다.
- `자료:` 줄은 기관·원출처 이름만 (일자·"인용 보도"·중간 매체 이름 없음). 상세 출처 링크는 마크다운 보고서에 정리.
- 작성자: 표지 왼쪽에 **Researcher 이종엽**. 에이전트·역할 이름은 쓰지 않는다.
- 브랜드: **Lucyeobi Research**. 로고는 잉크 네이비 L 획 + 오른쪽 위 코랄 사각, "Lucyeobi"(굵게) + "Research"(슬레이트).
- 표지: 주제 일러스트가 페이지 전체를 덮는 전면 디자인. 잉크 선화 + 코랄 포인트 1개, 연회색 배경. 왼쪽 위 제목·부제, 왼쪽 아래 작성자·로고. 상단은 잉크 헤어라인 + 왼쪽 코랄 마커(다색 띠 금지).
- 본문 머리말: "LUCYEOBI RESEARCH" + 밑줄 왼쪽 코랄 마커.
- 다른 증권사의 로고·브랜드·색 체계는 쓰지 않는다. 본문 강조는 네이비 굵게.
- 파일명은 영문: `reports/YYYYMMDD_Topic.pdf`, `reports/YYYYMMDD_Topic.md`.

## 4. 차트

- `tools/jy-chart-kit/AGENTS.md` 규칙과 `jychart` 코드로만 그린다. 잉크 `#1B2A41` + 코랄 `#E4572E`(강조 1개), 격자선 없음, "굵은 제목 + 연회색 선 + 차트 + 자료:" 프레임.
- 비교 차트(이전 vs 최근)는 이전=잉크, 최근=코랄로 같은 페이지의 다른 차트와 색을 맞춘다.

## 5. 구현 (그대로 실행)

```bash
bash tools/report_builder/setup.sh                       # 최초 1회: matplotlib, 한글 폰트, Playwright
bash tools/report_builder/run.sh fed2027 reports/20261215_Fed_2027_Outlook.pdf
```

새 보고서를 만들 때:
1. `tools/report_builder/fed2027/`를 복사해 `tools/report_builder/<주제>/`를 만든다.
2. `<주제>/make_charts.py`: 확인한 수치로 `jychart` 차트를 정의한다.
3. `<주제>/build.py`: `rb_common`의 `page()`, `section()`, `panel()`, `table()`로 페이지를 쓰고, 표지는 `cover_art.py`의 `cover_html()` + 주제에 맞는 `*_full()` 일러스트(없으면 새로 그림)를 쓴다.
4. `bash tools/report_builder/run.sh <주제> reports/YYYYMMDD_Topic.pdf` 실행. 출력에 `no overflow`가 나와야 한다.
5. PDF 페이지를 이미지로 확인(`pdftoppm -r 50 -png`)하고, 마크다운 보고서(출처 링크 포함)를 함께 저장한다.
