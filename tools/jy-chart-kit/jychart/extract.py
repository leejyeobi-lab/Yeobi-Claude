"""pptx 안 차트에서 숫자 뽑기

1) pptx 내장 엑셀 차트  → native_charts(): 원본 값 그대로
2) 엑셀에서 '그림(WMF)'으로 붙여넣은 차트 → wmf_charts(): LibreOffice로 SVG 변환 후
   축 눈금 라벨과 막대·선 좌표로 값을 역산 (오차: 눈금 간격의 약 0.1%)

필요: LibreOffice(soffice). 결과는 dict 목록 (slide, title, cats, bars, lines, unitL ...)
※ 자동 판별이 틀릴 수 있음: 범례 없는 차트의 계열 이름, 우축 소속, 그림으로 들어간 라벨은 사람이 확인.
"""
import os, re, glob, subprocess, tempfile
import numpy as np
from collections import Counter
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as T

E = 914400
NUM = re.compile(r'^\(?-?[\$]?[\d,]*\.?\d+%?\)?$')


def _walk(shapes):
    for s in shapes:
        if s.shape_type == T.GROUP:
            yield from _walk(s.shapes)
        else:
            yield s


def _title_near(slide, sh):
    """차트 바로 위 0.6인치 안의 짧은 텍스트를 제목으로 추정"""
    c = [t for t in _walk(slide.shapes) if t.has_text_frame and t.text_frame.text.strip()
         and 0 < (sh.top - t.top) / E < .6 and len(t.text_frame.text) < 60
         and not t.text_frame.text.strip().startswith(("자료", "("))
         and t.left < sh.left + sh.width * .7 and t.left + t.width > sh.left + sh.width * .2]
    return min(c, key=lambda t: sh.top - t.top).text_frame.text.strip().replace("\n", " ") if c else ""


# ------------------------------------------------------------------ 1) 내장 차트
def native_charts(pptx_path):
    C = '{http://schemas.openxmlformats.org/drawingml/2006/chart}'
    out = []
    P = Presentation(pptx_path)
    for i, slide in enumerate(P.slides, 1):
        for sh in _walk(slide.shapes):
            if not getattr(sh, "has_chart", False):
                continue
            pa = sh.chart._chartSpace.find(f'.//{C}plotArea')
            valax = [a for a in pa.findall(C + 'valAx')]
            right_id = None
            for a in valax:
                pos = a.find(C + 'axPos')
                if pos is not None and pos.get('val') == 'r':
                    right_id = a.find(C + 'axId').get('val')
            bars, lines, cats, stacked = [], [], None, False
            for ch in pa:
                tag = ch.tag.replace(C, '')
                if not tag.endswith('Chart'):
                    continue
                ids = [a.get('val') for a in ch.findall(C + 'axId')]
                side = 'R' if right_id and right_id in ids else 'L'
                g = ch.find(C + 'grouping')
                stacked = stacked or (g is not None and 'tacked' in g.get('val', ''))
                for s in ch.findall(C + 'ser'):
                    nm = ''.join(s.find(C + 'tx').itertext()).strip() if s.find(C + 'tx') is not None else ''
                    nm = re.sub(r'^.*?\$\d+', '', nm) if '!' in nm else nm
                    cats = cats or [v.text for v in s.findall(f'{C}cat//{C}pt/{C}v')]
                    pts = {int(p.get('idx')): float(p.find(C + 'v').text) for p in s.findall(f'{C}val//{C}pt')}
                    n = max(pts) + 1 if pts else 0
                    d = dict(name=nm, axis=side, y=[pts.get(k) for k in range(n)])
                    (bars if tag == 'barChart' else lines).append(d)
            out.append(dict(kind="native", slide=i, title=_title_near(slide, sh), cats=cats or [],
                            bars=bars, lines=lines, stacked=stacked,
                            box=(sh.left / E, sh.top / E, sh.width / E, sh.height / E)))
    return out


# ------------------------------------------------------------------ 2) WMF 그림 차트
def _twidth(t, fs):
    return sum((1.0 if '가' <= ch <= '힣' else .55) for ch in t) * fs


def _tonum(t):
    t = t.strip(); neg = t.startswith('(') and t.endswith(')')
    v = float(t.strip('()').replace(',', '').replace('%', '').replace('$', ''))
    return -v if neg else v


def _rgb(s):
    m = re.match(r'rgb\((\d+),(\d+),(\d+)\)', s or '')
    return tuple(map(int, m.groups())) if m else None


