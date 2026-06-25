"""
Part 2: Match Toll Plazas to 233 Cities
NIPFP 233-Cities Project

For each toll plaza (with coordinates):
  - Calculate distance to all 233 city centres
  - Assign to nearest city if distance <= 30km
  - Flag as unassigned if distance > 30km

Inputs (in C:\highway_project\):
  toll_plazas_raw_coords.csv   <- from Part 1
  toll_plazas_monthly.csv      <- from Part 1
  cities_updated_v2.csv        <- your 233 cities file

Outputs (in C:\highway_project\):
  toll_plazas_raw_matched.csv  <- every plaza with assigned city (audit file)
  toll_data_by_city.csv        <- aggregated to 233 cities (final output)

Run:
  cd C:\highway_project
  py process_part2_match_cities.py
"""

import os
import pandas as pd
import numpy as np
from math import radians, sin, cos, sqrt, atan2

# ── CONFIG ────────────────────────────────────────────────────────────────────

BASE_DIR      = r"C:\highway_project"
COORDS_FILE   = os.path.join(BASE_DIR, "toll_plazas_raw_coords.csv")
MONTHLY_FILE  = os.path.join(BASE_DIR, "toll_plazas_monthly.csv")
CITIES_FILE   = os.path.join(BASE_DIR, "cities_updated_v2.csv")
OUT_MATCHED   = os.path.join(BASE_DIR, "toll_plazas_raw_matched.csv")
OUT_BY_CITY   = os.path.join(BASE_DIR, "toll_data_by_city.csv")

RADIUS_KM     = 30   # assignment threshold

# ── HAVERSINE DISTANCE ────────────────────────────────────────────────────────

def haversine(lat1, lon1, lat2, lon2):
    """Distance in km between two lat/lon points."""
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    return R * 2 * atan2(sqrt(a), sqrt(1 - a))

def haversine_vectorized(lat1, lon1, lat2_arr, lon2_arr):
    """Vectorized haversine: one point vs array of points."""
    R = 6371.0
    lat1, lon1 = radians(lat1), radians(lon1)
    lat2 = np.radians(lat2_arr)
    lon2 = np.radians(lon2_arr)
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    return R * 2 * np.arctan2(np.sqrt(a), np.sqrt(1 - a))

# ── STEP 1: LOAD FILES ────────────────────────────────────────────────────────

print("=" * 60)
print("STEP 1: Loading input files")
print("=" * 60)

# Load plaza coordinates
coords_df = pd.read_csv(COORDS_FILE)
coords_df = coords_df.dropna(subset=['latitude', 'longitude'])
coords_df['latitude']  = pd.to_numeric(coords_df['latitude'],  errors='coerce')
coords_df['longitude'] = pd.to_numeric(coords_df['longitude'], errors='coerce')
coords_df = coords_df.dropna(subset=['latitude', 'longitude'])

# Validate India bounds
valid_mask = (
    (coords_df['latitude']  >= 6.0) & (coords_df['latitude']  <= 37.5) &
    (coords_df['longitude'] >= 68.0) & (coords_df['longitude'] <= 97.5)
)
coords_df = coords_df[valid_mask].reset_index(drop=True)
print(f"  Toll plazas with valid coords: {len(coords_df)}")

# Load cities
cities_df = pd.read_csv(CITIES_FILE)

# Auto-detect lat/lon column names (flexible)
lat_col = next((c for c in cities_df.columns
                if c.lower() in ['latitude','lat','city_lat']), None)
lon_col = next((c for c in cities_df.columns
                if c.lower() in ['longitude','lon','long','city_lon','city_long']), None)
name_col = next((c for c in cities_df.columns
                 if c.lower() in ['city','city_name','name','town']), None)
state_col = next((c for c in cities_df.columns
                  if c.lower() in ['state','state_name']), None)

print(f"  Cities file columns detected:")
print(f"    city name  -> '{name_col}'")
print(f"    state      -> '{state_col}'")
print(f"    latitude   -> '{lat_col}'")
print(f"    longitude  -> '{lon_col}'")

