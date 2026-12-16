
import pandas as pd
from pathlib import Path

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]

# Input files
bus_file = PROJECT_DIR / "data" / "processed" / "Bus_data.csv"
shunt_file = PROJECT_DIR / "data" / "processed" / "switched_shunts.csv"

# Output file
output_file = PROJECT_DIR / "data" / "processed" / "shunt_validation.csv"

# Read CSV files
bus_df = pd.read_csv(bus_file, header=1)
shunt_df = pd.read_csv(shunt_file, header=1)

# Keep only closed shunt devices
closed_shunts = shunt_df[
    shunt_df["Status"].str.strip().str.lower() == "closed"
].copy()

# Aggregate shunt output by bus
shunt_summary = (
    closed_shunts
    .groupby("Number of Bus")
    .agg(
        Shunt_Units=("ID", "count"),
        Shunt_Mvar=("Actual Mvar", "sum")
    )
    .reset_index()
)

# Match shunt records with bus data
comparison = bus_df.merge(
    shunt_summary,
    left_on="Number",
    right_on="Number of Bus",
    how="left"
)

# Identify buses with shunt records
comparison["Shunt Record Found"] = comparison["Shunt_Units"].notna()

# Calculate difference where both values are available
comparison["Shunt Difference Mvar"] = (
    comparison["Switched Shunts Mvar"] - comparison["Shunt_Mvar"]
)

# Save results
comparison.to_csv(output_file, index=False)



print("Shunt validation completed successfully!")
print(f"Shunt records found: {len(closed_shunts)}")
print(f"Buses with closed shunts: {shunt_summary['Number of Bus'].nunique()}")
print(f"Results saved to: {output_file}")
