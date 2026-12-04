"""Regional context variables and drought records (Professor Mazumder's 30 November 2026 requests).

1. Ghana Statistical Service (GSS), 2021 Population and Housing Census, General Report
   Volumes 3C, 3D and 3E: population, urban share, ethnic groups, literacy, education (share
   with tertiary education among people aged 3+ who have ever attended school) and
   employment by industry for the 16 regions. Read from the PDF tables as printed.
2. NADMO disaster database (DesInventar, Ghana): every record coded as drought or as pest
   and insect infestation, with region, district, date and losses as entered by NADMO.

Outputs:
    data/clean/census2021_region.csv
    data/clean/nadmo_desinventar_drought_pest.csv

Nothing is filled or estimated. A share is a ratio of two printed counts from the same table.

Run from the repository root:
    .venv/bin/python src/regional_context.py
"""
import csv
import re
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"

CENSUS = "https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemesub/"
CENSUS_FILES = {
    "3C": ("2021_PHC_Vol3C_Background_Characteristics.pdf",
           "https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemelist/"
           "2021%20PHC%20General%20Report%20Vol%203C_Background%20Characteristics_181121.pdf"),
    "3D": ("2021_PHC_Vol3D_Literacy_and_Education.pdf",
           CENSUS + "2021%20PHC%20General%20Report%20Vol%203D_Literacy%20and%20Education.pdf"),
    "3E": ("2021_PHC_Vol3E_Economic_Activity.pdf",
           CENSUS + "2021%20PHC%20General%20Report%20Vol%203E_Economic%20Activity.pdf"),
}
DESINVENTAR = "https://www.desinventar.net/DesInventar/download/DI_export_gha.zip"

# Column order of every regional table in the 2021 census General Report.
REGIONS = ["Western", "Central", "Greater Accra", "Volta", "Eastern", "Ashanti",
           "Western North", "Ahafo", "Bono", "Bono East", "Oti", "Northern", "Savannah",
           "North East", "Upper East", "Upper West"]


def fetch(url, path):
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        path.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return path


def pdf_lines(path):
    out = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True,
                         text=True, check=True).stdout
    return out.splitlines()


def row_after(lines, table_title, label, skip=0):
    """Numbers on the first line starting with `label` after the table heading.

    Returns the national total followed by the 16 regional values (the printed
    national percent column is dropped)."""
    starts = [i for i, ln in enumerate(lines) if ln.strip().upper().startswith(table_title.upper())]
    start = starts[-1]  # the first hit is the list of tables at the front of the report
    seen = 0
    for ln in lines[start:start + 400]:
        if re.match(r"\s*" + re.escape(label) + r"\s+[\d,]", ln):
            if seen == skip:
                nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", ln[len(label) + 1:])]
                if len(nums) != 18:
                    raise ValueError(f"{table_title} / {label}: expected 18 numbers, got {len(nums)}")
                return [nums[0]] + nums[2:]
            seen += 1
    raise ValueError(f"{table_title} / {label}: row not found")


