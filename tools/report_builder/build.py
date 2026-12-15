"""AI 크레딧 점검 리포트 생성기 (A4 가로, 증권사 리서치 양식).

HTML을 생성하고 Playwright(Chromium)로 PDF를 출력한다.
차트는 외부 라이브러리 없이 인라인 SVG로 직접 그린다.
"""
import html
import sys
from pathlib import Path

OUT_DIR = Path(sys.argv[1])
FONT_DIR = Path(sys.argv[2]).resolve()

# ---------- 팔레트 ----------
NAVY = "#1B2A41"
MID = "#7D8FA6"
LIGHT = "#C9D3DF"
PALE = "#EDEDED"
GREY = "#8A8F98"
AMBER = "#E4572E"
RED = "#E4572E"
TEXT = "#1E1E1E"

DATE = "2026년 12월 15일"
esc = html.escape


# ---------- SVG 차트 ----------
def _num(v, fmt):
    return fmt.format(v)


def vbar(cats, vals, colors=None, unit="", fmt="{:,.0f}", w=520, h=300, ymax=None, notes=None):
    """세로 막대 차트."""
    pad_l, pad_r, pad_t, pad_b = 50, 20, 34, 48
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b
    ymax = ymax or max(vals) * 1.2
    n = len(vals)
    bw = cw / n * 0.5
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">']
    out.append(f'<text x="{pad_l-6}" y="{pad_t-14}" font-size="11" fill="{GREY}" text-anchor="end">({esc(unit)})</text>' if unit else "")
    for i in range(5):
        yv = ymax * i / 4
        y = pad_t + ch - ch * i / 4
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{y:.1f}" y2="{y:.1f}" stroke="#E3E6EB" stroke-width="1"/>')
        out.append(f'<text x="{pad_l-8}" y="{y+4:.1f}" font-size="11" fill="{GREY}" text-anchor="end">{_num(yv, fmt)}</text>')
    for i, (c, v) in enumerate(zip(cats, vals)):
        x = pad_l + cw / n * (i + 0.5) - bw / 2
        bh = ch * v / ymax
        col = (colors[i] if colors else MID)
        out.append(f'<rect x="{x:.1f}" y="{pad_t+ch-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{col}"/>')
        out.append(f'<text x="{x+bw/2:.1f}" y="{pad_t+ch-bh-7:.1f}" font-size="13" font-weight="700" fill="{TEXT}" text-anchor="middle">{_num(v, fmt)}</text>')
        for j, line in enumerate(c.split("\n")):
            out.append(f'<text x="{x+bw/2:.1f}" y="{pad_t+ch+18+j*14:.1f}" font-size="12" fill="{TEXT}" text-anchor="middle">{esc(line)}</text>')
    out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{pad_t+ch}" y2="{pad_t+ch}" stroke="{TEXT}" stroke-width="1"/>')
    out.append("</svg>")
    return "".join(out)


def hbar(cats, vals, colors=None, unit="", fmt="{:,.1f}", w=520, h=300, xmax=None):
    """가로 막대 차트."""
    pad_l, pad_r, pad_t, pad_b = 170, 50, 26, 30
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b
    xmax = xmax or max(vals) * 1.15
    n = len(vals)
    bh = ch / n * 0.56
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">']
    if unit:
        out.append(f'<text x="{w-pad_r}" y="{pad_t-10}" font-size="11" fill="{GREY}" text-anchor="end">({esc(unit)})</text>')
    for i in range(5):
        xv = xmax * i / 4
        x = pad_l + cw * i / 4
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{pad_t}" y2="{pad_t+ch}" stroke="#E3E6EB"/>')
        out.append(f'<text x="{x:.1f}" y="{pad_t+ch+16}" font-size="11" fill="{GREY}" text-anchor="middle">{_num(xv, "{:,.0f}")}</text>')
    for i, (c, v) in enumerate(zip(cats, vals)):
        y = pad_t + ch / n * (i + 0.5) - bh / 2
        bw = cw * v / xmax
        col = colors[i] if colors else MID
        out.append(f'<rect x="{pad_l}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{col}"/>')
        out.append(f'<text x="{pad_l+bw+6:.1f}" y="{y+bh/2+4:.1f}" font-size="12.5" font-weight="700" fill="{TEXT}">{_num(v, fmt)}</text>')
        out.append(f'<text x="{pad_l-8}" y="{y+bh/2+4:.1f}" font-size="12" fill="{TEXT}" text-anchor="end">{esc(c)}</text>')
    out.append(f'<line x1="{pad_l}" x2="{pad_l}" y1="{pad_t}" y2="{pad_t+ch}" stroke="{TEXT}"/>')
    out.append("</svg>")
    return "".join(out)


def paired(cats, before, after, labels=("이전", "최근"), unit="", fmt="{:,.0f}", w=520, h=300):
    """이전/최근 비교 묶음 막대."""
    pad_l, pad_r, pad_t, pad_b = 50, 20, 44, 48
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b
    ymax = max(before + after) * 1.25
    n = len(cats)
    gw = cw / n
    bw = gw * 0.26
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">']
    out.append(f'<text x="{pad_l-6}" y="{pad_t-24}" font-size="11" fill="{GREY}" text-anchor="end">({esc(unit)})</text>')
    lx = w - pad_r - 170
    out.append(f'<rect x="{lx}" y="{pad_t-34}" width="12" height="12" fill="{LIGHT}"/><text x="{lx+17}" y="{pad_t-24}" font-size="12">{esc(labels[0])}</text>')
    out.append(f'<rect x="{lx+80}" y="{pad_t-34}" width="12" height="12" fill="{NAVY}"/><text x="{lx+97}" y="{pad_t-24}" font-size="12">{esc(labels[1])}</text>')
    for i in range(5):
        y = pad_t + ch - ch * i / 4
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{y:.1f}" y2="{y:.1f}" stroke="#E3E6EB"/>')
        out.append(f'<text x="{pad_l-8}" y="{y+4:.1f}" font-size="11" fill="{GREY}" text-anchor="end">{_num(ymax*i/4, fmt)}</text>')
    for i, c in enumerate(cats):
        cx = pad_l + gw * (i + 0.5)
        for k, (v, col) in enumerate(((before[i], LIGHT), (after[i], NAVY))):
            x = cx - bw - 3 + k * (bw + 6)
            bh = ch * v / ymax
            out.append(f'<rect x="{x:.1f}" y="{pad_t+ch-bh:.1f}" width="{bw:.1f}" height="{bh:.1f}" fill="{col}"/>')
            out.append(f'<text x="{x+bw/2:.1f}" y="{pad_t+ch-bh-6:.1f}" font-size="12.5" font-weight="700" text-anchor="middle">{_num(v, fmt)}</text>')
        for j, line in enumerate(c.split("\n")):
            out.append(f'<text x="{cx:.1f}" y="{pad_t+ch+18+j*14:.1f}" font-size="12" text-anchor="middle">{esc(line)}</text>')
    out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{pad_t+ch}" y2="{pad_t+ch}" stroke="{TEXT}"/>')
    out.append("</svg>")
    return "".join(out)


