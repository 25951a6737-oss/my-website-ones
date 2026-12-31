import json
import pytest
from fastapi.testclient import TestClient
from triage import audit, config, data, registry, service, train
from triage.api import app
from triage.contract import validate_frame

WELL = dict(age=30, heart_rate=75, resp_rate=15, systolic_bp=120, spo2=98, temp_c=36.8,
            pain=1, chest_pain=0, altered_consciousness=0)

def test_contract_rejects_bad_data():
    df = data.generate(50)
    df.loc[0, "spo2"] = 140
    with pytest.raises(ValueError):
        validate_frame(df)

def test_gates_pass_and_lineage_recorded(home):
    version, entry = train.train("alice")
    assert entry["status"] == "candidate"
    assert {"data_sha256", "code_sha256", "model_sha256", "mlflow_run_id"} <= set(entry["lineage"])
    assert (config.MODELS / version / "MODEL_CARD.md").exists()

def test_failed_gate_blocks_release(home, monkeypatch):
    monkeypatch.setitem(config.GATES, "accuracy", ("min", 1.01))
    version, entry = train.train("alice")
    assert entry["status"] == "rejected"
    with pytest.raises(registry.GovernanceError):
        registry.approve(version, "bob", "looks fine")

def test_self_approval_blocked_then_rollback(home):
    v1, _ = train.train("alice")
    with pytest.raises(registry.GovernanceError):
        registry.approve(v1, "Alice", "self")
    registry.approve(v1, "bob", "reviewed")
    v2, _ = train.train("alice", C=0.5)
    registry.approve(v2, "bob", "reviewed")
    registry.rollback("bob", "incident")
    assert registry.load()["production"] == v1

def test_failover_without_model_and_on_tampering(home):
    assert service.predict(WELL)["fallback"]
    v, _ = train.train("alice")
    registry.approve(v, "bob", "reviewed")
    assert not service.predict(WELL)["fallback"]
    (config.MODELS / v / "model.joblib").write_bytes(b"tampered")
    out = service.predict({**WELL, "spo2": 82})
    assert out["fallback"] and out["level"] == 2 and out["needs_review"]

def test_audit_tampering_detected(home):
    audit.record("a", "x"); audit.record("b", "x")
    assert audit.verify()
    path = config.LOGS / "audit.jsonl"
    path.write_text(path.read_text().replace('"a"', '"z"', 1))
    assert not audit.verify()

def test_api_validation_and_approval_auth(home, monkeypatch):
    monkeypatch.setenv("APPROVER_TOKEN", "secret")
    v, _ = train.train("alice")
    c = TestClient(app)
    assert c.post("/api/predict", json={**WELL, "age": 5}).status_code == 422
    body = {"name": "bob", "note": "ok"}
    assert c.post(f"/api/models/{v}/approve", json=body).status_code == 403
    r = c.post(f"/api/models/{v}/approve", json=body, headers={"X-Approver-Token": "secret"})
    assert r.json()["production"] == v
    assert c.post("/api/predict", json=WELL).json()["model_version"] == v
