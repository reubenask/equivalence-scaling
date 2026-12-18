"""Tests: run  python3 -m pytest test_equivalence_scale_check.py  (or  python3 test_equivalence_scale_check.py)."""
from math import sqrt, isclose
from pathlib import Path
import numpy as np, pandas as pd
from equivalence_scale_check import stacked, residual, focal, paired_interval, scale_check, summarise

INPUTS = Path(__file__).parent / "inputs"
D = np.array([1.0, -1.0] * 25 + [0.0])
U = np.array([1.0, 1.0, -1.0, -1.0] * 12 + [0.0, 0.0, 0.0]) * sqrt(50 / 48)


def table(L=0.0, h=0.0):
    return pd.DataFrame({"A": D / 2, "B": -D / 2, "C": 0.0, "E": L + h * U})


def test_paired_interval_is_fixed():
    for L, h in [(0, 0), (4, 0), (0, 4)]:
        m, lo, hi = paired_interval(table(L, h), "A", "B")
        assert isclose(m, 0, abs_tol=1e-12) and round(hi, 5) == 0.23467


def test_closed_forms():
    for L in (0, 2, 4):
        for h in (0, 2, 4):
            w = table(L, h)
            assert isclose(stacked(w) ** 2, 25 / 204 + 3 * L * L / 16 + 37.5 * h * h / 204)
            assert isclose(residual(w) ** 2, 1 / 6 + h * h / 4)


def test_table1_margins():
    exp = {(0, 0): (.0700, .0816), (4, 0): (.3534, .0816), (0, 4): (.3501, .4082)}
    for (L, h), (s, r) in exp.items():
        w = table(L, h)
        assert round(.2 * stacked(w), 4) == s and round(.2 * residual(w), 4) == r
    assert round(.2 * stacked(table()[["A", "B", "C"]]), 4) == .0808 and round(.2 * residual(table()[["A", "B", "C"]]), 4) == .1000
    assert round(.2 * stacked(table()[["A", "B"]]), 4) == .0990 and round(.2 * residual(table()[["A", "B"]]), 4) == .1414


def test_focal_scales_do_not_move():
    base = focal(table(), "A", "B")
    for L, h in [(4, 0), (0, 4), (6, 6)]:
        f = focal(table(L, h), "A", "B")
        assert all(isclose(f[k], base[k]) for k in base)


def test_diagnostic_flags_the_right_scales():
    s1 = summarise(scale_check(table(4, 0), "A", "B", raw=0.30)).depends_on_other_conditions
    assert s1["stacked"] and not s1["residual"] and not s1[["reference", "d_z", "d_av", "raw"]].any()
    s2 = summarise(scale_check(table(0, 4), "A", "B", raw=0.30)).depends_on_other_conditions
    assert s2["stacked"] and s2["residual"] and not s2[["reference", "d_z", "d_av", "raw"]].any()


def test_nonzero_example():
    a, b = pd.Series(2 * D + .30), pd.Series(U)
    diff = a - b
    assert isclose(diff.mean() / b.std(ddof=1), .30)
    assert isclose(diff.mean() / diff.std(ddof=1), .30 / sqrt(5))
    assert isclose(diff.mean() / ((a.std(ddof=1) + b.std(ddof=1)) / 2), .20)


def test_leave_one_out_flags_same_scales():
    """On the three tutorial examples the short search flags the same scales as the full one."""
    for f in ("example_mean_shift_L4.csv", "example_variance_h4.csv", "example_baseline.csv"):
        w = pd.read_csv(INPUTS / f, index_col=0)
        full = summarise(scale_check(w, "A", "B", raw=0.30)).depends_on_other_conditions
        loo = summarise(scale_check(w, "A", "B", raw=0.30, leave_one_out=True)).depends_on_other_conditions
        assert full.equals(loo), f


def test_leave_one_out_can_miss_a_reversal():
    """Four extra conditions fixed at +1.65, -1.65, 0 and 0. Only removing the two zero
    columns together widens the stacked margin enough (0.2436 > 0.2347), so the full
    search flags the stacked scale and the leave-one-out search does not."""
    w = pd.read_csv(INPUTS / "example_reversal_subset.csv", index_col=0)
    full = scale_check(w, "A", "B", raw=0.30)
    loo = scale_check(w, "A", "B", raw=0.30, leave_one_out=True)
    assert full.conditions.nunique() == 16 and loo.conditions.nunique() == 6
    assert summarise(full).depends_on_other_conditions["stacked"]
    assert not summarise(loo).depends_on_other_conditions["stacked"]
    st = full[full.scale == "stacked"]
    assert st.equivalent.sum() == 1


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("passed:", name)
