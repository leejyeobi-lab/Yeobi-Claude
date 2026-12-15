"""표 PNG (리서치 표 결: 굵은 제목+연회색 선, 연회색 헤더 띠, 맨 위 네이비 선, 가로선만)
필요: playwright (python -m playwright install chromium)
"""
import os, html
from .style import FONT


def table(out_png, title, header, rows, source, bold_col=None, bold_values=(), widths=None,
          center_cols=(), width_px=820):
    """rows: [[셀...]]. bold_values: bold_col 열에서 굵게 할 값(예: ('매파',))"""
    esc = html.escape
    cg = ''.join(f'<col style="width:{w}%">' for w in widths) if widths else ''
    th = ''.join(f'<th class="{"c" if i in center_cols else ""}">{esc(h)}</th>' for i, h in enumerate(header))
    trs = []
    for r in rows:
        tds = []
        for i, v in enumerate(r):
            cls = ('c ' if i in center_cols else '') + ('b' if i == bold_col and v in bold_values else '')
            tds.append(f'<td class="{cls}">{esc(str(v))}</td>')
        trs.append('<tr>' + ''.join(tds) + '</tr>')
    doc = f'''<!doctype html><meta charset="utf-8"><style>
body{{margin:0;background:#fff;font-family:"{FONT}",sans-serif;color:#222}}
.w{{width:{width_px}px;padding:12px 16px 10px}}
h1{{font-size:16px;font-weight:700;color:#222;margin:0 0 5px}}
.rule{{height:1.2px;background:#BFBFBF;margin-bottom:8px}}
table{{width:100%;border-collapse:collapse;font-size:12.5px}}
th{{text-align:left;font-weight:700;background:#EDEDED;padding:5px 7px;border-top:1.2px solid #1B2A41;border-bottom:.8px solid #9A9A9A}}
td{{padding:4px 7px;border-bottom:.6px solid #DCDCDC;white-space:nowrap}}
tr:last-child td{{border-bottom:1px solid #9A9A9A}}
.c{{text-align:center}} .b{{font-weight:700}}
.src{{font-size:10.5px;color:#555;margin-top:6px;padding-top:5px;border-top:1.2px solid #BFBFBF}}
</style><div class="w"><h1>{esc(title)}</h1><div class="rule"></div>
<table>{cg}<tr>{th}</tr>{''.join(trs)}</table><div class="src">자료: {esc(source)}</div></div>'''
    tmp = os.path.splitext(out_png)[0] + '.html'
    open(tmp, 'w', encoding='utf-8').write(doc)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(device_scale_factor=3, viewport={"width": width_px + 60, "height": 600})
        pg.goto('file://' + os.path.abspath(tmp)); pg.locator('.w').screenshot(path=out_png); b.close()
    os.remove(tmp)
    return out_png
