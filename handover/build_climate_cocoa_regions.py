"""Build the handover for Professor Mazumder's 30 November 2026 requests:
news on drought and climate, drought years, the cocoa calendar and production timeline,
regions and a cocoa map, a literature list, regional demographic variables with sources,
and government cocoa programmes.

Outputs (handover/):
  Climate, Cocoa and Regions - Emmanuel Adutwum.xlsx
  Climate, Cocoa and Regions - Emmanuel Adutwum.docx
  Cocoa Regions Map - Emmanuel Adutwum.png

Inputs: data/clean (CHIRPS rainfall, COCOBOD purchases, census and NADMO files made by
src/regional_context.py), handover/meeting_followup_content.json (government cocoa figures
checked on 26 November) and handover/climate_cocoa_regions_content.py (quotes and lists).
Nothing is filled or estimated.

Run from the repository root:
    .venv/bin/python src/regional_context.py
    .venv/bin/python handover/build_climate_cocoa_regions.py
"""
import json
import re
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.collections import PatchCollection  # noqa: E402
from matplotlib.patches import Polygon  # noqa: E402
from openpyxl import Workbook  # noqa: E402
from openpyxl.styles import Alignment, Font  # noqa: E402

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from build_meeting_followup import CLEAN, ROOT, sheet  # noqa: E402
import climate_cocoa_regions_content as C  # noqa: E402

NAME = "Climate, Cocoa and Regions - Emmanuel Adutwum"
XLSX = HERE / f"{NAME}.xlsx"
DOCX = HERE / f"{NAME}.docx"
MAP = HERE / "Cocoa Regions Map - Emmanuel Adutwum.png"

COCOA_REGIONS = [r for r, v in C.REGIONS.items() if v[2].startswith("Yes")]
MOFA_FF = "https://mofa.gov.gh/site/images/pdf/AGRICULTURE%20IN%20GHANA%20(Facts%20&%20Figures)%202021.pdf"
# MoFA Facts and Figures 2021, Table 2.3 (Ghana Survey Department, 2020), square km
LAND_KM2 = {"Western": 14227, "Western North": 10068, "Central": 9631, "Greater Accra": 3651,
            "Volta": 8704, "Oti": 9116, "Eastern": 16705, "Ashanti": 24260, "Bono": 11437,
            "Bono East": 21945, "Ahafo": 5142, "Northern": 25545, "North East": 9088,
            "Savannah": 34084, "Upper East": 8628, "Upper West": 18882}
# MoFA Facts and Figures 2021, Table 4.2, cocoa cropped area, thousand ha (2019: N/A)
COCOA_AREA_KHA = {2012: 1601, 2013: 1651, 2014: 1684, 2015: 1717, 2016: 1752, 2017: 1787,
                  2018: 1827, 2019: None, 2020: 1450, 2021: 1913}
CHIRPS_URL = "https://www.chc.ucsb.edu/data/chirps"
COCOBOD_WEB = "https://cocobod.gh/cocoa-purchases"
DESINV = "https://www.desinventar.net/DesInventar/profiletab.jsp?countrycode=gha"


# ---------------------------------------------------------------- data
def chirps_dry_years():
    m = pd.read_csv(CLEAN / "chirps_region_monthly.csv")
    m = m[m.year <= 2025]
    ann = m.groupby(["region", "year"]).rain_mm.sum().unstack("region")
    base = ann.loc[1991:2020]
    z = (ann - base.mean()) / base.std()
    zc = z[COCOA_REGIONS]
    out = pd.DataFrame({
        "year": zc.index,
        "cocoa_regions_mean_rain_mm": ann[COCOA_REGIONS].mean(axis=1).round(0).values,
        "cocoa_regions_mean_z": zc.mean(axis=1).round(2).values,
        "cocoa_regions_dry_count": (zc <= -1).sum(axis=1).values,
        "dry_cocoa_regions": [", ".join(c for c in COCOA_REGIONS if zc.loc[y, c] <= -1) for y in zc.index],
        "north_mean_z": z[["Northern", "Savannah", "North East", "Upper East", "Upper West"]].mean(axis=1).round(2).values,
    })
    # Monthly climatology 1991-2020 for the calendar sheet.
    clim = (m[(m.year >= 1991) & (m.year <= 2020)].groupby(["region", "month"]).rain_mm.mean()
            .unstack("region"))
    clim_out = pd.DataFrame({
        "month": clim.index,
        "cocoa_regions_mm": clim[COCOA_REGIONS].mean(axis=1).round(0).values,
        "western_north_mm": clim["Western North"].round(0).values,
        "ashanti_mm": clim["Ashanti"].round(0).values,
        "northern_regions_mm": clim[["Northern", "Savannah", "North East", "Upper East", "Upper West"]].mean(axis=1).round(0).values,
    })
    return out, clim_out


