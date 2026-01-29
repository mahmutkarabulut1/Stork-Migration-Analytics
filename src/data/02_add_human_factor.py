import pandas as pd
from pathlib import Path
import sys

# --- CONFIG ---
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
INPUT_FILE = RAW_DATA_DIR / "advanced_climate_data.csv"
OUTPUT_FILE = RAW_DATA_DIR / "ecosystem_with_human_data.csv"

def add_human_proxy():
    print("--- ADDING ANTHROPOGENIC (HUMAN) FACTORS ---")
    
    # 1. Load Existing Climate Data
    if not INPUT_FILE.exists():
        print("Error: Climate data missing. Run '01_fetch_climate_data.py' first.")
        sys.exit(1)
        
    df = pd.read_csv(INPUT_FILE)
    print(f"Loaded {len(df)} climate records.")
    
    # 2. Define Human Population Data (Turkey Total - Approximate TUIK Data)
    # Why Population? More Humans = More Waste/Agriculture = More Food for Storks
    human_data = {
        2010: 73.7, 2011: 74.7, 2012: 75.6, 2013: 76.6, 2014: 77.6,
        2015: 78.7, 2016: 79.8, 2017: 80.8, 2018: 82.0, 2019: 83.1,
        2020: 83.6, 2021: 84.6, 2022: 85.2, 2023: 85.3, 2024: 85.8,
        2025: 86.2, 2026: 86.7 # Projections
    }
    
    # Map the dictionary to a new column
    df['human_pop_millions'] = df['year'].map(human_data)
    
    # 3. Create "Waste Index" (Synthetic Proxy)
    # Assumption: Waste grows slightly faster than population due to consumption habits
    # Formula: Population * 1.1 (Just as a scaling factor for the model)
    df['waste_index'] = df['human_pop_millions'] * 1.1
    
    # 4. Save
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"✔ Added Human Factors: 'human_pop_millions', 'waste_index'")
    print(f"Saved to: {OUTPUT_FILE}")
    print(df[['year', 'human_pop_millions']].drop_duplicates().head())

if __name__ == "__main__":
    add_human_proxy()
