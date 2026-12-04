"""Build the follow-up workbook for Professor Mazumder's 25 November 2026 requests.

Output: handover/Cocoa Production, Timeline and Temperature - Emmanuel Adutwum.xlsx
        handover/meeting_followup_content.json (tables reused by the Word document)

Every figure below was read from the document named next to it; page numbers
are PDF page numbers (the page counter in a PDF reader), not printed page
numbers. Temperature comes from data/clean/temperature_region_annual.csv
(src/weather_temperature_region.py). Run from the repository root:
    .venv/bin/python handover/build_meeting_followup.py
"""
import json
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from common import CLEAN, RAW, fetch  # noqa: E402

OUT = ROOT / "handover" / "Cocoa Production, Timeline and Temperature - Emmanuel Adutwum.xlsx"
JSON_OUT = ROOT / "handover" / "meeting_followup_content.json"

MOF = "https://mofep.gov.gh/sites/default/files/budget-statements/"
DOCS = {
    "AR1617": ("COCOBOD, 48th Annual Report and Financial Statements 2016/17",
               "https://cocobod.gh/resource_files/48th-annual-report-and-financial-statements-2016-2017.pdf"),
    "AR1718": ("COCOBOD, 49th Annual Report and Financial Statements 2017/18",
               "https://cocobod.gh/resource_files/49th-annual-report-and-financial-statements-2017-2018.pdf"),
    "AR1920": ("COCOBOD, 51st Annual Report and Financial Statements 2019/20",
               "https://cocobod.gh/resource_files/51st-annual-report-and-financial-statements-2019-2020.pdf"),
    "AR2021": ("COCOBOD, 52nd Annual Report and Financial Statements 2020/21",
               "https://cocobod.gh/resource_files/52nd-annual-report-and-financial-statements-2020-2021.pdf"),
    "WEB": ("COCOBOD website, Regional Cocoa Purchases table", "https://cocobod.gh/cocoa-purchases"),
    "B2021": ("Ministry of Finance, 2021 Budget Statement and Economic Policy",
              MOF + "2021-Budget-Statement_v3.pdf"),
    "B2022": ("Ministry of Finance, 2022 Budget Statement and Economic Policy",
              MOF + "2022_Budget_Statement_v3.pdf"),
    "B2023": ("Ministry of Finance, 2023 Budget Statement and Economic Policy",
              MOF + "2023-Budget-Statement-V5.pdf"),
    "B2025": ("Ministry of Finance, 2025 Budget Statement and Economic Policy",
              MOF + "2025-Budget-Statement-and-Economic-Policy_v5.pdf"),
    "B2026": ("Ministry of Finance, 2026 Budget Statement and Economic Policy",
              MOF + "2026-Budget-Statement-and-Economic-Policy.pdf"),
    "B2027": ("Ministry of Finance, 2027 Budget Statement and Economic Policy",
              MOF + "2027-Budget-Statement-and-Economic-Policy_.pdf"),
    "MY2024": ("Ministry of Finance, 2024 Mid-Year Fiscal Policy Review",
               MOF + "2024%20Mid-Year-Policy-Review_new.pdf"),
    "MY2026": ("Ministry of Finance, 2026 Mid-Year Fiscal Policy Review",
               MOF + "2026-Mid-Year-Fiscal-Policy-Review.pdf.pdf"),
    "TURN": ("Ghana Cocoa Board, Turnaround Strategy Paper (cover dated June 2023; posted by the Ministry of Finance, October 2024)",
             "https://mofep.gov.gh/sites/default/files/reports/economic/Cocobod-Turnaround-Strategy.pdf"),
    "SIGA": ("State Interests and Governance Authority (SIGA), 2025 State Ownership Report",
             "https://siga.gov.gh/resource-category/state-ownership-reports/"),
}

