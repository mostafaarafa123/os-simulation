"""Member 5 - AI bonus for the files service.

Idea:  Model predicts the next file to be opened and preloads it into a cache
Proof: Cache hit rate vs a plain LRU cache (AI off vs AI on, shown as a bar chart in the GUI tab)

TODO (Member 5):
  [ ] generate_dataset(): record/generate training data inside the simulation
  [ ] train(): fit a scikit-learn model and save_model(model, MODEL_NAME)
  [ ] predict(): load_model(MODEL_NAME) once and use it in the service when ai_enabled
  [ ] compare(): same workload with AI off and on -> numbers for the chart
"""
from ai.common import load_model, save_model

MODEL_NAME = "files"


def generate_dataset(n=1000):
    raise NotImplementedError("TODO Member 5")


def train():
    raise NotImplementedError("TODO Member 5")


def predict(features):
    raise NotImplementedError("TODO Member 5")


def compare():
    raise NotImplementedError("TODO Member 5")


if __name__ == "__main__":
    train()
