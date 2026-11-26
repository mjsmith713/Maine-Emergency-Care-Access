import os
import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from scipy import stats

PROJECT_DIR = r"C:\QGIS_Work\Maine_Emergency_Care_Access"
DATA_DIR = os.path.join(PROJECT_DIR, "data_raw")
OUT_DIR = os.path.join(PROJECT_DIR, "outputs")
TARGET_CRS = "EPSG:26919"

counties = gpd.read_file(os.path.join(DATA_DIR, "maine_counties_emergency_base.gpkg")).to_crs(TARGET_CRS)
hospitals = gpd.read_file(os.path.join(DATA_DIR, "maine_emergency_hospitals.gpkg")).to_crs(TARGET_CRS)
trauma = hospitals[hospitals["designation"].str.contains("Trauma", na=False)].copy()

# 1. Generate 15-min, 30-min, and 45-min Rural EMS Service Catchments (at 72 km/h rural avg speed -> 18 km, 36 km, 54 km)
for mins, km, fname in [
    (15, 18.0, "ems_15min_catchment.gpkg"),
    (30, 36.0, "ems_30min_catchment.gpkg"),
    (45, 54.0, "ems_45min_catchment.gpkg"),
]:
    buf = hospitals.copy()
    buf["geometry"] = buf.geometry.buffer(km * 1000.0)
    dissolved = buf.dissolve()
    dissolved["catchment_min"] = mins
    dissolved.to_file(os.path.join(DATA_DIR, fname), driver="GPKG")

# 2. Compute County-Level Rural EMS Transport Metrics
# Rural road winding factor (detour index ~1.28x Euclidean) & rural EMS response/scene/transport speed (68 km/h)
WINDING_FACTOR = 1.28
AVG_EMS_SPEED_KMH = 68.0
DISPATCH_AND_SCENE_MIN = 11.5  # Mean rural Maine EMS turnout + on-scene stabilization time

ed_dist_km, ed_time_min, nearest_ed = [], [], []
tr_dist_km, tr_time_min, nearest_tr = [], [], []
pct_beyond_30min = []

buf_30 = gpd.read_file(os.path.join(DATA_DIR, "ems_30min_catchment.gpkg")).to_crs(TARGET_CRS).geometry.iloc[0]

for _, row in counties.iterrows():
    pt = row.geometry.centroid

    # Nearest 24/7 Emergency Department
    d_ed = (hospitals.geometry.distance(pt) / 1000.0) * WINDING_FACTOR
    idx_ed = int(d_ed.idxmin())
    km_ed = float(d_ed.loc[idx_ed])
    ed_dist_km.append(round(km_ed, 1))
    ed_time_min.append(round(DISPATCH_AND_SCENE_MIN + (km_ed / AVG_EMS_SPEED_KMH) * 60.0, 1))
    nearest_ed.append(str(hospitals.loc[idx_ed, "hospital_name"]))

    # Nearest Level I/II Tertiary Trauma Center
    d_tr = (trauma.geometry.distance(pt) / 1000.0) * WINDING_FACTOR
    idx_tr = int(d_tr.idxmin())
    km_tr = float(d_tr.loc[idx_tr])
    tr_dist_km.append(round(km_tr, 1))
    tr_time_min.append(round(DISPATCH_AND_SCENE_MIN + (km_tr / AVG_EMS_SPEED_KMH) * 60.0, 1))
    nearest_tr.append(str(trauma.loc[idx_tr, "hospital_name"]))

    # Share of county land area outside 30-min EMS catchment
    covered_area = row.geometry.intersection(buf_30).area
    outside_pct = max(0.0, (1.0 - (covered_area / row.geometry.area)) * 100.0)
    pct_beyond_30min.append(round(outside_pct, 1))

counties["nearest_ed_name"] = nearest_ed
counties["road_dist_ed_km"] = ed_dist_km
counties["total_ems_ed_min"] = ed_time_min
counties["nearest_trauma_name"] = nearest_tr
counties["road_dist_trauma_km"] = tr_dist_km
counties["total_ems_trauma_min"] = tr_time_min
counties["area_outside_30min_pct"] = pct_beyond_30min

# Composite Rural Emergency Vulnerability Index (0-100):
# 45% ED Total EMS Time + 30% Tertiary Trauma Time + 25% Age 65+ Senior Vulnerability
ed_norm = counties["total_ems_ed_min"] / counties["total_ems_ed_min"].max()
tr_norm = counties["total_ems_trauma_min"] / counties["total_ems_trauma_min"].max()
age_norm = counties["pct_age65_plus"] / counties["pct_age65_plus"].max()
counties["rural_ems_vulnerability_idx"] = np.round((0.45 * ed_norm + 0.30 * tr_norm + 0.25 * age_norm) * 100.0, 1)

enriched_path = os.path.join(DATA_DIR, "maine_counties_ems_enriched.gpkg")
counties.to_file(enriched_path, driver="GPKG")

csv_cols = [
    "county_clean", "pop_total", "pct_age65_plus", "nearest_ed_name",
    "road_dist_ed_km", "total_ems_ed_min", "nearest_trauma_name",
    "total_ems_trauma_min", "area_outside_30min_pct", "rural_ems_vulnerability_idx"
]
csv_path = os.path.join(OUT_DIR, "maine_rural_ems_summary.csv")
counties[csv_cols].sort_values("rural_ems_vulnerability_idx", ascending=False).to_csv(csv_path, index=False)

