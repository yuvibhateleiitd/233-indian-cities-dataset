# Task 2c: Vahan Vehicle Registration Data Collection

**233 Indian Cities -- Economic Activity Dataset**
Version 1.0 | June 2026 | NIPFP

This document describes the methodology for collecting city-level vehicle
registration data from the MoRTH Vahan4 dashboard.

---

## Data Source

**Portal:** `https://vahan.parivahan.gov.in/vahan4dashboard/`
**Operator:** Ministry of Road Transport and Highways (MoRTH)
**Data type:** Annual new vehicle registrations by RTO office
**Available from:** 2016 onwards (annual breakdowns)
**Variables collected:** Total vehicles, motor cars, two-wheelers
**Year collected:** 2024

---

## Why RTO Mapping is Necessary

The Vahan portal organises data by RTO (Regional Transport Office) code, not
by city name. Each RTO corresponds to a district or sub-district administrative
unit. To get city-level data, a city-to-RTO mapping must be built first.
This mapping is documented in city_rto_mapping_final.xlsx.

Key complications:
- Some cities have multiple RTOs (e.g. Nagpur has MH-31, MH-40, MH-49; Coimbatore
  has TN-37, TN-38, TN-66, TN-99). For these cities, data was summed across all RTOs.
- Some cities fall under a neighbouring district's RTO and have no dedicated
  city-level code. These cities are flagged in the vahan_rto_note column with
  NaN data -- see Shared RTO Cities section below.
- Andhra Pradesh has moved to a unified state code (AP-39) replacing district
  codes, but both old and new codes remain active on the portal simultaneously.
  Old district codes were used throughout for consistency.

---

## How to Collect Data Manually

For each city:

1. Go to `https://vahan.parivahan.gov.in/vahan4dashboard/`
2. Set Type = Actual Value, State/UTs = relevant state, Office = RTO code
3. Click the refresh icon
4. In the Vehicle Registration panel, click on the year (2024)
5. Note from the popup:
   - Total (top number) -> total_vehicles
   - Motor Car row -> motor_cars
   - M-Cycle/Scooter row -> two_wheelers
6. For cities with multiple RTOs, repeat for each RTO code and sum values

---

## Shared RTO Cities

The following 11 cities do not have a dedicated RTO. Their vehicles are registered
under another city's RTO, making it impossible to extract city-specific data from
the Vahan portal. These cities have NaN in all Vahan columns and a note in the
vahan_rto_note column.

| City | State | Shares RTO with |
|---|---|---|
| Palakollu | Andhra Pradesh | Eluru (AP-37) |
| Kalol | Gujarat | Gandhinagar (GJ-18) |
| Becharaji | Gujarat | Mehsana (GJ-2) |
| Visnagar | Gujarat | Mehsana (GJ-2) |
| Unjha | Gujarat | Mehsana (GJ-2) |
| Kadi | Gujarat | Mehsana (GJ-2) |
| Vapi | Gujarat | Valsad (GJ-15) |
| Gandhidham | Gujarat | Modasa (GJ-31) |
| Vijapur | Gujarat | Himatnagar/Sabarkantha (GJ-9) |
| Zirakpur | Punjab | Mohali (PB-65) |
| Greater Noida | Uttar Pradesh | Noida (UP-16) |

For these cities, the shared RTO's aggregate data includes their vehicles but
cannot be disaggregated. Any analysis using Vahan data should note that these
11 cities are excluded.

---

## Multi-Year Trend Data (Indore Example)

| Year | New Registrations | YoY Growth |
|---|---|---|
| 2022 | 1,61,114 | -- |
| 2023 | 1,89,422 | +17.6% |
| 2024 | 1,99,017 | +5.1% |
| 2025 | 2,00,373 | +0.7% |
| Till Today (cumulative stock) | 34,91,978 | -- |

---

## Cross-Validation Against RTYB 2020

The Road Transport Year Book 2019-20 (data.gov.in) provides cumulative registered
vehicle stock for Million Plus Cities as of March 2020. This was used to validate
the Vahan data for 4 sample cities (Gwalior excluded -- not a Million Plus City
in 2020).

| City | RTYB Stock (Mar 2020) | Vahan Stock (Jun 2026) | Growth | Annual Rate |
|---|---|---|---|---|
| Indore | 24,31,657 | 34,91,978 | +43.6% | ~6.2%/yr |
| Nagpur | 17,81,502 | 26,01,767 | +46.0% | ~6.5%/yr |
| Patna | 17,15,314 | 21,97,532 | +28.1% | ~4.3%/yr |
| Jaipur | 31,68,343 | 37,68,016 | +18.9% | ~3.0%/yr |

All four cities show positive growth in the expected 3-7% per year range for
Indian Tier-2 cities. Cross-validation passed.

---

## Core Limitation: Flow vs. Stock

Vahan annual data = new vehicle registrations in that year (flow measure).
NDAP/RTYB data = cumulative registered vehicles (stock measure).

These are not directly comparable. Vahan annual data is valid for measuring
recent growth trends but cannot be used for cross-sectional level comparisons
against older cumulative stock datasets.

---

## Status

| Item | Status |
|---|---|
| City-to-RTO mapping | Complete (city_rto_mapping_final.xlsx, 258 rows) |
| Vahan data collection (2024) | 222/233 cities complete |
| Shared RTO cities | 11 cities flagged -- data not extractable |
| Pending collection | 0 cities -- collection complete |
| AP-39 ambiguity | Old district codes used throughout |
| Multi-year trend data | Collected for Indore (2022-2025) |
| Cross-validation vs RTYB 2020 | Complete for 4 cities |

---

## Output Columns in cities_updated_v3.csv

| Column | Description |
|---|---|
| vahan_total_vehicles_2024 | Total new registrations in 2024. NaN for shared RTO cities. |
| vahan_motor_cars_2024 | Motor car registrations in 2024. NaN for shared RTO cities. |
| vahan_two_wheelers_2024 | Two-wheeler registrations in 2024. NaN for shared RTO cities. |
| vahan_rto_note | Explains RTO structure: shared/multiple RTOs or single RTO code used. |