def production_timeline():
    p = pd.read_csv(CLEAN / "cocobod_regional_purchases.csv")
    wide = p.pivot_table(index=["crop_year", "start_year"], columns="region", values="tonnes", aggfunc="first").reset_index()
    wide = wide.sort_values("start_year")
    regions = ["Western North", "Ashanti", "Brong Ahafo", "Eastern", "Central", "Volta"]
    rows = []
    for _, r in wide.iterrows():
        rows.append(dict(crop_year=r.crop_year, start=int(r.start_year), total=r.get("Total"),
                         measure="Purchases, COCOBOD regional table", source="COCOBOD website",
                         link=COCOBOD_WEB, **{k: r.get(k) for k in regions}))
    have = {r["crop_year"] for r in rows}
    d = json.load(open(HERE / "meeting_followup_content.json"))
    docs = d["docs"]
    best = {}
    pref = ["Production", "Output", "Purchases", "Purchases (financial year to Sept. 2024)",
            "Purchases (financial year to Sept. 2025)", "Production as at August 2026"]
    for c in d["cocoa"]:
        if c["year"] in have or c["measure"].startswith("Projection"):
            continue
        rank = pref.index(c["measure"]) if c["measure"] in pref else 99
        if c["year"] not in best or rank < best[c["year"]][0]:
            best[c["year"]] = (rank, c)
    for y, (_, c) in sorted(best.items()):
        name, url = docs[c["doc"]]
        rows.append(dict(crop_year=y, start=int(y[:4]), total=c["tonnes"], measure=c["measure"],
                         source=f"{name}, p. {c['page']}", link=url, **{k: None for k in regions}))
    # 2023/24 actual production as stated by the Ministry of Finance in February 2026.
    for r in rows:
        if r["crop_year"] == "2023/24":
            r["note_extra"] = "The government press release on cocoa sector reforms (February 2026, COCOBOD website) gives actual 2023/24 production of 432,145 t."
    # A missing year in COCOBOD's table stays visible as an empty row.
    all_years = sorted({r["start"] for r in rows})
    for y in range(all_years[0], all_years[-1] + 1):
        if y not in all_years:
            rows.append(dict(crop_year=f"{y}/{str(y + 1)[2:]}", start=y, total=None,
                             measure="Not in COCOBOD's table", source="", link="",
                             **{k: None for k in regions}))
    rows.sort(key=lambda r: r["start"])
    events = {}
    for period, text, *_ in C.DROUGHT_YEARS:
        for r in rows:
            s = r["crop_year"]
            if s in period or s.replace("/", "-") in period:
                events.setdefault(s, []).append(re.split(r"[:.;](?:\s|$)", text)[0])
    for k, ys in [("1982/83", "1982-83"), ("1983/84", "1982-83"), ("1973/74", "1973-74"), ("1984/85", "1984-85")]:
        for period, text, *_ in C.DROUGHT_YEARS:
            if period.startswith(ys):
                events.setdefault(k, []).append(re.split(r"[:.;](?:\s|$)", text)[0])
    for r in rows:
        e = sorted(set(events.get(r["crop_year"], [])))
        r["weather_event"] = "; ".join(e)
    return rows, regions


def census_table():
    c = pd.read_csv(CLEAN / "census2021_region.csv")
    c["land_km2"] = c.region.map(LAND_KM2)
    c.loc[c.region == "Ghana", "land_km2"] = sum(LAND_KM2.values())
    c["pop_density_per_km2"] = (c.population_2021 / c.land_km2).round(1)
    c["cocobod_region"] = c.region.map(lambda r: C.REGIONS.get(r, ("", "", ""))[1])
    c["grows_cocoa"] = c.region.map(lambda r: C.REGIONS.get(r, ("", "", ""))[2])
    return c


def nadmo():
    return pd.read_csv(CLEAN / "nadmo_desinventar_drought_pest.csv", dtype=str).fillna("")