def ltv_chart(w=520, h=300):
    """GPU 가격 하락 시 담보가치 대비 대출원금 (예시 계산)."""
    pad_l, pad_r, pad_t, pad_b = 50, 20, 44, 42
    cw, ch = w - pad_l - pad_r, h - pad_t - pad_b
    xs = list(range(0, 61, 5))  # GPU 가격 하락률 %
    collateral = [100 - x for x in xs]  # 최초 담보가치 100 기준

    def px(x):
        return pad_l + cw * x / 60

    def py(v):
        return pad_t + ch - ch * v / 110

    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">']
    out.append(f'<text x="{pad_l-6}" y="{pad_t-24}" font-size="11" fill="{GREY}" text-anchor="end">(최초 담보가치=100)</text>')
    for v in range(0, 111, 20):
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{py(v):.1f}" y2="{py(v):.1f}" stroke="#E3E6EB"/>')
        out.append(f'<text x="{pad_l-8}" y="{py(v)+4:.1f}" font-size="11" fill="{GREY}" text-anchor="end">{v}</text>')
    for x in range(0, 61, 10):
        out.append(f'<text x="{px(x):.1f}" y="{pad_t+ch+16}" font-size="11" fill="{GREY}" text-anchor="middle">-{x}%</text>')
    out.append(f'<text x="{pad_l+cw/2}" y="{h-6}" font-size="11.5" fill="{TEXT}" text-anchor="middle">GPU 중고 가격 하락률</text>')
    # 위험 구간 음영 (LTV 70% 기준 30% 하락 이후)
    out.append(f'<rect x="{px(30):.1f}" y="{pad_t}" width="{px(60)-px(30):.1f}" height="{ch}" fill="{RED}" opacity="0.07"/>')
    out.append(f'<text x="{px(45):.1f}" y="{pad_t+14}" font-size="11.5" fill="{RED}" text-anchor="middle" font-weight="700">담보 부족 구간 (LTV 70%)</text>')
    pts = " ".join(f"{px(x):.1f},{py(v):.1f}" for x, v in zip(xs, collateral))
    out.append(f'<polyline points="{pts}" fill="none" stroke="{NAVY}" stroke-width="3"/>')
    for ltv, col, dash in ((70, RED, ""), (60, AMBER, 'stroke-dasharray="6 4"')):
        out.append(f'<line x1="{pad_l}" x2="{w-pad_r}" y1="{py(ltv):.1f}" y2="{py(ltv):.1f}" stroke="{col}" stroke-width="2" {dash}/>')
        cross = 100 - ltv
        out.append(f'<circle cx="{px(cross):.1f}" cy="{py(ltv):.1f}" r="4.5" fill="{col}"/>')
        out.append(f'<text x="{px(cross)+8:.1f}" y="{py(ltv)-7:.1f}" font-size="11.5" fill="{col}" font-weight="700">{cross}% 하락 시 원금 = 담보</text>')
    lx = pad_l + 8
    out.append(f'<line x1="{lx}" x2="{lx+22}" y1="{pad_t-28}" y2="{pad_t-28}" stroke="{NAVY}" stroke-width="3"/><text x="{lx+27}" y="{pad_t-24}" font-size="12">담보가치</text>')
    out.append(f'<line x1="{lx+95}" x2="{lx+117}" y1="{pad_t-28}" y2="{pad_t-28}" stroke="{RED}" stroke-width="2"/><text x="{lx+122}" y="{pad_t-24}" font-size="12">대출원금 (LTV 70%)</text>')
    out.append(f'<line x1="{lx+250}" x2="{lx+272}" y1="{pad_t-28}" y2="{pad_t-28}" stroke="{AMBER}" stroke-width="2" stroke-dasharray="6 4"/><text x="{lx+277}" y="{pad_t-24}" font-size="12">대출원금 (LTV 60%)</text>')
    out.append("</svg>")
    return "".join(out)


def stacked_share(w=520, h=300):
    """하나증권 인용: AI 관련 21개사 회사채 발행 중 하이퍼스케일러 비중."""
    total = 3700
    hyper = round(total * 0.73)
    other = total - hyper
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%" xmlns="http://www.w3.org/2000/svg">']
    x0, bw, y0, bh = 40, w - 80, 110, 60
    hw = bw * 0.73
    out.append(f'<text x="{x0}" y="60" font-size="13" fill="{TEXT}">AI 관련 21개사 2026년 회사채 발행 (10월 말 기준)</text>')
    out.append(f'<text x="{x0}" y="86" font-size="26" font-weight="900" fill="{NAVY}">약 3,700억 달러</text>')
    out.append(f'<rect x="{x0}" y="{y0}" width="{hw:.1f}" height="{bh}" fill="{NAVY}"/>')
    out.append(f'<rect x="{x0+hw:.1f}" y="{y0}" width="{bw-hw:.1f}" height="{bh}" fill="{LIGHT}"/>')
    out.append(f'<text x="{x0+hw/2:.1f}" y="{y0+bh/2+6}" font-size="16" font-weight="700" fill="#fff" text-anchor="middle">5대 하이퍼스케일러 73%</text>')
    out.append(f'<text x="{x0+hw+(bw-hw)/2:.1f}" y="{y0+bh/2+6}" font-size="15" font-weight="700" fill="{NAVY}" text-anchor="middle">기타 27%</text>')
    out.append(f'<text x="{x0+hw/2:.1f}" y="{y0+bh+24}" font-size="12.5" fill="{TEXT}" text-anchor="middle">약 {hyper:,}억 달러</text>')
    out.append(f'<text x="{x0+hw+(bw-hw)/2:.1f}" y="{y0+bh+24}" font-size="12.5" fill="{TEXT}" text-anchor="middle">약 {other:,}억 달러</text>')
    out.append(f'<line x1="{x0}" x2="{x0+bw}" y1="{y0+bh+52}" y2="{y0+bh+52}" stroke="#E3E6EB"/>')
    out.append(f'<text x="{x0}" y="{y0+bh+78}" font-size="12.5" fill="{RED}" font-weight="700">11월 중순 이후 일반 회사채 발행 사실상 중단</text>')
    out.append(f'<text x="{x0}" y="{y0+bh+98}" font-size="12.5" fill="{TEXT}">→ 최근 1개월 유일한 발행: 아마존 전환사채 130억 달러 (12월 초)</text>')
    out.append("</svg>")
    return "".join(out)


