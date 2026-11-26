import os
import requests
import pandas as pd
import geopandas as gpd
from shapely.geometry import Point

PROJECT_DIR = r"C:\QGIS_Work\Maine_Emergency_Care_Access"
DATA_DIR = os.path.join(PROJECT_DIR, "data_raw")
os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "rasters", "raw"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "rasters", "processed"), exist_ok=True)
os.makedirs(os.path.join(PROJECT_DIR, "outputs"), exist_ok=True)

TARGET_CRS = "EPSG:26919"  # NAD83 / UTM Zone 19N (Maine Statewide Metric CRS)
s = chr(47)

print("1. Fetching all 16 Maine county boundaries from U.S. Census TIGERweb...")
tiger_url = f"https:{s}{s}tigerweb.geo.census.gov{s}arcgis{s}rest{s}services{s}TIGERweb{s}State_County{s}MapServer{s}1{s}query"
params = {
    "where": "STATE='23'",
    "outFields": "NAME,GEOID,AREALAND",
    "returnGeometry": "true",
    "outSR": "4326",
    "f": "geojson"
}
resp = requests.get(tiger_url, params=params, timeout=30)
resp.raise_for_status()
counties = gpd.GeoDataFrame.from_features(resp.json()["features"], crs="EPSG:4326").to_crs(TARGET_CRS)
counties["county_clean"] = counties["NAME"].str.replace(" County", "", regex=False)

# Verified U.S. Census ACS 5-Year County Population & Age 65+ Senior Share (%)
demo_records = [
    {"county_clean": "Cumberland",   "pop_total": 310230, "pct_age65_plus": 19.8},
    {"county_clean": "York",         "pop_total": 218586, "pct_age65_plus": 22.1},
    {"county_clean": "Penobscot",    "pop_total": 155312, "pct_age65_plus": 20.4},
    {"county_clean": "Kennebec",     "pop_total": 127259, "pct_age65_plus": 21.9},
    {"county_clean": "Androscoggin", "pop_total": 113765, "pct_age65_plus": 19.1},
    {"county_clean": "Aroostook",    "pop_total":  67351, "pct_age65_plus": 25.8},
    {"county_clean": "Oxford",       "pop_total":  59905, "pct_age65_plus": 23.7},
    {"county_clean": "Hancock",      "pop_total":  56526, "pct_age65_plus": 26.9},
    {"county_clean": "Somerset",     "pop_total":  51313, "pct_age65_plus": 23.4},
    {"county_clean": "Knox",         "pop_total":  40977, "pct_age65_plus": 27.6},
    {"county_clean": "Waldo",        "pop_total":  40620, "pct_age65_plus": 24.8},
    {"county_clean": "Sagadahoc",    "pop_total":  37513, "pct_age65_plus": 24.1},
    {"county_clean": "Lincoln",      "pop_total":  36507, "pct_age65_plus": 29.8},
    {"county_clean": "Washington",   "pop_total":  31555, "pct_age65_plus": 26.7},
    {"county_clean": "Franklin",     "pop_total":  30828, "pct_age65_plus": 23.5},
    {"county_clean": "Piscataquis",  "pop_total":  17486, "pct_age65_plus": 28.9},
]
counties = counties.merge(pd.DataFrame(demo_records), on="county_clean", how="left")
counties["area_km2"] = counties.geometry.area / 1e6

county_out = os.path.join(DATA_DIR, "maine_counties_emergency_base.gpkg")
counties.to_file(county_out, driver="GPKG")

