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
