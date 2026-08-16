import yfinance as yf


class MarketData:

    @staticmethod
    def load(period="10y"):

        market = yf.download(
            "^GSPC",
            period=period,
            progress=False,
        )

        market["Market Return"] = (
            market["Close"].pct_change()
        )

        vix = yf.download(
            "^VIX",
            period=period,
            progress=False,
        )

        treasury = yf.download(
            "^TNX",
            period=period,
            progress=False,
        )

        return {
            "market": market,
            "vix": vix,
            "treasury": treasury,
        }