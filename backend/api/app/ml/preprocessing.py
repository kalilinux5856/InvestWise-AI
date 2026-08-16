import pandas as pd

from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline


class DataPreprocessor:


    @staticmethod
    def preprocess(
        df,
        features,
        fit=True,
    ):

        X = df[features]

        y = df["Target"]


        # handle missing values
        X = (
            X
            .ffill()
            .bfill()
        )


        if fit:

            scaler = StandardScaler()

            X_scaled = scaler.fit_transform(
                X
            )

            return X_scaled, y


        return X, y