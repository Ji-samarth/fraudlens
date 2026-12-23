# Evaluation protocol

The first experiment used seed 0 and the last 20 of 60 days. It remains a demonstration, excluded from the following comparisons. All data is synthetic. Freeze this design before generating new outcomes.

- Generate ten independent sets of profiles, purchases and compromises (seeds 1–10), each with 1,000 customers, 5,000 terminals and 60 days. Use disjoint random seeds across simulations. Retain the original scenario durations and counts.
- Score days 31–40, 41–50 and 51–60 with expanding training windows. Refit at the start of each fold. Wait seven complete days for fraud labels in both training and historical features. Repeat with no extra delay (labels through the preceding day).
- Compare amount alone, customer spending history, history plus mature customer labels, and a customer–terminal model adding terminal breadth, observed transaction volume and matured terminal labels. Use the same original gradient booster hyperparameters for all four. Exclude raw IDs, timestamps, scenarios and current labels from predictors.
- Primary outcome: paired difference in frauds found by customer–terminal versus history at 20 reviews per day, summed over 30 evaluation days per seed. Report mean and a 95% paired percentile bootstrap interval resampling the ten seeds, never individual transactions. Secondary measures: average precision per fold, precision, pooled recall by scenario and monetary proxy.
- Stress tests: repeat the seven-day delay with customer-fraud amounts left unaltered throughout, including training. Separately introduce an abrupt doubling of compromised terminal count starting day 41. Hold the remaining generator parameters fixed. Refit as usual. These are controlled synthetic perturbations.
- Use exactly 20 daily slots, breaking ties by transaction ID. Estimate utility as 50% of reviewed fraud amount minus 5 units per review and 10 per false positive. This hypothetical utility omits downstream effects. It is not a claim about realized savings.
- Reproduce with OMP_NUM_THREADS=1 python study.py. Report all runs and mixed or negative findings. No model selection on these results.