# Crop year (October to September), tonnes, what the figure measures, document, PDF page, exact wording.
# The first row for each year is the figure used in the summary; the others show where documents differ.
COCOA = [
    ("2016/17", 969540, "Purchases", "AR1617", 5, "Quantity Purchased (Tonnes): Cocoa (purchases) 969,540"),
    ("2016/17", 969511, "Purchases (regions summed)", "WEB", None, "Total column of the website table"),
    ("2017/18", 904740, "Purchases", "AR1718", 6, "Cocoa Purchased 904,740"),
    ("2017/18", 904739, "Purchases (regions summed)", "WEB", None, "Total column of the website table"),
    ("2018/19", 811250, "Purchases", "AR1920", 6, "Cocoa Purchased 775,488 [2019/20] 811,250 [2018/19]"),
    ("2018/19", 810796, "Production", "B2021", 135, "Total cocoa production for the crop year 2018/2019 was 810,796 tonnes."),
    ("2018/19", 811747, "Purchases (regions summed)", "WEB", None, "Total column of the website table"),
    ("2019/20", 775488, "Purchases", "AR1920", 6, "Cocoa Purchased 775,488"),
    ("2019/20", 775488, "Purchases", "B2021", 135, "During the 2019/2020 crop year which closed in September 2020, COCOBOD purchased 775,488 tonnes of cocoa."),
    ("2019/20", 770694, "Output", "AR2021", 10, "output increased by 36% from 770,694 to 1,047,385 tonnes"),
    ("2019/20", 766977, "Purchases (regions summed)", "WEB", None, "Total column of the website table"),
    ("2020/21", 1047385, "Output", "AR2021", 10, "output increased by 36% from 770,694 to 1,047,385 tonnes"),
    ("2020/21", 1045500, "Production", "B2022", 151, "In the just-ended 2020/21 season, total production reached an all-time high of 1,045,500 tonnes"),
    ("2021/22", 683564, "Production", "B2023", 129, "cocoa production for 2021/2022 dipped by 34.7 percent to 683,564.38 tonnes"),
    ("2021/22", 683564, "Production", "TURN", 29, "Production for the 2021/2022 crop year was 683,564.38 tonnes."),
    ("2022/23", 656156, "Production", "TURN", 45, "The production achieved for the 2022/2023 crop was 656,156 tonnes, against a target of 800,000 tonnes."),
    ("2023/24", 448969, "Purchases (financial year to Sept. 2024)", "SIGA", 116, "cocoa purchases increased from 448,969 tonnes in FY2024 to 597,377 tonnes in FY2025"),
    ("2023/24", 501434, "Projection made during the season", "TURN", 40, "COCOBOD projected a decline in crop production for 2023/2024 from 850,000 tonnes to 501,434 tonnes."),
    ("2024/25", 597377, "Purchases (financial year to Sept. 2025)", "SIGA", 116, "cocoa purchases increased from 448,969 tonnes in FY2024 to 597,377 tonnes in FY2025"),
    ("2025/26", 771000, "Production as at August 2026", "B2027", 121, "Production reached 771,000 metric tonnes as at August 2026, while cumulative purchases stood at 690,000 metric tonnes."),
]

# Government statements about why output changed (crop year or calendar year, document, page, wording).
STATEMENTS = [
    ("2021/22", "B2023", 129, "Fall of 34.7 percent blamed on harsh weather from November 2021 to January 2022, "
     "swollen shoot disease (CSSVD) in the Western North and South regions, and illegal mining, logging and loss of trees."),
    ("2017/18 to 2021/22", "TURN", 12, "Western North production fell 61 percent in five years, from 209,000 tonnes in 2017/18 "
     "to 88,000 tonnes in 2021/22, in the swollen shoot hotspot area."),
    ("2023/24", "TURN", 40, "Projected crop cut from 850,000 to 501,434 tonnes because of extreme weather at the start of "
     "the season, smuggling, illegal mining and swollen shoot disease."),
    ("2023 (calendar)", "MY2024", 20, "Cocoa sector value added fell 0.3 percent in 2023, reflecting adverse climatic effects "
     "related to El Nino."),
    ("2024 (first half)", "MY2024", 36, "Cocoa exports fell 47.7 percent to US$760.0 million in the first half of 2024, owing to "
     "extreme weather that hampered production and smuggling."),
    ("2023/24", "B2025", 32, "Cocoa production dropped nearly 50 percent over three years; COCOBOD could not supply about "
     "330 thousand tonnes of contracted cocoa in 2023/24."),
    ("2024 (calendar)", "B2025", 56, "Cocoa sector output contracted 22.4 percent in 2024, largely reflecting adverse climatic "
     "effects related to El Nino."),
    ("2025 (calendar)", "B2026", 28, "Cocoa production rebounded from a contraction of 21.4 percent in the first half of 2024 to "
     "growth of 2.8 percent in 2025."),
    ("2026 (Jan. to Mar.)", "MY2026", 24, "World cocoa price fell from US$5,018 per tonne in January to US$3,241 in March 2026."),
]

