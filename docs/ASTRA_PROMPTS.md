# GPT-6.3 Astra(Codex·ChatGPT)에서 Lucyeobi 보고서 만들기

## 0. 어디서 돌릴까

| 방법 | 적합한 경우 | 준비물 |
|---|---|---|
| **Codex (권장)** | 저장소를 그대로 쓰고 PDF까지 자동 생성 | GitHub 저장소 `leejyeobi-lab/Yeobi-Claude` 연결 |
| ChatGPT (웹) | 저장소 없이 대화로 진행 | 저장소 ZIP(또는 `tools/` 폴더 ZIP) 첨부, 코드 실행 기능 |

Codex는 저장소 루트의 `AGENTS.md`를 자동으로 읽는다. 규칙(색·로고·표지·수치 원칙)은 모두 거기에 있으므로 프롬프트에는 **주제와 요구사항만** 쓰면 된다.

---

## 1. Codex — 최초 1회 설정 프롬프트

```
이 저장소의 AGENTS.md를 읽고 규칙을 요약해 줘.
그다음 bash tools/report_builder/setup.sh 를 실행하고,
bash tools/report_builder/run.sh fed2027 /tmp/test.pdf 로 기존 보고서가 다시 만들어지는지 확인해 줘.
출력에 "no overflow"와 페이지 수가 나오면 성공이야.
```

> 클라우드 환경에서 `fonts.gstatic.com`, `registry.npmjs.org`, `pypi.org` 접속이 허용돼 있어야 한다. 막혀 있으면 환경 설정의 허용 도메인에 추가한다.

## 2. Codex — 새 보고서 프롬프트 (템플릿)

```
AGENTS.md 규칙대로 새 리서치 보고서를 만들어 줘.

주제: {예: 2027년 원/달러 환율 전망}
핵심 질문: {예: 한미 금리차 확대가 원화에 주는 압력과 수출 호조의 상쇄 효과}
기준일: {YYYY-MM-DD}
분량: 표지·목차·요약 포함 12~15쪽
표지 부제: {한 줄 결론. 비워두면 네가 제안}
표지 그림: {예: 저울 위의 달러와 원화, 기울어진 쪽만 코랄} (비워두면 주제에 맞게 제안)

진행 순서:
1) 데이터 역할: 필요한 수치를 원자료(중앙은행·통계기관·공시·주요 언론)에서 찾아 표로 정리하고, 출처 URL을 붙여서 먼저 보여줘.
   출처끼리 엇갈리면 더 찾아서 확정하고, 확인 안 되는 수치는 빼.
2) 리서치 → 운용 → 투자자 검증 역할 순서로 분석하고, 투자자 검증 결과는 보고서가 아니라 나한테 따로 알려줘.
3) tools/report_builder/fed2027 를 복사해 tools/report_builder/{폴더명} 을 만들고
   make_charts.py(차트), build.py(페이지), cover_art.py(표지 일러스트 함수 추가)를 작성해.
4) bash tools/report_builder/run.sh {폴더명} reports/{YYYYMMDD}_{Topic}.pdf 로 PDF를 만들고
   "no overflow"를 확인한 뒤, 각 페이지를 이미지로 렌더링해 겹침·잘림이 없는지 직접 확인해.
5) reports/{YYYYMMDD}_{Topic}.md 에 요약과 출처 링크를 저장하고 커밋해.
```

## 3. 수정 요청 프롬프트 예시

```
표지 그림을 {설명}으로 바꾸고 다시 렌더링해 줘. 코랄은 한 곳에만.
```
```
{N}쪽 차트 색을 옆 차트와 맞춰 줘 (이전=잉크, 최근=코랄).
```
```
자료 줄에서 일자와 인용 매체를 빼고 원출처 기관명만 남겨 줘.
```
```
"확인 필요"가 남은 곳이 있으면 원자료를 다시 찾아 확정하고, 못 찾으면 그 수치를 빼 줘.
```

## 4. ChatGPT(웹)에서 쓸 때

저장소 없이 대화창에서 할 때는 `tools/` 폴더를 ZIP으로 첨부하고 아래처럼 시작한다.

```
첨부한 tools.zip을 풀고 tools/jy-chart-kit/AGENTS.md 와 이 대화의 규칙을 따라 보고서를 만들어 줘.
[여기에 저장소 루트 AGENTS.md 내용 전체를 붙여넣기]

주제: {…}  (이하 2번 템플릿과 동일)
PDF 생성은 tools/report_builder/run.sh 를 쓰되, Playwright(Chromium)를 쓸 수 없으면
같은 HTML을 WeasyPrint로 PDF 변환해 줘. 한글 폰트는 Noto Sans KR을 써.
```

> 웹 ChatGPT의 코드 실행 환경은 인터넷 접속·브라우저 설치가 제한될 수 있다. 그 경우 폰트 파일(Noto Sans KR TTF)과 `@fontsource/noto-sans-kr` 패키지를 ZIP에 함께 넣어 첨부한다.

## 5. Claude Code와 다른 점

| 항목 | Claude Code | Codex / GPT-6.3 Astra |
|---|---|---|
| 지침 파일 | `CLAUDE.md` | `AGENTS.md` (내용 동일) |
| 역할 분담 | `.claude/agents/` 서브에이전트 | 한 세션에서 역할을 순서대로 수행 (프롬프트 2번의 "진행 순서") |
| 긴 작업 | 세션 안에서 진행 | 장시간 작업은 persistent 모드에 맡길 수 있음 |
| 빌드 | `tools/report_builder/run.sh` | 동일 |
