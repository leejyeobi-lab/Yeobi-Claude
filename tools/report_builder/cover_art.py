"""표지 일러스트 (인라인 SVG, 잉크 네이비 + 코랄 포인트 1개)."""
INK, CORAL, SLATE, MIST, BG = "#1B2A41", "#E4572E", "#7D8FA6", "#C9D3DF", "#F3F5F8"


def _wrap(body, w=600, h=340):
    return (f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">'
            f'<rect width="{w}" height="{h}" rx="6" fill="{BG}"/>{body}</svg>')


def fed_art():
    """중앙은행 건물 + 계단식으로 오르는 금리 경로, 끝점만 코랄."""
    b = []
    # 바닥선
    b.append(f'<line x1="40" y1="300" x2="560" y2="300" stroke="{MIST}" stroke-width="1.5"/>')
    # 계단
    for i, (x0, x1) in enumerate(((70, 330), (80, 320), (90, 310))):
        y = 290 - i * 10
        b.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="10" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
    # 기둥 6개
    for k in range(6):
        x = 104 + k * 36
        b.append(f'<rect x="{x}" y="160" width="14" height="110" fill="#fff" stroke="{INK}" stroke-width="1.6"/>')
        b.append(f'<line x1="{x + 7}" y1="166" x2="{x + 7}" y2="264" stroke="{MIST}" stroke-width="1"/>')
    # 엔타블러처 + 박공
    b.append(f'<rect x="88" y="146" width="244" height="14" fill="#fff" stroke="{INK}" stroke-width="1.8"/>')
    b.append(f'<polygon points="80,146 340,146 210,98" fill="#fff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')
    b.append(f'<circle cx="210" cy="128" r="7" fill="none" stroke="{SLATE}" stroke-width="1.6"/>')
    # 금리 계단 경로 (실제: 잉크 실선, 전망: 코랄 점선)
    b.append(f'<path d="M300 262 H360 V240 H420 V214 H470" fill="none" stroke="{INK}" stroke-width="3.2" stroke-linejoin="round"/>')
    b.append(f'<path d="M470 214 V188 H515 V162 H548" fill="none" stroke="{CORAL}" stroke-width="3.2" stroke-dasharray="7 6" stroke-linejoin="round"/>')
    b.append(f'<circle cx="548" cy="162" r="7" fill="{CORAL}"/>')
    b.append(f'<circle cx="470" cy="214" r="5" fill="{INK}"/>')
    # 보조 점 격자
    for gx in range(380, 560, 24):
        for gy in range(60, 130, 22):
            b.append(f'<circle cx="{gx}" cy="{gy}" r="1.6" fill="{MIST}"/>')
    return _wrap("".join(b))


def credit_art():
    """데이터센터 랙을 배경으로 한 사슬, 가장 약한 고리(코랄)에 균열."""
    b = []
    # 배경 서버 랙
    for k in range(6):
        x = 50 + k * 86
        b.append(f'<rect x="{x}" y="70" width="66" height="210" rx="3" fill="#fff" stroke="{MIST}" stroke-width="1.5"/>')
        for r in range(9):
            y = 84 + r * 21
            b.append(f'<line x1="{x + 10}" y1="{y}" x2="{x + 44}" y2="{y}" stroke="{MIST}" stroke-width="2.2"/>')
            b.append(f'<circle cx="{x + 54}" cy="{y}" r="2.2" fill="{MIST}"/>')
    b.append(f'<line x1="30" y1="290" x2="570" y2="290" stroke="{MIST}" stroke-width="1.5"/>')
    # 사슬: 가로 고리(정면) / 측면 고리 교대
    links = []
    for i in range(7):
        cx = 75 + i * 75
        links.append((cx, i % 2 == 0))
    weak = 4  # 코랄 고리 위치 (정면 고리)
    for i, (cx, front) in enumerate(links):
        col = CORAL if i == weak else INK
        if front:
            b.append(f'<rect x="{cx - 50}" y="152" width="100" height="46" rx="23" fill="none" stroke="{col}" stroke-width="9"/>')
        else:
            b.append(f'<rect x="{cx - 50}" y="168" width="100" height="14" rx="7" fill="{col}"/>')
    # 약한 고리 균열: 흰 틈 + 파편 선
    wx = links[weak][0]
    b.append(f'<rect x="{wx + 14}" y="146" width="10" height="14" fill="{BG}" transform="rotate(18 {wx + 19} 153)"/>')
    b.append(f'<path d="M{wx + 30} 136 l8 -10 M{wx + 36} 140 l12 -4 M{wx + 24} 134 l2 -12" stroke="{CORAL}" stroke-width="2.2" stroke-linecap="round"/>')
    return _wrap("".join(b))


