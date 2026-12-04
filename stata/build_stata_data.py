"""Build the capstone Stata datasets, the do-file that attaches every source, the codebook and
the reference list.

Every variable carries a Stata variable label, a unit, a source note and the full reference.
The metadata below is the single place these are written; this script turns it into
  stata/data/*.dta                      datasets (Stata 118 format, labels and value labels)
  stata/add_sources.do                  attaches notes and characteristics (source, reference,
                                        url, unit) to every variable; run once in Stata
  stata/codebook_sources.csv            one row per variable: label, unit, coverage, source, URL
  stata/References.md, references.bib   full reference list (APA 7)
  stata/Codebook and References - Emmanuel Adutwum.docx
Nothing is filled or estimated; missing at the source stays missing (Stata ".").

Run from the repository root:
    .venv/bin/python src/regional_context.py
    .venv/bin/python stata/build_stata_data.py
"""
import csv
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
STATA = ROOT / "stata"
DATA = STATA / "data"
CLEAN = ROOT / "data" / "clean"
sys.path.insert(0, str(STATA))
sys.path.insert(0, str(ROOT / "handover"))
from references import CPC_ACK, REFS  # noqa: E402
import climate_cocoa_regions_content as C  # noqa: E402
from build_climate_cocoa_regions import COCOA_AREA_KHA, LAND_KM2, production_timeline  # noqa: E402
from build_climate_variables import COCOBOD_AREAS, annual_table, dry_season, longest_run, monthly_table  # noqa: E402

REGIONS = ["Western", "Central", "Greater Accra", "Volta", "Eastern", "Ashanti", "Western North",
           "Ahafo", "Bono", "Bono East", "Oti", "Northern", "Savannah", "North East", "Upper East",
           "Upper West"]
REGION_CODE = {r: i for i, r in enumerate(REGIONS, 1)}
AREAS = ["Western + Western North", "Ashanti", "Bono + Bono East + Ahafo", "Eastern", "Central", "Volta + Oti"]
AREA_OF = {"Western": 1, "Western North": 1, "Ashanti": 2, "Bono": 3, "Bono East": 3, "Ahafo": 3,
           "Eastern": 4, "Central": 5, "Volta": 6, "Oti": 6}
OLD_REGIONS = ["Western", "Central", "Greater Accra", "Volta", "Eastern", "Ashanti", "Brong Ahafo",
               "Northern", "Upper East", "Upper West"]
OLD_TO_AREA = {"Western": 1, "Ashanti": 2, "Brong Ahafo": 3, "Eastern": 4, "Central": 5, "Volta": 6}
DOC_REF = {"AR1617": "COCOBOD_AR1617", "AR1718": "COCOBOD_AR1718", "AR1920": "COCOBOD_AR1920",
           "AR2021": "COCOBOD_AR2021", "WEB": "COCOBOD_WEB", "B2021": "MOF_B2021", "B2022": "MOF_B2022",
           "B2023": "MOF_B2023", "B2027": "MOF_B2027", "TURN": "COCOBOD_TURN", "SIGA": "SIGA_SOR2025"}

# ----------------------------------------------------------------------------------------------
# Variable metadata: name -> (label, unit, [reference keys], note)
# ----------------------------------------------------------------------------------------------
GEO = "Region boundaries: geoBoundaries ADM1 (16 regions); region means computed by the author."
DRY = ("Dry month = monthly rainfall below 100 mm, the threshold for cocoa in Wood and Lass (2001), "
       "as used by Schroth et al. (2017).")
EDD = ("Degree days above 30 C from daily minimum and maximum with a sine curve within the day, "
       "following Schlenker and Roberts (2009).")
TMIN = ("CPC daily minimum is wrong in 2023 over much of Ghana; every 2023 value using the minimum is "
        "missing. 2022 and 2024 read about 0.6-0.7 C low (tmin_quality = caution).")
AREA_W = "Land-area-weighted mean of the regions in the COCOBOD area (land areas from MoFA Facts and Figures 2021)."
RAIN = ["CHIRPS", "CHIRPS_DATA", "GEOB"]
TEMP = ["CPC", "GEOB"]
GMET = ["MOFA_FF2018", "MOFA_FF2019", "MOFA_FF2020", "MOFA_FF2021"]

M = {}


def meta(name, label, unit, refs, note=""):
    assert len(name) <= 32 and re.fullmatch(r"[a-z_][a-z0-9_]*", name), name
    assert len(label) <= 80, (name, len(label))
    for r in refs:
        assert r in REFS, r
    M[name] = (label, unit, refs, note)


