from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent

DATA_FILES = {
    "Customer Purchases": "customer_details.csv",
    "E-Commerce Interactions": "E-commerece sales data 2024.csv",
    "Product Catalog": "product_details.csv",
}


def _resolve_data_dir() -> Path:
    candidates = [
        BASE_DIR / "dashboard_project" / "data",
        BASE_DIR / "data",
        Path.cwd() / "dashboard_project" / "data",
        Path.cwd() / "data",
    ]
    for path in candidates:
        if (path / "E-commerece sales data 2024.csv").exists():
            return path
    return BASE_DIR / "dashboard_project" / "data"


def _clean_numeric_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_numeric_dtype(series):
        return pd.to_numeric(series, errors="coerce")
    cleaned = series.astype(str).str.replace(r"[^0-9.\-]", "", regex=True)
    return pd.to_numeric(cleaned, errors="coerce")


@st.cache_data
def load_dataset(dataset_name: str) -> pd.DataFrame:
    data_dir = _resolve_data_dir()
    file_path = data_dir / DATA_FILES[dataset_name]
    df = pd.read_csv(file_path)

    drop_cols = [c for c in df.columns if str(c).startswith("Unnamed:") and df[c].isna().all()]
    if drop_cols:
        df = df.drop(columns=drop_cols)

    df = df.drop_duplicates().copy()

    if dataset_name == "E-Commerce Interactions":
        if "Time stamp" in df.columns:
            df["Time stamp"] = pd.to_datetime(df["Time stamp"], errors="coerce")
        if "Interaction type" in df.columns:
            df["Interaction type"] = df["Interaction type"].fillna("Unknown").astype(str).str.strip()
    elif dataset_name == "Customer Purchases":
        for col in ["Purchase Amount (USD)", "Review Rating", "Previous Purchases", "Age"]:
            if col in df.columns:
                df[col] = _clean_numeric_series(df[col])
    elif dataset_name == "Product Catalog":
        for col in ["List Price", "Selling Price"]:
            if col in df.columns:
                df[col] = _clean_numeric_series(df[col])
        if "Category" in df.columns:
            df["Category"] = df["Category"].fillna("Uncategorized").astype(str).str.strip()

    for col in df.select_dtypes(include=[np.number]).columns:
        if df[col].notna().any():
            df[col] = df[col].fillna(df[col].median())
    for col in df.select_dtypes(include=["object", "category"]).columns:
        df[col] = df[col].fillna("Unknown").astype(str)

    return df


# Backward-compatible alias in case app.py calls load_and_clean_data()
@st.cache_data
def load_and_clean_data() -> pd.DataFrame:
    return load_dataset("Customer Purchases")


def render_filters(df: pd.DataFrame, dataset_name: str = "Customer Purchases") -> pd.DataFrame:
    st.sidebar.header("Filters")

    if st.sidebar.button("Reset / Clear Filters", use_container_width=True):
        for k in list(st.session_state.keys()):
            if k.startswith("flt_"):
                del st.session_state[k]
        st.rerun()

    filtered = df.copy()

    search_q = st.sidebar.text_input("Search Keyword", key=f"flt_search_{dataset_name}")
    if search_q.strip():
        mask = filtered.astype(str).apply(
            lambda r: r.str.contains(search_q.strip(), case=False, na=False).any(),
            axis=1,
        )
        filtered = filtered[mask]

    date_cols = [
        c for c in filtered.columns
        if pd.api.types.is_datetime64_any_dtype(filtered[c]) and filtered[c].notna().any()
    ]
    if date_cols:
        dcol = date_cols[0]
        min_d = filtered[dcol].min().date()
        max_d = filtered[dcol].max().date()
        picked = st.sidebar.date_input(
            f"Date Range ({dcol})",
            value=(min_d, max_d),
            min_value=min_d,
            max_value=max_d,
            key=f"flt_date_{dataset_name}",
        )
        if isinstance(picked, (tuple, list)) and len(picked) == 2:
            start_d, end_d = picked
            valid_dates = filtered[dcol].notna()
            filtered = filtered[
                valid_dates
                & (filtered[dcol].dt.date >= start_d)
                & (filtered[dcol].dt.date <= end_d)
            ]

    cat_cols = [
        c for c in filtered.select_dtypes(include=["object", "category"]).columns
        if 2 <= filtered[c].nunique() <= 40
    ]
    if cat_cols:
        c1 = cat_cols[0]
        options = ["All"] + sorted(filtered[c1].unique().tolist())
        selected_cat = st.sidebar.selectbox(f"Category ({c1})", options, key=f"flt_cat_{dataset_name}")
        if selected_cat != "All":
            filtered = filtered[filtered[c1] == selected_cat]

    if len(cat_cols) > 1:
        c2 = cat_cols[1]
        multi_opts = sorted(filtered[c2].unique().tolist())
        selected_multi = st.sidebar.multiselect(
            f"Multi-Select ({c2})",
            options=multi_opts,
            default=multi_opts[: min(10, len(multi_opts))],
            key=f"flt_multi_{dataset_name}",
        )
        if selected_multi:
            filtered = filtered[filtered[c2].isin(selected_multi)]

    num_cols = [c for c in filtered.select_dtypes(include=[np.number]).columns if filtered[c].notna().any()]
    if num_cols:
        ncol = num_cols[0]
        min_v = float(filtered[ncol].min())
        max_v = float(filtered[ncol].max())
        if min_v < max_v:
            low, high = st.sidebar.slider(
                f"Range ({ncol})",
                min_value=min_v,
                max_value=max_v,
                value=(min_v, max_v),
                key=f"flt_num_{dataset_name}",
            )
            filtered = filtered[(filtered[ncol] >= low) & (filtered[ncol] <= high)]

    return filtered


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    return render_filters(df, "Customer Purchases")
