"""
Toll Data Processing Pipeline
NIPFP 233-Cities Project

What this script does:
  1. Reads all 36 IHMCL monthly CSVs (Jan 2023 - Dec 2025)
  2. Stacks them into one long-format traffic table
  3. Layer 1: Fuzzy-matches plaza names to IDFC coordinates file
  4. Layer 2: Nominatim geocoding for plazas still unmatched
  5. Layer 3: Flags any that fail geocoding
  6. Outputs: toll_plazas_raw_coords.csv (one row per plaza, with lat/lon)
             toll_plazas_monthly.csv   (long format: plaza x month x traffic)

Folder structure expected:
  C:\highway_project\
      toll_plaza_coordinates.xlsx        <- IDFC file
      ihmcl_files\
          Jan 2023.csv
          Feb 2023.csv
          ...
          Dec 2025.csv

Run: python process_toll_data.py
"""

import os
import re
import time
import pandas as pd
import requests
from rapidfuzz import process, fuzz

# ── CONFIG ────────────────────────────────────────────────────────────────────

BASE_DIR        = r"C:\highway_project"
IHMCL_DIR       = os.path.join(BASE_DIR, "ihmcl_files")
IDFC_FILE       = os.path.join(BASE_DIR, "toll_plaza_coordinates.xlsx")
OUT_COORDS      = os.path.join(BASE_DIR, "toll_plazas_raw_coords.csv")
OUT_MONTHLY     = os.path.join(BASE_DIR, "toll_plazas_monthly.csv")
MATCH_LOG       = os.path.join(BASE_DIR, "toll_match_log.csv")

FUZZY_THRESHOLD = 80          # minimum score for Layer 1 match
GEOCODE_DELAY   = 1.1         # seconds between Nominatim requests (their rate limit is 1/sec)

# ── STEP 1: LOAD IDFC COORDINATES ─────────────────────────────────────────────

print("=" * 60)
print("STEP 1: Loading IDFC coordinates file")
print("=" * 60)

idfc_df = pd.read_excel(IDFC_FILE, engine="openpyxl")
idfc_df.columns = ['plaza_name', 'address', 'state', 'city',
                   'pincode', 'latitude', 'longitude'] + \
                  [f'_extra{i}' for i in range(len(idfc_df.columns) - 7)]
idfc_df = idfc_df[['plaza_name', 'state', 'city', 'latitude', 'longitude']].copy()
idfc_df['state'] = idfc_df['state'].str.strip().str.upper()
idfc_df['city']  = idfc_df['city'].fillna('').str.strip()
idfc_df['_key']  = idfc_df['plaza_name'].str.strip().str.lower()
idfc_df = idfc_df.dropna(subset=['latitude', 'longitude'])

print(f"  Loaded {len(idfc_df)} plazas from IDFC file")


# ── STEP 2: STACK ALL 36 IHMCL MONTHLY FILES ──────────────────────────────────

print("\n" + "=" * 60)
print("STEP 2: Loading IHMCL monthly files")
print("=" * 60)

MONTHS = ['Jan','Feb','Mar','Apr','May','Jun',
          'Jul','Aug','Sep','Oct','Nov','Dec']
YEARS  = [2023, 2024, 2025]

# Some September files may be named 'Sept' instead of 'Sep'
MONTH_ALIASES = {'Sep': 'Sept'}

def parse_indian_number(val):
    """Convert '3,43,691' or '43.0' or '-' or NaN to integer."""
    if pd.isna(val):
        return 0
    s = str(val).strip()
    if s in ('', '-', '--', 'N/A', 'NA', 'n/a'):
        return 0
    cleaned = re.sub(r',', '', s)
    try:
        return int(float(cleaned))
    except ValueError:
        return 0

all_monthly = []
missing_files = []

