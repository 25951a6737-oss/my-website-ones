"""Synthetic patients. No real patient data is used anywhere in this project."""
import numpy as np
import pandas as pd
from .config import DATA

def generate(n=6000, seed=42):
    rng = np.random.default_rng(seed)
    y = rng.choice(3, n, p=[0.5, 0.3, 0.2])
    def draw(means, sds, lo, hi, digits=0):
        return np.clip(rng.normal(np.take(means, y), np.take(sds, y)), lo, hi).round(digits)
    df = pd.DataFrame({
        "age": np.clip(rng.normal(np.take([40, 49, 60], y), 16), 18, 100).round().astype(int),
        "heart_rate": draw([78, 100, 122], [10, 14, 22], 30, 220),
        "resp_rate": draw([15, 20, 28], [2, 3, 6], 6, 60),
        "systolic_bp": draw([122, 118, 98], [11, 16, 22], 50, 230),
        "spo2": draw([98, 95, 89], [1.2, 2, 5], 60, 100),
        "temp_c": draw([36.8, 37.8, 38.2], [0.4, 0.8, 1.2], 33, 42, 1),
        "pain": draw([2, 5, 6], [1.5, 2, 2.5], 0, 10).astype(int),
        "chest_pain": rng.binomial(1, np.take([0.02, 0.18, 0.45], y)),
        "altered_consciousness": rng.binomial(1, np.take([0.0, 0.02, 0.30], y)),
        "sex": rng.choice(["F", "M"], n),  # used only for the subgroup gate
        "label": y,
    })
    return df

def main():
    DATA.parent.mkdir(parents=True, exist_ok=True)
    generate().to_csv(DATA, index=False)
    print(f"wrote {DATA}")

if __name__ == "__main__":
    main()
