import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

df = pd.read_parquet("iowa_liquor_cleaned.parquet")
os.makedirs("charts", exist_ok=True)

sns.set_theme(style="whitegrid")
plt.rcParams['figure.dpi'] = 150

monthly = df.groupby('year_month').agg(
    revenue=('sales_dollars', 'sum'),
    profit=('total_profit', 'sum'),
    bottles=('sales_bottles', 'sum')
).reset_index()

monthly['revenue_m'] = monthly['revenue'] / 1e6
monthly['profit_m'] = monthly['profit'] / 1e6
monthly['mom_growth_pct'] = monthly['revenue'].pct_change() * 100

print(" 1. MONTHLY PERFORMANCE (MILLION USD) ")
print(monthly[['year_month', 'revenue_m', 'profit_m', 'mom_growth_pct']].to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(monthly['year_month'], monthly['revenue_m'], marker='o', linewidth=2.5, label='Revenue ($M)', color='#1f77b4')
ax.plot(monthly['year_month'], monthly['profit_m'], marker='s', linewidth=2.5, label='Gross Profit ($M)', color='#2ca02c')
ax.set_title('Iowa Liquor Monthly Revenue & Profit Trend (Jan–Oct 2026)', fontsize=13, fontweight='bold', pad=12)
ax.set_xlabel('Month')
ax.set_ylabel('USD (Millions)')
ax.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig('charts/01_monthly_trend.png', dpi=300)
plt.close()

top_cat = df.groupby('category_name').agg(
    revenue=('sales_dollars', 'sum'),
    profit=('total_profit', 'sum')
).sort_values('revenue', ascending=False).head(10).reset_index()

top_cat['revenue_m'] = top_cat['revenue'] / 1e6
top_cat['margin_pct'] = (top_cat['profit'] / top_cat['revenue']) * 100

print("\n 2. TOP 10 CATEGORIES ")
print(top_cat[['category_name', 'revenue_m', 'margin_pct']].to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=top_cat, y='category_name', x='revenue_m', palette='Blues_r', hue='category_name', legend=False, ax=ax)
ax.set_title('Top 10 Liquor Categories by Revenue (Jan–Oct 2026)', fontsize=13, fontweight='bold', pad=12)
ax.set_xlabel('Revenue ($ Millions)')
ax.set_ylabel('')
plt.tight_layout()
plt.savefig('charts/02_top_categories.png', dpi=300)
plt.close()

county_sales = df.groupby('county_name')['sales_dollars'].sum().sort_values(ascending=False)
top10_counties = county_sales.head(10).reset_index()
top10_counties['revenue_m'] = top10_counties['sales_dollars'] / 1e6
top10_share = (county_sales.head(10).sum() / county_sales.sum()) * 100

print(f"\n 3. GEOGRAPHIC CONCENTRATION ")
print(f"Total Counties: {len(county_sales)}")
print(f"Top 10 Counties account for {top10_share:.2f}% of total state revenue.")
print(top10_counties[['county_name', 'revenue_m']].to_string(index=False))

fig, ax = plt.subplots(figsize=(10, 6))
sns.barplot(data=top10_counties, y='county_name', x='revenue_m', palette='viridis', hue='county_name', legend=False, ax=ax)
ax.set_title(f'Top 10 Counties by Revenue ({top10_share:.1f}% of Total State Sales)', fontsize=13, fontweight='bold', pad=12)
ax.set_xlabel('Revenue ($ Millions)')
ax.set_ylabel('')
plt.tight_layout()
plt.savefig('charts/03_top_counties.png', dpi=300)
plt.close()

day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow_sales = df.groupby('day_of_week')['sales_dollars'].sum().reindex(day_order).fillna(0).reset_index()
dow_sales['revenue_m'] = dow_sales['sales_dollars'] / 1e6

print("\n 4. REVENUE BY DAY OF WEEK ")
print(dow_sales[['day_of_week', 'revenue_m']].to_string(index=False))

fig, ax = plt.subplots(figsize=(9, 5))
sns.barplot(data=dow_sales, x='day_of_week', y='revenue_m', palette='coolwarm', hue='day_of_week', legend=False, ax=ax)
ax.set_title('Total Revenue by Day of Week (Jan–Oct 2026)', fontsize=13, fontweight='bold', pad=12)
ax.set_xlabel('')
ax.set_ylabel('Revenue ($ Millions)')
plt.tight_layout()
plt.savefig('charts/04_day_of_week.png', dpi=300)
plt.close()

print("\nAll 4 charts have been saved to the 'charts/' folder!")