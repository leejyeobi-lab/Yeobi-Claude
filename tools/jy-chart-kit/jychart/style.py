"""종엽 개인 차트 양식 (잉크 & 코랄, 국내 리서치센터 엑셀 차트 결)

규칙 요약은 AGENTS.md 참고. 이 파일은 차트 '플롯 영역' PNG를 만든다.
제목·연회색 선·자료 줄은 슬라이드에서 직접 맞추는 것이 기본이고,
필요하면 frame.py 의 framed() 로 그림에 함께 넣을 수 있다.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np
from matplotlib.ticker import FuncFormatter, MaxNLocator

# ---------- 색 ----------
INK, CORAL, SLATE, MIST = "#1B2A41", "#E4572E", "#7D8FA6", "#C9D3DF"
TEXT = "#333333"      # 축 숫자·단위·범례·값 라벨
AXIS = "#808080"      # 축선·눈금 (엑셀 기본 회색)
SERIES = [INK, SLATE, MIST, CORAL]

# ---------- 글꼴 (있는 것 중 첫 번째) ----------
_KR = ["Noto Sans CJK KR", "Noto Sans KR", "Pretendard", "Malgun Gothic", "맑은 고딕",
       "Apple SD Gothic Neo", "NanumGothic"]
_have = {f.name for f in font_manager.fontManager.ttflist}
FONT = next((f for f in _KR if f in _have), "DejaVu Sans")

plt.rcParams.update({
    "font.family": FONT, "axes.unicode_minus": False,
    "font.size": 7, "axes.edgecolor": AXIS, "axes.linewidth": .5,
    "xtick.color": AXIS, "ytick.color": AXIS, "xtick.labelcolor": TEXT, "ytick.labelcolor": TEXT,
    "xtick.labelsize": 6.8, "ytick.labelsize": 6.8,
    "xtick.major.size": 2, "ytick.major.size": 2, "xtick.major.width": .5, "ytick.major.width": .5,
    "xtick.direction": "out", "ytick.direction": "out",
    "legend.frameon": False, "legend.fontsize": 6.8, "legend.labelcolor": TEXT,
})

# ---------- 덱 고정 규격 (인치) ----------
SIZE = {"A": (3.30, 1.65),  # 3분할
        "B": (4.10, 1.85),  # 2분할 기본
        "C": (4.10, 2.50),  # 2분할 높은
        "D": (3.85, 1.50),  # 2×2 그리드
        "E": (6.40, 2.50),  # 중앙 단독
        "F": (8.60, 2.30)}  # 전폭
DPI = 400
# 플롯 영역 고정 여백(인치): 같은 규격 차트끼리 가로축 높이·플롯 크기가 항상 같게
MARGIN = dict(left=.60, right=.42, bottom=.28, top=.34)


def base(size, unit=None, unit_right=None, right_axis=False):
    fig, ax = plt.subplots(figsize=size, dpi=DPI)
    W, H = size
    R = MARGIN["right"] if (right_axis or unit_right) else .15
    fig.subplots_adjust(left=MARGIN["left"] / W, right=1 - R / W,
                        bottom=MARGIN["bottom"] / H, top=1 - MARGIN["top"] / H)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.yaxis.grid(False)                       # 격자선 없음
    ax.yaxis.set_major_formatter(FuncFormatter(
        lambda v, p: f"{v:,.0f}" if abs(v) >= 100 or v == int(v) else f"{v:,.1f}"))
    # 단위: 좌축 숫자 바로 위(오른쪽 끝 맞춤), 우축 단위는 우축 숫자 위
    if unit:
        ax.annotate(unit, (0, 1), xycoords="axes fraction", xytext=(-3, 6), textcoords="offset points",
                    ha="right", va="bottom", fontsize=6.5, color=TEXT, annotation_clip=False)
    if unit_right:
        ax.annotate(unit_right, (1, 1), xycoords="axes fraction", xytext=(3, 6), textcoords="offset points",
                    ha="left", va="bottom", fontsize=6.5, color=TEXT, annotation_clip=False)
    return fig, ax


def fmt(v, dec):
    """dec='auto': 정수에 가까우면 정수, 아니면 소수 1자리 (100 이상은 정수)"""
    if dec == "auto":
        if abs(v) >= 100 or abs(v - round(v)) < .06:
            return f"{round(v):,.0f}"
        return f"{v:,.1f}"
    return f"{v:,.{dec}f}"


def legend(ax, handles=None, ncol=4):
    """범례: 플롯 위 가운데, 작은 네모"""
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(.5, 1.0), ncol=ncol,
              columnspacing=1.2, handlelength=.8, handleheight=.8, handletextpad=.4, borderaxespad=.2)


def fit_xticks(fig, ax, labels):
    """카테고리 라벨이 길면 글자를 줄이고(최소 4.8pt), 그래도 넘치면 건너뛰어 표시"""
    w_in = ax.get_position().width * fig.get_size_inches()[0]
    need = sum(len(str(l)) for l in labels) * 0.62 * 6.8 / 72 + len(labels) * 0.06
    if need > w_in:
        fs = 6.8 * w_in / need
        if fs >= 4.8:
            for t in ax.get_xticklabels():
                t.set_fontsize(fs)
        else:
            step = int(np.ceil(4.8 / fs)) if fs > 0 else 2
            for k, t in enumerate(ax.get_xticklabels()):
                t.set_fontsize(6.2)
                t.set_visible(k % step == (len(labels) - 1) % step)


def save(fig, path):
    out = path if path.endswith(".png") else path + ".png"
    fig.savefig(out, dpi=DPI, facecolor="white")
    plt.close(fig)
    return out
