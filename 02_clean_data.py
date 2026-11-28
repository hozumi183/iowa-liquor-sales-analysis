import pandas as pd
import glob
import os

file_paths = sorted(glob.glob(os.path.join("raw_data", "*.csv")))
df = pd.concat([pd.read_csv(f, low_memory=False) for f in file_paths], ignore_index=True)
print(f"Initial shape: {df.shape[0]:,} rows, {df.shape[1]} columns")

df['ordered_on'] = pd.to_datetime(df['ordered_on'], errors='coerce')
print("\n DATE RANGE & MONTHLY COUNTS ")
print(f"Min Date: {df['ordered_on'].min()}")
print(f"Max Date: {df['ordered_on'].max()}")
print(df['ordered_on'].dt.to_period('M').value_counts().sort_index())

df = df.drop_duplicates()
invalid_count = len(df[(df['sales_bottles'] <= 0) | (df['sales_dollars'] <= 0)])
print(f"\nRemoved {invalid_count:,} invalid/return rows (bottles or sales <= 0).")
df = df[(df['sales_bottles'] > 0) & (df['sales_dollars'] > 0)].copy()

text_cols = ['store_city', 'county_name', 'category_name', 'vendor_name', 'store_name']
for col in text_cols:
    df[col] = df[col].fillna('UNKNOWN').astype(str).str.upper().str.strip()
df['year_month'] = df['ordered_on'].dt.to_period('M').astype(str)
df['quarter'] = 'Q' + df['ordered_on'].dt.quarter.astype(str)
df['day_of_week'] = df['ordered_on'].dt.day_name()

df['total_cost'] = df['state_bottle_cost'] * df['sales_bottles']
df['total_profit'] = df['sales_dollars'] - df['total_cost']
df['profit_margin_pct'] = (df['total_profit'] / df['sales_dollars']) * 100
cols_to_keep = [
    'invoice_id', 'ordered_on', 'year_month', 'quarter', 'day_of_week',
    'store_no', 'store_name', 'store_city', 'county_name',
    'category_name', 'vendor_name', 'im_desc',
    'bottle_volume_ml', 'state_bottle_cost', 'state_bottle_retail',
    'sales_bottles', 'sales_liters', 'sales_dollars',
    'total_cost', 'total_profit', 'profit_margin_pct'
]
df_clean = df[cols_to_keep]
output_path = "iowa_liquor_cleaned.parquet"
df_clean.to_parquet(output_path, index=False)

print("\n CLEANING SUMMARY ")
print(f"Final shape: {df_clean.shape[0]:,} rows, {df_clean.shape[1]} columns")
print(f"Total Revenue: ${df_clean['sales_dollars'].sum():,.2f}")
print(f"Total Profit:  ${df_clean['total_profit'].sum():,.2f}")
print(f"Avg Margin:    {(df_clean['total_profit'].sum() / df_clean['sales_dollars'].sum()) * 100:.2f}%")
print(f"Saved successfully to '{output_path}'")