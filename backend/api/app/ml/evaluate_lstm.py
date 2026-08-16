import numpy as np
import torch

from torch.utils.data import DataLoader

from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report,
)

from app.ml.stock_dataset import load_lstm_datasets
from app.ml.models.lstm import StockLSTM


# ==========================================================
# DEVICE
# ==========================================================

if torch.cuda.is_available():
    device = torch.device("cuda")

elif torch.backends.mps.is_available():
    device = torch.device("mps")

else:
    device = torch.device("cpu")

print(f"\nUsing device: {device}\n")


# ==========================================================
# LOAD DATASET
# ==========================================================

(
    train_dataset,
    valid_dataset,
    input_size,
    metadata,
) = load_lstm_datasets()

print(
    "\nValidation sequences:",
    len(valid_dataset),
)

print(
    "Input features:",
    input_size,
)

valid_loader = DataLoader(
    valid_dataset,
    batch_size=256,
    shuffle=False,
)


# ==========================================================
# LOAD BEST LSTM
# ==========================================================

checkpoint = torch.load(
    "lstm_model.pth",
    map_location=device,
)

model = StockLSTM(
    input_size=input_size,
    hidden_size=64,
    num_layers=2,
    dropout=0.3,
    num_classes=2,
).to(device)

model.load_state_dict(
    checkpoint["model_state_dict"]
)

model.eval()


# ==========================================================
# RUN MODEL & COLLECT PROBABILITIES
# ==========================================================

predicted_probabilities = []
targets = []

with torch.no_grad():

    for X, y in valid_loader:

        X = X.to(device)
        y = y.to(device)

        output = model(X)

        probabilities = torch.softmax(
            output,
            dim=1,
        )[:, 1]

        predicted_probabilities.extend(
            probabilities.cpu().numpy()
        )

        targets.extend(
            y.cpu().numpy()
        )


probabilities = np.asarray(
    predicted_probabilities
)

targets = np.asarray(
    targets
)

# ==========================================================
# PROBABILITY DISTRIBUTION
# ==========================================================

print()
print("=" * 70)
print("PROBABILITY DISTRIBUTION")
print("=" * 70)

print(
    f"Min probability : {probabilities.min():.4f}"
)

print(
    f"Max probability : {probabilities.max():.4f}"
)

print(
    f"Mean probability: {probabilities.mean():.4f}"
)

print(
    f"Median probability: "
    f"{np.median(probabilities):.4f}"
)

print()

percentiles = [
    1,
    5,
    10,
    25,
    50,
    75,
    90,
    95,
    99,
]

for percentile in percentiles:

    print(
        f"P{percentile:02d}: "
        f"{np.percentile(probabilities, percentile):.4f}"
    )

print()
print("Probability bins:")

bins = np.arange(
    0.0,
    1.01,
    0.05,
)

hist, edges = np.histogram(
    probabilities,
    bins=bins,
)

for i in range(len(hist)):

    print(
        f"{edges[i]:.2f} - "
        f"{edges[i + 1]:.2f}: "
        f"{hist[i]}"
    )

# ==========================================================
# PROBABILITY METRICS
# ==========================================================

roc_auc = roc_auc_score(
    targets,
    probabilities,
)

pr_auc = average_precision_score(
    targets,
    probabilities,
)

print(
    f"\nROC-AUC: {roc_auc:.4f}"
)

print(
    f"PR-AUC: {pr_auc:.4f}"
)


# ==========================================================
# THRESHOLD ANALYSIS
# ==========================================================

print()
print("=" * 70)
print("THRESHOLD ANALYSIS")
print("=" * 70)

threshold_results = []

for threshold in np.arange(
    0.20,
    0.81,
    0.05,
):

    predictions = (
        probabilities >= threshold
    ).astype(int)

    accuracy = accuracy_score(
        targets,
        predictions,
    )

    balanced_accuracy = (
        balanced_accuracy_score(
            targets,
            predictions,
        )
    )

    precision = precision_score(
        targets,
        predictions,
        zero_division=0,
    )

    recall = recall_score(
        targets,
        predictions,
        zero_division=0,
    )

    f1 = f1_score(
        targets,
        predictions,
        zero_division=0,
    )

    threshold_results.append(
        (
            threshold,
            accuracy,
            balanced_accuracy,
            precision,
            recall,
            f1,
        )
    )

    print(
        f"Threshold: {threshold:.2f} "
        f"| Accuracy: {accuracy:.4f} "
        f"| Balanced Acc: {balanced_accuracy:.4f} "
        f"| Precision: {precision:.4f} "
        f"| Recall: {recall:.4f} "
        f"| F1: {f1:.4f}"
    )


# ==========================================================
# BEST THRESHOLD
# ==========================================================

best_threshold = max(
    threshold_results,
    key=lambda x: x[2],
)

print()
print(
    "Best threshold by Balanced Accuracy:"
)

print(
    f"Threshold: {best_threshold[0]:.2f}"
)

print(
    f"Accuracy: {best_threshold[1]:.4f}"
)

print(
    f"Balanced Accuracy: "
    f"{best_threshold[2]:.4f}"
)

print(
    f"Precision: {best_threshold[3]:.4f}"
)

print(
    f"Recall: {best_threshold[4]:.4f}"
)

print(
    f"F1: {best_threshold[5]:.4f}"
)


# ==========================================================
# LSTM METRICS
# DEFAULT THRESHOLD = 0.50
# ==========================================================

default_predictions = (
    probabilities >= 0.50
).astype(int)

print()
print("=" * 60)
print(
    "LSTM VALIDATION RESULTS "
    "(Default Threshold = 0.50)"
)
print("=" * 60)

print(
    "\nAccuracy:",
    accuracy_score(
        targets,
        default_predictions,
    ),
)

print(
    "Weighted F1:",
    f1_score(
        targets,
        default_predictions,
        average="weighted",
    ),
)

print(
    "Balanced Accuracy:",
    balanced_accuracy_score(
        targets,
        default_predictions,
    ),
)

print("\nClassification Report:")

print(
    classification_report(
        targets,
        default_predictions,
        target_names=[
            "Class 0",
            "Class 1",
        ],
        digits=4,
        zero_division=0,
    )
)

print("Confusion Matrix:")

print(
    confusion_matrix(
        targets,
        default_predictions,
    )
)


# ==========================================================
# MAJORITY CLASS BASELINE
# ==========================================================

majority_class = np.bincount(
    targets
).argmax()

majority_predictions = np.full(
    len(targets),
    majority_class,
)

print()
print("=" * 60)
print("MAJORITY CLASS BASELINE")
print("=" * 60)

print(
    "\nMajority class:",
    majority_class,
)

print(
    "Accuracy:",
    accuracy_score(
        targets,
        majority_predictions,
    ),
)

print(
    "Weighted F1:",
    f1_score(
        targets,
        majority_predictions,
        average="weighted",
        zero_division=0,
    ),
)

print(
    "Balanced Accuracy:",
    balanced_accuracy_score(
        targets,
        majority_predictions,
    ),
)

print("\nClassification Report:")

print(
    classification_report(
        targets,
        majority_predictions,
        target_names=[
            "Class 0",
            "Class 1",
        ],
        digits=4,
        zero_division=0,
    )
)

print("Confusion Matrix:")

print(
    confusion_matrix(
        targets,
        majority_predictions,
    )
)