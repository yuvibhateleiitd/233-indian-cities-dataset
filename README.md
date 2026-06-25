# 233 Indian Cities: Economic Activity Dataset

**Version:** 1.0
**Date:** June 2026
**Author:** Yuvi Bhatele, B.Tech Mechanical Engineering, IIT Delhi
**Supervisor:** Dr. Ila Patnaik, NIPFP

---

## Overview

This dataset provides a multi-indicator snapshot of economic activity for 233 Indian cities across 23 states and union territories. It is designed to support research on decentralised urbanisation and city-level economic measurement, a scale that is systematically underserved by official Indian statistics, which predominantly operate at the state or district level.

The dataset was built entirely from open and publicly available sources. No proprietary or paid data was used.

---

## Files in this Package

| File | Description |
|---|---|
| `cities_updated_v3.csv` | Master dataset: 233 cities, 50 columns, all indicators |
| `toll_plazas_raw_matched.csv` | Toll plaza level data: 840 plazas with assigned city |
| `toll_data_by_city_FINAL.csv` | City-level toll traffic aggregates (138 cities) |
| `city_rto_mapping_final.xlsx` | City to RTO code mapping for all 233 cities with 2024 Vahan data |
| `01_api_extraction.ipynb` | Jupyter notebook: Nominatim coordinate extraction (Task 1) |
| `02_data_validation.py` | Automated QA checks on the master dataset |
| `03_statistics.py` | Summary statistics and JSON metadata generation |
| `04_osm_highway_extraction.py` | OSM categorical density + highway distance extraction (Task 2a/2b) |
| `05_source_assessment.md` | GST / Economic Census / Building Permits feasibility assessment (Task 3) |
| `06_vahan_data_collection.md` | Vahan vehicle registration methodology and shared RTO documentation (Task 2c) |
| `07_additional_data_sources.md` | Airport, AMFI, AQI, Swachh Survekshan, Smart Cities documentation |
| `08_toll_pipeline.py` | IHMCL data processing + 3-layer coordinate resolution (Task 4) |
| `09_toll_city_matching.py` | Plaza-to-city proximity matching + aggregation (Task 4) |
| `10_merge_airport.py` | Merges AAI airport traffic data into master dataset |
| `11_merge_amfi.py` | Merges AMFI mutual fund AUM data into master dataset |
| `12_merge_aqi.py` | Merges CPCB air quality data into master dataset |
| `merge_vahan_data.py` | Merges Vahan vehicle registration data into master dataset |
| `validation_report.json` | Output of validation script |
| `validation_summary.json` | Summary statistics output |
| `dataset_info.json` | Dataset metadata |
| `README.md` | This file |
| `data_dictionary.md` | Column definitions for all 50 columns |
| `validation_methodology.md` | How coordinates were validated and corrected |

---

## Quick Start

To use the master dataset:

```python
import pandas as pd
df = pd.read_csv('cities_updated_v3.csv')

# Use corrected coordinates for all spatial analysis
lat = df['latitude']
lon = df['longitude']

# OSM density columns
osm_cols = ['restaurants','schools','hospitals','banks','cafes','pharmacies',
            'supermarkets','clothing_stores','bus_stations','metro_stations',
            'railway_stations','cinemas','gyms']

# Vahan vehicle registration columns
vahan_cols = ['vahan_total_vehicles_2024','vahan_motor_cars_2024',
              'vahan_two_wheelers_2024']
```

To run validation checks:
```
py 02_data_validation.py
```

To regenerate summary statistics:
```
py 03_statistics.py
```

To merge Vahan data (if city_rto_mapping_final.xlsx is updated):
```
py merge_vahan_data.py
```

---

## Data Sources

| Indicator | Source | Coverage | Year |
|---|---|---|---|
| City coordinates | OpenStreetMap Nominatim API | 233/233 cities | 2026 |
| OSM categorical density (13 categories) | OpenStreetMap Overpass API | 205/233 cities | 2026 |
| Nearest highway distance and type | OpenStreetMap | 233/233 cities | 2026 |
| Pincode | Govt of India pincode database | 220/233 cities | 2026 |
| Toll plaza traffic and revenue | IHMCL FASTag monthly data | 138/233 cities | Jan 2023 to Dec 2025 |
| Airport passenger traffic | AAI traffic data | 66/233 cities | FY 2025-26 |
| Mutual fund AUM share | AMFI city-wise AUM | 76/233 cities | Q4 FY 2025-26 |
| Air quality (SO2, NO2, PM10, PM2.5) | CPCB annual average | 99/233 cities | 2023 |
| Swachh Survekshan rank and score | Ministry of Housing and Urban Affairs | 91/233 cities | 2024-25 |
| Smart Cities Mission | Ministry of Housing and Urban Affairs | 66/233 cities | -- |
| MSME registrations | Udyam portal (district proxy) | 233/233 cities | 2024 |
| Vehicle registrations (total, cars, two-wheelers) | MoRTH Vahan4 dashboard | 222/233 cities | 2024 |

---

## Key Notes

- Always use `latitude` and `longitude` columns (corrected). Do not use `original_latitude` or `original_longitude` for spatial analysis.
- 51 of 233 cities had their coordinates manually corrected. See `validation_methodology.md` for details.
- OSM density reflects mapping activity, not just economic activity. Cities with active OSM contributor communities appear richer in data.
- 13 cities have zero OSM coverage at any buffer size and should be treated as missing data for OSM-based indicators.
- Partial coverage columns (AQI, AMFI, airport, Swachh Survekshan, Vahan) contain NaN for cities not covered. This is expected, not an error.
- Udyam MSME data is at district level. Cities sharing a district will have identical values.
- Vahan data is a flow measure (new registrations per year), not cumulative stock. 11 cities with shared RTOs have NaN Vahan data. See the `vahan_rto_note` column and `06_vahan_data_collection.md` for details.

---

## Citation

Bhatele, Y. (2026). 233 Indian Cities: Economic Activity Dataset. NIPFP Working Dataset, Version 1.0. Supervised by Dr. Ila Patnaik, National Institute of Public Finance and Policy.