cities_df = cities_df.dropna(subset=[lat_col, lon_col])
cities_df[lat_col]  = pd.to_numeric(cities_df[lat_col],  errors='coerce')
cities_df[lon_col]  = pd.to_numeric(cities_df[lon_col],  errors='coerce')
cities_df = cities_df.dropna(subset=[lat_col, lon_col]).reset_index(drop=True)
print(f"  Cities with valid coords:      {len(cities_df)}")

# Preload city arrays for vectorized distance calc
city_lats  = cities_df[lat_col].values
city_lons  = cities_df[lon_col].values
city_names = cities_df[name_col].values
city_states = cities_df[state_col].values if state_col else [''] * len(cities_df)

# ── STEP 2: MATCH EACH PLAZA TO NEAREST CITY ─────────────────────────────────

print("\n" + "=" * 60)
print("STEP 2: Matching plazas to nearest city (<=30km)")
print("=" * 60)

match_results = []

for _, plaza in coords_df.iterrows():
    plat = plaza['latitude']
    plon = plaza['longitude']

    # Vectorized distance to all 233 cities
    distances = haversine_vectorized(plat, plon, city_lats, city_lons)
    nearest_idx  = int(np.argmin(distances))
    nearest_dist = distances[nearest_idx]

    if nearest_dist <= RADIUS_KM:
        match_results.append({
            'plaza_name'       : plaza['plaza_name'],
            'piu'              : plaza.get('piu', ''),
            'ro'               : plaza.get('ro', ''),
            'plaza_lat'        : plat,
            'plaza_lon'        : plon,
            'coord_source'     : plaza.get('coord_source', ''),
            'assigned_city'    : city_names[nearest_idx],
            'assigned_state'   : city_states[nearest_idx],
            'distance_km'      : round(nearest_dist, 2),
            'within_30km'      : True,
        })
    else:
        match_results.append({
            'plaza_name'       : plaza['plaza_name'],
            'piu'              : plaza.get('piu', ''),
            'ro'               : plaza.get('ro', ''),
            'plaza_lat'        : plat,
            'plaza_lon'        : plon,
            'coord_source'     : plaza.get('coord_source', ''),
            'assigned_city'    : None,
            'assigned_state'   : None,
            'distance_km'      : round(nearest_dist, 2),
            'within_30km'      : False,
        })

matched_df  = pd.DataFrame(match_results)
assigned    = matched_df[matched_df['within_30km']]
unassigned  = matched_df[~matched_df['within_30km']]

print(f"  Plazas assigned to a city:     {len(assigned)}")
print(f"  Plazas outside 30km radius:    {len(unassigned)}")
print(f"  Assignment rate:               {len(assigned)/len(matched_df)*100:.1f}%")

# Save audit file
matched_df.to_csv(OUT_MATCHED, index=False)
print(f"\n  Audit file saved: {OUT_MATCHED}")

# ── STEP 3: LOAD MONTHLY TRAFFIC AND JOIN ────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 3: Joining monthly traffic data")
print("=" * 60)

monthly_df = pd.read_csv(MONTHLY_FILE)

# Handle duplicate plaza_name column if present
if monthly_df.columns.tolist().count('plaza_name') > 1:
    monthly_df = monthly_df.loc[:, ~monthly_df.columns.duplicated()]

monthly_df['plaza_name'] = monthly_df['plaza_name'].str.strip()

# Join city assignment onto monthly data
city_map = assigned[['plaza_name','assigned_city','assigned_state','distance_km']].copy()
monthly_joined = monthly_df.merge(city_map, on='plaza_name', how='inner')

print(f"  Monthly rows before join:  {len(monthly_df)}")
print(f"  Monthly rows after join:   {len(monthly_joined)}")
print(f"  Unique plazas in joined:   {monthly_joined['plaza_name'].nunique()}")

# ── STEP 4: AGGREGATE TO CITY LEVEL ──────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 4: Aggregating to city level")
print("=" * 60)

# --- 2024 monthly average ---
df_2024 = monthly_joined[monthly_joined['year'] == 2024]
agg_2024 = (df_2024.groupby(['assigned_city','assigned_state','year_month'])
            .agg(total_cnt=('total_cnt','sum'),
                 total_amt=('total_amt','sum'))
            .reset_index())

