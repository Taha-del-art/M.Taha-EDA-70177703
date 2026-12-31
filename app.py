import streamlit as st
import numpy as np
from filters import load_and_clean_data, render_sidebar_filters
import charts

st.set_page_config(page_title="E-Commerce Sales Dashboard 2024", layout="wide")

st.title("E-Commerce Sales & Customer Analytics Dashboard (2024)")
st.markdown("Interactive Exploratory Data Analysis dashboard combining sales, customer, and product datasets. Use the sidebar filters to explore all visualizations dynamically.")

df = load_and_clean_data()
filtered_df = render_sidebar_filters(df)

# KPI Cards
num_cols = list(filtered_df.select_dtypes(include=[np.number]).columns)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Total Records", f"{len(filtered_df):,}")
if num_cols:
    main_num = num_cols[0]
    k2.metric(f"Avg {main_num}", f"{filtered_df[main_num].mean():,.2f}" if len(filtered_df) else "0")
    k3.metric(f"Max {main_num}", f"{filtered_df[main_num].max():,.2f}" if len(filtered_df) else "0")
    k4.metric(f"Min {main_num}", f"{filtered_df[main_num].min():,.2f}" if len(filtered_df) else "0")

st.divider()

st.subheader("1. Distributions & Composition")
c1, c2 = st.columns(2)
with c1: st.pyplot(charts.pie_chart(filtered_df))
with c2: st.pyplot(charts.histogram_chart(filtered_df))

st.subheader("2. Trends Over Time / Sequence")
c3, c4 = st.columns(2)
with c3: st.pyplot(charts.line_chart(filtered_df))
with c4: st.pyplot(charts.area_chart(filtered_df))

st.subheader("3. Category Comparisons & Counts")
c5, c6 = st.columns(2)
with c5: st.pyplot(charts.bar_chart(filtered_df))
with c6: st.pyplot(charts.countplot_chart(filtered_df))

st.subheader("4. Relationships & Correlations")
c7, c8 = st.columns(2)
with c7: st.pyplot(charts.scatter_chart(filtered_df))
with c8: st.pyplot(charts.heatmap_chart(filtered_df))

st.subheader("5. Spread, Outliers & Density")
c9, c10 = st.columns(2)
with c9: st.pyplot(charts.box_chart(filtered_df))
with c10: st.pyplot(charts.violin_chart(filtered_df))

with st.expander("Preview Filtered Data"):
    st.dataframe(filtered_df.head(100), use_container_width=True)