for year in YEARS:
    for month in MONTHS:
        fname = f"{month} {year}.csv"
        fpath = os.path.join(IHMCL_DIR, fname)

        # Try alias if primary name not found (e.g. 'Sept' instead of 'Sep')
        if not os.path.exists(fpath) and month in MONTH_ALIASES:
            alt_name = f"{MONTH_ALIASES[month]} {year}.csv"
            alt_path = os.path.join(IHMCL_DIR, alt_name)
            if os.path.exists(alt_path):
                fname, fpath = alt_name, alt_path

        if not os.path.exists(fpath):
            missing_files.append(fname)
            continue

        df = pd.read_csv(fpath)

        # Parse all count/amount columns
        for col in ['CAR_JEEP_CNT','LCV_CNT','BUS_TRUCK_CNT',
                    '3_AXLE_CNT','4_6_AXLE_CNT','OSV_CNT','TOTAL_CNT',
                    'CAR_JEEP_AMT','LCV_AMT','BUS_TRUCK_AMT',
                    '3_AXLE_AMT','4_6_AXLE_AMT','OSV_AMT','TOTAL_AMT']:
            if col in df.columns:
                df[col] = df[col].apply(parse_indian_number)

        df['year']  = year
        df['month'] = month
        df['year_month'] = f"{year}-{MONTHS.index(month)+1:02d}"

        all_monthly.append(df)
        print(f"  Loaded: {fname}  ({len(df)} plazas)")

if missing_files:
    print(f"\n  WARNING: {len(missing_files)} files not found:")
    for f in missing_files:
        print(f"    - {f}")

monthly_df = pd.concat(all_monthly, ignore_index=True)
monthly_df['PLAZA_NAME'] = monthly_df['PLAZA_NAME'].str.strip()
print(f"\n  Total rows stacked: {len(monthly_df)}")
print(f"  Unique plazas across all months: {monthly_df['PLAZA_NAME'].nunique()}")


# ── STEP 3: GET UNIQUE PLAZA LIST WITH RO/PIU INFO ────────────────────────────

print("\n" + "=" * 60)
print("STEP 3: Building unique plaza list for coordinate matching")
print("=" * 60)

# Take the most recent occurrence of each plaza to get PIU/RO
plaza_meta = (monthly_df.sort_values('year_month', ascending=False)
              .drop_duplicates(subset='PLAZA_NAME')[['PLAZA_NAME','PIU','RO']]
              .reset_index(drop=True))
print(f"  Unique plazas to match: {len(plaza_meta)}")


# ── STEP 4: LAYER 1 — FUZZY MATCH TO IDFC ─────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 4: Layer 1 — Fuzzy matching to IDFC coordinates")
print("=" * 60)

idfc_keys = idfc_df['_key'].tolist()
match_results = []

for _, row in plaza_meta.iterrows():
    ihmcl_name = row['PLAZA_NAME']
    piu        = str(row['PIU']).strip().lower()

    best_match, score, idx = process.extractOne(
        ihmcl_name.lower(), idfc_keys, scorer=fuzz.token_sort_ratio
    )
    score = int(score)
    idfc_row = idfc_df.iloc[idx]
    idfc_city = str(idfc_row['city']).strip().lower() if pd.notna(idfc_row['city']) else ''

    # Accept if score >= threshold
    # Also accept 70-79 if PIU city name appears in the IDFC city (location confirmation)
    city_confirmed = (piu in idfc_city or idfc_city in piu) and piu != ''
    accepted = (score >= FUZZY_THRESHOLD) or (score >= 70 and city_confirmed)

    match_results.append({
        'plaza_name'   : ihmcl_name,
        'piu'          : row['PIU'],
        'ro'           : row['RO'],
        'layer1_match' : idfc_row['plaza_name'] if accepted else None,
        'match_score'  : score,
        'latitude'     : idfc_row['latitude']  if accepted else None,
        'longitude'    : idfc_row['longitude'] if accepted else None,
        'coord_source' : 'IDFC'                if accepted else None,
        'matched'      : accepted,
    })

