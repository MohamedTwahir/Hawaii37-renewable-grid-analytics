
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parents[1]

DATA_FILE = (
    PROJECT_DIR
    / "data"
    / "processed"
    / "analysis_ready_bus_data.csv"
)

REPORT_DIR = PROJECT_DIR / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD BUS DATA
# --------------------------------------------------

df = pd.read_csv(DATA_FILE)

# Sort buses in numerical order
df = df.sort_values("Number").copy()

# Extract columns needed for the voltage profile
bus_numbers = df["Number"]
bus_names = df["Name"]
voltages = df["PU Volt"]


# --------------------------------------------------
# 3. CALCULATE VOLTAGE STATISTICS
# --------------------------------------------------

min_index = voltages.idxmin()
max_index = voltages.idxmax()

min_voltage = voltages.loc[min_index]
max_voltage = voltages.loc[max_index]
average_voltage = voltages.mean()

min_bus = df.loc[min_index, "Number"]
min_bus_name = df.loc[min_index, "Name"]

max_bus = df.loc[max_index, "Number"]
max_bus_name = df.loc[max_index, "Name"]

lower_limit = 0.95
upper_limit = 1.05


# --------------------------------------------------
# 4. CREATE VOLTAGE PROFILE
# --------------------------------------------------

plt.figure(figsize=(14, 7))

plt.plot(
    bus_numbers,
    voltages,
    marker="o",
    linewidth=2,
    markersize=6,
    label="Bus voltage"
)

# Reference voltage
plt.axhline(
    y=1.00,
    linestyle="--",
    linewidth=1.5,
    label="Nominal voltage (1.00 p.u.)"
)

# Lower and upper screening limits
plt.axhline(
    y=lower_limit,
    linestyle=":",
    linewidth=1.5,
    label="Lower screening limit (0.95 p.u.)"
)

plt.axhline(
    y=upper_limit,
    linestyle=":",
    linewidth=1.5,
    label="Upper screening limit (1.05 p.u.)"
)


# --------------------------------------------------
# 5. HIGHLIGHT MINIMUM AND MAXIMUM VOLTAGES
# --------------------------------------------------

plt.scatter(
    min_bus,
    min_voltage,
    s=100,
    marker="v",
    zorder=5,
    label=f"Minimum: Bus {min_bus}"
)

plt.scatter(
    max_bus,
    max_voltage,
    s=100,
    marker="^",
    zorder=5,
    label=f"Maximum: Bus {max_bus}"
)

plt.annotate(
    f"Min: {min_voltage:.4f} p.u.\nBus {min_bus} ({min_bus_name})",
    xy=(min_bus, min_voltage),
    xytext=(12, -35),
    textcoords="offset points",
    arrowprops=dict(arrowstyle="->")
)

plt.annotate(
    f"Max: {max_voltage:.4f} p.u.\nBus {max_bus} ({max_bus_name})",
    xy=(max_bus, max_voltage),
    xytext=(12, 15),
    textcoords="offset points",
    arrowprops=dict(arrowstyle="->")
)


# --------------------------------------------------
# 6. FORMAT THE FIGURE
# --------------------------------------------------

plt.title(
    "Baseline Bus Voltage Profile - Hawaii 37-Bus System",
    fontsize=14
)

plt.xlabel("Bus Number", fontsize=12)
plt.ylabel("Voltage Magnitude (p.u.)", fontsize=12)

plt.xticks(bus_numbers)
plt.ylim(0.93, 1.07)

plt.grid(True, linestyle="--", alpha=0.5)
plt.legend()
plt.tight_layout()


# --------------------------------------------------
# 7. SAVE THE FIGURE
# --------------------------------------------------

output_file = REPORT_DIR / "voltage_profile.png"

plt.savefig(
    output_file,
    dpi=300,
    bbox_inches="tight"
)

print("Voltage profile generated successfully.")
print(f"Minimum voltage: {min_voltage:.5f} p.u. at Bus {min_bus}")
print(f"Maximum voltage: {max_voltage:.5f} p.u. at Bus {max_bus}")
print(f"Average voltage: {average_voltage:.5f} p.u.")
print(f"Figure saved to: {output_file}")

plt.show()
