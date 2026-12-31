# Model card: v3

**Intended use:** academic prototype suggesting a triage level for adults, reviewed by a clinician.
**Not for:** real patient care, children, or autonomous decisions.
**Model:** standardised logistic regression plus deterministic safety rules that can only escalate.
**Training data:** synthetic. The scores below say nothing about performance on real patients.
**Trained by:** ml-engineer

## Testing gates (held-out data, model + rules)
| Gate | Value | Limit | Result |
|---|---|---|---|
| accuracy | 0.9073 | min 0.85 | PASS |
| emergency_recall | 0.9352 | min 0.95 | FAIL |
| under_triage_rate | 0.0653 | max 0.05 | FAIL |
| subgroup_accuracy_gap | 0.0165 | max 0.05 | PASS |

## Lineage
- data_sha256: `c0c1853e6d7fc27d17a975798765862c26cb21eb9ae53751c423a20f44bf9207`
- code_sha256: `39498517dcb4ce29f5b0cbaf61d2e18f20ced7ebbb292d8f8a0eb3c17529070c`
- model_sha256: `47f08a00dc445d99586a40d0afa0301ea73e601de0e95774e50be3b61fb4dc8c`
- mlflow_run_id: `3f5de5ee08d54601a22deacb79195d59`
- C: `0.0003`
- seed: `42`
- sklearn: `1.9.1`
- python: `3.14.2`

## Limitations
No clinical validation. No history, medication or free-text symptoms. Thresholds are illustrative.
