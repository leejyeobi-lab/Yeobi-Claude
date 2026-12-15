"""pptx 덱의 차트를 개인 양식으로 일괄 변환

사용:
  python convert_deck.py 덱.pptx                 # out/ 에 차트 PNG + data.json (슬라이드별 한 장씩)
  python convert_deck.py 덱.pptx --swap          # + 차트 그림을 원래 자리에 바꿔 넣은 pptx
  python convert_deck.py 덱.pptx --swap --navy   # + 빨간 강조 글씨를 네이비 굵게
  python convert_deck.py 덱.pptx --pages 3 4     # 특정 페이지만
"""
import argparse, json, os, re
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE as T
from PIL import Image
from jychart import extract, render
from jychart.style import INK

E = 914400


def safe(t):
    return re.sub(r'[^\w가-힣 _-]', '', t or '')[:28].strip().replace(' ', '_')


def red_to_navy(prs):
    A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
    n = 0
    for s in prs.slides:
        for el in s._element.iter(A + 'srgbClr'):
            v = el.get('val'); r, g, b = int(v[:2], 16), int(v[2:4], 16), int(v[4:], 16)
            par = el.getparent(); rpr = par.getparent() if par is not None else None
            if rpr is None or not (r >= 170 and g <= 80 and b <= 80):
                continue
            if rpr.tag in (A + 'rPr', A + 'endParaRPr', A + 'defRPr') or par.tag == A + 'buClr':
                el.set('val', INK.strip('#'))
                if rpr.tag in (A + 'rPr', A + 'endParaRPr'):
                    rpr.set('b', '1')
                n += 1
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pptx'); ap.add_argument('--out', default='out')
    ap.add_argument('--swap', action='store_true'); ap.add_argument('--navy', action='store_true')
    ap.add_argument('--pages', type=int, nargs='*')
    ap.add_argument('--overrides', default='overrides.json')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    items = extract.native_charts(a.pptx) + extract.wmf_charts(a.pptx, os.path.join(a.out, '_wmf'))
    # 축·이름 보정: overrides.json  {"p46_0135_0379": {"axis": {"Oracle CDS 5Y Spread": "R"}}}
    ov = json.load(open(a.overrides, encoding='utf-8')) if a.overrides and os.path.exists(a.overrides) else {}
    for d in items:
        o = ov.get(d.get('key', ''), {})
        for s in d.get('bars', []) + d.get('lines', []):
            new = o.get('axis', {}).get(s['name'])
            if new and new != s['axis']:
                sc = d.get('scale', {})
                if sc.get(s['axis']) and sc.get(new):   # 원본 좌표 기준으로 다른 축 눈금으로 다시 환산
                    (a0, b0), (a1, b1) = sc[s['axis']], sc[new]
                    s['y'] = [None if v is None else a1 * (v - b0) / a0 + b1 for v in s['y']]
                s['axis'] = new; d['axis_check'] = False
        if 'cats' in o: d['cats'] = o['cats']
    if a.pages:
        items = [d for d in items if d['slide'] in a.pages]
    done = []
    for d in sorted(items, key=lambda d: (d['slide'], d['box'][0], d['box'][1])):
        if d['kind'] == 'skip':
            print(f"{d['slide']:>2}p 건너뜀({d['reason']}): {d['title']}"); continue
        if not d['bars'] and not d['lines']:
            continue
        fn = os.path.join(a.out, f"{d['slide']:02d}p_{int(d['box'][0]*100):04d}_{safe(d['title'])}")
        d['png'] = render.render(d, fn, render.size_for(d['box'])); done.append(d)
        warn = '  [축확인: 좌/우축 표시 없음 → overrides.json]' if d.get('axis_check') else ''
        print(f"{d['slide']:>2}p {os.path.basename(d['png'])}{warn}")
    json.dump(done, open(os.path.join(a.out, 'data.json'), 'w'), ensure_ascii=False, indent=1,
              default=lambda o: list(o) if isinstance(o, tuple) else str(o))
    if a.swap:
        P = Presentation(a.pptx)
        for d in done:
            slide = P.slides[d['slide'] - 1]; L, Tp = d['box'][0], d['box'][1]
            for sh in list(extract._walk(slide.shapes)):
                if abs(sh.left / E - L) < .01 and abs(sh.top / E - Tp) < .01 and (
                        sh.shape_type == T.PICTURE or getattr(sh, 'has_chart', False)):
                    iw, ih = Image.open(d['png']).size
                    sc = min(sh.width / iw, sh.height / ih); w, h = int(iw * sc), int(ih * sc)
                    slide.shapes.add_picture(d['png'], sh.left + (sh.width - w) // 2, sh.top + (sh.height - h) // 2, w, h)
                    sh._element.getparent().remove(sh._element); break
        if a.navy:
            print('빨강→네이비 굵게:', red_to_navy(P))
        out = os.path.join(a.out, os.path.splitext(os.path.basename(a.pptx))[0] + '_개인양식.pptx')
        P.save(out); print('저장:', out)


if __name__ == '__main__':
    main()
