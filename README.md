# AQN Data Processing Tool

A modern web-based interface for processing air quality data CSV files.

## Features

### 1. 📁 Combine All CSVs
Merges all CSV files in a folder into a single combined file.

### 2. 🔗 Append IQAir Files
Intelligently matches and merges files from two different folders based on device ID patterns found in filenames. Works with any naming convention (e.g., `IQAir_raw_[ID]_...`, `IQAir_combined_[ID]_...`) as long as the ID is present. Removes duplicates and sorts by datetime.

### 3. 🔍 Filter by Date & Columns
Filters CSV files by date range and allows you to select specific columns to keep.

## Installation

1. Install the required Python packages:
```bash
pip install -r requirements.txt
```

## Usage

### Quick Start (Windows)
Double-click `START_SERVER.bat` to launch the server with debugging enabled.

### Manual Start
1. Start the Flask server:
```bash
python app.py
```

2. Open your web browser and navigate to:
```
http://localhost:5000
```

**Important:** Keep the terminal/console window open - this is where you'll see all debug output!

3. Use the interface:
   - Click on one of the three function cards to select what you want to do
   - Fill in the required folder paths and parameters
   - Click the "Run" button
   - Watch the progress bar as your files are processed

## Interface Guide

### Combine All CSVs
- **Input Folder Path**: The folder containing all CSV files you want to combine
- **Output Filename**: Name for the combined output file (will be saved in the input folder)

### Append IQAir Files
- **Folder 1 Path**: First folder containing CSV files with device IDs
- **Folder 2 Path**: Second folder containing CSV files with matching device IDs
- **Output Folder Path**: Where the combined files will be saved

**How ID Matching Works:**
The tool intelligently extracts device IDs from filenames regardless of prefix/suffix:
- `IQAir_raw_abc123xyz_30Sep25.csv` → ID: `abc123xyz`
- `IQAir_combined_abc123xyz_daily.csv` → ID: `abc123xyz`
- Files with matching IDs will be merged together

**Error Handling:**
If one file in a pair has errors (empty, corrupt, no columns):
- The tool will automatically use only the valid file
- The output file will still be created with the good data
- You'll see `[INFO] Using only [filename] (other file is invalid)` in the console

**Summary Report:**
At the end of processing, the terminal will show:
- ✅ Number of successfully combined file pairs
- ⚠️ List of files without matches (if any)
- ❌ Files where ID couldn't be extracted (if any)

Check the terminal for detailed matching debug output and summary!

### Filter by Date & Columns
- **Input Folder Path**: Folder containing CSV files to filter
- **Output Folder Path**: Where filtered files will be saved
- **Start Date**: Beginning of date range (format: MM/DD/YYYY HH:MM)
- **End Date**: End of date range (format: MM/DD/YYYY HH:MM)
- **Select Columns**: Check the columns you want to keep in the filtered files

## Debugging & Troubleshooting

### Viewing Debug Output
All debug information appears in the **terminal/console** where you ran `python app.py`. Look for:
- `[DEBUG]` messages showing what the app is doing
- `[ERROR]` messages if something goes wrong

### Common "No Inputs" Issues

1. **Folder doesn't exist**
   - Check the terminal for: `❌ Folder does not exist: [path]`
   - Make sure the path is correct (use `./` for current directory)
   - Example: `./combined output` or full path like `C:\Users\proje\Desktop\Data`

2. **No CSV files found**
   - Check the terminal for: `Found 0 CSV files`
   - Verify CSV files are actually in that folder
   - For IQAir append: files should contain device IDs (8+ character alphanumeric strings)

3. **Path format issues**
   - Use forward slashes: `./folder/subfolder` or backslashes: `.\folder\subfolder`
   - Don't use quotes in the web interface
   - Relative paths: `./data` (relative to where app.py is)
   - Absolute paths: `C:\Users\proje\Desktop\AQN Data Extraction\data`

### Example Paths
```
✅ Good: ./combined output
✅ Good: combined output
✅ Good: C:\Users\proje\Desktop\AQN Data Extraction\data
❌ Bad: "combined output" (don't use quotes)
❌ Bad: combined\ output (space issues)
```

## Notes

- All folder paths can be relative (e.g., `./data`) or absolute (e.g., `C:\Users\data`)
- The tool provides real-time progress updates in both the web UI and terminal
- Errors during processing will be displayed in the status message AND terminal
- The original files are never modified - all outputs are saved to new files
- **Keep the terminal window open** to see debug messages!

## Original Files

The three original Python scripts are still available:
- `append_all_to_one.py`
- `append_iqair.py`
- `AQI_filtering_code.py`

These can still be run independently if needed.