# Timeline. (date, area, event, source, url, Ghanaian source?)
TIMELINE = [
    ("13 Nov 2020", "Africa", "Zambia misses a Eurobond payment and becomes Africa's first sovereign default of the "
     "COVID-19 period.", "Al Jazeera, 13 Nov 2020",
     "https://www.aljazeera.com/economy/2020/11/13/zambia-will-not-pay-overdue-eurobond-coupon-finance-minster-says", False),
    ("30 Mar to Apr 2020", "Ghana", "COVID-19: three-week partial lockdown of Accra, Tema, Kasoa and Kumasi. The Finance "
     "Minister later said the economy could not have withstood a longer one.", "Graphic Online, 13 May 2020",
     "https://www.graphic.com.gh/news/general-news/ghana-s-economy-couldn-t-withstand-partial-lockdown-beyond-three-weeks-ofori-atta.html", True),
    ("1 Jan 2021", "Africa", "Trading begins under the African Continental Free Trade Area (AfCFTA), whose secretariat "
     "is in Accra.", "Ghana News Agency, 5 Jan 2021",
     "https://gna.org.gh/2021/01/ghana-begins-trading-under-the-afcfta-agreement", True),
    ("2020/21 season", "Ghana", "Record cocoa crop: total production of 1,045,500 tonnes (Ministry of Finance).",
     "2022 Budget Statement, PDF page 151", DOCS["B2022"][1], True),
    ("Feb 2022 onward", "Africa", "Russia's invasion of Ukraine sharply raises fertilizer prices for importers such as "
     "Ghana; farmers cut use or switch crops.", "Voice of America, 23 Feb 2023", "https://www.voanews.com/a/6976103.html", False),
    ("1 Jul 2022", "Ghana", "Government turns to the IMF for a support programme.", "MyJoyOnline, 1 Jul 2022",
     "https://www.myjoyonline.com/imf-confirms-receipt-of-request-from-ghana-government-for-economic-support/", True),
    ("5 Dec 2022", "Ghana", "Domestic Debt Exchange Programme launched: holders invited to exchange about GH¢137 billion "
     "of domestic bonds.", "Ministry of Finance statement, 5 Dec 2022",
     "https://www.mofep.gov.gh/sites/default/files/basic-page/Domestic-Debt-Exchange-Launch.pdf", True),
    ("19 Dec 2022", "Ghana", "Government suspends payments on most external debt (Eurobonds, commercial loans, most "
     "bilateral debt).", "Ministry of Finance press release, 19 Dec 2022",
     "https://www.mofep.gov.gh/sites/default/files/news/Suspension-of-Payments-on-Selected-External-Debts-of-The-GoG.pdf", True),
    ("11 Jan 2023", "Ghana", "Inflation reaches 54.1 percent in December 2022, the highest in 22 years (Ghana Statistical "
     "Service).", "Ghana News Agency, 11 Jan 2023", "https://gna.org.gh/?p=251309", True),
    ("17 May 2023", "Ghana", "IMF Executive Board approves a 36-month Extended Credit Facility of about US$3 billion.",
     "IMF press release 23/151, posted by the Ministry of Finance",
     "https://mofep.gov.gh/sites/default/files/basic-page/IMF-Executive-Board-Approves-3-Billion-Extended.pdf", True),
    ("29 May 2023", "Africa", "Nigeria's new president ends the petrol subsidy; fuel and food prices rise.",
     "Al Jazeera, 31 May 2023",
     "https://www.aljazeera.com/news/2023/5/31/nigeria-fuel-subsidy-cut-spiralling-costs-all-you-need-to-know", False),
    ("26 Dec 2023", "Africa", "Ethiopia misses a US$33 million bond payment and becomes Africa's third default since 2020.",
     "Voice of America, 26 Dec 2023",
     "https://www.voaafrica.com/a/ethiopia-formally-defaults-on-sovereign-debt-/7412827.html", False),
    ("26 Mar 2024", "Africa", "World cocoa price passes US$10,000 per tonne for the first time after poor West African "
     "harvests.", "CNBC, 26 Mar 2024",
     "https://www.cnbc.com/2024/03/26/cocoa-prices-hit-10000-per-metric-ton-for-the-first-time-ever.html", False),
    ("16 Jul 2024", "Ghana", "2023/24 cocoa output is about half of the average, 429,323 tonnes near the end of the harvest "
     "(Reuters).", "MyJoyOnline, 16 Jul 2024",
     "https://myjoyonline.com/ghanas-cocoa-output-is-half-of-average-with-harvest-almost-complete", True),
    ("11 Sep 2024", "Ghana", "Producer price for 2024/25 set at GH¢48,000 per tonne, up 129 percent from the start of "
     "2023/24.", "COCOBOD statement, 11 Sep 2024",
     "https://cocobod.gh/news/review-of-the-producer-price-of-cocoa-for-the-20242025-cocoa-season-wednesday-11th-september-2024", True),
    ("3 Oct 2024", "Ghana", "Eurobond restructuring completed: 98 percent of holders of US$13 billion exchange.",
     "Ghana News Agency, 3 Oct 2024",
     "https://gna.org.gh/2024/10/ghana-completes-external-debt-restructuring-with-eurobond-holders/", True),
    ("9 Dec 2024", "Ghana", "John Mahama declared winner of the presidential election with 56.55 percent.",
     "Graphic Online", "https://www.graphic.com.gh/news/politics/electoral-commission-declares-winner-of-ghanas-2024-presidential-election.html", True),
    ("29 Jan 2025", "Africa", "Mali, Burkina Faso and Niger leave ECOWAS.", "ECOWAS press statement, 29 Jan 2025",
     "https://www.ecowas.int/?p=110341", False),
    ("2 Apr 2025", "Ghana", "Ghana Gold Board Act, 2025 signed: GoldBod becomes the sole buyer and exporter of "
     "small-scale gold.", "Ghana News Agency, 8 Apr 2025",
     "https://gna.org.gh/2025/04/ghana-gold-board-the-dynamics-nuances-and-significance/", True),
    ("Apr 2025", "Ghana", "United States imposes a 10 percent tariff on imports from Ghana; Ghana seeks renewal of AGOA "
     "trade preferences.", "Ghana News Agency, 9 Jun 2025",
     "https://gna.org.gh/2025/06/ghana-engages-us-on-agoa-renewal-tariffs-and-trade-balance-amid-america-first-push/", True),
    ("1 Oct 2025", "Ghana", "Inflation falls to 9.4 percent in September 2025, the first single-digit rate in four years.",
     "Citi Newsroom, 1 Oct 2025",
     "https://citinewsroom.com/2025/10/inflation-falls-to-9-4-in-september-first-single-digit-in-four-years/", True),
    ("2025", "Ghana", "The cedi gains more than 40 percent against the US dollar, the strongest currency in Africa in 2025 "
     "(IMF data).", "allAfrica, 27 Jan 2026", "https://allafrica.com/stories/202601270351.html", False),
    ("17 Mar 2026", "Ghana", "Economy grew 6.0 percent in 2025 (Ghana Statistical Service).", "Ghana News Agency, 17 Mar 2026",
     "https://gna.org.gh/2026/03/ghanas-economy-grows-by-six-per-cent-in-2025-gss/", True),
    ("Jan to Mar 2026", "Ghana", "World cocoa price falls from US$5,018 to US$3,241 per tonne.",
     "2026 Mid-Year Fiscal Policy Review, PDF page 24", DOCS["MY2026"][1], True),
    ("28 Jul 2026", "Ghana", "IMF completes the sixth and final review of the US$3 billion programme (final US$371 million).",
     "Citi Newsroom, 28 Jul 2026",
     "https://www.citinewsroom.com/2026/07/imf-approves-final-review-of-ghanas-3bn-bailout-programme/", True),
    ("Aug 2026", "Ghana", "2025/26 cocoa production recovers to 771,000 tonnes.", "2027 Budget Statement, PDF page 121",
     DOCS["B2027"][1], True),
    ("25 Sep 2026", "Ghana", "2026/27 producer price set at GH¢42,400 per tonne under the Ghana Cocoa Board Act, 2026 "
     "(Act 1182), which gives farmers at least 70 percent of the realised FOB price.", "Ghana News Agency, 26 Sep 2026",
     "https://gna.org.gh/2026/09/ghana-opens-2026-27-cocoa-season-with-producer-price-of-ghc-42400-per-tonne/", True),
    ("2 Nov 2026", "Ghana", "Ghana Meteorological Agency warns of a very strong El Nino (96 percent probability for "
     "November 2026 to January 2027).", "Ghana News Agency, 2 Nov 2026",
     "https://gna.org.gh/2026/11/gmet-urges-ministries-to-lead-coordinated-action-against-el-nino-threat/", True),
]