def _parse_svg(path):
    s = open(path, encoding='utf-8').read()
    texts = []
    for block in re.findall(r'<text[^>]*>.*?</text>', s, flags=re.S):
        rot = 'rotate' in block[:200]
        for x, y, inner in re.findall(r'class="TextPosition" x="([\d.]+)" y="([\d.]+)">(.*?)</tspan></tspan>', block):
            t = ''.join(re.findall(r'>([^<]*)', inner + '<'))
            fs = re.search(r'font-size="([\d.]+)px"', inner)
            if t.strip():
                texts.append(dict(x=float(x), y=float(y), t=t.strip(), fs=float(fs.group(1)) if fs else 0, rot=rot))
    texts.sort(key=lambda d: (round(d['y']), d['x']))
    merged = []
    catlike = lambda z: bool(re.search(r'\d', z)) and len(z) >= 3
    for d in texts:
        if d['rot']:
            d = dict(d); d['xe'] = d['x']; merged.append(d); continue
        if (merged and not merged[-1]['rot'] and abs(merged[-1]['y'] - d['y']) < 5
                and -150 <= d['x'] - merged[-1]['xe'] < 100
                and not (NUM.match(d['t']) and NUM.match(merged[-1]['t']))
                and not (catlike(d['t']) and catlike(merged[-1]['t']))):
            gap = ' ' if d['x'] - merged[-1]['xe'] > d['fs'] * .15 else ''
            merged[-1]['t'] += gap + d['t']; merged[-1]['xe'] = d['x'] + _twidth(d['t'], d['fs'])
        else:
            d = dict(d); d['xe'] = d['x'] + _twidth(d['t'], d['fs']); merged.append(d)
    paths = []
    for a in re.findall(r'<path ([^>]*?)/?>', s):
        f = re.search(r'fill="([^"]+)"', a); st = re.search(r'stroke="([^"]+)"', a); d = re.search(r' d="([^"]+)"', a)
        if d:
            paths.append(dict(fill=f.group(1) if f else None, stroke=st.group(1) if st else None, d=d.group(1)))
    return merged, paths


