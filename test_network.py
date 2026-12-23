import json
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pandas as pd

from network import NETWORK, base_frame, enrich, outcomes, score
from study import summarize


def events():
    # A repeats at the same terminal on day 1. B visits it twice that day.
    days = np.array([0, 1, 1, 1, 7, 8, 9, 15, 22])
    return pd.DataFrame(
        {
            "TRANSACTION_ID": range(len(days)),
            "TX_TIME_DAYS": days,
            "TX_TIME_SECONDS": days * 86400 + 1,
            "CUSTOMER_ID": [1, 1, 2, 2, 2, 1, 1, 1, 1],
            "TERMINAL_ID": [12, 12, 12, 12, 12, 12, 13, 12, 12],
            "TX_FRAUD": [1, 0, 1, 1, 1, 0, 0, 0, 0],
            "TX_FRAUD_SCENARIO": [1, 0, 2, 2, 3, 0, 0, 0, 0],
            "TX_AMOUNT": np.arange(len(days)) + 3,
        }
    )


class Visibility(unittest.TestCase):
    def test_terminal_degree_counts_unique_past_neighbors(self):
        frame = base_frame(events().sample(frac=1, random_state=0))
        self.assertEqual(frame.degree.tolist(), [0, 1, 1, 1, 2, 2, 0, 2, 2])

    def test_no_same_day_labels_and_maturity(self):
        frame = base_frame(events())
        self.assertEqual(enrich(frame, 0).terminal_frauds.tolist()[:4], [0, 1, 1, 1])
        delayed = enrich(frame, 7)
        # Day 7 cannot use day 0, day 8 can, and day 22 has expired it.
        self.assertEqual(delayed.terminal_frauds.tolist(), [0, 0, 0, 0, 0, 1, 0, 4, 3])
        self.assertEqual(delayed.customer_frauds.tolist(), [0, 0, 0, 0, 0, 1, 1, 1, 0])
        with self.assertRaises(ValueError):
            outcomes(np.array([1]), np.array([0]), 1, -1)

    def test_rewriting_future_events_does_not_change_earlier_inputs(self):
        tx = events()
        expected = enrich(base_frame(tx), 7)
        tx.loc[tx.TX_TIME_DAYS >= 1, "TX_FRAUD"] = 0
        tx["TX_FRAUD_SCENARIO"] = 0
        tx.loc[tx.TX_TIME_DAYS > 8, ["TERMINAL_ID", "CUSTOMER_ID", "TX_AMOUNT"]] = 999
        altered = enrich(base_frame(tx), 7)
        pd.testing.assert_frame_equal(
            expected.loc[:5, NETWORK], altered.loc[:5, NETWORK]
        )
        self.assertTrue(
            set(NETWORK).isdisjoint(
                ["customer", "terminal", "day", "scenario", "fraud", "TRANSACTION_ID"]
            )
        )

    @patch("network.HistGradientBoostingClassifier")
    def test_model_fit_waits_for_labels(self, classifier):
        frame = enrich(base_frame(events()), 7)
        classifier.return_value.predict_proba.return_value = np.array([[0.8, 0.2]])
        test = score(frame, 8, 9, 7, NETWORK)
        self.assertEqual(len(test), 1)
        train_x, train_y = classifier.return_value.fit.call_args.args
        self.assertEqual(train_x.index.tolist(), [0])
        self.assertEqual(train_y.tolist(), [1])


class Reproducibility(unittest.TestCase):
    def test_all_480_outcomes_and_aggregation(self):
        df = pd.read_csv("results/folds.csv")
        self.assertEqual(len(df), 480)
        self.assertEqual(
            df.groupby(["case", "lag", "seed", "model"]).size().unique().tolist(), [3]
        )
        self.assertFalse(df.duplicated(["case", "lag", "seed", "start", "model"]).any())
        self.assertTrue((df.hits <= 200).all())
        self.assertTrue((df.filter(regex="^hit_").sum(axis=1) == df.hits).all())
        self.assertTrue(
            (df.filter(regex="^positive_").sum(axis=1) == df.positives).all()
        )
        np.testing.assert_allclose(
            df.utility, 0.5 * df.exposure - 1000 - 10 * (200 - df.hits)
        )
        actual = summarize(df)
        expected = pd.read_csv("results/summary.csv", index_col=[0, 1, 2])
        pd.testing.assert_frame_equal(actual, expected, atol=1e-6)

    def test_both_label_modes(self):
        data = json.loads(Path("docs/data.js").read_text().split(" = ")[1].strip()[:-1])
        for mode, expected in [(data, 395), (data["delayed"], 378)]:
            model = mode["Network"]
            self.assertEqual(sum(model["scenarios"]), 931)
            self.assertEqual(
                sum(x["fraud"] for x in model["rows"] if x["rank"] <= 20), expected
            )
            self.assertTrue(
                all(x["fraud"] == (x["scenario"] != 0) for x in model["rows"])
            )
            self.assertEqual(len(model["rows"]), 2000)
