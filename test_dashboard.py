import json
import unittest
from pathlib import Path


class Dashboard(unittest.TestCase):
    def test_published_snapshot(self):
        data = json.loads(Path("docs/data.js").read_text().split(" = ")[1].strip()[:-1])
        for name, hits, ap in [
            ("Amount", 318, 0.4035),
            ("History", 370, 0.5194),
            ("Logistic", 357, 0.4859),
        ]:
            model = data[name]
            self.assertEqual(model["ap"], ap)
            self.assertEqual(sum(model["daily"]), 931)
            self.assertEqual(len({x["TRANSACTION_ID"] for x in model["rows"]}), 2000)
            self.assertEqual(
                sum(x["fraud"] for x in model["rows"] if x["rank"] <= 20), hits
            )
            for day in range(41, 61):
                rows = [x for x in model["rows"] if x["day"] == day]
                self.assertEqual([x["rank"] for x in rows], list(range(1, 101)))
                scores = [x["score"] for x in rows]
                self.assertEqual(scores, sorted(scores, reverse=True))