def flow_diagram():
    steps = [
        ("금리 인상", "연준 4.00~4.25%\n추가 인상 시사", MID),
        ("조달 경색", "네오클라우드 무담보\n조달 사실상 차단", MID),
        ("프로젝트 중단", "Nscale Monarch\n공사 중단 (12/9)", RED),
        ("담보·수요 훼손", "GPU 가격 하락\nABS·담보대출 부실", LIGHT),
        ("주식 전이", "엔비디아·HBM\n매출 기대 하향", LIGHT),
    ]
    w, h = 1000, 150
    bw, gap = 170, 37
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for i, (t, d, col) in enumerate(steps):
        x = 10 + i * (bw + gap)
        fill = col
        tcol = "#fff" if col in (MID, RED, NAVY) else NAVY
        out.append(f'<rect x="{x}" y="20" width="{bw}" height="110" rx="6" fill="{fill}"/>')
        out.append(f'<text x="{x+bw/2}" y="52" font-size="17" font-weight="700" fill="{tcol}" text-anchor="middle">{esc(t)}</text>')
        for j, line in enumerate(d.split("\n")):
            out.append(f'<text x="{x+bw/2}" y="{82+j*19}" font-size="13" fill="{tcol}" text-anchor="middle">{esc(line)}</text>')
        if i < len(steps) - 1:
            ax = x + bw + 5
            out.append(f'<polygon points="{ax},65 {ax+gap-12},75 {ax},85" fill="{NAVY}"/>')
    out.append(f'<text x="{10+2*(bw+gap)+bw/2}" y="14" font-size="12.5" font-weight="700" fill="{RED}" text-anchor="middle">▼ 현재 위치 (2~3단계 사이)</text>')
    out.append("</svg>")
    return "".join(out)


# ---------- 차트 이미지 (jy-chart-kit) ----------
CHART_DIR = Path(sys.argv[3]).resolve()


def img(name):
    return f'<img class="chart" src="{(CHART_DIR / (name + ".png")).as_uri()}">'


# ---------- 페이지 템플릿 ----------
PAGES = []


def header():
    return '<div class="hdr"><div class="brand">YEOBI <b>RESEARCH</b></div><div class="rtitle">AI 크레딧 점검 | 2026.12.15</div></div>'


def page(title, body, cls=""):
    PAGES.append(("std", title, body, cls))


def panel(title, content, src, note=None):
    n = f"<br>주: {esc(note)}" if note else ""
    return (f'<div class="panel"><div class="ptitle">{esc(title)}</div><div class="pbody">{content}</div>'
            f'<div class="src">자료: {esc(src)}{n}</div></div>')


