from xgboost import XGBClassifier
import pandas as pd
from pathlib import Path
from app.ml.preprocessing import DataPreprocessor
import matplotlib.pyplot as plt
from sklearn.feature_selection import RFE
from app.ml.data_loader import load_market_dataset

OUTPUT_DIR = Path(__file__).resolve().parent
NUM_SELECTED_FEATURES = 12

df = load_market_dataset()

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
    "SMA_Cross",
    "EMA_SMA_Diff",
    "Volatility_Regime"
]

X, y = DataPreprocessor.preprocess(
    df,
    features,
    fit=True
)

print("\nTarget Distribution\n")

print(pd.Series(y).value_counts())

print("\nPercentage\n")

print(pd.Series(y).value_counts(normalize=True))

model = XGBClassifier(
    n_estimators=500,
    learning_rate=0.01,
    max_depth=5,
    subsample=0.8,
    colsample_bytree=0.8,
    random_state=42,
    eval_metric="logloss",
)

model.fit(
    X,
    y
)


importance = pd.DataFrame(
    {
        "Feature": features,
        "Importance": model.feature_importances_
    }
)


importance = importance.sort_values(
    by="Importance",
    ascending=False
)


# ----------------------------------------------------
# Normalize Feature Importances
# ----------------------------------------------------

importance["Importance"] /= importance["Importance"].sum()

importance = importance.sort_values(
    by="Importance",
    ascending=False,
).reset_index(drop=True)

# ----------------------------------------------------
# Save Feature Importance CSV
# ----------------------------------------------------

importance.to_csv(
    OUTPUT_DIR / "feature_importance.csv",
    index=False,
)

# ----------------------------------------------------
# Recursive Feature Elimination (RFE)
# ----------------------------------------------------

selector = RFE(
    estimator=XGBClassifier(
        n_estimators=300,
        random_state=42,
        eval_metric="logloss",
    ),
    n_features_to_select=NUM_SELECTED_FEATURES,
    step=1,
)

selector.fit(X, y)

selected_features = [
    feature
    for feature, keep in zip(
        features,
        selector.support_,
    )
    if keep
]

# ----------------------------------------------------
# Save Selected Features
# ----------------------------------------------------
pd.DataFrame(
    {"Feature": selected_features}
).to_csv(
    OUTPUT_DIR / "selected_features.csv",
    index=False,
)

# ----------------------------------------------------
# Display Results
# ----------------------------------------------------

print("\nSelected Features\n")

for feature in selected_features:
    print(feature)

print(
    f"\nSelected {len(selected_features)} features."
)

print(
    f"\nSaved selected features to:\n"
    f"{OUTPUT_DIR / 'selected_features.csv'}"
)

# ----------------------------------------------------
# Plot Feature Importance
# ----------------------------------------------------

plt.figure(figsize=(10, 8))

plt.barh(
    importance["Feature"],
    importance["Importance"]
)

plt.gca().invert_yaxis()

plt.xlabel("Normalized Importance")
plt.ylabel("Feature")
plt.title("XGBoost Feature Importance")

plt.tight_layout()

plt.savefig(
    OUTPUT_DIR / "feature_importance.png",
    dpi=300,
    bbox_inches="tight",
)

plt.show()