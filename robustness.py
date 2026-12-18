"""Section 3 extensions only. All cutoffs and bandwidths inside fit() are integer ticks."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
from rdrobust import rdrobust
from statsmodels.stats.multitest import multipletests

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output" / "section34"
SETTINGS = ROOT / "settings.json"
READINGS = {"bac1": 1000, "bac2": 1000, "low_score": 1}
PLACEBOS = {"male": "Male", "white": "White", "aged": "Age", "acc": "Accident"}


def settings():
    s = json.loads(SETTINGS.read_text(encoding="utf8"))
    if not (s.get("manual_section3_command", "").strip()
            and s.get("manual_section3_observation", "").strip()):
        return None
    if s["running"] not in READINGS:
        raise ValueError("Use the original file column name for your own running variable.")
    controls = s["controls"]
    if not isinstance(controls, list) or not set(controls) <= (set(PLACEBOS) | {"year"}):
        raise ValueError("Use a list of source covariates. See README for supported fields.")
    if len(set(controls)) != len(controls):
        raise ValueError("Duplicate controls in settings.json")
    return s


def ticks(data, name):
    # Use exact integer comparisons, including at the threshold and at donut edges.
    z = data[name].to_numpy(dtype=float) * READINGS[name]
    if not np.allclose(z, np.rint(z), rtol=0, atol=0.0001):
        raise ValueError("Score has support finer than 0.001. Inspect units.")
    return np.rint(z).astype(int)


def fit(df, score, controls, label, c=80, h=20, b=25, order=1, omit=None,
        outcome="recidivism", hole=False):
    # Fixed estimation and bias windows. No window may include another policy cutoff.
    if any(abs(c - t) <= max(h, b) for t in (80, 150) if t != c):
        raise ValueError("Window reaches another policy threshold.")
    x = score - c
    keep = np.abs(x) <= max(h, b)
    if hole:
        keep &= np.abs(x) > 1
    if omit is not None:
        keep &= df.year.to_numpy() != omit
    z = x[keep]
    d = df.loc[keep]
    in_h = np.abs(z) < h
    left, right = (z < 0) & in_h, (z >= 0) & in_h
    support = [len(np.unique(z[m])) for m in (left, right)]
    if min(support) < order + 3:
        raise ValueError(f"{label}: too few distinct scores on one side")
    cov = d[controls].to_numpy(dtype=float) if controls else None
    r = rdrobust(d[outcome].to_numpy(dtype=float), z.astype(float), c=0,
                 p=order, q=order+1, h=h, b=b, kernel="triangular",
                 covs=cov, masspoints="adjust", vce="hc1", level=95)
    # Use the same robust row for the estimate, uncertainty and test.
    scale = 1 if outcome == "aged" else 100
    lo, hi = r.ci.loc["Robust"].to_numpy() * scale
    theta = float(r.coef.loc["Robust"].iloc[0]) * scale
    se = float(r.se.loc["Robust"].iloc[0]) * scale
    p = float(r.pv.loc["Robust"].iloc[0])
    if not (np.isfinite([lo, hi, theta, se, p]).all() and lo <= theta <= hi and se > 0):
        raise ValueError(f"{label}: unusable RD inference")
    return dict(label=label, cutoff=c/1000, h=h/1000, b=b/1000, order=order,
                donut=hole, excluded_year=omit, outcome=outcome,
                estimate=theta, se=se, lo=lo, hi=hi, p=p,
                unit="years" if outcome == "aged" else "pp",
                n_left=int(left.sum()), n_right=int(right.sum()),
                distinct_left=support[0], distinct_right=support[1])


def adjust(rows):
    # Separate families: two pseudo-cutoffs and four covariate checks.
    ps = multipletests([row["p"] for row in rows], method="holm")[1]
    for row, value in zip(rows, ps):
        row["p_holm"] = value
    return rows


def exercises(df, s):
    x = ticks(df, s["running"])
    def rd(label, **kwargs):
        return fit(df, x, s["controls"], label, **kwargs)

    # 1. Fixed, nonoverlapping windows compare the two policy margins.
    margins = [rd("0.080"), rd("0.150", c=150)]
    # 2. Change window size and polynomial order as a factorial design.
    grid = []
    for order in (1, 2):
        for h, b in [(12, 15), (20, 25), (28, 35)]:
            name = ("Linear" if order == 1 else "Quadratic") + f"  h={h/1000:.3f}"
            if order == 1 and h == 20:
                grid.append(dict(margins[0], label=name))
            else:
                grid.append(rd(name, order=order, h=h, b=b))
    # 3. Drop all three closest score values, reusing the outer windows.
    donut = [rd(f"{c/1000:.3f} donut", c=c, hole=True) for c in (80, 150)]
    # 4. Falsification within policy regimes, not across a second boundary.
    fake = adjust([rd(f"Placebo {c/1000:.3f}", c=c, h=14, b=20) for c in (50, 110)])
    # 5. No controls here: a placebo variable must not predict itself.
    balance = adjust([fit(df, x, [], title, outcome=v) for v, title in PLACEBOS.items()])
    # 6. Each deletion is a sensitivity check. Samples overlap across deletions.
    years = sorted(df.year.astype(int).unique())
    yearly = [rd(f"Omit {year}", omit=int(year)) for year in years]
    tables = {"margins": margins, "grid": grid, "donut": donut, "placebo": fake,
              "balance": balance, "years": yearly}
    return {name: pd.DataFrame(rows) for name, rows in tables.items()}
