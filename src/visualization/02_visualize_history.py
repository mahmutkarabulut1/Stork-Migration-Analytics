import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import folium
from folium.plugins import HeatMap
from pathlib import Path
import sys

# --- CONFIGURATION & PATHS ---
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent

DATA_DIR = PROJECT_ROOT / "data" / "raw"
CLIMATE_FILE = DATA_DIR / "advanced_climate_data.csv"
STORK_FILE = DATA_DIR / "stork_data.csv"

OUTPUT_FIG_DIR = PROJECT_ROOT / "outputs" / "figures"
OUTPUT_MAP_DIR = PROJECT_ROOT / "outputs" / "maps"

# --- OTOMATİK KLASÖR OLUŞTURMA (BUG FIX) ---
# Eğer klasörler yoksa, hata vermek yerine yaratır.
OUTPUT_FIG_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_MAP_DIR.mkdir(parents=True, exist_ok=True)

def load_data():
    """Loads stork and ADVANCED climate data."""
    print(f"Loading data from: {DATA_DIR}")
    try:
        df_stork = pd.read_csv(STORK_FILE)
        df_climate = pd.read_csv(CLIMATE_FILE)
        return df_stork, df_climate
    except FileNotFoundError as e:
        print(f"Error: Data file not found. {e}")
        sys.exit(1)

def plot_climate_vs_migration(df_stork, df_climate):
    """Generates a dual-axis line chart comparing Winter Stork Counts vs Temperature."""
    print("Generating Trend Chart...")
    
    # 1. Filter Winter Data (Dec, Jan, Feb)
    winter_months = [1, 2, 12]
    stork_winter = df_stork[df_stork['month'].isin(winter_months)]
    
    # 2. Group Stork Counts by Year
    stork_counts = stork_winter.groupby('year').size().reset_index(name='stork_count')
    
    # 3. Process Climate Data (Average Winter Temp per Year)
    # Ensure date format
    df_climate['date'] = pd.to_datetime(df_climate['date'])
    climate_winter = df_climate[df_climate['date'].dt.month.isin(winter_months)]
    
    # 'avg_temp' column from advanced_climate_data.csv
    temp_counts = climate_winter.groupby('year')['avg_temp'].mean().reset_index()
    
    # 4. Merge Dataframes
    merged = pd.merge(stork_counts, temp_counts, on='year')
    
    # 5. Plotting
    sns.set_style("whitegrid")
    fig, ax1 = plt.subplots(figsize=(12, 6))

    # Axis 1: Stork Counts (Bar/Line)
    color_stork = 'tab:red'
    ax1.set_xlabel('Year', fontsize=12, fontweight='bold')
    ax1.set_ylabel('Winter Stork Count (Observed)', color=color_stork, fontsize=12, fontweight='bold')
    sns.lineplot(data=merged, x='year', y='stork_count', ax=ax1, color=color_stork, marker='o', linewidth=3, label='Stork Count')
    ax1.tick_params(axis='y', labelcolor=color_stork)
    ax1.grid(True, alpha=0.3)

    # Axis 2: Temperature
    ax2 = ax1.twinx()
    color_temp = 'tab:blue'
    ax2.set_ylabel('Avg. Winter Temperature (°C)', color=color_temp, fontsize=12, fontweight='bold')
    sns.lineplot(data=merged, x='year', y='avg_temp', ax=ax2, color=color_temp, marker='s', linestyle='--', linewidth=2, label='Temperature')
    ax2.tick_params(axis='y', labelcolor=color_temp)

    plt.title('Evidence of The Stork Shift: Rising Temperatures vs. Overwintering Storks', fontsize=14, pad=20)
    
    # Save
    output_path = OUTPUT_FIG_DIR / "Fig1_Climate_vs_Stork_Trend.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    print(f"✔ Chart saved to: {output_path}")

def generate_heatmap(df_stork):
    """Generates an interactive Folium heatmap of winter sightings."""
    print("Generating Interactive Heatmap...")
    
    winter_months = [1, 2, 12]
    stork_winter = df_stork[df_stork['month'].isin(winter_months)]
    
    # Base Map (Focused on Turkey)
    m = folium.Map(location=[39.0, 35.0], zoom_start=6, tiles="CartoDB dark_matter")
    
    heat_data = stork_winter[['decimalLatitude', 'decimalLongitude']].values.tolist()
    HeatMap(heat_data, radius=10, blur=15, min_opacity=0.4).add_to(m)
    
    top_provinces = stork_winter['stateProvince'].value_counts().head(5)
    for province, count in top_provinces.items():
        try:
            prov_loc = stork_winter[stork_winter['stateProvince'] == province].iloc[0]
            folium.Marker(
                [prov_loc['decimalLatitude'], prov_loc['decimalLongitude']],
                popup=f"<b>{province}</b><br>Winter Sightings: {count}",
                icon=folium.Icon(color="red", icon="info-sign")
            ).add_to(m)
        except IndexError:
            pass
        
    output_path = OUTPUT_MAP_DIR / "Fig2_Geospatial_Heatmap.html"
    m.save(output_path)
    print(f"✔ Map saved to: {output_path}")

if __name__ == "__main__":
    print("--- STARTING VISUALIZATION PIPELINE ---")
    stork_df, climate_df = load_data()
    plot_climate_vs_migration(stork_df, climate_df)
    generate_heatmap(stork_df)
    print("--- VISUALIZATION COMPLETE ---")
