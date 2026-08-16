import yfinance as yf


class MarketService:

    @staticmethod
    async def get_quote(symbol: str):

        ticker = yf.Ticker(symbol.upper())

        info = ticker.info

        current = info.get("currentPrice")
        previous = info.get("previousClose")

        if current is None or previous is None:
            raise ValueError("Unable to fetch stock data")

        change = current - previous
        percent = (change / previous) * 100

        return {
            "symbol": symbol.upper(),
            "company_name": info.get("longName"),
            "current_price": current,
            "previous_close": previous,
            "change": change,
            "change_percent": percent,
            "currency": info.get("currency"),
        }

    @staticmethod
    async def get_history(
        symbol: str,
        period: str = "6mo",
    ):

        ticker = yf.Ticker(symbol.upper())

        history = ticker.history(period=period)

        if history.empty:
            raise ValueError("No historical data found")

        prices = []

        for date, row in history.iterrows():

            prices.append(
                {
                    "date": date.to_pydatetime(),
                    "close": float(row["Close"]),
                }
            )

        return {
            "symbol": symbol.upper(),
            "history": prices,
        }
