# Model card: v2

**Intended use:** academic prototype suggesting a triage level for adults, reviewed by a clinician.
**Not for:** real patient care, children, or autonomous decisions.
**Model:** standardised logistic regression plus deterministic safety rules that can only escalate.
**Training data:** synthetic. The scores below say nothing about performance on real patients.
**Trained by:** ml-engineer

## Testing gates (held-out data, model + rules)
| Gate | Value | Limit | Result |
|---|---|---|---|
| accuracy | 0.948 | min 0.85 | PASS |
| emergency_recall | 0.9625 | min 0.95 | PASS |
| under_triage_rate | 0.0167 | max 0.05 | PASS |
| subgroup_accuracy_gap | 0.0077 | max 0.05 | PASS |

## Lineage
- data_sha256: `c0c1853e6d7fc27d17a975798765862c26cb21eb9ae53751c423a20f44bf9207`
- code_sha256: `39498517dcb4ce29f5b0cbaf61d2e18f20ced7ebbb292d8f8a0eb3c17529070c`
- model_sha256: `affb16f3f8af00cf92b9da1681f3e195e7f5ee8d472b38140d18294fc11f83bc`
- mlflow_run_id: `29475a3384d44be4b046c84fcb955fe5`
- C: `0.3`
- seed: `42`
- sklearn: `1.9.1`
- python: `3.14.2`

## Limitations
No clinical validation. No history, medication or free-text symptoms. Thresholds are illustrative.
