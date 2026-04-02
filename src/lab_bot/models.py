from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class PatientProfile:
    sex: str  # "male" | "female" | "unknown"
    age: Optional[int] = None


@dataclass
class TestResult:
    test: str
    value: float
    unit: str = ""
    ref_low: Optional[float] = None
    ref_high: Optional[float] = None


@dataclass
class Interpretation:
    test: str
    value: float
    unit: str
    ref_low: Optional[float]
    ref_high: Optional[float]
    status: str  # normal | low | high | critical_low | critical_high | unknown
    message: str
