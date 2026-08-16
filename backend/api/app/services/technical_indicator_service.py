import yfinance as yf
import numpy as np

from app.services.market_service import MarketService

class TechnicalIndicatorService:
    @staticmethod
    async def get_history(
        symbol: str,
        period: str = "1y",
    ):

        history = yf.Ticker(symbol).history(
            period=period
        )

        if history.empty:
            raise ValueError(
                "No historical data"
            )

        return history

    @staticmethod
    async def sma(
        symbol: str,
        window: int = 50,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        history["SMA"] = (
            history["Close"]
            .rolling(window)
            .mean()
        )

        return {
            "symbol": symbol,
            "sma": float(
                history["SMA"].iloc[-1]
            ),
        }

    @staticmethod
    async def ema(
        symbol: str,
        window: int = 50,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        history["EMA"] = (
            history["Close"]
            .ewm(
                span=window,
                adjust=False,
            )
            .mean()
        )

        return {
            "symbol": symbol,
            "ema": float(
                history["EMA"].iloc[-1]
            ),
        }

    @staticmethod
    async def rsi(
        symbol: str,
        window: int = 14,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        delta = history["Close"].diff()

        gain = delta.clip(lower=0)

        loss = -delta.clip(upper=0)

        avg_gain = gain.rolling(window).mean()

        avg_loss = loss.rolling(window).mean()

        rs = avg_gain / avg_loss

        history["RSI"] = 100 - (
            100 / (1 + rs)
        )

        return {
            "symbol": symbol,
            "rsi": float(
                history["RSI"].iloc[-1]
            ),
        }

    @staticmethod
    async def macd(
        symbol: str,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        ema12 = history["Close"].ewm(
            span=12,
            adjust=False,
        ).mean()

        ema26 = history["Close"].ewm(
            span=26,
            adjust=False,
        ).mean()

        macd = ema12 - ema26

        signal = macd.ewm(
            span=9,
            adjust=False,
        ).mean()

        histogram = macd - signal

        return {
            "symbol": symbol,
            "macd": float(macd.iloc[-1]),
            "signal": float(signal.iloc[-1]),
            "histogram": float(histogram.iloc[-1]),
        }

    @staticmethod
    async def bollinger(
        symbol: str,
        window: int = 20,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        sma = history["Close"].rolling(
            window
        ).mean()

        std = history["Close"].rolling(
            window
        ).std()

        upper = sma + 2 * std

        lower = sma - 2 * std

        return {
            "symbol": symbol,
            "upper": float(upper.iloc[-1]),
            "middle": float(sma.iloc[-1]),
            "lower": float(lower.iloc[-1]),
        }

    @staticmethod
    async def volume_analysis(
        symbol: str,
    ):

        history = await TechnicalIndicatorService.get_history(
            symbol,
            "6mo",
        )

        current_volume = int(
            history["Volume"].iloc[-1]
        )

        average_volume = float(
            history["Volume"].mean()
        )

        volume_ratio = (
            current_volume
            / average_volume
        )

        return {
            "symbol": symbol,
            "current_volume": current_volume,
            "average_volume": average_volume,
            "volume_ratio": volume_ratio,
        }

    @staticmethod
    async def fifty_two_week(
        symbol: str,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        current = history["Close"].iloc[-1]

        high = history["High"].max()

        low = history["Low"].min()

        return {

            "symbol": symbol,

            "current_price": float(current),

            "high_52w": float(high),

            "low_52w": float(low),

            "distance_from_high": float(
                ((current - high) / high) * 100
            ),

            "distance_from_low": float(
                ((current - low) / low) * 100
            ),
        }

    @staticmethod
    async def returns(
        symbol: str,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        close = history["Close"]

        return {

            "symbol": symbol,

            "daily_return": float(
                close.pct_change(1).iloc[-1] * 100
            ),

            "weekly_return": float(
                close.pct_change(5).iloc[-1] * 100
            ),

            "monthly_return": float(
                close.pct_change(21).iloc[-1] * 100
            ),

            "yearly_return": float(
                close.pct_change(252).iloc[-1] * 100
            ),
        }

    @staticmethod
    async def volatility(
        symbol: str,
    ):

        history = await TechnicalIndicatorService.get_history(symbol)

        returns = history["Close"].pct_change()

        daily_volatility = (
            returns.std() * 100
        )

        annual_volatility = (
            returns.std()
            * np.sqrt(252)
            * 100
        )

        return {

            "symbol": symbol,

            "daily_volatility": float(
                daily_volatility
            ),

            "annual_volatility": float(
                annual_volatility
            ),
        }

    @staticmethod
    async def analyze(
        symbol: str,
    ):

        quote = await MarketService.get_quote(
            symbol
        )

        sma = await TechnicalIndicatorService.sma(
            symbol
        )

        ema = await TechnicalIndicatorService.ema(
            symbol
        )

        rsi = await TechnicalIndicatorService.rsi(
            symbol
        )

        macd = await TechnicalIndicatorService.macd(
            symbol
        )

        bollinger = (
            await TechnicalIndicatorService.bollinger(
                symbol
            )
        )

        volume = (
            await TechnicalIndicatorService.volume_analysis(
                symbol
            )
        )

        week = (
            await TechnicalIndicatorService.fifty_two_week(
                symbol
            )
        )

        volatility = (
            await TechnicalIndicatorService.volatility(
                symbol
            )
        )

        returns = (
            await TechnicalIndicatorService.returns(
                symbol
            )
        )

        recommendation = "Neutral"

        if (
            quote["current_price"] > sma["sma"]
            and rsi["rsi"] < 70
            and macd["macd"] > macd["signal"]
        ):
            recommendation = "Bullish"

        elif (
            quote["current_price"] < sma["sma"]
            and rsi["rsi"] > 30
            and macd["macd"] < macd["signal"]
        ):
            recommendation = "Bearish"

        return {

            **quote,

            **sma,

            **ema,

            **rsi,

            **macd,

            **bollinger,

            **volume,

            **week,

            **volatility,

            **returns,

            "recommendation": recommendation,
        }