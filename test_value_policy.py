import unittest

import pandas as pd

from value_policy import select, utility


class ValuePolicyTests(unittest.TestCase):
    def setUp(self):
        self.frame = pd.DataFrame(
            {
                "day": [0, 0, 1, 1],
                "TRANSACTION_ID": [1, 2, 4, 3],
                "score": [0.9, 0.6, 0.5, 0.5],
                "amount": [10, 90, 15, 15],
            }
        )

    def test_ranking_and_tie(self):
        self.assertEqual(set(select(self.frame, "value", 1)), {2, 3})
        self.assertEqual(set(select(self.frame, "score", 1)), {1, 3})
        self.assertEqual(set(select(self.frame, "amount", 1)), {2, 3})

    def test_labels_not_needed(self):
        before = self.frame.copy()
        changed = self.frame.assign(fraud=[1, 0, 1, 0], scenario=3)
        for name in ("value", "score", "amount"):
            self.assertEqual(
                list(select(self.frame, name, 1)), list(select(changed, name, 1))
            )
        pd.testing.assert_frame_equal(self.frame, before)

    def test_costs(self):
        self.assertEqual(utility(100, 2, 3), 15)
        self.assertEqual(utility(100, 2, 3, 0, 0), -15)
        with self.assertRaises(ValueError):
            select(self.frame, "oracle")

    def test_public_data_matches_all_folds(self):
        import json
        from pathlib import Path

        folds = pd.read_csv("results/value_folds.csv")
        self.assertEqual(len(folds), 90)
        self.assertEqual(set(folds.seed), set(range(21, 31)))
        self.assertFalse(folds.duplicated(["seed", "first_day", "policy"]).any())
        self.assertTrue(((folds.hits + folds.false_alarms) == 200).all())
        self.assertTrue((folds.captured <= folds.fraud_total).all())
        script = Path("docs/value-data.js").read_text()
        public = pd.DataFrame(json.loads(script.split(" = ", 1)[1].strip()[:-1]))
        totals = folds.groupby(["seed", "policy"], as_index=False).sum()
        pd.testing.assert_frame_equal(public, totals[public.columns], atol=1e-6)
        self.assertTrue((public.reviews == 600).all())

    def test_repricing_same_queues(self):
        from value_policy import compare

        folds = pd.read_csv("results/value_folds.csv")
        expected = pd.read_csv("results/value_sensitivity.csv")
        self.assertEqual(len(expected), 9)
        pd.testing.assert_frame_equal(compare(folds), expected, atol=0.000051, rtol=0)
