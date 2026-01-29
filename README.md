# The Stork Shift: Why Are They Staying?
### Multivariate Analysis of Climate & Anthropogenic Drivers on Stork Migration

![Status](https://img.shields.io/badge/Status-Completed-success)
![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![License](https://img.shields.io/badge/License-MIT-green)

## Overview
Traditionally, White Storks (*Ciconia ciconia*) migrate from Europe/Turkey to Africa during winter. However, recent data shows a drastic increase in the overwintering population in Turkey.

**"The Stork Shift"** is a data science project that investigates the root causes of this behavioral change using historical climate data (15 years), biological observation records, and socioeconomic indicators.

## Key Findings
Our machine learning models challenged the common "Global Warming" narrative:
1.  **Temperature is NOT the main driver:** Correlation with temperature is negligible ($R \approx -0.07$).
2.  **Wind Barrier Hypothesis:** Strong winds and storms act as a physical barrier, forcing storks to ground ($R \approx +0.40$).
3.  **The Human Factor (Synanthropization):** The strongest correlation ($R \approx +0.80$) was found with Human Population (a proxy for waste/food availability).

> **Conclusion:** Storks are not just "staying warm"; they are being **trapped by wind** and **fed by humans**.

## Project Structure
\`\`\`
TheStorkShift/
├── data/
│   ├── raw/             # Raw CSVs from APIs
│   └── ecosystem_...    # Final merged dataset (Climate + Human)
├── src/
│   ├── data/            # ETL Scripts (Open-Meteo API)
│   ├── modeling/        # ML Models (Linear Regression, Feature Importance)
│   └── visualization/   # Trend Charts & Geospatial Heatmaps
├── outputs/
│   ├── figures/         # Generated Charts (PNG)
│   ├── reports/         # Technical Analysis Reports (MD)
│   └── maps/            # Interactive Heatmaps (HTML)
└── requirements.txt     # Dependencies
\`\`\`

## Installation & Usage

1. **Clone the repo:**
   \`\`\`bash
   git clone https://github.com/YOUR_USERNAME/TheStorkShift.git
   cd TheStorkShift
   \`\`\`

2. **Install dependencies:**
   \`\`\`bash
   pip install -r requirements.txt
   \`\`\`

3. **Run the Pipeline:**
   \`\`\`bash
   # Step 1: Fetch Climate Data & Add Human Factors
   python src/data/01_fetch_climate_data.py
   python src/data/02_add_human_factor.py

   # Step 2: Run AI Model & Generate Report
   python src/modeling/03_run_forecast_model.py
   
   # Step 3: Visualize Trends
   python src/visualization/02_visualize_history.py
   \`\`\`

## Results & Visualizations
| Feature Importance | 2030 Forecast |
|:---:|:---:|
| ![Feature Importance](outputs/figures/Fig5_Human_vs_Climate_Impact.png) | ![Forecast](outputs/figures/Fig6_Final_Forecast.png) |

## Technologies
* **Python** (Pandas, NumPy)
* **Machine Learning** (Scikit-Learn)
* **Visualization** (Matplotlib, Seaborn, Folium)
* **Data Engineering** (ETL, Open-Meteo API)

## Author
**Mahmut Karabulut** - Computer Engineering Student @ Ege University
