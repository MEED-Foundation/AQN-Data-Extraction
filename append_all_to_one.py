import os
import pandas as pd
import glob
from tqdm import tqdm

# Folder containing CSVs to combine
input_folder = "combined output"
output_file = "all_data_combined.csv"

# Get all CSV files in the folder
file_paths = glob.glob(os.path.join(input_folder, "*.csv"))

all_dfs = []

for file in tqdm(file_paths, desc="Combining CSV files"):
    try:
        df = pd.read_csv(file)
        all_dfs.append(df)
    except Exception as e:
        print(f"Error reading {file}: {e}")

# Combine and save
if all_dfs:
    combined_df = pd.concat(all_dfs, ignore_index=True)
    combined_df.to_csv(os.path.join(input_folder, output_file), index=False)
    print(f"\n✅ Combined file saved to: {os.path.join(input_folder, output_file)}")
else:
    print("⚠️ No CSV files found to combine.")
