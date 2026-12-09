"""Member 2 - AI bonus for the sync service.

Idea:  Classifier predicts deadlock risk from the lock state (locks held, locks waited on, waiting threads); a risky acquire is delayed
Proof: Deadlocks per 100 runs (AI off vs AI on, shown as a bar chart in the GUI tab)

TODO (Member 2):
  [ ] generate_dataset(): record/generate training data inside the simulation
  [ ] train(): fit a scikit-learn model and save_model(model, MODEL_NAME)
  [ ] predict(): load_model(MODEL_NAME) once and use it in the service when ai_enabled
  [ ] compare(): same workload with AI off and on -> numbers for the chart
"""
from ai.common import load_model, save_model

MODEL_NAME = "sync"


def generate_dataset(n=1000):
    raise NotImplementedError("TODO Member 2")


def train():
    raise NotImplementedError("TODO Member 2")


def predict(features):
    raise NotImplementedError("TODO Member 2")


def compare():
    raise NotImplementedError("TODO Member 2")


if __name__ == "__main__":
    train()
