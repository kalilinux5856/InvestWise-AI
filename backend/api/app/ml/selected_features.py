from pathlib import Path
import pandas as pd


def load_selected_features():
    file = Path(__file__).parent / "selected_features.csv"

    if not file.exists():
        raise FileNotFoundError(
            f"{file} not found. Run feature_importance.py first."
        )

    df = pd.read_csv(file)

    return df["Feature"].tolist()