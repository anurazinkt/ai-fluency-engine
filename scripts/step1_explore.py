"""Step 1: look at the Bombay High Court cases you downloaded.

Run it from the project folder with:
    python scripts/step1_explore.py
"""
import glob

import pandas as pd

files = glob.glob("data/raw/**/*.parquet", recursive=True)
if not files:
    print("No data found. Run the 'aws s3 sync' command first (see README).")
    raise SystemExit

cases = pd.concat(pd.read_parquet(f) for f in files)

print("Number of cases:", len(cases))
print()
print("Three example titles:")
for title in cases["title"].head(3):
    print("  ", title)
print()

# The case type is the part of the title before the first "/", e.g. "WP" in "WP/28/2024 of ..."
cases["type"] = cases["title"].str.split("/").str[0]
print("Most common case types:")
print(cases["type"].value_counts().head(10).to_string())
print()
print("Cases with no judge name:", cases["judge"].isna().sum())
print("Cases with no decision date:", cases["decision_date"].isna().sum())