# identifiers
meta("region_id", "Region (16 regions since 2019)", "code", ["GSS_3C"], "Codes follow the column order of the 2021 census tables.")
meta("region", "Region name", "text", ["GSS_3C"])
meta("year", "Calendar year", "year", [])
meta("month", "Month (1-12)", "month", [])
meta("area_id", "COCOBOD cocoa area (purchases published for these six)", "code", ["COCOBOD_WEB"],
     "COCOBOD's 'Western North' column covers the whole pre-2019 Western Region; 'Brong Ahafo' covers Bono, Bono East and Ahafo; Oti assumed inside Volta (to confirm with COCOBOD).")
meta("crop_year", "Cocoa crop year (October to September), e.g. 2019/20", "text", ["MOF_B2021"])
meta("crop_year_start", "Calendar year in which the crop year starts (October)", "year", [])
meta("cocoa_region", "Grows cocoa (COCOBOD buys cocoa in the region)", "0/1", ["COCOBOD_WEB"])
# production
meta("cocoa_t", "Cocoa production or purchases, Ghana (tonnes)", "tonnes",
     ["COCOBOD_WEB", "MOF_B2022", "MOF_B2023", "COCOBOD_TURN", "SIGA_SOR2025", "MOF_B2027"],
     "1969/70-2019/20: COCOBOD purchases (graded cocoa bought from farmers). 2020/21 on: government figures; the source of each year is in variables source, source_page and source_url.")
meta("measure", "What cocoa_t measures (production, purchases, output)", "text", [])
meta("source", "Source of this observation (short citation)", "text", [])
meta("source_page", "Page in the source document (PDF page)", "page", [])
meta("source_url", "Link to the source of this observation", "url", [])
meta("purchases_t", "COCOBOD cocoa purchases in the area (tonnes)", "tonnes", ["COCOBOD_WEB"],
     "Graded and sealed cocoa bought from farmers; smuggled beans are not counted. 1976/77 is not in COCOBOD's table.")
meta("purchases_share", "Area share of national COCOBOD purchases (%)", "percent", ["COCOBOD_WEB"])
meta("ln_purchases", "Log of COCOBOD purchases in the area", "log tonnes", ["COCOBOD_WEB"])
meta("tonnes", "Cocoa quantity reported in the document (tonnes)", "tonnes", [], "Source per row in variables doc and page.")
meta("doc", "Document (short citation)", "text", [])
meta("page", "PDF page number", "page", [])
meta("wording", "Wording in the document", "text", [])
# rainfall
meta("rain_total_mm", "Rainfall, annual total (mm)", "mm", RAIN, GEO)
meta("rain_avg_mm", "Rainfall, monthly average in the year (mm)", "mm", RAIN, "Annual total divided by 12. " + GEO)
meta("rain_mm", "Rainfall in the month (mm)", "mm", RAIN, GEO)
meta("dry_months", "Number of dry months in the year (rain < 100 mm)", "months", RAIN + ["WL2001", "SCHROTH2017"], DRY)
meta("very_dry_months", "Number of very dry months in the year (rain < 50 mm)", "months", RAIN, "Stricter cut, for comparison.")
meta("dry_spell_max", "Longest run of consecutive dry months in the year", "months", RAIN + ["WL2001", "SCHROTH2017"], DRY)
meta("dry_months_novmar", "Dry months, November (t-1) to March (t)", "months", RAIN + ["WL2001", "SCHROTH2017"],
     DRY + " The West African dry season crosses the new year; year = year in which it ends.")
meta("dry_month", "Dry month (rain < 100 mm), 1 = yes", "0/1", RAIN + ["WL2001", "SCHROTH2017"], DRY)
meta("rain_cy_mm", "Rainfall, crop-year total, October to September (mm)", "mm", RAIN + ["MOFA_FF2021"], AREA_W)
meta("rain_cy_avg_mm", "Rainfall, monthly average over the crop year (mm)", "mm", RAIN + ["MOFA_FF2021"], "Crop-year total divided by 12. " + AREA_W)
meta("dry_months_cy", "Dry months in the crop year (rain < 100 mm)", "months", RAIN + ["WL2001", "SCHROTH2017"], DRY + " " + AREA_W)
meta("dry_spell_cy", "Longest run of dry months in the crop year", "months", RAIN + ["WL2001", "SCHROTH2017"], DRY)
meta("gmet_rain_mm", "Rainfall, annual total, GMet stations (mm)", "mm", GMET,
     "Ghana Meteorological Agency figures printed in MoFA Facts and Figures, Table 2.9; latest edition used for each year (variable gmet_edition). Central 2020 printed as 30 mm, left missing.")
meta("gmet_edition", "MoFA Facts and Figures edition the GMet value is taken from", "year", [])
meta("gmet_rain_cal_mm", "Rainfall, GMet stations, calendar year the crop year starts (mm)", "mm", GMET,
     "Ghana Meteorological Agency annual rainfall printed in MoFA Facts and Figures, Table 2.9, for the pre-2019 region that matches the COCOBOD area.")
