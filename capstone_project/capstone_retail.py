"""
ISM2411 Capstone — Retail Analysis
Author: Avery Franzen
Date:   12/06/2026

Business Questions:
 1. Which product category generates the most revenue?
 2. Which region generates the most revenue?
 3. Which month generates the most revenue?
AI Disclosure: I utilized AI (ChatGPT) to explain why parts of the code and errors happened.  
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# ── 1. LOAD ───────────────────────────────────────────────────
DATA_FILE = "data/capstone_retail.csv"   # ← your dataset's file
df = pd.read_csv(DATA_FILE)
print("Raw shape:", df.shape)
print(df.head())
df.info()
print(df.isnull().sum())

# ── 2. CLEAN ──────────────────────────────────────────────────
# Document every decision with a comment explaining WHY.

# Standardize column names
df.columns = df.columns.str.lower().str.replace(" ", "_")

# Drop rows missing essential identifiers
# Reason: Cannot analyze monthly sales without an order date.
df = df.dropna(subset=["order_date"])

# Parse order_date — coerce bad dates to NaT
df["order_date"] = pd.to_datetime(
    df["order_date"], errors="coerce"
)

# Remove dates that could not be converted
# Reason: Invalid dates cannot be used for monthly analysis.
df = df.dropna(subset=["order_date"])

# Fix unit_price: strip "$" and ",", convert to float
df["unit_price"] = df["unit_price"].str.replace(
    "$", "", regex=False
)
df["unit_price"] = df["unit_price"].str.replace(
    ",", "", regex=False
)
df["unit_price"] = pd.to_numeric(
    df["unit_price"], errors="coerce"
)

# Remove rows with invalid prices
# Reason: Cannot calculate revenue without a valid price.
df = df.dropna(subset=["unit_price"])

# Exclude returns (negative unit_price)
# Reason: This analysis focuses on forward sales.
df = df[df["unit_price"] >= 0]

# Remove impossible values
# Reason: A quantity of 9999 is an unrealistic placeholder.
df = df[df["quantity_sold"] != 9999]

# Fill missing quantity_sold with median (low %, aggregate impact minimal)
df["quantity_sold"] = df["quantity_sold"].fillna(df["quantity_sold"].median())

# Fix category typos: case and spaces first, then the misspellings
# that value_counts() shows
df["product_category"] = df["product_category"].str.strip().str.title()
 
# Identified misspellings
df["product_category"] = df["product_category"].replace(
    {"Electronix": "Electronics", "Furnitu Re": "Furniture"}
)

# Corrections to misspellings

print("\nProduct categories after typo correction:")
print(df["product_category"].value_counts())

# Fill missing regions with Unknown
# Reason: We should not guess a customer's region.
df["region"] = df["region"].fillna("Unknown")

# Remove duplicates
# Reason: Duplicate transactions could inflate revenue.
df = df.drop_duplicates()

print("Clean shape:", df.shape)

print("\nMissing values after cleaning:")
print(df.isnull().sum())

# ── 3. DERIVED COLUMNS ────────────────────────────────────────
df["revenue"] = df["unit_price"] * df["quantity_sold"]
df["month"] = df["order_date"].dt.month
df["quarter"] = df["order_date"].dt.quarter

# ── 4. DESCRIPTIVE SUMMARY ───────────────────────────────────
print("\nDescriptive stats (clean):")
print(df.describe())
print("\nRevenue by region:")
print(df.groupby("region")["revenue"].sum().sort_values(ascending=False))

# ── 5. BUSINESS QUESTION 1 ────────────────────────────────────
# Which product category generates the most revenue?
# Calculate total revenue for each product category
category_revenue = df.groupby("product_category")["revenue"].sum().sort_values(ascending=False)

print("\nRevenue by Product Category:")
print(category_revenue)

# Create bar chart
plt.figure(figsize=(10, 6))
category_revenue.plot(kind="bar", color="steelblue")

plt.title("Total Revenue by Product Category")
plt.xlabel("Product Category")
plt.ylabel("Total Revenue ($)")
plt.xticks(rotation=45)
plt.tight_layout()

# Save chart BEFORE displaying it
plt.savefig("charts/revenue_by_category.png", dpi=150, bbox_inches="tight")
plt.show()

# Finding: Electronics generated the most revenue at approximately $815,000, making it the strongest revenue-generating product category.

# ── 6. BUSINESS QUESTION 2 ────────────────────────────────────
# Which region generates the most revenue?
# Calculate total revenue for each region
region_revenue = df.groupby("region")["revenue"].sum().sort_values(ascending=False)

print("\nRevenue by Region:")
print(region_revenue)

# Create bar chart
plt.figure(figsize=(9, 6))
region_revenue.plot(kind="bar", color="cornflowerblue")

plt.title("Total Revenue by Region")
plt.xlabel("Region")
plt.ylabel("Total Revenue ($)")
plt.xticks(rotation=0)
plt.tight_layout()

# Save
plt.savefig("charts/revenue_by_region.png", dpi=150, bbox_inches="tight")
plt.show()

# Finding: The South region generated the highest revenue at $612,368.57, followed by the West at $537,683.30, North at $444,026.28, East at $348,878.11, and Unknown at $54,542.30.

# ── 7. BUSINESS QUESTION 3 ────────────────────────────────────
# How does the Corporate customer segment differ from Consumer in average order size?
# Calculate average revenue for each customer segment

segment_average = df[df["customer_segment"].isin(["Consumer", "Corporate"])].groupby("customer_segment")["revenue"].mean()

print("\nAverage Order Size by Customer Segment:")
print(segment_average)

# Create bar chart
plt.figure(figsize=(9, 6))
segment_average.plot(kind="bar", color="mediumseagreen")

plt.title("Average Order Size: Consumer vs. Corporate")
plt.xlabel("Customer Segment")
plt.ylabel("Average Order Value ($)")
plt.xticks(rotation=0)
plt.tight_layout()

# Save chart before displaying it
plt.savefig("charts/average_order_by_segment.png", dpi=150, bbox_inches="tight")
plt.show()

# Finding: Corporate customers had an average order value of $642.95, compared to $317.58 for Consumer customers. This means Corporate customers spent approximately twice as much per order line as Consumer customers.

# ── 8. SAVE CLEAN DATA ────────────────────────────────────────
df.to_csv("data/clean_data.csv", index=False)
print("\nCapstone complete. Clean data saved to data/clean_data.csv")