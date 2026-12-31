import shutil
from pathlib import Path
import pytest
from triage import config, data

@pytest.fixture
def home(tmp_path, monkeypatch):
    """Isolated workspace so tests never touch real models or logs."""
    shutil.copytree(Path(config.ROOT) / "triage", tmp_path / "triage")
    for name, value in {"ROOT": tmp_path, "DATA": tmp_path / "data" / "triage.csv",
                        "MODELS": tmp_path / "models", "LOGS": tmp_path / "logs",
                        "MLFLOW_URI": f"sqlite:///{tmp_path / 'tracking' / 'mlflow.db'}"}.items():
        monkeypatch.setattr(config, name, value)
    monkeypatch.setattr(data, "DATA", config.DATA)
    data.main()
    return tmp_path
