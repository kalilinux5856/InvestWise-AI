import numpy as np
import torch
import torch.nn as nn

from torch.utils.data import DataLoader
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    f1_score,
    roc_auc_score,
)

from app.ml.stock_dataset import create_datasets
from app.ml.models.lstm import StockLSTM


# --------------------------------------------------
# Device
# --------------------------------------------------

if torch.cuda.is_available():
    device = torch.device("cuda")

elif torch.backends.mps.is_available():
    device = torch.device("mps")

else:
    device = torch.device("cpu")

print(f"\nUsing device: {device}\n")


# --------------------------------------------------
# Dataset
# --------------------------------------------------

train_dataset, valid_dataset, input_size = create_datasets(
    sequence_length=60,
    use_selected_features=True,
    model_type="lstm",
)

train_loader = DataLoader(
    train_dataset,
    batch_size=64,
    shuffle=True,
    drop_last=True,
)

valid_loader = DataLoader(
    valid_dataset,
    batch_size=64,
    shuffle=False,
)


# --------------------------------------------------
# Class Weights
# --------------------------------------------------

train_labels = train_dataset.y.numpy()

weights = compute_class_weight(
    class_weight="balanced",
    classes=np.unique(train_labels),
    y=train_labels,
)

weights = torch.tensor(
    weights,
    dtype=torch.float32,
).to(device)


# --------------------------------------------------
# Model
# --------------------------------------------------

model = StockLSTM(
    input_size=input_size,
    hidden_size=64,
    num_layers=2,
    dropout=0.3,
    num_classes=2,
).to(device)


criterion = nn.CrossEntropyLoss(
    weight=weights
)

optimizer = torch.optim.AdamW(
    model.parameters(),
    lr=1e-4,
    weight_decay=1e-3,
)

scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer,
    mode="max",
    factor=0.5,
    patience=3,
    min_lr=1e-6,
)


# --------------------------------------------------
# Training Settings
# --------------------------------------------------

epochs = 50

best_balanced_accuracy = 0.0

patience = 10

counter = 0


# --------------------------------------------------
# Training Loop
# --------------------------------------------------

for epoch in range(epochs):

    model.train()

    train_loss = 0.0

    for X, y in train_loader:

        X = X.to(device)
        y = y.to(device)

        optimizer.zero_grad()

        output = model(X)

        loss = criterion(
            output,
            y,
        )

        loss.backward()

        torch.nn.utils.clip_grad_norm_(
            model.parameters(),
            max_norm=1.0,
        )

        optimizer.step()

        train_loss += loss.item()

    train_loss /= len(train_loader)

    # --------------------------------------------------
    # Validation
    # --------------------------------------------------

    model.eval()

    validation_loss = 0.0

    predictions = []

    targets = []

    validation_probabilities = []

    with torch.no_grad():

        for X, y in valid_loader:

            X = X.to(device)
            y = y.to(device)

            output = model(X)

            loss = criterion(
                output,
                y,
            )

            validation_loss += loss.item()

            pred = output.argmax(dim=1)

            predictions.extend(
                pred.cpu().numpy()
            )

            targets.extend(
                y.cpu().numpy()
            )

            probabilities = torch.softmax(
                output,
                dim=1,
            )[:, 1]

            validation_probabilities.extend(
                probabilities.cpu().numpy()
            )

    validation_loss /= len(valid_loader)

    validation_probabilities = np.asarray(
        validation_probabilities
    )

    accuracy = accuracy_score(
        targets,
        predictions,
    )

    balanced_accuracy = balanced_accuracy_score(
        targets,
        predictions,
    )

    f1 = f1_score(
        targets,
        predictions,
        average="weighted",
    )

    roc_auc = roc_auc_score(
        targets,
        validation_probabilities,
    )

    scheduler.step(balanced_accuracy)

    current_lr = optimizer.param_groups[0]["lr"]

    print(
        f"Epoch {epoch+1:02d} "
        f"| LR: {current_lr:.6f} "
        f"| Train Loss: {train_loss:.4f} "
        f"| Val Loss: {validation_loss:.4f} "
        f"| Accuracy: {accuracy:.4f} "
        f"| Balanced Acc: {balanced_accuracy:.4f} "
        f"| ROC-AUC: {roc_auc:.4f} "
        f"| Weighted F1: {f1:.4f}"
    )

    # --------------------------------------------------
    # Save Best Model
    # --------------------------------------------------

    if balanced_accuracy > best_balanced_accuracy:

        best_balanced_accuracy = balanced_accuracy

        torch.save(
        {
            "epoch": epoch + 1,
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),

            "best_balanced_accuracy":
                best_balanced_accuracy,

            "best_roc_auc":
                roc_auc,

            "best_f1":
                f1,

            "input_size":
                input_size,

            "hidden_size":
                64,

            "num_layers":
                2,

            "dropout":
                0.3,
        },
        "lstm_model.pth")

        counter = 0

        print("✓ Best model saved.\n")

    else:

        counter += 1

    if counter >= patience:

        print("\nEarly stopping triggered.\n")

        break


# --------------------------------------------------
# Finished
# --------------------------------------------------

print("=" * 50)

print("Training Complete")

print(
    f"Best Balanced Accuracy : "
    f"{best_balanced_accuracy:.4f}"
)

print("=" * 50)