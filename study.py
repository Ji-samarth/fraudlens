"""Reproduce PROTOCOL.md. No holdout data enters hyperparameter selection."""

from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score

from evaluate import queue
from network import MODELS, base_frame, enrich, score
from simulator import add_frauds, generate_dataset

DIR = Path("results")


def measure(test):
    reviewed = queue(test, 20)
    assert len(reviewed) == 200 and reviewed.groupby("day").size().eq(20).all()
    hits = reviewed.fraud.sum()
    exposure = reviewed.loc[reviewed.fraud == 1, "amount"].sum()
    out = {
        "transactions": len(test),
        "positives": test.fraud.sum(),
        "hits": hits,
        "ap": average_precision_score(test.fraud, test.score),
        "exposure": exposure,
        "utility": 0.5 * exposure - 5 * len(reviewed) - 10 * (len(reviewed) - hits),
    }
    for i in (1, 2, 3):
        out[f"positive_{i}"] = (test.scenario == i).sum()
        out[f"hit_{i}"] = (reviewed.scenario == i).sum()
    return out


def experiment(seed):
    rows = []
    with redirect_stdout(StringIO()):
        people, devices, purchases = generate_dataset(1000, 5000, 60, seed=seed)
        for case in ("standard", "no_multiplier", "terminal_surge"):
            tx = add_frauds(
                people,
                devices,
                purchases.copy(),
                seed=seed,
                multiplier=1 if case == "no_multiplier" else 5,
                surge=case == "terminal_surge",
            )
            base = base_frame(tx)
            for lag in [7, 0] if case == "standard" else [7]:
                frame = enrich(base, lag)
                for start in (30, 40, 50):
                    for model, cols in MODELS.items():
                        test = score(frame, start, start + 10, lag, cols)
                        rows.append(
                            dict(
                                seed=seed,
                                case=case,
                                lag=lag,
                                start=start + 1,
                                model=model,
                                **measure(test),
                            )
                        )
    return rows


def summarize(df):
    rolled = (
        df.groupby(["case", "lag", "model", "seed"])
        .agg(
            hits=("hits", "sum"),
            ap=("ap", "mean"),
            utility=("utility", "sum"),
            positives=("positives", "sum"),
        )
        .reset_index()
    )
    rolled["precision"] = rolled.hits / 600
    rolled["recall"] = rolled.hits / rolled.positives
    groups = rolled.groupby(["case", "lag", "model"])
    means = groups[["hits", "precision", "recall", "ap", "utility"]].mean()
    means["hits_sd"] = groups.hits.std()
    totals = df.groupby(["case", "lag", "model"]).sum(numeric_only=True)
    for i in (1, 2, 3):
        means[f"recall_{i}"] = totals[f"hit_{i}"] / totals[f"positive_{i}"]
    paired = rolled.query("case == 'standard' and lag == 7").pivot(
        index="seed", columns="model", values="hits"
    )
    delta = (paired.Network - paired.History).to_numpy()
    samples = np.random.default_rng(42).choice(delta, (10000, len(delta)), replace=True)
    interval = np.quantile(samples.mean(axis=1), [0.025, 0.975])
    print(
        "Paired gains:", delta, "mean", delta.mean(), "95% bootstrap interval", interval
    )
    return means


if __name__ == "__main__":
    DIR.mkdir(exist_ok=True)
    with ProcessPoolExecutor(max_workers=3) as workers:
        rows = []
        for seed, part in enumerate(workers.map(experiment, range(1, 11)), 1):
            rows.extend(part)
            print("Finished seed", seed, flush=True)
    results = pd.DataFrame(rows)
    results.to_csv(DIR / "folds.csv", index=False, float_format="%.8f")
    summary = summarize(results)
    summary.to_csv(DIR / "summary.csv", float_format="%.6f")
    print(summary.to_string())
