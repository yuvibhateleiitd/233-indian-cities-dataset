"""
02_data_validation.py
233 Indian Cities -- Economic Activity Dataset
NIPFP Research Package

Runs automated quality checks on cities_updated_v3.csv and prints a
validation report. Also saves results to validation_report.json.

Run:
  cd C:\highway_project
  py 02_data_validation.py
"""

import pandas as pd
import numpy as np
import json
from datetime import date

BASE_DIR   = r"C:\Deliverables"
INPUT_FILE = f"{BASE_DIR}\\cities_updated_v3.csv"
OUT_JSON   = f"{BASE_DIR}\\validation_report.json"

df = pd.read_csv(INPUT_FILE)

osm_cols = ['restaurants','schools','hospitals','banks','cafes','pharmacies',
            'supermarkets','clothing_stores','bus_stations','metro_stations',
            'railway_stations','cinemas','gyms']

results = {}
issues  = []

print("=" * 60)
print("DATA VALIDATION REPORT")
print("233 Indian Cities -- Economic Activity Dataset")
print(f"Run date: {date.today()}")
print("=" * 60)

# ── 1. BASIC STRUCTURE ────────────────────────────────────────
print("\n1. BASIC STRUCTURE")
print(f"   Rows:    {len(df)}")
print(f"   Columns: {len(df.columns)}")
results['total_rows']    = len(df)
results['total_columns'] = len(df.columns)

expected_rows = 233
if len(df) != expected_rows:
    issues.append(f"Row count {len(df)} != expected {expected_rows}")
    print(f"   WARNING: Expected {expected_rows} rows")
else:
    print(f"   PASS: Row count = 233")

# ── 2. DUPLICATE CHECKS ───────────────────────────────────────
print("\n2. DUPLICATE CHECKS")

dup_ids = df['city_id'].duplicated().sum()
dup_coords = df.duplicated(subset=['latitude','longitude']).sum()
dup_names  = df.duplicated(subset=['city_name','state']).sum()

results['duplicate_city_ids']   = int(dup_ids)
results['duplicate_coordinates'] = int(dup_coords)
results['duplicate_names']       = int(dup_names)

for label, val in [('Duplicate city_ids', dup_ids),
                   ('Duplicate coordinates', dup_coords),
                   ('Duplicate city+state names', dup_names)]:
    status = "PASS" if val == 0 else "FAIL"
    print(f"   {status}: {label} = {val}")
    if val > 0:
        issues.append(f"{label}: {val} duplicates found")

# ── 3. COORDINATE BOUNDS ──────────────────────────────────────
print("\n3. COORDINATE BOUNDS (India: lat 6-37.5N, lon 68-97.5E)")

out_bounds = df[
    (df['latitude']  < 6.0)  | (df['latitude']  > 37.5) |
    (df['longitude'] < 68.0) | (df['longitude'] > 97.5)
]
results['coordinates_out_of_bounds'] = len(out_bounds)

if len(out_bounds) == 0:
    print("   PASS: All coordinates within India bounds")
else:
    print(f"   FAIL: {len(out_bounds)} cities outside India bounds:")
    print(out_bounds[['city_id','city_name','latitude','longitude']].to_string())
    issues.append(f"{len(out_bounds)} coordinates outside India bounds")

# ── 4. NULL VALUE AUDIT ───────────────────────────────────────
print("\n4. NULL VALUE AUDIT")

# Columns that must never be null
must_have = ['city_id','city_name','state','latitude','longitude']
for col in must_have:
    n = df[col].isnull().sum()
    status = "PASS" if n == 0 else "FAIL"
    print(f"   {status}: {col} nulls = {n}")
    if n > 0:
        issues.append(f"Required column '{col}' has {n} nulls")

# Columns where nulls are expected (partial coverage)
partial_cols = {
    'correction_reason'    : 'expected -- only corrected cities',
    'validator_comment'    : 'expected -- only validated cities',
    'mf_aum_pct_q4fy26'   : 'expected -- only cities in AMFI top list',
    'aqi_pm25_2023'        : 'expected -- only CPCB monitored cities',
    'airport_pax_fy2526'   : 'expected -- only cities with airports',
    'ss_rank'              : 'expected -- only Swachh Survekshan cities',
}
print("\n   Partial coverage columns (nulls expected):")
for col, reason in partial_cols.items():
    if col in df.columns:
        n     = df[col].isnull().sum()
        pct   = n / len(df) * 100
        print(f"   INFO: {col}: {n} nulls ({pct:.0f}%) -- {reason}")

results['null_counts'] = {col: int(df[col].isnull().sum()) for col in df.columns}

# ── 5. OSM COVERAGE ───────────────────────────────────────────
print("\n5. OSM DENSITY COVERAGE")

df['total_osm'] = df[osm_cols].sum(axis=1)
zero_osm = (df['total_osm'] == 0).sum()
all_cats  = (df[osm_cols] > 0).all(axis=1).sum()
median_zero_cats = (df[osm_cols] == 0).sum(axis=1).median()

results['osm_all_zero_cities']     = int(zero_osm)
results['osm_all_nonzero_cities']  = int(all_cats)
results['osm_median_zero_categories'] = int(median_zero_cats)

