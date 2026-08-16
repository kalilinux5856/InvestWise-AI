import torch
import torch.nn as nn


class StockLSTM(nn.Module):

    def __init__(
        self,
        input_size,
        hidden_size=64,
        num_layers=2,
        dropout=0.2,
        num_classes=2,
    ):

        super().__init__()

        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0.0,
            batch_first=True,
        )

        self.classifier = nn.Sequential(

            nn.Linear(
                hidden_size,
                32,
            ),

            nn.ReLU(),

            nn.Dropout(dropout),

            nn.Linear(
                32,
                num_classes,
            )

        )

    def forward(self, x):

        # x shape: (batch_size, seq_len, input_size)
        lstm_out, (hn, cn) = self.lstm(x)

        # Take the output of the last time step
        last_step_out = lstm_out[:, -1, :]

        return self.classifier(last_step_out)