
import pandas as pd
from pathlib import Path

# 1. Locate project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]

# 2. Read the two datasets
bus_file = PROJECT_DIR / "data" / "raw" / "Bus_data.csv"
load_file = PROJECT_DIR / "data" / "raw" / "loads_data.csv"


bus_df = pd.read_csv(bus_file, header=1)
load_df = pd.read_csv(load_file, header=1)



# Inspect distributed generation information in load records

dist_columns = [
    "Number of Bus",
    "Name of Bus",
    "Status",
    "Dist MW Input",
    "Dist Mvar Input"
]

print("\nDistributed generation information in load records:")

print(
    load_df[dist_columns].to_string(index=False)
)



# 3. Keep only loads that are in service
active_loads = load_df[
    load_df["Status"].str.strip().str.lower() == "closed"
].copy()

# 4. Aggregate load records by bus
load_summary = (
    active_loads
    .groupby("Number of Bus")
    .agg(
        Load_Units=("ID", "count"),
        Load_MW=("MW", "sum"),
        Load_Mvar=("Mvar", "sum")
    )
    .reset_index()
)

# 5. Compare load records against bus data
comparison = bus_df[
    ["Number", "Name", "Load MW", "Load Mvar"]
].merge(
    load_summary,
    left_on="Number",
    right_on="Number of Bus",
    how="left"
)
# Identify buses without matching load records
comparison["Load Record Found"] = (
    comparison["Load_Units"].notna()
)

# Replace missing equipment counts with zero
comparison["Load_Units"] = (
    comparison["Load_Units"].fillna(0)
)

print("\nBUSES WITHOUT IN-SERVICE LOAD RECORDS")

print(
    comparison.loc[
        ~comparison["Load Record Found"],
        ["Number", "Name"]
    ].to_string(index=False)
)
# 6. Calculate differences
comparison["MW Difference"] = (
    comparison["Load MW"] - comparison["Load_MW"]
)

comparison["Mvar Difference"] = (
    comparison["Load Mvar"] - comparison["Load_Mvar"]
)

# 7. Save validation results
output_file = (
    PROJECT_DIR / "data" / "processed" / "load_validation.csv"
)

comparison.to_csv(output_file, index=False)

print("Load validation results successfully saved!")
print(f"File location: {output_file}")

# # 8. Display summary
# print("\nLOAD VALIDATION REPORT")
# print("Total load records:", len(load_df))
# print("Closed load records:", len(active_loads))
# print("Distinct buses with loads:", load_df["Number of Bus"].nunique())

# print("\nTotal active load MW:", active_loads["MW"].sum())
# print("Total active load Mvar:", active_loads["Mvar"].sum())

# print("\nValidation results saved to:", output_file)