def _subpaths(d):
    out = []
    for seg in re.split(r'(?=M )', d):
        nums = list(map(float, re.findall(r'-?[\d.]+', seg)))
        if len(nums) >= 4:
            out.append(np.array(nums[:len(nums) // 2 * 2]).reshape(-1, 2))
    return out


def _spec(svg):
    texts, paths = _parse_svg(svg)
    segs, rects, polys = [], [], []
    for p in paths:
        fill = _rgb(p['fill']) if p['fill'] not in (None, 'none') else None
        for sp in _subpaths(p['d']):
            closed = len(sp) >= 4 and np.allclose(sp[0], sp[-1])
            if fill and closed and fill != (255, 255, 255):
                rects.append(dict(c=fill, x0=sp[:, 0].min(), x1=sp[:, 0].max(), y0=sp[:, 1].min(), y1=sp[:, 1].max()))
            elif not fill:
                col = _rgb(p['stroke'])
                if len(sp) == 2:
                    segs.append(dict(c=col, p=sp))
                elif len(sp) > 2 and not np.allclose(sp[0], sp[-1]):
                    polys.append(dict(c=col, p=sp))
    vert = [s for s in segs if abs(s['p'][0, 0] - s['p'][1, 0]) < 2.5 and abs(s['p'][0, 1] - s['p'][1, 1]) > 1200]
    horiz = [s for s in segs if abs(s['p'][0, 1] - s['p'][1, 1]) < 1 and abs(s['p'][0, 0] - s['p'][1, 0]) > 2500]
    if not vert:
        return None
    vx = sorted({round(s['p'][0, 0]) for s in vert})
    left_x = vx[0]; right_x = vx[-1] if len(vx) > 1 and vx[-1] - vx[0] > 2500 else None
    ytop = min(min(s['p'][:, 1]) for s in vert); ybot = max(max(s['p'][:, 1]) for s in vert)
    xr = (min(min(s['p'][:, 0]) for s in horiz), max(max(s['p'][:, 0]) for s in horiz)) if horiz else (left_x, left_x + 5000)
    if not right_x:
        rn = [t for t in texts if NUM.match(t['t']) and t['x'] > xr[1] - 20 and ytop - 200 < t['y'] < ybot + 200]
        if len(rn) >= 3:
            right_x = xr[1]

    def scale(ax, side):
        tk = sorted({round(s['p'][0, 1]) for s in segs if abs(s['p'][0, 1] - s['p'][1, 1]) < 1
                     and 20 < abs(s['p'][0, 0] - s['p'][1, 0]) < 200 and min(abs(s['p'][:, 0] - ax)) < 3})
        cand = [t for t in texts if NUM.match(t['t']) and (
            (side == 'L' and t['xe'] <= ax + 60 and ax - t['xe'] < 900) or
            (side == 'R' and t['x'] >= ax - 60 and t['x'] - ax < 900))]
        pairs = []
        for t in cand:
            ty = t['y'] - t['fs'] * .33
            near = min(tk, key=lambda v: abs(v - ty)) if tk else None
            pairs.append((near if (near is not None and abs(near - ty) < 150) else ty, _tonum(t['t'])))
        pairs = sorted(set(pairs))
        if len(pairs) < 2:
            return None
        ys, vs = np.array(pairs).T; a, b = np.polyfit(ys, vs, 1)
        r = np.abs(a * ys + b - vs); keep = r <= max(np.median(r) * 5, (vs.max() - vs.min()) * .02)
        if 2 <= keep.sum() < len(vs):
            ys, vs = ys[keep], vs[keep]; a, b = np.polyfit(ys, vs, 1)
        return dict(a=a, b=b, ticks=sorted(vs.tolist()), pct=any(t['t'].endswith('%') for t in cand),
                    lo=float(a * ybot + b), hi=float(a * ytop + b))

    sL = scale(left_x, 'L'); sR = scale(right_x, 'R') if right_x else None
    cats = [t for t in texts if ybot + 40 < t['y'] < ybot + (2200 if t['rot'] else 900)
            and xr[0] - 400 < t['x'] < xr[1] + 300 and not (t['xe'] <= left_x + 80)
            and not (right_x and t['x'] >= right_x - 40)]
    if cats:
        if any(c['rot'] for c in cats):
            cats = [c for c in cats if c['rot']]
        else:
            rows = Counter(round(c['y'] / 60) for c in cats); best = max(rows, key=lambda r: (rows[r], -r))
            cats = [c for c in cats if abs(round(c['y'] / 60) - best) <= 1]
    above = [t for t in texts if t['y'] < ytop + 50]
    fixp = lambda u: (u + ')') if (u and u.startswith('(') and ')' not in u) else u
    unitL = fixp(next((t['t'] for t in sorted(above, key=lambda t: abs(t['x'] - left_x))
                       if t['t'].startswith('(') and abs(t['x'] - left_x) < 1200), None))
    unitR = fixp(next((t['t'] for t in sorted(above, key=lambda t: abs(t['x'] - (right_x or 0)))
                       if right_x and t['t'].startswith('(') and abs(t['x'] - right_x) < 1500 and t['t'] != unitL), None))
    # 범례
    legend = {}
    small = [r for r in rects if (r['x1'] - r['x0']) < 260 and (r['y1'] - r['y0']) < 200]
    shortl = [s for s in segs if s['c'] and abs(s['p'][0, 1] - s['p'][1, 1]) < 1
              and 150 < abs(s['p'][0, 0] - s['p'][1, 0]) < 700 and s['p'][0, 1] < ybot - 50]
    for m in small + shortl:
        mx, my = (max(m['p'][:, 0]), m['p'][0, 1]) if 'p' in m else (m['x1'], (m['y0'] + m['y1']) / 2)
        tx = [t for t in texts if 0 < t['x'] - mx < 400 and abs((t['y'] - t['fs'] * .33) - my) < 120 and not NUM.match(t['t'])]
        if tx:
            legend.setdefault(m['c'], min(tx, key=lambda t: t['x'] - mx)['t'])
    bars = [r for r in rects if not (r in small and r['c'] in legend) and (r['x1'] - r['x0']) > 30
            and r['y1'] <= ybot + 5 and r['y0'] >= ytop - 5 and (r['x1'] - r['x0']) < .5 * (xr[1] - xr[0])]
    markers = [r for r in bars if abs((r['x1'] - r['x0']) - (r['y1'] - r['y0'])) < 30 and (r['x1'] - r['x0']) < 230]
    bars = [r for r in bars if r not in markers]
    lines = [p for p in polys if np.ptp(p['p'][:, 0]) > 600 and p['c'] and p['c'] != (255, 255, 255)
             and not (np.ptp(p['p'][:, 1]) < 2 and max(p['c']) - min(p['c']) < 25)]
    byc = {}
    for p in lines:
        byc.setdefault(p['c'], []).append(p['p'])
    lines = [dict(c=c, p=np.vstack(sorted(ps, key=lambda a: a[0, 0]))) for c, ps in byc.items()]
    return dict(sL=sL, sR=sR, ybot=ybot, xr=xr, unitL=unitL, unitR=unitR, legend=legend,
                cats=sorted([dict(x=(c['x'] + c['xe']) / 2, t=c['t']) for c in cats], key=lambda c: c['x']),
                bars=bars, markers=markers, lines=lines)


def _series(sp):
    sL, sR = sp['sL'], sp['sR']; val = lambda s, y: s['a'] * y + s['b']
    cats, leg = sp['cats'], sp['legend']
    out = dict(bars=[], lines=[], stacked=False, cats=[c['t'] for c in cats])
    cx = np.array([c['x'] for c in cats]) if cats else None
    rhint = lambda n: bool(n) and bool(re.search(r'\(우|우\)|\(R\)', n))
    if sp['bars'] and cats:
        cols = {}
        for b in sp['bars']:
            cols.setdefault(b['c'], []).append(b)
        allc = sorted(cols)
        cen = {c: np.array([(b['x0'] + b['x1']) / 2 for b in bs]) for c, bs in cols.items()}
        stacked = len(allc) > 1 and all(min(abs(cen[allc[0]] - x)) < 25 for x in cen[allc[1]])
        out['stacked'] = stacked
        for c in allc:
            name = leg.get(c, ''); s = sR if (sR and rhint(name)) else sL
            vals = [None] * len(cats)
            for b in cols[c]:
                k = int(np.argmin(abs(cx - (b['x0'] + b['x1']) / 2)))
                top, bot = val(s, b['y0']), val(s, b['y1'])
                vals[k] = round(float(top - bot if stacked else (top if abs(top) >= abs(bot) else bot)), 4)   # 음수 막대는 아래쪽 끝
            out['bars'].append(dict(name=name, color=c, axis='R' if s is sR else 'L', y=vals))
    mk = {}
    for m in sp['markers']:
        mk.setdefault(m['c'], []).append(m)
    for l in sp['lines']:
        c = l['c']; name = leg.get(c, '')
        s, ax = (sR, 'R') if (sR and (rhint(name) or (sp['bars'] and not re.search(r'좌', name)))) else (sL, 'L')
        if sR and not sp['bars'] and not rhint(name) and not re.search(r'좌', name):
            out['axis_check'] = True   # 좌/우축 표시가 없는 이중축 선 차트: 사람이 확인
        if cats and (c in mk and abs(len(mk[c]) - len(cats)) <= 1 or (sp['bars'] and len(l['p']) <= len(cats) + 2)):
            vals = [None] * len(cats)
            src = [((m['x0'] + m['x1']) / 2, (m['y0'] + m['y1']) / 2) for m in mk[c]] if c in mk else l['p'].tolist()
            for x, y in src:
                vals[int(np.argmin(abs(cx - x)))] = round(float(val(s, y)), 4)
            out['lines'].append(dict(name=name, color=c, axis=ax, y=vals))
        else:   # 촘촘한 시계열: 원본 x 픽셀을 카테고리 축 좌표로 환산해 그대로 보존
            x = (l['p'][:, 0] - cats[0]['x']) / (cats[-1]['x'] - cats[0]['x']) * (len(cats) - 1) if len(cats) >= 2 else l['p'][:, 0]
            out['lines'].append(dict(name=name, color=c, axis=ax, x=x.tolist(),
                                     y=[round(float(val(s, y)), 4) for y in l['p'][:, 1]]))
    return out


def wmf_charts(pptx_path, workdir=None):
    workdir = workdir or tempfile.mkdtemp(prefix="wmf_"); os.makedirs(workdir, exist_ok=True)
    P = Presentation(pptx_path); items = []
    for i, slide in enumerate(P.slides, 1):
        for sh in _walk(slide.shapes):
            if sh.shape_type == T.PICTURE and sh.image.ext in ("wmf", "emf"):
                key = f"p{i:02d}_{int(sh.left / E * 100):04d}_{int(sh.top / E * 100):04d}"
                fn = os.path.join(workdir, f"{key}.{sh.image.ext}")
                open(fn, "wb").write(sh.image.blob)
                items.append((key, i, fn, _title_near(slide, sh), (sh.left / E, sh.top / E, sh.width / E, sh.height / E)))
    if not items:
        return []
    subprocess.run(["soffice", "--headless", "--convert-to", "svg", "--outdir", workdir] + [f for _, _, f, _, _ in items],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    out = []
    for key, i, fn, title, box in items:
        svg = os.path.splitext(fn)[0] + ".svg"
        sp = _spec(svg) if os.path.exists(svg) else None
        if not sp or not sp['sL']:
            out.append(dict(kind="skip", key=key, slide=i, title=title, box=box, reason="표/그림(축 없음)"))
            continue
        ser = _series(sp)
        out.append(dict(kind="wmf", key=key, slide=i, title=title, box=box, unitL=sp['unitL'], unitR=sp['unitR'],
                        ticksL=sp['sL']['ticks'], ticksR=sp['sR']['ticks'] if sp['sR'] else None,
                        pctL=sp['sL']['pct'], pctR=sp['sR']['pct'] if sp['sR'] else False,
                        scale={'L': (sp['sL']['a'], sp['sL']['b']), 'R': (sp['sR']['a'], sp['sR']['b']) if sp['sR'] else None}, **ser))
    return out