# temperature
meta("tmax_c", "Maximum temperature, mean of daily maximum (C)", "deg C", TEMP, GEO)
meta("tmin_c", "Minimum temperature, mean of daily minimum (C)", "deg C", TEMP, TMIN)
meta("tmean_c", "Mean temperature, (Tmax + Tmin) / 2 (C)", "deg C", TEMP, TMIN)
meta("tmax_highest_c", "Highest daily maximum temperature (C)", "deg C", TEMP, GEO)
meta("hot_days", "Hot days: daily maximum 35 C or above", "days", TEMP, GEO)
meta("hdd30", "Heat degree days above 30 C", "degree days", TEMP + ["SR2009"], EDD + " " + TMIN)
meta("tmin_quality", "Quality of minimum temperature (ok, caution, removed)", "text", TEMP, TMIN)
meta("temp_days_missing", "Days with no CPC temperature data", "days", TEMP, "At most 10 in a year (1985).")
meta("tmax_cy_c", "Maximum temperature, crop-year mean (C)", "deg C", TEMP + ["MOFA_FF2021"], AREA_W)
meta("tmin_cy_c", "Minimum temperature, crop-year mean (C)", "deg C", TEMP + ["MOFA_FF2021"], TMIN)
meta("hdd30_cy", "Heat degree days above 30 C, crop-year total", "degree days", TEMP + ["SR2009", "MOFA_FF2021"], EDD + " " + TMIN)
# drought records
meta("nadmo_drought_records", "NADMO drought records in the region and year", "count", ["NADMO_DI"],
     "Number of DesInventar records coded DROUGHT. 0 = no record, which is not proof of no drought: there is no 2024 record despite the 2024 dry spell. Missing before 2012. One record coded to the old Brong Ahafo region is not assigned.")
# census and land
meta("pop2021", "Population, 2021 census", "persons", ["GSS_3C"], "Vol. 3C, Table 5.1.")
meta("urban_pct", "Urban population share, 2021 (%)", "percent", ["GSS_3C"], "Vol. 3C, Tables 5.1 and 5.2.")
meta("literacy_pct", "Literate, population aged 6+, 2021 (%)", "percent", ["GSS_3D"], "Vol. 3D, Table 5.1.")
meta("tertiary_pct", "Tertiary education, of those aged 3+ ever schooled, 2021 (%)", "percent", ["GSS_3D"],
     "Vol. 3D, Table 5.15. Tertiary = HND, postgraduate certificate or diploma, bachelor's, master's, doctorate.")
meta("agric_emp_pct", "Employed aged 15+ in agriculture, forestry, fishing, 2021 (%)", "percent", ["GSS_3E"], "Vol. 3E, Table 5.11.")
meta("mining_emp_pct", "Employed aged 15+ in mining and quarrying, 2021 (%)", "percent", ["GSS_3E"], "Vol. 3E, Table 5.11.")
for g, lab in [("akan", "Akan"), ("ga_dangme", "Ga-Dangme"), ("ewe", "Ewe"), ("guan", "Guan"), ("gurma", "Gurma"),
               ("mole_dagbani", "Mole-Dagbani"), ("grusi", "Grusi"), ("mande", "Mande"), ("others", "other ethnic groups")]:
    meta(f"eth_{g}_pct", f"Ghanaians who are {lab}, 2021 (%)", "percent", ["GSS_3C"], "Vol. 3C, Table 5.5.")
meta("land_km2", "Land area (square km)", "km2", ["MOFA_FF2021"], "MoFA Facts and Figures 2021, Table 2.3 (source: Ghana Survey Department, 2020).")
meta("pop_density", "Population per square km, 2021", "persons/km2", ["GSS_3C", "MOFA_FF2021"], "pop2021 / land_km2.")
meta("cocoa_area_kha", "Cocoa cropped area, Ghana ('000 ha)", "'000 ha", ["MOFA_FF2021"], "MoFA Facts and Figures 2021, Table 4.2. 2019 not available.")
meta("cocoa_area_land_pct", "Cocoa cropped area as % of Ghana's land area", "percent", ["MOFA_FF2021"], "cocoa_area_kha / land area (Table 2.3).")
# NADMO events
for n, lab, u in [("event", "Event type as coded by NADMO", "text"), ("district", "District", "text"),
                  ("day", "Day of month (0 = not recorded)", "day"), ("place", "Place", "text"),
                  ("deaths", "Deaths", "persons"), ("people_affected", "People affected", "persons"),
                  ("houses_destroyed", "Houses destroyed", "count"), ("houses_damaged", "Houses damaged", "count"),
                  ("crop_ha_damaged", "Crop area damaged (ha)", "ha"), ("loss_ghs", "Loss (Ghana cedis)", "GHS"),
                  ("record_id", "DesInventar record serial", "id"), ("reported_by", "Source named in the record", "text"),
                  ("comment", "NADMO comment", "text"), ("region_nadmo", "Region as entered by NADMO", "text")]:
    meta(n, lab, u, ["NADMO_DI"])


