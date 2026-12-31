import os, secrets
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from . import audit, config, registry, service
from .contract import Patient

app = FastAPI(title="Triage Decision Support (prototype)")

class Decision(BaseModel):
    name: str
    note: str

def approver(x_approver_token: str = Header(default="")):
    expected = os.getenv("APPROVER_TOKEN")
    if not expected or not secrets.compare_digest(x_approver_token.encode(), expected.encode()):
        raise HTTPException(403, "valid approver token required")

def governed(fn, *args):
    try:
        fn(*args)
    except registry.GovernanceError as e:
        raise HTTPException(409, str(e))
    return registry.load()

@app.get("/")
def home():
    return FileResponse(config.ROOT / "static" / "index.html")

@app.get("/api/health")
def health():
    try:
        version, _ = registry.load_production()
        return {"status": "ok", "model_version": version}
    except Exception as e:
        return {"status": "degraded", "model_version": None, "reason": str(e)}

@app.post("/api/predict")
def predict(patient: Patient):
    return service.predict(patient.model_dump())

@app.get("/api/models")
def models():
    return registry.load()

@app.post("/api/models/{version}/approve", dependencies=[Depends(approver)])
def approve(version: str, d: Decision):
    return governed(registry.approve, version, d.name, d.note)

@app.post("/api/rollback", dependencies=[Depends(approver)])
def rollback(d: Decision):
    return governed(registry.rollback, d.name, d.note)

@app.get("/api/monitoring")
def monitoring():
    return service.monitoring()

@app.get("/api/audit")
def audit_log():
    return {"intact": audit.verify(), "entries": audit.entries()[-50:]}
