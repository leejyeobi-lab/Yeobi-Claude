// 파마리서치 3Q26 실적 발표 IR 자료 (지원 포트폴리오용 샘플, 회사 공식 자료 아님)
// 수치: 회사 IR 실적 Review 1Q26·2Q26·3Q26(잠정) + 2025 사업보고서. 단위 억원(백만원 ÷ 100 반올림)
// 실행: node build_deck.js <출력.pptx>   (pptxgenjs 필요: npm install pptxgenjs)
const pptxgen = require("pptxgenjs");
const path = require("path");

const OUT = process.argv[2] || "PharmaResearch_3Q26_IR.pptx";
const SKILL = process.env.PPTX_SKILL_DIR;

const THEME = {
  name: "PR IR Teal",
  headFontFace: "Paperlogy 5 Medium",
  bodyFontFace: "Paperlogy 4 Regular",
  colors: {
    dk1: "1F2A2E", lt1: "FFFFFF", dk2: "0F3D3E", lt2: "EEF4F2",
    accent1: "0F3D3E", accent2: "5E9C8F", accent3: "B8D3CB",
    accent4: "C8A96A", accent5: "6B7A7D", accent6: "DCE7E4",
    hlink: "0F3D3E", folHlink: "5E9C8F",
  },
};
const H = THEME.colors; // 차트 등 hex 전용 옵션에 사용
// Paperlogy는 굵기마다 별도 글꼴 → 굵게는 가짜 볼드 대신 Medium, 캡션은 Light
const MED = "Paperlogy 5 Medium", LIGHT = "Paperlogy 3 Light", XLIGHT = "Paperlogy 2 ExtraLight";
const BG = require("path").join(__dirname, "cover_bg.jpg");

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "파마리서치 3Q26 실적 발표 (샘플)";
pres.author = "이종엽";
const C = pres.SchemeColor;

const FOOT = "PharmaResearch  |  2026년 3분기 실적 발표  ·  공개 자료 기반 작성 샘플 (회사 공식 자료 아님)";

