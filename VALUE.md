# Which transactions should the team review?

Catching more frauds can mean catching less total value. The first ten streams in [the rolling experiment](PROTOCOL.md) motivated a separate decision experiment. Its question is whether the same trained model can prioritize more simulated value by changing the queue order.

## Protocol fixed before measuring the new streams

- Use new streams 21–30 under the standard simulator, seven-day label lag and three expanding folds (days 31–40, 41–50 and 51–60). Keep all 600 reviews per stream. No new model selection.
- Fit the Network model once per fold. Compare three policies on the same predicted scores. The first orders by score. The second orders by the amount alone. The third orders by a proxy for net value.
- For amount A and estimated probability p, use 0.5 × p × A − 5 − 10 × (1 − p). Each review costs 5 units. A false alarm costs 10 more. Assume half of the amount can be recovered if a fraud is reviewed. These are hypothetical inputs. The model score is uncalibrated, so use this formula only as a ranking heuristic.
- Primary outcome is the paired change in realized simulated utility between score and value ranking. Show the 95% percentile interval for the mean difference from 10,000 paired resamples of streams, not rows. Secondary outcomes include detections, false alarms and share of fraudulent amount reviewed.
- Reprice these same decisions under recovery rates 0.1, 0.5 and 0.9 and false-alarm costs 0, 10 and 50. Neither retrain nor reorder for this sensitivity analysis.

## What changed at fixed capacity?

Mean per 30-day simulation across ten streams. Shares are averaged across streams.

| Daily ranking | Fraud found | False positives | Share of fraud amount reviewed | Utility units |
|---|---:|---:|---:|---:|
| Largest amounts | 464.5 | 135.5 | 72.06% | 88,606 |
| Highest network scores | 557.8 | 42.2 | 70.89% | 87,905 |
| Value proxy | 550.6 | 49.4 | 76.28% | 94,785 |

Ranking by the value proxy gained 6,880 simulated units on average over score ranking (paired 95% bootstrap interval 5,174–9,117). The trade-off was 7.2 fewer frauds caught on average and 7.2 more false positives. At 10% recovery and a 50-unit false-alarm cost, the gain narrowed to 1,030 units, with nine wins out of ten streams.

The simulator multiplies some fraudulent amounts by five. This makes large amounts particularly informative. Neither the loss model nor the assumed recoverability has been validated with real customers. Utility ignores deterrence, review delays, unequal investigation time and long-term customer harm. A different objective can change the recommendation without improving the classifier.

Run `OMP_NUM_THREADS=1 python value_policy.py` with the pinned environment. Inspect [folds](results/value_folds.csv) and [sensitivity](results/value_sensitivity.csv). Open `docs/value.html` to change the valuation assumptions without repeating training.