# ---------------------------------------------------------------- map
def draw_map(prod_rows):
    gj = json.load(open(ROOT / "data" / "raw" / "boundaries" / "geoBoundaries-GHA-ADM1.geojson"))
    recent = [r for r in prod_rows if 2010 <= r["start"] <= 2019 and r.get("Ashanti") == r.get("Ashanti")
              and r.get("Ashanti") is not None]
    cols = ["Western North", "Ashanti", "Brong Ahafo", "Eastern", "Central", "Volta"]
    tot = {k: float(np.nansum([r[k] for r in recent])) for k in cols}
    allt = sum(tot.values())
    share = {k: 100 * v / allt for k, v in tot.items()}
    col_of = {"Western": "Western North", "Western North": "Western North", "Ashanti": "Ashanti",
              "Ahafo": "Brong Ahafo", "Bono": "Brong Ahafo", "Bono East": "Brong Ahafo",
              "Eastern": "Eastern", "Central": "Central", "Volta": "Volta", "Oti": "Volta"}
    group_name = {"Western North": "Western + Western North", "Brong Ahafo": "Bono + Bono East + Ahafo",
                  "Volta": "Volta + Oti"}
    cmap = plt.get_cmap("YlOrBr")
    fig, ax = plt.subplots(figsize=(9.6, 8.6), dpi=200)
    names = {}
    for f in gj["features"]:
        nm = f["properties"]["shapeName"].replace(" Region", "").strip()
        names[nm] = f
        geom = f["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        c = col_of.get(nm)
        face = cmap(0.15 + 0.85 * share[c] / max(share.values())) if c else "#e6e6e6"
        patches = [Polygon(np.array(p[0]), closed=True) for p in polys]
        ax.add_collection(PatchCollection(patches, facecolor=face, edgecolor="white", linewidth=0.8))
        xs = np.concatenate([np.array(p[0])[:, 0] for p in polys])
        ys = np.concatenate([np.array(p[0])[:, 1] for p in polys])
        big = np.array(max(polys, key=lambda p: len(p[0]))[0])
        x, y = big[:, 0], big[:, 1]
        cross = x * np.roll(y, -1) - np.roll(x, -1) * y
        area = cross.sum() / 2
        cx = ((x + np.roll(x, -1)) * cross).sum() / (6 * area)
        cy = ((y + np.roll(y, -1)) * cross).sum() / (6 * area)
        ax.text(cx, cy, nm, ha="center", va="center", fontsize=6.3,
                color="#222222" if not c or share[c] < 30 else "white")
    ax.set_xlim(-3.4, 4.4)
    ax.set_ylim(4.2, 11.3)
    ax.set_aspect("equal")
    ax.axis("off")
    lines = [f"{group_name.get(k, k)}: {share[k]:.1f}%" for k in sorted(share, key=share.get, reverse=True)]
    ax.text(1.55, 11.0, "Cocoa purchases by COCOBOD region,\nshare of national total, 2010/11 to 2019/20",
            fontsize=9, va="top", fontweight="bold")
    ax.text(1.55, 10.3, "\n".join(lines) + "\nGrey: no cocoa purchases (COCOBOD)", fontsize=7.4, va="top")
    ax.text(1.55, 5.0, "Sources: COCOBOD regional cocoa purchases (cocobod.gh/cocoa-purchases);\n"
            "region boundaries from geoBoundaries (16 regions). COCOBOD reports Western and\n"
            "Western North as one column, and Bono, Bono East and Ahafo as Brong Ahafo;\n"
            "Oti is assumed to be inside COCOBOD's Volta figure.", fontsize=6.8, va="bottom", color="#444444")
    fig.tight_layout()
    fig.savefig(MAP, dpi=200)
    plt.close(fig)
    missing = set(names) ^ set(C.REGIONS)
    assert not missing, f"region names differ between map and list: {missing}"
    return share


# ---------------------------------------------------------------- workbook
def build_xlsx(dry, clim, prod, prod_regions, cen, nd, share):
    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    readme = [
        "Climate, cocoa and regions: follow-up to the 30 November 2026 meeting",
        "Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder, 1 December 2026.",
        "",
        "Sheets, in the order of the six requests:",
        "1a News quotes: what officials, farmers and analysts said about drought, rain, heat and El Niño, with the exact words and the link.",
        "1b Government statements: Ministry of Finance documents that name weather as a cause of cocoa losses (page numbers given).",
        "1c Drought years: years of drought or weather shocks, what happened and the source.",
        "1d Dry years (CHIRPS): rainfall by year for the cocoa regions and the north, as a check on the years named in the news.",
        "1e NADMO drought records: every drought and pest record in NADMO's disaster database, and a count by region and year.",
        "1f Disaster sources: where a government database of drought and other disasters can be found.",
        "2a Cocoa calendar: crop year, main and light crop, harmattan, and the stages that weather affects, with average monthly rainfall.",
        "2b Production timeline: cocoa production every crop year from 1969/70 to 2025/26, by region where COCOBOD publishes it, with the weather events.",
        "3 Regions: the 16 regions, the 10 regions before 2019, COCOBOD's cocoa regions, and what each of our data sources covers.",
        "4 Literature: 27 papers, each checked against Crossref, grouped into cocoa and climate; Ghana and Africa; world and methods.",
        "5a Regional variables: values for the 16 regions from the 2021 census (population, urban share, literacy, education, employment, ethnic groups) and MoFA land area.",
        "5b Variable sources: where to find each demographic variable, including poverty, income and cocoa land.",
        "6 Government programmes: cocoa programmes with dates and policy details.",
        "",
        "Rules: values are copied from the source or computed as a ratio of two printed numbers from the same table. Nothing is filled in or estimated; a blank cell means the source has no value.",
        "Ghanaian sources come first. International sources are labelled 'International' in a column of their own.",
        f"All links opened on {C.ACCESSED}.",
        "The map of cocoa regions is in the separate file 'Cocoa Regions Map - Emmanuel Adutwum.png' and in the Word document.",
    ]
    for i, t in enumerate(readme, 1):
        c = ws.cell(i, 1, t)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1:
            c.font = Font(bold=True, size=13)
    ws.column_dimensions["A"].width = 140

    def origin(g):
        return "Ghanaian" if g else "International"

    sheet(wb, "1a News quotes",
          ["Date", "Outlet", "Origin", "Crop", "Event", "Who is speaking", "Quote (exact words)", "Weather variable it points to", "Link"],
          [[n["date"], n["outlet"], origin(n["ghanaian"]), n["crop"], n["event"], n["speaker"], n["quote"], n["variables"], n["url"]] for n in C.NEWS],
          [12, 20, 12, 16, 26, 26, 70, 32, 40],
          note="Quotes are copied word for word from the article at the link. 'Article text' means the words are the reporter's, not a speaker's.")
    sheet(wb, "1b Government statements", ["Period", "Document", "Page", "What it says (summary)", "Link"],
          [list(s) for s in C.GOV_STATEMENTS], [12, 40, 7, 80, 50],
          note="Summaries of the passages, checked against the PDF page on 26 November 2026.")
    sheet(wb, "1c Drought years", ["Period", "What happened", "Area", "Source", "Origin", "Link"],
          [[p, t, a, s, origin(g), u] for p, t, a, s, g, u in C.DROUGHT_YEARS], [18, 80, 26, 40, 12, 45],
          note="Years named in Ghanaian government documents, COCOBOD statements, Ghanaian news, and international sources (labelled).")
    sheet(wb, "1d Dry years (CHIRPS)",
          ["Year", "Cocoa regions: mean annual rainfall (mm)", "Cocoa regions: mean z-score", "Cocoa regions with z <= -1 (count of 10)", "Which cocoa regions", "Northern five regions: mean z-score"],
          dry.values.tolist(), [8, 18, 14, 18, 60, 18],
          note="CHIRPS v2.0 (international, supplementary; GMet rainfall covers only 2009 to 2021). z-score = (annual rainfall minus the 1991 to 2020 mean) divided by the 1991 to 2020 standard deviation, for each region. Cocoa regions: " + ", ".join(COCOA_REGIONS) + ". Source: " + CHIRPS_URL)

    pivot = (nd[nd.event == "DROUGHT"].groupby(["region", "year"]).size().unstack("year", fill_value=0))
    years = list(pivot.columns)
    rows = [[r] + [int(pivot.loc[r, y]) for y in years] + [int(pivot.loc[r].sum())] for r in pivot.index]
    rows.append(["All regions"] + [int(pivot[y].sum()) for y in years] + [int(pivot.values.sum())])
    ws = sheet(wb, "1e NADMO drought records", ["Region"] + years + ["Total"], rows, [16] + [8] * (len(years) + 1),
               note="Number of records coded DROUGHT in NADMO's disaster database (DesInventar Ghana), by region and year. NADMO district offices enter the records, so the count reflects reporting as well as drought. There is no 2024 drought record although the 2024 dry spell hit eight regions: the database is incomplete. Full list of drought and pest records below. Source: " + DESINV)
    start = ws.max_row + 3
    hdr = ["Event", "Region", "District", "Year", "Month", "Place", "People affected", "Houses damaged", "Crop hectares damaged", "Loss (GH¢)", "Comment"]
    for j, h in enumerate(hdr, 1):
        ws.cell(start, j, h).font = Font(bold=True)
    for i, (_, r) in enumerate(nd.iterrows(), start + 1):
        vals = [r.event.title(), r.region, r.district, r.year, r.month, r.place, r.people_affected,
                r.houses_damaged, r.crop_hectares_damaged, r.loss_ghs, r.comment]
        for j, v in enumerate(vals, 1):
            try:
                v = float(v) if j in (7, 8, 9, 10) and v != "" else v
                v = int(v) if j in (4, 5) and v != "" else v
            except ValueError:
                pass
            ws.cell(i, j, v)
    sheet(wb, "1f Disaster sources", ["Source", "Origin", "What it holds", "Page", "Direct download"],
          [list(s) for s in C.DISASTER_SOURCES], [36, 22, 80, 45, 45])

    ws = sheet(wb, "2a Cocoa calendar", ["Item", "Timing", "Source", "Origin", "Link"],
               [[a, b, s, origin(g), u] for a, b, s, g, u in C.CALENDAR], [28, 70, 45, 12, 50])
    start = ws.max_row + 3
    ws.cell(start - 1, 1, "Average monthly rainfall, 1991 to 2020 (CHIRPS v2.0, international, supplementary), mm").font = Font(bold=True)
    for j, h in enumerate(["Month", "Cocoa regions (mean of 10)", "Western North", "Ashanti", "Northern five regions"], 1):
        ws.cell(start, j, h).font = Font(bold=True)
    for i, row in enumerate(clim.values.tolist(), start + 1):
        for j, v in enumerate(row, 1):
            ws.cell(i, j, int(v))

    hdr = ["Crop year", "Total (t)"] + [f"{k} (t)" for k in prod_regions] + ["Measure", "Weather event (see 1c)", "Note", "Source", "Link"]
    rows = [[r["crop_year"], r["total"]] + [r[k] for k in prod_regions] +
            [r["measure"], r["weather_event"], r.get("note_extra", ""), r["source"], r["link"]] for r in prod]
    sheet(wb, "2b Production timeline", hdr, rows, [10, 12] + [12] * len(prod_regions) + [26, 40, 40, 40, 40],
          note="1969/70 to 2019/20: COCOBOD regional purchases (graded cocoa bought from farmers; the regions add to the total). COCOBOD's 'Western North' column holds the whole pre-2019 Western Region in every year. 1976/77 is not in COCOBOD's table. 2020/21 onward: national figures from COCOBOD, Ministry of Finance and SIGA documents checked on 26 November 2026 (page given); no regional split is published for these years.")

    rows = []
    for r, (parent, cocobod, cocoa, note) in C.REGIONS.items():
        rows.append([r, parent, cocobod, cocoa, "Yes", "Yes", f"Yes (as {parent})" if parent in
                     ["Western", "Central", "Greater Accra", "Volta", "Eastern", "Ashanti", "Brong Ahafo", "Northern", "Upper East", "Upper West"] else "",
                     f"In '{cocobod.split(' (')[0]}'" if cocobod != "None" else "No cocoa", "Yes", note])
    sheet(wb, "3 Regions",
          ["Region (16 since 2019)", "Region before 2019 (10)", "COCOBOD cocoa region", "Grows cocoa", "CHIRPS rainfall", "CPC temperature", "GMet rainfall (MoFA table, 2009 to 2021)", "COCOBOD purchases", "2021 census", "Note"],
          rows, [16, 16, 30, 16, 10, 12, 22, 20, 10, 70],
          note="Ghana has had 16 regions since 2019; six new regions were carved from Western, Brong Ahafo, Volta and Northern (MoFA Facts and Figures 2021 lists the 16 regions and their land area: " + MOFA_FF + "). Answer: all cocoa-growing regions are covered by every data set. The limit is that production is published only for COCOBOD's six columns, so weather has to be averaged to those six areas for the regression.")

    sheet(wb, "4 Literature", ["Group", "Reference", "Link", "What it finds", "Why it matters here"],
          [[g, cit, f"https://doi.org/{doi}", f, rel] for g, cit, doi, f, rel in C.LIT], [18, 70, 34, 70, 40],
          note="Every reference checked against Crossref (title, authors, journal, volume, pages) on 1 December 2026. Findings are from each paper's abstract.")

    cols = ["region", "cocobod_region", "grows_cocoa", "population_2021", "land_km2", "pop_density_per_km2",
            "urban_share_pct", "literacy_rate_6plus_pct", "tertiary_share_of_ever_schooled_pct",
            "agriculture_share_of_employed_pct", "mining_share_of_employed_pct",
            "ethnic_akan_pct", "ethnic_mole_dagbani_pct", "ethnic_ewe_pct", "ethnic_ga_dangme_pct",
            "ethnic_gurma_pct", "ethnic_guan_pct", "ethnic_grusi_pct", "ethnic_mande_pct", "ethnic_others_pct"]
    labels = ["Region", "COCOBOD region", "Grows cocoa", "Population 2021", "Land area (km²)", "People per km²",
              "Urban (%)", "Literate, age 6+ (%)", "Tertiary, of those ever schooled (%)",
              "Workers in agriculture, forestry, fishing (%)", "Workers in mining (%)",
              "Akan (%)", "Mole-Dagbani (%)", "Ewe (%)", "Ga-Dangme (%)", "Gurma (%)", "Guan (%)", "Grusi (%)", "Mande (%)", "Other (%)"]
    cen_rows = cen[cols].values.tolist()
    ws = sheet(wb, "5a Regional variables", labels, cen_rows, [16, 22, 14, 13, 11, 10] + [11] * 14,
               note="2021 Population and Housing Census, General Report Vol. 3C (Tables 5.1, 5.2, 5.5), Vol. 3D (Tables 5.1, 5.15), Vol. 3E (Table 5.11), Ghana Statistical Service. Land area: MoFA Facts and Figures 2021, Table 2.3 (Ghana Survey Department). Ethnic shares are of Ghanaians by birth or nationality. Shares are ratios of printed counts. Regions sum to the national totals (checked).")
    start = ws.max_row + 3
    ws.cell(start, 1, "Cocoa cropped area, Ghana (MoFA Facts and Figures 2021, Table 4.2), thousand hectares").font = Font(bold=True)
    for j, (y, v) in enumerate(COCOA_AREA_KHA.items(), 2):
        ws.cell(start + 1, j, y).font = Font(bold=True)
        ws.cell(start + 2, j, v)
    ws.cell(start + 2, 1, "Cocoa area ('000 ha)")
    ws.cell(start + 3, 1, "Cocoa area as % of Ghana's land")
    for j, (y, v) in enumerate(COCOA_AREA_KHA.items(), 2):
        ws.cell(start + 3, j, round(100 * v * 1000 / (sum(LAND_KM2.values()) * 100), 1) if v else None)
    ws.cell(start + 4, 1, "No Ghanaian source publishes cocoa area by region; see sheet 5b for how to get it.")

    sheet(wb, "5b Variable sources",
          ["Variable", "Values in 5a", "Source", "Origin", "Years", "Level", "Link", "Note"],
          [[v, has, s, origin(g), y, lvl, u, n] for v, has, s, g, y, lvl, u, n in C.DEMO_SOURCES],
          [26, 12, 60, 12, 16, 18, 50, 60])
    sheet(wb, "6 Government programmes",
          ["Programme", "Start", "Agency", "Policy details", "Link to weather and climate", "Source", "Link"],
          [list(p) for p in C.PROGRAMS], [30, 18, 22, 80, 45, 40, 50])
    wb.save(XLSX)


# ---------------------------------------------------------------- Word document
def build_docx(dry, prod, cen, nd, share):
    from docx import Document
    from docx.enum.section import WD_ORIENT
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Cm, Pt, RGBColor

    doc = Document()
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(1.8))
    st = doc.styles["Normal"]
    st.font.name = "Calibri"
    st.font.size = Pt(10)

    def link(par, url, text=None):
        part = par.part
        r_id = part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
        h = OxmlElement("w:hyperlink")
        h.set(qn("r:id"), r_id)
        r = OxmlElement("w:r")
        rpr = OxmlElement("w:rPr")
        c = OxmlElement("w:color")
        c.set(qn("w:val"), "0563C1")
        u = OxmlElement("w:u")
        u.set(qn("w:val"), "single")
        rpr.append(c)
        rpr.append(u)
        r.append(rpr)
        t = OxmlElement("w:t")
        t.text = text or url
        r.append(t)
        h.append(r)
        par._p.append(h)

    def table(header, rows, widths, link_cols=()):
        t = doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        for j, h in enumerate(header):
            cell = t.rows[0].cells[j]
            cell.text = ""
            run = cell.paragraphs[0].add_run(h)
            run.bold = True
            run.font.size = Pt(8.5)
        for row in rows:
            cells = t.add_row().cells
            for j, v in enumerate(row):
                p = cells[j].paragraphs[0]
                if j in link_cols and v:
                    link(p, v, "link")
                else:
                    if isinstance(v, float):
                        v = f"{v:,.0f}" if v > 999 else f"{v:.1f}"
                    elif isinstance(v, (int, np.integer)):
                        v = f"{v:,}"
                    run = p.add_run("" if v is None else str(v))
                    run.font.size = Pt(8.5)
        for row in t.rows:
            for j, w in enumerate(widths):
                row.cells[j].width = Cm(w)
        doc.add_paragraph()
        return t

    def para(text, bold=False, italic=False, size=None):
        p = doc.add_paragraph()
        r = p.add_run(text)
        r.bold, r.italic = bold, italic
        if size:
            r.font.size = Pt(size)
        return p

    h = doc.add_heading("Climate, Cocoa and Regions: Follow-up to the 30 November Meeting", level=0)
    h.runs[0].font.size = Pt(20)
    para("Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder, 1 December 2026.", italic=True)
    para("This document answers the six items from our 30 November meeting. The rainfall data stay as they are. Every number and quote has its source and link; all links were opened on 1 December 2026. Ghanaian sources come first, and international ones are labelled. The Excel workbook 'Climate, Cocoa and Regions - Emmanuel Adutwum.xlsx' holds the full tables behind each section.")

    # 1
    doc.add_heading("1. News on drought and climate in Ghana, and drought years", level=1)
    para("Key quotes. The table gives the speaker's exact words. The quotes point to five weather variables: rainfall at the start of the season, heavy rain at flowering, harmattan dryness from December to February, heat, and El Niño. Officials also name swollen shoot disease, illegal mining and smuggling, which I will need to control for.")
    table(["Date", "Outlet", "Who", "Quote", "Variable", "Source"],
          [[n["date"], n["outlet"] + ("" if n["ghanaian"] else " (international)"), n["speaker"], f"“{n['quote']}”", n["variables"], n["url"]] for n in C.NEWS],
          [2.0, 3.0, 3.6, 10.5, 4.2, 1.2], link_cols=(5,))
    para("Ministry of Finance documents that name weather as a cause of cocoa losses:", bold=True)
    table(["Period", "Document", "Page", "What it says", "Source"],
          [[a, b, str(c), d, e] for a, b, c, d, e in C.GOV_STATEMENTS], [2.2, 6, 1.2, 13, 1.2], link_cols=(4,))
    para("Drought and weather-shock years:", bold=True)
    table(["Period", "What happened", "Area", "Source", "Link"],
          [[p, t, a, s + ("" if g else " (international)"), u] for p, t, a, s, g, u in C.DROUGHT_YEARS],
          [3.2, 11, 4, 5, 1.2], link_cols=(4,))
    worst = dry.sort_values("cocoa_regions_mean_z").head(6)
    para("Check against our rainfall data. The driest years in the cocoa regions in CHIRPS, 1981 to 2025, by mean z-score across the ten cocoa-growing regions: " +
         "; ".join(f"{int(r.year)} ({r.cocoa_regions_mean_z:+.2f}, {int(r.cocoa_regions_dry_count)} of 10 regions at or below -1)" for r in worst.itertuples()) +
         ". Sheet 1d has every year.")
    nd_dr = nd[nd.event == "DROUGHT"]
    para("Government database of disasters. NADMO, the National Disaster Management Organisation, keeps an event-by-event disaster database (DesInventar Ghana). I downloaded all of it: it holds "
         f"{len(nd_dr)} drought records and {len(nd) - len(nd_dr)} pest and insect records, mostly 2017 to 2025, each with region, district, date and losses. Most drought records are in North East and Northern. "
         "It has no drought record for 2024, even though the 2024 dry spell hit eight regions, so it is incomplete and reflects how district offices report. "
         "GMet also publishes a monthly Drought and Flood Monitoring Bulletin with the Standardized Precipitation Index by station. Sheets 1e and 1f give the records and links.")

    # 2
    doc.add_heading("2. Cocoa harvest calendar and production timeline", level=1)
    table(["Item", "Timing", "Source", "Link"],
          [[a, b, s + ("" if g else " (international)"), u] for a, b, s, g, u in C.CALENDAR], [4, 12, 7, 1.2], link_cols=(3,))
    para("Production by crop year. COCOBOD purchases by region from 1969/70 to 2019/20, then national figures from government documents. The weather events from section 1 are marked.", bold=True)
    tl = [r for r in prod if r["total"] is not None and r["total"] == r["total"]]
    table(["Crop year", "Production or purchases (t)", "Measure", "Weather event", "Source"],
          [[r["crop_year"], r["total"], r["measure"], r["weather_event"] + (" " + r["note_extra"] if r.get("note_extra") else ""), r["source"]] for r in tl if r["start"] >= 1980],
          [2, 3, 5, 9, 7])
    para("Years before 1980/81 are in sheet 2b. 1976/77 is missing from COCOBOD's table.", italic=True, size=8.5)

    # 3
    doc.add_heading("3. Regions of Ghana and the cocoa regions", level=1)
    para("Ghana has had 16 regions since 2019. Six were carved from four older regions: Western North from Western; Bono, Bono East and Ahafo from Brong Ahafo; Oti from Volta; and Savannah and North East from Northern. Our data line up with them as follows.")
    rows = [[r, v[0], v[1], v[2], v[3]] for r, v in C.REGIONS.items()]
    table(["Region (16)", "Before 2019", "COCOBOD cocoa region", "Grows cocoa", "Note"], rows, [3, 3, 5, 3, 11])
    para("Do we have all the cocoa-producing regions? Yes. Cocoa is grown in ten of the 16 regions: Western, Western North, Central, Eastern, Ashanti, Ahafo, Bono, Bono East, Volta and Oti. Rainfall (CHIRPS) and temperature (CPC) cover all 16. The GMet rainfall table covers the 10 old regions, which include all of them. COCOBOD purchases cover all cocoa, since its regions add up to the national total every year. "
         "The limit is on the production side: COCOBOD publishes six areas, not 16. Its 'Western North' column holds the whole old Western Region in every year, and Brong Ahafo includes Bono, Bono East and Ahafo. For the analysis I will average the weather over the same six areas. Splitting further would need COCOBOD's district data, which is what Albright et al. (2026) used; the COCOBOD letter in our letters folder asks for it.")
    doc.add_picture(str(MAP), width=Cm(13))
    para("Map: share of national cocoa purchases by COCOBOD region, 2010/11 to 2019/20. Grey regions have no cocoa purchases.", italic=True, size=8.5)

    # 4
    doc.add_heading("4. Literature on climate change and agriculture", level=1)
    para(f"{len(C.LIT)} papers, each checked against Crossref. The findings come from each paper's abstract. Grouped by topic: cocoa and climate; Ghana and the rest of Africa; and the world, with the methods papers that the capstone design follows.")
    for grp in ["Cocoa and climate", "Ghana and Africa agriculture", "World and methods"]:
        para({"Ghana and Africa agriculture": "Ghana and other African countries"}.get(grp, grp), bold=True)
        for g, cit, doi, f, rel in C.LIT:
            if g != grp:
                continue
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.add_run(cit + " ")
            link(p, f"https://doi.org/{doi}")
            p2 = doc.add_paragraph()
            p2.paragraph_format.left_indent = Cm(0.6)
            r = p2.add_run(f"Finds: {f} Relevance: {rel}")
            r.font.size = Pt(9)
            r.font.color.rgb = RGBColor(0x40, 0x40, 0x40)

    # 5
    doc.add_heading("5. Demographic variables by region and their sources", level=1)
    para("Values for the 16 regions from the 2021 Population and Housing Census (Ghana Statistical Service) and MoFA land area. Sheet 5a also has every ethnic group.")
    cols = ["region", "population_2021", "land_km2", "pop_density_per_km2", "urban_share_pct", "literacy_rate_6plus_pct",
            "tertiary_share_of_ever_schooled_pct", "agriculture_share_of_employed_pct", "mining_share_of_employed_pct",
            "ethnic_akan_pct", "ethnic_mole_dagbani_pct", "ethnic_ewe_pct"]
    table(["Region", "Population 2021", "Land km²", "People per km²", "Urban %", "Literate 6+ %", "Tertiary %", "Agric. workers %", "Mining workers %", "Akan %", "Mole-Dagbani %", "Ewe %"],
          cen[cols].values.tolist(), [3, 2.4, 1.8, 1.8, 1.6, 1.8, 1.6, 2, 2, 1.6, 2, 1.6])
    area21 = COCOA_AREA_KHA[2021]
    para(f"Cocoa land. MoFA reports {area21:,} thousand hectares of cocoa in 2021, about {100 * area21 * 1000 / (sum(LAND_KM2.values()) * 100):.1f} percent of Ghana's land area. "
         "I found no Ghanaian table of cocoa area by region. COCOBOD's 2017 farm survey counted 1.95 million hectares in total, but the regional figures are not online, so I would ask COCOBOD for them. "
         "A second option is the satellite cocoa map of Kalischek et al. (2023), which can be summed over the region boundaries (international source).")
    para("Where to find each variable:", bold=True)
    table(["Variable", "Values here", "Source", "Years", "Level", "Note", "Link"],
          [[v, has, s + ("" if g else " (international)"), y, lvl, n, u] for v, has, s, g, y, lvl, u, n in C.DEMO_SOURCES],
          [3.2, 1.8, 6.5, 2.2, 2.2, 7, 1.2], link_cols=(6,))

    # 6
    doc.add_heading("6. Government programmes for cocoa", level=1)
    para("Programmes that change cocoa output for reasons other than weather (spraying, fertiliser, rehabilitation, price) need to be controlled for in the regressions. Two are direct climate programmes: the Ghana Cocoa Forest REDD+ Programme and the 2024 drought support.")
    table(["Programme", "Start", "Agency", "Policy details", "Weather link", "Source"],
          [[a, b, c, d, e, u] for a, b, c, d, e, s, u in C.PROGRAMS], [3.6, 2.4, 2.6, 10, 4.4, 1.2], link_cols=(5,))

    doc.add_heading("Open items", level=1)
    for t in [
        "1. Confirm with COCOBOD that Oti purchases are counted in its Volta figure, and ask for cocoa area and purchases by district.",
        "2. Poverty and income by region: the GSS report PDFs moved when its website was rebuilt. The AHIES microdata (2022 to 2024) are available in the GSS microdata catalogue if you want regional income or consumption computed.",
        "3. Cocoa area by region from the satellite map, if you would like it before the GSS or COCOBOD figures arrive.",
    ]:
        para(t)
    doc.save(DOCX)


def main():
    dry, clim = chirps_dry_years()
    prod, prod_regions = production_timeline()
    cen = census_table()
    nd = nadmo()
    share = draw_map(prod)
    build_xlsx(dry, clim, prod, prod_regions, cen, nd, share)
    build_docx(dry, prod, cen, nd, share)
    print("wrote", XLSX.name, DOCX.name, MAP.name)
    print("shares:", {k: round(v, 1) for k, v in share.items()})


if __name__ == "__main__":
    main()