# ----------------------------------------------------------------------------------------------
# Datasets
# ----------------------------------------------------------------------------------------------
def region_year():
    m = monthly_table()
    a = annual_table(m).merge(dry_season(m), on=["region", "year"], how="left")
    a = a.rename(columns={"rain_monthly_avg_mm": "rain_avg_mm", "dry_months_lt100mm": "dry_months",
                          "very_dry_months_lt50mm": "very_dry_months", "longest_dry_spell_months": "dry_spell_max",
                          "nov_mar_dry_months_lt100mm": "dry_months_novmar", "tmax_mean_c": "tmax_c",
                          "tmin_mean_c": "tmin_c", "hot_days_tmax_ge35": "hot_days",
                          "heat_degree_days_above30": "hdd30"})
    nd = pd.read_csv(CLEAN / "nadmo_desinventar_drought_pest.csv", dtype=str)
    nd = nd[(nd.event == "DROUGHT") & nd.region.isin(REGIONS)]
    cnt = nd.groupby(["region", "year"]).size().rename("nadmo_drought_records").reset_index()
    cnt["year"] = cnt.year.astype(int)
    a = a.merge(cnt, on=["region", "year"], how="left")
    a.loc[a.year >= 2012, "nadmo_drought_records"] = a.loc[a.year >= 2012, "nadmo_drought_records"].fillna(0)
    a["region_id"] = a.region.map(REGION_CODE)
    a["area_id"] = a.region.map(AREA_OF)
    a["cocoa_region"] = a.region.isin(AREA_OF).astype(int)
    a["land_km2"] = a.region.map(LAND_KM2)
    cols = ["region_id", "region", "year", "area_id", "cocoa_region", "rain_total_mm", "rain_avg_mm", "dry_months",
            "very_dry_months", "dry_spell_max", "dry_months_novmar", "tmax_c", "tmin_c", "tmean_c",
            "tmax_highest_c", "hot_days", "hdd30", "tmin_quality", "temp_days_missing", "nadmo_drought_records",
            "land_km2"]
    return a[cols].sort_values(["region_id", "year"]), m


def region_month(m):
    m = m.rename(columns={"dry_month_lt100mm": "dry_month", "tmax_mean_c": "tmax_c", "tmin_mean_c": "tmin_c",
                          "hot_days_tmax_ge35": "hot_days", "heat_degree_days_above30": "hdd30"})
    m["region_id"] = m.region.map(REGION_CODE)
    m["area_id"] = m.region.map(AREA_OF)
    cols = ["region_id", "region", "year", "month", "area_id", "rain_mm", "dry_month", "tmax_c", "tmin_c",
            "tmax_highest_c", "hot_days", "hdd30", "temp_days_missing"]
    return m[cols].sort_values(["region_id", "year", "month"])


def area_cropyear(m):
    """COCOBOD area x crop year: purchases and crop-year (October to September) weather."""
    p = pd.read_csv(CLEAN / "cocobod_regional_purchases.csv")
    col_area = {"Western North": 1, "Ashanti": 2, "Brong Ahafo": 3, "Eastern": 4, "Central": 5, "Volta": 6}
    p = p[p.region.isin(col_area)].copy()
    p["area_id"] = p.region.map(col_area)
    p = p.rename(columns={"tonnes": "purchases_t", "start_year": "crop_year_start"})[["area_id", "crop_year", "crop_year_start", "purchases_t"]]
    tot = p.groupby("crop_year_start").purchases_t.transform("sum")
    p["purchases_share"] = 100 * p.purchases_t / tot
    p["ln_purchases"] = np.log(p.purchases_t)
    rows = []
    for aid, regs in enumerate(COCOBOD_AREAS.values(), 1):
        sub = m[m.region.isin(regs)].copy()
        sub["w"] = sub.region.map(LAND_KM2)
        g = []
        for (y, mo), d in sub.groupby(["year", "month"]):
            rec = {"year": y, "month": mo}
            for c in ["rain_mm", "tmax_mean_c", "tmin_mean_c", "heat_degree_days_above30"]:
                rec[c] = (d[c] * d.w).sum() / d.w.sum() if d[c].notna().all() else np.nan
            g.append(rec)
        g = pd.DataFrame(g)
        g["cy"] = np.where(g.month >= 10, g.year, g.year - 1)
        for cy, d in g.sort_values(["year", "month"]).groupby("cy"):
            if len(d) != 12:
                continue
            dry = d.rain_mm < 100
            rows.append(dict(area_id=aid, crop_year_start=int(cy), rain_cy_mm=d.rain_mm.sum(),
                             rain_cy_avg_mm=d.rain_mm.mean(), dry_months_cy=int(dry.sum()),
                             dry_spell_cy=longest_run(dry),
                             tmax_cy_c=d.tmax_mean_c.mean() if d.tmax_mean_c.notna().all() else np.nan,
                             tmin_cy_c=d.tmin_mean_c.mean() if d.tmin_mean_c.notna().all() else np.nan,
                             hdd30_cy=d.heat_degree_days_above30.sum() if d.heat_degree_days_above30.notna().all() else np.nan))
    w = pd.DataFrame(rows)
    out = p.merge(w, on=["area_id", "crop_year_start"], how="outer")
    out["crop_year"] = out.apply(lambda r: r.crop_year if isinstance(r.crop_year, str)
                                 else f"{int(r.crop_year_start)}/{str(int(r.crop_year_start) + 1)[2:]}", axis=1)
    cols = ["area_id", "crop_year", "crop_year_start", "purchases_t", "purchases_share", "ln_purchases",
            "rain_cy_mm", "rain_cy_avg_mm", "dry_months_cy", "dry_spell_cy", "tmax_cy_c", "tmin_cy_c", "hdd30_cy"]
    return out[cols].sort_values(["area_id", "crop_year_start"])


