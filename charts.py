import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import pandas as pd

sns.set_theme(style="whitegrid", palette="crest")
PRIMARY_COLOR = "#2A6F97"

def _get_cols(df: pd.DataFrame):
    num_cols = list(df.select_dtypes(include=[np.number]).columns)
    cat_cols = [c for c in df.select_dtypes(include=["object", "category"]).columns if 2 <= df[c].nunique() <= 30]
    date_cols = list(df.select_dtypes(include=["datetime64[ns]", "datetime64"]).columns)
    return num_cols, cat_cols, date_cols

def _empty_fig(title):
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.text(0.5, 0.5, "Not enough data for this chart", ha="center", va="center")
    ax.set_title(title)
    ax.axis("off")
    return fig

def pie_chart(df):
    _, cat_cols, _ = _get_cols(df)
    if not cat_cols or df.empty:
        return _empty_fig("Pie Chart")
    col = cat_cols[0]
    counts = df[col].value_counts().head(6)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.pie(counts.values, labels=counts.index, autopct="%1.1f%%", startangle=140)
    ax.set_title(f"Distribution of {col}")
    return fig

def histogram_chart(df):
    num_cols, _, _ = _get_cols(df)
    if not num_cols or df.empty:
        return _empty_fig("Histogram")
    col = num_cols[0]
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.histplot(df[col].dropna(), bins=25, kde=True, color=PRIMARY_COLOR, ax=ax)
    ax.set_title(f"Histogram of {col}")
    ax.set_xlabel(col)
    ax.set_ylabel("Frequency")
    return fig

def line_chart(df):
    num_cols, _, date_cols = _get_cols(df)
    if not num_cols or df.empty:
        return _empty_fig("Line Chart")
    ncol = num_cols[0]
    fig, ax = plt.subplots(figsize=(6, 4))
    if date_cols:
        dcol = date_cols[0]
        series = df.dropna(subset=[dcol]).groupby(df[dcol].dt.to_period("M"))[ncol].mean()
        series.index = series.index.astype(str)
        ax.plot(series.index, series.values, marker="o", color=PRIMARY_COLOR, label=ncol)
        ax.set_xlabel(dcol)
        plt.xticks(rotation=45)
    else:
        ax.plot(range(len(df)), df[ncol].values, color=PRIMARY_COLOR, label=ncol)
        ax.set_xlabel("Record Index")
    ax.set_title(f"Trend of {ncol}")
    ax.set_ylabel(ncol)
    ax.legend()
    return fig

def bar_chart(df):
    num_cols, cat_cols, _ = _get_cols(df)
    if not num_cols or not cat_cols or df.empty:
        return _empty_fig("Bar Chart")
    ccol, ncol = cat_cols[0], num_cols[0]
    grouped = df.groupby(ccol)[ncol].mean().sort_values(ascending=False).head(10)
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.barplot(x=grouped.index, y=grouped.values, color=PRIMARY_COLOR, ax=ax)
    ax.set_title(f"Average {ncol} by {ccol}")
    ax.set_xlabel(ccol)
    ax.set_ylabel(f"Avg {ncol}")
    plt.xticks(rotation=45, ha="right")
    return fig

def scatter_chart(df):
    num_cols, cat_cols, _ = _get_cols(df)
    if len(num_cols) < 2 or df.empty:
        return _empty_fig("Scatter Plot")
    xcol, ycol = num_cols[0], num_cols[1]
    hue = cat_cols[0] if cat_cols else None
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.scatterplot(data=df.head(1000), x=xcol, y=ycol, hue=hue, ax=ax)
    ax.set_title(f"{xcol} vs {ycol}")
    return fig

def box_chart(df):
    num_cols, cat_cols, _ = _get_cols(df)
    if not num_cols or not cat_cols or df.empty:
        return _empty_fig("Box Plot")
    ccol, ncol = cat_cols[0], num_cols[0]
    top_cats = df[ccol].value_counts().head(6).index
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.boxplot(data=df[df[ccol].isin(top_cats)], x=ccol, y=ncol, ax=ax)
    ax.set_title(f"Spread of {ncol} by {ccol}")
    plt.xticks(rotation=45, ha="right")
    return fig

def heatmap_chart(df):
    num_cols, _, _ = _get_cols(df)
    if len(num_cols) < 2 or df.empty:
        return _empty_fig("Correlation Heatmap")
    corr = df[num_cols].corr()
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="crest", ax=ax)
    ax.set_title("Correlation Heatmap")
    return fig

def area_chart(df):
    num_cols, _, date_cols = _get_cols(df)
    if not num_cols or df.empty:
        return _empty_fig("Area Chart")
    ncol = num_cols[0]
    fig, ax = plt.subplots(figsize=(6, 4))
    if date_cols:
        dcol = date_cols[0]
        cum = df.dropna(subset=[dcol]).sort_values(dcol).set_index(dcol)[ncol].cumsum()
        ax.fill_between(cum.index, cum.values, alpha=0.4, color=PRIMARY_COLOR)
        ax.plot(cum.index, cum.values, color=PRIMARY_COLOR, label=f"Cumulative {ncol}")
        ax.set_xlabel(dcol)
    else:
        cum = df[ncol].cumsum().reset_index(drop=True)
        ax.fill_between(cum.index, cum.values, alpha=0.4, color=PRIMARY_COLOR)
        ax.plot(cum.index, cum.values, color=PRIMARY_COLOR, label=f"Cumulative {ncol}")
        ax.set_xlabel("Record Index")
    ax.set_title(f"Cumulative Trend of {ncol}")
    ax.set_ylabel(f"Cumulative {ncol}")
    ax.legend()
    return fig

def countplot_chart(df):
    _, cat_cols, _ = _get_cols(df)
    if not cat_cols or df.empty:
        return _empty_fig("Count Plot")
    col = cat_cols[1] if len(cat_cols) > 1 else cat_cols[0]
    top_cats = df[col].value_counts().head(8).index
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.countplot(data=df[df[col].isin(top_cats)], x=col, order=top_cats, color=PRIMARY_COLOR, ax=ax)
    ax.set_title(f"Count Plot of {col}")
    ax.set_xlabel(col)
    ax.set_ylabel("Count")
    plt.xticks(rotation=45, ha="right")
    return fig

def violin_chart(df):
    num_cols, cat_cols, _ = _get_cols(df)
    if not num_cols or not cat_cols or df.empty:
        return _empty_fig("Violin Plot")
    ccol, ncol = cat_cols[0], num_cols[0]
    top_cats = df[ccol].value_counts().head(6).index
    fig, ax = plt.subplots(figsize=(6, 4))
    sns.violinplot(data=df[df[ccol].isin(top_cats)], x=ccol, y=ncol, ax=ax)
    ax.set_title(f"Violin Plot of {ncol} by {ccol}")
    plt.xticks(rotation=45, ha="right")
    return fig
