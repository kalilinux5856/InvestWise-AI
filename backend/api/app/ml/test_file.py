import torch

ckpt = torch.load("lstm_model.pth", map_location="cpu")

for k, v in ckpt["model_state_dict"].items():
    if "lstm" in k:
        print(k, v.shape)