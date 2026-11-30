
import streamlit as st
import pandas as pd
import plotly.express as px
from io import StringIO
from datetime import date

# Настройки страницы
st.set_page_config(
    page_title="COVID-19 Dashboard",
    page_icon="📊",
    layout="wide"
)

# Заголовок
st.title("📊 COVID-19: динамика случаев и различия между странами")
st.caption("Анализ данных за январь–июнь 2021 года")

# Загрузка данных
@st.cache_data
def load_data():
    with open("Статистика COVID-19.csv", encoding="utf-8-sig") as f:
        lines = f.read().splitlines()

    # Исправляем формат исходного CSV
    clean_text = "\n".join(
        line[1:-1] if line.startswith('"') and line.endswith('"') else line
        for line in lines
    )

    df = pd.read_csv(StringIO(clean_text))
    df = df.drop_duplicates()

    # Исключаем условную запись
    df = df[df["country"] != "country x"].copy()

    df["date"] = pd.to_datetime(df["date"])

    return df

df = load_data()

# Агрегация по странам
countries = df.groupby("country", as_index=False).agg(
    cases=("cases", "sum"),
    deaths=("deaths", "sum"),
    population=("population", "first")
)

countries["cases_per_100k"] = (
    countries["cases"] / countries["population"] * 100000
)

# Агрегация по месяцам
monthly = df.groupby("date", as_index=False).agg(
    cases=("cases", "sum"),
    deaths=("deaths", "sum")
)

# KPI
total_cases = int(df["cases"].sum())
total_deaths = int(df["deaths"].sum())

col1, col2 = st.columns(2)

col1.metric(
    "Всего случаев COVID-19",
    f"{total_cases:,}".replace(",", " ")
)

col2.metric(
    "Всего смертей",
    f"{total_deaths:,}".replace(",", " ")
)

st.divider()

# Основной график
st.subheader("Динамика числа случаев COVID-19 по месяцам")

fig1 = px.line(
    monthly,
    x="date",
    y="cases",
    markers=True,
    labels={
        "date": "Месяц",
        "cases": "Количество случаев"
    }
)

fig1.update_layout(
    xaxis_title="Месяц",
    yaxis_title="Количество случаев"
)

st.plotly_chart(fig1, use_container_width=True)

st.caption(
    "На графике видно, как менялось число зарегистрированных случаев "
    "с января по июнь 2021 года."
)

# Два дополнительных графика
left, right = st.columns(2)

with left:
    st.subheader("Топ-10 стран по случаям на 100 000 жителей")

    top10 = countries.sort_values(
        "cases_per_100k",
        ascending=False
    ).head(10)

    fig2 = px.bar(
        top10.sort_values("cases_per_100k"),
        x="cases_per_100k",
        y="country",
        orientation="h",
        color="cases_per_100k",
        color_continuous_scale="Viridis",
        labels={
            "cases_per_100k": "Случаев на 100 000 жителей",
            "country": "Страна"
        }
    )

    fig2.update_layout(
        coloraxis_showscale=False
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.caption(
        "Диаграмма показывает страны с наибольшим числом случаев "
        "относительно численности населения."
    )

with right:
    st.subheader("Динамика смертей по месяцам")

    fig3 = px.bar(
        monthly,
        x="date",
        y="deaths",
        labels={
            "date": "Месяц",
            "deaths": "Количество смертей"
        }
    )

    st.plotly_chart(fig3, use_container_width=True)

    st.caption(
        "График позволяет сравнить число зарегистрированных смертей "
        "по месяцам."
    )

# Источник
st.divider()

st.caption(
    "Источник данных: Статистика COVID-19.csv | "
    "Период: январь–июнь 2021 года | "
    f"Дата формирования дашборда: {date.today().strftime('%d.%m.%Y')}"
)
