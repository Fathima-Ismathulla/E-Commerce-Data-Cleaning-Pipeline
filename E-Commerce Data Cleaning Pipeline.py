
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta


np.random.seed(42)
random.seed(42)

print("==================================")
print("E-Commerce Data Cleaning Pipeline")
print("=================================")

print("\nE-Commerce Data Cleaning Pipeline Started")

# ==========================================
# 1. CREATE 1000 ORDERS
# ==========================================

products = [
    "Laptop", "Mobile Phone", "Headphones",
    "Keyboard", "Mouse", "Monitor",
    "Tablet", "USB Cable", "Smart Watch", "Speaker"
]

categories = [
    "Electronics", "Accessories", "Computers"
]

cities = [
    "Colombo", "Kandy", "Galle",
    "Jaffna", "Kurunegala", "Negombo"
]

data = []

for i in range(1, 1001):

    product = random.choice(products)
    category = random.choice(categories)
    quantity = random.randint(1, 10)
    price = round(random.uniform(100, 50000), 2)
    city = random.choice(cities)

    order_date = datetime(2025, 1, 1) + timedelta(
        days=random.randint(0, 364)
    )

    data.append([
        f"ORD{i:04d}",
        f"CUST{random.randint(1, 300):04d}",
        product,
        category,
        quantity,
        price,
        city,
        order_date.strftime("%Y-%m-%d")
    ])

df = pd.DataFrame(data, columns=[
    "Order ID",
    "Customer ID",
    "Product",
    "Category",
    "Quantity",
    "Price",
    "City",
    "Order Date"
])

print("\nOriginal Dataset Created")
print("Original Records:", len(df))

# ==========================================
# 2. ADD PROBLEMS
# ==========================================

# Missing Prices
missing_index = random.sample(list(df.index), 50)
df.loc[missing_index, "Price"] = np.nan

# Duplicate Orders
duplicates = df.sample(20, random_state=42)
df = pd.concat([df, duplicates], ignore_index=True)

# Invalid Quantities
invalid_index = random.sample(list(df.index), 30)

for i, idx in enumerate(invalid_index):
    df.loc[idx, "Quantity"] = 0 if i % 2 == 0 else -5

# Inconsistent City Names
city_changes = {
    "Colombo": ["colombo", "COLOMBO"],
    "Kandy": ["kandy", "KANDY"],
    "Galle": ["galle", "GALLE"],
    "Jaffna": ["jaffna", "JAFFNA"],
    "Kurunegala": ["kurunegala", "KURUNEGALA"],
    "Negombo": ["negombo", "NEGOMBO"]
}

for city, variations in city_changes.items():

    indexes = df[df["City"] == city].sample(
        n=10, random_state=42
    ).index

    for idx in indexes:
        df.loc[idx, "City"] = random.choice(variations)

# Incorrect Date Formats
date_index = random.sample(list(df.index), 30)

for idx in date_index:
    df.loc[idx, "Order Date"] = "invalid-date"

# =============
# Final Output
# =============

    # Raw
df.to_csv("raw_orders.csv", index=False)

print("\nRaw Dataset Saved")
print("Raw Records:", len(df))


clean_df = df.copy()

# ======
# Bonus 
# ======

# Create - Cleaning Log
cleaning_log = []

def log_cleaning(operation, affected, description):
    cleaning_log.append({
        "Operation": operation,
        "Records_Affected": affected,
        "Description": description
    })


clean_df.columns = [
    "Order_ID",
    "Customer_ID",
    "Product",
    "Category",
    "Quantity",
    "Price",
    "City",
    "Order_Date"
]

log_cleaning(
    "Column Names",
    8,
    "Renamed columns using consistent snake_case."
)


before = len(clean_df)

clean_df = clean_df.drop_duplicates(
    subset=["Order_ID"],
    keep="first"
)

removed = before - len(clean_df)

log_cleaning(
    "Duplicate Removal",
    removed,
    "Removed duplicate orders using Order_ID."
)


missing_count = clean_df["Price"].isna().sum()

