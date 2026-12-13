import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

st.set_page_config(
    page_title="Pakistan E-commerce Dashboard",
    page_icon="🛒",
    layout="wide"
)

st.title("🛒 Pakistan E-commerce Analytics Dashboard")
st.caption("Interactive analysis of Pakistan's Largest E-commerce Dataset")

# Find data file. Prefer the cleaned ETL output, otherwise use the raw dataset.
CANDIDATES = [
    Path("output/cleaned_data.csv"),
    Path("data/Pakistan Largest Ecommerce Dataset.csv"),
    Path("Pakistan Largest Ecommerce Dataset.csv"),
]

data_path = next((p for p in CANDIDATES if p.exists()), None)

if data_path is None:
    st.error(
        "Dataset not found. Put your cleaned file at "
        "'output/cleaned_data.csv' or the original CSV inside the 'data' folder."
    )
    st.stop()

@st.cache_data
def load_data(path, modified_time):
    data = pd.read_csv(path, low_memory=False)
    data.columns = data.columns.str.strip().str.lower()

    # Support both the raw dataset column names and the ETL notebook names.
    rename_map = {
        "created_at": "order_date",
        "category_name_1": "category",
        "qty_ordered": "quantity",
        "customer id": "customer_id",
    }
    data = data.rename(columns=rename_map)

    required = ["order_date", "price", "quantity"]
    missing = [c for c in required if c not in data.columns]
    if missing:
        raise ValueError(f"Required columns missing from dataset: {missing}")

    data["order_date"] = pd.to_datetime(data["order_date"], errors="coerce", format="mixed")
    for col in ["price", "quantity", "grand_total", "discount_amount"]:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce")

    for col in ["category", "status", "payment_method"]:
        if col not in data.columns:
            data[col] = "unknown"
        data[col] = data[col].astype("string").str.strip().str.lower().fillna("unknown")

    data = data.dropna(subset=["order_date", "price", "quantity"])
    data = data[(data["price"] >= 0) & (data["quantity"] > 0)].copy()

    if "item_revenue" not in data.columns:
        data["item_revenue"] = data["price"] * data["quantity"]

    data["year"] = data["order_date"].dt.year
    data["month"] = data["order_date"].dt.to_period("M").astype(str)
    return data

try:
    df = load_data(str(data_path), data_path.stat().st_mtime)
except Exception as exc:
    st.error(f"Could not load the dataset: {exc}")
    st.stop()

st.sidebar.header("🔎 Dashboard Filters")

years = sorted(df["year"].dropna().unique().tolist())
selected_years = st.sidebar.multiselect("Select year", years, default=years)

categories = sorted(df["category"].dropna().unique().tolist())
selected_categories = st.sidebar.multiselect(
    "Select category", categories, default=categories
)

statuses = sorted(df["status"].dropna().unique().tolist())
selected_statuses = st.sidebar.multiselect(
    "Select order status", statuses, default=statuses
)

payments = sorted(df["payment_method"].dropna().unique().tolist())
selected_payments = st.sidebar.multiselect(
    "Select payment method", payments, default=payments
)

filtered = df[
    df["year"].isin(selected_years)
    & df["category"].isin(selected_categories)
    & df["status"].isin(selected_statuses)
    & df["payment_method"].isin(selected_payments)
].copy()

if filtered.empty:
    st.warning("No records match these filters. Change the selections in the sidebar.")
    st.stop()

# Main KPIs
total_revenue = filtered["item_revenue"].sum()
total_records = len(filtered)
average_price = filtered["price"].mean()
total_quantity = filtered["quantity"].sum()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Product Revenue", f"Rs. {total_revenue:,.0f}")
c2.metric("Records / Items", f"{total_records:,}")
c3.metric("Average Item Price", f"Rs. {average_price:,.0f}")
c4.metric("Units Ordered", f"{total_quantity:,.0f}")

st.divider()

# Revenue by category
left, right = st.columns(2)
category_sales = (
    filtered.groupby("category", as_index=False)["item_revenue"]
    .sum()
    .sort_values("item_revenue", ascending=False)
    .head(10)
)
with left:
    st.subheader("Top 10 Categories by Revenue")
    fig = px.bar(
        category_sales,
        x="item_revenue",
        y="category",
        orientation="h",
        labels={"item_revenue": "Revenue (Rs.)", "category": "Category"},
    )
    fig.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig, use_container_width=True)

# Monthly revenue
monthly = (
    filtered.groupby("month", as_index=False)["item_revenue"]
    .sum()
    .sort_values("month")
)
with right:
    st.subheader("Monthly Revenue Trend")
    fig = px.line(
        monthly,
        x="month",
        y="item_revenue",
        markers=True,
        labels={"month": "Month", "item_revenue": "Revenue (Rs.)"},
    )
    st.plotly_chart(fig, use_container_width=True)

st.divider()

left, right = st.columns(2)

# Payment method distribution
payment_counts = (
    filtered["payment_method"]
    .value_counts()
    .rename_axis("payment_method")
    .reset_index(name="transactions")
)
with left:
    st.subheader("Payment Method Distribution")
    fig = px.pie(
        payment_counts.head(10),
        names="payment_method",
        values="transactions",
        hole=0.4,
    )
    st.plotly_chart(fig, use_container_width=True)

# Order status distribution
status_counts = (
    filtered["status"]
    .value_counts()
    .rename_axis("status")
    .reset_index(name="records")
)
with right:
    st.subheader("Order Status Distribution")
    fig = px.bar(
        status_counts.head(12),
        x="status",
        y="records",
        labels={"status": "Order Status", "records": "Records"},
    )
    fig.update_layout(xaxis_tickangle=-35)
    st.plotly_chart(fig, use_container_width=True)

st.divider()

# Detail tables
st.subheader("📊 Category Performance")
category_table = (
    filtered.groupby("category")
    .agg(
        total_revenue=("item_revenue", "sum"),
        total_units=("quantity", "sum"),
        average_price=("price", "mean"),
        records=("category", "size"),
    )
    .sort_values("total_revenue", ascending=False)
    .reset_index()
)
st.dataframe(category_table, use_container_width=True)

st.subheader("🔍 Filtered Dataset Preview")
st.dataframe(filtered.head(100), use_container_width=True)

# Download filtered records
csv_data = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=csv_data,
    file_name="filtered_ecommerce_data.csv",
    mime="text/csv",
)

st.caption(
    f"Data source: {data_path} | Rows displayed after filters: {len(filtered):,}"
)
