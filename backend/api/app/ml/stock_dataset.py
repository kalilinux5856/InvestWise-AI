import json
from pathlib import Path

import numpy as np
import torch

from torch.utils.data import Dataset
from sklearn.preprocessing import StandardScaler

from app.ml.feature_engineering import FeatureEngineering
from app.ml.scaler_manager import ScalerManager
from app.ml.selected_features import load_selected_features
from app.ml.all_features import ALL_FEATURES


# ==========================================================
# DATASET
# ==========================================================

class StockDataset(Dataset):

    def __init__(self, X, y):

        self.X = torch.tensor(
            X,
            dtype=torch.float32,
        )

        self.y = torch.tensor(
            y,
            dtype=torch.long,
        )

    def __len__(self):
        return len(self.X)

    def __getitem__(self, idx):

        return (
            self.X[idx],
            self.y[idx],
        )


# ==========================================================
# SEQUENCE BUILDER
# ==========================================================

def build_sequences(
    X,
    y,
    sequence_length=60,
):
    """
    Build leakage-safe rolling sequences.

    For target at time t:

        X = [t-60, ..., t-1]
        y = target at t

    The target row itself is NOT included in the input.

    Neutral observations are skipped as prediction targets,
    but they remain inside the historical input window.
    """

    sequences = []
    labels = []

    for i in range(
        sequence_length,
        len(X),
    ):

        # Target must exist
        if np.isnan(y[i]):
            continue

        sequence = X[
            i - sequence_length:i
        ]

        # Safety check
        if np.isnan(sequence).any():
            continue

        sequences.append(sequence)
        labels.append(int(y[i]))

    if not sequences:

        return (
            np.empty(
                (
                    0,
                    sequence_length,
                    X.shape[1],
                ),
                dtype=np.float32,
            ),
            np.empty(
                (0,),
                dtype=np.int64,
            ),
        )

    return (
        np.asarray(
            sequences,
            dtype=np.float32,
        ),
        np.asarray(
            labels,
            dtype=np.int64,
        ),
    )


# ==========================================================
# TARGET BUILDER
# ==========================================================

def create_binary_target(
    df,
    horizon=10,
    threshold=0.03,
):
    """
    Create binary target without deleting neutral rows.

    1 -> future return >= +threshold
    0 -> future return <= -threshold
    NaN -> neutral / unusable target

    IMPORTANT:

    Neutral rows are NOT removed because they may still be
    valid historical observations inside another sequence.
    """

    df = df.copy()

    future_close = (
        df["Close"]
        .shift(-horizon)
    )

    future_return = (
        future_close - df["Close"]
    ) / df["Close"]

    df["Target"] = np.nan

    # BUY / UP
    df.loc[
        future_return >= threshold,
        "Target",
    ] = 1

    # SELL / DOWN
    df.loc[
        future_return <= -threshold,
        "Target",
    ] = 0

    # Remove only rows for which future data does
    # not exist at all.
    df = df.iloc[:-horizon].copy()

    return df

# ==========================================================
# DATASET ARTIFACTS
# ==========================================================

DATASET_VERSION = "v1"

DATASET_DIR = (
    Path(__file__).resolve().parent / "datasets"
)


def save_dataset_artifact(
    X_train,
    y_train,
    X_valid,
    y_valid,
    metadata,
):
    """
    Save the exact processed train/validation arrays
    used by the ML experiment.
    """

    DATASET_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataset_path = (
        DATASET_DIR
        / f"lstm_dataset_{DATASET_VERSION}.npz"
    )

    metadata_path = (
        DATASET_DIR
        / f"lstm_metadata_{DATASET_VERSION}.json"
    )

    np.savez_compressed(
        dataset_path,
        X_train=X_train,
        y_train=y_train,
        X_valid=X_valid,
        y_valid=y_valid,
    )

    with open(
        metadata_path,
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4,
        )

    print(
        f"Saved dataset artifact: "
        f"{dataset_path}"
    )

    print(
        f"Saved dataset metadata: "
        f"{metadata_path}"
    )


def load_dataset_artifact():
    """
    Load the exact dataset used by the experiment.
    """

    dataset_path = (
        DATASET_DIR
        / f"lstm_dataset_{DATASET_VERSION}.npz"
    )

    metadata_path = (
        DATASET_DIR
        / f"lstm_metadata_{DATASET_VERSION}.json"
    )

    if not dataset_path.exists():

        raise FileNotFoundError(
            f"Dataset artifact not found: "
            f"{dataset_path}\n"
            f"Run create_datasets() first."
        )

    if not metadata_path.exists():

        raise FileNotFoundError(
            f"Dataset metadata not found: "
            f"{metadata_path}"
        )

    data = np.load(
        dataset_path
    )

    with open(
        metadata_path,
        "r",
        encoding="utf-8",
    ) as file:

        metadata = json.load(file)

    return (
        data["X_train"],
        data["y_train"],
        data["X_valid"],
        data["y_valid"],
        metadata,
    )

