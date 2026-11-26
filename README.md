# Rural Emergency Medical Services (EMS) Response Times, Critical Access Hospital Catchments & Trauma "Golden Hour" Vulnerability Across Maine

**Author:** Micah Smith | **Coordinate Reference System:** `NAD83 / UTM Zone 19N (EPSG:26919)`

## Executive Summary
Across rural northern and western Maine, long ambulance transport distances and an aging population create acute geographic disparities in emergency trauma and cardiac care. This project integrates **34 statewide 24/7 Emergency Departments, Level I/II Trauma Centers, and Critical Access Hospitals** with **U.S. Census Bureau TIGERweb boundaries** and **ACS 5-Year senior population demographics (Age 65+)** to model concentric **15-, 30-, and 45-minute rural EMS catchments** and evaluate trauma **"Golden Hour" (`60-minute`)** accessibility across all **16 Maine counties**.

![Maine Rural Emergency Care Poster](outputs/Maine_Emergency_Care_Poster.png)

---

## Key Spatial & Healthcare Access Findings
* **Statewide EMS Call-to-Door Benchmarks (`n = 16` Counties, Road-Detour Adjusted):**
  * **Mean EMS-to-Nearest 24/7 ED Time:** **`33.9 minutes`** (Range: `15.8 min` in Lincoln County and `17.6 min` in Kennebec County up to **`65.5 min`** in Piscataquis County and **`62.4 min`** in Aroostook County)
  * **Mean EMS-to-Level I/II Trauma Center Time:** **`92.8 minutes`** (**`11 of 16` Maine counties exceed the 60-minute trauma "Golden Hour"**)
* **Highest Composite Rural Emergency Vulnerability Counties (`0–100` Index):**
  * **Aroostook County (`94.5`):** `62.4 min` to nearest ED, `243.6 min` to Level II Trauma, `50.9%` of county area outside the 30-min ED catchment
  * **Piscataquis County (`87.5`):** `65.5 min` to nearest ED, `148.3 min` to Level II Trauma, `52.4%` outside the 30-min ED catchment
  * **Franklin (`76.2`), Somerset (`68.4`), Washington (`68.1`), and Knox (`57.0`)**

![Rural EMS Statistical Validation](outputs/maine_ems_validation_chart.png)

---

## Repository Structure
```text
Maine_Emergency_Care_Access/
├── scripts/
│   ├── fetch_maine_emergency_care.py   # Census TIGERweb/ACS & 34 Maine 24/7 ED/Trauma facilities (EPSG:26919)
│   └── analyze_rural_ems_response.py   # 15/30/45-min catchments, Golden Hour modeling & 300-DPI chart
├── data_raw/                           # Enriched county vulnerability & EMS catchment GeoPackages
├── outputs/
│   ├── Maine_Emergency_Care_Poster.png # 300-DPI 11"x17" QGIS cartographic poster
│   ├── maine_ems_validation_chart.png  # 3-panel Golden Hour, Age 65+ & vulnerability validation figure
│   └── maine_rural_ems_summary.csv     # County-level EMS response times & vulnerability table
├── Maine_Emergency_Care_Access.qgz     # Self-contained QGIS 3.44 project file
├── JOURNAL.md                          # Geospatial workflow & modeling log
└── README.md                           # Project documentation
```
