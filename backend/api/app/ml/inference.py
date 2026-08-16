import numpy as np
import torch
from sklearn.preprocessing import StandardScaler

from app.ml.models.lstm import StockLSTM
from app.ml.feature_engineering import FeatureEngineering
from app.ml.scaler_manager import ScalerManager
from app.ml.selected_features import load_selected_features
from app.ml.news_sentiment import NewsSentiment


# ============================================================
# DEVICE
# ============================================================

if torch.cuda.is_available():
    device = torch.device("cuda")

elif torch.backends.mps.is_available():
    device = torch.device("mps")

else:
    device = torch.device("cpu")

print(f"Using device: {device}")


# ============================================================
# CONSTANTS
# ============================================================

SEQUENCE_LENGTH = 60

BUY_THRESHOLD = 0.60
SELL_THRESHOLD = 0.40

# News sentiment contribution
SENTIMENT_WEIGHT = 0.40
MODEL_WEIGHT = 1.0 - SENTIMENT_WEIGHT


# ============================================================
# LOAD SCALERS
# ============================================================

scaler_manager = ScalerManager()
scaler_manager.load()


# ============================================================
# LOAD FEATURES
# ============================================================

selected_features = load_selected_features()

print(
    f"Using {len(selected_features)} selected features"
)


# ============================================================
# LOAD LSTM MODEL
# ============================================================

lstm_checkpoint = torch.load(
    "lstm_model.pth",
    map_location=device,
)


lstm = StockLSTM(
    input_size=len(selected_features),
    hidden_size=64,
    num_layers=2,
    dropout=0.3,
    num_classes=2,
).to(device)


lstm.load_state_dict(
    lstm_checkpoint["model_state_dict"]
)

lstm.eval()

print("LSTM model loaded")


# ============================================================
# LOAD FINBERT
# ============================================================

sentiment_engine = NewsSentiment()


# ============================================================
# PREPARE LSTM SEQUENCE
# ============================================================

def prepare_sequence(
    ticker: str,
):
    """
    Prepare the latest 60 observations
    for the LSTM.

    Pipeline:

        Yahoo Finance
             ↓
        Feature Engineering
             ↓
        Selected Features
             ↓
        Saved LSTM Scaler
             ↓
        Latest 60 observations
             ↓
        PyTorch Tensor
    """

    ticker = ticker.upper().strip()

    df = FeatureEngineering.create_features(
        ticker
    )

    if df.empty:
        raise ValueError(
            f"No feature data available for {ticker}"
        )

    X = df[
        selected_features
    ].values

    try:
        scaler = scaler_manager.get(
            ticker,
            "lstm",
        )
    except KeyError:
        # The LSTM was trained using stationary features, so it can evaluate
        # any Yahoo Finance ticker with sufficient history. A saved scaler is
        # only available for training symbols; for a new symbol, fit a
        # request-local scaler from its downloaded historical feature set.
        scaler = StandardScaler().fit(X)

    X = scaler.transform(
        X
    )

    if len(X) < SEQUENCE_LENGTH:
        raise ValueError(
            f"Not enough historical data for {ticker}. "
            f"Required: {SEQUENCE_LENGTH}, "
            f"Available: {len(X)}"
        )

    X = X[
        -SEQUENCE_LENGTH:
    ]

    X = torch.tensor(
        X,
        dtype=torch.float32,
    )

    # Add batch dimension
    #
    # [60, features]
    #
    # becomes
    #
    # [1, 60, features]

    X = X.unsqueeze(0)

    return X.to(device)


# ============================================================
# PREDICT STOCK
# ============================================================

def predict_stock(
    ticker: str,
):
    """
    Complete InvestWise AI prediction.

    LSTM:
        Historical market data

    FinBERT:
        Recent financial news

    Final:
        Weighted combination
    """

    ticker = ticker.upper().strip()

    if not ticker:
        raise ValueError(
            "Ticker cannot be empty"
        )


    # ========================================================
    # LSTM PREDICTION
    # ========================================================

    lstm_input = prepare_sequence(
        ticker
    )

    with torch.no_grad():

        logits = lstm(
            lstm_input
        )

        probabilities = torch.softmax(
            logits,
            dim=1,
        )

    # Class 1 = BUY / positive direction
    lstm_probability = (
        probabilities[0, 1]
        .item()
    )


    # ========================================================
    # NEWS SENTIMENT
    # ========================================================

    sentiment_result = (
        sentiment_engine.analyze_stock(
            ticker,
            limit=5,
        )
    )

    sentiment_score = float(
        sentiment_result.get(
            "sentiment_score",
            0.0,
        )
    )


    # ========================================================
    # SENTIMENT → PROBABILITY
    # ========================================================

    # FinBERT:
    #
    # -1 = strongly negative
    #  0 = neutral
    # +1 = strongly positive
    #
    # Convert:
    #
    # -1 → 0
    #  0 → 0.5
    # +1 → 1

    sentiment_probability = (
        sentiment_score + 1.0
    ) / 2.0

    sentiment_probability = float(
        np.clip(
            sentiment_probability,
            0.0,
            1.0,
        )
    )


    # ========================================================
    # FINAL AI SCORE
    # ========================================================

    final_probability = (
        MODEL_WEIGHT * lstm_probability
        +
        SENTIMENT_WEIGHT * sentiment_probability
    )


    # ========================================================
    # FINAL DECISION
    # ========================================================

    if final_probability >= BUY_THRESHOLD:

        prediction = "BUY"

    elif final_probability <= SELL_THRESHOLD:

        prediction = "SELL"

    else:

        prediction = "HOLD"


    # ========================================================
    # CONFIDENCE
    # ========================================================

    confidence = max(
        final_probability,
        1.0 - final_probability,
    )


    # ========================================================
    # RESULT
    # ========================================================

    return {

        "ticker": ticker,

        "prediction": prediction,

        "confidence": round(
            confidence,
            4,
        ),

        # -------------------------
        # LSTM
        # -------------------------

        "lstm_probability": round(
            lstm_probability,
            4,
        ),

        # -------------------------
        # News
        # -------------------------

        "news_sentiment": (
            sentiment_result[
                "sentiment"
            ]
        ),

        "news_sentiment_score": round(
            sentiment_score,
            4,
        ),

        "news_sentiment_probability": round(
            sentiment_probability,
            4,
        ),

        "news_count": (
            sentiment_result[
                "news_count"
            ]
        ),

        # -------------------------
        # Final
        # -------------------------

        "final_probability": round(
            final_probability,
            4,
        ),

        "model_weight": MODEL_WEIGHT,

        "sentiment_weight": SENTIMENT_WEIGHT,
    }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    result = predict_stock(
        "AAPL"
    )

    print()
    print("=" * 70)
    print("INVESTWISE AI PREDICTION")
    print("=" * 70)

    for key, value in result.items():

        print(
            f"{key}: {value}"
        )

    print("=" * 70)