# ---------- 표지 전면 일러스트 (A4 가로 전체, 1123×794) ----------
W, H = 1123, 794


def _page(body):
    return (f'<svg viewBox="0 0 {W} {H}" width="100%" height="100%" preserveAspectRatio="xMidYMid slice" '
            f'xmlns="http://www.w3.org/2000/svg"><rect width="{W}" height="{H}" fill="{BG}"/>{body}</svg>')


def fed_full():
    b = []
    # 점 격자 (우상단)
    for gx in range(800, 1100, 30):
        for gy in range(150, 300, 28):
            b.append(f'<circle cx="{gx}" cy="{gy}" r="2" fill="{MIST}"/>')
    b.append(f'<line x1="460" y1="690" x2="{W}" y2="690" stroke="{MIST}" stroke-width="2"/>')
    # 계단
    for i, (x0, x1) in enumerate(((520, 900), (535, 885), (550, 870))):
        y = 676 - i * 14
        b.append(f'<rect x="{x0}" y="{y}" width="{x1 - x0}" height="14" fill="#fff" stroke="{INK}" stroke-width="2"/>')
    # 기둥
    for k in range(6):
        x = 572 + k * 54
        b.append(f'<rect x="{x}" y="420" width="22" height="228" fill="#fff" stroke="{INK}" stroke-width="2"/>')
        b.append(f'<line x1="{x + 11}" y1="430" x2="{x + 11}" y2="638" stroke="{MIST}" stroke-width="1.4"/>')
    b.append(f'<rect x="548" y="398" width="344" height="22" fill="#fff" stroke="{INK}" stroke-width="2.2"/>')
    b.append(f'<polygon points="536,398 904,398 720,326" fill="#fff" stroke="{INK}" stroke-width="2.4" stroke-linejoin="round"/>')
    b.append(f'<circle cx="720" cy="372" r="10" fill="none" stroke="{SLATE}" stroke-width="2"/>')
    # 금리 계단: 실제(잉크) → 전망(코랄 점선)
    b.append(f'<path d="M880 640 H940 V600 H990 V556 H1030" fill="none" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>')
    b.append(f'<path d="M1030 556 V512 H1065 V468 H1095" fill="none" stroke="{CORAL}" stroke-width="4" stroke-dasharray="9 7" stroke-linejoin="round"/>')
    b.append(f'<circle cx="1030" cy="556" r="6" fill="{INK}"/><circle cx="1095" cy="468" r="9" fill="{CORAL}"/>')
    return _page("".join(b))


def credit_full():
    b = []
    b.append(f'<line x1="460" y1="690" x2="{W}" y2="690" stroke="{MIST}" stroke-width="2"/>')
    # 서버 랙
    for k in range(7):
        x = 470 + k * 90
        b.append(f'<rect x="{x}" y="300" width="70" height="390" rx="4" fill="#fff" stroke="{MIST}" stroke-width="2"/>')
        for r in range(15):
            y = 320 + r * 24
            b.append(f'<line x1="{x + 11}" y1="{y}" x2="{x + 46}" y2="{y}" stroke="{MIST}" stroke-width="2.6"/>')
            b.append(f'<circle cx="{x + 57}" cy="{y}" r="2.6" fill="{MIST}"/>')
    # 사슬 (정면 고리 / 측면 고리 교대)
    weak = 10
    for i in range(16):
        cx = -20 + i * 80
        col = CORAL if i == weak else INK
        if i % 2 == 0:
            b.append(f'<rect x="{cx - 54}" y="476" width="108" height="50" rx="25" fill="none" stroke="{col}" stroke-width="10"/>')
        else:
            b.append(f'<rect x="{cx - 54}" y="493" width="108" height="16" rx="8" fill="{col}"/>')
    wx = -20 + weak * 80
    b.append(f'<rect x="{wx + 14}" y="468" width="12" height="18" fill="{BG}" transform="rotate(18 {wx + 20} 477)"/>')
    b.append(f'<path d="M{wx + 32} 458 l9 -12 M{wx + 39} 463 l14 -5 M{wx + 25} 456 l2 -14" stroke="{CORAL}" stroke-width="2.6" stroke-linecap="round"/>')
    return _page("".join(b))


