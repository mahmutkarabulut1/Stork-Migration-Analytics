import pandas as pd
import requests
import time
from datetime import datetime
from pathlib import Path
import sys

# --- CONFIG ---
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
LOG_DIR = PROJECT_ROOT / "outputs" / "logs"
OUTPUT_FILE = RAW_DATA_DIR / "advanced_climate_data.csv"
LOG_FILE = LOG_DIR / "data_ingestion_log.txt"

def log_message(message, file_obj=None):
    """Prints to terminal and optional log file."""
    print(message)
    if file_obj:
        file_obj.write(message + "\n")

def fetch_multivariate_data():
    # Open Log File
    with open(LOG_FILE, "w", encoding="utf-8") as log:
        log_message("--- ECOSYSTEM DATA INGESTION LOG ---", log)
        log_message(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", log)
        
        # Load Stork Data
        stork_file = RAW_DATA_DIR / "stork_data.csv"
        if not stork_file.exists():
            log_message("CRITICAL ERROR: Stork data not found.", log)
            sys.exit(1)
            
        df = pd.read_csv(stork_file)
        winter_mask = df['month'].isin([1, 2, 12])
        winter_df = df[winter_mask]
        
        top_cities = winter_df['stateProvince'].value_counts().head(5).index.tolist()
        log_message(f"Target Locations: {', '.join(top_cities)}\n", log)
        
        all_data = []
        base_url = "https://archive-api.open-meteo.com/v1/archive"
        current_year = datetime.now().year
        end_fetch_year = current_year + 1 
        
        total_requests = 0
        success_count = 0
        
        for city in top_cities:
            log_message(f"Processing: {city}", log)
            city_rows = winter_df[winter_df['stateProvince'] == city]
            lat = city_rows['decimalLatitude'].mean()
            lon = city_rows['decimalLongitude'].mean()
            
            for year in range(2010, end_fetch_year):
                start = f"{year}-01-01"
                end = f"{year}-12-31"
                params = {
                    "latitude": lat,
                    "longitude": lon,
                    "start_date": start,
                    "end_date": end,
                    "daily": "temperature_2m_mean,wind_speed_10m_max,rain_sum,snowfall_sum,soil_temperature_0_to_7cm_mean",
                    "timezone": "auto"
                }
                
                try:
                    r = requests.get(base_url, params=params, timeout=10)
                    total_requests += 1
                    if r.status_code == 200:
                        data = r.json().get('daily', {})
                        if data:
                            temp = pd.DataFrame(data)
                            temp['city'] = city
                            temp['year'] = year
                            all_data.append(temp)
                            print(f"  ✔ {year}", end=" ")
                            success_count += 1
                        else:
                            print(f"  x {year}", end=" ")
                    else:
                        print(f"  ! {year}", end=" ")
                except Exception:
                    print(f"  Err {year}", end=" ")
                
                time.sleep(0.1)
            print("") # Newline in terminal
            log.write(f"Finished processing {city}.\n")
        
        log_message("\n--- SUMMARY ---", log)
        if all_data:
            final_df = pd.concat(all_data)
            final_df.rename(columns={
                'time': 'date',
                'temperature_2m_mean': 'avg_temp',
                'wind_speed_10m_max': 'max_wind',
                'rain_sum': 'total_rain',
                'snowfall_sum': 'total_snow',
                'soil_temperature_0_to_7cm_mean': 'avg_soil_temp'
            }, inplace=True)
            
            final_df.to_csv(OUTPUT_FILE, index=False)
            log_message(f"✔ Data Saved: {OUTPUT_FILE}", log)
            log_message(f"Total Records: {len(final_df)}", log)
            log_message(f"Success Rate: {success_count}/{total_requests}", log)
        else:
            log_message("FAILED: No data fetched.", log)

if __name__ == "__main__":
    fetch_multivariate_data()
