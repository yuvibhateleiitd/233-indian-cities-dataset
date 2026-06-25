"""
Merge CPCB AQI data into cities_updated_v2.csv
Source: CPCB Annual Average Ambient Air Quality 2023

Adds 4 columns:
  aqi_so2_2023    - SO2 annual average (microgram/m3)
  aqi_no2_2023    - NO2 annual average (microgram/m3)
  aqi_pm10_2023   - PM10 annual average (microgram/m3)
  aqi_pm25_2023   - PM2.5 annual average (microgram/m3)

Run:
  cd C:\highway_project
  py merge_aqi_data.py
"""

import pandas as pd
import numpy as np
from rapidfuzz import process, fuzz

BASE_DIR    = r"C:\highway_project"
AQI_FILE    = f"{BASE_DIR}\\Location_data_2023.xlsx"
CITIES_FILE = f"{BASE_DIR}\\cities_updated_v2.csv"
OUTPUT_FILE = f"{BASE_DIR}\\cities_updated_v2.csv"

# ── LOAD AND CLEAN CPCB DATA ──────────────────────────────────────────────────

df = pd.read_excel(AQI_FILE, header=None)
df.columns = ['state','city','so2_annual_avg','no2_annual_avg','pm10_annual_avg','pm25_annual_avg']
df = df.iloc[2:].reset_index(drop=True)
df = df[df['city'].notna() & (df['city'] != 'City / town')].copy()

for col in ['so2_annual_avg','no2_annual_avg','pm10_annual_avg','pm25_annual_avg']:
    df[col] = pd.to_numeric(
        df[col].astype(str).str.strip().replace({'-': np.nan, 'NM': np.nan}),
        errors='coerce'
    )

# Average across stations if a city has multiple
city_avg = df.groupby('city')[['so2_annual_avg','no2_annual_avg',
                                'pm10_annual_avg','pm25_annual_avg']].mean().round(1).reset_index()

print(f"CPCB cities loaded: {len(city_avg)}")

# ── FUZZY MATCH ───────────────────────────────────────────────────────────────

cities_df   = pd.read_csv(CITIES_FILE)
master_names = cities_df['city_name'].tolist()
master_lower = [x.lower() for x in master_names]

# Manual overrides for known mismatches
manual_map = {
    'Rajahmundry/ Rajamahendravaram' : 'Rajahmundry',
    'Mangalore'                       : 'Mangaluru',
    'Mysore'                          : 'Mysuru',
    'Srinagar (K)'                    : 'Srinagar',
    'Thiruvananthapuram'              : 'Thiruvananthapuram (Trivandrum)',
    'Vijayawada'                      : 'Vijayawada',
    'Tiruchirappalli'                 : 'Tiruchirappalli (Trichy)',
    'Kozhikode'                       : 'Kozhikode (Calicut)',
    'Hubli'                           : 'Hubballi-Dharwad',
    'Belgaum'                         : 'Belagavi (Belgaum)',
    'Aurangabad'                      : 'Aurangabad (Chhatrapati Sambhajinagar)',
    'Rourkela'                        : 'Rourkela',
    'Durgapur'                        : 'Durgapur',
    'Gorakhpur'                       : 'Gorakhpur',
    'Muzaffarpur'                     : 'Muzaffarpur',
    'Gurgaon'                         : 'Gurugram (Gurgaon)',
    'Tiruppur'                        : 'Tiruppur',
    'Allahabad'                       : 'Prayagraj (Allahabad)',
    'Prayagraj'                       : 'Prayagraj (Allahabad)',
    'Howrah'                          : 'Howrah',
    'Bilaspur'                        : 'Bilaspur',
    'Bikaner'                         : 'Bikaner',
}

matched_data = {}  # city_name -> {so2, no2, pm10, pm25}

for _, row in city_avg.iterrows():
    cpcb_city = str(row['city']).strip()

    # Check manual map first
    if cpcb_city in manual_map:
        target = manual_map[cpcb_city]
    else:
        match, score, idx = process.extractOne(
            cpcb_city.lower(), master_lower, scorer=fuzz.token_sort_ratio
        )
        if int(score) >= 85:
            target = master_names[idx]
        else:
            continue  # skip low confidence matches

    # Only add if target city is in master list
    if target in master_names or target in [x for x in master_names]:
        matched_data[target] = {
            'aqi_so2_2023' : row['so2_annual_avg'],
            'aqi_no2_2023' : row['no2_annual_avg'],
            'aqi_pm10_2023': row['pm10_annual_avg'],
            'aqi_pm25_2023': row['pm25_annual_avg'],
        }

print(f"Cities matched to master: {len(matched_data)}")

# ── MERGE INTO MASTER ─────────────────────────────────────────────────────────

aqi_df = pd.DataFrame(matched_data).T.reset_index()
aqi_df.columns = ['city_name','aqi_so2_2023','aqi_no2_2023','aqi_pm10_2023','aqi_pm25_2023']

cities_df = cities_df.merge(aqi_df, on='city_name', how='left')
cities_df.to_csv(OUTPUT_FILE, index=False)

# ── SUMMARY ───────────────────────────────────────────────────────────────────

with_aqi = cities_df['aqi_pm25_2023'].notna().sum()
print(f"\nCities WITH AQI data:    {with_aqi}")
print(f"Cities WITHOUT AQI data: {cities_df['aqi_pm25_2023'].isna().sum()}")
print(f"Total columns now:       {len(cities_df.columns)}")
print()
print("Top 10 most polluted cities (PM2.5):")
print(cities_df[cities_df['aqi_pm25_2023'].notna()]
      .nlargest(10, 'aqi_pm25_2023')
      [['city_name','state','aqi_pm25_2023','aqi_pm10_2023']]
      .to_string(index=False))
print()
print("Top 10 cleanest cities (PM2.5):")
print(cities_df[cities_df['aqi_pm25_2023'].notna()]
      .nsmallest(10, 'aqi_pm25_2023')
      [['city_name','state','aqi_pm25_2023','aqi_pm10_2023']]
      .to_string(index=False))
print(f"\nFile saved: {OUTPUT_FILE}")