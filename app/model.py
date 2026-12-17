"""German sentiment model (Hugging Face transformers), loaded lazily and cached."""
import os
from functools import lru_cache
from typing import Dict, List

MODEL_NAME = os.getenv("MODEL_NAME", "oliverguhr/german-sentiment-bert")
MAX_LENGTH = 512  # BERT input limit, longer texts are truncated


@lru_cache(maxsize=1)
def get_classifier():
    """Load the pipeline once per process (first request), then reuse it."""
    from transformers import pipeline

    return pipeline("text-classification", model=MODEL_NAME, truncation=True, max_length=MAX_LENGTH)


def is_loaded() -> bool:
    return get_classifier.cache_info().currsize > 0


class SentimentModel:
    """Thin wrapper so the API can be tested with a fake model."""

    name = MODEL_NAME

    def predict_batch(self, texts: List[str]) -> List[Dict]:
        results = get_classifier()(texts)
        return [{"label": r["label"].lower(), "score": round(float(r["score"]), 4)} for r in results]


def predict_sentiment(text: str) -> Dict:
    return SentimentModel().predict_batch([text])[0]