def pharma_full():
    """재생(PN/PDRN) DNA 이중나선 + 세계로 뻗는 점 격자. 코랄 포인트는 염기쌍 1개."""
    import math
    b = []
    for gx in range(800, 1100, 30):
        for gy in range(120, 250, 28):
            b.append(f'<circle cx="{gx}" cy="{gy}" r="2" fill="{MIST}"/>')
    b.append(f'<line x1="460" y1="690" x2="{W}" y2="690" stroke="{MIST}" stroke-width="2"/>')
    x0, x1, cy, amp, per = 470, 1140, 470, 105, 300
    s1, s2, rungs = [], [], []
    for x in range(x0, x1 + 1, 6):
        t = (x - x0) / per * 2 * math.pi
        s1.append(f"{x},{cy + amp * math.sin(t):.1f}"); s2.append(f"{x},{cy - amp * math.sin(t):.1f}")
    k = 0
    for x in range(x0 + 12, x1, 25):
        t = (x - x0) / per * 2 * math.pi
        ya, yb = cy + amp * math.sin(t), cy - amp * math.sin(t)
        if abs(ya - yb) < 14:
            continue
        col, w = (CORAL, 7) if k == 15 else (MIST, 3.2)
        rungs.append(f'<line x1="{x}" y1="{ya:.1f}" x2="{x}" y2="{yb:.1f}" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>')
        k += 1
    b += rungs
    b.append(f'<polyline points="{" ".join(s2)}" fill="none" stroke="{SLATE}" stroke-width="5"/>')
    b.append(f'<polyline points="{" ".join(s1)}" fill="none" stroke="{INK}" stroke-width="5"/>')
    return _page("".join(b))


LOGO = ('<div class="cv-logo"><svg width="24" height="26" viewBox="0 0 26 28"><path d="M5 3 V24 H21" stroke="#1B2A41" '
        'stroke-width="3.4" fill="none" stroke-linecap="square"/><rect x="18" y="5" width="6" height="6" fill="#E4572E"/></svg>'
        '<b>Lucyeobi</b><span class="wm">Research</span></div>')


def cover_html(art, title, sub, date):
    return (f'<div class="cv-bg">{art}</div>'
            f'<div class="cv-band"></div>'
            f'<div class="cv-top"><span>Lucyeobi Research</span><span class="cv-date">{date}</span><span>리서치 리포트</span></div>'
            f'<div class="cv-hero"><div class="cv-title">{title}</div><div class="cv-sub">{sub}</div></div>'
            f'<div class="cv-foot"><div class="cv-person"><div class="cv-role">Researcher</div><div class="cv-name">이종엽</div></div>{LOGO}</div>')


COVER_CSS = """
.cv-bg {{ position:absolute; inset:0; z-index:0; }} .cv-bg svg {{ display:block; }}
.cover > div:not(.cv-bg) {{ z-index:1; }}
.cv-hero {{ position:absolute; top:46mm; left:16mm; width:150mm; }}
.cv-hero .cv-title {{ font-size:44px; }} .cv-hero .cv-sub {{ font-size:22px; margin-top:12px; }}
.cv-foot {{ position:absolute; left:16mm; bottom:24mm; }}
.cv-foot .cv-person {{ width:62mm; border-top:2px solid {NAVY}; padding-top:9px; }}
.cv-foot .cv-logo {{ margin-top:12mm; }}
.cv-foot .cv-logo .wm {{ font-size:21px; font-weight:400; color:#7D8FA6; margin-left:-3px; }}
"""
