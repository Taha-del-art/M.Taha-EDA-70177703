# E-Commerce Sales Data Visualization Dashboard (2024)

Interactive Streamlit dashboard built for the Exploratory Data Analysis course project.

## Datasets Used
Located in `data/` (original filenames preserved):
- `E-commerece sales data 2024.csv`
- `customer_details.csv`
- `product_details.csv`
- **Source:** *(Paste your Kaggle dataset URL here)*
- **License:** *(Paste the dataset license here, e.g., CC0 / Open Data)*

## Features
- Data cleaning and merging in `filters.py` (duplicate removal, missing value handling, date/price parsing).
- 10 required charts built with Matplotlib & Seaborn: Pie, Histogram, Line, Bar, Scatter, Box, Heatmap, Area, Count Plot, and Violin Plot.
- Linked sidebar filters (Search, Date Range, Category, Multi-Select, Numerical Slider, Reset).
- KPI cards summarizing filtered records.

## Run Locally
```bash
pip install -r requirements.txt
streamlit run app.py
