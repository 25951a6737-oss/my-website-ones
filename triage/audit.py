"""Append-only, hash-chained audit log: editing or removing an earlier entry is detectable."""
import hashlib, json, threading
from datetime import datetime, timezone
from . import config

_lock = threading.Lock()

def _digest(entry):
    return hashlib.sha256(json.dumps(entry, sort_keys=True).encode()).hexdigest()

def entries():
    path = config.LOGS / "audit.jsonl"
    return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []

def record(event, actor, **details):
    with _lock:
        config.LOGS.mkdir(parents=True, exist_ok=True)
        prior = entries()
        entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                 "event": event, "actor": actor, "details": details,
                 "prev": prior[-1]["hash"] if prior else "0" * 64}
        entry["hash"] = _digest(entry)
        with open(config.LOGS / "audit.jsonl", "a") as f:
            f.write(json.dumps(entry) + "\n")
        return entry

def verify():
    prev = "0" * 64
    for e in entries():
        body = {k: v for k, v in e.items() if k != "hash"}
        if body["prev"] != prev or _digest(body) != e["hash"]:
            return False
        prev = e["hash"]
    return True
