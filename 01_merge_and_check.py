import pandas as pd
import glob
import os
file_paths = sorted(glob.glob(os.path.join("raw_data", "*.csv")))
print(f"Found {len(file_paths)} files:", file_paths)

df_list = []
for file in file_paths:
    temp_df = pd.read_csv(file, low_memory=False)
    # Strip any accidental leading/trailing spaces in column names
    temp_df.columns = temp_df.columns.str.strip()
    print(f"- {os.path.basename(file)}: {temp_df.shape[0]:,} rows, {temp_df.shape[1]} columns")
    df_list.append(temp_df)

df = pd.concat(df_list, ignore_index=True)

print("\n MERGED DATASET OVERVIEW ")
print(f"Total shape: {df.shape[0]:,} rows, {df.shape[1]} columns")

print("\n COLUMNS & DATA TYPES ")
print(df.dtypes)

date_cols = [col for col in df.columns if 'date' in col.lower()]
print("\n DATE RANGE & MONTHLY RECORD COUNTS ")
if date_cols:
    date_col = date_cols[0]
    print(f"Detected date column: '{date_col}'")
    df[date_col] = pd.to_datetime(df[date_col], errors='coerce')
    print("Min Date:", df[date_col].min())
    print("Max Date:", df[date_col].max())
    print(df[date_col].dt.to_period('M').value_counts().sort_index())
else:
    print("No column containing 'date' was found. Check the column list above.")

print("\n MISSING VALUES (NULL COUNTS) ")
missing = df.isnull().sum()
print(missing[missing > 0])