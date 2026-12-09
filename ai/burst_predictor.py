"""Member 1 - AI bonus for the scheduler service.

Idea:  Regression model predicts each process's burst time; SJF orders by the prediction instead of exponential averaging
Proof: Average waiting time (AI off vs AI on, shown as a bar chart in the GUI tab)

TODO (Member 1):
  [ ] generate_dataset(): record/generate training data inside the simulation
  [ ] train(): fit a scikit-learn model and save_model(model, MODEL_NAME)
  [ ] predict(): load_model(MODEL_NAME) once and use it in the service when ai_enabled
  [ ] compare(): same workload with AI off and on -> numbers for the chart
"""
from ai.common import load_model, save_model

MODEL_NAME = "scheduler"


def generate_dataset(n=1000):
    raise NotImplementedError("TODO Member 1")


def train():
    raise NotImplementedError("TODO Member 1")


def predict(features):
    raise NotImplementedError("TODO Member 1")


def compare():
    raise NotImplementedError("TODO Member 1")


if __name__ == "__main__":
    train()