def gmet():
    g = pd.read_csv(CLEAN / "mofa_regional_rainfall_by_edition.csv")
    g = g.sort_values("edition").groupby(["region", "year"]).last().reset_index()
    g.loc[g.flag.notna() & (g.flag != ""), "rain_mm"] = np.nan
    g = g.rename(columns={"rain_mm": "gmet_rain_mm", "edition": "gmet_edition"})
    g["region_id"] = g.region.map({r: i for i, r in enumerate(OLD_REGIONS, 1)})
    return g[["region_id", "region", "year", "gmet_rain_mm", "gmet_edition"]].sort_values(["region_id", "year"])


def capstone_area_10yr(m):
    a = area_cropyear(m)
    a = a[a.crop_year_start.between(2010, 2019)].copy()
    g = gmet()
    g = g[g.region.isin(OLD_TO_AREA)].assign(area_id=lambda d: d.region.map(OLD_TO_AREA))
    g = g.rename(columns={"year": "crop_year_start", "gmet_rain_mm": "gmet_rain_cal_mm"})[["area_id", "crop_year_start", "gmet_rain_cal_mm"]]
    a = a.merge(g, on=["area_id", "crop_year_start"], how="left")
    cols = ["area_id", "crop_year", "crop_year_start", "purchases_t", "purchases_share", "ln_purchases",
            "gmet_rain_cal_mm", "rain_cy_mm", "rain_cy_avg_mm", "dry_months_cy", "dry_spell_cy", "tmax_cy_c",
            "tmin_cy_c", "hdd30_cy"]
    return a[cols].sort_values(["area_id", "crop_year_start"])


def climate_region_10yr(ry):
    cols = ["region_id", "region", "year", "area_id", "cocoa_region", "rain_total_mm", "rain_avg_mm", "dry_months",
            "dry_spell_max", "dry_months_novmar", "tmax_c", "tmin_c", "tmean_c", "hot_days", "hdd30"]
    return ry[ry.year.between(2010, 2019)][cols]


def national_cocoa():
    prod, _ = production_timeline()
    d = json.load(open(ROOT / "handover" / "meeting_followup_content.json"))
    page_of = {(c["year"], c["tonnes"], c["doc"]): c["page"] for c in d["cocoa"]}
    rows = []
    for r in prod:
        ref = "COCOBOD_WEB" if r["source"] == "COCOBOD website" else None
        doc = None
        if ref is None:
            for k, (name, url) in d["docs"].items():
                if r["link"] == url:
                    ref, doc = DOC_REF[k], k
        rows.append(dict(crop_year=r["crop_year"], crop_year_start=r["start"],
                         cocoa_t=r["total"] if r["total"] == r["total"] else np.nan,
                         measure=r["measure"], source=REFS[ref][2] if ref else "",
                         source_page=page_of[(r["crop_year"], r["total"], doc)] if doc else np.nan,
                         source_url=REFS[ref][1] if ref else ""))
    return pd.DataFrame(rows)