# ==========================================================
# CREATE DATASETS
# ==========================================================

def create_datasets(
    sequence_length=60,
    use_selected_features=True,
    train_ratio=0.80,
    model_type=None,
    horizon=10,
    threshold=0.03,
):
    """
    Leakage-safe time-series dataset creation.

    Pipeline:

        Yahoo Finance
             ↓
        Feature Engineering
             ↓
        Chronological split
             ↓
        Target creation
             ↓
        Fit scaler ONLY on train
             ↓
        Transform train + validation
             ↓
        Build 60-day sequences
             ↓
        PyTorch datasets

    No random split.
    No future information in training features.
    No validation information used to fit scalers.
    """

    scaler_manager = ScalerManager()

    if model_type is None:
        raise ValueError(
            "model_type must be specified as 'lstm' or 'transformer'"
        )

    # ------------------------------------------------------
    # Select features
    # ------------------------------------------------------

    if use_selected_features:

        features = load_selected_features()

    else:

        features = ALL_FEATURES

    print(
        "\nUsing Features:\n"
    )

    print(features)

    print(
        f"\nNumber of features = "
        f"{len(features)}\n"
    )

    # ------------------------------------------------------
    # Determine tickers
    # ------------------------------------------------------

    tickers = [
        "AAPL",
        "MSFT",
        "GOOGL",
        "AMZN",
        "META",
        "NVDA",
        "AMD",
        "TSLA",
        "NFLX",
        "JPM",
        "BAC",
        "GS",
        "V",
        "MA",
        "UNH",
        "XOM",
        "CVX",
        "PEP",
        "KO",
        "MCD",
    ]

    X_train_all = []
    y_train_all = []

    X_valid_all = []
    y_valid_all = []

    # ======================================================
    # PROCESS EACH STOCK
    # ======================================================

    for ticker in tickers:

        print(
            f"Downloading {ticker}"
        )

        try:

            stock = (
                FeatureEngineering.create_features(
                    ticker
                )
            )

        except Exception as exc:

            print(
                f"Skipping {ticker}: {exc}"
            )

            continue

        stock = stock.sort_index().copy()

        # --------------------------------------------------
        # Basic validation
        # --------------------------------------------------

        required_columns = (
            ["Close"] + features
        )

        missing = [
            column
            for column in required_columns
            if column not in stock.columns
        ]

        if missing:

            print(
                f"Skipping {ticker}: "
                f"missing {missing}"
            )

            continue

        # --------------------------------------------------
        # Remove feature NaNs BEFORE splitting
        # --------------------------------------------------

        stock.dropna(
            subset=features,
            inplace=True,
        )

        stock.reset_index(
            drop=False,
            inplace=True,
        )

        # --------------------------------------------------
        # Need enough history
        # --------------------------------------------------

        minimum_required = (
            sequence_length
            + horizon
            + 200
        )

        if len(stock) < minimum_required:

            print(
                f"Skipping {ticker}: "
                f"insufficient data"
            )

            continue

        # ==================================================
        # CHRONOLOGICAL SPLIT
        # ==================================================

        split_index = int(
            len(stock)
            * train_ratio
        )

        train_raw = stock.iloc[
            :split_index
        ].copy()

        valid_raw = stock.iloc[
            split_index:
        ].copy()

        # ==================================================
        # TARGET CREATION
        # ==================================================

        # IMPORTANT:
        #
        # Targets are generated independently inside each
        # split.
        #
        # Therefore a training observation can NEVER use
        # validation prices to determine its label.

        train_raw = create_binary_target(
            train_raw,
            horizon=horizon,
            threshold=threshold,
        )

        valid_raw = create_binary_target(
            valid_raw,
            horizon=horizon,
            threshold=threshold,
        )

        # ==================================================
        # EXTRACT FEATURES
        # ==================================================

        X_train = train_raw[
            features
        ].values

        y_train = train_raw[
            "Target"
        ].values

        X_valid = valid_raw[
            features
        ].values

        y_valid = valid_raw[
            "Target"
        ].values

        # ==================================================
        # SCALE
        # ==================================================

        scaler = StandardScaler()

        # CRITICAL:
        #
        # Fit ONLY on training observations.

        X_train = scaler.fit_transform(
            X_train
        )

        # Validation only gets transformed.
        X_valid = scaler.transform(
            X_valid
        )

        # ==================================================
        # SAVE SCALER
        # ==================================================

        scaler_manager.save(
            ticker,
            scaler,
            model_type,
        )

        # ==================================================
        # BUILD SEQUENCES
        # ==================================================

        X_train_seq, y_train_seq = (
            build_sequences(
                X_train,
                y_train,
                sequence_length,
            )
        )

        X_valid_seq, y_valid_seq = (
            build_sequences(
                X_valid,
                y_valid,
                sequence_length,
            )
        )

        # --------------------------------------------------
        # Skip empty ticker datasets
        # --------------------------------------------------

        if len(X_train_seq) == 0:

            print(
                f"Skipping {ticker}: "
                f"no training sequences"
            )

            continue

        if len(X_valid_seq) == 0:

            print(
                f"Skipping {ticker}: "
                f"no validation sequences"
            )

            continue

        # --------------------------------------------------
        # Store
        # --------------------------------------------------

        X_train_all.append(
            X_train_seq
        )

        y_train_all.append(
            y_train_seq
        )

        X_valid_all.append(
            X_valid_seq
        )

        y_valid_all.append(
            y_valid_seq
        )

    # ======================================================
    # SAFETY CHECK
    # ======================================================

    if not X_train_all:

        raise RuntimeError(
            "No valid training sequences were created."
        )

    if not X_valid_all:

        raise RuntimeError(
            "No valid validation sequences were created."
        )

    # ======================================================
    # COMBINE STOCKS
    # ======================================================

    X_train = np.concatenate(
        X_train_all,
        axis=0,
    )

    y_train = np.concatenate(
        y_train_all,
        axis=0,
    )

    X_valid = np.concatenate(
        X_valid_all,
        axis=0,
    )

    y_valid = np.concatenate(
        y_valid_all,
        axis=0,
    )

    # ======================================================
    # DATASETS
    # ======================================================

    train_dataset = StockDataset(
        X_train,
        y_train,
    )

    valid_dataset = StockDataset(
        X_valid,
        y_valid,
    )

    input_size = (
        X_train.shape[2]
    )

    # ======================================================
    # DIAGNOSTICS
    # ======================================================

    print()

    print(
        "Training sequences :",
        len(train_dataset),
    )

    print(
        "Validation sequences :",
        len(valid_dataset),
    )

    print(
        "Input features :",
        input_size,
    )

    print()

    # ------------------------------------------------------
    # Training distribution
    # ------------------------------------------------------

    print(
        "Training Target Distribution"
    )

    unique, counts = np.unique(
        y_train,
        return_counts=True,
    )

    for cls, count in zip(
        unique,
        counts,
    ):

        print(
            f"Class {cls}: {count}"
        )

    print()

    # ------------------------------------------------------
    # Validation distribution
    # ------------------------------------------------------

    print(
        "Validation Target Distribution"
    )

    unique, counts = np.unique(
        y_valid,
        return_counts=True,
    )

    for cls, count in zip(
        unique,
        counts,
    ):

        print(
            f"Class {cls}: {count}"
        )

    print()

    # ======================================================
    # SAVE SCALERS
    # ======================================================

    scaler_manager.dump()

    print(
        "\nSaved model-specific scalers."
    )

    # ======================================================
    # SAVE DATASET ARTIFACT
    # ======================================================

    metadata = {
        "dataset_version": DATASET_VERSION,
        "model_type": model_type,
        "sequence_length": sequence_length,
        "train_ratio": train_ratio,
        "horizon": horizon,
        "threshold": threshold,
        "use_selected_features": use_selected_features,
        "features": features,
        "input_size": input_size,
        "tickers": tickers,
        "train_sequences": len(train_dataset),
        "validation_sequences": len(valid_dataset),
    }

    save_dataset_artifact(
        X_train=X_train,
        y_train=y_train,
        X_valid=X_valid,
        y_valid=y_valid,
        metadata=metadata,
    )

    print()

    return (
        train_dataset,
        valid_dataset,
        input_size,
    )


# ==========================================================
# LOAD SAVED LSTM DATASET
# ==========================================================

def load_lstm_datasets():
    """
    Load the exact saved LSTM train/validation dataset.

    This does NOT contact Yahoo Finance.
    """

    (
        X_train,
        y_train,
        X_valid,
        y_valid,
        metadata,
    ) = load_dataset_artifact()

    train_dataset = StockDataset(
        X_train,
        y_train,
    )

    valid_dataset = StockDataset(
        X_valid,
        y_valid,
    )

    input_size = X_train.shape[2]

    print(
        "\nLoaded saved LSTM dataset."
    )

    print(
        "Dataset version:",
        metadata["dataset_version"],
    )

    print(
        "Training sequences:",
        len(train_dataset),
    )

    print(
        "Validation sequences:",
        len(valid_dataset),
    )

    print(
        "Input features:",
        input_size,
    )

    return (
        train_dataset,
        valid_dataset,
        input_size,
        metadata,
    )