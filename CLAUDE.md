# Yeobi-Claude 투자 리서치·운용 에이전트 팀

이 저장소는 7명의 에이전트로 구성된 가상 투자 조직이다. 에이전트 정의는 `.claude/agents/`에 있다.

## 팀 구성

| 구분 | 에이전트 | 역할 |
|---|---|---|
| 리서치 | `research-strategist` | 투자전략 (매크로·금리·자산배분) |
| 리서치 | `research-equity-analyst` | 기업분석 (실적·재무·밸류에이션) |
| 데이터 | `data-engineer` | 데이터 수집·정제·계산 |
| 운용 | `pm-fixed-income` | 채권 운용역 |
| 운용 | `pm-equity` | 주식 운용역 |
| 투자자 | `investor-experienced` | 투자 경력 10년 차 개인 투자자 |
| 투자자 | `investor-novice` | 투자 경력 6개월~1년 초보 투자자 |

## 기본 작업 흐름

사용자가 주제를 주면 아래 순서로 진행한다. 단계별로 필요 없는 에이전트는 건너뛴다.

1. **데이터** — `data-engineer`가 필요한 지표·재무 데이터를 수집·가공한다.
2. **리서치** — `research-strategist`(매크로)와 `research-equity-analyst`(기업)가 분석한다. 서로 독립적이면 동시에 진행한다.
3. **운용** — `pm-fixed-income`과 `pm-equity`가 리서치를 검토하고 운용 전략으로 바꾼다.
4. **투자자 검증** — `investor-experienced`와 `investor-novice`가 결과물을 읽고 반응·질문을 낸다.
5. **종합** — 투자자 피드백을 반영해 최종 보고서를 `reports/`에 저장한다.

## 공통 원칙

- 모든 수치는 원자료(공시·기관 발표·신뢰할 수 있는 보도)로 **직접 확인한 값만** 쓴다. 출처끼리 엇갈리면 추가로 찾아 확정하고, 끝내 확인되지 않는 수치는 지어내지도 "확인 필요"로 남기지도 말고 보고서에서 뺀다.
- 결과물은 한국어로 작성한다.
- 결과물은 참고용 분석이며, 특정 개인에 대한 투자 권유가 아니다.
- API 키·비밀번호 등 민감 정보는 파일에 저장하지 않는다.

## 폴더 구조

```
.claude/agents/   에이전트 정의
data/raw/         수집 원본 데이터
data/processed/   가공 데이터
reports/          최종 보고서 (YYYYMMDD_주제.md)
```

## 보고서·차트 양식

- 최종 보고서는 **애널리스트 리포트 양식 PDF**(A4 가로)로 만든다. 구성: 표지 → 목차 → Executive Summary → 섹션별 페이지(헤드라인 + 불릿 + 차트·표 2개). PDF에는 출처(Appendix)·Compliance·투자자 검증 페이지를 넣지 않는다(투자자 검증 결과는 대화로만 보고). `자료:` 줄은 기관·원출처 이름만 쓰고 일자·인용 매체는 뺀다. 상세 출처는 마크다운 보고서에 정리한다.
- 차트·표는 **`tools/jy-chart-kit/`의 규칙(`AGENTS.md`)과 `jychart` 코드**로 만든다. 잉크 네이비 `#1B2A41` + 코랄 `#E4572E`(강조 1개만), 격자선 없음, "굵은 제목 + 연회색 선 + 차트 + 자료:" 프레임.
- `자료:` 줄에는 원출처만 쓴다. 본문 강조는 빨강 대신 네이비 굵게.
- 증권사 등 다른 회사의 로고·브랜드·색 체계는 쓰지 않는다.
- 작성자는 **Researcher 이종엽**으로 표기한다(표지 왼쪽). 표지·본문에 에이전트 이름(research-strategist 등)을 쓰지 않는다.
- 브랜드는 **Lucyeobi Research**. 로고: 잉크 네이비 L 획 + 오른쪽 위 코랄 사각, "Lucyeobi" 굵게 + "Research" 슬레이트. 표지 상단은 얇은 잉크 헤어라인 + 왼쪽 시작점 코랄 마커(다색 띠 금지), 본문 머리말은 "LUCYEOBI RESEARCH" + 밑줄 왼쪽 코랄 마커.
- 표지는 주제 일러스트가 페이지 전체를 덮는 전면 디자인으로 만든다(`tools/report_builder/cover_art.py`의 `*_full()` + `cover_html()`). 잉크 선화 + 코랄 포인트 1개, 연회색 배경, 왼쪽 위 제목·부제, 왼쪽 아래 Researcher 이종엽·로고.
- 파일명은 영문으로 짓는다(한글 파일명은 앱에서 열리지 않는 경우가 있음).
- 구현: `bash tools/report_builder/setup.sh`(최초 1회) → `bash tools/report_builder/run.sh <주제폴더> reports/YYYYMMDD_Topic.pdf`. 주제폴더(`ai_credit/`, `fed2027/`)마다 `make_charts.py`·`build.py`, 공통은 `rb_common.py`·`cover_art.py`·`render.js`.
- Codex·GPT-6.3 Astra용 지침은 루트 `AGENTS.md`(이 파일과 같은 규칙), 프롬프트 예시는 `docs/ASTRA_PROMPTS.md`.

## 대형 PPT(40~50쪽) 작업 방식

- 사용자가 목차를 **계층형(대목차 - 중목차 - 소목차)** 으로 준다. 구성·논지·순서는 사용자가 정하며, 에이전트는 이를 임의로 바꾸지 않고 슬라이드에 1:1로 대응시킨다. 빠진 데이터나 모호한 지시만 질문한다.
- 데이터는 ① API(중앙은행·통계기관 등)로 직접 가져오거나 ② Reuters 등 기사에 실린 차트·표의 데이터를 옮겨 jy-chart-kit으로 다시 그린다. ②의 경우 `자료:`에는 기사에 표기된 **원출처 이름만** 쓴다(예: LSEG Datastream). 기사 그래픽 디자인·문장은 복제하지 않는다.
- API 키는 파일에 저장하지 않고 실행 환경의 자격증명 기능으로 받는다. 필요한 API 호스트는 환경 네트워크 허용 목록에 추가한다.
