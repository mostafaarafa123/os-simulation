"""Member 3 - AI bonus for the ipc service.

Idea:  Classifier picks the fastest method (queue, pipe or shared memory) from message size and frequency
Proof: Average transfer time (AI off vs AI on, shown as a bar chart in the GUI tab)

TODO (Member 3):
  [ ] generate_dataset(): record/generate training data inside the simulation
  [ ] train(): fit a scikit-learn model and save_model(model, MODEL_NAME)
  [ ] predict(): load_model(MODEL_NAME) once and use it in the service when ai_enabled
  [ ] compare(): same workload with AI off and on -> numbers for the chart
"""
from ai.common import load_model, save_model

MODEL_NAME = "ipc"


def generate_dataset(n=1000):
    raise NotImplementedError("TODO Member 3")


def train():
    raise NotImplementedError("TODO Member 3")


def predict(features):
    raise NotImplementedError("TODO Member 3")


def compare():
    raise NotImplementedError("TODO Member 3")


if __name__ == "__main__":
    train()