def government_figures():
    d = json.load(open(ROOT / "handover" / "meeting_followup_content.json"))
    rows = []
    for c in d["cocoa"]:
        ref = DOC_REF[c["doc"]]
        rows.append(dict(crop_year=c["year"], crop_year_start=int(c["year"][:4]), tonnes=c["tonnes"],
                         measure=c["measure"], doc=REFS[ref][2], page=c["page"] if c["page"] else np.nan,
                         wording=c["wording"], source_url=REFS[ref][1]))
    rows.append(dict(crop_year="2023/24", crop_year_start=2023, tonnes=432145, measure="Production (actual)",
                     doc=REFS["COCOBOD_REFORM"][2], page=np.nan,
                     wording="However, actual production was 432,145 tonnes, a deviation of 45% from the projected output.",
                     source_url=REFS["COCOBOD_REFORM"][1]))
    return pd.DataFrame(rows).sort_values(["crop_year_start", "doc"])


def census():
    c = pd.read_csv(CLEAN / "census2021_region.csv")
    c = c[c.region != "Ghana"].copy()
    ren = {"population_2021": "pop2021", "urban_share_pct": "urban_pct", "literacy_rate_6plus_pct": "literacy_pct",
           "tertiary_share_of_ever_schooled_pct": "tertiary_pct", "agriculture_share_of_employed_pct": "agric_emp_pct",
           "mining_share_of_employed_pct": "mining_emp_pct"}
    for col in list(c.columns):
        if col.startswith("ethnic_"):
            ren[col] = col.replace("ethnic_", "eth_")
    c = c.rename(columns=ren)
    c["region_id"] = c.region.map(REGION_CODE)
    c["area_id"] = c.region.map(AREA_OF)
    c["cocoa_region"] = c.region.isin(AREA_OF).astype(int)
    c["land_km2"] = c.region.map(LAND_KM2)
    c["pop_density"] = (c.pop2021 / c.land_km2).round(1)
    cols = ["region_id", "region", "area_id", "cocoa_region", "pop2021", "land_km2", "pop_density", "urban_pct",
            "literacy_pct", "tertiary_pct", "agric_emp_pct", "mining_emp_pct"] + [k for k in c.columns if k.startswith("eth_")]
    return c[cols].sort_values("region_id")


def nadmo_events():
    n = pd.read_csv(CLEAN / "nadmo_desinventar_drought_pest.csv", dtype=str).fillna("")
    n = n.rename(columns={"serial": "record_id", "region": "region_nadmo", "crop_hectares_damaged": "crop_ha_damaged",
                          "source": "reported_by"})
    for c in ["record_id", "year", "month", "day", "deaths", "people_affected", "houses_destroyed",
              "houses_damaged", "crop_ha_damaged", "loss_ghs"]:
        n[c] = pd.to_numeric(n[c], errors="coerce")
    n["event"] = n.event.str.title()
    return n[["record_id", "event", "region_nadmo", "district", "year", "month", "day", "place", "deaths",
              "people_affected", "houses_destroyed", "houses_damaged", "crop_ha_damaged", "loss_ghs",
              "reported_by", "comment"]]


def cocoa_area_national():
    land = sum(LAND_KM2.values())
    return pd.DataFrame([dict(year=y, cocoa_area_kha=v if v else np.nan,
                              cocoa_area_land_pct=round(100 * v * 1000 / (land * 100), 2) if v else np.nan)
                         for y, v in COCOA_AREA_KHA.items()])


DATASETS = {
    "capstone_area_2010_2019": (capstone_area_10yr, "Capstone analysis file: COCOBOD areas, crop years 2010/11-2019/20",
                                "Six COCOBOD areas x 10 crop years: purchases, GMet rainfall, crop-year rainfall, dry months, temperature, heat degree days. xtset area_id crop_year_start."),
    "climate_region_2010_2019": (None, "Climate variables by region and year, 16 regions, 2010-2019",
                                 "Monthly average rainfall, dry months, max and min temperature, heat degree days (requested 2 Dec 2026)."),
    "cocoa_national_cropyear": (national_cocoa, "Ghana cocoa production by crop year, 1969/70-2025/26",
                                "One row per crop year. Source of each year in variables source, source_page, source_url."),
    "cocoa_government_figures": (government_figures, "Cocoa figures in COCOBOD, MoF and SIGA documents, 2016/17-2025/26",
                                 "Every figure found, with document and page; several per year where sources differ."),
    "cocoa_area_cropyear": (area_cropyear, "COCOBOD area x crop year: purchases and crop-year weather, full period",
                            "Six COCOBOD areas x crop years 1969/70-2025/26 (purchases to 2019/20; weather from 1981/82)."),
    "climate_region_year": (None, "Climate variables by region and year, 16 regions, 1981-2025",
                            "Rainfall (CHIRPS), temperature (NOAA CPC), dry months, heat degree days, NADMO drought records."),
    "climate_region_month": (None, "Rainfall and temperature by region and month, 1981-2026",
                             "Rainfall to October 2026, temperature to December 2025."),
    "gmet_rainfall_oldregion_year": (gmet, "GMet annual rainfall, 10 pre-2019 regions, 2009-2021",
                                     "Ghanaian station rainfall as printed by MoFA. region_id here codes the 10 old regions."),
    "census2021_region": (census, "Regional characteristics, 2021 census and land area, 16 regions",
                          "Cross-section; merge m:1 region_id into the region-year panel."),
    "cocoa_area_national": (cocoa_area_national, "Cocoa cropped area, Ghana, 2012-2021 (MoFA)", "National only."),
    "nadmo_drought_pest_events": (nadmo_events, "NADMO drought and pest records (DesInventar Ghana)",
                                  "Every record coded drought or pest and insect infestation, as entered."),
}