TEMP_SOURCES = [
    ("NOAA Climate Prediction Center, CPC Global Daily Temperature (main temperature data)",
     "https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html"),
    ("World Bank Climate Change Knowledge Portal, ERA5 hot days and CRU temperature for Ghana (cross-check)",
     "https://climateknowledgeportal.worldbank.org/country/ghana"),
    ("World Bank Climate Change Knowledge Portal data API, ERA5 hot days for Ghana (the file used)",
     "https://cckpapi.worldbank.org/cckp/v1/era5-x0.25_timeseries_hd35_timeseries_annual_1950-2024_mean_historical_era5_x0.25_mean/GHA?_format=json"),
    ("Ghana Meteorological Agency, station data request form (Ghanaian station data, requested)",
     "https://www.meteo.gov.gh/data-request/"),
    ("geoBoundaries, Ghana regions (16 regions)", "https://www.geoboundaries.org/api/current/gbOpen/GHA/ADM1/"),
    ("Schlenker and Roberts (2009), Nonlinear temperature effects indicate severe damages to U.S. crop yields under "
     "climate change, PNAS 106(37): 15594-15598", "https://doi.org/10.1073/pnas.0906865106"),
]

CCKP = ("https://cckpapi.worldbank.org/cckp/v1/era5-x0.25_timeseries_{v}_timeseries_annual_1950-2024_mean_"
        "historical_era5_x0.25_mean/GHA?_format=json")


