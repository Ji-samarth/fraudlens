import pandas as pd

from evaluate import history


def test_history():
    tx = pd.DataFrame(
        {
            "TRANSACTION_ID": range(5),
            "TX_TIME_SECONDS": [1, 2, 2, 3, 4],
            "TX_TIME_DAYS": [0] * 5,
            "TX_AMOUNT": [10, 20, 30, 400, 50],
            "CUSTOMER_ID": [1, 1, 1, 1, 2],
            "TX_FRAUD": [0] * 5,
        }
    )
    values = history(tx).prior_mean
    assert pd.isna(values[0]) and pd.isna(values[4])
    assert values[1:4].tolist() == [10, 10, 20]


if __name__ == "__main__":
    test_history()
