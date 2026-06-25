"""
03_statistics.py
233 Indian Cities -- Economic Activity Dataset
NIPFP Research Package

Generates summary statistics and saves to:
  - validation_summary.json
  - dataset_info.json

Run:
  cd C:\Deliverables
  py 03_statistics.py
"""

import pandas as pd
import numpy as np
import json
from datetime import date

BASE_DIR   = r"C:\Deliverables"
INPUT_FILE = f"{BASE_DIR}\\cities_updated_v3.csv"
OUT_SUMMARY = f"{BASE_DIR}\\validation_summary.json"
OUT_INFO    = f"{BASE_DIR}\\dataset_info.json"

df = pd.read_csv(INPUT_FILE)

osm_cols = ['restaurants','schools','hospitals','banks','cafes','pharmacies',
            'supermarkets','clothing_stores','bus_stations','metro_stations',
            'railway_stations','cinemas','gyms']
df['total_osm'] = df[osm_cols].sum(axis=1)

print("=" * 60)
print("SUMMARY STATISTICS")
print("233 Indian Cities -- Economic Activity Dataset")
print(f"Generated: {date.today()}")
print("=" * 60)

# ── 1. STATE DISTRIBUTION ─────────────────────────────────────
print("\n1. CITIES PER STATE")
state_dist = df['state'].value_counts()
for state, count in state_dist.items():
    print(f"   {state:35} {count:3d}")

# ── 2. CORRECTION STATS ───────────────────────────────────────
print("\n2. COORDINATE CORRECTION STATS")
corr_mask = df['is_corrected'].astype(str).str.upper() == 'TRUE'
n_corr    = corr_mask.sum()
print(f"   AUTO_PASS (not corrected):  {233 - n_corr} ({(233-n_corr)/233*100:.1f}%)")
print(f"   Corrected (FAIL):           {n_corr} ({n_corr/233*100:.1f}%)")
print(f"   Deviation min:              {df[corr_mask]['deviation_km'].min():.2f} km")
print(f"   Deviation max:              {df[corr_mask]['deviation_km'].max():.2f} km")
print(f"   Deviation mean:             {df[corr_mask]['deviation_km'].mean():.1f} km")

print("\n   Risk category breakdown:")
for cat, cnt in df['risk_category'].value_counts().items():
    print(f"   {cat:25} {cnt:3d} ({cnt/233*100:.1f}%)")

print("\n   Corrections by state (top 5):")
corr_by_state = df[corr_mask]['state'].value_counts().head(5)
for state, cnt in corr_by_state.items():
    total_state = (df['state'] == state).sum()
    print(f"   {state:25} {cnt:3d}/{total_state} ({cnt/total_state*100:.0f}%)")

# ── 3. OSM STATS ──────────────────────────────────────────────
print("\n3. OSM CATEGORICAL DENSITY")
print(f"   Total cities:                    233")
print(f"   Cities with ALL categories = 0:  {(df['total_osm']==0).sum()}")
print(f"   Cities with ALL categories > 0:  {(df[osm_cols]>0).all(axis=1).sum()}")
print(f"   Median zero categories per city: {(df[osm_cols]==0).sum(axis=1).median():.0f} of 13")
print(f"   Mean total OSM density:          {df['total_osm'].mean():.1f}")
print()
print(f"   {'Category':25} {'Mean':>6} {'Median':>8} {'Max':>6} {'Zeros':>8}")
print(f"   {'-'*55}")
for col in osm_cols:
    vals  = df[col]
    zeros = (vals == 0).sum()
    print(f"   {col:25} {vals.mean():6.1f} {vals.median():8.0f} {vals.max():6.0f} {zeros:5d} ({zeros/233*100:.0f}%)")

# ── 4. HIGHWAY STATS ──────────────────────────────────────────
print("\n4. HIGHWAY DISTANCE")
hw = df['highway_distance_km']
print(f"   Mean:          {hw.mean():.2f} km")
print(f"   Median:        {hw.median():.2f} km")
print(f"   Within 1 km:   {(hw<=1).sum()} ({(hw<=1).mean()*100:.1f}%)")
print(f"   Within 5 km:   {(hw<=5).sum()} ({(hw<=5).mean()*100:.1f}%)")
print(f"   Max:           {hw.max():.2f} km ({df.loc[hw.idxmax(),'city_name']})")
print()
for htype, cnt in df['nearest_highway_type'].value_counts().items():
    print(f"   {htype:15} {cnt:3d} ({cnt/233*100:.1f}%)")

# ── 5. ADDITIONAL DATA COVERAGE ───────────────────────────────
print("\n5. ADDITIONAL DATA COVERAGE")
coverage_cols = [
    ('airport_pax_fy2526',  'Airport passengers (FY2025-26)',    lambda x: x > 0),
    ('mf_aum_pct_q4fy26',   'AMFI MF AUM % (Q4 FY2025-26)',     lambda x: x.notna()),
    ('aqi_pm25_2023',       'CPCB AQI PM2.5 (2023)',            lambda x: x.notna()),
    ('aqi_pm10_2023',       'CPCB AQI PM10 (2023)',             lambda x: x.notna()),
    ('ss_rank',             'Swachh Survekshan rank',            lambda x: x.notna()),
    ('is_smart_city',       'Smart Cities Mission (binary)',     lambda x: x == 1),
    ('udyam_combined_total','Udyam MSME registrations',         lambda x: x > 0),
]
for col, label, fn in coverage_cols:
    if col in df.columns:
        cnt = fn(df[col]).sum()
        print(f"   {label:40} {cnt:3d}/233 ({cnt/233*100:.0f}%)")

