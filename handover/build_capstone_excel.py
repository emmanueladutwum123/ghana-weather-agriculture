"""Short capstone workbook, 2010/11 to 2019/20, with the source of every sheet and a full
APA reference list.

Output: handover/Capstone Data 2010-2020 - Emmanuel Adutwum.xlsx
Inputs: stata/data/*.dta (built by stata/build_stata_data.py), stata/references.py and
handover/climate_cocoa_regions_content.py. Same numbers as the Stata files.

Run from the repository root:
    .venv/bin/python stata/build_stata_data.py
    .venv/bin/python handover/build_capstone_excel.py
"""
import re
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "stata"))
sys.path.insert(0, str(ROOT / "handover"))
from references import CPC_ACK, REFS  # noqa: E402
import climate_cocoa_regions_content as C  # noqa: E402

OUT = ROOT / "handover" / "Capstone Data 2010-2020 - Emmanuel Adutwum.xlsx"
DTA = ROOT / "stata" / "data"
AREAS = ["Western + Western North", "Ashanti", "Bono + Bono East + Ahafo", "Eastern", "Central", "Volta + Oti"]
HEAD, FILL = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="1F4E78")
WRAP = Alignment(wrap_text=True, vertical="top")
USED = set()


def cite(*keys):
    USED.update(keys)
    return "; ".join(REFS[k][2] for k in keys)


