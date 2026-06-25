# Additional Data Sources

**233 Indian Cities -- Economic Activity Dataset**
Version 1.0 | June 2026 | NIPFP

This document describes five additional data sources merged into the master
dataset beyond the original four tasks, following the supervisor's request to
look for more city-level data.

---

## 1. Airport Passenger Traffic

**Source:** Airports Authority of India (AAI), monthly traffic statistics
**File used:** AAI_Airport_Traffic_FY2025-26.pdf, aai_traffic_total_fy25_26.csv
**Period:** FY 2025-26 (April 2025 to March 2026)
**Merge script:** 10_merge_airport.py

**Method:**
- AAI publishes monthly domestic and international passenger traffic by
  airport, with year-to-date totals and YoY growth.
- Airport names were matched to city names using a Wikipedia-sourced airport
  directory (airports_india_wikipedia.csv) as a lookup reference.
- Matched results stored in airport_match_results.csv before merging.

**Columns added:**
- `airport_pax_fy2526`: Total passengers (domestic + international), FY 2025-26
- `airport_pax_yoy_growth`: YoY growth % vs FY 2024-25

**Coverage:** 66 of 233 cities (cities without an airport show 0)

**Limitation:** Not all cities have a dedicated airport. Where multiple cities
in our list are served by a shared regional airport, the data is attributed
only to the city the airport is officially named after.

---

## 2. Mutual Fund AUM by Geography (AMFI)

**Source:** Association of Mutual Funds in India (AMFI)
**File used:** Quarterly Disclosure of AUM by Geography (QDAG), Q4 FY 2025-26
**Period:** As on 31 March 2026
**Merge script:** 11_merge_amfi.py

**Method:**
- AMFI publishes quarterly city-wise share of total industry AUM for the
  top ~110 cities by AUM.
- City names were manually mapped to our 233-city list (manual_map dictionary
  in the merge script), since AMFI's city naming does not always match ours
  exactly (e.g. "Belgaum (KA)" -> "Belagavi (Belgaum)").
- Major metros in the AMFI list (Mumbai, Delhi, Bengaluru, Pune, Kolkata,
  Ahmedabad, Chennai, Hyderabad) are not in our 233-city list and were
  therefore excluded.

**Columns added:**
- `mf_aum_pct_q4fy26`: City's share of total mutual fund industry AUM (%)

**Coverage:** 76 of 233 cities

**Limitation:** AMFI only discloses the top ~110 cities individually; smaller
cities are bucketed into "Other Cities" (14.17% of total AUM in Q4 FY26) and
cannot be disaggregated.

---

## 3. Ambient Air Quality (CPCB)

**Source:** Central Pollution Control Board (CPCB)
**File used:** Location_data_2023.xlsx (Annual Average Ambient Air Quality
Status of the Country during 2023)
**Period:** Calendar year 2023 (most recent published annual average)
**Merge script:** 12_merge_aqi.py

**Method:**
- CPCB publishes annual average pollutant concentrations from manual and
  continuous monitoring stations, integrated across SPCBs, PCCs, and other
  monitoring agencies.
- Cities with multiple monitoring stations were averaged to a single
  city-level figure.
- City names were fuzzy-matched (token_sort_ratio >= 85) to our 233-city
  list, with manual overrides for known mismatches (e.g. "Mangalore" ->
  "Mangaluru", "Allahabad" -> "Prayagraj").

**Columns added:**
- `aqi_so2_2023`: SO2 annual average (microgram/m3)
- `aqi_no2_2023`: NO2 annual average (microgram/m3)
- `aqi_pm10_2023`: PM10 annual average (microgram/m3)
- `aqi_pm25_2023`: PM2.5 annual average (microgram/m3)

**Coverage:** 99 of 233 cities (CPCB monitoring network does not cover all
Indian cities, particularly smaller Tier-3 towns)

**Limitation:** Data was originally provided as a 23-page PDF and an XML file
with blank values; the working dataset (CPCB website's "Manual Monitoring
Data" page, exported to Excel) was used instead, which has city-level
coverage but is restricted to cities with an active monitoring station.

---

## 4. Swachh Survekshan

**Source:** Ministry of Housing and Urban Affairs
**Period:** Survekshan 2024-25
**Merge:** Performed directly by project lead (see cities_updated_v3.csv)

**Columns added:**
- `ss_rank`: National rank in Swachh Survekshan 2024-25 (lower = cleaner)
- `ss_total_score`: Total score
- `ss_survey_score`: Citizen survey component score
- `pop_category`: Population category used for ranking comparison group

**Coverage:** 91 of 233 cities

**Limitation:** Swachh Survekshan only ranks cities that participate in the
survey, which excludes some smaller towns in our list.

---

## 5. Smart Cities Mission

**Source:** Ministry of Housing and Urban Affairs, Smart Cities Mission
**Merge:** Performed directly by project lead (see cities_updated_v3.csv)

**Columns added:**
- `is_smart_city`: 1 if the city is one of the 100 cities selected under
  the Smart Cities Mission, 0 otherwise

**Coverage:** 233 of 233 cities (binary flag, fully populated)

---

## Summary of New Sources

| Source | Columns added | Coverage | Period |
|---|---|---|---|
| AAI Airport Traffic | 2 | 66/233 | FY 2025-26 |
| AMFI MF AUM | 1 | 76/233 | Q4 FY 2025-26 |
| CPCB AQI | 4 | 99/233 | 2023 |
| Swachh Survekshan | 4 | 91/233 | 2024-25 |
| Smart Cities Mission | 1 | 233/233 | -- |

All five sources were merged into `cities_updated_v3.csv`, bringing the
total column count from 40 (v2) to 46 (v3).
