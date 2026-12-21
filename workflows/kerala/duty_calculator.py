"""
Kerala Stamp Duty & Registration Fee Calculator
------------------------------------------------
Benchmarks (indicative, subject to periodic government revision):
  - Stamp Duty        : 8% of the higher of (Fair Value, Consideration Value)
  - Registration Fee  : 2% of the higher of (Fair Value, Consideration Value)

Fair Value is the government-notified guideline value for the survey number /
locality. Always confirm current rates with the local SRO / PEARL portal.
"""
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal

LandType = Literal["wetland", "dryland", "converted", "all"]

# Current benchmark rates (Kerala)
STAMP_DUTY_RATE = 0.08          # 8%
REGISTRATION_FEE_RATE = 0.02    # 2%


@dataclass
class DutyResult:
    consideration_value: float
    fair_value: float
    chargeable_value: float
    stamp_duty: float
    registration_fee: float
    total_payable: float
    stamp_duty_rate: float = STAMP_DUTY_RATE
    registration_fee_rate: float = REGISTRATION_FEE_RATE
    notes: str = ""

    def as_dict(self) -> dict:
        return {
            "consideration_value": round(self.consideration_value, 2),
            "fair_value": round(self.fair_value, 2),
            "chargeable_value": round(self.chargeable_value, 2),
            "stamp_duty": round(self.stamp_duty, 2),
            "registration_fee": round(self.registration_fee, 2),
            "total_payable": round(self.total_payable, 2),
            "stamp_duty_rate_pct": self.stamp_duty_rate * 100,
            "registration_fee_rate_pct": self.registration_fee_rate * 100,
            "notes": self.notes,
        }


def calculate_kerala_duty(
    consideration_value: float,
    fair_value: float | None = None,
    land_type: LandType = "all",
) -> DutyResult:
    """
    Compute Kerala registration charges.

    chargeable_value = max(consideration_value, fair_value or 0)
    stamp_duty       = chargeable_value * 8%
    registration_fee = chargeable_value * 2%
    """
    if consideration_value < 0:
        raise ValueError("consideration_value must be non-negative")
    fv = fair_value if fair_value is not None else 0.0
    if fv < 0:
        raise ValueError("fair_value must be non-negative")

    chargeable = max(consideration_value, fv)
    stamp = chargeable * STAMP_DUTY_RATE
    reg = chargeable * REGISTRATION_FEE_RATE

    notes = []
    if fair_value is not None and fair_value > consideration_value:
        notes.append("Fair Value exceeds Consideration; stamp duty calculated on Fair Value.")
    if land_type == "wetland":
        notes.append("Wetland / Nilam – verify Paddy Land Act 2008 compliance before registration.")
    if land_type == "converted":
        notes.append("Converted land – Conversion Order under Paddy Land Act 2008 is mandatory.")

    return DutyResult(
        consideration_value=consideration_value,
        fair_value=fv,
        chargeable_value=chargeable,
        stamp_duty=stamp,
        registration_fee=reg,
        total_payable=stamp + reg,
        notes=" ".join(notes),
    )


if __name__ == "__main__":
    r = calculate_kerala_duty(consideration_value=50_00_000, fair_value=55_00_000, land_type="dryland")
    print(r.as_dict())
