from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Rule:
    canonical_name: str
    aliases: tuple[str, ...]
    unit: str
    male_low: Optional[float]
    male_high: Optional[float]
    female_low: Optional[float]
    female_high: Optional[float]
    critical_low: Optional[float] = None
    critical_high: Optional[float] = None


RULES: tuple[Rule, ...] = (
    Rule(
        canonical_name="Гемоглобин",
        aliases=("гемоглобин", "hb", "hgb"),
        unit="г/л",
        male_low=130,
        male_high=170,
        female_low=120,
        female_high=150,
        critical_low=80,
        critical_high=200,
    ),
    Rule(
        canonical_name="Лейкоциты",
        aliases=("лейкоциты", "wbc"),
        unit="10^9/л",
        male_low=4,
        male_high=9,
        female_low=4,
        female_high=9,
        critical_low=2,
        critical_high=20,
    ),
    Rule(
        canonical_name="Тромбоциты",
        aliases=("тромбоциты", "plt", "platelets"),
        unit="10^9/л",
        male_low=150,
        male_high=400,
        female_low=150,
        female_high=400,
        critical_low=50,
        critical_high=1000,
    ),
    Rule(
        canonical_name="Эритроциты",
        aliases=("эритроциты", "rbc"),
        unit="10^12/л",
        male_low=4.3,
        male_high=5.7,
        female_low=3.8,
        female_high=5.1,
        critical_low=2.5,
        critical_high=7,
    ),
    Rule(
        canonical_name="Глюкоза",
        aliases=("глюкоза", "glucose"),
        unit="ммоль/л",
        male_low=3.9,
        male_high=5.5,
        female_low=3.9,
        female_high=5.5,
        critical_low=2.8,
        critical_high=13.9,
    ),
    Rule(
        canonical_name="Общий холестерин",
        aliases=("общий холестерин", "холестерин", "cholesterol", "total cholesterol"),
        unit="ммоль/л",
        male_low=0,
        male_high=5.2,
        female_low=0,
        female_high=5.2,
        critical_high=8,
    ),
    Rule(
        canonical_name="АЛТ",
        aliases=("алт", "alt", "аланинаминотрансфераза"),
        unit="Ед/л",
        male_low=0,
        male_high=41,
        female_low=0,
        female_high=31,
        critical_high=300,
    ),
    Rule(
        canonical_name="АСТ",
        aliases=("аст", "ast", "аспартатаминотрансфераза"),
        unit="Ед/л",
        male_low=0,
        male_high=40,
        female_low=0,
        female_high=31,
        critical_high=300,
    ),
    Rule(
        canonical_name="Креатинин",
        aliases=("креатинин", "creatinine"),
        unit="мкмоль/л",
        male_low=62,
        male_high=115,
        female_low=53,
        female_high=97,
        critical_high=300,
    ),
)


def normalize_name(name: str) -> str:
    return " ".join(name.strip().lower().split())


def find_rule(test_name: str) -> Optional[Rule]:
    normalized = normalize_name(test_name)
    for rule in RULES:
        if normalized == normalize_name(rule.canonical_name):
            return rule
        if normalized in {normalize_name(a) for a in rule.aliases}:
            return rule
    return None


def sex_specific_range(rule: Rule, sex: str) -> tuple[Optional[float], Optional[float]]:
    if sex == "male":
        return rule.male_low, rule.male_high
    if sex == "female":
        return rule.female_low, rule.female_high

    low_values = [v for v in (rule.male_low, rule.female_low) if v is not None]
    high_values = [v for v in (rule.male_high, rule.female_high) if v is not None]
    low = min(low_values) if low_values else None
    high = max(high_values) if high_values else None
    return low, high
