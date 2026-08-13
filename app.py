import streamlit as st
import pandas as pd
import plotly.express as px


# ---------------------------------------------------
# PAGE CONFIGURATION
# ---------------------------------------------------
st.set_page_config(
    page_title="Sales Insight Dashboard",
    page_icon="📊",
    layout="wide"
)


# ---------------------------------------------------
# TITLE
# ---------------------------------------------------
st.title("📊 Sales Insight Dashboard")

st.subheader("Interactive Business Sales Analytics")

st.write(
    "Analyze sales performance, products, regions and trends "
    "through an interactive dashboard developed with Python."
)


# ---------------------------------------------------
# LOAD DATA
# ---------------------------------------------------
@st.cache_data
def load_data():
    data = pd.read_csv("data/sales.csv")

    data["Date"] = pd.to_datetime(data["Date"])

    data["Total_Sales"] = (
        data["Units"] * data["Unit_Price"]
    )

    data["Month"] = (
        data["Date"]
        .dt.to_period("M")
        .astype(str)
    )

    return data


df = load_data()


# ---------------------------------------------------
# SIDEBAR
# ---------------------------------------------------
st.sidebar.title("📊 Sales Dashboard")

st.sidebar.write(
    "Use the filters below to explore the sales data."
)

st.sidebar.divider()

st.sidebar.header("🔎 Filters")


# ---------------------------------------------------
# REGION FILTER
# ---------------------------------------------------
selected_region = st.sidebar.multiselect(
    "Select Region",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)


# ---------------------------------------------------
# CATEGORY FILTER
# ---------------------------------------------------
selected_category = st.sidebar.multiselect(
    "Select Category",
    options=df["Category"].unique(),
    default=df["Category"].unique()
)


# ---------------------------------------------------
# PRODUCT FILTER
# ---------------------------------------------------
selected_product = st.sidebar.multiselect(
    "Select Product",
    options=df["Product"].unique(),
    default=df["Product"].unique()
)


# ---------------------------------------------------
# DATE FILTER
# ---------------------------------------------------
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(
        df["Date"].min().date(),
        df["Date"].max().date()
    ),
    min_value=df["Date"].min().date(),
    max_value=df["Date"].max().date()
)


# ---------------------------------------------------
# APPLY FILTERS
# ---------------------------------------------------
filtered_df = df[
    (df["Region"].isin(selected_region)) &
    (df["Category"].isin(selected_category)) &
    (df["Product"].isin(selected_product))
]


if len(date_range) == 2:

    start_date, end_date = date_range

    filtered_df = filtered_df[
        (filtered_df["Date"].dt.date >= start_date) &
        (filtered_df["Date"].dt.date <= end_date)
    ]


# ---------------------------------------------------
# CHECK IF DATA EXISTS
# ---------------------------------------------------
if filtered_df.empty:

    st.warning(
        "⚠️ No sales data available for the selected filters."
    )

    st.info(
        "Change the filters in the sidebar to display results."
    )

    st.stop()


# ---------------------------------------------------
# KPI CALCULATIONS
# ---------------------------------------------------
total_sales = filtered_df["Total_Sales"].sum()

total_units = filtered_df["Units"].sum()

average_sale = filtered_df["Total_Sales"].mean()

product_sales = (
    filtered_df
    .groupby("Product")["Units"]
    .sum()
)

top_product = product_sales.idxmax()

top_product_units = product_sales.max()


# ---------------------------------------------------
# KPIs
# ---------------------------------------------------
st.subheader("📌 Key Performance Indicators")

col1, col2, col3, col4 = st.columns(4)


with col1:

    st.metric(
        label="💰 Total Sales",
        value=f"${total_sales:,.2f}"
    )


with col2:

    st.metric(
        label="📦 Units Sold",
        value=f"{total_units:,}"
    )


with col3:

    st.metric(
        label="🏆 Top Product",
        value=top_product,
        delta=f"{top_product_units} units"
    )


with col4:

    st.metric(
        label="📊 Average Sale",
        value=f"${average_sale:,.2f}"
    )


st.divider()


# ---------------------------------------------------
# SALES BY PRODUCT
# ---------------------------------------------------
sales_by_product = (
    filtered_df
    .groupby(
        "Product",
        as_index=False
    )["Total_Sales"]
    .sum()
    .sort_values(
        "Total_Sales",
        ascending=False
    )
)


st.subheader("📦 Sales by Product")


fig_product = px.bar(
    sales_by_product,
    x="Product",
    y="Total_Sales",
    title="Total Sales by Product",
    labels={
        "Product": "Product",
        "Total_Sales": "Sales ($)"
    }
)


st.plotly_chart(
    fig_product,
    use_container_width=True
)


# ---------------------------------------------------
# MONTHLY SALES
# ---------------------------------------------------
sales_by_month = (
    filtered_df
    .groupby(
        "Month",
        as_index=False
    )["Total_Sales"]
    .sum()
)


st.subheader("📈 Monthly Sales Trend")


fig_month = px.line(
    sales_by_month,
    x="Month",
    y="Total_Sales",
    markers=True,
    title="Sales Evolution by Month",
    labels={
        "Month": "Month",
        "Total_Sales": "Sales ($)"
    }
)


st.plotly_chart(
    fig_month,
    use_container_width=True
)


# ---------------------------------------------------
# SALES BY REGION
# ---------------------------------------------------
sales_by_region = (
    filtered_df
    .groupby(
        "Region",
        as_index=False
    )["Total_Sales"]
    .sum()
)


st.subheader("🌎 Sales Distribution by Region")


fig_region = px.pie(
    sales_by_region,
    names="Region",
    values="Total_Sales",
    hole=0.4,
    title="Sales Share by Region"
)


st.plotly_chart(
    fig_region,
    use_container_width=True
)


# ---------------------------------------------------
# SALES DATASET
# ---------------------------------------------------
st.divider()

st.subheader("📋 Sales Dataset")


st.dataframe(
    filtered_df,
    use_container_width=True,
    hide_index=True,
    column_config={

        "Date": st.column_config.DateColumn(
            "Date",
            format="DD/MM/YYYY"
        ),

        "Unit_Price": st.column_config.NumberColumn(
            "Unit Price",
            format="$%.2f"
        ),

        "Total_Sales": st.column_config.NumberColumn(
            "Total Sales",
            format="$%.2f"
        )
    }
)


# ---------------------------------------------------
# DOWNLOAD DATA
# ---------------------------------------------------
csv = filtered_df.to_csv(
    index=False
).encode("utf-8")


st.download_button(
    label="⬇️ Download Filtered Data",
    data=csv,
    file_name="filtered_sales_data.csv",
    mime="text/csv"
)


# ---------------------------------------------------
# FOOTER
# ---------------------------------------------------
st.divider()

st.caption(
    "Sales Insight Dashboard | "
    "Built with Python, Pandas, Streamlit and Plotly"
)