def value_labels(df, name):
    vl = {}
    if "region_id" in df:
        vl["region_id"] = {i: r for i, r in enumerate(OLD_REGIONS if name.startswith("gmet") else REGIONS, 1)}
    if "area_id" in df:
        vl["area_id"] = {i: a for i, a in enumerate(AREAS, 1)}
    if "cocoa_region" in df:
        vl["cocoa_region"] = {0: "No cocoa", 1: "Grows cocoa"}
    if "dry_month" in df:
        vl["dry_month"] = {0: "Not dry", 1: "Dry (<100 mm)"}
    return vl


def stata_text(s):
    return s.replace('"', "'").replace("`", "'").replace("$", "US").replace("\n", " ")


def all_refs():
    """Data, documents and methods (REFS) plus the literature list, one dictionary."""
    out = dict(REFS)
    for g, cit, doi, f, rel in C.LIT:
        url = f"https://doi.org/{doi}"
        if any(url.lower() in v[0].lower() for v in out.values()):
            continue
        key = "LIT_" + re.sub(r"[^A-Za-z0-9]", "", cit.split(",")[0]) + re.search(r"\((\d{4})\)", cit).group(1)
        out[key] = (f"{cit} {url}", url, key)
    return out


def ordered_refs():
    # APA: alphabetical by author; for the same author, (n.d.) before dated works.
    return sorted(all_refs().items(), key=lambda kv: re.sub(r"[^a-z0-9 ]", "", kv[1][0].lower().replace("(n.d.", "(0000")))


def main():
    DATA.mkdir(parents=True, exist_ok=True)
    ry, m = region_year()
    frames = {}
    for name, (fn, label, note) in DATASETS.items():
        if name == "climate_region_year":
            df = ry
        elif name == "climate_region_month":
            df = region_month(m)
        elif name == "climate_region_2010_2019":
            df = climate_region_10yr(ry)
        elif name in ("cocoa_area_cropyear", "capstone_area_2010_2019"):
            df = fn(m)
        else:
            df = fn()
        df = df.reset_index(drop=True)
        for c in df.columns:
            assert c in M, f"no metadata for {name}.{c}"
            if df[c].dtype == object:
                df[c] = df[c].fillna("").astype(str)
        vl = value_labels(df, name)
        for c in ["area_id", "region_id", "cocoa_region", "dry_month"]:
            if c in df:
                df[c] = df[c].astype("float64") if df[c].isna().any() else df[c].astype("int16")
        frames[name] = df
        df.to_stata(DATA / f"{name}.dta", write_index=False, version=118, data_label=label[:80],
                    variable_labels={c: M[c][0] for c in df.columns}, value_labels=vl or None)
        back = pd.read_stata(DATA / f"{name}.dta", convert_categoricals=False)
        assert back.shape == df.shape, name
        print(f"{name}.dta: {df.shape[0]} rows, {df.shape[1]} variables")
    write_do(frames)
    write_codebook(frames)
    write_references()
    write_docx(frames)
    return frames


