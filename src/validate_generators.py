
import pandas as pd
from pathlib import Path

# Project directory
PROJECT_DIR = Path(__file__).resolve().parents[1]

# Read the datasets
bus_file = PROJECT_DIR / "data" / "processed" / "Bus_data.csv"
generator_file = PROJECT_DIR / "data" / "processed" / "generator_data.csv"

bus_df = pd.read_csv(bus_file, header=1)
gen_df = pd.read_csv(generator_file, header=1)

# Keep only generators that are in service
active_generators = gen_df[
    gen_df["Status"].str.strip().str.lower() == "closed"
].copy()

# Aggregate generator output by bus
generator_summary = (
    active_generators
    .groupby("Number of Bus")
    .agg(
        Generator_Units=("ID", "count"),
        Gen_MW=("Gen MW", "sum"),
        Gen_Mvar=("Gen Mvar", "sum")
    )
    .reset_index()
)

# Compare generator totals against bus data
comparison = bus_df[
    ["Number", "Name", "Gen MW", "Gen Mvar"]
].merge(
    generator_summary,
    left_on="Number",
    right_on="Number of Bus",
    how="left"
)

# Save results
output_file = PROJECT_DIR / "data" / "processed" / "generator_validation.csv"

comparison.to_csv(output_file, index=False)


print("Generator validation results successfully saved!")
print(f"File location: {output_file}")

# print(f"\nValidation results saved to: {output_file}")

# print("\nGENERATOR VALIDATION REPORT")
# print(comparison.to_string(index=False))
# print("\nGENERATOR VALIDATION REPORT")
# print(comparison.to_string(index=False))

