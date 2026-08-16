from __future__ import annotations

import torch
from transformers import (
    AutoModelForSequenceClassification,
    AutoTokenizer,
)


class FinBERTModel:
    """
    Loads FinBERT once and provides batched inference.
    """

    MODEL_NAME = "ProsusAI/finbert"

    def __init__(self):

        self.device = (
            torch.device("mps")
            if torch.backends.mps.is_available()
            else torch.device("cpu")
        )

        print(
            f"Loading FinBERT on {self.device}"
        )

        self.tokenizer = (
            AutoTokenizer.from_pretrained(
                self.MODEL_NAME
            )
        )

        self.model = (
            AutoModelForSequenceClassification
            .from_pretrained(
                self.MODEL_NAME
            )
            .to(self.device)
        )

        self.model.eval()

        self.labels = [
            "positive",
            "negative",
            "neutral",
        ]

    def analyze(
        self,
        headlines: list[str] | str,
    ) -> list[dict] | dict:
        """
        Run FinBERT inference on a batch of headlines or a single headline string.
        """
        is_single = isinstance(headlines, str)
        if is_single:
            headlines = [headlines]

        if not headlines:
            return [] if not is_single else {}

        inputs = self.tokenizer(
            headlines,
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors="pt",
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        with torch.no_grad():

            outputs = self.model(
                **inputs
            )

            probabilities = torch.softmax(
                outputs.logits,
                dim=1,
            )

        results = []

        for headline, probs in zip(
            headlines,
            probabilities,
        ):

            probs = probs.cpu().numpy()

            positive = float(probs[0])
            negative = float(probs[1])
            neutral = float(probs[2])

            sentiment_score = (
                positive - negative
            )

            if sentiment_score > 0.05:
                sentiment = "positive"
            elif sentiment_score < -0.05:
                sentiment = "negative"
            else:
                sentiment = "neutral"

            results.append(
                {
                    "headline": headline,
                    "positive": positive,
                    "negative": negative,
                    "neutral": neutral,
                    "sentiment": sentiment,
                    "sentiment_score": sentiment_score,
                }
            )

        return results[0] if is_single else results

    def predict(
        self,
        headlines: list[str] | str,
    ) -> list[dict] | dict:
        """
        Alias for analyze to ensure full method compatibility.
        """
        return self.analyze(headlines)