# FraudLens | What can 20 reviews per day catch?

FraudLens compares how a fixed review team should prioritize synthetic transactions when confirmed fraud labels arrive late. Across 10 simulations with a seven-day delay, adding customer and terminal signals raised mean average precision from **0.497 to 0.681** and caught **10 more frauds per 600 reviews** than spending history alone. A customer-only extension caught slightly more than either model at this budget.

**[Try the review lab](https://ji-samarth.github.io/fraudlens/)** · [Compare ranking policies](https://ji-samarth.github.io/fraudlens/value.html) · [Study protocol](PROTOCOL.md) · [480 model fits](results/folds.csv) · [Aggregate results](results/summary.csv)

![CI](https://github.com/Ji-samarth/fraudlens/actions/workflows/tests.yml/badge.svg)

<img src="assets/review.png" width="680" alt="Review lab with delayed labels, scenario recall, net value and capacity controls">

[Mobile screenshot](assets/mobile.png)

## Explore the dashboard

The interactive example uses seed 0, separate from the ten study seeds. It holds out 37,973 of 113,798 transactions over days 41–60, including 931 frauds. Open `docs/index.html` directly or use the live link.

1. Start with **Customer + terminal**, seven full days of label delay and 20 daily slots. The queue finds 378 frauds in 400 reviews, but misses 553. With next-day labels it finds 395. All models freeze weights at the beginning of day 41.
2. Switch to **Boosting + history** with next-day labels to reproduce 370 hits and 92.5% precision. Raise the limit to 50, filter false positives and inspect the earlier spending mean.
3. Change the recovery slider to see why the largest catch count can lose on value. The slider leaves the ranking unchanged.
4. Use the independent evaluation at the bottom to compare models after removing artificial amount spikes or increasing terminal compromises.

## What if we prioritize the fraud amount reviewed?

A [separate experiment](VALUE.md) on ten additional streams held the model and review budget fixed. Ranking by a value proxy instead of model score raised the mean share of synthetic fraud amount reviewed from **70.89% to 76.28%**, at the expense of 7.2 fewer detections per 600 reviews. [Reprice the queues](https://ji-samarth.github.io/fraudlens/value.html) to see how the result depends on assumed recovery and false-alarm costs. These figures describe synthetic data, with no observed financial savings.

```mermaid
flowchart LR
    A[Seeded synthetic events] --> B[SQLite spending history]
    A --> C[Daily customer and terminal snapshots]
    B --> D[Expanding train windows]
    C --> D
    D --> E[Gradient boosting]
    E --> F[Daily top k]
    F --> G[Recall by scenario and cost]
    G --> H[Browser dashboard]
```

## Rolling study

[Protocol](PROTOCOL.md) fixed at commit `8a215bd` before running the new simulations. Each seed generates 1,000 customers, 5,000 terminals and 60 days. The study refits before days 31, 41 and 51, scoring ten days each time. All four classifiers use identical histogram gradient boosting settings. A model has no access to raw entity IDs, current labels or scenario codes.

- **Amount** uses only the transaction amount.
- **History** adds the customer's mean strictly before the current second and amount divided by one plus that mean.
- **Customer** adds transaction and confirmed fraud counts from 14 days of mature customer history.
- **Network** also uses those two counts per terminal and terminal degree in the bipartite customer–terminal graph. Each distinct past customer adds one to degree from the next day. These are graph features, with no neural message passing.

For transaction day *d* and delay *L*, the count window is [d − L − 14, d − L). Training on scoring day *s* includes only rows with day < s − L. Previously observed amounts and graph edges remain visible even while their labels are pending. Outcome features refresh daily using earlier labels, including matured rows from the current evaluation fold. This assumes all outcomes become available after the same delay, even outside the queue.

### Seven-day delay, 20 reviews per day

| Model | Mean hits / 600 | SD | Precision | Recall | AP | Mean utility |
|---|---:|---:|---:|---:|---:|---:|
| Amount |443.3|20.6|73.88%|30.58%|0.359|82,166|
| History |549.6|12.9|91.60%|37.91%|0.497|89,591|
| Customer |562.4|14.3|93.73%|38.80%|0.523|87,047|
| Network |559.6|8.3|93.27%|38.61%|0.681|83,856|

Average precision (AP) spans the complete ranking and is averaged over the 30 folds. Hits, recall and utility summarize 30 scoring days per seed, averaged over seeds. Network's paired gain over History ranges from −8 to +20 hits. Its mean is +10.0 with a **95% percentile bootstrap interval of +4.5 to +14.7** (10,000 resamples of ten paired seeds, RNG 42). This describes simulator variability only. The synthetic generator and its assumptions are fixed.

**Why the ordering changes.** AP rewards detection across thresholds. Customer wins on the limited queue. History captures more fraud amount under the stated utility proxy, which credits half the fraudulent amount reviewed and charges five units per review plus ten per false alarm. The costs are illustrative and the simulator inflates some amounts. No currency or real savings are implied.

### Stress tests

| Condition | History hits | Customer hits | Network hits | Network AP | Network recall |
|---|---:|---:|---:|---:|---:|
| Standard, next day |555.0|575.2|584.1|0.833|40.30%|
| Standard, seven days |549.6|562.4|559.6|0.681|38.61%|
| No fivefold amount increase, seven days |42.1|53.5|282.6|0.190|19.50%|
| Terminal surge, seven days |549.3|562.3|560.2|0.640|34.96%|

The amount stress test keeps fraud assignments intact and removes the multiplier from both training and evaluation. History loses nearly all its signal. Network can still exploit repeated terminal compromises but misses four in five frauds. In the surge test, four terminals instead of two are selected daily from day 41, while the remaining mechanisms stay fixed. Similar catches under fixed capacity hide a drop in recall.

### Which cases are missed?

Pooled recalls across all standard seven-day-delay runs. When fraud mechanisms overlap the simulator assigns the last applicable scenario. Above-threshold amounts receive label 1, compromised terminals label 2 and compromised customers label 3.

| Model | Amount > 220 | Compromised terminal | Compromised customer |
|---|---:|---:|---:|
| History |82.04%|0.18%|66.02%|
| Customer |39.79%|0.18%|69.14%|
| Network |19.01%|7.38%|63.86%|

Network increases terminal recall but 92.62% of terminal cases remain undetected at this budget. In the no-multiplier condition its terminal recall rises to 41.73% while customer recall falls to 1.09%. An overall hit count obscures this shift.

## Reproduce with Python 3.11 on macOS or Linux

    python3.11 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m unittest -v
    OMP_NUM_THREADS=1 python evaluate.py
    OMP_NUM_THREADS=1 python study.py
    OMP_NUM_THREADS=1 python value_policy.py
    OMP_NUM_THREADS=1 python dashboard.py
    python -m unittest -v

No transaction downloads or API keys. The study starts three worker processes. Run from the repository root with Python 3.11 or 3.12. Tests check delayed label visibility, same-second isolation, graph degree, future event changes, budget limits and aggregate consistency. The study records only metrics, not estimators. Study seeds use distinct streams for geometry, purchases and fraud assignment. Seed 0 retains the original generator defaults.

## Original benchmark · seed 0, next-day labels

Train the same histogram gradient boosting classifier twice. Use days 1–40 for training and days 41–60 for evaluation. Compare transaction amount alone with amount plus the customer's prior mean and amount divided by (1 + prior mean). SQLite excludes transactions at the same second and later. Prior amounts are observable during evaluation, fraud labels are excluded from features. The test checks customer isolation and time ordering.

Rank each completed day's transactions and take the highest 20 scores, breaking ties by transaction ID. This is a retrospective daily queue. Average precision (AP) uses all scores. Precision counts frauds per review, recall counts the share of all frauds found.

| Features | AP | Frauds / 400 | Precision | Recall |
|---|---:|---:|---:|---:|
| Amount | 0.4035 | 318 | 79.5% | 34.16% |
| With history | 0.5194 | 370 | 92.5% | 39.74% |

113,798 simulated transactions, 37,973 held out including 931 frauds. The additional features caught 52 more but still missed 561. The simulator explicitly multiplies some amounts by five, so the ratio feature has a built-in advantage. One seed and one split cannot establish real-world performance.

### How capacity changes the result

`Handbook simulator → SQLite customer history → temporal split → scores → daily top k`

The Handbook supplies synthetic profiles and fraud scenarios. This experiment adds SQL features, model comparisons, queue tests and the capacity analysis. See [raw output](results.txt). Python 3.11.15 on Apple Silicon reproduced the original two-model results twice.

| Daily slots | Reviews | Amount hits | History hits | History precision | History recall | History missed | Logistic hits |
|---:|---:|---:|---:|---:|---:|---:|---:|
|10|200|196|199|99.50%|21.37%|732|198|
|20|400|318|370|92.50%|39.74%|561|357|
|50|1000|380|467|46.70%|50.16%|464|438|

![Review capacity chart](assets/capacity.png)

Moving from 20 to 50 reviews per day found 97 additional frauds in 600 additional reviews. A staffing decision would require loss amounts, intervention effectiveness and review costs. Compromised terminals can generate ordinary amounts and escape this feature set.

Logistic regression uses the same history inputs with median imputation and scaling. Fit preprocessing on days 1–30, compare C in {0.1, 1, 10} on days 31–40 by AP, then refit the full pipeline with C=0.1 on days 1–40. Holdout AP was 0.4859. The boosted models handle missing history directly. All models use the same 20 evaluation days. The separate seven-day delayed dashboard fits logistic regression on days 1–33 with fixed C=1, independent of the final holdout.

## Build and deploy

Run `OMP_NUM_THREADS=1 python dashboard.py` to regenerate `docs/data.js`, then `python -m unittest -v`. The export includes top-100 rows per day per model, daily fraud counts, scenario labels for inspection, sampled curves, AP and the study summary. Scores are rounded after ranking. All data comes from the simulator. The client uses JavaScript and SVG with no server, credentials or external dependencies. Publish the docs directory via GitHub Pages on main.

## Next experiments

Model uncertain and missing labels, especially for transactions never reviewed. Test whether the same policies work on independently sourced events. The experiment assumes a completed day of ranked transactions, so it does not support immediate payment blocking.

## Acknowledgements
The transaction simulator comes from the [Fraud Detection Handbook, chapter 3](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook/blob/main/Chapter_3_GettingStarted/SimulatedDataset.ipynb) by Yann-Aël Le Borgne, Wissam Siblini, Bertrand Lebichot and Gianluca Bontempi. The adapted simulator, SQL experiment and tests are distributed here under GPLv3. See LICENSE and simulator.py for changes.
