"""Member 4 - AI bonus for the memory service.

Idea:  Classifier picks First, Best or Worst fit from the workload's request pattern
Proof: Rejected requests and fragmentation (AI off vs AI on, shown as a bar chart in the GUI tab)

TODO (Member 4):
  [ ] generate_dataset(): record/generate training data inside the simulation
  [ ] train(): fit a scikit-learn model and save_model(model, MODEL_NAME)
  [ ] predict(): load_model(MODEL_NAME) once and use it in the service when ai_enabled
  [ ] compare(): same workload with AI off and on -> numbers for the chart
"""
from ai.common import load_model, save_model

MODEL_NAME = "memory"


def generate_dataset(n=1000):
    raise NotImplementedError("TODO Member 4")


def train():
    raise NotImplementedError("TODO Member 4")


def predict(features):
    raise NotImplementedError("TODO Member 4")


def compare():
    raise NotImplementedError("TODO Member 4")


if __name__ == "__main__":
    train()
