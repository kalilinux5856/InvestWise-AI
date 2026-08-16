from pathlib import Path
import joblib


class ScalerManager:

    def __init__(self):
        self.base = (
            Path(__file__).resolve().parent / "models"
        )

        self.base.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.scalers = {}

    def save(
        self,
        ticker,
        scaler,
        model_type,
    ):
        """
        Store a scaler separately for each model.

        Example:
        scalers["AAPL"]["lstm"]
        scalers["AAPL"]["transformer"]
        """

        if ticker not in self.scalers:
            self.scalers[ticker] = {}

        self.scalers[ticker][model_type] = scaler

    def dump(self):

        joblib.dump(
            self.scalers,
            self.base / "scaler.pkl",
        )

    def load(self):

        path = self.base / "scaler.pkl"

        if not path.exists():
            raise FileNotFoundError(
                f"Scaler file not found: {path}"
            )

        self.scalers = joblib.load(path)

    def get(
        self,
        ticker,
        model_type,
    ):
        """
        Get the scaler for a specific ticker
        and model.
        """

        if ticker not in self.scalers:
            raise KeyError(
                f"No scaler found for ticker: {ticker}"
            )

        if model_type not in self.scalers[ticker]:
            raise KeyError(
                f"No {model_type} scaler found "
                f"for ticker: {ticker}"
            )

        return self.scalers[ticker][model_type]