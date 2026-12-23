"""Build the static dashboard from held-out scores without serializing estimators."""

import csv
import json
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_curve

from evaluate import FEATURES, fixed_logistic, logistic, queue
from network import MODELS, base_frame, enrich, score
from simulator import add_frauds, generate_dataset


def snapshot(test):
    precision, recall, _ = precision_recall_curve(test.fraud, test.score)
    # Keep evenly spaced recall locations, including both endpoints.
    ix = np.unique(
        np.r_[0, np.searchsorted(-recall, -np.linspace(0, 1, 301)), len(recall) - 1]
    )
    curve = np.column_stack([recall[ix], precision[ix]]).round(5).tolist()
    fields = [
        "TRANSACTION_ID",
        "amount",
        "day",
        "fraud",
        "scenario",
        "score",
        "prior_mean",
    ]
    ranked = queue(test, 100)[fields].copy()
    ranked["rank"] = ranked.groupby("day").cumcount() + 1
    ranked["day"] += 1
    ranked["score"] = ranked.score.round(8)
    ranked["prior_mean"] = ranked.prior_mean.round(5)
    return {
        "scenarios": [int((test.scenario == i).sum()) for i in (1, 2, 3)],
        "ap": round(average_precision_score(test.fraud, test.score), 4),
        "curve": curve,
        "daily": test.groupby("day").fraud.sum().tolist(),
        "rows": json.loads(ranked.to_json(orient="records")),
    }


def export(base, lag):
    frame = enrich(base, lag)
    result = {}
    for name, cols in MODELS.items():
        result[name] = snapshot(score(frame, 40, 60, lag, cols))
    train = frame[frame.day < 40 - lag]
    test = frame[frame.day >= 40].copy()
    # Preserve the legacy regularization search on the immediate-label split.
    # Delayed mode uses the sklearn default regularization on days 1–33.
    model = logistic(base[base.day < 40]) if not lag else fixed_logistic(1.0)
    model.fit(train[FEATURES], train.fraud)
    test["score"] = model.predict_proba(test[FEATURES])[:, 1]
    result["Logistic"] = snapshot(test)
    return result


if __name__ == "__main__":
    frame = base_frame(add_frauds(*generate_dataset(1000, 5000, 60)))
    result = export(frame, 0)
    result["delayed"] = export(frame, 7)
    with Path("results/summary.csv").open() as source:
        result["study"] = list(csv.DictReader(source))
    Path("docs/data.js").write_text(
        "const models = "
        + json.dumps(result, allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
