import os
import pandas as pd
import re
import glob
from flask import Flask, render_template, request, jsonify
from tqdm import tqdm
from datetime import datetime
import threading
import queue

app = Flask(__name__)

# Global queue for progress updates
progress_queue = queue.Queue()
current_progress = {"status": "idle", "message": "", "progress": 0}

def update_progress(status, message, progress):
    """Update the progress status"""
    global current_progress
    current_progress = {
        "status": status,
        "message": message,
        "progress": progress
    }
    progress_queue.put(current_progress)

# Function 1: Combine all CSVs in a folder
def combine_all_csvs(input_folder, output_filename):
    """Combines all CSV files in a folder into one"""
    try:
        print(f"[DEBUG] Combine CSV - Input folder: {input_folder}")
        print(f"[DEBUG] Combine CSV - Output filename: {output_filename}")
        update_progress("running", "Starting to combine CSV files...", 0)
        
        # Check if folder exists
        if not os.path.exists(input_folder):
            error_msg = f"❌ Folder does not exist: {input_folder}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        file_paths = glob.glob(os.path.join(input_folder, "*.csv"))
        print(f"[DEBUG] Found {len(file_paths)} CSV files")
        
        if not file_paths:
            error_msg = f"No CSV files found in: {input_folder}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        all_dfs = []
        total_files = len(file_paths)
        
        for idx, file in enumerate(file_paths):
            try:
                df = pd.read_csv(file)
                all_dfs.append(df)
                progress = int((idx + 1) / total_files * 100)
                update_progress("running", f"Reading file {idx + 1}/{total_files}", progress)
            except Exception as e:
                print(f"Error reading {file}: {e}")
        
        if all_dfs:
            update_progress("running", "Combining all files...", 95)
            combined_df = pd.concat(all_dfs, ignore_index=True)
            
            # Sort by Datetime_start(UTC) if column exists
            if 'Datetime_start(UTC)' in combined_df.columns:
                combined_df['Datetime_start(UTC)'] = pd.to_datetime(combined_df['Datetime_start(UTC)'], errors='coerce')
                combined_df = combined_df.sort_values('Datetime_start(UTC)')
            
            output_path = os.path.join(input_folder, output_filename)
            combined_df.to_csv(output_path, index=False)
            update_progress("completed", f"✅ Successfully combined {len(all_dfs)} files into {output_filename}", 100)
            return True, f"Combined {len(all_dfs)} files successfully"
        else:
            update_progress("error", "No valid CSV files to combine", 0)
            return False, "No valid CSV files to combine"
    except Exception as e:
        update_progress("error", f"Error: {str(e)}", 0)
        return False, str(e)

