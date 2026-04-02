from __future__ import annotations

import pandas as pd
import streamlit as st

from src.lab_bot.analyzer import interpret_results
from src.lab_bot.models import PatientProfile
from src.lab_bot.parser import parse_csv_bytes, parse_text_block
from src.lab_bot.report import make_report

st.set_page_config(page_title="AI Lab Assistant", page_icon="🧪", layout="wide")

st.title("🧪 AI-бот для анализа лабораторных результатов")
st.caption("Помогает понять отклонения в анализах и подготовить вопросы для врача.")

with st.sidebar:
    st.header("Профиль пациента")
    sex_label = st.selectbox("Пол", options=["Не указан", "Мужской", "Женский"])
    age = st.number_input("Возраст", min_value=0, max_value=120, value=30, step=1)

sex_map = {
    "Мужской": "male",
    "Женский": "female",
    "Не указан": "unknown",
}
patient = PatientProfile(sex=sex_map[sex_label], age=int(age) if age else None)

left, right = st.columns(2)
with left:
    st.subheader("Вставьте текст анализов")
    raw_text = st.text_area(
        "Формат: показатель, значение, единица",
        height=260,
        placeholder="Гемоглобин, 118, г/л\nЛейкоциты, 12.4, 10^9/л\nГлюкоза, 6.3, ммоль/л",
    )

with right:
    st.subheader("Или загрузите CSV")
    uploaded = st.file_uploader("CSV-файл", type=["csv"])

if st.button("Анализировать", type="primary"):
    parsed = []

    if uploaded is not None:
        try:
            parsed.extend(parse_csv_bytes(uploaded.read()))
        except Exception as ex:
            st.error(f"Ошибка чтения CSV: {ex}")

    if raw_text.strip():
        parsed.extend(parse_text_block(raw_text))

    if not parsed:
        st.warning("Не удалось распознать результаты. Проверьте формат входных данных.")
        st.stop()

    interpretations = interpret_results(parsed, patient)

    rows = []
    for i in interpretations:
        rows.append(
            {
                "Показатель": i.test,
                "Значение": i.value,
                "Ед.": i.unit,
                "Референс (ниж.)": i.ref_low,
                "Референс (верх.)": i.ref_high,
                "Статус": i.status,
                "Комментарий": i.message,
            }
        )

    st.subheader("Результаты")
    st.dataframe(pd.DataFrame(rows), use_container_width=True)

    report = make_report(interpretations, patient)
    st.subheader("Текстовый отчет")
    st.markdown(report)

    st.download_button(
        label="Скачать отчет (Markdown)",
        data=report.encode("utf-8"),
        file_name="lab_report.md",
        mime="text/markdown",
    )

st.divider()
st.caption(
    "Важно: инструмент носит информационный характер. Для постановки диагноза обратитесь к врачу."
)
