"""Build the static dashboard from held-out scores without serializing estimators."""

import json
from pathlib import Path

import numpy as np
from sklearn.metrics import average_precision_score, precision_recall_curve

from evaluate import main, queue


def snapshot(test):
    precision, recall, _ = precision_recall_curve(test.fraud, test.score)
    # Keep evenly spaced recall locations, including both endpoints.
    ix = np.unique(
        np.r_[0, np.searchsorted(-recall, -np.linspace(0, 1, 301)), len(recall) - 1]
    )
    curve = np.column_stack([recall[ix], precision[ix]]).round(5).tolist()
    ranked = queue(test, 100).copy()
    ranked["rank"] = ranked.groupby("day").cumcount() + 1
    ranked["day"] += 1
    ranked["score"] = ranked.score.round(8)
    ranked["prior_mean"] = ranked.prior_mean.round(5)
    return {
        "ap": round(average_precision_score(test.fraud, test.score), 4),
        "curve": curve,
        "daily": test.groupby("day").fraud.sum().tolist(),
        "rows": json.loads(ranked.to_json(orient="records")),
    }


if __name__ == "__main__":
    results = {}
    main(lambda name, test: results.update({name: snapshot(test)}))
    Path("docs/data.js").write_text(
        "const models = "
        + json.dumps(results, allow_nan=False, separators=(",", ":"))
        + ";\n"
    )
