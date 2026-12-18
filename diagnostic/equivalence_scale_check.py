"""equivalence_scale_check.py: does a paired equivalence decision depend on the other conditions?

Input: a wide CSV, one row per participant (first column an id), one column per condition.
For the focal pair (a, b), the script re-runs the TOST interval check on six scales and for every
subset of the other conditions (or, with --leave-one-out, for the full set, each single removal and
the pair alone, which keeps the run short when there are many conditions). A decision that changes across rows depends on conditions outside the pair.
The shorter search can show that a decision depends on other conditions but cannot show that it does not:
a reversal may appear only when two or more conditions are removed together (inputs/example_reversal_subset.csv).

Scales (margin = delta x scale; the paired 90% t interval of b - a is compared with +/- margin):
  stacked    RMS of participant-centred values over n*k cells        -> depends on other means and k
  residual   sqrt(MS_error) of the additive participant+condition fit -> depends on other variances
  reference  SD of condition a's original values                     -> focal pair only
  d_z        SD of the differences b - a                              -> focal pair only
  d_av       mean of SD(a) and SD(b)                                  -> focal pair only
  raw        a fixed raw tolerance (--raw), if given                  -> no estimation

Limit: with an estimated scale the check is a numerical sensitivity diagnostic, not a calibrated
population equivalence test (Mara & Cribbie, 2012; Shieh, 2026).
"""
from __future__ import annotations
from itertools import combinations
import argparse
import numpy as np
import pandas as pd
from scipy import stats

POOLED = ("stacked", "residual")
FOCAL = ("reference", "d_z", "d_av")


def stacked(w: pd.DataFrame) -> float:
    c = w.to_numpy(float); c = c - c.mean(axis=1, keepdims=True)
    return float(np.sqrt((c ** 2).sum() / c.size))


def residual(w: pd.DataFrame) -> float:
    n, k = w.shape
    c = w.to_numpy(float); c = c - c.mean(axis=1, keepdims=True); r = c - c.mean(axis=0)
    return float(np.sqrt((r ** 2).sum() / ((n - 1) * (k - 1))))


def focal(w: pd.DataFrame, a: str, b: str) -> dict:
    sa, sb = w[a].std(ddof=1), w[b].std(ddof=1)
    return {"reference": float(sa), "d_z": float((w[b] - w[a]).std(ddof=1)), "d_av": float((sa + sb) / 2)}


def paired_interval(w: pd.DataFrame, a: str, b: str, level: float = 0.90):
    d = (w[b] - w[a]).to_numpy(float); n = len(d)
    m, se = d.mean(), d.std(ddof=1) / np.sqrt(n)
    t = stats.t.ppf(1 - (1 - level) / 2, n - 1)
    return m, m - t * se, m + t * se


def subsets(others: list, leave_one_out: bool = False):
    """All subsets of the other conditions (largest first), or only all / all-but-one / none."""
    if leave_one_out:
        yield tuple(others)
        for o in others:
            yield tuple(x for x in others if x != o)
        if len(others) > 1:
            yield ()
        return
    for r in range(len(others), -1, -1):
        yield from combinations(others, r)


def scale_check(w: pd.DataFrame, a: str, b: str, delta: float = 0.2, raw: float | None = None,
                leave_one_out: bool = False) -> pd.DataFrame:
    m, lo, hi = paired_interval(w, a, b)
    others = [c for c in w.columns if c not in (a, b)]
    rows = []
    for keep in subsets(others, leave_one_out):
        if True:
            sub = w[[a, b, *keep]]
            scales = {}
            if sub.shape[1] >= 2:
                scales["stacked"] = stacked(sub)
                scales["residual"] = residual(sub)
            scales.update(focal(sub, a, b))
            for name, s in scales.items():
                margin = delta * s
                rows.append(dict(conditions="+".join(sub.columns), k=sub.shape[1], scale=name, s=s,
                                 raw_margin=margin, lo90=lo, hi90=hi, equivalent=bool(lo > -margin and hi < margin)))
            if raw is not None:
                rows.append(dict(conditions="+".join(sub.columns), k=sub.shape[1], scale="raw", s=np.nan,
                                 raw_margin=raw, lo90=lo, hi90=hi, equivalent=bool(lo > -raw and hi < raw)))
    return pd.DataFrame(rows)


def summarise(res: pd.DataFrame) -> pd.DataFrame:
    """One row per scale: does its decision change across subsets of the other conditions?"""
    g = res.groupby("scale").equivalent
    return pd.DataFrame({"decisions_seen": g.apply(lambda x: sorted(set(x))), "depends_on_other_conditions": g.nunique() > 1})


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv"); p.add_argument("a"); p.add_argument("b")
    p.add_argument("--delta", type=float, default=0.2)
    p.add_argument("--raw", type=float, default=None, help="fixed raw tolerance, if one is pre-specified")
    p.add_argument("--leave-one-out", action="store_true", help="remove one other condition at a time (faster; can miss reversals)")
    p.add_argument("--summary-only", action="store_true", help="print only the summary by scale")
    args = p.parse_args()
    w = pd.read_csv(args.csv, index_col=0)
    res = scale_check(w, args.a, args.b, args.delta, args.raw, args.leave_one_out)
    if not args.summary_only:
        print(res.round(4).to_string(index=False))
    m, lo, hi = paired_interval(w, args.a, args.b)
    print(f"Pair {args.b} - {args.a}: mean {m:.4f}, 90% CI [{lo:.4f}, {hi:.4f}]; {res.conditions.nunique()} condition sets checked")
    print(summarise(res).to_string())
    if args.leave_one_out:
        print("Note: --leave-one-out checks a few subsets only. A scale not flagged here may still depend on the "
              "other conditions; run without --leave-one-out to check every subset.")