def write_do(frames):
    L = ["* add_sources.do: attach the source, full reference and link to every variable.",
         "* Generated by stata/build_stata_data.py; do not edit by hand.",
         "* Run once from the repository folder:   do stata/add_sources.do",
         "* Then, for any dataset:   notes   (all notes)   or   char list varname[]",
         "* Emmanuel Adutwum, Economics Capstone, Soka University of America.", "",
         "version 14", "clear all", "set more off",
         "capture log close", 'log using "stata/codebook_log.smcl", replace', ""]
    for name, df in frames.items():
        _, label, note = DATASETS[name]
        L += [f"* ---------------- {name}", f'use "stata/data/{name}.dta", clear',
              f'label data "{stata_text(label)[:80]}"', "notes drop _all",
              f"notes _dta: {stata_text(label)}. {stata_text(note)}",
              "notes _dta: Built by Emmanuel Adutwum from the sources named in each variable's notes; see stata/References.md."]
        if any(v in df.columns for v in ["tmax_c", "tmin_c", "hdd30", "tmax_cy_c"]):
            L.append(f"notes _dta: {stata_text(CPC_ACK)}.")
        for v in df.columns:
            lab, unit, refs, vnote = M[v]
            L.append(f'label variable {v} "{stata_text(lab)}"')
            L.append(f'char {v}[unit] "{stata_text(unit)}"')
            if refs:
                short = "; ".join(REFS[r][2] for r in refs)
                L.append(f"notes {v}: Source: {stata_text(short)}.")
                for r in refs:
                    L.append(f"notes {v}: Reference: {stata_text(REFS[r][0])}")
                L.append(f'char {v}[source] "{stata_text(short)}"')
                L.append(f'char {v}[url] "{stata_text(REFS[refs[0]][1])}"')
            if vnote:
                L.append(f"notes {v}: {stata_text(vnote)}")
        L += ["compress", f'save "stata/data/{name}.dta", replace', "describe", "notes", ""]
    L += ["* Panel setup for the analysis",
          'use "stata/data/capstone_area_2010_2019.dta", clear', "xtset area_id crop_year_start",
          "log close", 'translate "stata/codebook_log.smcl" "stata/codebook_log.pdf", replace']
    text = "\n".join(L) + "\n"
    assert "/*" not in text and " //" not in text and "$" not in text
    (STATA / "add_sources.do").write_text(text)


def write_codebook(frames):
    with open(STATA / "codebook_sources.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["dataset", "variable", "label", "unit", "observations", "non_missing", "first", "last",
                    "source", "note", "reference_keys", "url"])
        for name, df in frames.items():
            tcol = next((c for c in ["year", "crop_year_start"] if c in df), None)
            for v in df.columns:
                lab, unit, refs, note = M[v]
                nm = df[v].replace("", np.nan).notna()
                first = last = ""
                if tcol and nm.any():
                    first, last = int(df.loc[nm, tcol].min()), int(df.loc[nm, tcol].max())
                w.writerow([name, v, lab, unit, len(df), int(nm.sum()), first, last,
                            "; ".join(REFS[r][2] for r in refs), note, ";".join(refs),
                            REFS[refs[0]][1] if refs else ""])


def write_references():
    md = ["# References", "",
          "APA 7th edition. Data sources, documents, methods, software and literature for the capstone. "
          "Journal articles checked against Crossref; government document dates read from the cover page. "
          "Retrieval dates are when the file was downloaded or the page opened.", ""]
    for k, (apa, url, short) in ordered_refs():
        md.append(f"- {apa}")
    md += ["", "## Data acknowledgment", "", CPC_ACK + ".", "",
           "## Where each reference is used", "",
           "See `codebook_sources.csv` (column reference_keys) or, in Stata, `notes varname`."]
    (STATA / "References.md").write_text("\n".join(md) + "\n")


def write_docx(frames):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.shared import Cm, Pt
    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(1.8))
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(10)
    doc.add_heading("Capstone Data in Stata: Codebook and References", 0)
    doc.add_paragraph("Emmanuel Adutwum, Economics Capstone, Soka University of America. Datasets in stata/data/, "
                      "built by stata/build_stata_data.py; sources attached to every variable by stata/add_sources.do.")
    doc.add_heading("Datasets", 1)
    t = doc.add_table(rows=1, cols=4)
    t.style = "Table Grid"
    for j, h in enumerate(["File", "Contents", "Rows", "Variables"]):
        t.rows[0].cells[j].text = h
    for name, df in frames.items():
        c = t.add_row().cells
        c[0].text, c[1].text, c[2].text, c[3].text = (f"{name}.dta", DATASETS[name][1] + ". " + DATASETS[name][2],
                                                      f"{len(df):,}", str(df.shape[1]))
    for name, df in frames.items():
        doc.add_heading(f"{name}.dta", 1)
        t = doc.add_table(rows=1, cols=4)
        t.style = "Table Grid"
        for j, h in enumerate(["Variable", "Label (unit)", "Source", "Note"]):
            t.rows[0].cells[j].text = h
        for v in df.columns:
            lab, unit, refs, note = M[v]
            c = t.add_row().cells
            c[0].text, c[1].text = v, f"{lab} ({unit})"
            c[2].text, c[3].text = "; ".join(REFS[r][2] for r in refs), note
            for cell in c:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(8.5)
    doc.add_heading("References", 1)
    for k, (apa, url, short) in ordered_refs():
        p = doc.add_paragraph(apa)
        p.paragraph_format.left_indent = Cm(1.27)
        p.paragraph_format.first_line_indent = Cm(-1.27)
    doc.add_paragraph(CPC_ACK + ".")
    doc.save(STATA / "Codebook and References - Emmanuel Adutwum.docx")


if __name__ == "__main__":
    main()