print(f"   Cities with ALL categories = 0:     {zero_osm}")
print(f"   Cities with ALL categories > 0:     {all_cats}")
print(f"   Median categories with zero/city:   {median_zero_cats:.0f} of 13")

for col in osm_cols:
    zeros = (df[col] == 0).sum()
    pct   = zeros / len(df) * 100
    print(f"   {col:25} zeros: {zeros:3d} ({pct:.0f}%)")

# ── 6. CORRECTION STATS ───────────────────────────────────────
print("\n6. COORDINATE CORRECTION STATS")

n_corrected = (df['is_corrected'] == True).sum()
if n_corrected == 0:
    # Try string 'TRUE'
    n_corrected = (df['is_corrected'].astype(str).str.upper() == 'TRUE').sum()

corr_mask = df['is_corrected'].astype(str).str.upper() == 'TRUE'
dev_stats = df[corr_mask]['deviation_km']

results['cities_corrected']    = int(n_corrected)
results['correction_rate_pct'] = round(n_corrected / len(df) * 100, 1)
results['deviation_km_min']    = round(float(dev_stats.min()), 2) if len(dev_stats) > 0 else None
results['deviation_km_max']    = round(float(dev_stats.max()), 2) if len(dev_stats) > 0 else None
results['deviation_km_mean']   = round(float(dev_stats.mean()), 1) if len(dev_stats) > 0 else None

print(f"   Cities corrected:    {n_corrected} ({n_corrected/len(df)*100:.1f}%)")
print(f"   Deviation min:       {dev_stats.min():.2f} km")
print(f"   Deviation max:       {dev_stats.max():.2f} km")
print(f"   Deviation mean:      {dev_stats.mean():.1f} km")

risk_counts = df['risk_category'].value_counts()
print(f"\n   Risk category distribution:")
for cat, count in risk_counts.items():
    print(f"   {cat:25} {count:3d} ({count/len(df)*100:.1f}%)")
results['risk_category_counts'] = risk_counts.to_dict()

# ── 7. HIGHWAY STATS ──────────────────────────────────────────
print("\n7. HIGHWAY DISTANCE STATS")

hw_dist = df['highway_distance_km']
within_1km = (hw_dist <= 1).sum()
within_5km = (hw_dist <= 5).sum()

results['highway_within_1km'] = int(within_1km)
results['highway_within_5km'] = int(within_5km)

print(f"   Within 1 km: {within_1km} ({within_1km/len(df)*100:.1f}%)")
print(f"   Within 5 km: {within_5km} ({within_5km/len(df)*100:.1f}%)")
print(f"   Mean distance: {hw_dist.mean():.2f} km")
print(f"   Max distance:  {hw_dist.max():.2f} km ({df.loc[hw_dist.idxmax(),'city_name']})")

hw_types = df['nearest_highway_type'].value_counts()
print(f"\n   Highway type distribution:")
for t, c in hw_types.items():
    print(f"   {t:15} {c:3d} ({c/len(df)*100:.1f}%)")
results['highway_type_counts'] = hw_types.to_dict()

# ── 8. ADDITIONAL DATA COVERAGE ───────────────────────────────
print("\n8. ADDITIONAL DATA COVERAGE SUMMARY")

coverage = {
    'airport_pax_fy2526'  : ('Airport passenger data (FY26)',  df['airport_pax_fy2526'].gt(0).sum()  if 'airport_pax_fy2526' in df.columns else 0),
    'mf_aum_pct_q4fy26'   : ('AMFI MF AUM (Q4 FY26)',          df['mf_aum_pct_q4fy26'].notna().sum() if 'mf_aum_pct_q4fy26' in df.columns else 0),
    'aqi_pm25_2023'        : ('CPCB AQI PM2.5 (2023)',          df['aqi_pm25_2023'].notna().sum()     if 'aqi_pm25_2023' in df.columns else 0),
    'ss_rank'              : ('Swachh Survekshan rank',          df['ss_rank'].notna().sum()           if 'ss_rank' in df.columns else 0),
    'is_smart_city'        : ('Smart Cities Mission',            df['is_smart_city'].sum()             if 'is_smart_city' in df.columns else 0),
    'udyam_combined_total' : ('Udyam MSME (district proxy)',     df['udyam_combined_total'].gt(0).sum() if 'udyam_combined_total' in df.columns else 0),
}

for key, (label, count) in coverage.items():
    pct = count / len(df) * 100
    print(f"   {label:35} {count:3d}/233 ({pct:.0f}%)")

results['data_coverage'] = {label: int(count) for key, (label, count) in coverage.items()}

# ── 9. SUMMARY ────────────────────────────────────────────────
print("\n" + "=" * 60)
if len(issues) == 0:
    print("RESULT: ALL CHECKS PASSED -- dataset is clean")
else:
    print(f"RESULT: {len(issues)} ISSUE(S) FOUND:")
    for i, issue in enumerate(issues, 1):
        print(f"  {i}. {issue}")

results['issues_found'] = issues
results['validation_passed'] = len(issues) == 0
results['run_date'] = str(date.today())

# Save JSON
with open(OUT_JSON, 'w') as f:
    json.dump(results, f, indent=2)

print(f"\nValidation report saved: {OUT_JSON}")
print("=" * 60)
