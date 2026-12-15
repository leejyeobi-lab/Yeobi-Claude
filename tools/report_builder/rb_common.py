"""리포트 공통 모듈: 페이지 템플릿 + 렌더링(A4 가로 HTML).
사용: import rb_common as R; R.setup(font_dir, chart_dir, brand_title); R.page(...); R.write(out_dir, doc_title)
"""
import html
import re
from pathlib import Path

NAVY = "#1B2A41"; MID = "#7D8FA6"; LIGHT = "#C9D3DF"; TEXT = "#1E1E1E"
esc = html.escape
FONT_DIR = CHART_DIR = None
HEADER_TITLE = ""


def setup(font_dir, chart_dir, header_title):
    global FONT_DIR, CHART_DIR, HEADER_TITLE
    FONT_DIR = Path(font_dir).resolve(); CHART_DIR = Path(chart_dir).resolve(); HEADER_TITLE = header_title


def img(name):
    return f'<img class="chart" src="{(CHART_DIR / (name + ".png")).as_uri()}">'


# ---------- 페이지 템플릿 ----------
PAGES = []


def header():
    return f'<div class="hdr"><div class="brand">LUCYEOBI <b>RESEARCH</b></div><div class="rtitle">{esc(HEADER_TITLE)}</div></div>'


def page(title, body, cls=""):
    PAGES.append(("std", title, body, cls))



def clean_src(src):
    """자료 줄은 원출처 이름만: 괄호(일자·매체), '인용 보도'·'인용' 제거."""
    s = re.sub(r"\s*\([^()]*\)", "", src)
    s = re.sub(r"\s*인용 보도|\s*인용", "", s)
    parts = [p.strip() for p in s.split(",") if p.strip()]
    return ", ".join(dict.fromkeys(parts))


def panel(title, content, src, note=None):
    n = f"<br>주: {esc(note)}" if note else ""
    return (f'<div class="panel"><div class="ptitle">{esc(title)}</div><div class="pbody">{content}</div>'
            f'<div class="src">자료: {esc(clean_src(src))}{n}</div></div>')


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

# ---------- 렌더링 ----------
def render(doc_title):
    total = len(PAGES)
    parts = []
    for idx, (kind, title, body, cls) in enumerate(PAGES, 1):
        if kind == "cover":
            parts.append(f'<section class="pg cover">{body}</section>')
            continue
        foot = f'<div class="ftr"><span>{idx}</span><span>LUCYEOBI RESEARCH</span></div>'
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
.src {{ font-size:11px; color:#444; margin-top:6px; padding-top:5px; border-top:1.2px solid #BFBFBF; line-height:1.4; }}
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
.cv-logo b {{ font-weight:700; color:{NAVY}; }} .cv-auth .cv-logo .wm {{ font-size:21px; font-weight:400; color:#7D8FA6; margin:0 0 0 -3px; display:inline; }}
.cv-logo {{ gap:9px !important; font-size:21px !important; }}
.cv-band {{ border-top:1.6px solid {NAVY} !important; }}
.cv-band::before {{ content:""; position:absolute; left:0; top:-4.2px; width:20mm; height:6.8px; background:#E4572E; }}
.hdr::after {{ content:""; position:absolute; left:0; bottom:-2.6px; width:12mm; height:3.6px; background:#E4572E; }}
.cv-bg {{ position:absolute; inset:0; z-index:0; }} .cv-bg svg {{ display:block; }}
.cover > div:not(.cv-bg) {{ z-index:1; }}
.cv-hero {{ position:absolute; top:46mm; left:16mm; width:150mm; }}
.cv-hero .cv-title {{ font-size:44px; }} .cv-hero .cv-sub {{ font-size:22px; margin-top:12px; }}
.cv-foot {{ position:absolute; left:16mm; bottom:24mm; }}
.cv-foot .cv-person {{ width:62mm; border-top:2px solid {NAVY}; padding-top:9px; }}
.cv-foot .cv-logo {{ margin-top:12mm; }}
.cv-foot .cv-logo .wm {{ font-size:21px; font-weight:400; color:#7D8FA6; margin-left:-3px; }}
"""
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><title>{esc(doc_title)}</title>{fonts}<style>{css}</style></head><body>{''.join(parts)}</body></html>"""


def write(out_dir, doc_title):
    out_dir = Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "report.html").write_text(render(doc_title), encoding="utf-8")
    print("pages:", len(PAGES))
