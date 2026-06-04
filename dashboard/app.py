from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd
import streamlit as st


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-dir", default="data")
    return parser.parse_args()


def load_parquet(path: Path) -> pd.DataFrame:
    if not path.exists():
        st.warning(f"Нет данных: {path}. Запустите `make all`.")
        return pd.DataFrame()
    return pd.read_parquet(path)


args = parse_args()
data_dir = Path(args.data_dir)
summary = load_parquet(data_dir / "mart" / "applications_summary")
loans = load_parquet(data_dir / "mart" / "loan_events_flat")

st.set_page_config(page_title="Local ETL Final HW", layout="wide")
st.title("Local ETL Final HW")

if not summary.empty:
    total_apps = int(summary["applications"].sum())
    approved_amount = int(summary["approved_amount_sum"].sum())
    avg_processing = round(float((summary["processing_time_avg"] * summary["applications"]).sum() / total_apps), 2)
    c1, c2, c3 = st.columns(3)
    c1.metric("Applications", f"{total_apps:,}")
    c2.metric("Approved amount", f"{approved_amount:,}")
    c3.metric("Avg processing sec", avg_processing)

    st.subheader("Decision funnel by product")
    funnel = summary.pivot_table(index="product_type", columns="decision_status", values="applications", aggfunc="sum").fillna(0)
    st.bar_chart(funnel)

    st.subheader("Approved amount by region")
    regional = summary.groupby("region_code", as_index=True)["approved_amount_sum"].sum().sort_values(ascending=False)
    st.bar_chart(regional)

    st.subheader("Application summary")
    st.dataframe(summary, use_container_width=True)

if not loans.empty:
    st.subheader("Streaming risk distribution")
    risk = loans.pivot_table(index="region_code", columns="risk_level", values="application_id", aggfunc="count").fillna(0)
    st.bar_chart(risk)
    st.subheader("Flattened loan events")
    st.dataframe(loans.head(500), use_container_width=True)
