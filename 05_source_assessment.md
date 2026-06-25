# Task 3: Alternative Data Sources Assessment

**233 Indian Cities — Economic Activity Dataset**
Version 1.0 | June 2026 | NIPFP

This document records the investigation of three alternative data sources for
city-level economic activity measurement. All three were assessed as not
feasible for systematic city-level extraction using publicly available data.

---

## 1. GST Portal (gst.gov.in)

**What was investigated:** City or district-level active taxpayer counts as a
proxy for registered business density.

**Source investigated:** `https://www.gst.gov.in/download/returns`

**Findings:**
- The public Downloads section provides monthly state-wise active taxpayer
  counts only. City or district-level breakdowns are not publicly released
  by GSTN.
- A pincode-wise search on the GST portal can return registered businesses
  for a given pincode. This could theoretically be used to build city-level
  counts by mapping each city's pincodes. However:
  - It would require hundreds of manual queries (or a semi-automated scraper)
  - Subject to rate-limiting and session timeouts
  - Likely to produce incomplete coverage (businesses registered under
    adjacent or peripheral pincodes would be missed)
- Institutional GSTN data access through formal data-sharing agreements
  (e.g. via Ministry of Finance or a direct GSTN extract) would yield
  cleaner data but is not available through standard research channels.

**Verdict:** Not feasible at city level with public data.

**Possible workaround for future work:** Apply for GSTN data access through
NIPFP's institutional channel, which may allow district-level or
pincode-level taxpayer counts.

---

## 2. Economic Census (MoSPI)

**What was investigated:** Establishment counts at city level as a proxy for
economic density and business activity.

**Source investigated:** MoSPI Economic Census microdata and district-level tables

**Findings:**
- The 7th Economic Census (2013-14) is the most recent publicly available
  edition. Data is available at the district level.
- The fundamental problem for this project: several cities in our 233-city
  list share a district with other project cities. For example, if both
  City A and City B are in District X, the district-level establishment
  count cannot be attributed to either city specifically without block-level
  or ward-level data.
- Block-level and ward-level Economic Census data is not publicly released.
- For cities that are the sole major urban centre in their district, the
  district total could serve as a reasonable proxy. However, this applies
  to a minority of the 233 cities -- particularly in Maharashtra and Gujarat,
  where multiple project cities share a district.
- The 8th Economic Census was announced but remains unpublished as of
  June 2026.

**Verdict:** Not feasible for systematic city-level extraction. Usable as a
rough proxy only for cities that are the sole urban centre in their district.

**Possible workaround for future work:** Wait for the 8th Economic Census
release, which may include city-level tables. Alternatively, use the 7th EC
district data for a subset of cities where district = city mapping is clean.

---

## 3. Building Permits (Urban Local Bodies)

**What was investigated:** Municipal building permit approvals as a proxy for
construction activity and urban investment.

**Source investigated:** Municipal corporation websites for Lucknow, Jaipur,
Indore, Nagpur, and Surat (spot-check of 5 cities).

**Findings:**
- Building permit data is issued by individual Urban Local Bodies (ULBs)
  and is not aggregated at any state or national portal.
- There is no centralised building permit database in India.
- Spot-check results:
  - Lucknow: Online approval status portal only; no downloadable historical records
  - Jaipur: Online application system; permit counts not published
  - Indore: Some data available but not in machine-readable format
  - Nagpur: Website does not publish permit data
  - Surat: Online system exists but historical data not downloadable
- Smaller cities in the dataset (population < 500,000) are largely not
  digitised at all.
- No scalable collection approach was identified without direct engagement
  with each municipal corporation individually.

**Verdict:** Not feasible at scale with publicly available data.

**Possible workaround for future work:** MoHUA's AMRUT mission has some
infrastructure data for ~500 cities; Smart Cities Mission portal has
investment data for 100 smart cities. These are partial proxies rather
than building permit data specifically.

---

## Summary

| Source | Verdict | Key barrier | Possible future route |
|---|---|---|---|
| GST Portal | Not feasible | State-level only publicly available | GSTN institutional access |
| Economic Census (7th) | Not feasible | District-level only; cities share districts | Wait for 8th EC; clean subset only |
| Building Permits | Not feasible | Decentralised; not digitised at scale | Direct ULB engagement |
