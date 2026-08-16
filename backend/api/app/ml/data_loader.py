import pandas as pd

from app.ml.feature_engineering import FeatureEngineering


STOCKS = [

    "AAPL",
    "MSFT",
    "GOOGL",
    "AMZN",
    "META",
    "NVDA",
    "AMD",
    "TSLA",
    "NFLX",
    "JPM",
    "BAC",
    "GS",
    "V",
    "MA",
    "UNH",
    "XOM",
    "CVX",
    "PEP",
    "KO",
    "MCD",
]


def load_market_dataset():

    dfs = []

    for symbol in STOCKS:

        print(f"Downloading {symbol}")

        try:

            df = FeatureEngineering.create_dataset(
                symbol
            )

            df["Ticker"] = symbol

            dfs.append(df)

        except Exception as e:

            print(symbol, e)

    dataset = pd.concat(
        dfs,
        ignore_index=True,
    )

    return dataset