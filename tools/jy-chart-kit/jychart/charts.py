"""기본 차트 함수: bar / stack / line / bar_line / hbar
모두 path(확장자 없어도 됨)에 PNG 저장 후 경로를 돌려준다.
size 는 style.SIZE["A"~"F"] 중 하나.
"""
import numpy as np
from matplotlib.ticker import FuncFormatter, MaxNLocator
from . import style as S


def bar(path, x, series, unit=None, size=S.SIZE["B"], labels=True, dec="auto",
        highlight=None, forecast_from=None, colors=None, yticks=None):
    """series: {이름: [값...]}. 1계열이면 범례 없음.
    highlight: 코랄로 강조할 x 라벨 목록. forecast_from: 전망 시작 인덱스(막대를 연하게)."""
    fig, ax = S.base(size, unit)
    n = len(series); idx = np.arange(len(x)); colors = colors or S.SERIES
    w = .5 if n == 1 else .7 / n
    for k, (name, vals) in enumerate(series.items()):
        cs = []
        for i, lab in enumerate(x):
            c = colors[k]
            if forecast_from is not None and i >= forecast_from:
                c = S.SLATE if c == S.INK else S.MIST
            if highlight and lab in highlight:
                c = S.CORAL
            cs.append(c)
        pos = idx + (k - (n - 1) / 2) * w
        ax.bar(pos, vals, w * .9, color=cs, label=name)
        if labels:
            for p, v in zip(pos, vals):
                if v is None or np.isnan(v):
                    continue
                ax.text(p, v, S.fmt(v, dec), ha="center", va="bottom" if v >= 0 else "top",
                        fontsize=5.8 if n == 1 else 5.2, color=S.TEXT)
    ax.set_xticks(idx, x); ax.margins(y=.15); S.fit_xticks(fig, ax, x)
    if yticks is not None:
        ax.set_yticks(yticks); ax.set_ylim(yticks[0], yticks[-1])
    if n > 1:
        S.legend(ax)
    return S.save(fig, path)


def stack(path, x, series, unit=None, size=S.SIZE["B"], totals=False, dec="auto",
          colors=None, seg_labels=True):
    """누적 막대. seg_labels: True(전 구간) / False / 라벨 달 계열 이름 리스트"""
    fig, ax = S.base(size, unit); idx = np.arange(len(x)); bottom = np.zeros(len(x))
    colors = colors or [S.INK, S.SLATE, S.MIST, S.CORAL]
    for k, (name, vals) in enumerate(series.items()):
        v = np.array(vals, float)
        ax.bar(idx, v, .55, bottom=bottom, color=colors[k], label=name)
        if seg_labels is True or (isinstance(seg_labels, (list, tuple)) and name in seg_labels):
            for i in range(len(x)):
                if v[i] > 0:
                    ax.text(idx[i], bottom[i] + v[i] / 2, S.fmt(v[i], dec), ha="center", va="center",
                            fontsize=5.5, color="white" if colors[k] in (S.INK, S.SLATE, S.CORAL) else S.TEXT)
        bottom += v
    if totals:
        for i, t in enumerate(bottom):
            ax.text(idx[i], t, S.fmt(t, dec), ha="center", va="bottom", fontsize=5.8, color=S.TEXT)
    ax.set_xticks(idx, x); ax.margins(y=.15); S.fit_xticks(fig, ax, x); S.legend(ax)
    return S.save(fig, path)