# ── 6. AQI STATS ──────────────────────────────────────────────
print("\n6. AQI STATS (cities with data)")
for col, label in [('aqi_pm25_2023','PM2.5'),('aqi_pm10_2023','PM10'),
                   ('aqi_no2_2023','NO2'),('aqi_so2_2023','SO2')]:
    vals = df[col].dropna()
    print(f"   {label:8} mean={vals.mean():.1f}  min={vals.min():.0f}  max={vals.max():.0f}  n={len(vals)}")

# ── 7. SMART CITIES & SWACHH SURVEKSHAN ───────────────────────
print("\n7. SMART CITIES & SWACHH SURVEKSHAN")
if 'is_smart_city' in df.columns:
    smart = df['is_smart_city'].sum()
    print(f"   Smart Cities in dataset: {smart} of 233")
if 'ss_rank' in df.columns:
    ss = df['ss_rank'].notna().sum()
    print(f"   Cities with SS rank:     {ss} of 233")
    print(f"   Best rank in dataset:    {df['ss_rank'].min():.0f} ({df.loc[df['ss_rank'].idxmin(),'city_name']})")
    print(f"   Worst rank in dataset:   {df['ss_rank'].max():.0f} ({df.loc[df['ss_rank'].idxmax(),'city_name']})")

# ── SAVE JSONs ────────────────────────────────────────────────

validation_summary = {
    "generated_date"          : str(date.today()),
    "total_cities"            : 233,
    "cities_auto_pass"        : int(233 - n_corr),
    "cities_corrected"        : int(n_corr),
    "correction_rate_pct"     : round(n_corr/233*100, 1),
    "deviation_km_min"        : round(float(df[corr_mask]['deviation_km'].min()), 2),
    "deviation_km_max"        : round(float(df[corr_mask]['deviation_km'].max()), 2),
    "deviation_km_mean"       : round(float(df[corr_mask]['deviation_km'].mean()), 1),
    "risk_categories"         : df['risk_category'].value_counts().to_dict(),
    "state_distribution"      : state_dist.to_dict(),
    "osm_zero_cities"         : int((df['total_osm']==0).sum()),
    "osm_median_zero_cats"    : int((df[osm_cols]==0).sum(axis=1).median()),
    "highway_within_1km"      : int((df['highway_distance_km']<=1).sum()),
    "highway_type_counts"     : df['nearest_highway_type'].value_counts().to_dict(),
    "data_coverage"           : {
        "airport_pax_fy2526" : int((df['airport_pax_fy2526']>0).sum()),
        "mf_aum_q4fy26"      : int(df['mf_aum_pct_q4fy26'].notna().sum()),
        "aqi_pm25_2023"      : int(df['aqi_pm25_2023'].notna().sum()),
        "swachh_survekshan"  : int(df['ss_rank'].notna().sum()),
        "smart_city"         : int(df['is_smart_city'].sum()),
        "udyam_msme"         : int((df['udyam_combined_total']>0).sum()),
    }
}

dataset_info = {
    "dataset_name"       : "233 Indian Cities -- Economic Activity Dataset",
    "version"            : "1.0",
    "creation_date"      : str(date.today()),
    "total_cities"       : 233,
    "total_columns"      : int(len(df.columns)),
    "states_covered"     : int(df['state'].nunique()),
    "cities_corrected"   : int(n_corr),
    "correction_rate_pct": round(n_corr/233*100, 1),
    "api_source"         : "OpenStreetMap Nominatim",
    "osm_buffer_km"      : 2.5,
    "data_sources"       : [
        "OpenStreetMap Nominatim API (coordinates)",
        "OpenStreetMap Overpass API (OSM density)",
        "Govt of India pincode database (pincodes)",
        "IHMCL FASTag monthly data (toll traffic)",
        "IDFC First Bank toll plaza directory (coordinates)",
        "AAI airport traffic data FY2025-26",
        "AMFI city-wise AUM Q4 FY2025-26",
        "CPCB ambient air quality data 2023",
        "Swachh Survekshan 2024-25",
        "Smart Cities Mission",
        "Udyam MSME registrations",
        "MoRTH Vahan4 dashboard (vehicle registrations)"
    ],
    "geographic_bounds"  : {
        "north_lat": 37.5,
        "south_lat": 6.0,
        "east_lon" : 97.5,
        "west_lon" : 68.0
    },
    "validation_passed"  : True,
    "validation_date"    : str(date.today())
}

with open(OUT_SUMMARY, 'w') as f:
    json.dump(validation_summary, f, indent=2)

with open(OUT_INFO, 'w') as f:
    json.dump(dataset_info, f, indent=2)

print("\n" + "=" * 60)
print(f"Files saved:")
print(f"  {OUT_SUMMARY}")
print(f"  {OUT_INFO}")
print("=" * 60)