def census():
    lines = {}
    for vol, (name, url) in CENSUS_FILES.items():
        lines[vol] = pdf_lines(fetch(url, RAW / "gss_census" / name))
    c, d, e = lines["3C"], lines["3D"], lines["3E"]

    t51 = "TABLE 5.1: POPULATION BY SEX, NATIONALITY"
    pop = row_after(c, t51, "Both Sexes")
    urban = row_after(c, "TABLE 5.2: POPULATION BY SEX, NATIONALITY", "Both Sexes")
    eth_t = "TABLE 5.5: GHANAIANS BY MAJOR ETHNIC GROUP"
    eth_total = row_after(c, eth_t, "All locality types")
    groups = {"Akan": "Akan", "Ga-Dangme": "Ga.Dangme", "Ewe": "Ewe", "Guan": "Guan",
              "Gurma": "Gurma", "Mole-Dagbani": "Mole-Dagbani", "Grusi": "Grusi",
              "Mande": "Mande", "Others": "Others"}
    eth = {g: row_after(c, eth_t, lab) for g, lab in groups.items()}

    lit_t = "TABLE 5.1: POPULATION 6 YEARS AND OLDER BY LITERACY STATUS"
    lit_total = row_after(d, lit_t, "Total")
    literate = row_after(d, lit_t, "Literate")
    edu_t = "TABLE 5.15: POPULATION 3 YEARS AND OLDER BY HIGHEST LEVEL OF EDUCATION"
    edu_total = row_after(d, edu_t, "Total")
    tertiary_rows = ["Tertiary-Higher National Diploma", "Tertiary - Bachelor's Degree",
                     "Tertiary - Master's Degree", "Tertiary - Doctoral Degree"]
    tertiary = [sum(v) for v in zip(*[row_after(d, edu_t, r) for r in tertiary_rows])]
    # "Tertiary - Postgraduate Certificate/Diploma" is printed over two lines with a
    # broken label, so it is read separately.
    pg = None
    start = [i for i, ln in enumerate(d) if ln.strip().upper().startswith(edu_t)][-1]
    for ln in d[start:start + 60]:
        if ln.strip().startswith("Tertiary") and "Postgraduate" in ln:
            nums = [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", ln)]
            pg = [nums[0]] + nums[2:]
            break
    tertiary = [a + b for a, b in zip(tertiary, pg)]

    ind_t = "TABLE 5.11: EMPLOYED POPULATION 15 YEARS AND OLDER BY INDUSTRY"
    emp = row_after(e, ind_t, "Total")
    agri = row_after(e, ind_t, "Agriculture, forestry and fishing")
    mining = row_after(e, ind_t, "Mining and quarrying")

    rows = []
    for k, name in enumerate(["Ghana"] + REGIONS):
        r = {"region": name,
             "population_2021": int(pop[k]),
             "urban_population_2021": int(urban[k]),
             "urban_share_pct": round(100 * urban[k] / pop[k], 1),
             "literacy_rate_6plus_pct": round(100 * literate[k] / lit_total[k], 1),
             "tertiary_share_of_ever_schooled_pct": round(100 * tertiary[k] / edu_total[k], 1),
             "employed_15plus": int(emp[k]),
             "agriculture_share_of_employed_pct": round(100 * agri[k] / emp[k], 1),
             "mining_share_of_employed_pct": round(100 * mining[k] / emp[k], 1),
             "ghanaians_2021": int(eth_total[k])}
        for g in groups:
            r[f"ethnic_{g.lower().replace('-', '_')}_pct"] = round(100 * eth[g][k] / eth_total[k], 1)
        rows.append(r)
    # Check: the regions add up to the national total in every count used.
    for col in ["population_2021", "urban_population_2021", "employed_15plus", "ghanaians_2021"]:
        assert sum(r[col] for r in rows[1:]) == rows[0][col], col
    out = CLEAN / "census2021_region.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"census: {len(rows) - 1} regions -> {out.relative_to(ROOT)}")


def desinventar():
    z = fetch(DESINVENTAR, RAW / "desinventar" / "DI_export_gha.zip")
    keep = ["serial", "evento", "name0", "name1", "fechano", "fechames", "fechadia", "lugar",
            "muertos", "afectados", "vivdest", "vivafec", "nhectareas", "valorloc", "fuentes"]
    names = {"evento": "event", "name0": "region", "name1": "district", "fechano": "year",
             "fechames": "month", "fechadia": "day", "lugar": "place", "muertos": "deaths",
             "afectados": "people_affected", "vivdest": "houses_destroyed",
             "vivafec": "houses_damaged", "nhectareas": "crop_hectares_damaged",
             "valorloc": "loss_ghs", "fuentes": "source"}
    rows, section = [], None
    with zipfile.ZipFile(z) as zf, zf.open("DI_export_gha.xml") as fh:
        for ev, el in ET.iterparse(fh, events=("start", "end")):
            if ev == "start" and el.tag in ("fichas", "eventos", "regiones", "extension",
                                            "lev0", "lev1", "lev2", "datamodel"):
                section = el.tag
            if ev == "end" and el.tag == "TR":
                if section == "fichas":
                    rec = {c.tag: (c.text or "").strip() for c in el}
                    if rec.get("evento", "").upper() in ("DROUGHT", "PEST AND INSECT INFESTATION"):
                        rec["comment"] = re.sub(r"\s+", " ", rec.get("di_comments", "") or "")
                        rows.append(rec)
                el.clear()
    rows.sort(key=lambda r: (r["evento"], r["fechano"], r["fechames"].zfill(2), r["name0"]))
    out = CLEAN / "nadmo_desinventar_drought_pest.csv"
    with out.open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow([names.get(k, k) for k in keep] + ["comment"])
        for r in rows:
            w.writerow([r.get(k, "").title() if k in ("name0", "name1") else r.get(k, "")
                        for k in keep] + [r["comment"]])
    print(f"desinventar: {len(rows)} drought and pest records -> {out.relative_to(ROOT)}")


def main():
    census()
    desinventar()


if __name__ == "__main__":
    main()
