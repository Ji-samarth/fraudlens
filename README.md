# FraudLens | What can 20 reviews per day catch?

FraudLens ranks simulated transactions for a limited daily review queue. Adding SQL spending history to gradient boosting caught 370 instead of 318 frauds in 400 reviews. [Try the live dashboard](https://ji-samarth.github.io/fraudlens/) to compare three models across review budgets.

**113,798 synthetic transactions · 92.5% review precision · 39.74% recall**

![CI](https://github.com/Ji-samarth/fraudlens/actions/workflows/tests.yml/badge.svg)

![Dashboard](assets/review.png)

[Mobile screenshot](assets/mobile.png)

## Explore the dashboard

Open `docs/index.html` directly. Change the daily limit from 1 to 100, compare the three models, then filter false positives and inspect the individual transactions. The outcomes matrix treats a review as a positive prediction. The precision–recall chart samples global thresholds. AP uses every threshold.

```mermaid
flowchart LR
    A[Handbook simulator] --> B[SQLite history]
    B --> C[40 training days]
    B --> D[20 evaluation days]
    C --> E[Fit models]
    E --> F[Score holdout]
    D --> F
    F --> G[Static export]
    G --> H[Browser dashboard]
```

## Reproduce with Python 3.11 on macOS or Linux

    python3.11 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m unittest -v
    OMP_NUM_THREADS=1 python evaluate.py

No downloads of transaction data or API keys. A pandas warning about empty frames during simulation is expected with the pinned version.

## Design

Train the same histogram gradient boosting classifier twice. Use days 1–40 for training and days 41–60 for evaluation. Compare transaction amount alone with amount plus the customer's prior mean and amount divided by (1 + prior mean). SQLite excludes transactions at the same second and later. Prior amounts are observable during evaluation, fraud labels are excluded from features. The test checks customer isolation and time ordering.

Rank each completed day's transactions and take the highest 20 scores, breaking ties by transaction ID. This is a retrospective daily queue. Average precision (AP) uses all scores. Precision counts frauds per review, recall counts the share of all frauds found.

| Features | AP | Frauds / 400 | Precision | Recall |
|---|---:|---:|---:|---:|
| Amount | 0.4035 | 318 | 79.5% | 34.16% |
| With history | 0.5194 | 370 | 92.5% | 39.74% |

113,798 simulated transactions, 37,973 held out including 931 frauds. The additional features caught 52 more but still missed 561. The simulator explicitly multiplies some amounts by five, so the ratio feature has a built-in advantage. One seed and one split cannot establish real-world performance.

## How capacity changes the result

`Handbook simulator → SQLite customer history → temporal split → scores → daily top k`

The Handbook supplies synthetic profiles and fraud scenarios. This experiment adds SQL features, model comparisons, queue tests and the capacity analysis. See [raw output](results.txt). Python 3.11.15 on Apple Silicon reproduced the original two-model results twice.

| Daily slots | Reviews | Amount hits | History hits | History precision | History recall | History missed | Logistic hits |
|---:|---:|---:|---:|---:|---:|---:|---:|
|10|200|196|199|99.50%|21.37%|732|198|
|20|400|318|370|92.50%|39.74%|561|357|
|50|1000|380|467|46.70%|50.16%|464|438|

![Review capacity chart](assets/capacity.png)

Moving from 20 to 50 reviews per day found 97 additional frauds in 600 additional reviews. A staffing decision would require loss amounts, intervention effectiveness and review costs. Compromised terminals can generate ordinary amounts and escape this feature set.

Logistic regression uses the same history inputs with median imputation and scaling. Fit preprocessing on days 1–30, compare C in {0.1, 1, 10} on days 31–40 by AP, then refit the full pipeline with C=0.1 on days 1–40. Holdout AP was 0.4859. The boosted models handle missing history directly. All models use the same 20 evaluation days. Labels are assumed available at the training cutoff.

## Build and deploy

Run `OMP_NUM_THREADS=1 python dashboard.py` to regenerate `docs/data.js`, then `python -m unittest -v`. The export includes top-100 rows per day per model, daily fraud counts, sampled curves and AP. Scores are rounded after ranking. All data comes from the simulator. The client uses JavaScript and SVG with no server, credentials or external dependencies. Publish the docs directory via GitHub Pages on main.

## Next experiments

Measure variability across seeds and temporal splits, introduce delayed labels, then evaluate cost-weighted queues. Assess correlated history variables together before interpreting feature importance.

## Acknowledgements
An AI-assisted benchmark prepared with OpenAI Codex. The transaction simulator comes from the [Fraud Detection Handbook, chapter 3](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook/blob/main/Chapter_3_GettingStarted/SimulatedDataset.ipynb) by Yann-Aël Le Borgne, Wissam Siblini, Bertrand Lebichot and Gianluca Bontempi. The adapted simulator, SQL experiment and tests are distributed here under GPLv3. See LICENSE and simulator.py for changes.
