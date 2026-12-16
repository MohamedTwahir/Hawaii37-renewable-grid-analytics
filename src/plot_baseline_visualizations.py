
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# ==================================================
# 1. PROJECT PATHS
# ==================================================

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "analysis_ready_bus_data.csv"
)

REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. LOAD AND PREPARE DATA
# ==================================================

df = pd.read_csv(DATA_FILE)

# Convert relevant columns to numeric values
numeric_columns = [
    "Number",
    "Gen MW",
    "Gen Mvar",
    "Load MW",
    "Load Mvar",
    "Dist MW",
    "Dist Mvar",
    "Switched Shunts Mvar",
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.sort_values("Number").copy()

# Keep only buses with nonzero generation or demand
generation = df[df["Gen MW"] != 0].copy()
loads = df[df["Load MW"] != 0].copy()
reactive_generation = df[df["Gen Mvar"] != 0].copy()
shunts = df[df["Switched Shunts Mvar"] != 0].copy()

# Use bus number and name for chart labels
def bus_labels(data):
    return (
        data["Number"].astype(int).astype(str)
        + " - "
        + data["Name"].astype(str)
    )


# ==================================================
# 3. ACTIVE POWER GENERATION BY BUS
# ==================================================

generation = generation.sort_values("Gen MW", ascending=False)

plt.figure(figsize=(13, 7))

plt.bar(
    bus_labels(generation),
    generation["Gen MW"]
)

plt.title("Active Power Generation by Bus")
plt.xlabel("Generator Bus")
plt.ylabel("Active Power Generation (MW)")
plt.xticks(rotation=60, ha="right")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "generation_by_bus.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==================================================
# 4. ACTIVE POWER LOAD BY BUS
# ==================================================

loads = loads.sort_values("Load MW", ascending=False)

plt.figure(figsize=(14, 7))

plt.bar(
    bus_labels(loads),
    loads["Load MW"]
)

plt.title("Active Power Demand by Bus")
plt.xlabel("Load Bus")
plt.ylabel("Active Power Demand (MW)")
plt.xticks(rotation=60, ha="right")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "load_by_bus.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==================================================
# 5. GENERATOR REACTIVE POWER BY BUS
# ==================================================

reactive_generation = reactive_generation.sort_values(
    "Gen Mvar",
    ascending=True
)

plt.figure(figsize=(13, 7))

plt.bar(
    bus_labels(reactive_generation),
    reactive_generation["Gen Mvar"]
)

plt.axhline(y=0, linestyle="--", linewidth=1)

plt.title("Generator Reactive Power by Bus")
plt.xlabel("Generator Bus")
plt.ylabel("Reactive Power (Mvar)")
plt.xticks(rotation=60, ha="right")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "generator_reactive_power.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==================================================
# 6. SWITCHED-SHUNT REACTIVE POWER
# ==================================================

if not shunts.empty:

    shunts = shunts.sort_values(
        "Switched Shunts Mvar",
        ascending=False
    )

    plt.figure(figsize=(10, 6))

    plt.bar(
        bus_labels(shunts),
        shunts["Switched Shunts Mvar"]
    )

    plt.title("Switched-Shunt Reactive Power by Bus")
    plt.xlabel("Shunt Bus")
    plt.ylabel("Reactive Power Output (Mvar)")
    plt.grid(axis="y", linestyle="--", alpha=0.5)
    plt.tight_layout()

    plt.savefig(
        REPORT_DIR / "shunt_reactive_power.png",
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()

else:
    print("No nonzero switched-shunt output was found.")


# ==================================================
# 7. GENERATION VS LOAD
# ==================================================

total_generation = df["Gen MW"].sum()
total_load = df["Load MW"].sum()
total_dist_generation = df["Dist MW"].sum()

comparison = pd.DataFrame({
    "Category": [
        "Generator output",
        "Load demand",
        "Distributed generation"
    ],
    "MW": [
        total_generation,
        total_load,
        total_dist_generation
    ]
})

plt.figure(figsize=(9, 6))

plt.bar(
    comparison["Category"],
    comparison["MW"]
)

plt.title("Baseline Generation and Demand Comparison")
plt.ylabel("Active Power (MW)")
plt.grid(axis="y", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    REPORT_DIR / "generation_vs_load.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==================================================
# 8. SAVE SUMMARY TABLES
# ==================================================

generation.to_csv(
    REPORT_DIR / "generation_by_bus.csv",
    index=False
)

loads.to_csv(
    REPORT_DIR / "load_by_bus.csv",
    index=False
)

reactive_generation.to_csv(
    REPORT_DIR / "generator_reactive_power.csv",
    index=False
)

shunts.to_csv(
    REPORT_DIR / "shunt_reactive_power.csv",
    index=False
)

comparison.to_csv(
    REPORT_DIR / "generation_vs_load.csv",
    index=False
)


# ==================================================
# 9. PRINT RESULTS
# ==================================================

print("\nBASELINE VISUALIZATIONS GENERATED")
print("=" * 50)

print(f"Total generator output: {total_generation:.2f} MW")
print(f"Total load demand: {total_load:.2f} MW")
print(f"Distributed generation: {total_dist_generation:.2f} MW")

print(f"\nGeneration buses: {len(generation)}")
print(f"Load buses: {len(loads)}")
print(f"Generator reactive power buses: {len(reactive_generation)}")
print(f"Switched-shunt buses: {len(shunts)}")

print(f"\nFigures and CSV files saved in: {REPORT_DIR}")
