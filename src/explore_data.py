import pandas as pd
from pathlib import Path

# Locate the project root directory
PROJECT_DIR = Path(__file__).resolve().parent.parent

# lOCATE AND LOAD THE DATASET
file_path = PROJECT_DIR / "data" / "processed" /"Bus_data2.csv"

df = pd.read_csv(file_path, header=1)  # Load the dataset with header row at index 1

# 3. Perform data-quality assessment
print("\n========== DATA QUALITY REPORT ==========")

# Dataset dimensions
print("\n1. DATASET DIMENSIONS")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\nCOLUMN NAMES")
print(df.columns.tolist())

print("\nFIRST FIVE RECORDS")
print(df.head().to_string(index=False))

print("\nMISSING VALUES")
print(df.isnull().sum())

# Missing values
print("\n2. MISSING VALUES PER COLUMN")
print(df.isnull().sum())

# Total missing values
print("\n3. TOTAL MISSING VALUES")
print(df.isnull().sum().sum())

# Missing value percentages
print("\n4. MISSING VALUE PERCENTAGES")
print((df.isnull().sum() / len(df) * 100).round(2))

# Duplicate records
print("\n5. TOTAL DUPLICATE RECORDS")
print(df.duplicated().sum())

# Display duplicate records
print("\n6. DUPLICATE RECORDS")
print(df[df.duplicated()])

# Identify buses with missing generation values
print("\nBUSES WITH MISSING GENERATION")

print(
    df.loc[
        df["Gen MW"].isna(),
        ["Number", "Sub Name", "Name", "Gen MW", "Gen Mvar"]
    ].to_string(index=False)
)


# Identify buses with missing load values
print("\nBUSES WITH MISSING LOAD")

print(
    df.loc[
        df["Load MW"].isna(),
        ["Number", "Sub Name", "Name", "Load MW", "Load Mvar"]
    ].to_string(index=False)
)


# Identify buses with missing switched shunts
print("\nBUSES WITH MISSING SWITCHED SHUNTS")

print(
    df.loc[
        df["Switched Shunts Mvar"].isna(),
        ["Number", "Sub Name", "Name", "Switched Shunts Mvar"]
    ].to_string(index=False)
)
# Count buses with and without recorded values
columns_to_check = [
    "Gen MW",
    "Load MW",
    "Dist MW",
    "Switched Shunts Mvar"
]

print("\nEQUIPMENT DATA AVAILABILITY")

for column in columns_to_check:
    available = df[column].notna().sum()
    missing = df[column].isna().sum()

    print(f"\n{column}")
    print(f"Available values: {available}")
    print(f"Missing values: {missing}")


print("\nBUSES WITH RECORDED GENERATION")

print(
    df.loc[
        df["Gen MW"].notna(),
        ["Number", "Name", "Gen MW", "Gen Mvar"]
    ].to_string(index=False)
)

print("\nBUSES WITH RECORDED LOADS")

print(
    df.loc[
        df["Load MW"].notna(),
        ["Number", "Name", "Load MW", "Load Mvar"]
    ].to_string(index=False)
)

print("\nBUSES WITH RECORDED DISTANCE")

print(
    df.loc[
        df["Dist MW"].notna(),
        ["Number", "Name", "Dist MW"]
    ].to_string(index=False)
)

print("\n========== END OF REPORT ==========")