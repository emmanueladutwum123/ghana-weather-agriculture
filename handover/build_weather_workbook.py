"""Build the weather workbook for Professor Mazumder: rainfall and temperature by
region and year, with the source link for every sheet.

Output: handover/Weather by Region - Rainfall and Temperature - Emmanuel Adutwum.xlsx

Inputs (all made by the scripts in src/, documented in data/README.md):
  data/clean/mofa_regional_rainfall_by_edition.csv  GMet rainfall printed in MoFA Facts and Figures, Table 2.9
  data/clean/chirps_region_monthly.csv              CHIRPS v2.0 rainfall, 16 regions, monthly
  data/clean/temperature_region_annual.csv          NOAA CPC temperature, 16 regions, annual
  data/clean/cru_national_monthly.csv               CRU TS national series (cross-check)
  data/raw/cckp_era5/*.json                         ERA5 national series (cross-check)
Nothing is filled or estimated: a value missing at the source stays blank.

Run from the repository root:
    .venv/bin/python handover/build_weather_workbook.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
from openpyxl.styles import Alignment, Font

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_meeting_followup import CLEAN, era5_national, sheet  # noqa: E402

OUT = HERE / "Weather by Region - Rainfall and Temperature - Emmanuel Adutwum.xlsx"

MOFA_PAGE = "https://mofa.gov.gh/site/publications/research-reports"
MOFA_PDF = {
    2018: ("https://mofa.gov.gh/site/images/pdf/AGRIC%20IN%20GHANA%20F&F_2018.pdf", 20),
    2019: ("https://mofa.gov.gh/site/images/pdf/2019%20AGRICULTURE%20FACT%20AND%20FIGURES.pdf", 22),
    2020: ("https://mofa.gov.gh/site/images/pdf/2020%20Agriculture%20In%20Ghana%20Facts%20&%20Figures_%20MASTER.pdf", 20),
    2021: ("https://mofa.gov.gh/site/images/pdf/AGRICULTURE%20IN%20GHANA%20(Facts%20&%20Figures)%202021.pdf", 20),
}
GMET_REQUEST = "https://www.meteo.gov.gh/data-request/"
CHIRPS_PAGE = "https://www.chc.ucsb.edu/data/chirps"
CHIRPS_FILES = "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_monthly/tifs/"
CPC_PAGE = "https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html"
CPC_FILES = "https://psl.noaa.gov/thredds/catalog/Datasets/cpc_global_temp/catalog.html"
CCKP_PAGE = "https://climateknowledgeportal.worldbank.org/country/ghana"
CRU_API = ("https://cckpapi.worldbank.org/cckp/v1/cru-x0.5_timeseries_tasmax_timeseries_monthly_1901-2024_mean_"
           "historical_cru_ts4.09_mean/GHA?_format=json")
ERA5_API = ("https://cckpapi.worldbank.org/cckp/v1/era5-x0.25_timeseries_hd35_timeseries_annual_1950-2024_mean_"
            "historical_era5_x0.25_mean/GHA?_format=json")
BOUNDS = "https://www.geoboundaries.org/countryDownloads.html"

# MoFA Facts and Figures 2021, Table 2.9 footnotes (PDF page 20).
OLD_REGION = {
    "Western": ["Western", "Western North"], "Central": ["Central"], "Greater Accra": ["Greater Accra"],
    "Volta": ["Volta", "Oti"], "Eastern": ["Eastern"], "Ashanti": ["Ashanti"],
    "Brong Ahafo": ["Ahafo", "Bono", "Bono East"], "Northern": ["Northern", "North East", "Savannah"],
    "Upper East": ["Upper East"], "Upper West": ["Upper West"],
}
OLD_ORDER = list(OLD_REGION)


def chart(ws, title, ytitle, ncols, nrows, r0=3, anchor=None):
    """Line chart of a wide sheet (years down, regions across) whose header is on row r0."""
    ch = LineChart()
    ch.title, ch.y_axis.title, ch.x_axis.title = title, ytitle, "Year"
    ch.height, ch.width = 9, 22
    ch.add_data(Reference(ws, min_col=2, max_col=ncols, min_row=r0, max_row=r0 + nrows), titles_from_data=True)
    ch.set_categories(Reference(ws, min_col=1, min_row=r0 + 1, max_row=r0 + nrows))
    ws.add_chart(ch, anchor or f"{chr(ord('A') + min(ncols + 1, 25))}{r0}")


def wide(df, value, regions, digits=0):
    w = df.pivot(index="year", columns="region", values=value).reindex(columns=regions).round(digits)
    return w, [(int(y), *v) for y, v in zip(w.index, w.values.tolist())]


def main():
    # GMet rainfall (via MoFA). Editions agree on every overlapping value (checked below), so keep the latest.
    m = pd.read_csv(CLEAN / "mofa_regional_rainfall_by_edition.csv")
    spread = m.groupby(["region", "year"]).rain_mm.nunique()
    assert (spread <= 1).all(), "MoFA editions disagree; show each edition instead"
    gm = m.sort_values("edition").groupby(["region", "year"]).last().reset_index()
    gm.loc[gm.flag.notna(), "rain_mm"] = np.nan  # Central 2020 printed as 30 mm; shown in the long sheet only

    # CHIRPS: annual totals for complete years; old-region totals weighted by grid-cell count.
    c = pd.read_csv(CLEAN / "chirps_region_monthly.csv")
    months = c.groupby("year").month.nunique()
    full = months[months == 12].index
    ca = c[c.year.isin(full)].groupby(["region", "year"]).agg(rain_mm=("rain_mm", "sum"), n_cells=("n_cells", "first")).reset_index()
    new_regions = sorted(ca.region.unique())
    to_old = {n: o for o, ns in OLD_REGION.items() for n in ns}
    assert set(to_old) == set(new_regions)
    co = ca.assign(old=ca.region.map(to_old), x=ca.rain_mm * ca.n_cells).groupby(["old", "year"]).agg(x=("x", "sum"), w=("n_cells", "sum"))
    co = (co.x / co.w).rename("chirps_mm").reset_index().rename(columns={"old": "region"})

    cmp_ = gm.merge(co, on=["region", "year"], how="left")
    corr = cmp_.dropna(subset=["rain_mm", "chirps_mm"]).groupby("region").apply(lambda d: d.rain_mm.corr(d.chirps_mm), include_groups=False)
    ratio = cmp_.dropna(subset=["rain_mm", "chirps_mm"]).groupby("region").apply(lambda d: d.rain_mm.mean() / d.chirps_mm.mean(), include_groups=False)

    t = pd.read_csv(CLEAN / "temperature_region_annual.csv")
    cru = pd.read_csv(CLEAN / "cru_national_monthly.csv")
    g = cru.groupby("year").agg(n=("month", "size"), rain=("rain_mm", "sum"), tmax=("tmax_c", "mean"), tmean=("tmean_c", "mean"))
    g = g[g.n == 12].drop(columns="n")
    nat = (pd.DataFrame({"chirps_rain": ca.assign(x=ca.rain_mm * ca.n_cells).groupby("year").x.sum()
                                        / ca.groupby("year").n_cells.sum(),
                         "cpc_tmax": t.groupby("year").tmax_mean_c.mean(),
                         "cpc_hot": t.groupby("year").hot_days_tmax_ge35.mean()})
           .join(g, how="outer").join(era5_national(), how="outer"))
    nat = nat.loc[1981:2025].round(2)

    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    readme = [
        "Weather in Ghana by region and year: rainfall and temperature",
        "Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder.",
        "",
        "What this file contains",
        "Rainfall and temperature for each region of Ghana and every year available. Every sheet names its source in "
        "its first row, and the 'Sources' sheet gives each source's website, the direct link to the file used and how "
        "to download it. Ghanaian sources come first; the international sources fill the years and measures that no "
        "Ghanaian institution publishes, and are labelled as such.",
        "",
        "Rainfall",
        "1. 'Rainfall - GMet (Ghana)': annual rainfall in the 10 regions as they were before 2019, 2009 to 2021, from the "
        "Ghana Meteorological Agency, as printed in the Ministry of Food and Agriculture's 'Agriculture in Ghana: Facts "
        "and Figures' (Table 2.9). This is the only Ghanaian rainfall table by region and year that can be downloaded. "
        "MoFA says which new regions each old one covers (sheet 'Old and new regions').",
        "2. 'Rainfall - CHIRPS (16 regions)': annual rainfall in each of the 16 current regions, 1981 to 2025, from CHIRPS "
        "(Climate Hazards Center, University of California, Santa Barbara), which combines satellite images with rain "
        "gauge records. 'Rainfall - CHIRPS monthly' has every month from January 1981 to October 2026.",
        "3. 'Rainfall - GMet vs CHIRPS' puts the two side by side for the 10 old regions, 2009 to 2021. Their average "
        f"levels are close (GMet is {ratio.min():.2f} to {ratio.max():.2f} times CHIRPS), but year to year they agree well "
        f"only in some regions: the correlation is {corr['Western']:.2f} in Western, {corr['Eastern']:.2f} in Eastern and "
        f"{corr['Greater Accra']:.2f} in Greater Accra, but {corr['Ashanti']:.2f} in Ashanti, {corr['Volta']:.2f} in Volta "
        f"and {corr['Brong Ahafo']:.2f} in Brong Ahafo. GMet's figure for a region comes from weather stations, likely one "
        "main station, while CHIRPS averages the whole region, and the large old regions (Brong Ahafo now covers three "
        "regions) differ most. Some single years are far apart: Brong Ahafo 2013 is 1,814 mm in GMet and 902 mm in "
        "CHIRPS; I checked the MoFA PDF and 1,814 is what is printed. I have not changed either source.",
        "",
        "Temperature",
        "4. No Ghanaian institution publishes temperature by region and year for download. MoFA's Facts and Figures "
        "(2019 edition, PDF page 21) states only that annual average temperatures range from 26.1 C near the coast to "
        "28.9 C in the far north. GMet supplies station records on request; my request is drafted. Until it arrives, "
        "the temperature sheets use NOAA's CPC Global Daily Temperature, which is built from daily weather-station "
        "reports (Ghana's synoptic stations among them) on a half-degree grid (about 55 km). Each region's value is "
        "the area-weighted average of the grid cells covering it.",
        "5. 'Temperature by region-year' has every measure for the 16 regions, 1981 to 2025. 'Mean daily max by region', "
        "'Hot days by region' and 'Extreme heat by region' show one measure each, years down and regions across.",
        "",
        "Definitions",
        "Rainfall: total for the calendar year, in millimetres.",
        "Mean daily maximum: the average of each day's highest temperature over the year, C.",
        "Hot days: days whose maximum temperature reached 35 C or more. Very hot days: 40 C or more. Warm nights: days "
        "whose minimum was 25 C or more.",
        "Extreme degree days above 30 C: how far and for how long temperature went above 30 C in the year; one degree "
        "above 30 C for a whole day counts as 1 (Schlenker and Roberts 2009, PNAS 106(37): 15594-15598).",
        "",
        "Problems in the data, and what I did",
        "MoFA prints Central Region rainfall for 2020 as 30 mm in both the 2020 and 2021 editions, which cannot be an "
        "annual total. It is left blank in the GMet sheet and shown as printed in 'Rainfall - GMet as printed'.",
        "CPC's daily minimum temperature is wrong in 2023 over much of Ghana (parts of Oti, Volta and the north read "
        "10 to 17 C below normal for months, while CRU station data show 2023 slightly warmer than normal). Every 2023 "
        "value that uses the minimum (mean temperature, mean minimum, warm nights, extreme degree days) is blank; "
        "nothing is put in its place. In 2022 and 2024 the minimum reads about 0.6 to 0.7 C below CRU, which lowers "
        "extreme degree days by about 4 percent; those rows are marked 'caution'. Maximum temperature and hot days "
        "are complete for every year.",
        "Cross-check: 'National cross-check' compares the regional averages with two series for Ghana as a whole, CRU "
        "and ERA5, from the World Bank Climate Change Knowledge Portal.",
        "",
        "All links were tested on 29 November 2026. The one exception is the World Bank portal page "
        "(climateknowledgeportal.worldbank.org), which refuses automated checks, so I could not test it; the World Bank "
        "data links listed next to it, which return the same series, were tested.",
    ]
    heads = {"What this file contains", "Rainfall", "Temperature", "Definitions", "Problems in the data, and what I did"}
    for i, line in enumerate(readme, 1):
        cell = ws.cell(i, 1, line)
        cell.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1 or line in heads:
            cell.font = Font(bold=True, size=13 if i == 1 else 11)
    ws.column_dimensions["A"].width = 120

    src_g = "Source: Ghana Meteorological Agency, as printed in MoFA SRID, Agriculture in Ghana: Facts and Figures, Table 2.9."
    w, rows = wide(gm, "rain_mm", OLD_ORDER)
    sheet(wb, "Rainfall - GMet (Ghana)", ["Year"] + OLD_ORDER, rows, [7] + [12] * 10,
          note=f"Annual rainfall (mm) in the 10 pre-2019 regions. {src_g} Each year is taken from the latest edition "
               f"that prints it; the editions agree wherever they overlap (links on 'Sources'). Central 2020 is blank: MoFA prints 30 mm.")
    chart(wb["Rainfall - GMet (Ghana)"], "Annual rainfall by region, GMet", "mm", 11, len(rows))

    long_rows = [(r.region, int(r.year), r.rain_mm, int(r.edition), int(MOFA_PDF[r.edition][1]),
                  r.flag if isinstance(r.flag, str) else "", MOFA_PDF[r.edition][0])
                 for r in m.sort_values(["region", "year", "edition"]).itertuples()]
    sheet(wb, "Rainfall - GMet as printed", ["Region", "Year", "Rainfall (mm)", "MoFA edition", "PDF page", "Note", "Link to PDF"],
          long_rows, [14, 7, 12, 10, 8, 34, 70],
          note=f"Every value exactly as printed in each edition of MoFA Facts and Figures (Table 2.9). {src_g}")

    w, rows = wide(ca, "rain_mm", new_regions)
    sheet(wb, "Rainfall - CHIRPS (16 regions)", ["Year"] + new_regions, rows, [7] + [11] * 16,
          note=f"Annual rainfall (mm), 1981 to 2025, average over each region. Source (international): CHIRPS v2.0, "
               f"Climate Hazards Center, UC Santa Barbara ({CHIRPS_PAGE}); monthly files: {CHIRPS_FILES}")
    cm = c.sort_values(["region", "year", "month"])
    sheet(wb, "Rainfall - CHIRPS monthly", ["Region", "Year", "Month", "Rainfall (mm)"],
          [(r.region, int(r.year), int(r.month), round(r.rain_mm, 1)) for r in cm.itertuples()], [14, 7, 7, 12],
          note=f"Monthly rainfall (mm), January 1981 to October 2026. Source: CHIRPS v2.0 ({CHIRPS_FILES}). The "
               "latest one or two months may still be revised by the Climate Hazards Center.")

    rows = [(r.region, int(r.year), r.rain_mm, round(r.chirps_mm, 0) if pd.notna(r.chirps_mm) else None)
            for r in cmp_.assign(o=cmp_.region.map(OLD_ORDER.index)).sort_values(["o", "year"]).itertuples()]
    rows += [("", None, None, None), ("Region", "Correlation 2009-2021", "GMet / CHIRPS (average level)", None)]
    rows += [(r, round(corr[r], 2), round(ratio[r], 2), None) for r in OLD_ORDER]
    sheet(wb, "Rainfall - GMet vs CHIRPS", ["Region (pre-2019)", "Year", "GMet (mm)", "CHIRPS (mm)"], rows, [18, 20, 26, 14],
          note="The same 10 regions in both sources. CHIRPS values for an old region are the average over the new "
               "regions it covers (sheet 'Old and new regions'). GMet measures at weather stations; CHIRPS averages the "
               "whole region. The table at the bottom gives the year-to-year correlation and the ratio of average levels. "
               "Both sources are shown as published; where they differ, neither has been changed.")

    sheet(wb, "Old and new regions", ["Region before 2019 (GMet, MoFA)", "Regions today (CHIRPS, CPC)"],
          [(o, ", ".join(n)) for o, n in OLD_REGION.items()], [30, 50],
          note=f"Ghana went from 10 to 16 regions in 2018-2019. Mapping as stated in the footnotes to Table 2.9 of MoFA "
               f"Facts and Figures 2021 (PDF page 20): {MOFA_PDF[2021][0]}")

    cols = ["region", "year", "tmean_c", "tmax_mean_c", "tmin_mean_c", "tmax_highest_c", "hot_days_tmax_ge35",
            "hot_days_tmax_ge40", "warm_nights_tmin_ge25", "edd_above30", "tmax_anom_c", "days_missing", "tmin_quality"]
    names = ["Region", "Year", "Mean temperature (C)", "Mean daily maximum (C)", "Mean daily minimum (C)",
             "Hottest day (C)", "Hot days (max >= 35 C)", "Very hot days (max >= 40 C)", "Warm nights (min >= 25 C)",
             "Extreme degree days above 30 C", "Mean daily max minus 1991-2020 average (C)", "Days with no data",
             "Minimum temperature quality"]
    src_t = f"Source (international): NOAA CPC Global Daily Temperature ({CPC_PAGE})."
    sheet(wb, "Temperature by region-year", names, t[cols].itertuples(index=False, name=None), [14, 7] + [13] * 11,
          note=f"One row per region and year, 1981 to 2025. {src_t} Blank 2023 cells: CPC's minimum temperature is wrong "
               "that year; 'caution' marks 2022 and 2024 (see 'Read me').")
    for title, col, note, d in [
        ("Mean daily max by region", "tmax_mean_c", "Average daily maximum temperature in the year, C.", 1),
        ("Hot days by region", "hot_days_tmax_ge35", "Days in the year with a maximum of 35 C or more.", 0),
        ("Extreme heat by region", "edd_above30", "Extreme degree days above 30 C. 2023 is blank (bad minimum "
         "temperature); 2022 and 2024 may be about 4 percent low.", 0),
    ]:
        _, rows = wide(t, col, new_regions, d)
        sheet(wb, title, ["Year"] + new_regions, rows, [7] + [11] * 16, note=f"{note} {src_t}")
        if col == "tmax_mean_c":
            chart(wb[title], "Mean daily maximum temperature by region", "C", 17, len(rows))

    sheet(wb, "National cross-check",
          ["Year", "Rainfall, CHIRPS (mm)", "Rainfall, CRU (mm)", "Mean daily max, CPC (C)", "Mean daily max, CRU (C)",
           "Mean daily max, ERA5 (C)", "Hot days, CPC", "Hot days, ERA5"],
          [(int(y), r.chirps_rain, r.rain, r.cpc_tmax, r.tmax, r.era5_tmax_mean_c, r.cpc_hot, r.era5_hot_days_ge35)
           for y, r in nat.iterrows()], [7] + [15] * 7,
          note=f"Ghana as a whole. CHIRPS rainfall is averaged over the country; CPC values are the average of the 16 "
               f"regions. CRU TS 4.09 and ERA5 come from the World Bank Climate Change Knowledge Portal ({CCKP_PAGE}), "
               f"which gives national series only, to 2024.")

    S = [("Rainfall - GMet (Ghana), Rainfall - GMet as printed, Old and new regions",
          f"Ghana Meteorological Agency (GMet), annual regional rainfall, printed in Ministry of Food and Agriculture, "
          f"SRID, 'Agriculture in Ghana: Facts and Figures' {e} edition, Table 2.9, PDF page {pg}",
          MOFA_PAGE, u,
          "Open the MoFA Research Reports page and choose 'Agriculture in Ghana: Facts and Figures', or use the "
          f"direct link. Table 2.9 is on PDF page {pg}." + (" The footnotes give the old-to-new region mapping." if e == 2021 else ""))
         for e, (u, pg) in sorted(MOFA_PDF.items(), reverse=True)]
    S += [
        ("(not yet received)", "Ghana Meteorological Agency, station data request form", GMET_REQUEST, "",
         "Daily station rainfall and temperature are supplied on request through this form; my request is drafted."),
        ("Rainfall - CHIRPS (16 regions), Rainfall - CHIRPS monthly",
         "Climate Hazards Center, UC Santa Barbara, CHIRPS v2.0 (Funk et al. 2015, Scientific Data 2: 150066)",
         CHIRPS_PAGE, CHIRPS_FILES,
         "One GeoTIFF per month (chirps-v2.0.YYYY.MM.tif.gz) in the Africa monthly folder. I averaged the grid cells "
         "inside each region's boundary."),
        ("Temperature sheets", "NOAA Climate Prediction Center, CPC Global Daily Temperature (Tmax, Tmin), via NOAA PSL",
         CPC_PAGE, CPC_FILES,
         "Files tmax.YYYY.nc and tmin.YYYY.nc, one per year. I read a box around Ghana through the OPeNDAP link on the "
         "file page and averaged the grid cells over each region, weighted by area."),
        ("National cross-check", "World Bank Climate Change Knowledge Portal, CRU TS 4.09 for Ghana (rainfall and "
         "maximum temperature)", CCKP_PAGE, CRU_API,
         "On the Ghana page choose 'Climate Data: Historical'. The direct link returns the series as JSON (shown for "
         "maximum temperature, code tasmax; rainfall is pr)."),
        ("National cross-check", "World Bank Climate Change Knowledge Portal, ERA5 for Ghana (hot days, maximum "
         "temperature)", CCKP_PAGE, ERA5_API,
         "Same page. The direct link returns ERA5 hot days (code hd35) as JSON; maximum temperature is tasmax."),
        ("All sheets with 16 regions", "geoBoundaries, Ghana ADM1 region boundaries (Runfola et al. 2020, PLoS ONE "
         "15(4): e0231866)", BOUNDS, "", "Search 'Ghana', take ADM1. Used to decide which grid cells fall in each region."),
    ]
    sheet(wb, "Sources", ["Sheet", "Source", "Website", "Direct link to the data used", "How to download it"],
          S, [34, 50, 48, 70, 70])
    wb.save(OUT)
    print(f"Wrote {OUT.name}")
    print("GMet vs CHIRPS correlation by region:\n", corr.round(2).to_string())
    print("ratio GMet/CHIRPS:\n", ratio.round(2).to_string())


if __name__ == "__main__":
    main()
