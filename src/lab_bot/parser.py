from __future__ import annotations

from io import StringIO
from typing import Iterable

import pandas as pd

from .models import TestResult


def parse_text_block(raw_text: str) -> list[TestResult]:
    results: list[TestResult] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = [p.strip() for p in stripped.split(",")]
        if len(parts) < 2:
            continue
        test = parts[0]
        value = _safe_float(parts[1])
        if value is None:
            continue
        unit = parts[2] if len(parts) >= 3 else ""
        results.append(TestResult(test=test, value=value, unit=unit))
    return results


def parse_csv_bytes(content: bytes) -> list[TestResult]:
    df = pd.read_csv(StringIO(content.decode("utf-8")))
    return parse_dataframe(df)


def parse_dataframe(df: pd.DataFrame) -> list[TestResult]:
    df_columns = {c.lower().strip(): c for c in df.columns}
    if "test" not in df_columns or "value" not in df_columns:
        return []

    ref_low_col = df_columns.get("ref_low")
    ref_high_col = df_columns.get("ref_high")
    unit_col = df_columns.get("unit")

    parsed: list[TestResult] = []
    for _, row in df.iterrows():
        value = _safe_float(row[df_columns["value"]])
        test = str(row[df_columns["test"]]).strip()
        if not test or value is None:
            continue

        unit = str(row[unit_col]).strip() if unit_col and pd.notna(row[unit_col]) else ""
        ref_low = _safe_float(row[ref_low_col]) if ref_low_col else None
        ref_high = _safe_float(row[ref_high_col]) if ref_high_col else None

        parsed.append(
            TestResult(
                test=test,
                value=value,
                unit=unit,
                ref_low=ref_low,
                ref_high=ref_high,
            )
        )
    return parsed


def _safe_float(value: object) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        normalized = value.replace(" ", "").replace(",", ".")
        try:
            return float(normalized)
        except ValueError:
            return None
    return None
