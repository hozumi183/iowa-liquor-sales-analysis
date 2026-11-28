import pandas as pd
df = pd.read_parquet("iowa_liquor_cleaned.parquet")

agg_df = df.groupby(
    ['year_month', 'county_name', 'category_name', 'day_of_week'],
    as_index=False
).agg(
    revenue=('sales_dollars', 'sum'),
    profit=('total_profit', 'sum'),
    bottles=('sales_bottles', 'sum')
)

agg_df.to_parquet("dashboard_data.parquet", index=False)
print(f"Original rows: {len(df):,} -> Aggregated rows: {len(agg_df):,}")
print("Saved successfully to 'dashboard_data.parquet'")