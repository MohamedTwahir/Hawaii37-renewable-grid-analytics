from pathlib import Path
import os
import numpy as np
import pandas as pd

# locate project directory
PROJECT_DIR = Path(__file__).resolve().parents[2]

# file paths
file_path = PROJECT_DIR / "data" / "raw" / "practise.csv"

# load dataset
df = pd.read_csv('Bus_data.csv')

# Explore the dataset
print("Dataset dimensions:", df.shape)

