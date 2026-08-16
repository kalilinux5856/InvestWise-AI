import asyncio

from app.ml.inference import predict_stock
from app.services.market_service import MarketService
from app.services.technical_indicator_service import (
    TechnicalIndicatorService,
)


class AIService:

    @staticmethod
    async def analyze(symbol: str):

        symbol = symbol.upper().strip()

        if not symbol:
            raise ValueError(
                "Stock symbol cannot be empty."
            )

        # --------------------------------------------------
        # Run market data, technical indicators and ML
        # inference concurrently without blocking event loop
        # --------------------------------------------------

        ml_task = asyncio.to_thread(
            predict_stock,
            symbol,
        )

        quote_task = MarketService.get_quote(
            symbol
        )

        indicators_task = (
            TechnicalIndicatorService.analyze(
                symbol
            )
        )

        ml_result, quote, indicators = (
            await asyncio.gather(
                ml_task,
                quote_task,
                indicators_task,
            )
        )

        # --------------------------------------------------
        # Parse ML and Confidence Metrics
        # --------------------------------------------------

        prediction = ml_result["prediction"]
        final_probability = ml_result["final_probability"]

        # Calculate model confidence certainty score
        confidence = max(
            final_probability,
            1.0 - final_probability,
        ) * 100

        lstm_probability = ml_result["lstm_probability"]
        news_sentiment = ml_result["news_sentiment"]
        news_sentiment_score = ml_result["news_sentiment_score"]
        news_count = ml_result.get("news_count", 0)

        # --------------------------------------------------
        # Build Strengths & Risks Dynamically
        # --------------------------------------------------

        strengths = []
        risks = []

        if lstm_probability >= 0.60:
            strengths.append(
                "LSTM model indicates bullish market momentum."
            )
        elif lstm_probability <= 0.40:
            risks.append(
                "LSTM model indicates bearish market momentum."
            )
        else:
            strengths.append(
                "LSTM model indicates neutral market momentum."
            )

        if news_sentiment == "positive":
            strengths.append(
                f"Recent financial news shows positive sentiment "
                f"(score: {news_sentiment_score:.4f})."
            )
        elif news_sentiment == "negative":
            risks.append(
                f"Recent financial news shows negative sentiment "
                f"(score: {news_sentiment_score:.4f})."
            )
        else:
            strengths.append(
                "Recent financial news sentiment is neutral."
            )

        current_price = indicators.get("current_price", 0.0)
        sma = indicators.get("sma", 0.0)

        if current_price > sma:
            strengths.append("Trading above the 50-day SMA.")
        else:
            risks.append("Trading below the 50-day SMA.")

        rsi = indicators.get("rsi", 50.0)
        if rsi < 30:
            strengths.append("RSI indicates potentially oversold conditions.")
        elif rsi > 70:
            risks.append("RSI indicates potentially overbought conditions.")
        else:
            strengths.append("RSI remains within a normal trading range.")

        if indicators.get("macd", 0.0) > indicators.get("signal", 0.0):
            strengths.append("MACD is above its signal line.")
        else:
            risks.append("MACD is below its signal line.")

        if indicators.get("volume_ratio", 1.0) > 1:
            strengths.append("Trading volume is above average.")
        else:
            risks.append("Trading volume is below average.")

        upper_band = indicators.get("upper", 0.0)
        lower_band = indicators.get("lower", 0.0)
        if upper_band and current_price > upper_band:
            risks.append("Price is above the upper Bollinger Band.")
        elif lower_band and current_price < lower_band:
            strengths.append("Price is near the lower Bollinger Band.")

        # --------------------------------------------------
        # Build Natural Language Summary
        # --------------------------------------------------

        company_name = quote.get("company_name", symbol)
        currency = quote.get("currency", "USD")
        current_price = quote.get("current_price", current_price)

        summary = (
            f"{company_name} currently has an AI prediction "
            f"of {prediction}. "
            f"The LSTM model probability is "
            f"{lstm_probability:.2%}, while recent news sentiment "
            f"is {news_sentiment}. "
            f"The final confidence is "
            f"{confidence:.2f}%. "
            f"The stock is trading at "
            f"{current_price:.2f} {currency}."
        )

        # --------------------------------------------------
        # Structured Frontend-Ready Payload
        # --------------------------------------------------

        return {
            "symbol": symbol,
            "recommendation": prediction.title(),
            "confidence": round(confidence, 2),
            "summary": summary,
            "price": current_price,
            "currency": currency,
            "strengths": strengths,
            "risks": risks,
            "prediction": prediction,
            "final_probability": final_probability,
            "model": {
                "lstm_probability": lstm_probability,
            },
            "sentiment": {
                "label": news_sentiment,
                "score": news_sentiment_score,
                "article_count": news_count,
                "probability": ml_result.get("news_sentiment_probability", 0.0),
            },
            "technical": {
                "rsi": indicators.get("rsi"),
                "sma50": indicators.get("sma"),
                "macd": indicators.get("macd"),
                "signal": indicators.get("signal"),
                "volume_ratio": indicators.get("volume_ratio"),
            },
        }
