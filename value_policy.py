"""Compare queue objectives with fixed scores and independent synthetic streams."""

import json
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd

from evaluate import queue
from network import NETWORK, base_frame, enrich, score
from simulator import add_frauds, generate_dataset


def utility(captured, false_alarms, reviews, recovery=0.5, penalty=10):
    return recovery * captured - 5 * reviews - penalty * false_alarms


def select(test, policy, capacity=20):
    """Rank on information available at decision time. Keep the model score intact."""
    inputs = test[["day", "TRANSACTION_ID", "amount", "score"]].copy()
    p = inputs.score
    if policy == "value":
        inputs["score"] = utility(p * inputs.amount, 1 - p, 1)
    elif policy == "amount":
        inputs["score"] = inputs.amount
    elif policy != "score":
        raise ValueError(f"Unknown policy: {policy}")
    return queue(inputs, capacity).TRANSACTION_ID


def stream(seed):
    with redirect_stdout(StringIO()):
        data = add_frauds(*generate_dataset(1000, 5000, 60, seed=seed), seed=seed)
    frame = enrich(base_frame(data), 7)
    observations = []
    for start in (30, 40, 50):
        test = score(frame, start, start + 10, 7, NETWORK)
        fraud_total = test.loc[test.fraud == 1, "amount"].sum()
        for policy in ("score", "amount", "value"):
            ids = select(test, policy)
            reviewed = test[test.TRANSACTION_ID.isin(ids)]
            if len(reviewed) != 200 or not reviewed.groupby("day").size().eq(20).all():
                raise ValueError("Unexpected daily review count")
            hits = reviewed.fraud.sum()
            captured = reviewed.loc[reviewed.fraud == 1, "amount"].sum()
            observations.append(
                {
                    "seed": seed,
                    "first_day": start + 1,
                    "policy": policy,
                    "hits": hits,
                    "false_alarms": len(reviewed) - hits,
                    "captured": captured,
                    "fraud_total": fraud_total,
                    "reviews": len(reviewed),
                }
            )
    return observations


def compare(folds):
    grouped = folds.groupby(["policy", "seed"]).sum(numeric_only=True)
    grouped["share"] = grouped.captured / grouped.fraud_total
    grouped["utility"] = utility(
        grouped.captured, grouped.false_alarms, grouped.reviews
    )
    print(
        grouped.groupby("policy")[["hits", "false_alarms", "share", "utility"]].mean()
    )
    base, proposed = grouped.loc["score"], grouped.loc["value"]
    delta = (proposed.utility - base.utility).to_numpy()
    boot = np.random.default_rng(42).choice(delta, (10000, len(delta)), replace=True)
    print(
        "Paired gains",
        delta,
        "mean",
        delta.mean(),
        "95% interval",
        np.quantile(boot.mean(axis=1), [0.025, 0.975]),
    )
    rows = []
    for recovery in (0.1, 0.5, 0.9):
        for penalty in (0, 10, 50):
            gains = utility(
                proposed.captured - base.captured,
                proposed.false_alarms - base.false_alarms,
                proposed.reviews - base.reviews,
                recovery,
                penalty,
            )
            rows.append(
                {
                    "recovery": recovery,
                    "penalty": penalty,
                    "mean_gain": gains.mean(),
                    "wins": (gains > 0).sum(),
                }
            )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=3) as pool:
        folds = pd.DataFrame(
            [row for part in pool.map(stream, range(21, 31)) for row in part]
        )
    Path("results").mkdir(exist_ok=True)
    folds.to_csv("results/value_folds.csv", index=False, float_format="%.2f")
    Path("docs").mkdir(exist_ok=True)
    totals = folds.groupby(["seed", "policy"], as_index=False)[
        ["hits", "false_alarms", "captured", "fraud_total", "reviews"]
    ].sum()
    data = totals.to_dict(orient="records")
    Path("docs/value-data.js").write_text(
        "const streams = " + json.dumps(data, allow_nan=False, indent=2) + ";\n"
    )
    sensitivity = compare(folds)
    print(sensitivity)
    sensitivity.to_csv(
        "results/value_sensitivity.csv", index=False, float_format="%.4f"
    )