def bullets(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def table(head, rows, widths=None, hl_col=None, cls=""):
    cols = "".join(f'<col style="width:{w}">' for w in widths) if widths else ""
    th = "".join(f"<th>{h}</th>" for h in head)
    trs = ""
    for r in rows:
        tds = "".join(f'<td class="{"hl" if hl_col is not None and k == hl_col else ""}">{c}</td>' for k, c in enumerate(r))
        trs += f"<tr>{tds}</tr>"
    return f'<table class="tbl {cls}"><colgroup>{cols}</colgroup><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'


def section(head, sub, bl, left, right):
    return f'<h2>{head}</h2>{bullets(bl)}<div class="two">{left}{right}</div>'


V = '<span class="chk">[확인 필요]</span>'

# ---------- 1. 표지 ----------


PAGES.append(("cover", None, f'''
<div class="cv-band"></div>
<div class="cv-top"><span>리서치 리포트</span><span class="cv-date">{DATE}</span><span>YEOBI RESEARCH</span></div>
<div class="cv-grid">
 <div class="cv-auth">
  <div class="cv-person"><div class="cv-role">Researcher</div><div class="cv-name">이종엽</div></div>
  <div class="cv-logo"><span class="mark">Y</span> Yeobi Research</div>
 </div>
 <div class="cv-main">
  <div class="cv-title">AI 크레딧 점검</div>
  <div class="cv-sub">균열은 가장 약한 고리에서 시작된다</div>
  <div class="cv-art"><div class="ftitle">데이터센터 부채만 따로 넓어진 스프레드 (최근 3개월)</div>{img("c02_spread_chg_cw")}<div class="src">자료: Reuters (2026-12-02) 인용 보도, Advalorem</div></div>
 </div>
</div>''', ""))

# ---------- 2. 목차 ----------
toc = [("Executive Summary", 3), ("Ⅰ. 스프레드: 시장은 AI를 하나로 보지 않는다", 5),
       ("Ⅱ. 네오클라우드: 가장 약한 고리", 6), ("Ⅲ. 오라클: 다음 시험대", 8),
       ("Ⅳ. 하이퍼스케일러: 발행 중단과 장부 밖 부채", 9), ("Ⅴ. GPU 담보: 가치 하락의 함정", 11),
       ("Ⅵ. 취약도 지도와 전이 경로", 12), ("Ⅶ. 채권 운용 전략", 13), ("Ⅷ. 한국 시장 시사점과 하우스뷰 비교", 15),
       ("Appendix. 출처", 16)]
PAGES.append(("toc", None, "".join(f'<div class="toc-row"><span>{esc(t)}</span><span>{p}</span></div>' for t, p in toc), ""))

# ---------- 3. Executive Summary ----------
page("Executive Summary", f'''
<h2>AI 크레딧 – 균열은 약한 고리부터, 아직 시스템 위기는 아니다</h2>
<ol class="circ">
<li>AI 조정의 진원지는 주식보다 <b>신용시장</b>. 3개월간 데이터센터 프로젝트 채권 스프레드는 중앙값 +118bp 확대된 반면 클라우드 기업은 +18bp에 그침. 시장은 AI를 재무구조별로 따로 가격을 매기는 중</li>
<li><b>네오클라우드가 가장 약한 고리</b>. CoreWeave 2031년물 유통수익률 17.9%, 2027년 만기 도래액 약 110억 달러. Nscale은 1,000억 달러 이상의 계약을 확보하고도 자금을 구하지 못해 Anthropic용 데이터센터 공사를 중단</li>
<li><b>다음 시험대는 오라클</b>. S&amp;P 기준 BBB-로 투기등급 바로 위, CDS는 사상 최고 수준이며 분기 FCF는 약 -244억 달러. 투기등급으로 강등되면 투자등급 펀드의 강제 매도가 신용시장 전체의 충격으로 번질 수 있음</li>
<li>하이퍼스케일러는 11월 중순 이후 일반 회사채 발행을 사실상 중단하고 <b>전환사채·주식으로 조달 방식을 전환</b>. 장부 밖 리스 약정(약 9,690억 달러)이 숨은 레버리지로 부각</li>
<li>현재 전이 경로는 5단계 중 <b>2~3단계 사이</b>. 다음 단계로 넘어갈지는 ① 오라클 신용등급, ② 하이퍼스케일러가 네오클라우드와 맺은 계약을 계속 지키는지가 결정</li>
</ol>
<h2>채권 운용 전략 – 선별이 곧 기회</h2>
<ol class="circ">
<li><b>회피</b>: 네오클라우드 무담보채, 단일 임차인 데이터센터 프로젝트 채권 / <b>축소</b>: 오라클 회사채</li>
<li><b>스프레드 확대 시 분할 매수</b>: 우량 하이퍼스케일러 회사채, 우량 임차인 AAA 데이터센터 ABS. 듀레이션은 벤치마크 대비 짧게~중립 유지</li>
</ol>''')

page("Executive Summary", f'''
<div class="two">
{panel("섹터별 투자의견 및 리스크 등급", table(
    ["구분", "투자의견", "리스크", "핵심 근거"],
    [["네오클라우드 무담보채", '<b class="neg">회피</b>', "매우 높음", "수익률 15~18%, 신규 조달 차단"],
     ["단일 임차인 DC 프로젝트채", '<b class="neg">회피</b>', "매우 높음", "3개월 +118bp, 임차인 집중"],
     ["오라클 회사채", '<b class="neg">축소</b>', "높음", "BBB-, 강등 시 강제 매도"],
     ["DC ABS (AAA, 우량 임차인)", "관심", "보통~높음", "구조적 보호, AAA도 확대 중"],
     ["GPU 담보 대출", '<b class="neg">축소</b>', "높음", "담보 가치 급락 위험"],
     ["우량 하이퍼스케일러 IG", '<b class="pos">중립→확대</b>', "낮음", "본업 현금흐름, 발행 감소"],
     ["미 국채 단기물", '<b class="pos">확대</b>', "낮음", "인상 사이클, 높은 캐리"]],
    widths=["30%", "16%", "18%", "36%"]), "자체 판단")}
{panel("최근 3개월 스프레드 확대폭 (중앙값)", img('c01_spread_chg'), "Reuters (2026-12-02) 인용 보도")}
</div>''')

# ---------- Ⅰ ----------
page("Ⅰ. 스프레드: 시장은 AI를 하나로 보지 않는다", section(
    "데이터센터 부채만 따로 넓어진다. 클라우드·칩 기업은 상대적으로 안정",
    None,
    ["데이터센터 프로젝트 채권 스프레드는 최근 3개월 중앙값 +118bp 확대. 같은 기간 클라우드 기업 +18bp, 칩 제조사 +30bp에 그침",
     "아폴로는 데이터센터 관련 스프레드가 ABS·하이일드·투자등급 전 영역에서 <b>전체 시장보다 빠르게</b> 확대되고 있다고 지적 (12/10)",
     "A등급 데이터센터 ABS는 약 192bp → 274bp, AAA등급도 전체 신용시장 대비 크게 확대. 구조적 보호가 있는 상품까지 재평가 중 " + V,
     "투자 함의: '<b>AI 크레딧 전체</b>'가 아니라 '<b>누가 빚으로 짓는가</b>'로 가격이 갈리는 국면. 선별의 기준은 현금창출력과 임차인 신용도"],
    panel("구간별 3개월 스프레드 확대폭", img('c02_spread_chg_cw'), "Reuters (2026-12-02) 인용 보도, Advalorem", "중앙값 기준"),
    panel("주요 AI 관련 크레딧 스프레드 수준 변화", img('c03_spread_level'),
          "Luminix, Bessemer Trust 인용 보도", "비교 시점이 출처마다 달라 방향성 참고용 [확인 필요]")))

# ---------- Ⅱ-① ----------
page("Ⅱ-①. 네오클라우드: CoreWeave", section(
    "기존 부채는 고정금리로 버티지만, 새 무담보 조달 창구는 사실상 닫혔다",
    None,
    ["CoreWeave 2031년 만기 채권 유통수익률은 11월 말 <b>17.9%</b>, 2032년물도 약 15~16%. 기존 채권의 표면금리(8.50~9.75%)를 크게 웃돎",
     "고정금리 채권이라 기존 이자비용은 그대로지만, <b>새 무담보 조달 비용</b>이 급등. 3분기 순이자비용 8.46억 달러, 평균 조달금리 약 8.0%",
     "12월 43억 달러 규모 담보 대출(금리 7.4%)로 조달은 이어가는 중. 무담보가 아닌 <b>담보·고객 계약 기반 대출로만 버티는 구조</b> " + V,
     "2027년 만기 도래액 약 110억 달러가 첫 관문. 하나증권도 'CoreWeave CDS 급등은 외부조달·상환 능력이 신용위험으로 반영되는 사례'로 평가"],
    panel("CoreWeave 조달금리 vs 유통수익률", img('c04_cw_rates'),
          "Reuters·Tradeweb, Bernstein, 10-Q 인용 보도", "2032년물은 Bernstein 인용치, 2031년물은 11월 말 기준 [확인 필요]"),
    panel("CoreWeave 연도별 원금 만기 (확인된 연도)", img('c05_cw_maturity'),
          "Bernstein, StockTitan 인용 보도", "총부채 410억~469억 달러로 출처마다 다름. 10-Q로 확정 필요 [확인 필요]")))

# ---------- Ⅱ-② ----------
nscale_tbl = table(["항목", "내용"], [
    ["사건", "웨스트버지니아 Monarch Compute Campus 공사 중단 (2026-12-09 발표)"],
    ["고객", "Anthropic (칩 접근 계약 최대 450억 달러로 보도, 출처마다 다름)"],
    ["비중", "Nscale 전체 계약 컴퓨팅 용량의 <b>3분의 1 이상</b>"],
    ["회사 설명", "\"전체 자금 조달이 아직 확보되지 않았고, 시장 여건 탓에 시간이 더 걸리고 있다\""],
    ["재개 목표", "자금 조달 완료 후 재개, 2027년 1분기 목표"],
    ["추가 신호", "16.5억 달러 Anyscale 인수 철회, 미국 상장 연기"]], widths=["22%", "78%"])
nv_box = f'''<div class="quote"><div class="qh">엔비디아 분기보고서(10-Q) 리스크 경고</div>
<p>"네오클라우드의 <b>자금 제약, 공사 지연, 전력 부족</b>이 인프라 구축을 늦추고 향후 매출 성장에 부담이 될 수 있다."</p>
<div class="qh2">시사점</div>
<ul><li>계약(수요)이 있어도 <b>자금이 없으면 공사가 멈춘다</b>는 첫 공개 사례</li>
<li>공급자(엔비디아)가 스스로 '신용 → 수요' 전이 경로를 인정</li>
<li>네오클라우드 신용 → GPU 주문 → HBM 수요로 이어지는 연결고리가 확인됨</li></ul></div>'''
page("Ⅱ-②. 네오클라우드: Nscale 사례", section(
    "계약은 있는데 돈이 없다. 수요가 아니라 자금 조달이 병목이 됐다",
    None,
    ["엔비디아가 투자한 영국 네오클라우드 Nscale이 1,000억 달러 이상의 AI 계약을 확보하고도 자금을 구하지 못해 Anthropic용 데이터센터 공사를 중단",
     "공사 중단 프로젝트는 회사 전체 계약 용량의 3분의 1이 넘음. 같은 날 16.5억 달러 규모 인수도 철회",
     "<b>'AI 수요 둔화'가 아니라 '자금 조달 경색'으로 생긴 첫 대형 공사 중단</b>이라는 점이 핵심. 금리 인상기에 신용이 실물 투자를 제약하는 경로가 현실화"],
    panel("Nscale 공사 중단 개요", nscale_tbl, "CNBC, Reuters, Business Standard 인용 보도"),
    panel("공급자가 인정한 전이 경로", nv_box, "NVIDIA 10-Q (2026-10-25 분기), CNBC")))

# ---------- Ⅲ ----------
ora_tbl = table(["항목", "수치", "비고"], [
    ["S&amp;P 신용등급", "<b>BBB-</b>", "투기등급 바로 위 " + V],
    ["무디스 신용등급", "Baa2 (부정적)", V],
    ["5년물 CDS", "사상 최고 수준", "약 203bp~385bp로 출처마다 다름 " + V],
    ["분기 설비투자", "308억 달러", "FY27 2분기"],
    ["분기 잉여현금흐름", '<b class="neg">약 -244억 달러</b>', "FY27 2분기"],
    ["클라우드 매출", "143억 달러 (+80%)", "인프라 +146%"]], widths=["32%", "30%", "38%"])
page("Ⅲ. 오라클: 다음 시험대", section(
    "성장은 빠르지만 현금은 빠져나간다. 투기등급 강등이 최대 꼬리위험",
    None,
    ["FY27 2분기(12/14 발표) 클라우드 매출 +80%로 성장은 견조. 반면 분기 FCF는 약 -244억 달러, 설비투자는 308억 달러로 <b>성장과 현금흐름이 맞바뀌는 구조</b>",
     "잔여이행의무(RPO)는 6,640억 달러에서 6,380억 달러로 260억 달러 감소. 420억 달러 신규 계약에도 순감소하며 백로그 피크아웃 우려가 나옴",
     "CDS가 반영하는 5년 내 부도 확률은 약 29%로, 1년 전(10% 미만)의 약 3배",
     "<b>투기등급 강등 시</b> 투자등급 전용 펀드와 지수의 강제 매도 → 대규모 '추락천사(fallen angel)' 물량이 하이일드 시장 수급을 압박"],
    panel("오라클 핵심 신용 지표", ora_tbl, "CNBC, Oracle Q2 FY27 실적 자료, Fortune 인용 보도"),
    panel("오라클 잔여이행의무(RPO)와 CDS 내재 부도확률", '<div class="duo"><div>' + img('c06_orcl_rpo') + '</div><div>' + img('c07_orcl_pd') + '</div></div>',
          "Oracle 실적 슬라이드, Fortune 인용 보도", "RPO 이전=8월, 최근=11월 말. 부도확률 이전=1년 전(10% 미만)")))

# ---------- Ⅳ-① ----------
iss_tbl = table(["시기", "조달 동향"], [
    ["~11월 중순", "마이크로소프트·오라클·알파벳·메타 회사채 발행 지속"],
    ["11월 중순 이후", "하이퍼스케일러 일반 회사채 발행 <b>사실상 중단</b>"],
    ["12월 초", "아마존 <b>전환사채</b> 130억 달러 (최근 1개월 유일한 발행)"],
    ["조달 방식 변화", "일반 회사채 → 전환사채·주식·SPV(장부 밖) 조달"],
    ["2027년 전망", "5대 하이퍼스케일러 달러채 발행 감소 예상. TD는 '자금 조달 붕괴(funding bust)' 가능성 경고"]], widths=["24%", "76%"])
page("Ⅳ-①. 하이퍼스케일러: 회사채 발행 중단", section(
    "금리 인상 이후 회사채 창구가 닫히고, 전환사채·주식으로 조달 방식 전환",
    None,
    ["하나증권 집계로 AI 관련 21개사의 2026년 회사채 발행은 10월 말 기준 약 3,700억 달러이며, 이 중 <b>5대 하이퍼스케일러가 약 73%</b>",
     "연준의 9월·12월 금리 인상 이후 11월 중순부터 하이퍼스케일러의 일반 회사채 발행이 사실상 중단",
     "발행 감소는 <b>양날의 검</b>. 단기적으로 투자등급 회사채 수급에는 호재지만, 조달 비용 상승이 설비투자 축소 압력으로 이어질 수 있음",
     "하나증권: '공급 부담이 구조화되면 국채금리가 하락해도 기업 조달 여건이 반드시 개선되는 것은 아님'"],
    panel("AI 관련 회사채 발행 집중도", img('c08_issuance'), "하나증권 (2026-11-20), Fortune (2026-12-12) 인용"),
    panel("하이퍼스케일러 조달 동향", iss_tbl, "Fortune, AI Weekly 인용 보도")))

# ---------- Ⅳ-② ----------
page("Ⅳ-②. 하이퍼스케일러: 장부 밖 부채", section(
    "재무상태표 밖의 리스 약정이 '숨은 레버리지'로 부각",
    None,
    ["무디스는 5대 하이퍼스케일러의 데이터센터 리스 약정을 <b>약 9,690억 달러</b>로 추산. 이 중 3분의 2 이상이 아직 재무상태표에 반영되지 않음",
     "SPV(특수목적법인)로 사모신용과 공동 소유하는 구조, 잔존가치 보증(RVG) 등으로 <b>실질 부담이 공시보다 클 수 있음</b>. 무디스는 메타 루이지애나 프로젝트를 이 사례로 지목",
     "하이일드 시장에서 AI 관련 채권은 지수의 약 4%에 불과하지만 <b>2026년 순발행의 40%</b>를 차지. 새로 늘어나는 위험이 한쪽에 쏠림 (구겐하임)",
     "추정치가 6,620억 달러(미개시분)에서 1.2조 달러(6개사)까지 범위가 넓음. 정의와 대상이 달라 직접 비교 주의 " + V],
    panel("하이퍼스케일러 데이터센터 리스 약정 추정치", img('c09_leases'),
          "Moody's 인용 보도 (Bisnow, IFR, CNBC)", "추정 대상·시점이 서로 다름 [확인 필요]"),
    panel("하이일드 시장 내 AI 관련 채권 비중", img('c10_hy_share'),
          "Guggenheim Investments (2026-08)")))

# ---------- Ⅴ ----------
gpu_tbl = table(["항목", "내용"], [
    ["담보인정비율(LTV)", "통상 60~70% (출처에 따라 50~110%) " + V],
    ["담보 가치 하락 원인", "18~24개월마다 새 GPU 세대 출시"],
    ["담보 부족 임계점", "LTV 70% 기준 GPU 가격 <b>30% 하락</b>, 60% 기준 40% 하락"],
    ["대출 관행 변화", "GPU 잔존가치 → 임차 계약 현금흐름·DSCR 중심 심사"],
    ["시장 규모", "엔비디아 가속기 담보 대출 200억 달러 이상 (2026년 중반) " + V],
    ["연쇄 위험", "GPU 가격 하락 → 네오클라우드 부도 → SPV 부실 → ABS 손상"]], widths=["30%", "70%"])
page("Ⅴ. GPU 담보: 가치 하락의 함정", section(
    "담보는 빠르게 낡는다. GPU 가격 30% 하락이 임계점",
    None,
    ["GPU 담보 대출은 사실상 '<b>몇 년 뒤 중고 GPU 가격</b>'에 베팅하는 구조. 새 세대가 18~24개월마다 나와 담보 가치가 빠르게, 그리고 예측하기 어렵게 떨어짐",
     "LTV 70% 대출은 GPU 중고 가격이 30% 떨어지면 담보 가치가 원금과 같아짐. 이후로는 <b>담보 부족</b>",
     "대출기관은 GPU 자체보다 우량 임차인과의 계약 현금흐름을 보고 빌려주는 쪽으로 이동 중. 반대로 임차 계약이 흔들리면 담보와 현금흐름이 <b>동시에</b> 훼손",
     "네오클라우드 프로젝트 중단이 늘면 중고 GPU 공급이 늘고, 가격 하락이 담보 부족을 키우는 악순환 가능"],
    panel("GPU 가격 하락 시 담보가치 vs 대출원금 (예시)", img('c11_ltv'), "자체 예시 계산", "최초 담보가치 100, 상환·이자 미고려 단순 계산"),
    panel("GPU 담보 대출 구조", gpu_tbl, "Aethir, Frontier Desk, Aju Press 인용")))

# ---------- Ⅵ ----------
map_tbl = table(["단계", "대상", "현재 상태", "터질 경우 파급"], [
    ['<b class="neg">1단계<br>이미 균열</b>', "네오클라우드 무담보채<br>단일 임차인 DC 프로젝트채", "수익률 15~18%<br>공사 중단 사례 발생", "개별 부도·프로젝트 중단 → GPU 주문 감소"],
    ['<b>2단계<br>다음 시험대</b>', "오라클, DC ABS<br>GPU 담보 대출", "BBB-, CDS 사상 최고<br>AAA ABS도 확대", "<b>오라클 투기등급 강등 시</b> 강제 매도 → 신용시장 전반 충격"],
    ["3단계<br>부담 증가", "우량 하이퍼스케일러 IG<br>장부 밖 리스", "발행 중단<br>스프레드 소폭 확대", "설비투자 축소 압력 (주식시장이 가장 두려워하는 시나리오)"],
    ["4단계<br>시스템 경로", "은행, 사모신용, 보험", "노출은 크나 직접 손실 제한적", "1~2단계가 크게 터질 때만 활성화"]],
    widths=["15%", "25%", "25%", "35%"], cls="big")
page("Ⅵ. 취약도 지도와 전이 경로", f'''
<h2>위험은 'AI 신용 위기'가 아니라 약한 고리에서 시작되는 연쇄</h2>
<div class="flow">{flow_diagram()}</div>
{map_tbl}
<div class="src">자료: 자체 판단. 주: 단계 구분은 팀 판단</div>''')

# ---------- Ⅶ-① ----------
pos_tbl = table(["구분", "의견", "근거"], [
    ["네오클라우드 무담보채", '<b class="neg">회피</b>', "높은 수익률보다 2027년 만기 부담과 조달 차단이 더 큼"],
    ["단일 임차인 DC 프로젝트채", '<b class="neg">회피</b>', "임차인 한 곳의 신용 사건이 원리금 전체를 흔듦"],
    ["오라클 회사채", '<b class="neg">축소 / 중립 이하</b>', "투기등급 강등 시 강제 매도 물량"],
    ["DC ABS (AAA, 우량 하이퍼스케일러 임차)", "관심 목록<br>확대 시 분할 매수", "구조적 보호. 단, 임차 계약 질 확인 필수"],
    ["우량 하이퍼스케일러 IG (MSFT·GOOGL·AMZN 등)", '<b class="pos">중립 → 확대</b>', "본업 현금흐름 견조, 2027년 발행 감소로 수급 개선"],
    ["듀레이션", "벤치마크 대비<br>짧게~중립", "연준 인상 사이클 진행 중"],
    ["환헤지", "높은 비율 유지", "위험회피 국면의 환율 변동성"]], widths=["34%", "20%", "46%"])
page("Ⅶ-①. 채권 운용 전략: 포지션", section(
    "'AI 크레딧 전체'를 피할 필요는 없다. 재무구조로 고르면 기회가 보인다",
    None,
    ["리서치 뷰(신용시장이 진원지)에 <b>동의</b>. 다만 'AI 신용 위기'로 일반화하는 것은 과도. 시장은 이미 재무구조별로 철저히 선별 중",
     "<b>가격보다 구조</b>: 같은 AI 인프라라도 현금흐름이 탄탄한 하이퍼스케일러가 직접 빌린 돈과, 네오클라우드·SPV가 빌린 돈은 전혀 다른 신용",
     "<b>기회는 스프레드 확대 국면에</b>: 우량 하이퍼스케일러 IG와 우량 임차인 AAA ABS는 동반 확대 시 분할 매수 대상"],
    panel("포지션 제안", pos_tbl, "자체 판단"),
    panel("운용 원칙", '''<div class="quote"><div class="qh">세 가지 원칙</div>
<ol class="circ small"><li><b>리스크 한도 우선</b><br>하이일드·ABS 내 AI 관련 익스포저 한도를 먼저 정하고 그 안에서 선별</li>
<li><b>임차인을 보라</b><br>ABS·프로젝트채는 자산보다 임차 계약의 신용도와 잔여 기간이 핵심</li>
<li><b>이벤트 전 확신도는 낮게</b><br>1월 하이퍼스케일러 가이던스와 오라클 신용등급 확인 전까지 분할 접근</li></ol></div>''',
          "자체 판단")))

# ---------- Ⅶ-② ----------
dash = table(["지표", "현재", "경계 신호", "위험 신호"], [
    ["오라클 신용등급", "S&amp;P BBB- / 무디스 Baa2 (부정적)", "무디스 하향 검토", '<b class="neg">S&amp;P·무디스 투기등급 강등</b>'],
    ["CoreWeave 2031년물 수익률", "17.9% (11월 말)", "15% 이상 유지", "20% 이상 또는 담보 대출 조달 실패"],
    ["데이터센터 공사 중단", "Nscale 1건 (12/9)", "추가 1~2건", "하이퍼스케일러 직접 프로젝트 중단"],
    ["미국 하이일드 스프레드", "348bp (11월 초 고점)", "350bp 이상", "450bp 이상"],
    ["하이퍼스케일러 회사채 발행", "11월 중순 이후 중단", "1월에도 재개 안 됨", "전환사채·주식 조달까지 막힘"],
    ["미국 2년물 금리", "추가 인상 일부 반영", "2027년 2회 인상 완전 반영", "2027년 3회 이상 인상 반영"]],
    widths=["24%", "26%", "22%", "28%"], cls="big")
page("Ⅶ-②. 조기 경보 대시보드", f'''
<h2>여섯 개 지표로 '다음 단계' 진입 여부를 점검</h2>
{bullets(["위험 신호가 <b>두 개 이상 동시에</b> 켜지면 전이 경로 3단계 진입으로 판단하고, AI 관련 크레딧 익스포저를 추가로 축소",
          "반대로 하이퍼스케일러 회사채 발행이 재개되고 하이일드 스프레드가 안정되면 우량 IG·AAA ABS 분할 매수를 시작"])}
{dash}
<div class="src">자료: 자체 판단. 주: 임계치는 팀 판단이며, 과거 시계열로 검증한 값이 아님</div>''')

# ---------- Ⅷ ----------
cmp_tbl = table(["항목", "KB증권 (2026-11-02)", "하나증권 (2026-11-20)", "Yeobi Research (2026-12-15)"], [
    ["미 연준 경로", "2026년 12월·2027년 3월 25bp씩 인상 (4.50%)", "12월·3월 인상, 최종 4.5% 후 동결", "12/9 인상 확인 (4.00~4.25%). 3월 추가 인상 가능성 유지"],
    ["AI 크레딧 시각", "AI 투자 회사채 발행이 미 국채 공급 부담", "AI 투자는 '성장 스토리이자 부채 스토리'. 신용 불안은 하위등급부터", "균열은 네오클라우드부터, 다음 시험대는 오라클"],
    ["점검 포인트", "기간 프리미엄 상방 압력", "CCC → B·BB·BBB로 스트레스 확산 여부", "오라클 등급, 공사 중단 확산, 발행 재개"],
    ["선호 자산", "국채 (금리 하향 안정 전망)", "현금창출·신용등급 우수 하이퍼스케일러, 국채, 우량 크레딧", "우량 하이퍼스케일러 IG, 미 단기 국채"]],
    widths=["14%", "28%", "29%", "29%"], cls="big")
page("Ⅷ. 한국 시장 시사점과 하우스뷰 비교", section(
    "한국 반도체는 신용 직격탄은 피하지만, 수요 경로로 간접 충격 가능",
    None,
    ["삼성전자·SK하이닉스는 부채로 투자하는 구조가 아니라 <b>신용시장에서 직접 타격받을 가능성은 낮음</b>",
     "다만 네오클라우드 프로젝트가 취소되면 GPU 주문을 거쳐 HBM 수요로 <b>간접 충격</b>. 한국 반도체 투자자도 CoreWeave 채권 수익률과 공사 중단 뉴스를 선행지표로 볼 필요",
     "증권사 하우스뷰와 비교하면 방향은 일치. 하나증권의 '신용 불안은 하위등급에서 먼저 관측'이라는 진단이 12월 들어 Nscale 공사 중단으로 현실화"],
    panel("하우스뷰 비교", cmp_tbl, "KB증권 「2027년 채권시장 전망」, 하나증권 「2027 전망 포럼」"),
    "").replace('<div class="two">', '<div class="one">'))

# ---------- Appendix ----------
srcs = [
    "KB증권, 「2027년 채권시장 전망」 (2026-11-02)", "하나증권, 「하나증권 리서치 2027 전망 포럼」 자산배분/해외크레딧 (2026-11-20)",
    "Apollo, Daily Spark: Credit Is Signaling an AI Capex Slowdown (2026-12-10)", "Reuters (2026-12-02) 인용: Advalorem, The AI Debt Selloff",
    "Yahoo Finance, Data center securities flash warning signs over AI debt supply", "JunkBondInvestor, Credit Weekly (2026-12-13)",
    "Luminix, Banks' AI Data Center Loans: Who Is Exposed", "Yahoo Finance / Chip Dispatch, CoreWeave bonds yield 17.9%",
    "Futu, Bernstein: CoreWeave's debt is at its maximum", "StockTitan, CoreWeave Debt Due Through 2027",
    "FourWeekMBA, CoreWeave Closes $4.3B Loan at 7.4%", "CNBC, Nscale scrambling for financing (2026-12-11)",
    "Business Standard / Invezz, Nscale halts Anthropic data centre (2026-12-10)", "NVIDIA, Form 10-Q (2026-10-25 분기) / CNBC (2026-12-09)",
    "CNBC, Oracle beats as cloud revenue jumps 80% (2026-12-14)", "Oracle, Q2 FY27 Earnings Slides",
    "Yahoo Finance, Oracle's Credit Risk Nears an 18-Year High", "Fortune, The AI boom's debt bonanza is drying up (2026-12-12)",
    "Bessemer Trust, Financing the AI Buildout", "IFR / Bisnow / CNBC, Moody's 데이터센터 리스 약정 관련 보도",
    "Guggenheim Investments, Corporate Credit Quarterly (2026-08)", "Aethir / Frontier Desk / Aju Press, GPU 담보 대출 관련",
    "Chase / Kiplinger, December 2026 Fed decision"]
page("Appendix. 출처", '<h2>주요 출처</h2><ol class="srcs">' + "".join(f"<li>{esc(s)}</li>" for s in srcs) + "</ol>"
     '<div class="src">주: 원문 링크는 저장소의 마크다운 보고서(reports/20261215_AI_신용시장_점검.md)에 정리</div>')

# ---------- Compliance ----------
PAGES.append(("std", "Compliance Notice", '''
<div class="comp">
<p>본 자료는 이종엽이 공개 보도·공시·증권사 리포트를 바탕으로 작성한 <b>참고용 분석</b>입니다.</p>
<p>본 자료는 특정 금융투자상품의 매수·매도를 권유하기 위한 것이 아니며, 투자 판단의 최종 책임은 투자자 본인에게 있습니다.</p>
<p>본 자료의 수치는 2026년 12월 15일까지의 공개 정보를 기준으로 하며, 2차 출처를 인용한 수치는 원문과 다를 수 있습니다. [확인 필요]로 표시된 항목은 원문 확인 전까지 참고용으로만 사용해야 합니다.</p>
<p>블룸버그·ICE 등 유료 데이터에는 접근하지 않았으며, 차트 일부는 보도에 인용된 값을 재구성하거나 예시 계산한 것입니다.</p>
<p>인용한 KB증권·하나증권 리포트의 견해는 각 사의 것이며, 본 자료는 해당 증권사와 관계가 없습니다.</p>
</div>''', ""))


# ---------- 렌더링 ----------
def render():
    total = len(PAGES)
    parts = []
    for idx, (kind, title, body, cls) in enumerate(PAGES, 1):
        if kind == "cover":
            parts.append(f'<section class="pg cover">{body}</section>')
            continue
        foot = f'<div class="ftr"><span>{idx}</span><span>YEOBI RESEARCH</span></div>'
        if kind == "toc":
            parts.append(f'<section class="pg">{header()}<div class="toc"><div class="toc-l">Contents</div><div class="toc-r">{body}</div></div>{foot}</section>')
            continue
        parts.append(f'<section class="pg {cls}">{header()}<h1>{esc(title)}</h1><div class="content">{body}</div>{foot}</section>')

    fonts = "\n".join(f'<link rel="stylesheet" href="{(FONT_DIR / f"{w}.css").as_uri()}">' for w in (400, 500, 700, 900))
    css = f"""
@page {{ size: 297mm 210mm; margin: 0; }}
* {{ box-sizing: border-box; }}
html,body {{ margin:0; padding:0; }}
body {{ font-family: 'Noto Sans KR', sans-serif; color:{TEXT}; -webkit-print-color-adjust: exact; print-color-adjust: exact; }}
.pg {{ width:297mm; height:210mm; position:relative; overflow:hidden; page-break-after:always; padding:0 13mm; }}
.hdr {{ position:absolute; top:9mm; left:13mm; right:13mm; height:8mm; border-bottom:1.5px solid {NAVY}; display:flex; justify-content:space-between; align-items:flex-end; padding-bottom:4px; }}
.hdr .rtitle {{ font-size:11.5px; color:#555; }}
.hdr .blocks {{ display:flex; }} .hdr .blocks i {{ display:block; height:7mm; }}
.hdr .blocks i:nth-child(1) {{ width:20mm; }} .hdr .blocks i:nth-child(2) {{ width:10mm; }} .hdr .blocks i:nth-child(3) {{ width:10mm; }}
.hdr .brand {{ font-size:13px; letter-spacing:1px; color:{NAVY}; }} .hdr .brand b {{ font-weight:900; }}
h1 {{ margin:0; position:absolute; top:22mm; left:16mm; font-size:30px; font-weight:700; letter-spacing:-0.5px; color:#111; }}
.content {{ position:absolute; top:38mm; left:16mm; right:16mm; bottom:16mm; }}
h2 {{ font-size:19px; font-weight:700; margin:0 0 7px; color:#111; }}
ul {{ margin:0 0 12px; padding-left:17px; }} li {{ font-size:13.4px; line-height:1.66; margin-bottom:3px; }}
ol.circ {{ list-style:none; counter-reset:c; padding-left:0; margin:0 0 14px; }}
ol.circ li {{ counter-increment:c; position:relative; padding-left:24px; font-size:14px; line-height:1.72; margin-bottom:8px; }}
ol.circ li::before {{ content: counter(c); position:absolute; left:0; top:5px; width:15px; height:15px; border:1px solid #333; border-radius:50%; font-size:10px; line-height:14px; text-align:center; }}
ol.circ.small li {{ font-size:13px; margin-bottom:14px; }}
.two {{ display:grid; grid-template-columns:1fr 1fr; gap:26px; margin-top:6px; }}
.one {{ margin-top:6px; }}
.panel .ptitle, .ftitle {{ font-size:14px; font-weight:700; color:#222; border-bottom:1.2px solid #BFBFBF; padding-bottom:5px; margin-bottom:8px; }}
.panel .pbody {{ min-height:78mm; display:flex; align-items:center; justify-content:center; }}
img.chart {{ width:100%; max-height:84mm; object-fit:contain; display:block; }}
.duo {{ flex-direction:column; }} .duo img.chart {{ max-height:40mm; }}
.panel .pbody > svg, .panel .pbody .duo svg {{ max-height:80mm; }}
.duo {{ display:flex; width:100%; gap:6px; }} .duo > div {{ flex:1; }}
.panel .pbody > .tbl, .panel .pbody > .quote {{ width:100%; }}
.src {{ font-size:11px; color:#444; margin-top:4px; line-height:1.4; }}
.tbl {{ border-collapse:collapse; width:100%; font-size:12.2px; }}
.tbl.big {{ font-size:13.2px; }} .tbl.big td {{ padding:9px 9px; }} .tbl.big th {{ padding:9px; }}
.tbl th {{ background:#EDEDED; color:#222; font-weight:700; padding:6px 8px; border-top:1.2px solid {NAVY}; border-bottom:.8px solid #9A9A9A; text-align:left; }}
.tbl tbody tr:last-child td {{ border-bottom:1px solid #9A9A9A; }}
.tbl td {{ padding:7px 8px; border-bottom:.6px solid #DCDCDC; line-height:1.4; vertical-align:middle; }}
.tbl td:first-child {{ font-weight:500; }}
.neg, .pos {{ color:{NAVY}; font-weight:700; }}
b {{ color:{NAVY}; }}
.chk {{ color:{MID}; font-size:10.5px; font-weight:700; white-space:nowrap; }}
.quote {{ background:#fff; border-left:3px solid {NAVY}; padding:6px 4px 6px 16px; font-size:13px; line-height:1.6; }}
.quote .qh {{ font-weight:700; color:{NAVY}; font-size:13px; margin-bottom:6px; }}
.quote .qh2 {{ font-weight:700; color:{NAVY}; margin:8px 0 2px; }}
.quote p {{ margin:0 0 6px; }}
.flow {{ margin:4px 0 16px; }}
.ftr {{ position:absolute; left:13mm; right:13mm; bottom:7mm; border-top:1px solid #5b5b5b; padding-top:4px; display:flex; justify-content:space-between; font-size:11px; color:#333; }}
.toc {{ position:absolute; top:60mm; left:16mm; right:16mm; display:grid; grid-template-columns:1fr 1.25fr; }}
.toc-l {{ font-size:20px; }}
.toc-row {{ display:flex; justify-content:space-between; font-size:15px; font-weight:500; border-bottom:1px solid #333; padding:8px 0 5px; margin-bottom:6px; }}
ol.srcs {{ columns:2; column-gap:30px; font-size:12.4px; line-height:1.75; padding-left:20px; margin:0; }}
ol.srcs li {{ font-size:12.4px; break-inside:avoid; }}
.comp {{ max-width:230mm; font-size:14px; line-height:1.9; color:#333; }}
.comp p {{ margin:0 0 10px; }}
/* cover */
.cover {{ padding:0; }}
.cv-band {{ position:absolute; top:12mm; left:8mm; right:8mm; height:0; border-top:2px solid {NAVY}; }}
.cv-band i {{ display:block; height:100%; }} .cv-band i:nth-child(1) {{ flex:60; }} .cv-band i:nth-child(2) {{ flex:25; }} .cv-band i:nth-child(3) {{ flex:15; }}
.cv-top {{ position:absolute; top:17mm; left:8mm; right:8mm; display:grid; grid-template-columns:44fr 28fr 28fr; font-size:12px; color:#555; }}
.cv-top .cv-date {{ font-weight:700; color:#111; }}
.cv-grid {{ position:absolute; top:44mm; left:12mm; right:16mm; bottom:10mm; display:grid; grid-template-columns:40% 60%; }}
.cv-auth {{ font-size:11.5px; line-height:1.55; padding-top:4mm; }} .cv-auth b {{ color:#111; }} .cv-auth span {{ color:#555; font-size:11px; display:inline-block; margin-bottom:6px; }}
.cv-title {{ font-size:40px; font-weight:700; letter-spacing:-1px; color:#111; }}
.cv-sub {{ font-size:22px; font-weight:700; margin:8px 0 18px; color:#222; }}
.cv-art {{ width:150mm; }} .cv-art img.chart {{ max-height:82mm; }}
.cv-logo {{ margin-top:8mm; font-size:20px; font-weight:700; color:{NAVY}; display:flex; align-items:center; gap:8px; }}
.cv-logo .mark {{ display:inline-flex; width:26px; height:26px; background:{NAVY}; color:#fff; border-radius:50%; align-items:center; justify-content:center; font-size:15px; font-weight:900; }}
.cv-auth {{ display:flex; flex-direction:column; padding-right:14mm; }}
.cv-person {{ border-top:2px solid {NAVY}; padding-top:9px; width:62mm; }}
.cv-role {{ font-size:12.5px; color:#555; letter-spacing:.6px; }}
.cv-name {{ font-size:20px; font-weight:700; color:#111; margin-top:3px; letter-spacing:1px; }}
.cv-auth .cv-logo {{ margin-top:auto; margin-bottom:6mm; }}
"""
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>AI 크레딧 점검</title>{fonts}<style>{css}</style></head><body>{''.join(parts)}</body></html>"""


OUT_DIR.mkdir(parents=True, exist_ok=True)
(OUT_DIR / "report.html").write_text(render(), encoding="utf-8")
print("pages:", len(PAGES))