city_2024 = (agg_2024.groupby(['assigned_city','assigned_state'])
             .agg(
                 total_vehicle_count_2024_monthly_avg=('total_cnt','mean'),
                 total_revenue_2024_monthly_avg=('total_amt','mean'),
                 months_2024=('year_month','count')
             )
             .reset_index())
city_2024['total_vehicle_count_2024_monthly_avg'] = city_2024['total_vehicle_count_2024_monthly_avg'].round(0).astype(int)
city_2024['total_revenue_2024_monthly_avg']        = city_2024['total_revenue_2024_monthly_avg'].round(0).astype(int)

# --- 2023 monthly average ---
df_2023 = monthly_joined[monthly_joined['year'] == 2023]
agg_2023 = (df_2023.groupby(['assigned_city','assigned_state','year_month'])
            .agg(total_cnt=('total_cnt','sum'))
            .reset_index())

city_2023 = (agg_2023.groupby(['assigned_city','assigned_state'])
             .agg(total_vehicle_count_2023_monthly_avg=('total_cnt','mean'))
             .reset_index())
city_2023['total_vehicle_count_2023_monthly_avg'] = city_2023['total_vehicle_count_2023_monthly_avg'].round(0).astype(int)

# --- Plaza count per city ---
plaza_counts = (assigned.groupby('assigned_city')
                .size()
                .reset_index(name='toll_plazas_assigned'))

# --- Merge all ---
city_final = city_2024.merge(city_2023, on=['assigned_city','assigned_state'], how='left')
city_final = city_final.merge(plaza_counts, on='assigned_city', how='left')

# --- YoY growth ---
city_final['yoy_growth_pct_2023_2024'] = (
    (city_final['total_vehicle_count_2024_monthly_avg'] -
     city_final['total_vehicle_count_2023_monthly_avg']) /
    city_final['total_vehicle_count_2023_monthly_avg'] * 100
).round(2)

# --- Merge city lat/lon ---
city_coords = cities_df[[name_col, state_col, lat_col, lon_col]].rename(columns={
    name_col : 'assigned_city',
    state_col: 'city_state',
    lat_col  : 'city_latitude',
    lon_col  : 'city_longitude',
})
city_final = city_final.merge(city_coords, on='assigned_city', how='left')

# --- Final column order ---
final_cols = [
    'assigned_city', 'assigned_state', 'city_latitude', 'city_longitude',
    'toll_plazas_assigned',
    'total_vehicle_count_2024_monthly_avg',
    'total_revenue_2024_monthly_avg',
    'total_vehicle_count_2023_monthly_avg',
    'yoy_growth_pct_2023_2024',
    'months_2024',
]
city_final = city_final[[c for c in final_cols if c in city_final.columns]]
city_final = city_final.sort_values('total_vehicle_count_2024_monthly_avg',
                                     ascending=False).reset_index(drop=True)

city_final.to_csv(OUT_BY_CITY, index=False)
print(f"  Cities with toll data:  {len(city_final)}")
print(f"  Cities without any assigned plaza: {233 - len(city_final)}")
print(f"\n  City-level file saved: {OUT_BY_CITY}")

# ── SUMMARY ───────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("SUMMARY")
print("=" * 60)
print(f"  Total plazas with coordinates:    {len(coords_df)}")
print(f"  Plazas assigned to a city:        {len(assigned)}")
print(f"  Plazas outside 30km (dropped):    {len(unassigned)}")
print(f"  Cities with >=1 plaza assigned:   {len(city_final)}")
print(f"  Cities with 0 plazas (no data):   {233 - len(city_final)}")
print()
print("  Top 10 cities by 2024 monthly avg vehicle count:")
print(city_final[['assigned_city','toll_plazas_assigned',
                   'total_vehicle_count_2024_monthly_avg']].head(10).to_string(index=False))
print("=" * 60)
print("\nFiles written:")
print(f"  {OUT_MATCHED}   <- plaza-level audit")
print(f"  {OUT_BY_CITY}    <- city-level final output")