import pandas as pd

# Load raw Seattle Airbnb data
calendar = pd.read_csv("data/raw/calendar.csv")
listings = pd.read_csv("data/raw/listings.csv")
reviews = pd.read_csv("data/raw/reviews.csv")

print("Raw data loaded")
print("Calendar:", calendar.shape)
print("Listings:", listings.shape)
print("Reviews:", reviews.shape)

# Make copies before cleaning
calendar_clean = calendar.copy()
listings_clean = listings.copy()
reviews_clean = reviews.copy()

# Convert date columns
calendar_clean["date"] = pd.to_datetime(calendar_clean["date"], errors="coerce")
reviews_clean["date"] = pd.to_datetime(reviews_clean["date"], errors="coerce")
listings_clean["host_since"] = pd.to_datetime(listings_clean["host_since"], errors="coerce")

# Clean price columns
calendar_clean["price"] = (
    calendar_clean["price"]
    .replace(r"[\$,]", "", regex=True)
    .astype(float)
)

listings_clean["price"] = (
    listings_clean["price"]
    .replace(r"[\$,]", "", regex=True)
    .astype(float)
)

# Select useful columns from listings
analysis_cols = [
    "id",
    "name",
    "neighbourhood_cleansed",
    "neighbourhood_group_cleansed",
    "property_type",
    "room_type",
    "accommodates",
    "bathrooms",
    "bedrooms",
    "price",
    "minimum_nights",
    "number_of_reviews",
    "review_scores_rating",
    "host_is_superhost",
    "amenities",
    "availability_365",
    "latitude",
    "longitude"
]

listings_clean = listings_clean[analysis_cols].copy()

# Drop duplicates
calendar_clean = calendar_clean.drop_duplicates()
listings_clean = listings_clean.drop_duplicates()
reviews_clean = reviews_clean.drop_duplicates()

# Filter listings
listings_clean = listings_clean[
    (listings_clean["number_of_reviews"] > 0) &
    (listings_clean["price"] <= 1000)
].copy()

# Clean superhost column
listings_clean["is_superhost"] = (
    listings_clean["host_is_superhost"]
    .astype(str)
    .str.lower()
    .eq("t")
)

# Count amenities
listings_clean["amenity_count"] = (
    listings_clean["amenities"]
    .astype(str)
    .str.replace("{", "", regex=False)
    .str.replace("}", "", regex=False)
    .str.replace('"', "", regex=False)
    .str.split(",")
    .apply(len)
)

# Feature engineering
listings_clean["price_per_person"] = (
    listings_clean["price"] / listings_clean["accommodates"]
)

listings_clean["price_category"] = pd.cut(
    listings_clean["price"],
    bins=[0, 75, 150, 300, 1000],
    labels=["Budget", "Mid-range", "Premium", "Luxury"]
)

# Save cleaned data
calendar_clean.to_csv("data/clean/calendar_clean.csv", index=False)
listings_clean.to_csv("data/clean/listings_clean.csv", index=False)
reviews_clean.to_csv("data/clean/reviews_clean.csv", index=False)

print("\nCleaned data saved")
print("Calendar clean:", calendar_clean.shape)
print("Listings clean:", listings_clean.shape)
print("Reviews clean:", reviews_clean.shape)

print("\nListings clean preview:")
print(listings_clean.head())

