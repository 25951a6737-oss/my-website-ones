"""Deterministic safety rules. Illustrative prototype thresholds, not clinically validated.
They can only raise the model's urgency, never lower it, and serve as the failover."""

def rule_level(p: dict):
    red = [(p["spo2"] < 90, "SpO2 below 90%"),
           (p["systolic_bp"] < 90, "Systolic BP below 90"),
           (p["resp_rate"] >= 30, "Respiratory rate 30 or more"),
           (p["heart_rate"] >= 140 or p["heart_rate"] < 40, "Dangerous heart rate"),
           (p["altered_consciousness"] == 1, "Altered consciousness")]
    reasons = [text for hit, text in red if hit]
    if reasons:
        return 2, reasons
    amber = [(p["spo2"] < 94, "SpO2 below 94%"),
             (p["heart_rate"] >= 110, "Heart rate 110 or more"),
             (p["resp_rate"] >= 22, "Respiratory rate 22 or more"),
             (p["temp_c"] >= 39 or p["temp_c"] < 35, "Abnormal temperature"),
             (p["chest_pain"] == 1, "Chest pain"),
             (p["pain"] >= 7, "Severe pain")]
    reasons = [text for hit, text in amber if hit]
    return (1 if reasons else 0), reasons