def sheet(wb, title, header, rows, widths, source):
    ws = wb.create_sheet(title)
    ws.cell(1, 1, title).font = Font(bold=True, size=12)
    c = ws.cell(2, 1, "Source: " + source)
    c.alignment = WRAP
    ws.merge_cells(start_row=2, start_column=1, end_row=2, end_column=len(header))
    ws.row_dimensions[2].height = 15 * max(2, len(source) // 120 + 1)
    for j, h in enumerate(header, 1):
        c = ws.cell(4, j, h)
        c.font, c.fill, c.alignment = HEAD, FILL, WRAP
    for i, row in enumerate(rows, 5):
        for j, v in enumerate(row, 1):
            if isinstance(v, float) and v != v:
                v = None
            c = ws.cell(i, j, v)
            c.alignment = WRAP
            if isinstance(v, str) and v.startswith("http"):
                c.hyperlink, c.font = v, Font(color="0563C1", underline="single")
            elif isinstance(v, float):
                c.number_format = "#,##0" if abs(v) >= 1000 else "0.0"
            elif isinstance(v, int) and abs(v) >= 1000 and j > 1:
                c.number_format = "#,##0"
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = "A5"
    return ws


def main():
    area = pd.read_stata(DTA / "capstone_area_2010_2019.dta", convert_categoricals=False)
    clim = pd.read_stata(DTA / "climate_region_2010_2019.dta", convert_categoricals=False)
    gmet = pd.read_stata(DTA / "gmet_rainfall_oldregion_year.dta", convert_categoricals=False)
    cen = pd.read_stata(DTA / "census2021_region.dta", convert_categoricals=False)
    nat = pd.read_stata(DTA / "cocoa_national_cropyear.dta", convert_categoricals=False)

    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    lines = [
        ("Capstone data, 2010/11 to 2019/20: cocoa production, weather and regional characteristics", True),
        ("Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder, December 2026.", False),
        ("", False),
        ("Ten crop years, 2010/11 to 2019/20, the latest decade for which the Ghana Cocoa Board (COCOBOD) publishes purchases by region. The same data are in Stata (stata/data/capstone_area_2010_2019.dta and climate_region_2010_2019.dta), where every variable carries its source.", False),
        ("", False),
        ("Sheets", True),
        ("1 Production: COCOBOD cocoa purchases by area and crop year, with the national total.", False),
        ("2 Weather by area: rainfall (Ghana Meteorological Agency and CHIRPS), monthly average rainfall, dry months, maximum and minimum temperature, heat degree days, by COCOBOD area and crop year.", False),
        ("3 Climate by region: the same climate variables for all 16 regions, 2010 to 2019 (requested 2 December 2026).", False),
        ("4 GMet rainfall: Ghana Meteorological Agency annual rainfall for the 10 pre-2019 regions, 2010 to 2019.", False),
        ("5 Regions: 2021 census characteristics and land area for the 16 regions, and which regions grow cocoa.", False),
        ("6 Farmers: key facts on the incomes, poverty, credit and market access of cocoa farmers, with sources.", False),
        ("7 News: what officials and farmers said about weather and cocoa (exact quotes).", False),
        ("8 Programmes: government cocoa programmes and how the cocoa price is set.", False),
        ("9 References: every source in this workbook, APA 7th edition.", False),
        ("", False),
        ("Definitions", True),
        ("Crop year: October to September (for example 2019/20 = October 2019 to September 2020).", False),
        ("Monthly average rainfall: rainfall over the crop year (or calendar year in sheet 3) divided by 12.", False),
        ("Dry month: a month with less than 100 mm of rain, the threshold used for cocoa (Wood and Lass, 2001; Schroth et al., 2017).", False),
        ("Heat degree days above 30 °C: degrees above 30 °C summed over the days of the year, from daily minimum and maximum temperature (Schlenker and Roberts, 2009).", False),
        ("COCOBOD areas: COCOBOD publishes six areas. 'Western + Western North' is its column labelled Western North, which covers the whole pre-2019 Western Region; 'Bono + Bono East + Ahafo' is its Brong Ahafo column; Oti is assumed to be inside Volta. Weather for an area is the land-area-weighted mean of its regions.", False),
        ("", False),
        ("Rules: values are copied from the source or computed as stated. Nothing is filled in or estimated; a blank cell means the source has no value.", False),
        (CPC_ACK + ".", False),
    ]
    for i, (t, bold) in enumerate(lines, 1):
        c = ws.cell(i, 1, t)
        c.alignment = WRAP
        if bold:
            c.font = Font(bold=True, size=13 if i == 1 else 11)
    ws.column_dimensions["A"].width = 140
    USED.update(["WL2001", "SCHROTH2017", "SR2009", "CPC"])

    # 1 Production
    piv = area.pivot(index=["crop_year", "crop_year_start"], columns="area_id", values="purchases_t").reset_index()
    rows = []
    for _, r in piv.sort_values("crop_year_start").iterrows():
        vals = [float(r[i]) for i in range(1, 7)]
        rows.append([r.crop_year] + vals + [sum(vals)])
    later = nat[nat.crop_year_start >= 2020]
    sheet(wb, "1 Production", ["Crop year"] + [f"{a} (t)" for a in AREAS] + ["Total (t)"], rows, [11] + [16] * 7,
          cite("COCOBOD_WEB") + ". Purchases are graded cocoa bought from farmers; smuggled cocoa is not counted. "
          "For later years COCOBOD publishes only national figures: " +
          "; ".join(f"{r.crop_year} {r.cocoa_t:,.0f} t ({r.source}, p. {int(r.source_page)})" for r in later.itertuples()) + ".")
    USED.update(["MOF_B2022", "MOF_B2023", "COCOBOD_TURN", "SIGA_SOR2025", "MOF_B2027"])

    # 2 Weather by area
    rows = [[AREAS[int(r.area_id) - 1], r.crop_year, r.purchases_t, r.gmet_rain_cal_mm, r.rain_cy_mm, r.rain_cy_avg_mm,
             int(r.dry_months_cy), int(r.dry_spell_cy), r.tmax_cy_c, r.tmin_cy_c, r.hdd30_cy]
            for r in area.sort_values(["area_id", "crop_year_start"]).itertuples()]
    sheet(wb, "2 Weather by area",
          ["COCOBOD area", "Crop year", "Purchases (t)", "GMet rainfall, calendar year (mm)", "CHIRPS rainfall, crop year (mm)",
           "Monthly average rainfall (mm)", "Dry months (<100 mm)", "Longest dry spell (months)", "Max temperature (°C)",
           "Min temperature (°C)", "Heat degree days >30 °C"],
          rows, [26, 10, 13, 14, 14, 13, 11, 11, 12, 12, 12],
          "Purchases: " + cite("COCOBOD_WEB") + ". GMet rainfall (Ghanaian, calendar year in which the crop year starts, pre-2019 region matching the area): "
          + cite("MOFA_FF2018", "MOFA_FF2019", "MOFA_FF2020", "MOFA_FF2021") + ", Table 2.9. Crop-year rainfall and dry months: "
          + cite("CHIRPS", "CHIRPS_DATA") + ". Temperature and heat degree days: " + cite("CPC", "SR2009")
          + ". Region outlines: " + cite("GEOB") + ". Area means weighted by land area (" + cite("MOFA_FF2021") + ", Table 2.3).")

    # 3 Climate by region
    rows = [[r.region, int(r.year), "Yes" if r.cocoa_region == 1 else "No", r.rain_total_mm, r.rain_avg_mm, int(r.dry_months),
             int(r.dry_spell_max), r.tmax_c, r.tmin_c, int(r.hot_days), r.hdd30]
            for r in clim.sort_values(["region_id", "year"]).itertuples()]
    sheet(wb, "3 Climate by region",
          ["Region", "Year", "Grows cocoa", "Rainfall (mm)", "Monthly average rainfall (mm)", "Dry months (<100 mm)",
           "Longest dry spell (months)", "Max temperature (°C)", "Min temperature (°C)", "Hot days (max >= 35 °C)",
           "Heat degree days >30 °C"],
          rows, [15, 7, 10, 12, 13, 11, 11, 12, 12, 11, 12],
          "Rainfall: " + cite("CHIRPS", "CHIRPS_DATA") + ". Temperature: " + cite("CPC") + ". Heat degree days: " + cite("SR2009")
          + ". Dry months: " + cite("WL2001", "SCHROTH2017") + ". Region outlines: " + cite("GEOB") + ". Calendar years.")

    # 4 GMet rainfall
    g = gmet[gmet.year.between(2010, 2019)].pivot(index="region", columns="year", values="gmet_rain_mm")
    order = ["Western", "Ashanti", "Brong Ahafo", "Eastern", "Central", "Volta", "Greater Accra", "Northern", "Upper East", "Upper West"]
    rows = [[r] + [None if pd.isna(v) else float(v) for v in g.loc[r]] for r in order]
    sheet(wb, "4 GMet rainfall", ["Region (pre-2019)"] + [int(y) for y in g.columns], rows, [18] + [9] * len(g.columns),
          "Ghana Meteorological Agency annual rainfall (mm) as printed in " + cite("MOFA_FF2018", "MOFA_FF2019", "MOFA_FF2020", "MOFA_FF2021")
          + ", Table 2.9 (latest edition for each year). Ghanaian source; annual only, so dry months cannot be counted from it.")

    # 5 Regions
    rows = [[r.region, "Yes" if r.cocoa_region == 1 else "No", AREAS[int(r.area_id) - 1] if r.area_id == r.area_id else "",
             int(r.pop2021), int(r.land_km2), r.pop_density, r.urban_pct, r.literacy_pct, r.agric_emp_pct, r.mining_emp_pct,
             r.eth_akan_pct, r.eth_mole_dagbani_pct, r.eth_ewe_pct]
            for r in cen.sort_values("region_id").itertuples()]
    sheet(wb, "5 Regions",
          ["Region", "Grows cocoa", "COCOBOD area", "Population 2021", "Land (km²)", "People per km²", "Urban (%)",
           "Literate, 6+ (%)", "Workers in agriculture (%)", "Workers in mining (%)", "Akan (%)", "Mole-Dagbani (%)", "Ewe (%)"],
          rows, [15, 10, 24, 13, 10, 10, 9, 10, 12, 11, 9, 11, 9],
          "Population and urban share: " + cite("GSS_3C") + ", Tables 5.1-5.2; ethnic groups: Table 5.5. Literacy: " + cite("GSS_3D")
          + ", Table 5.1. Employment: " + cite("GSS_3E") + ", Table 5.11. Land area: " + cite("MOFA_FF2021")
          + ", Table 2.3. Cocoa regions: " + cite("COCOBOD_WEB") + ". Oti: COCOBOD buys cocoa there (Ghana News Agency, 12 Nov 2025).")

    # 6 Farmers
    facts = [
        ("Income", "Typical male-headed cocoa household earns GHS 10,180 (USD 2,288) a year; the Living Income Benchmark is GHS 21,100 (USD 4,742). Only 9.4% reach it. Data collected November 2016 to March 2017.", "TYSZLER2018"),
        ("Living income benchmark", "Benchmark for rural cocoa areas of Ashanti, Central, Eastern and Western regions.", "SMITH2018"),
        ("Poverty", "Across six data sets from Côte d'Ivoire and Ghana, 30-58% of cocoa households earn a gross income below the World Bank extreme poverty line and 73-90% do not earn a living income. Poorer households have lower yields, more members and less land.", "VANVLIET2021"),
        ("Yields", "Current yields are around 300 kg per hectare; at 600 kg/ha the share below the extreme poverty line falls to 7-11%.", "VANVLIET2021"),
        ("Credit", "Only 33.3% of 384 cocoa-farming households had credit for production; cooperative unions were the main lender. Credit raised yield and net income.", "BOANSI2024"),
        ("Poverty factors", "In a census of 386 cocoa households (Chorichori), access to healthcare, farm inputs, credit, household size and the age of the household head were linked to poverty.", "AGYEMANBOATEN2024"),
        ("Roads and market access", "Amenfi West (Western Region): about 5,000 bags of cocoa trapped in 2017 by bad roads; only 8.7% of the district's roads are tarred.", "NEWS_ROADS2018"),
        ("Price", "The government sets one national farmgate price. For 2025/26 it was GHS 51,660 per tonne from 7 August 2025, 70% of a US$7,200 FOB price.", "COCOBOD_PRICE2025"),
        ("Price law", "The Ghana Cocoa Board Act, 2026, guarantees farmers at least 70% of the FOB price.", "NEWS_BILL2026"),
        ("Farm-level data", "Ghana Census of Agriculture 2017/18: holders, land parcels and crops; microdata on request.", "GCA2018"),
        ("Farm-level data", "Ghana Living Standards Survey Round 7 (2016/17): household agriculture, land and income; microdata on request.", "GSS_GLSS7"),
        ("Income data", "Annual Household Income and Expenditure Survey 2022-2024: household income and spending by region.", "GSS_AHIES"),
    ]
    sheet(wb, "6 Farmers", ["Topic", "Fact", "Source", "Link"],
          [[t, f, cite(k), REFS[k][1]] for t, f, k in facts], [20, 90, 40, 45],
          "Each row gives its own source; full references in sheet 9. Studies by research institutes and journals, a Ghanaian news report, COCOBOD and GSS.")

    # 7 News (cocoa quotes only, 2013-2026)
    keep = [n for n in C.NEWS if "ocoa" in n["crop"]]
    sheet(wb, "7 News", ["Date", "Outlet", "Who", "Quote (exact words)", "Link"],
          [[n["date"], n["outlet"], n["speaker"], n["quote"], n["url"]] for n in keep], [12, 22, 30, 90, 45],
          "News articles named in each row; quotes copied word for word from the linked page (opened 1 December 2026). 'Article text' means the reporter's words.")

    # 8 Programmes
    progs = [p for p in C.PROGRAMS if not p[0].startswith("2024 drought")]
    sheet(wb, "8 Programmes", ["Programme", "Start", "Agency", "Policy details", "Source", "Link"],
          [[p[0], p[1], p[2], p[3], p[5], p[6]] for p in progs], [28, 16, 22, 80, 36, 45],
          "COCOBOD programme pages and news, Ghana News Agency, and Ministry of Finance documents, as named in each row.")

    # 9 References
    refs = sorted({k: REFS[k] for k in USED}.items(), key=lambda kv: re.sub(r"[^a-z0-9 ]", "", kv[1][0].lower().replace("(n.d.", "(0000")))
    extra = sorted({n["outlet"] + ". (" + n["date"][-4:] + "). " + n["url"] for n in keep})
    rows = [[apa] for _, (apa, url, short) in refs]
    rows += [["News articles in sheet 7 (outlet, year, link):"]] + [[e] for e in extra]
    rows += [["Programme sources in sheet 8 are linked in that sheet."], [CPC_ACK + "."]]
    sheet(wb, "9 References", ["Reference (APA 7th edition)"], rows, [160],
          "All references for this workbook. Journal articles checked against Crossref; document dates read from the cover page.")
    wb.save(OUT)
    print("wrote", OUT.name, "with", len(refs), "references")


if __name__ == "__main__":
    main()
