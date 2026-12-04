"""Climate variables by region and year for Professor Mazumder (request of 3 December 2026):
monthly average rainfall, number of dry months, maximum and minimum temperature, and
heat degree days, for the 16 regions and for COCOBOD's six cocoa areas.

Output: handover/Climate Variables by Region and Year - Emmanuel Adutwum.xlsx

Inputs (made by src/weather_chirps.py and src/weather_temperature_region.py):
  data/clean/chirps_region_monthly.csv        CHIRPS v2.0 rainfall, 16 regions, Jan 1981 to Oct 2026
  data/clean/temperature_region_daily.csv.gz  NOAA CPC daily Tmax and Tmin, 16 regions, 1981 to 2025
Nothing is filled or estimated: 2023 minimum-temperature measures stay blank (see data/README.md).

Run from the repository root:
    .venv/bin/python handover/build_climate_variables.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_meeting_followup import CLEAN, sheet  # noqa: E402
from build_climate_cocoa_regions import LAND_KM2  # noqa: E402

OUT = HERE / "Climate Variables by Region and Year - Emmanuel Adutwum.xlsx"
DRY_MM = 100    # cocoa dry month: Wood and Lass (2001), as used by Schroth et al. (2017)
VERY_DRY_MM = 50
TMIN_REMOVED, TMIN_CAUTION = [2023], [2022, 2024]
LAST_RAIN_YEAR = 2025   # 2026 has rainfall only to October

CHIRPS = "https://www.chc.ucsb.edu/data/chirps"
CPC = "https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html"
SCHROTH = "https://doi.org/10.1007/s11027-016-9707-y"
SR2009 = "https://doi.org/10.1073/pnas.0906865106"
MOFA_FF = "https://mofa.gov.gh/site/images/pdf/AGRICULTURE%20IN%20GHANA%20(Facts%20&%20Figures)%202021.pdf"

COCOBOD_AREAS = {
    "Western + Western North": ["Western", "Western North"],
    "Ashanti": ["Ashanti"],
    "Bono + Bono East + Ahafo (COCOBOD Brong Ahafo)": ["Bono", "Bono East", "Ahafo"],
    "Eastern": ["Eastern"],
    "Central": ["Central"],
    "Volta + Oti (COCOBOD Volta)": ["Volta", "Oti"],
}


def longest_run(flags):
    best = cur = 0
    for f in flags:
        cur = cur + 1 if f else 0
        best = max(best, cur)
    return best


def monthly_table():
    r = pd.read_csv(CLEAN / "chirps_region_monthly.csv")[["region", "year", "month", "rain_mm"]]
    d = pd.read_csv(CLEAN / "temperature_region_daily.csv.gz", parse_dates=["date"])
    d["year"], d["month"] = d.date.dt.year, d.date.dt.month
    t = d.groupby(["region", "year", "month"]).agg(
        tmax_mean_c=("tmax_c", "mean"), tmin_mean_c=("tmin_c", "mean"),
        tmax_highest_c=("tmax_c", "max"),
        hot_days_tmax_ge35=("tmax_c", lambda s: int((s >= 35).sum())),
        heat_degree_days_above30=("edd_above30", lambda s: s.sum(min_count=1)),
        temp_days_with_data=("tmax_c", "count")).reset_index()
    m = r.merge(t, on=["region", "year", "month"], how="left")
    days = pd.to_datetime(dict(year=m.year, month=m.month, day=1)).dt.days_in_month
    m["temp_days_missing"] = np.where(m.temp_days_with_data.notna(), days - m.temp_days_with_data, np.nan)
    m = m.drop(columns="temp_days_with_data")
    m["dry_month_lt100mm"] = (m.rain_mm < DRY_MM).astype(int)
    m["very_dry_month_lt50mm"] = (m.rain_mm < VERY_DRY_MM).astype(int)
    return m


def annual_table(m):
    m = m[m.year <= LAST_RAIN_YEAR]
    g = m.sort_values("month").groupby(["region", "year"])
    a = g.agg(rain_total_mm=("rain_mm", "sum"), rain_monthly_avg_mm=("rain_mm", "mean"),
              dry_months_lt100mm=("dry_month_lt100mm", "sum"),
              very_dry_months_lt50mm=("very_dry_month_lt50mm", "sum")).reset_index()
    a["longest_dry_spell_months"] = g.dry_month_lt100mm.apply(longest_run).values
    t = pd.read_csv(CLEAN / "temperature_region_annual.csv")
    t = t.rename(columns={"edd_above30": "heat_degree_days_above30"})
    a = a.merge(t[["region", "year", "tmax_mean_c", "tmin_mean_c", "tmean_c", "tmax_highest_c",
                   "hot_days_tmax_ge35", "heat_degree_days_above30", "days_missing", "tmin_quality"]],
                on=["region", "year"], how="left")
    return a.rename(columns={"days_missing": "temp_days_missing"})


def dry_season(m):
    """Dry months from November to March, the West African dry season, by the year it ends."""
    x = m[m.month.isin([11, 12, 1, 2, 3])].copy()
    x["season_end"] = np.where(x.month >= 11, x.year + 1, x.year)
    g = x.groupby(["region", "season_end"])
    s = g.agg(n=("rain_mm", "count"), nov_mar_rain_mm=("rain_mm", "sum"),
              nov_mar_dry_months_lt100mm=("dry_month_lt100mm", "sum")).reset_index()
    s = s[s.n == 5].drop(columns="n")
    return s.rename(columns={"season_end": "year"})


def cocobod_areas(m):
    """Land-area-weighted averages over the regions in each COCOBOD area, month by month;
    dry months and annual figures are then counted from the area series."""
    rows = []
    for area, regs in COCOBOD_AREAS.items():
        w = pd.Series({r: LAND_KM2[r] for r in regs})
        sub = m[m.region.isin(regs)].copy()
        sub["w"] = sub.region.map(w)
        cols = ["rain_mm", "tmax_mean_c", "tmin_mean_c", "heat_degree_days_above30"]

        def wavg(df):
            out = {}
            for c in cols:
                ok = df[c].notna()
                out[c] = (df.loc[ok, c] * df.loc[ok, "w"]).sum() / df.loc[ok, "w"].sum() if ok.all() else np.nan
            return pd.Series(out)
        mm = sub.groupby(["year", "month"]).apply(wavg, include_groups=False).reset_index()
        mm = mm[mm.year <= LAST_RAIN_YEAR]
        mm["dry"] = mm.rain_mm < DRY_MM
        for y, g in mm.sort_values("month").groupby("year"):
            rows.append(dict(cocobod_area=area, regions=", ".join(regs), year=int(y),
                             rain_total_mm=g.rain_mm.sum(), rain_monthly_avg_mm=g.rain_mm.mean(),
                             dry_months_lt100mm=int(g.dry.sum()),
                             longest_dry_spell_months=longest_run(g.dry),
                             tmax_mean_c=g.tmax_mean_c.mean() if g.tmax_mean_c.notna().all() else np.nan,
                             tmin_mean_c=g.tmin_mean_c.mean() if g.tmin_mean_c.notna().all() else np.nan,
                             heat_degree_days_above30=g.heat_degree_days_above30.sum() if g.heat_degree_days_above30.notna().all() else np.nan))
    return pd.DataFrame(rows).round(2)


def wide(a, col, digits):
    w = a.pivot(index="region", columns="year", values=col).round(digits)
    return [[r] + [None if pd.isna(v) else (int(v) if digits == 0 else float(v)) for v in w.loc[r]] for r in w.index], list(w.columns)


def main():
    m = monthly_table()
    a = annual_table(m)
    s = dry_season(m)
    a = a.merge(s, on=["region", "year"], how="left")
    c = cocobod_areas(m)

    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    lines = [
        "Climate variables by region and year",
        "Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder, 3 December 2026.",
        "",
        "Coverage: Ghana's 16 regions; rainfall 1981 to 2025 (monthly sheet to October 2026); temperature 1981 to 2025.",
        "",
        "Variables",
        "Rainfall total (mm): sum of the 12 monthly totals.",
        "Monthly average rainfall (mm): the year's total divided by 12, that is the mean of the 12 monthly totals.",
        f"Dry months: number of months in the year with less than {DRY_MM} mm of rain. {DRY_MM} mm a month is the threshold used for cocoa (Wood and Lass 2001, used by Schroth et al. 2017, Mitigation and Adaptation Strategies for Global Change 22(6): 903-927, {SCHROTH}).",
        f"Very dry months: months with less than {VERY_DRY_MM} mm, a stricter cut for comparison.",
        "Longest dry spell (months): the longest run of consecutive dry months within the calendar year.",
        "Dry months, November to March: dry months in the dry season ending in that year (for example 2016 = November 2015 to March 2016), because the dry season crosses the new year.",
        "Maximum temperature (C): average of the daily maximum over the year. Minimum temperature (C): average of the daily minimum. Highest maximum: the hottest day of the year.",
        "Hot days: days with a maximum of 35 C or more.",
        f"Heat degree days above 30 C: for each day, the degrees above 30 C times the share of the day spent above 30 C, assuming temperature follows a sine curve between the daily minimum and maximum, summed over the year (Schlenker and Roberts 2009, PNAS 106(37): 15594-15598, {SR2009}). One day at 31 C all day counts 1; a day from 24 C to 34 C counts about 1.1.",
        "",
        "Data quality",
        "2023: the CPC daily minimum is wrong over much of Ghana (10 to 17 C too low for months along the Togo and Burkina Faso borders), so every 2023 value that uses the minimum (minimum temperature, mean temperature, heat degree days) is left blank. 2022 and 2024 minimums read about 0.6 to 0.7 C low and are marked 'caution' (about 4 percent fewer heat degree days). Maximum temperature, hot days and rainfall are not affected.",
        "Temperature days missing: days with no CPC data in that month or year (at most 10 in a year, in 1985). Totals are over the days present.",
        "",
        "Sources",
        f"Rainfall: CHIRPS v2.0, Climate Hazards Center, UC Santa Barbara (international, supplementary), averaged over each region: {CHIRPS}",
        f"Temperature: NOAA Climate Prediction Center, CPC Global Daily Temperature (international, supplementary), averaged over each region: {CPC}",
        "Ghanaian rainfall: the GMet regional series printed by MoFA (10 old regions, 2009 to 2021) is annual only, so dry months cannot be counted from it; it is in the earlier workbook 'Weather by Region - Rainfall and Temperature'. GMet daily station data have been requested.",
        f"COCOBOD areas: regions averaged with land-area weights from MoFA Facts and Figures 2021, Table 2.3 ({MOFA_FF}). These are the six areas for which COCOBOD publishes cocoa purchases.",
        "",
        "Sheets: 'All variables' (one row per region and year), one sheet per variable with regions in rows and years in columns, 'COCOBOD areas', and 'Monthly' (one row per region and month).",
    ]
    for i, t in enumerate(lines, 1):
        cell = ws.cell(i, 1, t)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1 or t in ("Variables", "Data quality", "Sources"):
            cell.font = Font(bold=True, size=13 if i == 1 else 11)
    ws.column_dimensions["A"].width = 150

    cols = ["region", "year", "rain_total_mm", "rain_monthly_avg_mm", "dry_months_lt100mm",
            "very_dry_months_lt50mm", "longest_dry_spell_months", "nov_mar_dry_months_lt100mm",
            "tmax_mean_c", "tmin_mean_c", "tmean_c", "tmax_highest_c", "hot_days_tmax_ge35",
            "heat_degree_days_above30", "tmin_quality", "temp_days_missing"]
    heads = ["Region", "Year", "Rainfall total (mm)", "Monthly average rainfall (mm)", "Dry months (<100 mm)",
             "Very dry months (<50 mm)", "Longest dry spell (months)", "Dry months Nov-Mar (<100 mm)",
             "Max temperature (C)", "Min temperature (C)", "Mean temperature (C)", "Highest max (C)",
             "Hot days (max >= 35 C)", "Heat degree days above 30 C", "Min temperature quality", "Temperature days missing"]
    a = a.sort_values(["region", "year"])
    rows = a[cols].round({"rain_total_mm": 0, "rain_monthly_avg_mm": 1, "tmax_mean_c": 2, "tmin_mean_c": 2,
                          "tmean_c": 2, "tmax_highest_c": 1, "heat_degree_days_above30": 1}).values.tolist()
    sheet(wb, "All variables", heads, rows, [15, 7] + [12] * 14,
          note="One row per region and year, 1981 to 2025. Rainfall: CHIRPS v2.0. Temperature: NOAA CPC. Definitions in 'Read me'. Blank = not available (2023 minimum-based values removed; Nov-Mar dry months start in 1982).")

    for title, col, digits, note in [
        ("Monthly avg rainfall", "rain_monthly_avg_mm", 1, "Monthly average rainfall (mm): the year's total divided by 12. CHIRPS v2.0."),
        ("Dry months", "dry_months_lt100mm", 0, f"Number of months with less than {DRY_MM} mm of rain. CHIRPS v2.0."),
        ("Max temperature", "tmax_mean_c", 2, "Average daily maximum temperature (C). NOAA CPC."),
        ("Min temperature", "tmin_mean_c", 2, "Average daily minimum temperature (C). NOAA CPC. 2023 blank; 2022 and 2024 read about 0.6 to 0.7 C low."),
        ("Heat degree days", "heat_degree_days_above30", 1, "Heat degree days above 30 C, summed over the year. NOAA CPC. 2023 blank; 2022 and 2024 about 4 percent low."),
    ]:
        rws, years = wide(a, col, digits)
        sheet(wb, title, ["Region"] + years, rws, [15] + [7] * len(years), note=note)

    c_cols = ["cocobod_area", "regions", "year", "rain_total_mm", "rain_monthly_avg_mm", "dry_months_lt100mm",
              "longest_dry_spell_months", "tmax_mean_c", "tmin_mean_c", "heat_degree_days_above30"]
    sheet(wb, "COCOBOD areas",
          ["COCOBOD area", "Regions", "Year", "Rainfall total (mm)", "Monthly average rainfall (mm)",
           "Dry months (<100 mm)", "Longest dry spell (months)", "Max temperature (C)", "Min temperature (C)",
           "Heat degree days above 30 C"],
          c[c_cols].values.tolist(), [30, 26, 7] + [12] * 7,
          note="The six areas for which COCOBOD publishes cocoa purchases. Each month's rainfall and temperature is the land-area-weighted mean of the regions in the area; dry months are then counted from that monthly series. Oti is assumed to be inside COCOBOD's Volta figure (to confirm with COCOBOD).")

    mcols = ["region", "year", "month", "rain_mm", "dry_month_lt100mm", "tmax_mean_c", "tmin_mean_c",
             "tmax_highest_c", "hot_days_tmax_ge35", "heat_degree_days_above30", "temp_days_missing"]
    mm = m.sort_values(["region", "year", "month"])[mcols].round(
        {"rain_mm": 1, "tmax_mean_c": 2, "tmin_mean_c": 2, "tmax_highest_c": 1, "heat_degree_days_above30": 2})
    sheet(wb, "Monthly",
          ["Region", "Year", "Month", "Rainfall (mm)", "Dry month (<100 mm) 1 = yes", "Max temperature (C)",
           "Min temperature (C)", "Highest max (C)", "Hot days (max >= 35 C)", "Heat degree days above 30 C",
           "Temperature days missing"],
          mm.values.tolist(), [15, 7, 7] + [12] * 8,
          note="One row per region and month. Rainfall January 1981 to October 2026 (CHIRPS v2.0); temperature to December 2025 (NOAA CPC).")
    wb.save(OUT)

    # Checks printed for the record.
    assert a.groupby("region").size().eq(LAST_RAIN_YEAR - 1980).all()
    print(f"wrote {OUT.name}: {a.region.nunique()} regions, {a.year.min()}-{a.year.max()}, {len(m)} region-months")
    print(a[a.region.isin(["Western North", "Ashanti", "Northern"])].groupby("region")[
        ["rain_monthly_avg_mm", "dry_months_lt100mm", "tmax_mean_c", "tmin_mean_c", "heat_degree_days_above30"]].mean().round(1))
    return a, c


if __name__ == "__main__":
    main()
