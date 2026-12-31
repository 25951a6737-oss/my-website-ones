# Medical Triage Decision-Support System with Model Governance

Academic prototype. Synthetic data only. **Not for real patient care.** Adults only.

## Run (Python 3.13)
    pip install -r requirements.txt
    python -m triage.data                        # synthetic data
    python -m triage.train --by ml-engineer      # v1: train, gates, model card
    python -m triage.train --by ml-engineer --C 0.3      # v2
    python -m triage.train --by ml-engineer --C 0.0003   # v3: fails the gates on purpose
    export APPROVER_TOKEN=choose-a-secret        # Windows PowerShell: $env:APPROVER_TOKEN="..."
    uvicorn triage.api:app                       # open http://127.0.0.1:8000
    pytest -q
    mlflow ui --backend-store-uri sqlite:///tracking/mlflow.db --port 5000
Run these from the project folder. In the website, approve v1 under Releases using a name
other than `ml-engineer`, then approve v2 and try rollback.
Until a version is approved, the system answers with safety rules only.

DVC: `git init && dvc init`, then `dvc repro` (data then training).
Docker: `docker compose run --rm triage sh -c "python -m triage.data && python -m triage.train"`,
then `docker compose up` (set APPROVER_TOKEN first). On Linux the mounted folders must be writable by UID 1000.
`python -m scripts.build_site` refreshes the weights used by the browser demo mode.

## Requirement to code
| Requirement | Where |
|---|---|
| Data contract | triage/contract.py |
| Version lineage (data, code, model hashes, MLflow run) | triage/train.py |
| Testing gates | triage/config.py, train.py |
| Model cards | models/<version>/MODEL_CARD.md |
| Release approval (no self-approval), rollback | triage/registry.py |
| Failover (rules only, integrity check) | triage/service.py, rules.py |
| Audit log (hash chain) | triage/audit.py |
| Performance monitoring and drift | triage/service.py |

## Known limitations
- No clinical validation; rule thresholds and data are invented for illustration.
- One shared approver token and typed names; real use needs per-user sign-in and roles.
- The hash chain detects edits, but not removal of the newest entries or a full rewrite.
- Run a single server process; files are not locked across processes.
- Read and predict endpoints have no sign-in. Keep the server on localhost.
