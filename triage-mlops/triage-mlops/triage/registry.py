"""Release registry: versions, approvals, rollback and integrity checks."""
import hashlib, json
import joblib
from . import audit, config

class GovernanceError(Exception):
    pass

def _path():
    return config.MODELS / "registry.json"

def load():
    return json.loads(_path().read_text()) if _path().exists() else {"versions": {}, "production": None, "history": []}

def save(reg):
    config.MODELS.mkdir(parents=True, exist_ok=True)
    tmp = _path().with_suffix(".tmp")
    tmp.write_text(json.dumps(reg, indent=2))
    tmp.replace(_path())

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def approve(version, approver, note):
    reg = load()
    v = reg["versions"].get(version)
    if not v:
        raise GovernanceError(f"unknown version {version}")
    who = approver.strip()
    if not who or not note.strip():
        raise GovernanceError("approver name and review note are required")
    if who.casefold() == v["trained_by"].casefold():
        raise GovernanceError("the person who trained a model cannot approve it")
    if not all(g["passed"] for g in v["gates"].values()):
        audit.record("approval_blocked", who, version=version, reason="failed gates")
        raise GovernanceError("release blocked: one or more testing gates failed")
    if v["status"] != "candidate":
        raise GovernanceError(f"only candidates can be approved (status: {v['status']})")
    if reg["production"]:
        reg["versions"][reg["production"]]["status"] = "retired"
        reg["history"].append(reg["production"])
    v.update(status="production", approved_by=who, approval_note=note)
    reg["production"] = version
    save(reg)
    audit.record("release_approved", who, version=version, note=note)

def rollback(actor, reason):
    reg = load()
    if not actor.strip() or not reason.strip():
        raise GovernanceError("name and reason are required")
    if not reg["history"]:
        raise GovernanceError("no earlier approved version to roll back to")
    bad, previous = reg["production"], reg["history"].pop()
    reg["versions"][bad]["status"] = "rolled_back"
    reg["versions"][previous]["status"] = "production"
    reg["production"] = previous
    save(reg)
    audit.record("rollback", actor, from_version=bad, to_version=previous, reason=reason)

def load_production():
    """Return (version, model); refuses a file whose hash differs from the recorded one."""
    reg = load()
    version = reg["production"]
    if not version:
        raise GovernanceError("no approved model")
    path = config.MODELS / version / "model.joblib"
    if sha256(path) != reg["versions"][version]["lineage"]["model_sha256"]:
        raise GovernanceError("model file integrity check failed")
    return version, joblib.load(path)
