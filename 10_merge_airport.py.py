"""
Merge Airport Data into cities_updated_v2.csv
Adds two columns:
  airport_pax_fy2526       - FY 2025-26 total passengers (0 if no airport)
  airport_pax_yoy_growth   - YoY growth % vs FY 2024-25 (blank if no airport)

Run:
  cd C:\highway_project
  py merge_airport_data.py
"""

import pandas as pd

BASE_DIR = r"C:\highway_project"

cities_file  = f"{BASE_DIR}\\cities_updated_v2.csv"
airport_file = f"{BASE_DIR}\\airport_match_results.csv"
output_file  = f"{BASE_DIR}\\cities_updated_v2.csv"  # overwrites in place

# ── LOAD ──────────────────────────────────────────────────────────────────────

cities_df  = pd.read_csv(cities_file)
airport_df = pd.read_csv(airport_file)

print(f"Cities loaded:  {len(cities_df)}")
print(f"Airport rows:   {len(airport_df)}")
print(f"Cities with airport data: {(airport_df['pax'] > 0).sum()}")
print()

# ── MERGE ─────────────────────────────────────────────────────────────────────

# airport_match_results has 'city' and 'state' columns
# Merge on city_name + state
airport_df = airport_df.rename(columns={
    'city'   : 'city_name',
    'pax'    : 'airport_pax_fy2526',
    'growth' : 'airport_pax_yoy_growth'
})[['city_name', 'airport_pax_fy2526', 'airport_pax_yoy_growth']]

# Clean city names for matching
airport_df['city_name'] = airport_df['city_name'].str.strip()
cities_df['city_name']  = cities_df['city_name'].str.strip()

merged = cities_df.merge(airport_df, on='city_name', how='left')

# Fill cities with no airport as 0 passengers
merged['airport_pax_fy2526'] = merged['airport_pax_fy2526'].fillna(0).astype(int)
# YoY growth stays blank (NA) for cities with no airport

# ── SAVE ──────────────────────────────────────────────────────────────────────

merged.to_csv(output_file, index=False)

# ── SUMMARY ───────────────────────────────────────────────────────────────────

with_airport = (merged['airport_pax_fy2526'] > 0).sum()
without      = (merged['airport_pax_fy2526'] == 0).sum()

print(f"Cities WITH airport data:    {with_airport}")
print(f"Cities WITHOUT airport:      {without}")
print(f"Total columns now:           {len(merged.columns)}")
print()
print("Top 10 cities by passenger traffic (FY 2025-26):")
print(merged[merged['airport_pax_fy2526']>0]
      .nlargest(10, 'airport_pax_fy2526')
      [['city_name','state','airport_pax_fy2526','airport_pax_yoy_growth']]
      .to_string(index=False))
print()
print(f"File saved: {output_file}")