match_df = pd.DataFrame(match_results)
l1_matched   = match_df[match_df['matched']]
l1_unmatched = match_df[~match_df['matched']]

print(f"  Layer 1 matched:   {len(l1_matched):>4} plazas")
print(f"  Still unmatched:   {len(l1_unmatched):>4} plazas  (go to Layer 2)")


# ── STEP 5: LAYER 2 — NOMINATIM GEOCODING ─────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 5: Layer 2 — Nominatim geocoding for unmatched plazas")
print(f"        ({len(l1_unmatched)} plazas, ~{len(l1_unmatched)*1.1/60:.0f} min at 1 req/sec)")
print("=" * 60)

NOMINATIM_UA = "nipfp_233cities_toll_research"

def geocode_plaza(plaza_name, piu, ro, retries=2):
    """
    Try three query variants against Nominatim.
    Returns (lat, lon, query_used) or (None, None, None).
    """
    clean_name = re.sub(r'\s+(toll plaza|fee plaza|toll|plaza)\s*$', '',
                        plaza_name, flags=re.IGNORECASE).strip()

    queries = [
        f"{clean_name}, {piu}, India",
        f"{clean_name}, {ro}, India",
        f"{clean_name}, India",
    ]

    headers = {'User-Agent': NOMINATIM_UA}
    for q in queries:
        for attempt in range(retries):
            try:
                r = requests.get(
                    "https://nominatim.openstreetmap.org/search",
                    params={'q': q, 'format': 'json', 'limit': 1},
                    headers=headers,
                    timeout=10
                )
                if r.status_code == 200:
                    data = r.json()
                    if data:
                        return float(data[0]['lat']), float(data[0]['lon']), q
                elif r.status_code == 429:
                    print(f"    Rate limited, waiting 5s...")
                    time.sleep(5)
                    continue
            except Exception as e:
                print(f"    Error on '{q}': {e}")
            time.sleep(GEOCODE_DELAY)
        time.sleep(GEOCODE_DELAY)

    return None, None, None

geocoded_rows = []
failed_rows   = []

for i, (_, row) in enumerate(l1_unmatched.iterrows()):
    plaza = row['plaza_name']
    piu   = str(row['piu'])
    ro    = str(row['ro'])

    if (i + 1) % 25 == 0:
        print(f"  Progress: {i+1}/{len(l1_unmatched)}")

    lat, lon, query_used = geocode_plaza(plaza, piu, ro)
    time.sleep(GEOCODE_DELAY)

    if lat is not None:
        geocoded_rows.append({
            'plaza_name'   : plaza,
            'piu'          : piu,
            'ro'           : ro,
            'layer1_match' : None,
            'match_score'  : 0,
            'latitude'     : lat,
            'longitude'    : lon,
            'coord_source' : f'Nominatim: {query_used}',
            'matched'      : True,
        })
    else:
        failed_rows.append({
            'plaza_name'   : plaza,
            'piu'          : piu,
            'ro'           : ro,
            'layer1_match' : None,
            'match_score'  : 0,
            'latitude'     : None,
            'longitude'    : None,
            'coord_source' : 'FAILED',
            'matched'      : False,
        })

l2_matched = pd.DataFrame(geocoded_rows) if geocoded_rows else pd.DataFrame()
l2_failed  = pd.DataFrame(failed_rows)   if failed_rows   else pd.DataFrame()

print(f"\n  Layer 2 geocoded:  {len(l2_matched):>4} plazas")
print(f"  Layer 3 (failed):  {len(l2_failed):>4} plazas  (flagged, will be dropped)")


# ── STEP 6: COMBINE ALL LAYERS ────────────────────────────────────────────────

print("\n" + "=" * 60)
print("STEP 6: Combining all layers")
print("=" * 60)

all_parts = [l1_matched]
if len(l2_matched) > 0:
    all_parts.append(l2_matched)
if len(l2_failed) > 0:
    all_parts.append(l2_failed)

