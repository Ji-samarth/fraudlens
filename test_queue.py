import unittest

import pandas as pd

from evaluate import features, queue
from test_history import test_history


class QueueTests(unittest.TestCase):
    def test_strict_past(self):
        test_history()

    def test_features(self):
        data = pd.DataFrame(
            {
                "amount": [60],
                "prior_mean": [19],
                "fraud": [1],
                "TX_FRAUD_SCENARIO": [3],
                "day": [20],
            }
        )
        predictors = features(data)
        self.assertEqual(list(predictors), ["amount", "prior_mean", "ratio"])
        self.assertEqual(predictors.ratio.item(), 3)
        pd.testing.assert_frame_equal(
            predictors, features(data.assign(fraud=0, TX_FRAUD_SCENARIO=1))
        )

    def test_daily_cap_and_tie(self):
        data = pd.DataFrame(
            {"day": [1, 1, 1, 2], "score": [1, 1, 2, 0], "TRANSACTION_ID": [3, 2, 1, 4]}
        )
        self.assertEqual(queue(data, 2).TRANSACTION_ID.tolist(), [1, 2, 4])
        self.assertTrue(queue(data, 0).empty)
        with self.assertRaises(ValueError):
            queue(data, -1)
