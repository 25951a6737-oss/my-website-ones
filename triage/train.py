"""Train a candidate, run the testing gates, record lineage, write a model card."""
import argparse, hashlib, platform
import joblib, mlflow, mlflow.sklearn, numpy as np, pandas as pd, sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from . import audit, config, registry
from .contract import FEATURES, validate_frame
from .rules import rule_level

def evaluate(model, test):
    raw = model.predict(test[FEATURES])
    final = np.array([max(int(m), rule_level(r)[0]) for m, r in zip(raw, test[FEATURES].to_dict("records"))])
    y = test["label"].to_numpy()
    acc = {s: float((final[test.sex == s] == y[test.sex == s]).mean()) for s in ("F", "M")}
    return {"accuracy": float((final == y).mean()),
            "emergency_recall": float((final[y == 2] == 2).mean()),
            "under_triage_rate": float((final < y).mean()),
            "subgroup_accuracy_gap": abs(acc["F"] - acc["M"])}

def run_gates(metrics):
    return {name: {"value": round(metrics[name], 4), "limit": limit, "direction": d,
                   "passed": bool(metrics[name] >= limit if d == "min" else metrics[name] <= limit)}
            for name, (d, limit) in config.GATES.items()}

def code_hash():
    h = hashlib.sha256()
    for f in sorted((config.ROOT / "triage").glob("*.py")):
        h.update(f.read_bytes())
    return h.hexdigest()

def model_card(version, v):
    rows = "\n".join(f"| {n} | {g['value']} | {g['direction']} {g['limit']} | {'PASS' if g['passed'] else 'FAIL'} |"
                     for n, g in v["gates"].items())
    lineage = "\n".join(f"- {k}: `{val}`" for k, val in v["lineage"].items())
    return f"""# Model card: {version}

**Intended use:** academic prototype suggesting a triage level for adults, reviewed by a clinician.
**Not for:** real patient care, children, or autonomous decisions.
**Model:** standardised logistic regression plus deterministic safety rules that can only escalate.
**Training data:** synthetic. The scores below say nothing about performance on real patients.
**Trained by:** {v['trained_by']}

## Testing gates (held-out data, model + rules)
| Gate | Value | Limit | Result |
|---|---|---|---|
{rows}

## Lineage
{lineage}

## Limitations
No clinical validation. No history, medication or free-text symptoms. Thresholds are illustrative.
"""

def train(trained_by="ml-engineer", C=1.0, seed=42):
    df = pd.read_csv(config.DATA)
    validate_frame(df)
    tr, test = train_test_split(df, test_size=0.25, stratify=df.label, random_state=seed)
    model = make_pipeline(StandardScaler(), LogisticRegression(C=C, max_iter=2000)).fit(tr[FEATURES], tr.label)
    metrics = evaluate(model, test)
    reg = registry.load()
    version = f"v{len(reg['versions']) + 1}"
    folder = config.MODELS / version
    folder.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, folder / "model.joblib")

    (config.ROOT / "tracking").mkdir(exist_ok=True)
    mlflow.set_tracking_uri(config.MLFLOW_URI)
    if not mlflow.get_experiment_by_name("triage"):
        mlflow.create_experiment("triage", artifact_location=(config.ROOT / "tracking" / "artifacts").as_uri())
    mlflow.set_experiment("triage")
    with mlflow.start_run(run_name=version) as run:
        mlflow.log_params({"C": C, "seed": seed, "data_sha256": registry.sha256(config.DATA)})
        mlflow.log_metrics(metrics)
        mlflow.sklearn.log_model(model, name="model", serialization_format="cloudpickle")
        run_id = run.info.run_id

    entry = {"status": "candidate", "trained_by": trained_by, "gates": run_gates(metrics),
             "lineage": {"data_sha256": registry.sha256(config.DATA), "code_sha256": code_hash(),
                         "model_sha256": registry.sha256(folder / "model.joblib"), "mlflow_run_id": run_id,
                         "C": C, "seed": seed, "sklearn": sklearn.__version__, "python": platform.python_version()},
             "baseline": {f: [float(tr[f].mean()), float(tr[f].std())] for f in FEATURES}}
    if not all(g["passed"] for g in entry["gates"].values()):
        entry["status"] = "rejected"
    reg["versions"][version] = entry
    registry.save(reg)
    (folder / "MODEL_CARD.md").write_text(model_card(version, entry))
    audit.record("model_trained", trained_by, version=version, status=entry["status"])
    return version, entry

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--by", default="ml-engineer")
    ap.add_argument("--C", type=float, default=1.0)
    a = ap.parse_args()
    version, entry = train(a.by, a.C)
    print(version, entry["status"], {k: g["value"] for k, g in entry["gates"].items()})
