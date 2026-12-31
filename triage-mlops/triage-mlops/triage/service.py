"""Inference with failover, plus monitoring."""
import json, time, uuid
import pandas as pd
from . import audit, config, registry
from .contract import FEATURES
from .rules import rule_level

def predict(patient: dict):
    start = time.perf_counter()
    level, reasons = rule_level(patient)
    version, confidence, fallback, why = None, None, False, None
    try:
        version, model = registry.load_production()
        probs = model.predict_proba(pd.DataFrame([patient])[FEATURES])[0]
        model_level = int(probs.argmax())
        confidence = float(probs[model_level])
        level = max(level, model_level)
    except Exception as e:  # fail safe: rules only, never an error to the clinician
        fallback, why, version = True, str(e), None
    result = {"request_id": str(uuid.uuid4()), "level": level, "label": config.LABELS[level],
              "rule_reasons": reasons, "model_version": version, "confidence": confidence,
              "fallback": fallback,
              "needs_review": fallback or confidence < config.REVIEW_THRESHOLD}
    config.LOGS.mkdir(parents=True, exist_ok=True)
    with open(config.LOGS / "predictions.jsonl", "a") as f:
        f.write(json.dumps({**result, "inputs": patient,
                            "latency_ms": (time.perf_counter() - start) * 1000}) + "\n")
    audit.record("prediction", "api", request_id=result["request_id"], version=version,
                 level=level, fallback=fallback, error=why)
    return result

def monitoring(window=500):
    path = config.LOGS / "predictions.jsonl"
    rows = [json.loads(l) for l in path.read_text().splitlines()][-window:] if path.exists() else []
    out = {"requests": len(rows), "fallback_rate": 0, "review_rate": 0, "p95_latency_ms": 0,
           "levels": {l: 0 for l in config.LABELS}, "drift": {}, "alerts": []}
    if not rows:
        return out
    n = len(rows)
    out["fallback_rate"] = sum(r["fallback"] for r in rows) / n
    out["review_rate"] = sum(r["needs_review"] for r in rows) / n
    out["p95_latency_ms"] = sorted(r["latency_ms"] for r in rows)[int(0.95 * (n - 1))]
    for r in rows:
        out["levels"][r["label"]] += 1
    reg = registry.load()
    if reg["production"] and n >= 30:  # too few requests make drift meaningless
        for f, (mean, sd) in reg["versions"][reg["production"]]["baseline"].items():
            shift = abs(sum(r["inputs"][f] for r in rows) / n - mean) / (sd or 1)
            out["drift"][f] = round(shift, 2)
            if shift > 0.5:
                out["alerts"].append(f"Input drift on {f}: {shift:.2f} standard deviations")
    if out["fallback_rate"] > 0.05:
        out["alerts"].append("Fallback rate above 5%")
    return out