def line(path, x, series, unit=None, size=S.SIZE["B"], label_last=True, dec="auto",
         colors=None, ylim=None):
    """선. 강조 계열(첫 번째)은 INK, 두 번째는 CORAL. 마지막 값만 라벨."""
    fig, ax = S.base(size, unit, right_axis=label_last)
    colors = colors or [S.INK, S.CORAL, S.SLATE, S.MIST]
    n = len(x)
    for k, (name, vals) in enumerate(series.items()):
        y = np.array([np.nan if v is None else v for v in vals], float)
        ax.plot(range(n), y, color=colors[k], lw=1.1, label=name)
        if label_last:
            j = max(i for i in range(n) if not np.isnan(y[i]))
            ax.annotate(S.fmt(y[j], dec), (j, y[j]), xytext=(4, 0), textcoords="offset points",
                        fontsize=5.8, color=colors[k], va="center", annotation_clip=False)
    ax.set_xticks(range(n), x); ax.set_xlim(-.3, n - .7); S.fit_xticks(fig, ax, x)
    if ylim:
        ax.set_ylim(*ylim)
    if len(series) > 1:
        S.legend(ax)
    return S.save(fig, path)


def bar_line(path, x, bars, line_vals, bar_name, line_name, unit=None, unit_right=None,
             size=S.SIZE["B"], dec="auto", dec_line=0, pct=True, forecast_from=None, line_labels="last"):
    """막대(좌축) + 코랄 선(우축). line_labels: 'last'(기본) / 'all' / None"""
    fig, ax = S.base(size, unit, unit_right, right_axis=True); idx = np.arange(len(x))
    cs = [S.INK if forecast_from is None or i < forecast_from else S.SLATE for i in range(len(x))]
    b = ax.bar(idx, bars, .5, color=cs, label=bar_name)
    for i, v in enumerate(bars):
        ax.text(i, v, S.fmt(v, dec), ha="center", va="bottom", fontsize=5.8, color=S.TEXT)
    ax2 = ax.twinx()
    ax2.spines[["top", "left", "bottom"]].set_visible(False)
    ax2.spines["right"].set_color(S.AXIS); ax2.spines["right"].set_linewidth(.5)
    ax2.tick_params(labelcolor=S.TEXT)
    ax2.yaxis.set_major_locator(MaxNLocator(5, integer=True))
    ax2.yaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0f}%" if pct else f"{v:,.0f}"))
    yl = [np.nan if v is None else v for v in line_vals]
    l, = ax2.plot(idx, yl, color=S.CORAL, lw=1.1, marker="o", ms=2.2, label=line_name)
    pts = [(i, v) for i, v in enumerate(line_vals) if v is not None]
    if line_labels == "last":
        pts = pts[-1:]
    if line_labels:
        last = line_labels == "last"
        for i, v in pts:
            ax2.annotate(f"{v:.{dec_line}f}{'%' if pct else ''}", (i, v),
                         xytext=(5, 0) if last else (0, 4), textcoords="offset points",
                         ha="left" if last else "center", va="center" if last else "bottom",
                         fontsize=5.6, color=S.CORAL, annotation_clip=False)
    ax.set_xticks(idx, x); ax.margins(y=.18); ax2.margins(y=.25); S.fit_xticks(fig, ax, x)
    S.legend(ax, handles=[b, l])
    return S.save(fig, path)


def hbar(path, labels, values, unit=None, size=S.SIZE["B"], dec="auto", highlight=None, suffix=""):
    fig, ax = S.base(size, unit)
    ax.spines["bottom"].set_visible(False); ax.tick_params(axis="x", bottom=False, labelbottom=False)
    y = np.arange(len(labels))[::-1]
    cs = [S.CORAL if highlight and l in highlight else S.INK for l in labels]
    ax.barh(y, values, .5, color=cs)
    for yy, v in zip(y, values):
        ax.text(v, yy, " " + S.fmt(v, dec) + suffix, va="center", fontsize=5.8, color=S.TEXT)
    ax.set_yticks(y, labels); ax.margins(x=.15)
    # 긴 라벨이 잘리지 않도록 왼쪽 여백을 라벨 폭에 맞춰 넓힌다
    fig.canvas.draw(); W = fig.get_figwidth() * fig.dpi
    need = (max(t.get_window_extent().width for t in ax.get_yticklabels()) + 0.08 * fig.dpi) / W
    if need > fig.subplotpars.left:
        fig.subplots_adjust(left=min(need, .6))
    return S.save(fig, path)
