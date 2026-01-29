import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from pathlib import Path
import sys
from datetime import datetime

# --- CONFIG ---
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "raw"
FIG_DIR = PROJECT_ROOT / "outputs" / "figures"
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"
REPORT_FILE = REPORT_DIR / "Final_Eco_Human_Report.md"

def run_advanced_modeling():
    with open(REPORT_FILE, "w", encoding="utf-8") as report:
        
        def write_report(text):
            print(text)
            report.write(text + "\n")
            
        write_report("# 🌍 The Stork Shift: Climate + Human Impact Report")
        write_report(f"**Date:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")
        
        # 1. LOAD DATA (New file with human factors)
        try:
            df_stork = pd.read_csv(DATA_DIR / "stork_data.csv")
            # Using the new dataset with human data
            df_ecosystem = pd.read_csv(DATA_DIR / "ecosystem_with_human_data.csv")
            write_report(f"✔ Data Loaded: Climate + Human Factors included.")
        except FileNotFoundError:
            print("Error: Data missing. Run '02_add_human_factor.py' first.")
            sys.exit(1)

        # 2. DATA PREP
        winter_months = [1, 2, 12]
        stork_winter = df_stork[df_stork['month'].isin(winter_months)]
        y_target = stork_winter.groupby('year').size().reset_index(name='stork_count')

        df_ecosystem['date'] = pd.to_datetime(df_ecosystem['date'])
        climate_winter = df_ecosystem[df_ecosystem['date'].dt.month.isin(winter_months)]
        
        # Aggregate Rules
        X_features = climate_winter.groupby('year').agg({
            'avg_temp': 'mean',
            'max_wind': 'mean',
            'total_rain': 'sum',
            'total_snow': 'sum',
            'avg_soil_temp': 'mean',
            'human_pop_millions': 'mean' # Human factor is constant per year
        }).reset_index()

        data = pd.merge(y_target, X_features, on='year')
        
        # 3. CORRELATION ANALYSIS
        features = ['avg_temp', 'max_wind', 'total_rain', 'total_snow', 'human_pop_millions']
        corr = data[['stork_count'] + features].corr()['stork_count'].drop('stork_count')
        
        write_report("## 1. Drivers Analysis (Correlation)")
        write_report("| Factor | Correlation | Interpretation |")
        write_report("|---|---|---|")
        
        for feature, value in corr.items():
            write_report(f"| {feature} | **{value:.4f}** | ... |")
        write_report("\n")

        # 4. REGRESSION MODEL
        X = data[features].fillna(0)
        y = data['stork_count']
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        model = LinearRegression()
        model.fit(X_scaled, y)
        r2 = model.score(X_scaled, y)
        
        write_report(f"## 2. Model Accuracy")
        write_report(f"- **New R² Score:** {r2:.4f}")
        if r2 > 0.31:
            write_report(f"🚀 SUCCESS: Adding human population improved the model explanation power!")
        else:
            write_report(f"Note: Human factor did not significantly improve the linear model.")

        # 5. FEATURE IMPORTANCE PLOT
        importance = pd.DataFrame({
            'Feature': ['Temperature', 'Wind', 'Rain', 'Snow', 'Human Pop (Waste)'],
            'Importance': model.coef_
        })
        importance['Abs_Importance'] = importance['Importance'].abs()
        importance = importance.sort_values('Abs_Importance', ascending=False)

        plt.figure(figsize=(10, 6))
        sns.barplot(data=importance, x='Importance', y='Feature', palette='viridis')
        plt.title('What Keeps Storks Here? (Climate vs. Humans)')
        plt.xlabel('Impact Strength')
        plt.tight_layout()
        plt.savefig(FIG_DIR / "Fig5_Human_vs_Climate_Impact.png", dpi=300)
        write_report(f"Feature Importance saved to Fig5.")

        # 6. 2030 FORECAST
        last_vals = X.iloc[-1]
        future_years = []
        future_preds = []
        current_year = data['year'].max()
        
        for i in range(1, 7):
            fy = current_year + i
            # Scenario: Wind +0.2, Human Pop +0.5M/year
            f_temp = last_vals['avg_temp'] + (i * 0.1)
            f_wind = last_vals['max_wind'] + (i * 0.2)
            f_rain = last_vals['total_rain'] 
            f_snow = max(0, last_vals['total_snow'] * (0.90 ** i))
            f_pop = last_vals['human_pop_millions'] + (i * 0.5)
            
            f_input = scaler.transform([[f_temp, f_wind, f_rain, f_snow, f_pop]])
            pred = model.predict(f_input)[0]
            future_years.append(fy)
            future_preds.append(pred)
            
        final_pred = int(future_preds[-1])
        write_report(f"\n## 3. 2030 Prediction: {final_pred} Storks")
        
        plt.figure(figsize=(12, 6))
        plt.plot(data['year'], data['stork_count'], 'bo-', label='Historical')
        plt.plot(future_years, future_preds, 'g*--', label='Forecast (Human+Climate)', markersize=12)
        plt.annotate(f"2030: ~{final_pred}", (future_years[-1], future_preds[-1]), textcoords="offset points", xytext=(-20,20))
        plt.title('2030 Forecast with Human Impact', fontsize=14)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.savefig(FIG_DIR / "Fig6_Final_Forecast.png", dpi=300)

if __name__ == "__main__":
    run_advanced_modeling()