// ---------- 레이아웃 ----------
pres.defineSlideMaster({
  title: "PR_COVER",
  background: { path: BG },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.9, y: 2.05, w: 7.2, h: 2.1, fontSize: 50, color: C.background1, valign: "bottom", align: "left", lineSpacingMultiple: 1.05, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.9, y: 4.35, w: 7.2, h: 0.6, fontSize: 24, fontFace: XLIGHT, color: C.accent3, valign: "top", align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "PR_SECTION",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 2.55, w: 3, h: 0.6, fontSize: 18, fontFace: MED, color: C.accent4 }, text: "" } },
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 3.1, w: 11.5, h: 1.1, fontSize: 36, color: C.background1, valign: "top", align: "left" }, text: "" } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.6, h: 0.3, fontSize: 10, color: C.accent3, align: "right" },
});
pres.defineSlideMaster({
  title: "PR_CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.6, 0.7, 0.6],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.38, w: 12.1, h: 0.7, fontSize: 28, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.08, w: 12.1, h: 0.5, fontSize: 16, color: C.accent5, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.6, y: 6.95, w: 10.5, h: 0.3, fontSize: 10, fontFace: LIGHT, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 12.3, y: 6.95, w: 0.45, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

// ---------- 공통 ----------
const Q = ["1Q25", "2Q25", "3Q25", "4Q25", "1Q26", "2Q26", "3Q26"];
const e = (a) => a.map((v) => Math.round(v / 100));
const REV = [116910, 140607, 135426, 143345, 146100, 178705, 171542];
const GP = [85446, 107198, 109144, 109429, 112926, 137547, 129973];
const OP = [44734, 55878, 61871, 51914, 57292, 66470, 62627];
const DEV = [69452, 84986, 76750, 83247, 79549, 96683, 87086];
const COS = [27913, 30771, 35183, 37778, 42155, 60171, 61986];
const PHA = [17177, 20452, 21987, 22924, 21419, 18399, 19358];
const D_DEV = [48295, 60718, 57165, 59694, 58404, 64497, 57126];
const X_DEV = [21157, 24269, 19584, 23553, 21145, 32186, 29960];
const D_COS = [10678, 11281, 13246, 12132, 15300, 16584, 19863];
const X_COS = [17235, 19489, 21937, 25647, 26854, 43587, 42123];
const X_TOT = [45262, 51892, 50526, 59259, 58777, 84017, 81608];
const pct = (a, b) => a.map((v, i) => Math.round((v / b[i]) * 1000) / 10);

const AX = () => ({
  catAxisLabelColor: H.accent5, valAxisLabelColor: H.accent5,
  catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
  catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt",
  valGridLine: { color: "E3E9E7", size: 0.75 }, catGridLine: { style: "none" },
  catAxisLineColor: "C9D3D0", valAxisLineShow: false,
  dataLabelFontSize: 10, dataLabelFontFace: "+mn-lt", dataLabelColor: H.dk1,
  legendFontSize: 11, legendFontFace: "+mn-lt", legendColor: H.dk1,
  titleFontFace: "+mn-lt", titleFontSize: 13, titleColor: H.dk2,
});

let n = 0;
function card(s, x, y, w, h, fill) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { type: "none" }, objectName: `card${++n}` });
}
function txt(s, text, o) {
  o = Object.assign({}, o);
  if (o.bold) { o.fontFace = o.fontFace || MED; delete o.bold; }
  s.addText(text, Object.assign({ isTextBox: true, margin: 0, fontSize: 14, color: C.text1, valign: "top" }, o, { objectName: o.objectName || `t${++n}` }));
}
function bullets(s, items, x, y, w, h, size) {
  s.addText(items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1, paraSpaceAfter: 8 } })),
    { isTextBox: true, x, y, w, h, fontSize: size || 14, color: C.text1, valign: "top", margin: 0, objectName: `b${++n}` });
}
function badge(s, label, x, y) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.42, h: 0.42, fill: { color: C.accent4 }, line: { type: "none" }, objectName: `badge${++n}` });
  txt(s, label, { x, y, w: 0.42, h: 0.42, fontSize: 13, bold: true, color: C.background1, align: "center", valign: "middle" });
}
function content(section, title, msg) {
  const s = pres.addSlide({ masterName: "PR_CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  if (msg) s.addText(msg, { placeholder: "body" });
  return s;
}
function source(s, t) {
  txt(s, t, { x: 0.6, y: 6.55, w: 12.1, h: 0.3, fontSize: 10, fontFace: LIGHT, color: C.accent5 });
}
const TH = (t) => ({ text: t, options: { fontFace: MED, color: C.background1, fill: { color: C.text2 }, align: "center" } });
const TD = (t, o) => {
  o = Object.assign({ align: "center" }, o || {});
  if (o.bold) { o.fontFace = MED; delete o.bold; }
  return { text: String(t), options: o };
};

// ================= 1. 표지 =================
pres.addSection({ title: "표지" });
{
  const s = pres.addSlide({ masterName: "PR_COVER", sectionTitle: "표지" });
  txt(s, "INVESTOR RELATIONS", { x: 0.9, y: 1.35, w: 6, h: 0.4, fontSize: 14, fontFace: LIGHT, color: C.accent4, charSpacing: 6 });
  s.addText("2026년 3분기\n실적 발표", { placeholder: "title" });
  s.addText("3Q26 Earnings Release", { placeholder: "body" });
  txt(s, "PharmaResearch", { x: 0.9, y: 5.55, w: 5, h: 0.45, fontSize: 20, fontFace: MED, color: C.background1 });
  txt(s, "2026. 12", { x: 0.9, y: 6.0, w: 5, h: 0.35, fontSize: 14, fontFace: LIGHT, color: C.accent3 });
  txt(s, "본 자료는 회사가 공개한 IR 자료와 사업보고서를 바탕으로 IR 직무 지원자(이종엽)가 작성한 샘플이며, 파마리서치의 공식 자료가 아닙니다.",
    { x: 0.9, y: 6.6, w: 5.6, h: 0.5, fontSize: 10, fontFace: LIGHT, color: C.accent3 });
  s.addNotes("표지. 본 자료는 회사 공식 자료가 아니라 공개 자료로 재구성한 IR 자료 작성 샘플임을 먼저 밝힌다.");
}

// ================= 2. 유의사항 =================
pres.addSection({ title: "유의사항·목차" });
{
  const s = content("유의사항·목차", "유의사항", "Disclaimer");
  card(s, 0.6, 1.8, 12.1, 4.6);
  bullets(s, [
    "본 자료에 포함된 2026년 분기 재무실적은 한국채택국제회계기준(K-IFRS) 연결 기준 잠정치로, 외부감사인의 감사가 완료되지 않은 상태에서 작성되었습니다. 감사 결과에 따라 변경될 수 있습니다.",
    "2025년 연간 실적은 2026년 3월 19일 공시된 사업보고서(감사 완료) 기준입니다.",
    "본 자료의 금액은 백만원 단위 공시 수치를 억원 단위로 반올림해 표기했으며, 합계와 비율은 반올림으로 인해 일부 차이가 있을 수 있습니다.",
    "본 자료는 투자 권유를 목적으로 하지 않으며, 투자 판단의 책임은 투자자 본인에게 있습니다.",
    "본 자료는 IR 직무 지원을 위한 작성 샘플로, 파마리서치의 공식 입장이나 전망을 담고 있지 않습니다.",
  ], 1.0, 2.15, 11.3, 4.0, 15);
  s.addNotes("실제 IR 자료와 같은 형식으로 잠정 실적, 단위, 반올림 기준을 명시했다.");
}

// ================= 3. 목차 =================
{
  const s = content("유의사항·목차", "Contents", "");
  const items = [["01", "3Q26 Highlights", "핵심 실적과 메시지"], ["02", "실적 요약", "손익, 분기 추이, 누적 실적"],
    ["03", "사업부문별 실적", "의료기기 · 화장품 · 의약품, 내수 · 수출"], ["04", "글로벌 사업", "리쥬란 해외 허가, 지역별 비중, 주요 활동"],
    ["05", "Appendix", "연간 실적, 주주 구성"]];
  items.forEach(([no, t, d], i) => {
    const y = 1.55 + i * 1.0;
    card(s, 0.6, y, 12.1, 0.82, i % 2 ? C.background1 : C.background2);
    txt(s, no, { x: 1.0, y, w: 1.0, h: 0.82, fontSize: 26, bold: true, color: C.accent4, valign: "middle" });
    txt(s, t, { x: 2.2, y, w: 4.6, h: 0.82, fontSize: 20, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, { x: 6.9, y, w: 5.6, h: 0.82, fontSize: 15, color: C.accent5, valign: "middle" });
  });
  s.addNotes("다섯 파트로 구성: 하이라이트, 실적 요약, 사업부문, 글로벌, 부록.");
}

// ================= 4. Highlights =================
pres.addSection({ title: "3Q26 Highlights" });
{
  const s = content("3Q26 Highlights", "3Q26 Highlights", "매출 1,715억원(+27% YoY), 수출이 성장을 이끌며 수출 비중 48%로 확대");
  const st = [["1,715", "억원", "매출액", "+27% YoY"], ["626", "억원", "영업이익", "+1% YoY · 이익률 36.5%"],
    ["48", "%", "수출 비중", "수출 816억원 · +62% YoY"], ["53", "개국", "리쥬란 해외 품목허가", "2026년 25개국 추가"]];
  st.forEach(([v, u, l, d], i) => {
    const x = 0.6 + i * 3.075;
    card(s, x, 1.8, 2.85, 2.2);
    s.addText([{ text: v, options: { fontSize: 44, fontFace: MED, color: C.text2 } }, { text: " " + u, options: { fontSize: 18, color: C.text2 } }],
      { isTextBox: true, x: x + 0.25, y: 1.95, w: 2.45, h: 0.95, margin: 0, valign: "bottom", objectName: `stat${i}` });
    txt(s, l, { x: x + 0.25, y: 2.95, w: 2.45, h: 0.4, fontSize: 15, bold: true, color: C.text1 });
    txt(s, d, { x: x + 0.25, y: 3.38, w: 2.45, h: 0.5, fontSize: 12, color: C.accent5 });
  });
  const msgs = [["1", "글로벌 성장", "화장품 수출 421억원(+92%), 의료기기 수출 300억원(+53%). 유럽·오세아니아가 의료기기 수출의 40%"],
    ["2", "화장품 성장축 확대", "화장품 매출 620억원(+76%). 미국 세포라 580개 매장 입점, 중국 Chicmax와 MOU"],
    ["3", "국내 리쥬란 견조", "국내 의료기기 571억원으로 전년 수준 유지(전년 동기 +59%의 높은 기저)"]];
  msgs.forEach(([no, h, d], i) => {
    const y = 4.3 + i * 0.75;
    badge(s, no, 0.6, y + 0.05);
    txt(s, h, { x: 1.2, y, w: 2.6, h: 0.55, fontSize: 16, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, { x: 3.9, y, w: 8.8, h: 0.55, fontSize: 14, valign: "middle" });
  });
  source(s, "주: 잠정 실적, 연결 기준");
  s.addNotes("핵심 메시지 세 가지: 수출 중심 성장, 화장품 성장축 확대, 국내 리쥬란 견조. 영업이익률 하락(45.7%→36.5%)은 화장품 비중 확대에 따른 사업 믹스 변화로 설명한다.");
}

// ================= 5. 요약 손익 =================
pres.addSection({ title: "실적 요약" });
{
  const s = content("실적 요약", "요약 손익계산서", "매출 +27% 성장, 영업이익률 36.5% 유지");
  const rows = [
    [TH("(억원)"), TH("3Q25"), TH("2Q26"), TH("3Q26"), TH("QoQ"), TH("YoY")],
    [TD("매출액", { bold: true, align: "left" }), TD("1,354"), TD("1,787"), TD("1,715", { bold: true }), TD("-4%"), TD("+27%", { bold: true, color: C.accent2 })],
    [TD("  내수", { align: "left" }), TD("849"), TD("947"), TD("899"), TD("-5%"), TD("+6%")],
    [TD("  수출", { align: "left" }), TD("505"), TD("840"), TD("816"), TD("-3%"), TD("+62%", { bold: true, color: C.accent2 })],
    [TD("매출총이익", { bold: true, align: "left" }), TD("1,091"), TD("1,375"), TD("1,300", { bold: true }), TD("-6%"), TD("+19%")],
    [TD("  매출총이익률", { align: "left", color: C.accent5 }), TD("80.6%", { color: C.accent5 }), TD("77.0%", { color: C.accent5 }), TD("75.8%", { color: C.accent5 }), TD("-1.2%p", { color: C.accent5 }), TD("-4.8%p", { color: C.accent5 })],
    [TD("영업이익", { bold: true, align: "left" }), TD("619"), TD("665"), TD("626", { bold: true }), TD("-6%"), TD("+1%")],
    [TD("  영업이익률", { align: "left", color: C.accent5 }), TD("45.7%", { color: C.accent5 }), TD("37.2%", { color: C.accent5 }), TD("36.5%", { color: C.accent5 }), TD("-0.7%p", { color: C.accent5 }), TD("-9.2%p", { color: C.accent5 })],
    [TD("당기순이익", { bold: true, align: "left" }), TD("509"), TD("562"), TD("302", { bold: true }), TD("-46%"), TD("-41%")],
  ];
  s.addTable(rows, { x: 0.6, y: 1.8, w: 8.2, colW: [2.2, 1.2, 1.2, 1.2, 1.2, 1.2], rowH: 0.5, fontSize: 14, color: C.text1,
    border: { type: "solid", pt: 0.5, color: "D5DFDC" }, valign: "middle", objectName: "pl" });
  card(s, 9.2, 1.8, 3.5, 4.5);
  txt(s, "Comment", { x: 9.5, y: 2.0, w: 3.0, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  bullets(s, ["수출 +62%가 외형 성장을 주도", "화장품 비중 확대(26%→36%)로 매출총이익률 75.8%", "영업이익은 626억원으로 전년 수준 유지", "당기순이익 302억원: 영업외 손익 영향"],
    9.5, 2.5, 3.0, 3.6, 14);
  source(s, "주: 잠정 실적, 연결 기준. 억원 미만 반올림");
  s.addNotes("예상 질문: 순이익이 왜 41% 줄었나? 답변 방향: 영업이익은 +1%로 증가했고 감소분은 모두 영업외 손익·법인세 단계에서 발생. 반복·일회성 항목을 분기보고서 기준으로 나눠 설명한다.");
}

// ================= 6. 분기 추이 =================
{
  const s = content("실적 요약", "분기 실적 추이", "7개 분기 연속 매출 1,100억원 이상, 2Q26 분기 최대 매출 1,787억원");
  s.addChart(pres.charts.BAR, [{ name: "매출액", labels: Q, values: e(REV) }], Object.assign(AX(), {
    x: 0.6, y: 1.75, w: 6.4, h: 4.7, barDir: "col", chartColors: [H.dk2], showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0", showLegend: false, showTitle: true, title: "매출액 (억원)", barGapWidthPct: 70,
    valAxisMinVal: 0, objectName: "rev" }));
  s.addChart(pres.charts.LINE, [{ name: "매출총이익률", labels: Q, values: pct(GP, REV) }, { name: "영업이익률", labels: Q, values: pct(OP, REV) }],
    Object.assign(AX(), { x: 7.2, y: 1.75, w: 5.5, h: 4.7, chartColors: [H.accent2, H.accent4], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
      showValue: true, dataLabelPosition: "t", dataLabelFormatCode: "0.0", valAxisMinVal: 20, valAxisMaxVal: 90, valAxisLabelFormatCode: "0",
      showLegend: true, legendPos: "b", showTitle: true, title: "이익률 (%)", objectName: "margin" }));
  source(s, "주: 잠정 실적, 연결 기준");
  s.addNotes("매출은 2Q26 분기 최대, 3Q26은 두 번째. 이익률은 4Q25 이후 36~39% 구간에서 안정.");
}

// ================= 7. 누적 =================
{
  const s = content("실적 요약", "누적 실적 (1~3분기)", "누적 매출 4,963억원(+26%), 영업이익 1,864억원(+15%)");
  s.addChart(pres.charts.BAR, [{ name: "1~3Q25", labels: ["매출액", "매출총이익", "영업이익"], values: [3929, 3018, 1625] },
    { name: "1~3Q26", labels: ["매출액", "매출총이익", "영업이익"], values: [4963, 3804, 1864] }], Object.assign(AX(), {
    x: 0.6, y: 1.75, w: 7.4, h: 4.7, barDir: "col", chartColors: [H.accent3, H.dk2], showValue: true, dataLabelPosition: "outEnd",
    dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "t", barGapWidthPct: 60, valAxisMinVal: 0,
    showTitle: true, title: "누적 실적 (억원)", objectName: "ytd" }));
  const k = [["+26%", "매출액 성장", "3,929억원 → 4,963억원"], ["+26%", "매출총이익 성장", "3,018억원 → 3,804억원"], ["+15%", "영업이익 성장", "1,625억원 → 1,864억원 (이익률 37.6%)"]];
  k.forEach(([v, l, d], i) => {
    const y = 1.85 + i * 1.5;
    card(s, 8.4, y, 4.3, 1.3);
    txt(s, v, { x: 8.7, y: y + 0.15, w: 1.6, h: 1.0, fontSize: 30, bold: true, color: C.accent2, valign: "middle" });
    txt(s, l, { x: 10.35, y: y + 0.2, w: 2.2, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
    txt(s, d, { x: 10.35, y: y + 0.62, w: 2.25, h: 0.6, fontSize: 12, color: C.accent5 });
  });
  source(s, "주: 잠정 실적, 연결 기준. 분기 합산");
  s.addNotes("누적 기준으로 보면 성장 흐름이 분명하다. 1~3분기 매출 +26%, 영업이익 +15%.");
}

// ================= 8. 사업부별 =================
pres.addSection({ title: "사업부문별 실적" });
{
  const s = content("사업부문별 실적", "사업부문별 매출", "화장품이 매출 증가분의 74%를 기여하며 두 번째 성장축으로 자리매김");
  s.addChart(pres.charts.BAR, [{ name: "의료기기", labels: Q, values: e(DEV) }, { name: "화장품", labels: Q, values: e(COS) }, { name: "의약품", labels: Q, values: e(PHA) }],
    Object.assign(AX(), { x: 0.6, y: 1.75, w: 7.4, h: 4.7, barDir: "col", barGrouping: "stacked", chartColors: [H.dk2, H.accent4, H.accent2],
      showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: "#,##0", dataLabelColor: H.lt1, valAxisLabelFormatCode: "#,##0",
      showLegend: true, legendPos: "t", barGapWidthPct: 55, showTitle: true, title: "사업부문별 매출 (억원, 기타 제외)", objectName: "seg" }));
  const rows = [[TH("3Q26"), TH("매출"), TH("비중"), TH("YoY")],
    [TD("의료기기", { align: "left" }), TD("871"), TD("51%"), TD("+13%")],
    [TD("화장품", { align: "left" }), TD("620", { bold: true }), TD("36%"), TD("+76%", { bold: true, color: C.accent2 })],
    [TD("의약품", { align: "left" }), TD("194"), TD("11%"), TD("-12%")],
    [TD("기타", { align: "left" }), TD("31"), TD("2%"), TD("-")],
    [TD("합계", { bold: true, align: "left" }), TD("1,715", { bold: true }), TD("100%"), TD("+27%", { bold: true })]];
  s.addTable(rows, { x: 8.4, y: 1.85, w: 4.3, colW: [1.3, 1.0, 1.0, 1.0], rowH: 0.48, fontSize: 14, color: C.text1,
    border: { type: "solid", pt: 0.5, color: "D5DFDC" }, valign: "middle", objectName: "segtbl" });
  txt(s, "전년 동기 대비 매출 증가 361억원 중 화장품 268억원, 의료기기 103억원", { x: 8.4, y: 5.0, w: 4.3, h: 0.9, fontSize: 13, color: C.accent5 });
  source(s, "주: 잠정 실적, 연결 기준. 단위 억원");
  s.addNotes("화장품은 1Q25 279억원에서 3Q26 620억원으로 매 분기 증가. 의약품은 국내 부진으로 두 분기 연속 감소.");
}

// ================= 9. 의료기기 =================
{
  const s = content("사업부문별 실적", "의료기기: 리쥬란", "수출 300억원(+53%)으로 해외 성장 가속, 국내는 높은 기저 속 571억원 유지");
  s.addChart(pres.charts.BAR, [{ name: "국내", labels: Q, values: e(D_DEV) }, { name: "수출", labels: Q, values: e(X_DEV) }],
    Object.assign(AX(), { x: 0.6, y: 1.75, w: 7.4, h: 4.7, barDir: "col", chartColors: [H.dk2, H.accent2], showValue: true, dataLabelPosition: "outEnd",
      dataLabelFormatCode: "#,##0", dataLabelFontSize: 9, valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "t", barGapWidthPct: 50, valAxisMinVal: 0,
      showTitle: true, title: "의료기기 국내·수출 매출 (억원)", objectName: "dev" }));
  const k = [["수출", "300억원", "+53% YoY · 유럽·오세아니아 비중 40%"], ["국내", "571억원", "전년 수준 · 전년 동기 +59% 성장의 높은 기저"], ["합계", "871억원", "+13% YoY · 매출의 51%"]];
  k.forEach(([l, v, d], i) => {
    const y = 1.85 + i * 1.5;
    card(s, 8.4, y, 4.3, 1.3);
    txt(s, l, { x: 8.7, y: y + 0.18, w: 1.2, h: 0.4, fontSize: 14, bold: true, color: C.accent5 });
    txt(s, v, { x: 8.7, y: y + 0.55, w: 1.9, h: 0.6, fontSize: 24, bold: true, color: C.text2 });
    txt(s, d, { x: 10.6, y: y + 0.2, w: 1.95, h: 0.95, fontSize: 12, color: C.text1, valign: "middle" });
  });
  source(s, "주: 잠정 실적, 연결 기준");
  s.addNotes("예상 질문: 국내 리쥬란 성장이 멈췄나? 답변 방향: 국내 의료기기 전년비 성장률 59%→43%→21%→6%→0%로 기저가 높아진 구간. 시술자 교육·임상 근거로 점유율을 지키고, 성장은 유럽 중심 수출이 담당한다.");
}

// ================= 10. 화장품 =================
{
  const s = content("사업부문별 실적", "화장품: 리쥬란 코스메틱", "화장품 매출 620억원(+76%), 수출이 68%를 차지하는 글로벌 브랜드로 성장");
  s.addChart(pres.charts.BAR, [{ name: "국내", labels: Q, values: e(D_COS) }, { name: "수출", labels: Q, values: e(X_COS) }],
    Object.assign(AX(), { x: 0.6, y: 1.75, w: 7.4, h: 4.7, barDir: "col", barGrouping: "stacked", chartColors: [H.accent3, H.accent4],
      showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "t",
      barGapWidthPct: 55, showTitle: true, title: "화장품 국내·수출 매출 (억원)", objectName: "cos" }));
  card(s, 8.4, 1.85, 4.3, 4.45);
  txt(s, "3Q26 주요 성과", { x: 8.7, y: 2.0, w: 3.8, h: 0.4, fontSize: 16, bold: true, color: C.text2 });
  bullets(s, ["수출 421억원(+92%), 국내 199억원(+50%)", "미국 세포라 580개 매장·온라인 입점 (세포라 × 올리브영 K-Beauty Edit)",
    "올리브영 어워즈 3관왕, 올리브영 페스타 LA Pick 1위", "중국 Chicmax(CCM)와 현지화 제품 협력 MOU"], 8.7, 2.5, 3.8, 3.7, 13);
  source(s, "주: 잠정 실적, 연결 기준");
  s.addNotes("예상 질문: 화장품 성장은 지속 가능한가? 답변 방향: 미국은 아마존 중심 온라인에서 세포라 오프라인으로, 중국은 현지 파트너와 현지화 제품으로 채널을 넓히는 단계.");
}

// ================= 11. 수출 =================
{
  const s = content("사업부문별 실적", "내수·수출 구조", "수출 816억원(+62%), 수출 비중 37%에서 48%로 1년 만에 11%p 확대");
  s.addChart(pres.charts.BAR, [{ name: "내수", labels: Q, values: [716, 887, 849, 841, 873, 947, 899] }, { name: "수출", labels: Q, values: e(X_TOT) }],
    Object.assign(AX(), { x: 0.6, y: 1.75, w: 7.4, h: 4.7, barDir: "col", barGrouping: "stacked", chartColors: [H.accent2, H.dk2],
      showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: "#,##0", dataLabelColor: H.lt1, valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "t",
      barGapWidthPct: 55, showTitle: true, title: "내수·수출 매출 (억원)", objectName: "exp" }));
  s.addChart(pres.charts.LINE, [{ name: "수출 비중", labels: Q, values: pct(X_TOT, REV) }], Object.assign(AX(), {
    x: 8.2, y: 1.75, w: 4.5, h: 4.7, chartColors: [H.accent4], lineSize: 2.5, lineDataSymbol: "circle", lineDataSymbolSize: 7,
    showValue: true, dataLabelPosition: "t", dataLabelFormatCode: "0.0", valAxisMinVal: 30, valAxisMaxVal: 55, valAxisLabelFormatCode: "0",
    showLegend: false, showTitle: true, title: "수출 비중 (%)", objectName: "expsh" }));
  source(s, "주: 잠정 실적, 연결 기준");
  s.addNotes("3Q25부터 화장품 수출이 의료기기 수출을 다섯 분기 연속 상회. 3Q26 수출은 화장품 421억원, 의료기기 300억원, 의약품 89억원.");
}

// ================= 12. 해외 허가 =================
pres.addSection({ title: "글로벌 사업" });
{
  const s = content("글로벌 사업", "리쥬란 해외 품목허가: 53개국", "2026년 유럽 중심 25개국 추가 허가, 중동·중남미로 확장");
  s.addChart(pres.charts.BAR, [{ name: "누적 허가국", labels: ["~2023", "2024", "2025", "1Q26", "2Q26", "3Q26"], values: [13, 23, 28, 48, 52, 53] }],
    Object.assign(AX(), { x: 0.6, y: 1.75, w: 6.2, h: 4.7, barDir: "col", chartColors: [H.dk2], showValue: true, dataLabelPosition: "outEnd",
      showLegend: false, barGapWidthPct: 60, valAxisMinVal: 0, valAxisMaxVal: 60, showTitle: true, title: "누적 허가 국가 수 (개국)", objectName: "appr" }));
  const reg = [["유럽·오세아니아", "36", "2026년 독일·이탈리아·스페인 등 21개국"], ["아시아", "9", "싱가포르·태국·베트남, 2026년 캄보디아"],
    ["중동", "4", "UAE·이스라엘, 2026년 사우디·레바논"], ["미주", "4", "칠레·멕시코·페루, 2026년 아르헨티나"]];
  reg.forEach(([r, v, d], i) => {
    const y = 1.85 + i * 1.12;
    card(s, 7.2, y, 5.5, 0.98, i === 0 ? C.accent6 : C.background2);
    txt(s, v, { x: 7.45, y, w: 0.9, h: 0.98, fontSize: 28, bold: true, color: C.text2, valign: "middle" });
    txt(s, r, { x: 8.45, y: y + 0.12, w: 4.1, h: 0.38, fontSize: 15, bold: true, color: C.text2 });
    txt(s, d, { x: 8.45, y: y + 0.5, w: 4.1, h: 0.4, fontSize: 12, color: C.accent5 });
  });
  source(s, "주: 품목허가 획득 시점 기준 집계. 리투아니아는 2Q22 최초 허가 후 1Q26 재허가로 1개국 집계");
  s.addNotes("1Q26에만 유럽 19개국과 사우디 등 20개국 허가. 허가 확대는 의료기기 수출 지역 구성 변화(유럽·오세아니아 30%→40%)로 이어지고 있다.");
}

// ================= 13. 지역별 비중 =================
{
  const s = content("글로벌 사업", "지역별 수출 비중", "의료기기는 유럽, 화장품은 미주가 아시아에 이은 두 번째 시장");
  const L5 = ["3Q25", "4Q25", "1Q26", "2Q26", "3Q26"];
  s.addChart(pres.charts.BAR, [{ name: "아시아", labels: L5, values: [65, 62, 54, 55, 53] }, { name: "유럽·오세아니아", labels: L5, values: [30, 32, 35, 39, 40] },
    { name: "중동·미주", labels: L5, values: [5, 6, 11, 6, 7] }], Object.assign(AX(), {
    x: 0.6, y: 1.75, w: 6.0, h: 4.7, barDir: "bar", barGrouping: "percentStacked", chartColors: [H.dk2, H.accent2, H.accent3],
    showValue: true, dataLabelPosition: "ctr", dataLabelColor: H.lt1, showLegend: true, legendPos: "t", barGapWidthPct: 45, catAxisOrientation: "maxMin",
    valAxisHidden: true, showTitle: true, title: "의료기기 수출 지역 비중 (%)", objectName: "rdev" }));
  s.addChart(pres.charts.BAR, [{ name: "아시아", labels: L5, values: [53, 51, 46, 45, 59] }, { name: "미주", labels: L5, values: [41, 33, 48, 38, 38] },
    { name: "유럽·중동", labels: L5, values: [6, 16, 6, 17, 3] }], Object.assign(AX(), {
    x: 6.8, y: 1.75, w: 5.9, h: 4.7, barDir: "bar", barGrouping: "percentStacked", chartColors: [H.dk2, H.accent4, H.accent3],
    showValue: true, dataLabelPosition: "ctr", dataLabelColor: H.lt1, showLegend: true, legendPos: "t", barGapWidthPct: 45, catAxisOrientation: "maxMin",
    valAxisHidden: true, showTitle: true, title: "화장품 수출 지역 비중 (%)", objectName: "rcos" }));
  source(s, "주: 의료기기 중동·미주, 화장품 유럽·중동은 100%에서 나머지 지역 비중을 뺀 값");
  s.addNotes("의료기기 수출에서 아시아 비중은 65%에서 53%로 낮아지고 유럽·오세아니아가 30%에서 40%로 확대. 화장품은 미주 비중 38%.");
}

// ================= 14. 주요 활동 =================
{
  const s = content("글로벌 사업", "3Q26 주요 활동", "중동 런칭과 글로벌 학회로 의료기기, 미국 오프라인 진출로 화장품 확장");
  const col = (x, head, items) => {
    card(s, x, 1.8, 5.9, 4.6);
    txt(s, head, { x: x + 0.3, y: 1.95, w: 5.3, h: 0.45, fontSize: 18, bold: true, color: C.text2 });
    items.forEach(([d, t, sub], i) => {
      const y = 2.6 + i * 0.92;
      txt(s, d, { x: x + 0.3, y, w: 1.25, h: 0.4, fontSize: 13, bold: true, color: C.accent4 });
      txt(s, t, { x: x + 1.6, y, w: 4.1, h: 0.4, fontSize: 14, bold: true });
      txt(s, sub, { x: x + 1.6, y: y + 0.38, w: 4.1, h: 0.42, fontSize: 12, color: C.accent5 });
    });
  };
  col(0.6, "의료기기", [["9.8~9.10", "두바이 Derma 2026 출전", "115개국, 1,800개 이상 글로벌 브랜드 참여"], ["9.11~9.12", "사우디아라비아 리쥬란 런칭", "리야드 250명, 제다 150명 의료진·관계사 참석"],
    ["9.12~9.13", "일본 AMWC 2026 출전", "약 20개국, 100개 이상 브랜드 참석"], ["9월", "하반기 EU 런칭 로드쇼", "헝가리, 리투아니아"]]);
  col(6.8, "화장품", [["8월", "올리브영 어워즈 3관왕", "토너패드, 리쥬덱스 크림, 이너닷 글로우젤리"], ["8.14~8.16", "올리브영 페스타 in LA", "듀얼이펙트 앰플 Olive Young Pick 1위"],
    ["8.20", "세포라 × 올리브영 K-Beauty Edit", "미국 세포라 580개 매장·온라인 동시 론칭"], ["9월", "중국 Chicmax(CCM) MOU", "현지화 제품 개발·브랜드 사업 협력"]]);
  s.addNotes("의료기기는 중동(사우디)과 유럽 로드쇼, 화장품은 미국 오프라인과 중국 현지 파트너십.");
}

// ================= 15. Appendix 연간 =================
pres.addSection({ title: "Appendix" });
{
  const s = content("Appendix", "Appendix 1. 연간 실적", "2025년 매출 5,363억원(+53%), 영업이익 2,144억원(+70%)");
  s.addChart(pres.charts.BAR, [{ name: "매출액", labels: ["2023", "2024", "2025"], values: [2610, 3501, 5363] }, { name: "영업이익", labels: ["2023", "2024", "2025"], values: [923, 1261, 2144] }],
    Object.assign(AX(), { x: 0.6, y: 1.75, w: 6.4, h: 4.7, barDir: "col", chartColors: [H.dk2, H.accent4], showValue: true, dataLabelPosition: "outEnd",
      dataLabelFormatCode: "#,##0", valAxisLabelFormatCode: "#,##0", showLegend: true, legendPos: "t", barGapWidthPct: 60, valAxisMinVal: 0,
      showTitle: true, title: "연간 실적 (억원)", objectName: "annual" }));
  const rows = [[TH("2025년 매출 구성"), TH("금액"), TH("비중")],
    [TD("의료기기", { align: "left" }), TD("3,144억원"), TD("58.6%")], [TD("화장품", { align: "left" }), TD("1,316억원"), TD("24.6%")],
    [TD("의약품", { align: "left" }), TD("825억원"), TD("15.4%")], [TD("기타", { align: "left" }), TD("77억원"), TD("1.4%")],
    [TD("합계", { bold: true, align: "left" }), TD("5,363억원", { bold: true }), TD("100%")]];
  s.addTable(rows, { x: 7.4, y: 1.85, w: 5.3, colW: [2.1, 1.7, 1.5], rowH: 0.5, fontSize: 14, color: C.text1,
    border: { type: "solid", pt: 0.5, color: "D5DFDC" }, valign: "middle", objectName: "mix" });
  txt(s, "2025년 당기순이익 1,683억원(+89%)", { x: 7.4, y: 5.2, w: 5.3, h: 0.4, fontSize: 14, bold: true, color: C.text2 });
  source(s, "자료: 파마리서치 사업보고서(2026.03.19), 연결 기준");
  s.addNotes("2년 만에 매출 2배(2,610억원→5,363억원). 의료기기 비중 58.6%, 화장품 24.6%.");
}

// ================= 16. Appendix 주주 =================
{
  const s = content("Appendix", "Appendix 2. 주주 구성", "최대주주 30.80%, 상환전환우선주 10.16%, 소액주주 39.85% (2025년 말)");
  const sh = [["30.80", "%", "최대주주 정상수", "특수관계인 포함 보통주 31.37%"], ["10.16", "%", "Polish Company Limited", "상환전환우선주(RCPS) 1,175,647주"], ["39.85", "%", "소액주주", "60,587명"]];
  sh.forEach(([v, u, l, d], i) => {
    const y = 1.85 + i * 1.5;
    card(s, 0.6, y, 5.6, 1.3, i === 1 ? C.accent6 : C.background2);
    s.addText([{ text: v, options: { fontSize: 32, fontFace: MED, color: C.text2 } }, { text: u, options: { fontSize: 16, color: C.text2 } }],
      { isTextBox: true, x: 0.9, y: y + 0.15, w: 2.1, h: 1.0, margin: 0, valign: "middle", objectName: `sh${i}` });
    txt(s, l, { x: 3.1, y: y + 0.25, w: 3.0, h: 0.4, fontSize: 15, bold: true, color: C.text2 });
    txt(s, d, { x: 3.1, y: y + 0.68, w: 3.0, h: 0.4, fontSize: 12, color: C.accent5 });
  });
  const rows = [[TH("구분"), TH("내용")],
    [TD("최대주주", { align: "left", bold: true }), TD("정상수 30.80% (특수관계인 포함 보통주 31.37%)", { align: "left" })],
    [TD("RCPS", { align: "left", bold: true }), TD("Polish Company Limited 1,175,647주 (10.16%)", { align: "left" })],
    [TD("발행", { align: "left", bold: true }), TD("2024.10.08 · 주당 170,119원 · 총 2,000억원", { align: "left" })],
    [TD("전환청구", { align: "left", bold: true }), TD("2025.10.08 ~ 2034.10.07 (보통주 1:1)", { align: "left" })],
    [TD("상환청구", { align: "left", bold: true }), TD("발행 3년 후(2027.10)부터 · 연복리 4%", { align: "left" })],
    [TD("배당 조건", { align: "left", bold: true }), TD("연 1% 우선배당, 누적적·참가적", { align: "left" })]];
  s.addTable(rows, { x: 6.6, y: 1.85, w: 6.1, colW: [1.5, 4.6], rowH: 0.55, fontSize: 13, color: C.text1,
    border: { type: "solid", pt: 0.5, color: "D5DFDC" }, valign: "middle", objectName: "rcps" });
  source(s, "자료: 파마리서치 사업보고서(2026.03.19). 2025년 말 기준, 지분율은 보통주 발행주식수(11,565,295주) 대비");
  s.addNotes("예상 질문: RCPS 상환·전환 계획은? 답변 방향: 공시된 조건(상환청구 2027년 10월부터, 연복리 4%) 기준으로 재무 여력과 함께 설명.");
}

// ================= 17. 마무리 =================
pres.addSection({ title: "마무리" });
{
  const s = pres.addSlide({ masterName: "PR_COVER", sectionTitle: "마무리" });
  s.addText("감사합니다", { placeholder: "title" });
  s.addText("Q&A", { placeholder: "body" });
  txt(s, "PharmaResearch  |  Investor Relations", { x: 0.9, y: 5.55, w: 6, h: 0.45, fontSize: 16, fontFace: LIGHT, color: C.accent3 });
  txt(s, "본 자료는 공개 자료를 바탕으로 작성한 IR 자료 샘플이며, 파마리서치의 공식 자료가 아닙니다.", { x: 0.9, y: 6.6, w: 5.6, h: 0.5, fontSize: 10, fontFace: LIGHT, color: C.accent3 });
}

(async () => {
  await pres.writeFile({ fileName: OUT });
  if (SKILL) {
    const { applyTheme } = require(path.join(SKILL, "scripts/apply_theme.js"));
    await applyTheme(OUT, THEME);
  }
  console.log("saved", OUT);
})();
