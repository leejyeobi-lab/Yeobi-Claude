"""extract.py 결과(dict) → 개인 양식 차트 PNG (원본 축 눈금 유지)"""
import re, numpy as np
from matplotlib.ticker import FixedLocator, FuncFormatter
from . import style as S

BAR_COLS = [S.INK, S.SLATE, S.MIST, "#A9B4C2"]


def _is_red(c):
    return isinstance(c, (tuple, list)) and c[0] > 180 and c[1] < 90 and c[2] < 90


def _tickfmt(ticks, pct):
    step = np.diff(ticks).min() if len(ticks) > 1 else 1
    dec = 0 if step >= 1 else (1 if step >= .1 else 2)
    return FuncFormatter(lambda v, p: f"{v:,.{dec}f}" + ('%' if pct else ''))


def _auto_ticks(vals):
    from matplotlib.ticker import MaxNLocator
    v = [x for x in vals if x is not None]
    if not v:
        return [0, 1]
    t = list(MaxNLocator(6).tick_values(min(0, min(v)), max(v)))
    if t[-1] < max(v):
        t.append(t[-1] + t[1] - t[0])
    return [float(x) for x in t]


def render(d, path, size):
    bars, lines, cats = d['bars'], d['lines'], d['cats']; n = len(cats)
    vL = [v for s in bars + lines if s['axis'] == 'L' for v in s['y'] if v is not None]
    vR = [v for s in bars + lines if s['axis'] == 'R' for v in s['y'] if v is not None]
    if d.get('stacked') and bars:
        vL += [sum(x for x in col if x) for col in zip(*[b['y'] for b in bars])]
    tL = d.get('ticksL') or _auto_ticks(vL); tR = d.get('ticksR') or (_auto_ticks(vR) if vR else None)
    has_r = bool(vR)
    fig, ax = S.base(size, d.get('unitL'), d.get('unitR') if has_r else None, right_axis=has_r or bool(lines))
    ax.set_ylim(tL[0], tL[-1]); ax.yaxis.set_major_locator(FixedLocator(tL)); ax.yaxis.set_major_formatter(_tickfmt(tL, d.get('pctL')))
    ax2 = None
    if has_r:
        ax2 = ax.twinx(); ax2.spines[["top", "left", "bottom"]].set_visible(False)
        ax2.spines["right"].set_color(S.AXIS); ax2.spines["right"].set_linewidth(.5)
        ax2.set_ylim(tR[0], tR[-1]); ax2.yaxis.set_major_locator(FixedLocator(tR)); ax2.yaxis.set_major_formatter(_tickfmt(tR, d.get('pctR')))
    idx = np.arange(n); handles = []; nb = len(bars)
    label_bars = n <= 12 and nb <= 2
    if nb:
        bottom = np.zeros(n); w = .5 if (nb == 1 or d.get('stacked')) else .7 / nb
        for k, b in enumerate(bars):
            y = np.array([np.nan if v is None else v for v in b['y']], float)
            col = S.INK if nb == 1 else BAR_COLS[k % 4]; A = ax2 if (b['axis'] == 'R' and ax2) else ax
            if d.get('stacked'):
                h = A.bar(idx, np.nan_to_num(y), w, bottom=bottom, color=col, label=b['name'] or None)
                if label_bars:
                    for i in range(n):
                        if y[i] and abs(y[i]) > (tL[-1] - tL[0]) * .06:
                            A.text(i, bottom[i] + y[i] / 2, S.fmt(y[i], 'auto'), ha='center', va='center', fontsize=5.3,
                                   color='white' if col in (S.INK, S.SLATE) else S.TEXT)
                bottom += np.nan_to_num(y)
            else:
                pos = idx + (k - (nb - 1) / 2) * w
                h = A.bar(pos, y, w * .9, color=col, label=b['name'] or None)
                if label_bars:
                    for p, v in zip(pos, y):
                        if not np.isnan(v):
                            A.text(p, v, S.fmt(v, 'auto'), ha='center', va='bottom' if v >= 0 else 'top',
                                   fontsize=5.4 if nb == 1 else 5.0, color=S.TEXT)
            handles.append(h)
    alt = iter([S.INK, S.SLATE, S.MIST, "#A9B4C2"])
    for l in sorted(lines, key=lambda l: (not _is_red(l.get('color')),)):
        col = S.CORAL if (_is_red(l.get('color')) or nb) else next(alt)
        if nb and col == S.CORAL and any(h.get_color() == S.CORAL for h in handles if hasattr(h, 'get_color')):
            col = next(alt)
        A = ax2 if (l['axis'] == 'R' and ax2) else ax
        y = np.array([np.nan if v is None else v for v in l['y']], float)
        if 'x' in l:
            h, = A.plot(l['x'], y, color=col, lw=.9 if len(y) > 200 else 1.1, label=l['name'] or None)
        else:
            flat = np.nanmax(y) - np.nanmin(y) < 1e-9
            h, = A.plot(idx, y, color=col, lw=.9 if flat else 1.1, ls=(0, (3, 2)) if flat else '-',
                        marker=None if flat or n > 20 else 'o', ms=2.2, label=l['name'] or None)
            last = [i for i in range(n) if not np.isnan(y[i])][-1]
            pct = d.get('pctR') if A is ax2 else d.get('pctL')
            A.annotate(f"{y[last]:.0f}%" if pct else S.fmt(y[last], 'auto'), (last, y[last]), xytext=(5, 0),
                       textcoords='offset points', ha='left', va='center', fontsize=5.6, color=col, annotation_clip=False)
        handles.append(h)
    ax.set_xticks(idx, cats)
    ax.set_xlim(-.6 if nb else -.3, n - .4 if nb else n - .7)
    S.fit_xticks(fig, ax, cats)
    named = [h for h in handles if h.get_label() and not h.get_label().startswith('_')
             and not re.fullmatch(r'(열|계열|Series)\s*\d+', h.get_label())]
    if len(named) >= 2:
        S.legend(ax, handles=named, ncol=2 if sum(len(h.get_label()) for h in named) > 40 else 4)
    return S.save(fig, path)


def size_for(box):
    """원본 차트 자리(가로, 세로 인치)에 가장 가까운 고정 규격"""
    w, h = box[2], box[3]
    return min(S.SIZE.values(), key=lambda s: abs(s[0] - w) / s[0] + abs(s[1] - h) / s[1])