coords_df = pd.concat(all_parts, ignore_index=True)

# Save full match log for audit
coords_df.to_csv(MATCH_LOG, index=False)
print(f"  Match log saved: {MATCH_LOG}")

# Final coords: only plazas with coordinates
coords_final = coords_df[coords_df['matched']].copy()
coords_final = coords_final[['plaza_name','piu','ro','latitude','longitude','coord_source','match_score']]
coords_final.to_csv(OUT_COORDS, index=False)

print(f"\n  Summary:")
print(f"    Total unique plazas:           {len(plaza_meta)}")
print(f"    Layer 1 (IDFC fuzzy match):    {len(l1_matched)}")
print(f"    Layer 2 (Nominatim geocoded):  {len(l2_matched)}")
print(f"    Layer 3 (no coords, dropped):  {len(l2_failed)}")
print(f"    Final with coordinates:        {len(coords_final)}")
print(f"\n  Coords file saved: {OUT_COORDS}")


# ── STEP 7: JOIN COORDINATES ONTO MONTHLY DATA ────────────────────────────────

print("\n" + "=" * 60)
print("STEP 7: Joining coordinates onto monthly traffic data")
print("=" * 60)

monthly_final = monthly_df.merge(
    coords_final[['plaza_name','latitude','longitude','coord_source']],
    left_on='PLAZA_NAME',
    right_on='plaza_name',
    how='left'
)

monthly_final = monthly_final.rename(columns={
    'PLAZA_NAME'    : 'plaza_name',
    'PIU'           : 'piu',
    'RO'            : 'ro',
    'CAR_JEEP_CNT'  : 'car_jeep_cnt',
    'LCV_CNT'       : 'lcv_cnt',
    'BUS_TRUCK_CNT' : 'bus_truck_cnt',
    '3_AXLE_CNT'    : '3_axle_cnt',
    '4_6_AXLE_CNT'  : '4_6_axle_cnt',
    'OSV_CNT'       : 'osv_cnt',
    'TOTAL_CNT'     : 'total_cnt',
    'CAR_JEEP_AMT'  : 'car_jeep_amt',
    'LCV_AMT'       : 'lcv_amt',
    'BUS_TRUCK_AMT' : 'bus_truck_amt',
    '3_AXLE_AMT'    : '3_axle_amt',
    '4_6_AXLE_AMT'  : '4_6_axle_amt',
    'OSV_AMT'       : 'osv_amt',
    'TOTAL_AMT'     : 'total_amt',
})

keep_cols = [
    'plaza_name','piu','ro','latitude','longitude','coord_source',
    'year','month','year_month',
    'total_cnt','total_amt',
    'car_jeep_cnt','lcv_cnt','bus_truck_cnt',
    '3_axle_cnt','4_6_axle_cnt','osv_cnt',
    'car_jeep_amt','lcv_amt','bus_truck_amt',
    '3_axle_amt','4_6_axle_amt','osv_amt',
]
monthly_final = monthly_final[[c for c in keep_cols if c in monthly_final.columns]]

no_coords = monthly_final['latitude'].isna().sum()
print(f"  Monthly rows with coordinates:    {monthly_final['latitude'].notna().sum()}")
print(f"  Monthly rows WITHOUT coordinates: {no_coords}  (Layer 3 plazas)")

monthly_final.to_csv(OUT_MONTHLY, index=False)
print(f"\n  Monthly file saved: {OUT_MONTHLY}")


# ── DONE ──────────────────────────────────────────────────────────────────────

print("\n" + "=" * 60)
print("DONE. Files written to C:\\highway_project\\:")
print(f"  toll_plazas_raw_coords.csv   <- plaza-level, one row per plaza")
print(f"  toll_plazas_monthly.csv      <- monthly traffic, ready for Part 2")
print(f"  toll_match_log.csv           <- full audit log with match scores")
print("=" * 60)
print("\nNext: run process_part2_match_cities.py")