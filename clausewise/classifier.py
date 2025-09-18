from typing import List
import os

_MODEL = None
_ZERO_SHOT = None
_DEFAULT_LABELS = [
    "NDA",
    "Lease",
    "Employment Contract",
    "Service Agreement",
    "Sales Contract",
    "Consulting Agreement",
]


def _load_trained_model():
    from joblib import load
    model_path = os.path.join(os.path.dirname(__file__), "model.joblib")
    if os.path.exists(model_path):
        return load(model_path)
    return None


def _load_zero_shot():
    from transformers import pipeline
    return pipeline("zero-shot-classification", model="facebook/bart-large-mnli")


def _ensure_models():
    global _MODEL, _ZERO_SHOT
    if _MODEL is None and _ZERO_SHOT is None:
        _MODEL = _load_trained_model()
        if _MODEL is None:
            _ZERO_SHOT = _load_zero_shot()


def classify(text: str, candidate_labels: List[str] = None) -> str:
    if not text:
        return "Unknown"
    _ensure_models()
    labels = candidate_labels or _DEFAULT_LABELS
    if _MODEL is not None:
        # sklearn pipeline with predict
        return str(_MODEL.predict([text])[0])
    # zero-shot
    res = _ZERO_SHOT(text, labels)
    scores = dict(zip(res["labels"], res["scores"]))
    return max(scores, key=scores.get)
