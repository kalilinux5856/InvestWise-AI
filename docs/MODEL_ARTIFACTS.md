# Model artifacts

The running API requires these small repository artifacts:

- `backend/api/lstm_model.pth` — trained LSTM checkpoint.
- `backend/api/app/ml/selected_features.csv` — model input feature order.
- `backend/api/app/ml/models/scaler.pkl` — saved feature scaler.

They are intentionally versioned because they are below normal Git size limits and make local/Docker inference reproducible. Generated training datasets, experiment snapshots, charts, and market-sentiment cache files are ignored.

FinBERT is provided by the Transformers ecosystem and is fetched on first run into the host/container cache. A deployment that cannot access the network should build an image with the model pre-downloaded or mount a populated Hugging Face cache.
