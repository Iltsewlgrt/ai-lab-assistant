from __future__ import annotations

from datetime import datetime

from .analyzer import compute_priority
from .models import Interpretation, PatientProfile

STATUS_LABELS = {
    "normal": "Норма",
    "low": "Ниже нормы",
    "high": "Выше нормы",
    "critical_low": "Критически низко",
    "critical_high": "Критически высоко",
    "unknown": "Нет интерпретации",
}


def make_report(interps: list[Interpretation], patient: PatientProfile) -> str:
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    priority = compute_priority(interps)

    lines = [
        "# Отчет по анализам",
        f"Дата: {now}",
        f"Пол: {patient.sex}",
        f"Возраст: {patient.age if patient.age is not None else 'не указан'}",
        "",
        f"## Приоритет консультации: {priority}",
        "",
        "## Краткая интерпретация",
    ]

    for i in interps:
        ref = _format_ref(i.ref_low, i.ref_high)
        status = STATUS_LABELS.get(i.status, i.status)
        lines.append(f"- {i.test}: {i.value} {i.unit} | {status} | Референс: {ref}")

    lines.extend(
        [
            "",
            "## Что обсудить с врачом",
            *_doctor_questions(interps),
            "",
            "## Важно",
            "- Это справочная интерпретация, не диагноз.",
            "- Оценка зависит от симптомов, анамнеза, препаратов и динамики повторных анализов.",
            "- При резком ухудшении самочувствия обратитесь за неотложной помощью.",
        ]
    )

    return "\n".join(lines)


def _format_ref(low: float | None, high: float | None) -> str:
    if low is not None and high is not None:
        return f"{low} - {high}"
    if low is not None:
        return f">= {low}"
    if high is not None:
        return f"<= {high}"
    return "не указан"


def _doctor_questions(interps: list[Interpretation]) -> list[str]:
    abnormal = [i for i in interps if i.status in {"low", "high", "critical_low", "critical_high"}]
    if not abnormal:
        return ["- Нужен ли контрольный анализ через 3-6 месяцев?"]

    questions = [
        "- Какие отклонения требуют дообследования в первую очередь?",
        "- Какие показатели стоит пересдать и в какие сроки?",
        "- Может ли прием лекарств, питание или нагрузка повлиять на эти результаты?",
    ]
    if any(i.status.startswith("critical") for i in abnormal):
        questions.insert(0, "- Нужна ли срочная очная помощь по текущим значениям?")
    return questions