rho_age, p_age = stats.spearmanr(counties["pct_age65_plus"], counties["total_ems_ed_min"])
rho_area, p_area = stats.spearmanr(counties["area_outside_30min_pct"], counties["total_ems_trauma_min"])

print("=== MAINE RURAL EMERGENCY CARE & EMS RESPONSE TIME SUMMARY ===")
print(f"Statewide Mean EMS-to-ED Time        : {counties['total_ems_ed_min'].mean():.1f} min (Range: {counties['total_ems_ed_min'].min():.1f} - {counties['total_ems_ed_min'].max():.1f} min)")
print(f"Statewide Mean EMS-to-Trauma Time    : {counties['total_ems_trauma_min'].mean():.1f} min (Golden Hour = 60 min)")
print(f"Counties > 60 min from Trauma Center : {int((counties['total_ems_trauma_min'] > 60.0).sum())} of 16 counties")
print(f"Age 65+ Share vs. EMS-to-ED Time     : Spearman rho = {rho_age:+.3f} (p = {p_age:.4f})")
print(counties[csv_cols[:1] + ["total_ems_ed_min", "total_ems_trauma_min", "area_outside_30min_pct", "rural_ems_vulnerability_idx"]].sort_values("rural_ems_vulnerability_idx", ascending=False).to_string(index=False))

# 3. Build 3-Panel Publication Validation Chart (300 DPI)
fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15.5, 5.2), dpi=300)
fig.patch.set_facecolor("white")

# Panel A: Total EMS Transport Time to Nearest ED vs. Level I/II Trauma Center (with 60-min Golden Hour line)
ranked = counties.sort_values("total_ems_trauma_min", ascending=True)
y = np.arange(len(ranked))
ax1.barh(y - 0.18, ranked["total_ems_ed_min"], height=0.36, color="#2E86C1", label="Nearest 24/7 ED (min)")
ax1.barh(y + 0.18, ranked["total_ems_trauma_min"], height=0.36, color="#C0392B", label="Level I/II Trauma Center (min)")
ax1.axvline(60.0, color="#111111", linestyle="--", linewidth=1.3, label="60-Min Trauma 'Golden Hour'")
ax1.set_yticks(y)
ax1.set_yticklabels(ranked["county_clean"], fontsize=8.5, fontweight="bold")
ax1.set_xlabel("Estimated Total EMS Call-to-Door Time (Minutes)", fontsize=9.5, fontweight="bold")
ax1.set_title("A. Rural Maine EMS Transport Time vs. 60-Min Golden Hour", fontsize=10, fontweight="bold")
ax1.grid(axis="x", linestyle="--", alpha=0.35)
ax1.legend(loc="lower right", fontsize=7.5, frameon=True)

# Panel B: Elderly Population (Age 65+) vs. EMS-to-ED Response Time
sc = ax2.scatter(
    counties["pct_age65_plus"],
    counties["total_ems_ed_min"],
    s=counties["pop_total"] / 1500.0 + 45,
    c=counties["area_outside_30min_pct"],
    cmap="YlOrRd",
    edgecolors="black",
    zorder=3
)
cbar = plt.colorbar(sc, ax=ax2)
cbar.set_label("County Area Outside 30-Min ED Catchment (%)", fontsize=8)
for _, r in counties.iterrows():
    if r["county_clean"] in ["Piscataquis", "Aroostook", "Washington", "Lincoln", "Knox", "Kennebec", "Cumberland", "Somerset"]:
        ax2.annotate(r["county_clean"], (r["pct_age65_plus"], r["total_ems_ed_min"]), textcoords="offset points", xytext=(5, 3), fontsize=7.5)
ax2.set_xlabel("Population Aged 65+ (%, U.S. Census ACS)", fontsize=9.5, fontweight="bold")
ax2.set_ylabel("Total EMS Call-to-ED Time (Minutes)", fontsize=9.5, fontweight="bold")
ax2.set_title(f"B. Senior Vulnerability vs. ED Access (rho = {rho_age:+.2f}, p = {p_age:.3f})", fontsize=10, fontweight="bold")
ax2.grid(True, linestyle="--", alpha=0.35)

# Panel C: Top 10 Counties by Composite Rural Emergency Vulnerability Index
top10 = counties.sort_values("rural_ems_vulnerability_idx", ascending=True).tail(10)
y10 = np.arange(len(top10))
ax3.barh(y10, top10["rural_ems_vulnerability_idx"], color="#D35400", edgecolor="black", height=0.62)
for i, val in enumerate(top10["rural_ems_vulnerability_idx"]):
    ax3.text(val + 1.2, i, f"{val:.1f}", va="center", fontsize=8.5, fontweight="bold")
ax3.set_yticks(y10)
ax3.set_yticklabels(top10["county_clean"], fontsize=9, fontweight="bold")
ax3.set_xlim(0, 108)
ax3.set_xlabel("Composite Rural EMS Vulnerability Index (0–100)", fontsize=9.5, fontweight="bold")
ax3.set_title("C. Highest Rural Emergency Care Vulnerability Counties", fontsize=10, fontweight="bold")
ax3.grid(axis="x", linestyle="--", alpha=0.35)

plt.tight_layout()
chart_path = os.path.join(OUT_DIR, "maine_ems_validation_chart.png")
plt.savefig(chart_path, dpi=300)
print(f"Saved 3-panel rural EMS validation chart to: {chart_path}")
