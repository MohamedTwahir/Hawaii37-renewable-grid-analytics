
import pandas as pd
from pathlib import Path

# ============================================================
# 1. PROJECT PATHS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "analysis_ready_bus_data.csv"
)

OUTPUT_DIR = PROJECT_DIR / "reports"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 2. LOAD ANALYSIS-READY DATA
# ============================================================

df = pd.read_csv(DATA_FILE)

print("\nHawaii 37-Bus System: Baseline Analysis")
print("=" * 55)

print(f"Number of buses: {len(df)}")
print(f"Number of columns: {len(df.columns)}")


# ============================================================
# 3. GENERATION AND LOAD SUMMARY
# ============================================================

total_gen_mw = df["Gen MW"].sum()
total_gen_mvar = df["Gen Mvar"].sum()

total_load_mw = df["Load MW"].sum()
total_load_mvar = df["Load Mvar"].sum()

total_dist_mw = df["Dist MW"].sum()
total_dist_mvar = df["Dist Mvar"].sum()

total_shunt_mvar = df["Switched Shunts Mvar"].sum()

print("\n1. GENERATION AND LOAD SUMMARY")
print("-" * 55)

print(f"Total generation: {total_gen_mw:.2f} MW")
print(f"Total generator reactive power: {total_gen_mvar:.2f} Mvar")

print(f"Total load: {total_load_mw:.2f} MW")
print(f"Total load reactive power: {total_load_mvar:.2f} Mvar")

print(f"Total distributed generation: {total_dist_mw:.2f} MW")
print(f"Total distributed reactive power: {total_dist_mvar:.2f} Mvar")

print(f"Total switched-shunt output: {total_shunt_mvar:.2f} Mvar")


# ============================================================
# 4. POWER BALANCE INDICATOR
# ============================================================

# This is a preliminary balance indicator.
# It is not necessarily the actual network loss because
# distributed generation and other model components may
# require separate accounting.

net_generation_mw = total_gen_mw + total_dist_mw

balance_difference_mw = net_generation_mw - total_load_mw

print("\n2. PRELIMINARY ACTIVE POWER BALANCE")
print("-" * 55)

print(f"Generation including distributed generation: {net_generation_mw:.2f} MW")
print(f"Total load: {total_load_mw:.2f} MW")
print(f"Generation minus load: {balance_difference_mw:.2f} MW")


# ============================================================
# 5. BUS VOLTAGE ANALYSIS
# ============================================================

voltage = df["PU Volt"]

minimum_voltage = voltage.min()
maximum_voltage = voltage.max()
average_voltage = voltage.mean()

minimum_bus = df.loc[voltage.idxmin()]
maximum_bus = df.loc[voltage.idxmax()]

print("\n3. BUS VOLTAGE SUMMARY")
print("-" * 55)

print(f"Minimum voltage: {minimum_voltage:.5f} p.u.")
print(f"Minimum voltage bus: {int(minimum_bus['Number'])} - {minimum_bus['Name']}")

print(f"Maximum voltage: {maximum_voltage:.5f} p.u.")
print(f"Maximum voltage bus: {int(maximum_bus['Number'])} - {maximum_bus['Name']}")

print(f"Average bus voltage: {average_voltage:.5f} p.u.")


# ============================================================
# 6. VOLTAGE LIMIT CHECK
# ============================================================

# Preliminary screening limits.
# These are project-selected thresholds, not automatically
# the official operating limits for this network.

LOWER_LIMIT = 0.95
UPPER_LIMIT = 1.05

low_voltage_buses = df[df["PU Volt"] < LOWER_LIMIT]

high_voltage_buses = df[df["PU Volt"] > UPPER_LIMIT]

print("\n4. VOLTAGE LIMIT SCREENING")
print("-" * 55)

print(f"Lower screening limit: {LOWER_LIMIT:.2f} p.u.")
print(f"Upper screening limit: {UPPER_LIMIT:.2f} p.u.")

print(f"Buses below lower limit: {len(low_voltage_buses)}")
print(f"Buses above upper limit: {len(high_voltage_buses)}")

print("\nLow-voltage buses:")

if low_voltage_buses.empty:
    print("None")
else:
    print(
        low_voltage_buses[
            ["Number", "Name", "Nom kV", "PU Volt"]
        ].to_string(index=False)
    )

print("\nHigh-voltage buses:")

if high_voltage_buses.empty:
    print("None")
else:
    print(
        high_voltage_buses[
            ["Number", "Name", "Nom kV", "PU Volt"]
        ].to_string(index=False)
    )


# ============================================================
# 7. GENERATOR AND LOAD BUS IDENTIFICATION
# ============================================================

generator_buses = df[df["Gen MW"] != 0]

load_buses = df[df["Load MW"] != 0]

print("\n5. EQUIPMENT DISTRIBUTION")
print("-" * 55)

print(f"Buses with active generation: {len(generator_buses)}")
print(f"Buses with active load: {len(load_buses)}")

print("\nGenerator buses:")

print(
    generator_buses[
        ["Number", "Name", "Gen MW", "Gen Mvar"]
    ].to_string(index=False)
)

print("\nLargest load buses:")

largest_loads = df.sort_values(
    by="Load MW",
    ascending=False
).head(10)

print(
    largest_loads[
        ["Number", "Name", "Load MW", "Load Mvar"]
    ].to_string(index=False)
)


# ============================================================
# 8. SAVE BASELINE SUMMARY
# ============================================================

summary = pd.DataFrame({
    "Metric": [
        "Number of buses",
        "Total generation (MW)",
        "Total generator reactive power (Mvar)",
        "Total load (MW)",
        "Total load reactive power (Mvar)",
        "Total distributed generation (MW)",
        "Total distributed reactive power (Mvar)",
        "Total switched-shunt output (Mvar)",
        "Generation minus load (MW)",
        "Minimum voltage (p.u.)",
        "Maximum voltage (p.u.)",
        "Average voltage (p.u.)",
        "Buses below 0.95 p.u.",
        "Buses above 1.05 p.u."
    ],
    "Value": [
        len(df),
        total_gen_mw,
        total_gen_mvar,
        total_load_mw,
        total_load_mvar,
        total_dist_mw,
        total_dist_mvar,
        total_shunt_mvar,
        balance_difference_mw,
        minimum_voltage,
        maximum_voltage,
        average_voltage,
        len(low_voltage_buses),
        len(high_voltage_buses)
    ]
})

summary.to_csv(
    OUTPUT_DIR / "baseline_summary.csv",
    index=False
)

print("\nBaseline summary saved successfully.")
print(f"Location: {OUTPUT_DIR / 'baseline_summary.csv'}")

print("\nBaseline analysis completed.")
