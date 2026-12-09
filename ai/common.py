"""Save and load trained models for every member's AI module.

    from ai.common import save_model, load_model
    save_model(model, "memory")          # writes ai/models/memory.joblib
    model = load_model("memory")         # None if it is not trained yet
"""
from pathlib import Path

import joblib

MODELS_DIR = Path(__file__).resolve().parent / "models"


def save_model(model, name):
    MODELS_DIR.mkdir(exist_ok=True)
    joblib.dump(model, MODELS_DIR / f"{name}.joblib")


def load_model(name):
    path = MODELS_DIR / f"{name}.joblib"
    if not path.exists():
        return None
    return joblib.load(path)
