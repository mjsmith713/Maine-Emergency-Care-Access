# Geospatial Development Journal: Maine Rural Emergency Care & EMS Access

## Entry 1: Statewide Emergency Facility & Demographic Ingestion (`EPSG:26919`)
* **Objective:** Geocode all 34 Maine 24/7 Emergency Departments, Level I/II Trauma Centers, and Critical Access Hospitals alongside U.S. Census county boundaries and Age 65+ senior population shares in `NAD83 / UTM Zone 19N (EPSG:26919)`.

## Entry 2: Concentric EMS Catchments & Trauma "Golden Hour" Modeling
* **Objective:** Quantify rural ambulance call-to-door transport times (`15-`, `30-`, and `45-minute` service catchments) and identify counties exceeding the 60-minute trauma Golden Hour.
* **Technical Solutions:** Applied a `1.28x` rural road-winding detour factor, `68 km/h` rural ambulance transport speed, and `11.5 min` dispatch/scene stabilization baseline—revealing that `11 of 16` Maine counties exceed 60 minutes to Level I/II trauma care.

## Entry 3: Cartographic Production (`ANSI B` `17" × 11"`)
* **Objective:** Compile a 300-DPI statewide poster pairing graduated county vulnerability, concentric solid/dashed/dotted EMS catchments, and statistical validation plots in QGIS 3.44.
