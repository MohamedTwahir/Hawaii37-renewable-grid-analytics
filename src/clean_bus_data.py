
import pandas as pd
from pathlib import Path

# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

BUS_FILE = PROJECT_DIR / "data" / "raw" / "Bus_data.csv"

OUTPUT_FILE = (
    PROJECT_DIR / "data" / "processed" / "analysis_ready_bus_data.csv"
)

REPORT_FILE = (
    PROJECT_DIR / "data" / "processed" / "cleaning_report.csv"
)


# ============================================================
# 2. LOAD ORIGINAL BUS DATA
# ============================================================

bus_df = pd.read_csv(BUS_FILE, header=1)

print("\nOriginal bus dataset loaded.")
print(f"Number of buses: {len(bus_df)}")
print(f"Number of columns: {len(bus_df.columns)}")


# ============================================================
# 3. BASIC DATA VALIDATION
# ============================================================

# Check for duplicate bus numbers
if bus_df["Number"].duplicated().any():
    duplicates = bus_df.loc[
        bus_df["Number"].duplicated(keep=False), "Number"
    ].tolist()

    raise ValueError(f"Duplicate bus numbers found: {duplicates}")

# Check for missing bus numbers
if bus_df["Number"].isna().any():
    raise ValueError("Missing bus numbers found.")

# Confirm expected bus count
if len(bus_df) != 37:
    raise ValueError(
        f"Expected 37 buses, but found {len(bus_df)}."
    )

print("Basic validation passed: 37 unique buses.")


# ============================================================
# 4. VALIDATED MISSING-VALUE REPLACEMENTS
# ============================================================

# These columns have been cross-checked against their
# corresponding PowerWorld equipment exports.

validated_zero_columns = [
    "Gen MW",
    "Gen Mvar",
    "Load MW",
    "Load Mvar",
    "Switched Shunts Mvar",
    "Dist MW",
    "Dist Mvar"
]

cleaning_records = []

for column in validated_zero_columns:

    # Number of missing values before cleaning
    missing_before = bus_df[column].isna().sum()

    # Replace validated missing values with zero
    bus_df[column] = bus_df[column].fillna(0)

    # Record the cleaning operation
    cleaning_records.append({
        "Column": column,
        "Missing Before": missing_before,
        "Values Replaced With Zero": missing_before,
        "Missing After": bus_df[column].isna().sum()
    })


# ============================================================
# 5. CHECK THE CLEANED DATASET
# ============================================================

print("\nMissing values after cleaning:")

print(bus_df.isna().sum())

# Confirm validated columns no longer contain missing values
for column in validated_zero_columns:

    if bus_df[column].isna().any():
        raise ValueError(
            f"Cleaning failed for column: {column}"
        )

# Check bus count again
assert len(bus_df) == 37

# Confirm bus numbers remain unique
assert bus_df["Number"].is_unique


# ============================================================
# 5B. INVESTIGATE REMAINING MISSING VALUES
# ============================================================

remaining_missing = bus_df[
    bus_df["Dist MW"].isna() |
    bus_df["Dist Mvar"].isna()
][
    ["Number", "Name", "Nom kV", "Dist MW", "Dist Mvar"]
]

print("\nBuses with missing distributed-resource values:")
print(remaining_missing.to_string(index=False))


# ============================================================
# 6. SAVE CLEANED DATASET
# ============================================================

bus_df.to_csv(OUTPUT_FILE, index=False)

print("\nAnalysis-ready dataset saved successfully.")
print(f"File: {OUTPUT_FILE}")


# ============================================================
# 7. SAVE CLEANING REPORT
# ============================================================

report_df = pd.DataFrame(cleaning_records)

report_df.to_csv(REPORT_FILE, index=False)

print("\nCleaning report saved successfully.")
print(f"File: {REPORT_FILE}")


# ============================================================
# 8. FINAL SUMMARY
# ============================================================

print("\n========== CLEANING SUMMARY ==========")

print(f"Total buses: {len(bus_df)}")
print(f"Total columns: {len(bus_df.columns)}")

print("\nValues replaced with zero:")
print(report_df.to_string(index=False))

print("\nRemaining missing values:")
print(bus_df.isna().sum().sum())

print("\nData cleaning completed.")
