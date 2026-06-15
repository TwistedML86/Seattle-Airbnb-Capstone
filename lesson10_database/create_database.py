import sqlite3
import pandas as pd

# Load cleaned CSV files
calendar_clean = pd.read_csv("data/clean/calendar_clean.csv")
listings_clean = pd.read_csv("data/clean/listings_clean.csv")
reviews_clean = pd.read_csv("data/clean/reviews_clean.csv")

# Connect to SQLite database
with sqlite3.connect("db/airbnb.db") as conn:
    calendar_clean.to_sql("calendar", conn, if_exists="replace", index=False)
    listings_clean.to_sql("listings", conn, if_exists="replace", index=False)
    reviews_clean.to_sql("reviews", conn, if_exists="replace", index=False)

    cursor = conn.cursor()

    print("Tables created in airbnb.db:")

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    for table in tables:
        print(table[0])

    print("\nListing count:")
    cursor.execute("SELECT COUNT(*) FROM listings")
    print(cursor.fetchone()[0])

    print("\nAverage price by room type:")
    cursor.execute("""
        SELECT room_type,
               ROUND(AVG(price), 2) AS average_price,
               COUNT(*) AS listing_count
        FROM listings
        GROUP BY room_type
        ORDER BY average_price DESC
    """)

    for row in cursor.fetchall():
        print(row)

print("\nDatabase created successfully.")
