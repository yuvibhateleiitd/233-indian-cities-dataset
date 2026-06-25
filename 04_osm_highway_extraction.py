"""
04_osm_highway_extraction.py
233 Indian Cities -- Economic Activity Dataset
NIPFP Research Package

Extracts from OpenStreetMap for each city:
  1. Categorical density -- 13 amenity categories within 2.5 km buffer
  2. Nearest highway distance and type

Input:  cities_updated_v3.csv  (uses corrected lat/lon)
Output: updates cities_updated_v3.csv with OSM and highway columns

Dependencies:
  pip install osmnx geopandas shapely pandas

Notes:
  - OSM data reflects the state of the map at the time of extraction (May 2026)
  - Both nodes and ways are counted for each category
  - Gyms use leisure=fitness_centre tag (not amenity=gym) per Indian OSM convention
  - Railway stations split into railway_stations (IR) and metro_stations (urban metro)
  - 2.5 km buffer used as per project specification
  - For cities returning all-zero counts, re-run with 5 km buffer as a check

Run:
  cd C:\Deliverables
  py 04_osm_highway_extraction.py
"""

import pandas as pd
import osmnx as ox
import geopandas as gpd
from shapely.geometry import Point
import warnings
warnings.filterwarnings('ignore')

BASE_DIR    = r"C:\Deliverables"
CITIES_FILE = f"{BASE_DIR}\\cities_updated_v3.csv"
BUFFER_KM   = 2.5
BUFFER_M    = BUFFER_KM * 1000

# ── OSM CATEGORY DEFINITIONS ──────────────────────────────────────────────────
# Each entry: (column_name, osm_key, osm_value)
# For gyms: use leisure key instead of amenity

AMENITY_TAGS = [
    ('restaurants',    'amenity', 'restaurant'),
    ('schools',        'amenity', 'school'),
    ('hospitals',      'amenity', 'hospital'),
    ('banks',          'amenity', 'bank'),
    ('cafes',          'amenity', 'cafe'),
    ('pharmacies',     'amenity', 'pharmacy'),
    ('bus_stations',   'amenity', 'bus_station'),
    ('cinemas',        'amenity', 'cinema'),
]

SHOP_TAGS = [
    ('supermarkets',   'shop', 'supermarket'),
    ('clothing_stores','shop', 'clothes'),
]

LEISURE_TAGS = [
    ('gyms',           'leisure', 'fitness_centre'),
]

# Railway handled separately due to split into metro vs IR
RAILWAY_TAGS = [
    ('railway_stations', 'railway', 'station'),  # will be split in processing
]


def count_osm_features(lat, lon, key, value, buffer_m=BUFFER_M):
    """
    Count OSM features of a given key=value within buffer_m metres of (lat, lon).
    Counts both nodes and ways (centroids of ways are used for ways).
    Returns integer count.
    """
    try:
        tags = {key: value}
        gdf = ox.features_from_point((lat, lon), tags=tags, dist=buffer_m)
        return len(gdf)
    except Exception:
        return 0


def count_railway_split(lat, lon, buffer_m=BUFFER_M):
    """
    Split railway=station into:
      - metro_stations: tagged with network containing 'metro' or station=subway
      - railway_stations: everything else (Indian Railways)
    Returns (metro_count, railway_count)
    """
    try:
        tags = {'railway': 'station'}
        gdf = ox.features_from_point((lat, lon), tags=tags, dist=buffer_m)
        if len(gdf) == 0:
            return 0, 0

        # Identify metro stations
        metro_mask = (
            gdf.get('station', pd.Series(dtype=str)).str.lower().str.contains('subway|metro', na=False) |
            gdf.get('network', pd.Series(dtype=str)).str.lower().str.contains('metro', na=False)
        )
        metro   = int(metro_mask.sum())
        railway = len(gdf) - metro
        return metro, railway
    except Exception:
        return 0, 0


def get_nearest_highway(lat, lon, search_dist=10000):
    """
    Find nearest highway to (lat, lon) within search_dist metres.
    Returns (distance_km, highway_type) or (None, None).
    Highway types considered: motorway, trunk, primary, secondary.
    """
    try:
        point = Point(lon, lat)
        tags  = {'highway': ['motorway', 'trunk', 'primary', 'secondary']}
        gdf   = ox.features_from_point((lat, lon), tags=tags, dist=search_dist)

        if len(gdf) == 0:
            return None, None

        # Project to metric CRS for accurate distance calculation
        gdf_proj   = gdf.to_crs(epsg=3857)
        point_proj = gpd.GeoSeries([point], crs='EPSG:4326').to_crs(epsg=3857).iloc[0]

        gdf_proj['dist_m'] = gdf_proj.geometry.distance(point_proj)
        nearest = gdf_proj.loc[gdf_proj['dist_m'].idxmin()]

        dist_km  = round(nearest['dist_m'] / 1000, 3)
        hw_type  = nearest.get('highway', 'unknown')
        if isinstance(hw_type, list):
            hw_type = hw_type[0]

        return dist_km, str(hw_type)

    except Exception:
        return None, None


# ── MAIN EXTRACTION ───────────────────────────────────────────────────────────

def main():
    df = pd.read_csv(CITIES_FILE)
    print(f"Processing {len(df)} cities with {BUFFER_KM} km OSM buffer")
    print("This will take approximately 2-3 hours due to API rate limits.\n")

    osm_results = []

    for i, row in df.iterrows():
        city = row['city_name']
        lat  = row['latitude']
        lon  = row['longitude']

        if (i + 1) % 10 == 0:
            print(f"  Progress: {i+1}/{len(df)} -- {city}")

        record = {'city_id': row['city_id'], 'city_name': city}

        # Amenity counts
        for col, key, val in AMENITY_TAGS:
            record[col] = count_osm_features(lat, lon, key, val)

        # Shop counts
        for col, key, val in SHOP_TAGS:
            record[col] = count_osm_features(lat, lon, key, val)

        # Leisure counts
        for col, key, val in LEISURE_TAGS:
            record[col] = count_osm_features(lat, lon, key, val)

        # Railway split
        metro, railway = count_railway_split(lat, lon)
        record['metro_stations']   = metro
        record['railway_stations'] = railway

        # Highway distance
        hw_dist, hw_type = get_nearest_highway(lat, lon)
        record['highway_distance_km']  = hw_dist
        record['nearest_highway_type'] = hw_type

        osm_results.append(record)

    # Merge back into master dataframe
    osm_df = pd.DataFrame(osm_results)
    osm_cols = ['restaurants','schools','hospitals','banks','cafes','pharmacies',
                'supermarkets','clothing_stores','bus_stations','cinemas','gyms',
                'metro_stations','railway_stations','highway_distance_km','nearest_highway_type']

    for col in osm_cols:
        df[col] = df['city_id'].map(osm_df.set_index('city_id')[col])

    df.to_csv(CITIES_FILE, index=False)
    print(f"\nDone. File updated: {CITIES_FILE}")

    # Zero-count report
    osm_density_cols = [c for c in osm_cols if c not in ['highway_distance_km','nearest_highway_type']]
    df['total_osm'] = df[osm_density_cols].sum(axis=1)
    zeros = (df['total_osm'] == 0).sum()
    print(f"Cities with all-zero OSM density: {zeros}")
    if zeros > 0:
        print("Re-run with BUFFER_M = 5000 for these cities to check if it's a buffer size issue.")


if __name__ == '__main__':
    main()
