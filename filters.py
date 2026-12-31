from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"

@st.cache_data
def load_and_clean_data():
    sales = pd.read_csv(DATA_DIR / "E-commerece sales data 2024.csv")
    customers = pd.read_csv(DATA_DIR / "customer_details.csv")
    products = pd.read_csv(DATA_DIR / "product_details.csv")

    # Standardize column names (spaces -> underscores, strip)
    for d in (sales, customers, products):
        d.columns = d.columns.str.strip().str.replace(" ", "_").str.replace("-", "_")

    # Auto-detect merge keys (case-insensitive)
    def find_col(df, candidates):
        lower_map = {c.lower(): c for c in df.columns}
        for cand in candidates:
            if cand.lower() in lower_map:
                return lower_map[cand.lower()]
        return None

    # Merge customers if common key exists
    cust_key_s = find_col(sales, ["user_id", "customer_id"])
    cust_key_c = find_col(customers, ["user_id", "customer_id"])
    df = sales.copy()
    if cust_key_s and cust_key_c:
        df = df.merge(customers, left_on=cust_key_s, right_on=cust_key_c, how="left", suffixes=("", "_cust"))

    # Merge products if common key exists
    prod_key_s = find_col(df, ["product_id", "uniq_id"])
    prod_key_p = find_col(products, ["product_id", "uniq_id", "Uniq_Id"])
    if prod_key_s and prod_key_p:
        df = df.merge(products, left_on=prod_key_s, right_on=prod_key_p, how="left", suffixes=("", "_prod"))

    # Clean duplicates & missing values
    df = df.drop_duplicates()

    # Parse any date-like column
    for col in df.columns:
        if "date" in col.lower() or "time" in col.lower():
            parsed = pd.to_datetime(df[col], errors="coerce")
            if parsed.notna().sum() > 0:
                df[col] = parsed

    # Clean price/numeric-looking object columns (e.g., "$25.99")
    for col in df.select_dtypes(include="object").columns:
        if any(k in col.lower() for k in ["price", "amount", "cost", "total", "sales", "purchase"]):
            cleaned = df[col].astype(str).str.replace(r"[^0-9.\-]", "", regex=True)
            num = pd.to_numeric(cleaned, errors="coerce")
            if num.notna().sum() > len(df) * 0.5:
                df[col] = num

    # Fill remaining missing values simply
    for col in df.select_dtypes(include=[np.number]).columns:
        df[col] = df[col].fillna(df[col].median())
    for col in df.select_dtypes(include=["object", "category"]).columns:
        df[col] = df[col].fillna("Unknown").astype(str)

    return df


def render_sidebar_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.header("Dashboard Filters")

    if st.sidebar.button("Reset / Clear Filters"):
        st.session_state.clear()
        st.rerun()

    filtered = df.copy()

    # 1. Search / Text Filter
    search_text = st.sidebar.text_input("Search Keyword", value="")
    if search_text.strip():
        mask = filtered.astype(str).apply(
            lambda r: r.str.contains(search_text.strip(), case=False, na=False).any(), axis=1
        )
        filtered = filtered[mask]

    # 2. Date / Time Range Filter
    date_cols = list(filtered.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns)
    if date_cols:
        dcol = date_cols[0]
        min_d = filtered[dcol].dropna().min().date()
        max_d = filtered[dcol].dropna().max().date()
        date_range = st.sidebar.date_input(f"Date Range ({dcol})", value=(min_d, max_d), min_value=min_d, max_value=max_d)
        if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
            start_d, end_d = date_range
            filtered = filtered[(filtered[dcol].dt.date >= start_d) & (filtered[dcol].dt.date <= end_d)]

    # 3. Category Filter (dropdown)
    cat_cols = [c for c in filtered.select_dtypes(include=["object", "category"]).columns if 2 <= filtered[c].nunique() <= 50]
    if cat_cols:
        primary_cat = cat_cols[0]
        opts = ["All"] + sorted(filtered[primary_cat].unique().tolist())
        selected_cat = st.sidebar.selectbox(f"Category ({primary_cat})", opts)
        if selected_cat != "All":
            filtered = filtered[filtered[primary_cat] == selected_cat]

    # 4. Multi-Select Filter
    if len(cat_cols) > 1:
        multi_col = cat_cols[1]
        multi_opts = sorted(filtered[multi_col].unique().tolist())
        selected_multi = st.sidebar.multiselect(f"Multi-Select ({multi_col})", multi_opts, default=multi_opts)
        if selected_multi:
            filtered = filtered[filtered[multi_col].isin(selected_multi)]

    # 5. Numerical Range Slider
    num_cols = list(filtered.select_dtypes(include=[np.number]).columns)
    if num_cols:
        ncol = num_cols[0]
        min_v = float(filtered[ncol].min()) if len(filtered) else 0.0
        max_v = float(filtered[ncol].max()) if len(filtered) else 1.0
        if min_v < max_v:
            v_range = st.sidebar.slider(f"Range ({ncol})", min_v, max_v, (min_v, max_v))
            filtered = filtered[(filtered[ncol] >= v_range[0]) & (filtered[ncol] <= v_range[1])]

    return filtered