# Function 2: Append IQAir files from two folders
def append_iqair_files(folder1, folder2, output_folder):
    """Matches and combines IQAir files from two folders"""
    try:
        print(f"[DEBUG] Append IQAir - Folder 1: {folder1}")
        print(f"[DEBUG] Append IQAir - Folder 2: {folder2}")
        print(f"[DEBUG] Append IQAir - Output folder: {output_folder}")
        update_progress("running", "Starting IQAir file processing...", 0)
        
        # Check if folders exist
        if not os.path.exists(folder1):
            error_msg = f"❌ Folder 1 does not exist: {folder1}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        if not os.path.exists(folder2):
            error_msg = f"❌ Folder 2 does not exist: {folder2}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        # Ensure output folder exists
        os.makedirs(output_folder, exist_ok=True)
        
        # Flexible regex to extract ID from filenames with any prefix/suffix
        # Matches patterns like: IQAir_[anything]_[ID]_[anything].csv
        # The ID is typically an alphanumeric string in the middle
        def extract_id(filename):
            # Remove .csv extension
            name_without_ext = filename.replace('.csv', '')
            
            # Try multiple patterns to extract ID
            # Pattern 1: IQAir_xxx_ID_xxx (most common)
            match = re.search(r'IQAir_\w+_([\w]+)_\d+\w+', name_without_ext)
            if match:
                return match.group(1)
            
            # Pattern 2: IQAir_ID_xxx or IQAir_xxx_ID
            match = re.search(r'IQAir_(?:\w+_)?([\w]{8,})(?:_|$)', name_without_ext)
            if match:
                return match.group(1)
            
            # Pattern 3: Just look for long alphanumeric sequences (likely IDs)
            parts = name_without_ext.split('_')
            for part in parts:
                # IDs are typically 8+ characters, alphanumeric
                if len(part) >= 8 and re.match(r'^[a-zA-Z0-9]+$', part) and not part.isdigit():
                    return part
            
            return None
        
        # Get all CSV files from folder 1
        file_list = [f for f in os.listdir(folder1) if f.endswith('.csv')]
        print(f"[DEBUG] Found {len(file_list)} CSV files in folder 1")
        
        if not file_list:
            error_msg = f"No CSV files found in: {folder1}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        total_files = len(file_list)
        processed_count = 0
        unmatched_files = []  # Track files without matches
        no_id_files = []  # Track files where ID couldn't be extracted
        
        for idx, file1 in enumerate(file_list):
            id_part = extract_id(file1)
            if not id_part:
                print(f"  [WARNING] Could not extract ID from: {file1}")
                no_id_files.append(file1)
                continue
            
            print(f"  [DEBUG] File: {file1} -> ID: {id_part}")
            
            # Match the corresponding file in folder2 by looking for the ID anywhere in filename
            all_files_folder2 = [f for f in os.listdir(folder2) if f.endswith('.csv')]
            matches = []
            for f2 in all_files_folder2:
                id_part2 = extract_id(f2)
                if id_part2 == id_part:
                    matches.append(os.path.join(folder2, f2))
                    print(f"  [DEBUG] Found match: {f2} (ID: {id_part2})")
            
            if not matches:
                print(f"  [WARNING] No match found for ID {id_part} in folder 2")
                unmatched_files.append(file1)
                continue
            
            file2 = matches[0]
            path1 = os.path.join(folder1, file1)
            
            try:
                # Try to read both files
                df1 = None
                df2 = None
                
                try:
                    df1 = pd.read_csv(path1)
                    if df1.empty or len(df1.columns) == 0:
                        df1 = None
                except Exception as e1:
                    print(f"  [WARNING] Could not read {file1}: {e1}")
                    df1 = None
                
                try:
                    df2 = pd.read_csv(file2)
                    if df2.empty or len(df2.columns) == 0:
                        df2 = None
                except Exception as e2:
                    print(f"  [WARNING] Could not read {os.path.basename(file2)}: {e2}")
                    df2 = None
                
                # If both files are invalid, skip
                if df1 is None and df2 is None:
                    print(f"  [ERROR] Both files for ID {id_part} are invalid. Skipping.")
                    continue
                
                # If only one file is valid, use that one
                if df1 is None and df2 is not None:
                    print(f"  [INFO] Using only {os.path.basename(file2)} (file1 is invalid)")
                    combined = df2
                elif df2 is None and df1 is not None:
                    print(f"  [INFO] Using only {file1} (file2 is invalid)")
                    combined = df1
                else:
                    # Both files are valid, combine them
                    combined = pd.concat([df1, df2])
                    before_dedup = len(combined)
                    print(f"  [INFO] Combined both files, {before_dedup} total rows")
                
                # Sort and deduplicate if Datetime column exists
                if 'Datetime_start(UTC)' in combined.columns:
                    combined['Datetime_start(UTC)'] = pd.to_datetime(combined['Datetime_start(UTC)'], errors='coerce')
                    before_dedup = len(combined)
                    combined = combined.drop_duplicates(subset=["Datetime_start(UTC)"]).sort_values("Datetime_start(UTC)")
                    after_dedup = len(combined)
                    if before_dedup != after_dedup:
                        print(f"  [INFO] Removed {before_dedup - after_dedup} duplicate rows")
                
                output_path = os.path.join(output_folder, f"IQAir_combined_{id_part}.csv")
                combined.to_csv(output_path, index=False)
                print(f"  [SUCCESS] Saved {output_path} ({len(combined)} rows)")
                
                processed_count += 1
                progress = int((idx + 1) / total_files * 100)
                update_progress("running", f"Processed {processed_count} files ({idx + 1}/{total_files})", progress)
                
            except Exception as e:
                print(f"  [ERROR] Unexpected error processing ID {id_part}: {e}")
                continue
        
        # Print summary at the end
        print("\n" + "="*60)
        print("SUMMARY")
        print("="*60)
        print(f"✅ Successfully combined: {processed_count} file pairs")
        
        if unmatched_files:
            print(f"\n⚠️  Files without matches ({len(unmatched_files)}):")
            for file in unmatched_files:
                print(f"   - {file}")
        
        if no_id_files:
            print(f"\n❌ Files where ID could not be extracted ({len(no_id_files)}):")
            for file in no_id_files:
                print(f"   - {file}")
        
        if not unmatched_files and not no_id_files:
            print("\n🎉 All files were successfully matched and combined!")
        
        print("="*60 + "\n")
        
        update_progress("completed", f"✅ Successfully processed {processed_count} file pairs", 100)
        return True, f"Processed {processed_count} file pairs successfully"
    except Exception as e:
        update_progress("error", f"Error: {str(e)}", 0)
        return False, str(e)

