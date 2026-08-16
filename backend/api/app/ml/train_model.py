from pathlib import Path
import joblib
from app.ml.preprocessing import DataPreprocessor
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from app.ml.evaluate import ModelEvaluator
from app.ml.feature_engineering import FeatureEngineering
from sklearn.model_selection import TimeSeriesSplit
from app.ml.pca import PCAProcessor

df = FeatureEngineering.create_dataset("AAPL")

print(df.columns)
print(df.shape)

features = [
    "Return",
    "SMA20",
    "SMA50",
    "EMA20",
    "RSI",
    "MACD",
    "Signal",
    "UpperBand",
    "LowerBand",
    "Volatility",
    "Volume",
    "Volume Change",
    "High-Low Spread",
    "Open-Close Spread",
    "Day of Week",
    "Month",
    "Market Index Return",
    "VIX",
    "Market Volatility",
    "Return_Lag_1",
    "Return_Lag_2",
    "Return_Lag_3",
    "Return_Lag_5",
    "Return_Lag_10",
    "Momentum",
    "Volatility_Regime",
]

X, y = DataPreprocessor.preprocess(
    df,
    features,
    fit=True,
)


X, pca = PCAProcessor.apply(
    X
)

# Initialize TimeSeriesSplit
tscv = TimeSeriesSplit(n_splits=5)

model = RandomForestClassifier(
    n_estimators=300,
    random_state=42,
)

for fold, (train_index, test_index) in enumerate(tscv.split(X)):
    X_train, X_test = X[train_index], X[test_index]
    y_train, y_test = y.iloc[train_index], y.iloc[test_index]

    # Train model on the chronological training chunk
    model.fit(X_train, y_train)

    # Evaluate on the subsequent test chunk
    results = ModelEvaluator.evaluate(
        model,
        X_test,
        y_test,
    )

    print(f"--- Fold {fold + 1} Results ---")
    for key, value in results.items():
        print(key, ":", value)
    print()

    print(df.columns)
    print(df.tail())