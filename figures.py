"""Uncertainty plots for Section 3. All estimates are percentage points."""
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
import numpy as np
import pandas as pd


def interval_plot(ax, tab, title):
    y = np.arange(len(tab))
    ax.axvline(0, color="#627789", lw=1.1, linestyle="--", zorder=0)
    ax.hlines(y, tab.lo, tab.hi, colors="#286587", lw=2)
    ax.scatter(tab.estimate, y, color="#154263", s=32, zorder=2)
    ax.set_yticks(y, tab.label, fontsize=10)
    ax.set_ylim(len(y)-0.45, -0.55)
    ax.set_title(title, fontsize=12, loc="left", color="#172e43", weight="bold", pad=10)
    ax.tick_params(length=0, pad=6)
    ax.grid(axis="x", color="#e5ebef", lw=.7)
    ax.set_axisbelow(True)
    ax.set_xlabel("Change in recidivism (percentage points)", labelpad=6)
    for spine in ax.spines.values():
        spine.set_visible(False)


def draw(t, out):
    for name, data, title in [
        ("windows", t["grid"], "Window width and polynomial order at 0.080"),
        ("years", t["years"], "One stop year omitted at a time"),
        ("cutoffs", pd.concat([t["margins"], t["donut"], t["placebo"]]),
         "Policy cutoffs, excluded readings and placebo cutoffs")]:
        fig = Figure(figsize=(7.0, 1.1 + len(data)*.40), layout="constrained")
        FigureCanvasAgg(fig)
        interval_plot(fig.subplots(), data, title)
        fig.savefig(out / f"{name}.png", dpi=210)
