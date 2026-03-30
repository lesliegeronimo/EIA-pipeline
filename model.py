import pandas as pd
import os

# =========================================================
# PART 2: DATA MODEL
# =========================================================

# =========================================================
# 1. DATA LOADING
# =========================================================
# Load the dataset from the Parquet file generated in the previous step
df = pd.read_parquet("data/nuclear_outages.parquet")

# Display a preview of the data
print("Data preview:")
print(df.head())

# Display available columns
print("\nAvailable columns:")
print(df.columns)

# =========================================================
# 2. CLEANING / STANDARDIZATION
# =========================================================
# Rename columns for consistency (snake_case naming convention)
df = df.rename(columns={
    "percentOutage": "percent_outage"
})

# =========================================================
# 3. TABLE: dim_respondent
# =========================================================
# This dataset usually does not include a respondent field,
# so we create a default dimension if it does not exist

if "respondent" in df.columns:
    # Extract unique respondents
    dim_respondent = df[["respondent"]].drop_duplicates()
    
    # Rename column to match dimensional model naming
    dim_respondent = dim_respondent.rename(columns={
        "respondent": "respondent_id"
    })
else:
    # Create a default respondent representing total US nuclear data
    dim_respondent = pd.DataFrame({
        "respondent_id": ["NUCLEAR_TOTAL"],
        "respondent_name": ["Total Nuclear US"]
    })

# =========================================================
# 4. TABLE: dim_metric
# =========================================================
# Static dimension table describing each metric
dim_metric = pd.DataFrame({
    "metric_id": ["capacity", "outage", "percent_outage"],
    "metric_name": [
        "Capacity",
        "Outage",
        "Outage Percentage"
    ],
    "units": ["MW", "MW", "%"]
})

# =========================================================
# 5. TABLE: fact_energy
# =========================================================
# Transform dataset from wide format to long format using melt
fact_energy = df.melt(
    id_vars=["period"],  # Columns to keep fixed
    value_vars=[
        "capacity",
        "outage",
        "percent_outage"
    ],
    var_name="metric_id",   # Name of the new column for metric type
    value_name="value"      # Name of the column for metric values
)

# Add respondent_id to the fact table
if "respondent" in df.columns:
    fact_energy["respondent_id"] = df["respondent"]
else:
    fact_energy["respondent_id"] = "NUCLEAR_TOTAL"

# Create a surrogate primary key for the fact table
fact_energy["id"] = range(1, len(fact_energy) + 1)

# Reorder columns for final schema
fact_energy = fact_energy[
    ["id", "period", "respondent_id", "metric_id", "value"]
]

# =========================================================
# 6. VALIDATION
# =========================================================
# Print samples of each table to verify correctness
print("\nDim Respondent:")
print(dim_respondent.head())

print("\nDim Metric:")
print(dim_metric)

print("\nFact Energy:")
print(fact_energy.head())

# =========================================================
# 7. SAVING
# =========================================================
# Ensure output directory exists
os.makedirs("data", exist_ok=True)

# Save dimension and fact tables as Parquet files
dim_respondent.to_parquet(
    "data/dim_respondent.parquet",
    index=False
)

dim_metric.to_parquet(
    "data/dim_metric.parquet",
    index=False
)

fact_energy.to_parquet(
    "data/fact_energy.parquet",
    index=False
)

print("\nData model saved successfully")