# Function 3: Filter files by date and columns
def filter_files(input_folder, output_folder, columns_to_load, start_date, end_date):
    """Filters CSV files by date range and specific columns"""
    try:
        print(f"[DEBUG] Filter - Input folder: {input_folder}")
        print(f"[DEBUG] Filter - Output folder: {output_folder}")
        print(f"[DEBUG] Filter - Date range: {start_date} to {end_date}")
        print(f"[DEBUG] Filter - Columns: {columns_to_load}")
        update_progress("running", "Starting file filtering...", 0)
        
        # Check if folder exists
        if not os.path.exists(input_folder):
            error_msg = f"❌ Folder does not exist: {input_folder}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        # Ensure the output folder exists
        os.makedirs(output_folder, exist_ok=True)
        
        # Convert the date range to datetime
        start_datetime = pd.to_datetime(start_date)
        end_datetime = pd.to_datetime(end_date)
        
        csv_files = [f for f in os.listdir(input_folder) if f.endswith('.csv')]
        print(f"[DEBUG] Found {len(csv_files)} CSV files to filter")
        
        if not csv_files:
            error_msg = f"No CSV files found in: {input_folder}"
            print(f"[ERROR] {error_msg}")
            update_progress("error", error_msg, 0)
            return False, error_msg
        
        total_files = len(csv_files)
        processed_count = 0
        
        for idx, file_name in enumerate(csv_files):
            file_path = os.path.join(input_folder, file_name)
            
            try:
                df = pd.read_csv(file_path)
                df.columns = df.columns.str.strip()
                
                if 'Datetime_start(UTC)' not in df.columns:
                    continue
                
                df = df[columns_to_load]
                
                # Convert datetime column for filtering and sorting
                df['Datetime_start(UTC)'] = pd.to_datetime(df['Datetime_start(UTC)'], errors='coerce')
                
                # Filter the DataFrame by the date range
                df_filtered = df[(df['Datetime_start(UTC)'] >= start_datetime) &
                                 (df['Datetime_start(UTC)'] <= end_datetime)]
                
                # Sort from oldest to newest
                df_filtered = df_filtered.sort_values('Datetime_start(UTC)')
                
                # Save the filtered data
                output_file_path = os.path.join(output_folder, f"filtered_{file_name}")
                df_filtered.to_csv(output_file_path, index=False)
                
                processed_count += 1
                progress = int((idx + 1) / total_files * 100)
                update_progress("running", f"Processed {processed_count}/{total_files} files", progress)
                
            except Exception as e:
                print(f"Error processing {file_name}: {e}")
                continue
        
        update_progress("completed", f"✅ Successfully filtered {processed_count} files", 100)
        return True, f"Filtered {processed_count} files successfully"
    except Exception as e:
        update_progress("error", f"Error: {str(e)}", 0)
        return False, str(e)

# Function 4: Append and Filter combined
def append_and_filter(folder1, folder2, output_folder, columns_to_load, start_date, end_date):
    """Combines append_iqair_files and filter_files into one operation"""
    try:
        # Step 1: Append IQAir files
        update_progress("running", "Step 1/2: Appending IQAir files...", 0)
        temp_folder = output_folder + "_temp"
        
        success, message = append_iqair_files(folder1, folder2, temp_folder)
        if not success:
            return False, f"Append failed: {message}"
        
        # Step 2: Filter the appended files
        update_progress("running", "Step 2/2: Filtering files...", 50)
        success, message = filter_files(temp_folder, output_folder, columns_to_load, start_date, end_date)
        
        if success:
            update_progress("completed", f"✅ Successfully appended and filtered files to {output_folder}", 100)
            return True, f"Successfully appended and filtered files"
        else:
            return False, f"Filter failed: {message}"
            
    except Exception as e:
        update_progress("error", f"Error: {str(e)}", 0)
        return False, str(e)

@app.route('/')
def index():
    """Render the main page"""
    return render_template('index.html')

@app.route('/api/execute', methods=['POST'])
def execute_function():
    """Execute the selected function"""
    data = request.json
    function_type = data.get('function')
    
    def run_in_thread():
        if function_type == 'combine':
            input_folder = data.get('inputFolder')
            output_filename = data.get('outputFilename', 'all_data_combined.csv')
            combine_all_csvs(input_folder, output_filename)
            
        elif function_type == 'append':
            folder1 = data.get('folder1')
            folder2 = data.get('folder2')
            output_folder = data.get('outputFolder')
            append_iqair_files(folder1, folder2, output_folder)
            
        elif function_type == 'filter':
            input_folder = data.get('inputFolder')
            output_folder = data.get('outputFolder')
            columns = data.get('columns')
            start_date = data.get('startDate')
            end_date = data.get('endDate')
            filter_files(input_folder, output_folder, columns, start_date, end_date)
            
        elif function_type == 'append-filter':
            folder1 = data.get('folder1')
            folder2 = data.get('folder2')
            output_folder = data.get('outputFolder')
            columns = data.get('columns')
            start_date = data.get('startDate')
            end_date = data.get('endDate')
            append_and_filter(folder1, folder2, output_folder, columns, start_date, end_date)
    
    # Run in background thread
    thread = threading.Thread(target=run_in_thread)
    thread.daemon = True
    thread.start()
    
    return jsonify({"status": "started"})

@app.route('/api/progress')
def get_progress():
    """Get the current progress"""
    return jsonify(current_progress)

if __name__ == '__main__':
    app.run(debug=True, port=5000)