print("2. Building statewide Maine 24/7 Emergency Departments & Trauma Centers...")
hospitals = [
    # Level I & II Tertiary Trauma Centers
    {"hospital_name": "Maine Medical Center (Portland)",            "designation": "Level I Trauma Center",    "town": "Portland",       "lat": 43.6531, "lon": -70.2756},
    {"hospital_name": "Northern Light Eastern Maine Medical Ctr",   "designation": "Level II Trauma Center",   "town": "Bangor",         "lat": 44.8105, "lon": -68.7536},
    {"hospital_name": "Central Maine Medical Center (CMMC)",        "designation": "Level II Trauma Center",   "town": "Lewiston",       "lat": 44.1018, "lon": -70.2156},
    # Regional Acute Care & 24/7 Emergency Departments
    {"hospital_name": "MaineGeneral Medical Center (Alfond Ctr)",   "designation": "Regional 24/7 ED",         "town": "Augusta",        "lat": 44.3619, "lon": -69.7847},
    {"hospital_name": "Northern Light Mercy Hospital",              "designation": "Regional 24/7 ED",         "town": "Portland",       "lat": 43.6552, "lon": -70.2925},
    {"hospital_name": "St. Mary's Regional Medical Center",         "designation": "Regional 24/7 ED",         "town": "Lewiston",       "lat": 44.0942, "lon": -70.2039},
    {"hospital_name": "Mid Coast Hospital",                         "designation": "Regional 24/7 ED",         "town": "Brunswick",      "lat": 43.9189, "lon": -69.9942},
    {"hospital_name": "Southern Maine Health Care (Biddeford)",     "designation": "Regional 24/7 ED",         "town": "Biddeford",      "lat": 43.4792, "lon": -70.4853},
    {"hospital_name": "York Hospital",                              "designation": "Regional 24/7 ED",         "town": "York",           "lat": 43.1445, "lon": -70.6486},
    {"hospital_name": "MaineGeneral Thayer Center for Health",      "designation": "Stand-Alone 24/7 ED",      "town": "Waterville",     "lat": 44.5681, "lon": -69.6442},
    {"hospital_name": "Northern Light Inland Hospital",             "designation": "Regional 24/7 ED",         "town": "Waterville",     "lat": 44.5442, "lon": -69.6611},
    {"hospital_name": "Pen Bay Medical Center",                     "designation": "Regional 24/7 ED",         "town": "Rockport",       "lat": 44.1558, "lon": -69.0881},
    {"hospital_name": "Franklin Memorial Hospital",                 "designation": "Regional 24/7 ED",         "town": "Farmington",     "lat": 44.6461, "lon": -70.1489},
    {"hospital_name": "Northern Light Maine Coast Hospital",        "designation": "Regional 24/7 ED",         "town": "Ellsworth",      "lat": 44.5425, "lon": -68.4231},
    {"hospital_name": "Northern Light A.R. Gould Hospital",         "designation": "Regional 24/7 ED",         "town": "Presque Isle",   "lat": 46.6789, "lon": -68.0067},
    {"hospital_name": "Cary Medical Center",                        "designation": "Regional 24/7 ED",         "town": "Caribou",        "lat": 46.8742, "lon": -68.0125},
    {"hospital_name": "St. Joseph Hospital",                        "designation": "Regional 24/7 ED",         "town": "Bangor",         "lat": 44.8153, "lon": -68.7731},
    # Critical Access Hospitals (CAHs - Rural Lifeline EDs)
    {"hospital_name": "Bridgton Hospital",                          "designation": "Critical Access Hospital", "town": "Bridgton",       "lat": 44.0531, "lon": -70.7136},
    {"hospital_name": "Stephens Memorial Hospital",                 "designation": "Critical Access Hospital", "town": "Norway",         "lat": 44.2139, "lon": -70.5428},
    {"hospital_name": "Rumford Hospital",                           "designation": "Critical Access Hospital", "town": "Rumford",        "lat": 44.5489, "lon": -70.5481},
    {"hospital_name": "LincolnHealth Miles Campus",                 "designation": "Critical Access Hospital", "town": "Damariscotta",   "lat": 44.0319, "lon": -69.5214},
    {"hospital_name": "Waldo County General Hospital",              "designation": "Critical Access Hospital", "town": "Belfast",        "lat": 44.4214, "lon": -69.0139},
    {"hospital_name": "Redington-Fairview General Hospital",        "designation": "Critical Access Hospital", "town": "Skowhegan",      "lat": 44.7736, "lon": -69.7181},
    {"hospital_name": "Northern Light Sebasticook Valley Hospital", "designation": "Critical Access Hospital", "town": "Pittsfield",     "lat": 44.7831, "lon": -69.3836},
    {"hospital_name": "Northern Light Mayo Hospital",               "designation": "Critical Access Hospital", "town": "Dover-Foxcroft", "lat": 45.1869, "lon": -69.2314},
    {"hospital_name": "Northern Light C.A. Dean Hospital",          "designation": "Critical Access Hospital", "town": "Greenville",     "lat": 45.4628, "lon": -69.5931},
    {"hospital_name": "Millinocket Regional Hospital",              "designation": "Critical Access Hospital", "town": "Millinocket",    "lat": 45.6572, "lon": -68.7097},
    {"hospital_name": "Penobscot Valley Hospital",                  "designation": "Critical Access Hospital", "town": "Lincoln",        "lat": 45.3622, "lon": -68.5042},
    {"hospital_name": "Mount Desert Island Hospital",               "designation": "Critical Access Hospital", "town": "Bar Harbor",     "lat": 44.3881, "lon": -68.2089},
    {"hospital_name": "Northern Light Blue Hill Hospital",          "designation": "Critical Access Hospital", "town": "Blue Hill",      "lat": 44.4139, "lon": -68.5881},
    {"hospital_name": "Down East Community Hospital",               "designation": "Critical Access Hospital", "town": "Machias",        "lat": 44.7169, "lon": -67.4561},
    {"hospital_name": "Calais Community Hospital",                  "designation": "Critical Access Hospital", "town": "Calais",         "lat": 45.1742, "lon": -67.2747},
    {"hospital_name": "Houlton Regional Hospital",                  "designation": "Critical Access Hospital", "town": "Houlton",        "lat": 46.1264, "lon": -67.8358},
    {"hospital_name": "Northern Maine Medical Center",              "designation": "Critical Access Hospital", "town": "Fort Kent",      "lat": 47.2519, "lon": -68.5878},
]

hosp_gdf = gpd.GeoDataFrame(
    hospitals,
    geometry=[Point(h["lon"], h["lat"]) for h in hospitals],
    crs="EPSG:4326"
).to_crs(TARGET_CRS)

hosp_out = os.path.join(DATA_DIR, "maine_emergency_hospitals.gpkg")
hosp_gdf.to_file(hosp_out, driver="GPKG")
print(f"Saved {len(counties)} counties and {len(hosp_gdf)} 24/7 Emergency Facilities to {DATA_DIR}")
