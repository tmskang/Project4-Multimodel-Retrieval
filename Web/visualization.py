"""P2-style Matplotlib chart. Keep gallery order independent of search ranking."""

from base64 import b64encode
from io import BytesIO

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure


def score_chart(scores, best):
    count = len(scores)
    width = max(7.0, min(22, count * 1.12))
    fig = Figure(figsize=(width, 2.26), dpi=150, facecolor="white")
    canvas = FigureCanvasAgg(fig)
    ax = fig.add_axes([0.047, 0.14, 0.948, 0.81])
    colors = ["#345ff3" if i == best else "#aec5ff" for i in range(count)]
    bars = ax.bar(range(count), scores, width=0.46, color=colors, zorder=3)
    ax.set_xlim(-0.5, count - 0.5)
    floor = min(0, float(scores.min()) - 0.1)
    ceiling = max(0.25, float(scores.max()) + 0.12)
    step = 0.2 if ceiling - floor <= 1.2 else 0.4
    ax.set_yticks(np.arange(np.ceil(floor / step), np.floor(ceiling / step) + 1) * step)
    ax.set_ylim(floor, ceiling)
    ax.grid(axis="y", color="#e0e7f2", linestyle=(0, (4, 3)), linewidth=0.8)
    ax.axhline(0, color="#e0e7f2", linewidth=0.9)
    ax.spines[:].set_visible(False)
    tick_step = max(1, (count + 29) // 30)
    ticks = range(0, count, tick_step)
    ax.set_xticks(ticks, [f"{i + 1:02d}" for i in ticks])
    ax.tick_params(axis="both", colors="#71809a", length=0, labelsize=10, pad=7)
    for i, bar in enumerate(bars):
        if i != best and count > 25:
            continue
        offset = 5 if scores[i] >= 0 else -5
        ax.annotate(
            f"{scores[i]:.3f}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
            xytext=(0, offset), textcoords="offset points", ha="center",
            va="bottom" if offset > 0 else "top", fontsize=10,
            fontweight="bold" if i == best else "normal",
            color="#2555ee" if i == best else "#52637d",
        )
    buffer = BytesIO()
    canvas.print_png(buffer)
    return "data:image/png;base64," + b64encode(buffer.getvalue()).decode("ascii")
