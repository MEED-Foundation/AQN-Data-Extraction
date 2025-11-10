import os
import pandas as pd
import re
import glob
from tqdm import tqdm

folder1 = "IQAir_Export_raw_devices_30Sep23-01Oct24_daily"
folder2 = "IQAir_Export_raw_devices_30Sep24-02Sep25_daily"
output_folder = "combined output"

# Ensure output folder exists
os.makedirs(output_folder, exist_ok=True)
print("Files in folder1:")
print(os.listdir(folder1))

# Regex to extract ID from filenames
def extract_id(filename):
    match = re.match(r"IQAir_raw_(.*?)_.*?_daily", filename)
    return match.group(1) if match else None

# Get list of files to process
file_list = [f for f in os.listdir(folder1) if f.startswith("IQAir_raw_")]

# Process each file with progress bar
for file1 in tqdm(file_list, desc="Processing files"):
    print(f"\nProcessing file: {file1}")
    id_part = extract_id(file1)
    if not id_part:
        print("  Could not extract ID, skipping.")
        continue

    # Match the corresponding file in folder2
    pattern = os.path.join(folder2, f"IQAir_raw_{id_part}_*")
    matches = glob.glob(pattern)
    print(f"  Looking for pattern: {pattern}")
    if not matches:
        print(f"  No match found for ID {id_part} in folder2")
        continue

    file2 = matches[0]  # there should only be one
    path1 = os.path.join(folder1, file1)
    print(f"  Found match: {file2}")

    try:
        df1 = pd.read_csv(path1)
        print(f"  Read {len(df1)} rows from {file1}")
        df2 = pd.read_csv(file2)
        print(f"  Read {len(df2)} rows from {os.path.basename(file2)}")
    except Exception as e:
        print(f"  Error reading files for ID {id_part}: {e}")
        continue

    combined = pd.concat([df1, df2])
    before_dedup = len(combined)
    combined = combined.drop_duplicates(subset=["Datetime_start(UTC)"]).sort_values("Datetime_start(UTC)")
    after_dedup = len(combined)
    print(f"  Dropped {before_dedup - after_dedup} duplicate rows")

    output_path = os.path.join(output_folder, f"IQAir_combined_{id_part}.csv")
    combined.to_csv(output_path, index=False)
    print(f"  Saved combined file: {output_path}")
