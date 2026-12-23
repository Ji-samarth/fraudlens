"""Daily snapshots of a customer–terminal graph with delayed outcomes."""

import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier

from evaluate import FEATURES, features, history

CUSTOMER = FEATURES + ["customer_frauds", "customer_count"]
NETWORK = CUSTOMER + ["terminal_frauds", "terminal_count", "degree"]
MODELS = {
    "Amount": ["amount"],
    "History": FEATURES,
    "Customer": CUSTOMER,
    "Network": NETWORK,
}


def outcomes(ids, days, labels, lag, window=14):
    """Window [day - lag - window, day - lag), indexed by dense ID and day."""
    if lag < 0:
        raise ValueError("Label delay cannot be negative")
    _, entity = np.unique(ids, return_inverse=True)
    counts = np.zeros((entity.max() + 1, days.max() + 2), dtype=np.int64)
    np.add.at(counts, (entity, days + 1), labels)
    sums = counts.cumsum(axis=1)
    end = np.maximum(days - lag, 0)
    start = np.maximum(end - window, 0)
    return sums[entity, end] - sums[entity, start]


def base_frame(transactions):
    """Compute spending history and prior unique customer degree once per stream."""
    tx = transactions.sort_values(["TX_TIME_SECONDS", "TRANSACTION_ID"]).reset_index(
        drop=True
    )
    data = history(tx)
    assert np.array_equal(data.TRANSACTION_ID, tx.TRANSACTION_ID)
    data["ratio"] = features(data).ratio
    data["scenario"] = tx.TX_FRAUD_SCENARIO
    data["customer"] = tx.CUSTOMER_ID
    data["terminal"] = tx.TERMINAL_ID
    # Each edge increments the terminal's degree exactly once, starting next day.
    new_edges = ~tx.duplicated(["TERMINAL_ID", "CUSTOMER_ID"])
    data["degree"] = outcomes(
        data.terminal, data.day.to_numpy(), new_edges, 0, data.day.max() + 1
    )
    return data


def enrich(data, lag):
    frame = data.copy()
    for group in ("customer", "terminal"):
        ids = data[group].to_numpy()
        days = data.day.to_numpy()
        frame[group + "_frauds"] = outcomes(ids, days, data.fraud, lag)
        frame[group + "_count"] = outcomes(ids, days, 1, lag)
    return frame


def score(frame, start, stop, lag, columns):
    """Freeze weights at the fold boundary. Features continue updating daily."""
    train = frame[frame.day < start - lag]
    test = frame[(frame.day >= start) & (frame.day < stop)].copy()
    assert train.day.max() + lag < test.day.min()
    model = HistGradientBoostingClassifier(
        max_iter=60, max_leaf_nodes=10, early_stopping=False, random_state=42
    )
    model.fit(train[columns], train.fraud)
    test["score"] = model.predict_proba(test[columns])[:, 1]
    return test