clean_df["Price"] = clean_df.groupby(
    "Product"
)["Price"].transform(
    lambda x: x.fillna(x.median())
)

clean_df["Price"] = clean_df["Price"].fillna(
    clean_df["Price"].median()
)

log_cleaning(
    "Missing Prices",
    missing_count,
    "Filled missing prices using product median and overall median fallback."
)


before = len(clean_df)

clean_df["Quantity"] = pd.to_numeric(
    clean_df["Quantity"], errors="coerce"
)

clean_df = clean_df[
    clean_df["Quantity"].notna() &
    (clean_df["Quantity"] > 0)
].copy()

removed = before - len(clean_df)

clean_df["Quantity"] = clean_df["Quantity"].astype(int)

log_cleaning(
    "Invalid Quantities",
    removed,
    "Removed zero, negative and non-numeric quantities."
)


city_map = {
    "colombo": "Colombo",
    "kandy": "Kandy",
    "galle": "Galle",
    "jaffna": "Jaffna",
    "kurunegala": "Kurunegala",
    "negombo": "Negombo"
}

before_city = clean_df["City"].copy()

clean_df["City"] = (
    clean_df["City"]
    .astype(str)
    .str.strip()
    .str.lower()
    .map(city_map)
)

changed = int((before_city != clean_df["City"]).sum())

log_cleaning(
    "City Standardization",
    changed,
    "Standardized city names and capitalization."
)


def convert_date(value):

    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%m/%d/%Y",
        "%d/%m/%Y"
    ]

    for fmt in formats:
        try:
            return pd.to_datetime(
                value, format=fmt
            )
        except (ValueError, TypeError):
            continue

    return pd.NaT

clean_df["Order_Date"] = clean_df[
    "Order_Date"
].apply(convert_date)

before = len(clean_df)

clean_df = clean_df[
    clean_df["Order_Date"].notna()
].copy()

removed = before - len(clean_df)

clean_df["Order_Date"] = (
    clean_df["Order_Date"].dt.strftime("%Y-%m-%d")
)

log_cleaning(
    "Date Conversion",
    removed,
    "Converted valid dates to YYYY-MM-DD and removed invalid dates."
)


clean_df = clean_df.dropna(
    subset=[
        "Order_ID", "Customer_ID", "Product",
        "Category", "Quantity", "Price",
        "City", "Order_Date"
    ]
)

clean_df = clean_df.sort_values(
    "Order_ID"
).reset_index(drop=True)

    # Clean
clean_df.to_csv("clean_orders.csv", index=False)

# Cleaning Lod display
log_df = pd.DataFrame(cleaning_log)

print("\n========== CLEANING LOG ==========\n")
print(log_df.to_string(index=False))


print("\n========== FINAL RESULTS ==========\n")

print("Raw Dataset Records:", len(df))
print("Clean Dataset Records:", len(clean_df))

print(
    "Duplicate Orders:",
    clean_df["Order_ID"].duplicated().sum()
)

print(
    "Missing Values:",
    clean_df.isnull().sum().sum()
)

print(
    "Invalid Quantities:",
    (clean_df["Quantity"] <= 0).sum()
)

print("\nFinal Dataset Preview:\n")
print(clean_df.head(10))

print("\nFiles Created Successfully:")
print("1. raw_orders.csv")
print("2. clean_orders.csv")

print("\nE-Commerce Data Cleaning Completed!")


raw = pd.read_csv("raw_orders.csv")
clean = pd.read_csv("clean_orders.csv")

print("\n========== RAW DATASET ==========")
print(raw.shape)

print("\n========== CLEAN DATASET ==========")
print(clean.shape)

print("\n========== CLEAN DATA TYPES ==========\n")
print(clean.dtypes)

print("\n========== CITY VALUES ==========\n")
print(clean["City"].unique())

print("\n========== DATE FORMAT ==========\n")
print(clean["Order_Date"].head())

print("\n========== COLUMN NAMES ==========\n")
print(clean.columns.tolist())

print("\n====================================")
