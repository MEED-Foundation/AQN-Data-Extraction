import os
import pandas as pd

# Function to filter and save data for each file in a folder
def filter_files_in_folder(folder_path, output_folder, columns_to_load, start_date, end_date):
    # Ensure the output folder exists
    os.makedirs(output_folder, exist_ok=True)

    # Convert the date range to datetime
    start_datetime = pd.to_datetime(start_date)
    end_datetime = pd.to_datetime(end_date)

    # Iterate through all CSV files in the folder
    for file_name in os.listdir(folder_path):
        if file_name.endswith('.csv'):
            file_path = os.path.join(folder_path, file_name)
            print(f"Processing file: {file_name}")

            # Read the CSV file
            try:
                df = pd.read_csv(file_path)
                df.columns = df.columns.str.strip()  # Strip whitespace from column names

                if 'Datetime_start(UTC)' not in df.columns:
                    print(f"'Datetime_start(UTC)' column missing in {file_name}. Skipping file.")
                    continue

                df = df[columns_to_load]
            except ValueError as e:
                print(f"Error reading file {file_name}: {e}")
                continue

            # Filter the DataFrame by the date range
            try:
                df_filtered = df[(pd.to_datetime(df['Datetime_start(UTC)'], errors='coerce') >= start_datetime) &
                                 (pd.to_datetime(df['Datetime_start(UTC)'], errors='coerce') <= end_datetime)]
            except Exception as e:
                print(f"Error filtering file {file_name}: {e}")
                continue

            # Save the filtered data to a new file
            output_file_path = os.path.join(output_folder, f"filtered_{file_name}")
            df_filtered.to_csv(output_file_path, index=False)
            print(f"Filtered data saved to: {output_file_path}")

# Parameters
input_folder = "./IQAir_Export_raw_devices_30Jun25-01Sep25_minutely"  # Replace with the path to your folder containing the files
output_folder = "./Result_folder"   # Specify the output folder for filtered files
columns_to_load = ['Datetime_start(UTC)','Datetime_end(UTC)','AQI US', 'AQI CN', 'PM2.5 (ug/m3)', 'PM10 (ug/m3)', 'PM1 (ug/m3)'
                   ,'CO2 (ppm)','Temperature (Celsius)', 'Temperature (Fahrenheit)',
                    'Humidity (%)', 'Pressure (pascal)', 'Particle Count']
# MM/DD/YYYY
start_date = '7/1/2025 0:00'
end_date = '9/2/2025 0:00'

# Run the function
filter_files_in_folder(input_folder, output_folder, columns_to_load, start_date, end_date)
