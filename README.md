# Yeobi-Claude

투자 리서치·운용 조직을 Claude Code 에이전트 7명으로 구성한 저장소입니다.

## 에이전트

| 에이전트 | 한글 역할 |
|---|---|
| `research-strategist` | 리서치: 투자전략 |
| `research-equity-analyst` | 리서치: 기업분석 |
| `data-engineer` | 데이터 수집 및 가공 |
| `pm-fixed-income` | 운용: 채권 운용역 |
| `pm-equity` | 운용: 주식 운용역 |
| `investor-experienced` | 일반 투자자: 투자 경력 10년 차 |
| `investor-novice` | 일반 투자자: 투자 경력 6개월~1년 |

각 에이전트의 성격, 역할, 산출물 형식은 `.claude/agents/` 폴더의 파일에서 수정할 수 있습니다.

## 사용 방법

Claude Code에서 이 저장소를 열고 요청하면 됩니다.

- 팀 전체 흐름: `미국 금리 인하가 국내 시장에 미칠 영향을 팀 전체 흐름으로 분석해 줘`
- 특정 에이전트 지정: `research-equity-analyst로 삼성전자 3분기 실적 분석해 줘`
- 투자자 반응 확인: `이 보고서를 investor-novice와 investor-experienced에게 보여주고 반응 정리해 줘`

작업 흐름과 공통 원칙은 `CLAUDE.md`에 있습니다.

## 유의 사항

이 저장소의 결과물은 참고용 분석이며 투자 권유가 아닙니다.
