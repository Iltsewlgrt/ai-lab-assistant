from __future__ import annotations

from collections import Counter

from .models import Interpretation, PatientProfile, TestResult
from .rules import find_rule, sex_specific_range


def interpret_results(results: list[TestResult], patient: PatientProfile) -> list[Interpretation]:
    output: list[Interpretation] = []

    for result in results:
        low, high = result.ref_low, result.ref_high
        canonical_name = result.test
        unit = result.unit
        critical_low = None
        critical_high = None

        rule = find_rule(result.test)
        if rule:
            canonical_name = rule.canonical_name
            if low is None and high is None:
                low, high = sex_specific_range(rule, patient.sex)
            if not unit:
                unit = rule.unit
            critical_low = rule.critical_low
            critical_high = rule.critical_high

        status = "unknown"
        message = "Недостаточно данных для интерпретации."

        if critical_low is not None and result.value < critical_low:
            status = "critical_low"
            message = "Значение критически ниже ожидаемого диапазона."
        elif critical_high is not None and result.value > critical_high:
            status = "critical_high"
            message = "Значение критически выше ожидаемого диапазона."
        elif low is not None and result.value < low:
            status = "low"
            message = "Показатель ниже референсного диапазона."
        elif high is not None and result.value > high:
            status = "high"
            message = "Показатель выше референсного диапазона."
        elif low is not None or high is not None:
            status = "normal"
            message = "Показатель в пределах референсного диапазона."

        output.append(
            Interpretation(
                test=canonical_name,
                value=result.value,
                unit=unit,
                ref_low=low,
                ref_high=high,
                status=status,
                message=message,
            )
        )

    return output


def compute_priority(interps: list[Interpretation]) -> str:
    stats = Counter(i.status for i in interps)
    critical = stats.get("critical_low", 0) + stats.get("critical_high", 0)
    abnormal = critical + stats.get("low", 0) + stats.get("high", 0)

    if critical > 0:
        return "Высокий"
    if abnormal >= 3:
        return "Повышенный"
    if abnormal >= 1:
        return "Умеренный"
    return "Низкий"
