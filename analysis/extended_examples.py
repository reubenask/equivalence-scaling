"""Reproduce the half-SD example and the UCI smartphone activity sensitivity check.

Run from the repository root. Pass the original UCI download using --uci-zip
to include the empirical example. Only aggregate results are written.
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "diagnostic"))
from equivalence_scale_check import scale_check, summarise

MULTIPLIER = 0.20
# Check the inner archive so the same data can be supplied with either wrapper.
HAR_SHA256 = "2045e435c955214b38145fb5fa00776c72814f01b203fec405152dac7d5bfeb0"
LABELS = ["WALKING", "WALKING_UPSTAIRS", "WALKING_DOWNSTAIRS",
          "SITTING", "STANDING", "LAYING"]
FEATURE = "tBodyAccMag-mean()"


def half_sd():
    """An exact sample with unit sample variances and all correlations .5."""
    n = 175
    cov = (np.eye(4) + np.ones((4, 4))) / 2
    # Orthogonalize four centered columns. The seed changes the individual
    # scores, but the target covariance and the resulting margins are fixed.
    x = np.random.default_rng(108).normal(size=(n, 4))
    q, _ = np.linalg.qr(x - x.mean(axis=0))
    scores = q @ np.linalg.cholesky(cov).T * np.sqrt(n - 1)
    before = pd.DataFrame(scores, columns=["A", "B", "C", "E"])
    after = before.copy()
    after["E"] += 0.5
    out = []
    for shift, frame in [(0.0, before), (0.5, after)]:
        np.testing.assert_allclose(frame.mean(), [0, 0, 0, shift], atol=1e-12)
        np.testing.assert_allclose(frame.cov(), cov, atol=1e-12, rtol=0)
        # The counterfactual changes only E. Retain all four conditions.
        results = scale_check(frame, "A", "B", delta=MULTIPLIER)
        results = results.loc[results.k == 4].copy()
        results.insert(0, "shift_sd", shift)
        out.append(results)
    return pd.concat(out, ignore_index=True)


def activity_means(path):
    """Read the UCI HAR archive in memory. The unit of analysis is the person."""
    data = Path(path).read_bytes()
    with ZipFile(BytesIO(data)) as outer:
        if "UCI HAR Dataset.zip" in outer.namelist():
            data = outer.read("UCI HAR Dataset.zip")
    if sha256(data).hexdigest() != HAR_SHA256:
        raise ValueError("Unexpected UCI HAR archive. Check the source and version.")
    with ZipFile(BytesIO(data)) as z:
        def read(name):
            return z.read("UCI HAR Dataset/" + name)
        labels = read("activity_labels.txt").decode().splitlines()
        if labels != [f"{i} {name}" for i, name in enumerate(LABELS, 1)]:
            raise ValueError("Unexpected activity codes")
        features = read("features.txt").decode().splitlines()
        if features[200].split() != ["201", FEATURE]:
            raise ValueError("Feature 201 does not match the protocol")
        splits = []
        for part, expected in [("train", 7352), ("test", 2947)]:
            def column(prefix, index=0, dtype=int):
                raw = read(f"{part}/{prefix}_{part}.txt")
                return np.loadtxt(BytesIO(raw), usecols=index, dtype=dtype)
            frame = pd.DataFrame({"person": column("subject"),
                                  "activity": column("y"),
                                  "value": column("X", 200, float)})
            if len(frame) != expected or not np.isfinite(frame.to_numpy()).all():
                raise ValueError(f"Incomplete {part} data")
            splits.append(frame)
    if set(splits[0].person) & set(splits[1].person):
        raise ValueError("The two partitions share participants")
    windows = pd.concat(splits, ignore_index=True)
    means = windows.groupby(["person", "activity"]).value.mean().unstack()
    if (means.shape != (30, 6) or list(means.columns) != list(range(1, 7))
            or means.isna().any().any()):
        raise ValueError("The complete 30 by 6 design was not recovered")
    means.columns = LABELS
    return means


def activity_check(path):
    """Use sitting as reference. Include every subset of the four other activities."""
    means = activity_means(path)
    out = scale_check(means, "SITTING", "STANDING", delta=MULTIPLIER)
    out.insert(0, "n", len(means))
    out.insert(1, "mean_difference", (means.STANDING - means.SITTING).mean())
    return out


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--uci-zip", type=Path, help="UCI download or inner ZIP")
    parser.add_argument("--out", type=Path, default=ROOT / "outputs")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    moderate = half_sd()
    moderate.to_csv(args.out / "half_sd.csv", index=False, float_format="%.10f")
    print(moderate[moderate.scale == "stacked"].to_string(index=False))
    if args.uci_zip:
        results = activity_check(args.uci_zip)
        results.to_csv(args.out / "activity_subsets.csv", index=False,
                       float_format="%.10f")
        print(results.groupby("scale").equivalent.agg(["sum", "size"]))
        print(summarise(results))
    else:
        print("UCI check skipped. Supply --uci-zip to reproduce both examples.")


if __name__ == "__main__":
    main()