def era5_national():
    """ERA5 national indices for Ghana from the World Bank CCKP (CC BY 4.0)."""
    out = {}
    for v in ("hd35", "tasmax"):
        p = fetch(CCKP.format(v=v), RAW / "cckp_era5" / f"{v}.json", note=f"ERA5 {v} via World Bank CCKP, Ghana")
        d = json.load(open(p))["data"]["GHA"]
        out[v] = pd.Series({int(k[:4]): x for k, x in d.items()})
    return pd.DataFrame(out).rename(columns={"hd35": "era5_hot_days_ge35", "tasmax": "era5_tmax_mean_c"})


def cru_national():
    c = pd.read_csv(CLEAN / "cru_national_monthly.csv")
    g = c.groupby("year").tmax_c.agg(["mean", "size"])
    return g.loc[g["size"] == 12, "mean"].rename("cru_tmax_mean_c")


def gss_cocoa():
    g = pd.read_csv(CLEAN / "gss_qgdp_agric_constant2013.csv")
    a = g.groupby("year").agg(cocoa_ghs_m=("cocoa", "sum"), quarters=("quarter", "size"),
                              status=("status", lambda s: "/".join(sorted(set(s))))).reset_index()
    a = a[a.quarters == 4].drop(columns="quarters")
    a["growth_pct"] = (a.cocoa_ghs_m.pct_change() * 100).round(1)
    return a[a.year >= 2015].reset_index(drop=True)


HEAD = Font(bold=True, color="FFFFFF")
FILL = PatternFill("solid", fgColor="4F6D7A")
WRAP = Alignment(wrap_text=True, vertical="top")


