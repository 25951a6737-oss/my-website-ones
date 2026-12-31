import os
from pathlib import Path

ROOT = Path(os.getenv("TRIAGE_HOME", Path(__file__).resolve().parent.parent))
DATA = ROOT / "data" / "triage.csv"
MODELS = ROOT / "models"
LOGS = ROOT / "logs"
MLFLOW_URI = f"sqlite:///{ROOT / 'tracking' / 'mlflow.db'}"
LABELS = ["Routine", "Urgent", "Emergency"]
REVIEW_THRESHOLD = 0.60
GATES = {  # name: (direction, limit)
    "accuracy": ("min", 0.85),
    "emergency_recall": ("min", 0.95),
    "under_triage_rate": ("max", 0.05),
    "subgroup_accuracy_gap": ("max", 0.05),
}
