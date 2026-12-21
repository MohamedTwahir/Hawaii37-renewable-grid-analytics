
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
    / "branches_state_data.csv"
)

REPORT_DIR = PROJECT_DIR / "reports"
FIGURE_DIR = REPORT_DIR / "figures"
TABLE_DIR = REPORT_DIR / "tables"

FIGURE_DIR.mkdir(parents=True, exist_ok=True)
TABLE_DIR.mkdir(parents=True, exist_ok=True)


# ==================================================
# 2. LOAD POWERWORLD EXPORT
# ==================================================

# The original export has a title row before the
# actual column headings, so skip the first row.

df = pd.read_csv(DATA_FILE, skiprows=1)

# Remove accidental spaces around column names.
df.columns = df.columns.str.strip()

required_columns = [
    "From Number",
    "From Name",
    "To Number",
    "To Name",
    "Circuit",
    "Status",
    "Branch Device Type",
    "MVA From",
    "Lim MVA",
    "% of MVA Limit (Max)",
    "MW Loss",
    "Mvar Loss",
]

missing = [
    column for column in required_columns
    if column not in df.columns
]

if missing:
    raise ValueError(
        f"Missing columns in branch export: {missing}"
    )


# ==================================================
# 3. CLEAN AND FILTER DATA
# ==================================================

numeric_columns = [
    "From Number",
    "To Number",
    "Circuit",
    "MVA From",
    "Lim MVA",
    "% of MVA Limit (Max)",
    "MW Loss",
    "Mvar Loss",
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    )

# Retain in-service equipment only.
status = (
    df["Status"]
    .astype(str)
    .str.strip()
    .str.lower()
)

df = df[
    status.isin(["closed", "in service", "in-service"])
].copy()

# Remove records missing the fields needed for analysis.
df = df.dropna(
    subset=[
        "From Number",
        "To Number",
        "Circuit",
        "% of MVA Limit (Max)",
        "MW Loss",
        "Mvar Loss",
    ]
)

# Create an equipment label.
df["Equipment"] = (
    df["From Number"].astype(int).astype(str)
    + " "
    + df["From Name"].astype(str)
    + " - "
    + df["To Number"].astype(int).astype(str)
    + " "
    + df["To Name"].astype(str)
    + " (Ckt "
    + df["Circuit"].astype(int).astype(str)
    + ")"
)


# ==================================================
# 4. EQUIPMENT LOADING CLASSIFICATION
# ==================================================

# These are visualization bands for this project.
# They are NOT additional utility operating standards.

def classify_loading(value):

    if value >= 100:
        return "At or above 100%"

    elif value >= 90:
        return "90% to below 100%"

    elif value >= 70:
        return "70% to below 90%"

    else:
        return "Below 70%"


df["Loading Category"] = (
    df["% of MVA Limit (Max)"]
    .apply(classify_loading)
)


# ==================================================
# 5. BRANCH LOADING CHART
# ==================================================

loading_data = df.sort_values(
    "% of MVA Limit (Max)",
    ascending=True
)

# Assign colors according to loading category.
color_map = {
    "Below 70%": "steelblue",
    "70% to below 90%": "orange",
    "90% to below 100%": "red",
    "At or above 100%": "darkred",
}

bar_colors = loading_data[
    "Loading Category"
].map(color_map)

# Create figure and axes.
fig, ax = plt.subplots(figsize=(15, 20))

# Create horizontal bars and store them in 'bars'.
bars = ax.barh(
    loading_data["Equipment"],
    loading_data["% of MVA Limit (Max)"],
    color=bar_colors
)

# Add percentage labels to equipment at or above 70%.
for bar in bars:

    width = bar.get_width()

    if width >= 70:
        ax.text(
            width + 0.5,
            bar.get_y() + bar.get_height() / 2,
            f"{width:.1f}%",
            va="center",
            fontsize=8
        )

# Add loading reference lines.
ax.axvline(
    70,
    linestyle=":",
    linewidth=1.5,
    label="70% reference"
)

ax.axvline(
    90,
    linestyle="--",
    linewidth=1.5,
    label="90% reference"
)

ax.axvline(
    100,
    linestyle="-.",
    linewidth=1.5,
    label="100% of MVA limit"
)

# Chart title and axis labels.
ax.set_title(
    "Branch and Transformer Loading - Hawaii 37-Bus System"
)

ax.set_xlabel("Maximum MVA Loading (%)")
ax.set_ylabel("Transmission Equipment")

