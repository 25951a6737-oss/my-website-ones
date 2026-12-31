"""Data contract: the only shape of input the system accepts (adults only)."""
from pydantic import BaseModel, ConfigDict, Field

class Patient(BaseModel):
    model_config = ConfigDict(extra="forbid")
    age: int = Field(ge=18, le=110)
    heart_rate: float = Field(ge=20, le=250)
    resp_rate: float = Field(ge=4, le=70)
    systolic_bp: float = Field(ge=40, le=260)
    spo2: float = Field(ge=50, le=100)
    temp_c: float = Field(ge=30, le=43)
    pain: int = Field(ge=0, le=10)
    chest_pain: int = Field(ge=0, le=1)
    altered_consciousness: int = Field(ge=0, le=1)

FEATURES = list(Patient.model_fields)

def validate_frame(df):
    """Raise ValueError if any training row breaks the contract."""
    missing = set(FEATURES + ["label", "sex"]) - set(df.columns)
    if missing:
        raise ValueError(f"missing columns: {sorted(missing)}")
    for i, row in enumerate(df[FEATURES].to_dict("records")):
        try:
            Patient(**row)
        except Exception as e:
            raise ValueError(f"row {i} violates data contract: {e}") from e
    if not df["label"].isin([0, 1, 2]).all():
        raise ValueError("label must be 0, 1 or 2")
