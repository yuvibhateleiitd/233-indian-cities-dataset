"""
Merge AMFI Mutual Fund AUM data into cities_updated_v2.csv
Source: AMFI Q4 FY 2025-26 (March 31, 2026) - city-wise % of total industry AUM

Adds one column:
  mf_aum_pct_q4fy26  - % share of total mutual fund AUM (blank if city not in AMFI list)

Run:
  cd C:\highway_project
  py merge_amfi_data.py
"""

import pandas as pd

BASE_DIR = r"C:\highway_project"
cities_file = f"{BASE_DIR}\\cities_updated_v2.csv"
output_file = f"{BASE_DIR}\\cities_updated_v2.csv"

# ── Q4 FY 2025-26 AMFI DATA (extracted from PDF) ─────────────────────────────
# Key: city name as it appears in cities_updated_v2.csv
# Value: % of total AUM

amfi_mapped = {
    'Vadodara'                          : 0.89,
    'Surat'                             : 0.88,
    'Jaipur'                            : 0.86,
    'Lucknow'                           : 0.70,
    'Nagpur'                            : 0.59,
    'Kanpur'                            : 0.48,
    'Indore'                            : 0.44,
    'Nashik'                            : 0.43,
    'Coimbatore'                        : 0.41,
    'Patna'                             : 0.39,
    'Rajkot'                            : 0.37,
    'Ludhiana'                          : 0.36,
    'Bhopal'                            : 0.35,
    'Dhanbad'                           : 0.33,
    'Chandigarh'                        : 0.31,
    'Ranchi'                            : 0.30,
    'Guwahati'                          : 0.28,
    'Bhubaneswar'                       : 0.27,
    'Dehradun'                          : 0.26,
    'Aurangabad (Chhatrapati Sambhajinagar)': 0.24,
    'Howrah'                            : 0.21,
    'Agra'                              : 0.21,
    'Udaipur'                           : 0.21,
    'Raipur'                            : 0.21,
    'Prayagraj (Allahabad)'             : 0.20,
    'Visakhapatnam'                     : 0.19,
    'Gandhinagar'                       : 0.18,
    'Kochi'                             : 0.18,
    'Kolhapur'                          : 0.18,
    'Thiruvananthapuram (Trivandrum)'   : 0.17,
    'Jodhpur'                           : 0.17,
    'Palghar'                           : 0.16,
    'Durg-Bhilai'                       : 0.16,
    'Thane'                             : 0.15,
    'Amritsar'                          : 0.15,
    'Anand'                             : 0.15,
    'Panchkula'                         : 0.15,
    'Belagavi (Belgaum)'                : 0.14,
    'Ahmednagar'                        : 0.14,
    'Mangaluru'                         : 0.14,
    'Meerut'                            : 0.14,
    'Jamnagar'                          : 0.13,
    'Thrissur'                          : 0.13,
    'Jabalpur'                          : 0.13,
    'Panaji'                            : 0.12,
    'Mysuru'                            : 0.13,
    'Navsari'                           : 0.13,
    'Kota'                              : 0.12,
    'Gwalior'                           : 0.12,
    'Gorakhpur'                         : 0.12,
    'Bhavnagar'                         : 0.12,
    'Durgapur'                          : 0.12,
    'Cuttack'                           : 0.11,
    'Solapur'                           : 0.11,
    'Madurai'                           : 0.11,
    'Jalgaon'                           : 0.11,
    'Valsad'                            : 0.11,
    'Satara'                            : 0.11,
    'Bokaro'                            : 0.10,
    'Sangli'                            : 0.10,
    'Bharuch'                           : 0.10,
    'Kalyan-Dombivli'                   : 0.10,
    'Tiruchirappalli (Trichy)'          : 0.10,
    'Jammu'                             : 0.10,
    'Vijayawada'                        : 0.10,
    'Bilaspur'                          : 0.09,
    'Hubballi-Dharwad'                  : 0.09,
    'Ajmer'                             : 0.09,
    'Mira-Bhayandar'                    : 0.09,
    'Bareilly'                          : 0.09,
    'Amravati'                          : 0.09,
    'Udupi'                             : 0.08,
    'Vapi'                              : 0.08,
    'Salem'                             : 0.08,
    'Gurugram (Gurgaon)'                : 0.08,
    'Siliguri'                          : 0.08,
    'Rourkela'                          : 0.08,
    'Tiruppur'                          : 0.08,
    'Kozhikode (Calicut)'               : 0.08,
    'Ambala'                            : 0.08,
    'Patiala'                           : 0.08,
    'Guntur'                            : 0.07,
    'Aligarh'                           : 0.07,
    'Moradabad'                         : 0.07,
    'Muzaffarpur'                       : 0.07,
    'Navi Mumbai'                       : 0.09,  # AMFI: KHARGHAR mapped to Navi Mumbai area
}

# ── MERGE ─────────────────────────────────────────────────────────────────────

cities_df = pd.read_csv(cities_file)
cities_df['mf_aum_pct_q4fy26'] = cities_df['city_name'].map(amfi_mapped)

# ── SAVE ──────────────────────────────────────────────────────────────────────

cities_df.to_csv(output_file, index=False)

# ── SUMMARY ───────────────────────────────────────────────────────────────────

with_aum = cities_df['mf_aum_pct_q4fy26'].notna().sum()
without  = cities_df['mf_aum_pct_q4fy26'].isna().sum()

print(f"Cities WITH AUM data:    {with_aum}")
print(f"Cities WITHOUT AUM data: {without}  (blank in dataset)")
print(f"Total columns now:       {len(cities_df.columns)}")
print()
print("Top 15 cities by AUM %:")
print(cities_df[cities_df['mf_aum_pct_q4fy26'].notna()]
      .nlargest(15, 'mf_aum_pct_q4fy26')
      [['city_name','state','mf_aum_pct_q4fy26']]
      .to_string(index=False))
print()
print(f"Note: Mumbai, Delhi, Bengaluru, Pune, Kolkata, Ahmedabad, Chennai,")
print(f"Hyderabad are NOT in the 233-city list so their AMFI data is excluded.")
print(f"File saved: {output_file}")