# Formatting.
ax.grid(axis="x", linestyle="--", alpha=0.4)
ax.legend()

plt.tight_layout()

# Save chart.
plt.savefig(
    FIGURE_DIR / "branch_loading.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()



# ==================================================
# 6. TOP 15 EQUIPMENT BY ACTIVE POWER LOSSES
# ==================================================

loss_data = df.sort_values(
    "MW Loss",
    ascending=False
).head(15)

loss_data = loss_data.sort_values(
    "MW Loss",
    ascending=True
)

plt.figure(figsize=(13, 8))

plt.barh(
    loss_data["Equipment"],
    loss_data["MW Loss"]
)

plt.title(
    "Top 15 Transmission Equipment by Active Power Loss"
)

plt.xlabel("Active Power Loss (MW)")
plt.ylabel("Transmission Equipment")

plt.grid(axis="x", linestyle="--", alpha=0.5)
plt.tight_layout()

plt.savefig(
    FIGURE_DIR / "top_15_branch_losses.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close()


# ==================================================
# 7. SUMMARIZE RESULTS BY EQUIPMENT TYPE
# ==================================================

type_summary = (
    df.groupby("Branch Device Type")
    .agg(
        Equipment_Count=("Equipment", "count"),
        Total_MW_Loss=("MW Loss", "sum"),
        Total_Mvar_Loss=("Mvar Loss", "sum"),
        Average_Loading=("% of MVA Limit (Max)", "mean"),
        Maximum_Loading=("% of MVA Limit (Max)", "max"),
    )
    .reset_index()
)

type_summary.to_csv(
    TABLE_DIR / "branch_summary_by_type.csv",
    index=False
)


# ==================================================
# 8. CREATE OVERALL SUMMARY
# ==================================================

total_mw_loss = df["MW Loss"].sum()
total_mvar_loss = df["Mvar Loss"].sum()

max_loading = df["% of MVA Limit (Max)"].max()
mean_loading = df["% of MVA Limit (Max)"].mean()

overloaded = (
    df["% of MVA Limit (Max)"] > 100
).sum()

above_90 = (
    df["% of MVA Limit (Max)"] >= 90
).sum()

above_70 = (
    df["% of MVA Limit (Max)"] >= 70
).sum()

summary = pd.DataFrame({
    "Metric": [
        "Number of in-service equipment records",
        "Number of transmission lines",
        "Number of transformers",
        "Total active power losses (MW)",
        "Total reactive power losses (Mvar)",
        "Maximum equipment loading (%)",
        "Average equipment loading (%)",
        "Equipment at or above 70% loading",
        "Equipment at or above 90% loading",
        "Equipment above 100% loading",
    ],

    "Value": [
        len(df),
        (df["Branch Device Type"] == "Line").sum(),
        (df["Branch Device Type"] == "Transformer").sum(),
        total_mw_loss,
        total_mvar_loss,
        max_loading,
        mean_loading,
        above_70,
        above_90,
        overloaded,
    ]
})

summary.to_csv(
    TABLE_DIR / "branch_analysis_summary.csv",
    index=False
)


# ==================================================
# 9. SAVE COMPLETE ANALYSIS DATA
# ==================================================

df.to_csv(
    TABLE_DIR / "branch_analysis_results.csv",
    index=False
)


# ==================================================
# 10. PRINT RESULTS
# ==================================================

print("\nBRANCH ANALYSIS RESULTS")
print("=" * 55)

print(f"Equipment records analyzed: {len(df)}")

print(
    f"Transmission lines: "
    f"{(df['Branch Device Type'] == 'Line').sum()}"
)

print(
    f"Transformers: "
    f"{(df['Branch Device Type'] == 'Transformer').sum()}"
)

print(f"\nTotal MW losses: {total_mw_loss:.2f} MW")
print(f"Total Mvar losses: {total_mvar_loss:.2f} Mvar")

print(f"\nMaximum loading: {max_loading:.2f}%")
print(f"Average loading: {mean_loading:.2f}%")

print(f"Equipment >= 70%: {above_70}")
print(f"Equipment >= 90%: {above_90}")
print(f"Equipment > 100%: {overloaded}")

print("\nSUMMARY BY EQUIPMENT TYPE")
print(type_summary.to_string(index=False))

print("\nFigures and tables saved successfully.")
print(f"Figures: {FIGURE_DIR}")
print(f"Tables: {TABLE_DIR}")
