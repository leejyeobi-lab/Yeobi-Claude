"""유진식 프레임: 굵은 제목 + 얇은 연회색 선 + 차트 + '자료:' 줄
기본은 슬라이드에서 제목·선을 직접 맞추고 차트 PNG만 쓴다.
그림 한 장으로 필요할 때만 framed() 를 쓴다. 자료 줄에는 원출처만(본인 이름 X).
"""
from PIL import Image, ImageDraw, ImageFont
from matplotlib import font_manager
from . import style as S


def _font(bold, px):
    prop = font_manager.FontProperties(family=S.FONT, weight="bold" if bold else "regular")
    path = font_manager.findfont(prop)
    try:
        return ImageFont.truetype(path, px, index=1 if path.endswith(".ttc") and "CJK" in path else 0)
    except Exception:
        return ImageFont.truetype(path, px)


def framed(chart_png, out_png, title, source):
    ch = Image.open(chart_png).convert("RGB"); W = ch.width
    pt = S.DPI / 72
    ft, fs = _font(True, int(9 * pt)), _font(False, int(6.5 * pt))
    pad = int(.04 * S.DPI); title_h = int(9 * pt * 1.55); gap = int(.06 * S.DPI)
    top = pad + title_h + gap; src_h = int(6.5 * pt * 1.8)
    canvas = Image.new("RGB", (W, top + ch.height + int(src_h * 1.3) + pad), "white"); d = ImageDraw.Draw(canvas)
    x0 = int(S.MARGIN["left"] * S.DPI * .12)
    d.text((x0, pad), title, font=ft, fill="#222222")
    y = pad + title_h
    d.rectangle([x0, y, W - x0, y + max(2, int(.6 * pt))], fill="#BFBFBF")
    canvas.paste(ch, (0, top))
    ly = top + ch.height + int(src_h * .08)  # 자료 줄 위 연회색 선(제목 아래 선과 같은 굵기)
    d.rectangle([x0, ly, W - x0, ly + max(2, int(.6 * pt))], fill="#BFBFBF")
    d.text((x0, ly + int(src_h * .22)), "자료: " + source, font=fs, fill="#555555")
    canvas.save(out_png)
    return out_png