def sheet(wb, title, header, rows, widths, note=None):
    ws = wb.create_sheet(title)
    r0 = 1
    if note:
        ws.cell(1, 1, note).alignment = Alignment(wrap_text=True, vertical="top")
        ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(header))
        ws.row_dimensions[1].height = 15 * max(2, len(note) // 110 + 1)
        r0 = 3
    for j, h in enumerate(header, 1):
        c = ws.cell(r0, j, h)
        c.font, c.fill, c.alignment = HEAD, FILL, WRAP
    for i, row in enumerate(rows, r0 + 1):
        for j, v in enumerate(row, 1):
            if isinstance(v, float) and v != v:
                v = None  # missing values stay blank
            c = ws.cell(i, j, v)
            c.alignment = WRAP
            if isinstance(v, str) and v.startswith("http"):
                c.hyperlink = v
                c.font = Font(color="0563C1", underline="single")
            if isinstance(v, (int, float)) and not isinstance(v, bool):
                c.number_format = "#,##0" if float(v).is_integer() and abs(v) > 999 else "0.0"
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(j)].width = w
    ws.freeze_panes = ws.cell(r0 + 1, 1)
    return ws


def main():
    temp = pd.read_csv(CLEAN / "temperature_region_annual.csv")
    era5 = era5_national()
    cru = cru_national()
    gss = gss_cocoa()

    wb = Workbook()
    ws = wb.active
    ws.title = "Read me"
    readme = [
        "Cocoa production, economic timeline and temperature by region",
        "Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder, November 2026.",
        "",
        "This file answers the three requests from our meeting. Every number has a source and a link on its sheet.",
        "1. Cocoa - government figures: Ghana's cocoa production or purchases for each crop year from 2016/17 to 2025/26, "
        "each taken from a COCOBOD annual report, a Ministry of Finance document or the State Interests and Governance "
        "Authority, with the PDF page and the exact wording. Where two documents give different numbers, both are shown.",
        "2. Cocoa - why it changed: what the same government documents say caused each rise or fall.",
        "3. Cocoa GDP (GSS): the Ghana Statistical Service's value added of the cocoa sector, a second government measure.",
        "4. Timeline: major changes in Ghana's economy and in Africa, 2020 to 2026, with a news or government link for each.",
        "5. Temperature sheets: temperature, hot days and extreme heat for each of Ghana's 16 regions and every year from "
        "1981 to 2025.",
        "",
        "Temperature definitions",
        "Hot days: days when the day's maximum temperature reached 35 C or more.",
        "Extreme degree days above 30 C: how far, and for how long, temperature went above 30 C during the year. One degree "
        "above 30 C for a full day counts as 1. This is the 'extreme heat degree days' measure of Schlenker and Roberts (2009).",
        "Mean daily maximum: the average of each day's highest temperature over the year.",
        "",
        "Bad minimum temperature in 2023. NOAA CPC's daily minimum temperature for 2023 is wrong over much of Ghana "
        "(parts of Oti, Volta and the north read 10 to 17 C below normal for months). CRU, built from station records, "
        "puts 2023 slightly warmer than normal. Every 2023 measure that uses the daily minimum (mean minimum, mean "
        "temperature, warm nights, extreme and growing degree days) is left blank; nothing is put in its place. In 2022 "
        "and 2024 the minimum reads about 0.6 to 0.7 C lower than CRU; those values are kept and marked 'caution' "
        "(it lowers extreme degree days by about 4 percent). Maximum temperature, hottest day and hot days are not "
        "affected and are complete for every year.",
        "",
        "Temperature source. No Ghanaian institution publishes daily temperature for download; the Ghana Meteorological "
        "Agency (GMet) supplies station data on request, and that request is being prepared. Until then the figures come "
        "from NOAA's CPC Global Daily Temperature, which is built from weather-station reports (Ghana's synoptic stations "
        "among them) and spread over a half-degree grid. Each region's value is the average of the grid cells that cover it.",
        "Cross-check: the sheet 'Temperature - national check' compares the average of the regions with two other "
        "series for Ghana as a whole, ERA5 and CRU, from the World Bank Climate Change Knowledge Portal.",
        "",
        "Page numbers are the page counter in a PDF reader, which can differ from the number printed on the page.",
    ]
    for i, line in enumerate(readme, 1):
        c = ws.cell(i, 1, line)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1 or line in ("Temperature definitions",):
            c.font = Font(bold=True, size=13 if i == 1 else 11)
    ws.column_dimensions["A"].width = 120

    sheet(wb, "Cocoa - government figures",
          ["Crop year (Oct-Sep)", "Tonnes", "What the figure measures", "Document", "PDF page", "Exact wording", "Link"],
          [(y, t, m, DOCS[d][0], p, w, DOCS[d][1]) for y, t, m, d, p, w in COCOA],
          [12, 12, 26, 44, 9, 70, 60],
          note="Ghana's cocoa crop by season from Ghanaian government documents. COCOBOD measures production as the cocoa "
               "it buys from farmers (purchases). Documents published at different times revise the figures slightly, "
               "so every version found is listed. For 2023/24 and 2024/25 the only published government figures found "
               "are purchases for COCOBOD's financial year (October to September, the same months as the crop year), "
               "from management accounts reported to SIGA.")
    sheet(wb, "Cocoa - why it changed",
          ["Period", "Document", "PDF page", "What the document says", "Link"],
          [(y, DOCS[d][0], p, s, DOCS[d][1]) for y, d, p, s in STATEMENTS],
          [16, 44, 9, 90, 60])
    sheet(wb, "Cocoa GDP (GSS)",
          ["Year", "Cocoa value added (GH¢ million, constant 2013 prices)", "Growth (%)", "GSS status"],
          gss.itertuples(index=False, name=None), [8, 24, 12, 18],
          note="Ghana Statistical Service, Rebased GDP quarterly bulletin 2006 to 2026Q2 (September 2026 edition), sheet "
               "'Constant GDP_Agric', quarters summed to calendar years. GSS revises recent years: the 2025 Budget "
               "reported -22.4 percent for 2024; the September 2026 bulletin gives -21.5 percent. Source: "
               "https://statsghana.gov.gh/")
    sheet(wb, "Timeline", ["Date", "Ghana or Africa", "What happened", "Source", "Link"],
          [(d, a, e, s, u) for d, a, e, s, u, _ in TIMELINE], [16, 10, 80, 36, 60],
          note="Major changes in Ghana's economy and in Africa, 2020 to 2026. Ghanaian outlets and government documents "
               "are used wherever one reported the event. Every link was opened on 25 November 2026.")

    cols = ["region", "year", "tmean_c", "tmax_mean_c", "tmin_mean_c", "tmax_highest_c", "hot_days_tmax_ge35",
            "hot_days_tmax_ge40", "warm_nights_tmin_ge25", "edd_above30", "gdd_10_30", "tmax_anom_c", "days_missing", "tmin_quality"]
    names = ["Region", "Year", "Mean temperature (C)", "Mean daily maximum (C)", "Mean daily minimum (C)",
             "Hottest day (C)", "Hot days (max >= 35 C)", "Very hot days (max >= 40 C)", "Warm nights (min >= 25 C)",
             "Extreme degree days above 30 C", "Growing degree days 10-30 C", "Mean daily maximum minus 1991-2020 average (C)",
             "Days with no data", "Minimum temperature quality"]
    sheet(wb, "Temperature by region-year", names, temp[cols].itertuples(index=False, name=None),
          [14, 7] + [13] * 12,
          note="One row per region and year, 1981 to 2025. Source: NOAA CPC Global Daily Temperature, averaged over each "
               "region. Definitions are on the 'Read me' sheet. Blank cells in 2023 are values removed because CPC's "
               "minimum temperature is wrong that year; 'caution' marks 2022 and 2024 (see 'Read me').")
    for title, col, note in [
        ("Hot days by region", "hot_days_tmax_ge35", "Number of days in the year with a maximum temperature of 35 C or more."),
        ("Extreme heat by region", "edd_above30", "Extreme degree days above 30 C in the year (see 'Read me'). 2023 is "
         "blank: CPC's minimum temperature is wrong that year. 2022 and 2024 may be about 4 percent too low."),
        ("Max temperature by region", "tmax_mean_c", "Average daily maximum temperature in the year, C."),
    ]:
        wide = temp.pivot(index="year", columns="region", values=col).round(1)
        rows = [(y, *vals) for y, vals in zip(wide.index, wide.values.tolist())]
        sheet(wb, title, ["Year"] + list(wide.columns), rows, [7] + [12] * wide.shape[1], note=note)

    nat = temp.groupby("year")[["tmax_mean_c", "hot_days_tmax_ge35"]].mean().add_prefix("cpc_regions_avg_")
    check = nat.join(era5, how="left").join(cru, how="left").reset_index().round(2)
    sheet(wb, "Temperature - national check",
          ["Year", "Mean daily max, average of 16 regions (CPC)", "Hot days >= 35 C, average of 16 regions (CPC)",
           "Hot days >= 35 C, Ghana (ERA5)", "Mean daily max, Ghana (ERA5)", "Mean daily max, Ghana (CRU)"],
          check[["year", "cpc_regions_avg_tmax_mean_c", "cpc_regions_avg_hot_days_tmax_ge35", "era5_hot_days_ge35",
                 "era5_tmax_mean_c", "cru_tmax_mean_c"]].itertuples(index=False, name=None),
          [7, 18, 18, 16, 16, 16],
          note="Three independent sources for Ghana as a whole. ERA5 and CRU come from the World Bank Climate Change "
               "Knowledge Portal (national only; it gives no regional series). The regional average is an unweighted "
               "mean of the 16 regions, so it differs in level from a national average weighted by area.")

    src = [(n, u) for n, u in {DOCS[k][0]: DOCS[k][1] for k in DOCS}.items()]
    src += TEMP_SOURCES
    src += [("Ghana Statistical Service, national accounts", "https://statsghana.gov.gh/")]
    sheet(wb, "Sources", ["Source", "Link"], src, [90, 90])
    wb.save(OUT)

    corr = check[["cpc_regions_avg_tmax_mean_c", "era5_tmax_mean_c", "cru_tmax_mean_c",
                  "cpc_regions_avg_hot_days_tmax_ge35", "era5_hot_days_ge35"]].corr().round(2)
    n9120 = temp[temp.year.between(1991, 2020)].groupby("region")
    r1625 = temp[temp.year.between(2016, 2025)].groupby("region")
    region = pd.DataFrame({
        "tmax_9120": n9120.tmax_mean_c.mean(), "tmax_1625": r1625.tmax_mean_c.mean(),
        "hot_9120": n9120.hot_days_tmax_ge35.mean(), "hot_1625": r1625.hot_days_tmax_ge35.mean(),
        "edd_9120": n9120.edd_above30.mean(), "edd_1625": r1625.edd_above30.mean(),
    }).round(1).reset_index()
    content = dict(
        docs={k: list(v) for k, v in DOCS.items()},
        cocoa=[dict(year=y, tonnes=t, measure=m, doc=d, page=p, wording=w) for y, t, m, d, p, w in COCOA],
        statements=[dict(period=y, doc=d, page=p, text=s) for y, d, p, s in STATEMENTS],
        gss=gss.to_dict("records"),
        timeline=[dict(date=d, area=a, event=e, source=s, url=u, ghanaian=g) for d, a, e, s, u, g in TIMELINE],
        temp_sources=[dict(name=n, url=u) for n, u in TEMP_SOURCES],
        region=region.to_dict("records"),
        national=check.to_dict("records"),
        corr=corr.to_dict(),
    )
    def clean(x):
        """NaN is not valid JSON; write missing values as null."""
        if isinstance(x, dict):
            return {k: clean(v) for k, v in x.items()}
        if isinstance(x, list):
            return [clean(v) for v in x]
        if isinstance(x, float) and x != x:
            return None
        return x
    content = json.loads(json.dumps(content, default=float))
    JSON_OUT.write_text(json.dumps(clean(content), indent=1, ensure_ascii=False, allow_nan=False))
    print(f"Wrote {OUT.name} and {JSON_OUT.name}")
    print(corr)
    print(region)


if __name__ == "__main__":
    main()
