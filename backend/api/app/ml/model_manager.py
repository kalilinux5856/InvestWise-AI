from pathlib import Path

import torch

from app.ml.models.lstm import StockLSTM
from app.ml.models.transformer import StockTransformer


class ModelManager:

    def __init__(self):

        self.device = self._get_device()

        self.lstm = None
        self.transformer = None

        self.load_models()

    def _get_device(self):

        if torch.cuda.is_available():
            return torch.device("cuda")

        if torch.backends.mps.is_available():
            return torch.device("mps")

        return torch.device("cpu")

    def load_models(self):

        base = Path(__file__).resolve().parent

        lstm_checkpoint = torch.load(
            base / "lstm_model.pth",
            map_location=self.device,
        )

        transformer_checkpoint = torch.load(
            base / "transformer_model.pth",
            map_location=self.device,
        )

        input_size = lstm_checkpoint["input_size"]

        self.lstm = StockLSTM(
            input_size=input_size,
            hidden_size=64,
            num_layers=2,
            dropout=0.3,
            num_classes=2,
        )

        self.lstm.load_state_dict(
            lstm_checkpoint["model_state_dict"]
        )

        self.lstm.to(self.device)
        self.lstm.eval()

        self.transformer = StockTransformer(
            input_size=input_size
        )

        self.transformer.load_state_dict(
            transformer_checkpoint["model_state_dict"]
        )

        self.transformer.to(self.device)
        self.transformer.eval()

        print("✓ LSTM Loaded")
        print("✓ Transformer Loaded")