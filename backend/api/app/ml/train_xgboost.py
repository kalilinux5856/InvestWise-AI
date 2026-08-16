from xgboost import XGBClassifier

from sklearn.model_selection import TimeSeriesSplit

from app.ml.feature_engineering import FeatureEngineering
from app.ml.preprocessing import DataPreprocessor
from app.ml.evaluate import ModelEvaluator


# ----------------------------
# Load dataset
# ----------------------------

df = FeatureEngineering.create_dataset(
    "AAPL"
)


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

print(y.unique())
print(y.value_counts())


# ----------------------------
# Time Series CV
# ----------------------------

tscv = TimeSeriesSplit(
    n_splits=5
)



# ----------------------------
# XGBoost Model
# ----------------------------

model = XGBClassifier(

    n_estimators=300,

    learning_rate=0.03,

    max_depth=4,

    subsample=0.8,

    colsample_bytree=0.8,

    random_state=42,

    eval_metric="logloss"

)


# ----------------------------
# Training
# ----------------------------

for fold, (train_index, test_index) in enumerate(
    tscv.split(X)
):

    X_train = X[train_index]
    X_test = X[test_index]


    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]


    model.fit(
        X_train,
        y_train
    )


    results = ModelEvaluator.evaluate(
        model,
        X_test,
        y_test
    )


    print(
        f"\n--- Fold {fold+1} Results ---"
    )


    for key,value in results.items():

        print(
            key,
            ":",
            value
        )