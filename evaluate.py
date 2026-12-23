"""Daily fraud review queue experiment on simulated transactions."""
import sqlite3

import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score

from simulator import add_frauds, generate_dataset


def history(tx):
    with sqlite3.connect(':memory:') as db:
        tx.to_sql('tx', db, index=False)
        return pd.read_sql_query("""
            SELECT TRANSACTION_ID, TX_TIME_DAYS AS day, TX_AMOUNT AS amount,
                   TX_FRAUD AS fraud,
                   AVG(TX_AMOUNT) OVER (
                     PARTITION BY CUSTOMER_ID ORDER BY TX_TIME_SECONDS
                     RANGE BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING
                   ) AS prior_mean
            FROM tx ORDER BY TX_TIME_SECONDS, TRANSACTION_ID
        """, db)

FEATURES = ['amount', 'prior_mean', 'ratio']


def features(data):
    result = data[['amount', 'prior_mean']].copy()
    result['ratio'] = result.amount / (1 + result.prior_mean)
    return result


def queue(data, capacity):
    if capacity < 0:
        raise ValueError('Capacity must be nonnegative')
    ranked = data.sort_values(['score', 'TRANSACTION_ID'], ascending=[False, True])
    return ranked.groupby('day').head(capacity)


def fixed_logistic(c):
    from sklearn.impute import SimpleImputer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    return make_pipeline(SimpleImputer(strategy='median'), StandardScaler(),
                         LogisticRegression(C=c, max_iter=500))


def logistic(train):
    """Choose regularization by AP on days 31–40 only."""
    early = train[train.day < 30]
    valid = train[train.day >= 30]
    candidates = {}
    for c in (0.1, 1, 10):
        model = fixed_logistic(c)
        model.fit(features(early), early.fraud)
        scores = model.predict_proba(features(valid))[:, 1]
        ap = average_precision_score(valid.fraud, scores)
        print(f'Validation AP (C={c}): {ap:.6f}')
        candidates[ap] = model
    return candidates[max(candidates)]


def main(export=None):
    data = history(add_frauds(*generate_dataset(1000, 5000, 60)))
    train = data[data.day < 40]
    test = data[data.day >= 40].copy()
    assert train.day.max() < test.day.min()
    print(f'{len(data)} simulated transactions, {len(test)} held out, {test.fraud.sum()} positives')
    for name, columns in [('Amount', ['amount']), ('History', FEATURES), ('Logistic', FEATURES)]:
        model = logistic(train) if name == 'Logistic' else HistGradientBoostingClassifier(
            max_iter=60, max_leaf_nodes=10, early_stopping=False, random_state=42)
        model.fit(features(train)[columns], train.fraud)
        test['score'] = model.predict_proba(features(test)[columns])[:, 1]
        if export:
            export(name, test)
        print(name, 'AP', round(average_precision_score(test.fraud, test.score), 4))
        for k in (10, 20, 50):
            reviewed = queue(test, k)
            counts = reviewed.groupby('day').size()
            assert len(counts) == 20 and counts.eq(k).all()
            hits = reviewed.fraud.sum()
            print(f'{k}/day: {hits}/{len(reviewed)} precision {reviewed.fraud.mean():.2%} '
                  f'recall {hits/test.fraud.sum():.2%} missed {test.fraud.sum()-hits}')


if __name__ == '__main__':
    main()
