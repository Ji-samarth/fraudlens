# FraudLens | What can 20 reviews per day catch?

An AI-assisted benchmark prepared with OpenAI Codex. The transaction simulator comes from the [Fraud Detection Handbook, chapter 3](https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook/blob/main/Chapter_3_GettingStarted/SimulatedDataset.ipynb) by Yann-Aël Le Borgne, Wissam Siblini, Bertrand Lebichot and Gianluca Bontempi. The adapted simulator, SQL experiment and tests are distributed here under GPLv3. See LICENSE and simulator.py for changes.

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

The Handbook supplies synthetic profiles and fraud scenarios. This AI-assisted experiment adds SQL features, model comparisons, queue tests and the capacity analysis. See [raw output](results.txt). Python 3.11.15 on Apple Silicon reproduced the original two-model results twice.

| Daily slots | Reviews | Amount hits | History hits | History precision | History recall | History missed | Logistic hits |
|---:|---:|---:|---:|---:|---:|---:|---:|
|10|200|196|199|99.50%|21.37%|732|198|
|20|400|318|370|92.50%|39.74%|561|357|
|50|1000|380|467|46.70%|50.16%|464|438|

**Figure 1. Fraud captured with history** (one block ≈ 20 transactions, out of 931 frauds)

```text
10/day  ██████████                199
20/day  ███████████████████       370
50/day  ███████████████████████   467
```

Moving from 20 to 50 reviews per day found 97 additional frauds in 600 additional reviews. A staffing decision would require loss amounts, intervention effectiveness and review costs. Compromised terminals can generate ordinary amounts and escape this feature set.

Logistic regression uses the same history inputs with median imputation and scaling. Fit preprocessing on days 1–30, compare C in {0.1, 1, 10} on days 31–40 by AP, then refit the full pipeline with C=0.1 on days 1–40. Holdout AP was 0.4859. The boosted models handle missing history directly. All models use the same 20 evaluation days. Labels are assumed available at the training cutoff.
