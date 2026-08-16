import pandas as pd
import yfinance as yf


class FeatureEngineering:

    @staticmethod
    def create_features(
        symbol: str,
        period: str = "3y",
    ) -> pd.DataFrame:
        """
        Create ONLY stationary features from information available
        at the current timestamp.

        Absolute price levels are converted to percentage distances
        so models can generalize across different stock scales.
        """

        df = yf.Ticker(symbol).history(
            period=period
        )

        if df.empty:
            raise ValueError(
                f"No historical data found for {symbol}"
            )

        df = df.sort_index().copy()

        # --------------------------------------------------
        # Price Return
        # --------------------------------------------------

        df["Return"] = (
            df["Close"].pct_change()
        )

        # --------------------------------------------------
        # Moving Averages (Stationary Percentage Distance)
        # --------------------------------------------------

        sma20 = df["Close"].rolling(20).mean()
        sma50 = df["Close"].rolling(50).mean()
        ema20 = df["Close"].ewm(span=20, adjust=False).mean()

        # Express as % distance from current Close
        df["SMA20"] = (df["Close"] - sma20) / df["Close"]
        df["SMA50"] = (df["Close"] - sma50) / df["Close"]
        df["EMA20"] = (df["Close"] - ema20) / df["Close"]

        df["SMA_Cross"] = (
            sma20 > sma50
        ).astype(int)

        df["EMA_SMA_Diff"] = (
            ema20 - sma50
        ) / df["Close"]

        # --------------------------------------------------
        # RSI
        # --------------------------------------------------

        delta = df["Close"].diff()

        gain = delta.clip(lower=0)
        loss = -delta.clip(upper=0)

        avg_gain = gain.ewm(
            alpha=1 / 14,
            adjust=False,
        ).mean()

        avg_loss = loss.ewm(
            alpha=1 / 14,
            adjust=False,
        ).mean()

        rs = avg_gain / avg_loss

        df["RSI"] = (
            100 - (100 / (1 + rs))
        )

        # --------------------------------------------------
        # MACD
        # --------------------------------------------------

        ema12 = (
            df["Close"]
            .ewm(
                span=12,
                adjust=False,
            )
            .mean()
        )

        ema26 = (
            df["Close"]
            .ewm(
                span=26,
                adjust=False,
            )
            .mean()
        )

        df["MACD"] = (ema12 - ema26) / df["Close"]

        signal = (
            df["MACD"]
            .ewm(
                span=9,
                adjust=False,
            )
            .mean()
        )
        df["Signal"] = signal

        # --------------------------------------------------
        # Bollinger Bands (Stationary Percentage Spacing)
        # --------------------------------------------------

        rolling_std = (
            df["Close"]
            .rolling(20)
            .std()
        )

        upper_band = sma20 + 2 * rolling_std
        lower_band = sma20 - 2 * rolling_std

        df["UpperBand"] = (upper_band - df["Close"]) / df["Close"]
        df["LowerBand"] = (df["Close"] - lower_band) / df["Close"]

        # --------------------------------------------------
        # Volatility
        # --------------------------------------------------

        df["Volatility"] = (
            df["Return"]
            .rolling(20)
            .std()
        )

        df["Volatility_Regime"] = (
            df["Volatility"]
            >
            df["Volatility"]
            .rolling(100)
            .mean()
        ).astype(int)

        # --------------------------------------------------
        # Volume / Spread
        # --------------------------------------------------

        df["Volume Change"] = (
            df["Volume"].pct_change()
        )

        df["High-Low Spread"] = (
            df["High"] - df["Low"]
        ) / df["Close"]

        df["Open-Close Spread"] = (
            df["Close"] - df["Open"]
        ) / df["Open"]

        # --------------------------------------------------
        # Calendar
        # --------------------------------------------------

        df["Day of Week"] = (
            df.index.dayofweek
        )

        df["Month"] = (
            df.index.month
        )

        # --------------------------------------------------
        # Market Index
        # --------------------------------------------------

        market = yf.Ticker(
            "^GSPC"
        ).history(
            period=period
        )

        market = market.sort_index()

        market_return = (
            market["Close"].pct_change()
        )

        market_volatility = (
            market_return
            .rolling(20)
            .std()
        )

        df["Market Index Return"] = (
            market_return
            .reindex(
                df.index,
                method="ffill",
            )
        )

        df["Market Volatility"] = (
            market_volatility
            .reindex(
                df.index,
                method="ffill",
            )
        )

        # --------------------------------------------------
        # VIX
        # --------------------------------------------------

        vix = yf.Ticker(
            "^VIX"
        ).history(
            period=period
        )

        vix = vix.sort_index()

        df["VIX"] = (
            vix["Close"]
            .reindex(
                df.index,
                method="ffill",
            )
        )

        # --------------------------------------------------
        # Lag Features
        # --------------------------------------------------

        for lag in [1, 2, 3, 5, 10]:

            df[f"Return_Lag_{lag}"] = (
                df["Return"]
                .shift(lag)
            )

        # --------------------------------------------------
        # Momentum
        # --------------------------------------------------

        df["Momentum"] = (
            df["Close"]
            /
            df["Close"].shift(10)
            - 1
        )

        df["Rolling_Return_5"] = (
            df["Return"]
            .rolling(5)
            .sum()
        )

        df["Rolling_Return_20"] = (
            df["Return"]
            .rolling(20)
            .sum()
        )

        # --------------------------------------------------
        # Cleanup
        # --------------------------------------------------

        df = df.ffill()

        df.dropna(
            inplace=True
        )

        return df

    # ======================================================
    # TARGET
    # ======================================================

    @staticmethod
    def add_target(
        df: pd.DataFrame,
        horizon: int = 10,
        threshold: float = 0.03,
    ) -> pd.DataFrame:
        """
        Create the binary prediction target.

        Target:
            1 -> future return >= threshold
            0 -> future return <= -threshold

        Observations inside the neutral zone are removed.

        IMPORTANT:
        This method must be called AFTER the chronological
        train/validation split.
        """

        df = df.copy()

        df["Future_Close"] = (
            df["Close"]
            .shift(-horizon)
        )

        df["Future_Return"] = (
            (
                df["Future_Close"]
                - df["Close"]
            )
            /
            df["Close"]
        )

        # --------------------------------------------------
        # Binary target
        # --------------------------------------------------

        df["Target"] = (
            df["Future_Return"]
            >= threshold
        ).astype(int)

        valid = (
            (df["Future_Return"] >= threshold)
            |
            (df["Future_Return"] <= -threshold)
        )

        df = df[valid].copy()

        df.drop(
            columns=[
                "Future_Close",
                "Future_Return",
            ],
            inplace=True,
        )

        df.dropna(
            inplace=True
        )

        return df