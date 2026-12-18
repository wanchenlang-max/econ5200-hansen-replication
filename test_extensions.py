"""Section 3 software check. Simulated records only. Nothing is saved to output/."""
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import pandas as pd
from robustness import exercises, ticks
from figures import draw


def synthetic():
    rng = np.random.default_rng(5200)
    # Every score cell has a known count, with an artificial negative step.
    x = np.repeat(np.arange(15, 196), 360)
    d = pd.DataFrame({"bac1": (x/1000).astype(np.float32), "low_score": x,
                      "male": rng.integers(0, 2, len(x)), "white": rng.integers(0, 2, len(x)),
                      "acc": rng.integers(0, 2, len(x)), "aged": rng.integers(21, 60, len(x)),
                      "year": rng.integers(1999, 2008, len(x)),
                      "recidivism": rng.binomial(1, .65 - .4*(x>=80))})
    assert np.array_equal(ticks(d, "bac1"), x)
    assert np.array_equal(ticks(d, "low_score"), x)
    return d


def check():
    s = {"running": "bac1", "controls": ["male", "aged"]}
    t = exercises(synthetic(), s)
    assert [len(v) for v in t.values()] == [2, 6, 2, 2, 4, 9]
    ref = t["margins"].iloc[0]
    assert -51 < ref.estimate < -29
    assert ref.n_left == 19*360 and ref.n_right == 20*360
    gap = t["donut"].iloc[0]
    assert ref.n_left + ref.n_right - gap.n_left - gap.n_right == 3*360
    assert t["balance"].unit.tolist() == ["pp", "pp", "years", "pp"]
    for table in t.values():
        assert np.allclose((table.hi - table.lo), 2 * 1.95996398454 * table.se)
        if "p_holm" in table:
            assert (table.p_holm >= table.p).all()
    with TemporaryDirectory() as folder:
        out = Path(folder)
        draw(t, out)
        assert len(list(out.glob("*.png"))) == 3
    print("PASS: simulated data only. Score units, direction, windows, hole, CIs, Holm and figures.")


if __name__ == "__main__":
    check()
