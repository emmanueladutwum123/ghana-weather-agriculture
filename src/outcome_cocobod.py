"""Ghana Cocoa Board (COCOBOD): cocoa purchases by region and annual report highlights.

1. Regional cocoa purchases, tonnes, by crop year (October to September),
   1969/70 to 2019/20, from the table on
       https://cocobod.gh/cocoa-purchases
   Columns as COCOBOD labels them: Ashanti, Brong Ahafo, Eastern, Central,
   Western North, Western South, Volta, Total. COCOBOD's "Western North"
   column holds the whole of the former Western Region in every year (it is
   the leading producer back to 1984/85, long before the 2018 split), and
   "Western South" is N/A in every row. The column names are kept as
   published; the README explains this. 1976/77 is not in the table.
   Purchases (graded and sealed cocoa bought from farmers) are COCOBOD's
   measure of production.

2. Annual report "Financial Highlights" (2012/13 to 2020/21 reports on
       https://cocobod.gh/resources/annual-report ):
   producer price (GH cedi per tonne, main crop), cocoa purchased (tonnes),
   achieved FOB price (US$ per tonne). Each report gives the current and the
   previous crop year; both are kept, tagged by report, because COCOBOD
   revises figures between reports. Values are read from the PDF text with
   code. A value that cannot be read cleanly is left missing, never typed in.

COCOBOD's website states no reuse licence, so the raw files go in
data/raw/cocobod/ (gitignored) and the scripts download them again.

Clean: data/clean/cocobod_regional_purchases.csv  (long: crop_year, region, tonnes)
       data/clean/cocobod_annual_report_highlights.csv
"""
import re
import subprocess

import pandas as pd

from common import CLEAN, RAW, check_not_html, fetch

PURCHASES_URL = "https://cocobod.gh/cocoa-purchases"
REPORT_BASE = "https://cocobod.gh/resource_files/"
REPORTS = {
    "2012/13": "44-annual-report-and-financial-statements-2012-2013.pdf",
    "2014/15": "46th-annual-report-and-financial-statements-2014-2015.pdf",
    "2015/16": "47-annual-report-and-financial-statements-2015-2016.pdf",
    "2016/17": "48th-annual-report-and-financial-statements-2016-2017.pdf",
    "2017/18": "49th-annual-report-and-financial-statements-2017-2018.pdf",
    "2018/19": "50th-annual-report-and-financial-statements-2018-2019.pdf",
    "2019/20": "51st-annual-report-and-financial-statements-2019-2020.pdf",
    "2020/21": "52nd-annual-report-and-financial-statements-2020-2021.pdf",
}
OUT = RAW / "cocobod"


def num(s):
    s = s.strip().replace(",", "")
    if s in ("", "N/A", "-"):
        return None
    return float(s)


def regional_purchases():
    path = fetch(PURCHASES_URL, OUT / "cocoa_purchases_page.html", note="COCOBOD regional cocoa purchases page")
    html = path.read_text(encoding="utf-8", errors="replace")
    rows = []
    header = None
    for tr in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", c)).strip()
                 for c in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
        if cells and cells[0] == "No.":
            header = cells
            continue
        if header and len(cells) == len(header):
            rows.append(dict(zip(header, cells)))
    if not rows:
        raise ValueError("COCOBOD purchases table not found; the page layout may have changed")
    regions = header[2:-2]  # between Crop Year and Total / Leading Producer
    long = []
    for r in rows:
        for reg in regions + ["Total"]:
            long.append(dict(crop_year=r["Crop Year"], region=reg, tonnes=num(r[reg])))
    df = pd.DataFrame(long)
    # Check: the regions sum to the published total in every year.
    wide = df.pivot(index="crop_year", columns="region", values="tonnes")
    diff = (wide[regions].sum(axis=1, min_count=1) - wide["Total"]).abs()
    df["start_year"] = df.crop_year.str[:4].astype(int)
    df = df.sort_values(["start_year", "region"])
    df.to_csv(CLEAN / "cocobod_regional_purchases.csv", index=False)
    bad = diff[diff > 1]
    print(f"COCOBOD regional purchases: {wide.shape[0]} crop years "
          f"{df.crop_year.iloc[0]} to {df.crop_year.iloc[-1]}, regions {regions}")
    if len(bad):
        print("  regions do not sum to the published total (tonnes off):", bad.to_dict())
    return df


# One pattern per item. Each must match a line that ends in two numbers
# (current year, previous year) optionally followed by a % change.
ITEMS = {
    "producer_price_ghs_t": r"Main Crop \(Cocoa\)",
    "purchases_t": r"Cocoa (?:Purchased|\(purchases\))",
    "fob_usd_t": r"Achieved F\.O\.B",
}
NUM = r"\(?-?[\d,]+(?:\.\d+)?\)?"


def report_highlights():
    rows = []
    for year, fname in REPORTS.items():
        pdf = fetch(REPORT_BASE + fname, OUT / fname, note=f"COCOBOD annual report {year}", timeout=600)
        check_not_html(pdf)
        text = subprocess.run(["pdftotext", "-layout", "-l", "8", str(pdf), "-"],
                              capture_output=True, text=True, check=True).stdout
        # Column order: the header line nearest above the items, e.g. "2019/20   2018/19   % CHANGE".
        hdr = re.search(r"(\d{4}/\d{2})\*?\s+(\d{4}/\d{2})\*?\s+% ?CHANGE", text, re.I)
        for item, pat in ITEMS.items():
            value_cur = value_prev = None
            m = re.search(pat + r"[^\n]*?\s(" + NUM + r")\s+(" + NUM + r")(?:\s+(?:" + NUM + r"|-))?\s*$",
                          text, re.I | re.M)
            if hdr and m:
                a, b = (num(x.strip("()")) for x in m.groups())
                cols = dict(zip(hdr.groups(), (a, b)))
                for cy, v in cols.items():
                    rows.append(dict(report=year, crop_year=cy, item=item, value=v,
                                     source_line=m.group(0).strip()))
            else:
                rows.append(dict(report=year, crop_year=year, item=item, value=None,
                                 source_line="not read: table layout not parsed"))
    df = pd.DataFrame(rows)
    df.to_csv(CLEAN / "cocobod_annual_report_highlights.csv", index=False)
    print(f"COCOBOD annual reports: {df.value.notna().sum()} values read, "
          f"{df.value.isna().sum()} left missing")
    return df


def main():
    regional_purchases()
    report_highlights()


if __name__ == "__main__":
    main()
