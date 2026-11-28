# Iowa Liquor Wholesale Sales Analysis (2026 YTD)

An end-to-end Data Analytics project analyzing **2+ million wholesale liquor transaction records** from the State of Iowa (January – October 2026), featuring automated quarterly data ingestion, data cleaning, exploratory data analysis (EDA), and an interactive **Python Dash** web dashboard.

![Dashboard Preview](charts/dashboard_preview.png)

## 1. Business Context & Objectives
Iowa is an Alcoholic Beverage Control (ABC) state, meaning the state acts as the sole wholesaler of spirits to retail stores, restaurants, and bars. This project analyzes **B2B wholesale distribution data** to answer key business questions:
- How have wholesale revenue and gross profit trended across 2026 YTD?
- Which product categories and counties drive the majority of state revenue?
- What ordering patterns exist across days of the week, and what do they reveal about retail restocking behavior?

## 2. Dataset & Data Pipeline
- **Source:** Iowa Liquor Sales (State of Iowa Open Data Portal) — 4 quarterly CSV files covering `2026-01-01` to `2026-10-30`.
- **Scale:** `2,029,764` raw records → `2,028,131` cleaned records (99.92% data retention).
- **Tech Stack:** Python (`pandas`, `pyarrow`, `matplotlib`, `seaborn`, `plotly`, `dash`), Parquet storage.

### Data Cleaning Highlights (`02_clean_data.py`)
1. **Multi-file Ingestion:** Automatically merged 4 quarterly CSV exports into a unified dataset.
2. **Line-Item Integrity:** Preserved multi-item invoices by deduplicating on exact row matches rather than `invoice_id` alone (preventing accidental loss of multi-SKU orders).
3. **Anomaly Removal:** Filtered out `1,619` return/adjustment rows where `sales_bottles <= 0` or `sales_dollars <= 0`.
4. **Missing Value Imputation:** Standardized text fields and filled minor missing geographic/category values (~0.13% of rows) with `UNKNOWN` to retain 100% of total state revenue.
5. **Performance Optimization:** Exported cleaned data to `.parquet` and created an aggregated dataset (`dashboard_data.parquet`) for sub-second dashboard filtering.

## 3. Key Findings & Business Insights

| Metric | 2026 YTD Value (Jan – Oct) |
| :--- | :--- |
| **Total Wholesale Revenue** | **$340.64M** |
| **Total Gross Profit** | **$114.47M** |
| **Average Profit Margin** | **33.60%** |
| **Cleaned Transaction Lines** | **2,028,131** |

1. **B2B Restocking Cycle Drives Mid-Week Peaks:**
   - Weekday revenue ranges from **$62.5M to $72.0M**, peaking on **Wednesday ($71.99M)**, whereas **Saturday ($3.68M)** and **Sunday ($0.96M)** are minimal.
   - *Domain Insight:* Because this is B2B wholesale data rather than B2C retail sales, stores place bulk restocking orders Monday–Friday (especially Tuesday–Wednesday) to prepare inventory for weekend consumer demand.
2. **Strong Q4 Ramp-Up in October:**
   - Revenue grew steadily from **$28.59M in January** to a YTD peak of **$38.99M in October (+8.96% MoM)**, signaling early holiday inventory buildup by retailers.
3. **High Geographic Concentration (Pareto Effect):**
   - Just **10 out of 100 counties** generate **64.72%** of total state revenue, led by **Polk County ($80.14M)** — nearly 2.7x larger than the second-largest county, Linn ($29.84M).
4. **Category Dominance & Regulated Margins:**
   - **American Vodkas ($53.58M)** leads single categories, while the combined **Whiskey segment (~$104.5M)** nearly doubles it.
   - Profit margins remain tightly clustered around **33.5% – 33.7%** across all top categories, reflecting Iowa's standardized 50% state wholesale markup policy.

## 4. Exploratory Visualizations
| Monthly Revenue & Profit Trend | Wholesale Revenue by Day of Week |
| :---: | :---: |
| ![Monthly Trend](charts/01_monthly_trend.png) | ![Day of Week](charts/04_day_of_week.png) |

| Top 10 Liquor Categories | Top 10 Counties |
| :---: | :---: |
| ![Top Categories](charts/02_top_categories.png) | ![Top Counties](charts/03_top_counties.png) |

## 5. Project Structure
```text
├── 01_merge_and_check.py          # Initial schema inspection & quarterly CSV merge check
├── 02_clean_data.py               # Data cleaning, feature engineering & Parquet export
├── 03_eda_and_charts.py           # Exploratory analysis & static chart generation
├── 04_prepare_dashboard_data.py   # Data aggregation for fast dashboard performance
├── app.py                         # Interactive Python Dash web application
├── dashboard_data.parquet         # Aggregated dataset powering the dashboard
├── charts/                        # Exported EDA charts & dashboard preview
├── requirements.txt               # Python dependencies
└── README.md                      # Project documentation
```

## 6. How to Run Locally
```bash
# 1. Clone the repository
git clone https://github.com/hozumi183/iowa-liquor-sales-analysis.git
cd iowa-liquor-sales-analysis

# 2. Install dependencies
pip install -r requirements.txt

# 3. Launch the interactive Dash dashboard
python app.py
```
Open your browser and navigate to `http://127.0.0.1:8050/`.