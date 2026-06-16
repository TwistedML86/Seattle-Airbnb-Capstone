import sqlite3
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "db" / "airbnb.db"
CLEAN_PATH = ROOT / "data" / "clean" / "listings_clean.csv"

st.set_page_config(page_title="Seattle Airbnb Dashboard", layout="wide")

st.title("Seattle Airbnb Capstone Dashboard")
st.write("This dashboard explores Seattle Airbnb listings by neighborhood, room type, price, and review score.")

# If database is missing, recreate it from cleaned CSV
if not DB_PATH.exists():
    listings_clean = pd.read_csv(CLEAN_PATH)
    with sqlite3.connect(DB_PATH) as conn:
        listings_clean.to_sql("listings", conn, if_exists="replace", index=False)

# Load data from SQLite
with sqlite3.connect(DB_PATH) as conn:
    df = pd.read_sql_query("SELECT * FROM listings", conn)

st.subheader("Dataset Preview")
st.write(df.head())

# Sidebar filters
st.sidebar.header("Filters")

neighborhoods = sorted(df["neighbourhood_group_cleansed"].dropna().unique())
selected_neighborhoods = st.sidebar.multiselect(
    "Choose neighborhood group:",
    neighborhoods,
    default=neighborhoods
)

room_types = sorted(df["room_type"].dropna().unique())
selected_room_types = st.sidebar.multiselect(
    "Choose room type:",
    room_types,
    default=room_types
)

max_price = int(df["price"].max())
price_range = st.sidebar.slider(
    "Choose price range:",
    0,
    max_price,
    (0, max_price)
)

filtered_df = df[
    (df["neighbourhood_group_cleansed"].isin(selected_neighborhoods)) &
    (df["room_type"].isin(selected_room_types)) &
    (df["price"] >= price_range[0]) &
    (df["price"] <= price_range[1])
]

st.subheader("Filtered Data")
st.write("Rows after filtering:", len(filtered_df))

# Key numbers
col1, col2, col3 = st.columns(3)

col1.metric("Listings", len(filtered_df))
col2.metric("Average Price", f"${filtered_df['price'].mean():.2f}")
col3.metric("Average Rating", f"{filtered_df['review_scores_rating'].mean():.2f}")

# Visualization 1
st.subheader("Average Price by Neighborhood Group")

neighborhood_price = (
    filtered_df.groupby("neighbourhood_group_cleansed")["price"]
    .mean()
    .reset_index()
    .sort_values("price", ascending=False)
)

fig1 = px.bar(
    neighborhood_price,
    x="neighbourhood_group_cleansed",
    y="price",
    title="Average Price by Neighborhood Group",
    labels={
        "neighbourhood_group_cleansed": "Neighborhood Group",
        "price": "Average Price"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# Visualization 2
st.subheader("Listings by Room Type")

room_counts = (
    filtered_df["room_type"]
    .value_counts()
    .reset_index()
)

room_counts.columns = ["room_type", "count"]

fig2 = px.pie(
    room_counts,
    names="room_type",
    values="count",
    title="Listings by Room Type"
)

st.plotly_chart(fig2, use_container_width=True)

# Visualization 3
st.subheader("Price vs Review Score")

fig3 = px.scatter(
    filtered_df,
    x="review_scores_rating",
    y="price",
    color="room_type",
    hover_data=["neighbourhood_group_cleansed", "price_category"],
    title="Price vs Review Score",
    labels={
        "review_scores_rating": "Review Score",
        "price": "Price"
    }
)

st.plotly_chart(fig3, use_container_width=True)

st.write("This project uses cleaned Seattle Airbnb data, SQLite, Pandas, Plotly, and Streamlit.")
