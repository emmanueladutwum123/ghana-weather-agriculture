"""Figures, tables and references.bib for the capstone proposal (proposal/main.tex), built from
the Stata datasets in stata/data/ so the proposal, Stata files and Excel workbook agree.

Run from the repository root:
    .venv/bin/python stata/build_stata_data.py
    .venv/bin/python proposal/make_assets.py
then compile proposal/main.tex (Overleaf: pdfLaTeX; locally: tectonic) and make the Word version
with proposal/make_word.sh.
"""
import json
import re
import shutil
import sys
import unicodedata
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "proposal"
FIG, TAB = P / "figures", P / "tables"
DTA = ROOT / "stata" / "data"
sys.path.insert(0, str(ROOT / "stata"))
sys.path.insert(0, str(ROOT / "handover"))
from references import REFS  # noqa: E402
import climate_cocoa_regions_content as C  # noqa: E402

plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "savefig.bbox": "tight"})
AREAS = ["Western + Western North", "Ashanti", "Bono + Bono East + Ahafo", "Eastern", "Central", "Volta + Oti"]
COLORS = ["#8c2d04", "#cc4c02", "#ec7014", "#3f7f3f", "#2b6c9e", "#7a5195"]


def read(name):
    return pd.read_stata(DTA / f"{name}.dta", convert_categoricals=False)


# ------------------------------------------------------------------ references.bib
def esc(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")


def all_refs():
    out = dict(REFS)
    for g, cit, doi, f, rel in C.LIT:
        url = f"https://doi.org/{doi}"
        if not any(url.lower() in v[0].lower() for v in out.values()):
            out["LIT_" + doi] = (f"{cit} {url}", url, "")
    return out


def bibkey(apa, used):
    a = unicodedata.normalize("NFKD", apa).encode("ascii", "ignore").decode()
    first = re.split(r"[,.(]", a)[0].strip()
    year = re.search(r"\((\d{4}[a-z]?|n\.d\.-?[a-z]?)", a).group(1)
    key = re.sub(r"[^A-Za-z0-9]", "", first) + re.sub(r"[^A-Za-z0-9]", "", year)
    base, n = key, 0
    while key in used:
        n += 1
        key = base + "xyzw"[n - 1]
    used.add(key)
    return key


def make_bib():
    cache_path = P / "crossref_bibtex.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    entries, keymap, used = [], {}, set()
    for k, (apa, url, short) in all_refs().items():
        key = bibkey(apa, used)
        keymap[k] = key
        m = re.search(r"https://doi.org/(\S+)", apa)
        if m and k not in ("WL2001",):
            doi = m.group(1)
            if doi not in cache:
                req = urllib.request.Request("https://doi.org/" + doi, headers={
                    "Accept": "application/x-bibtex; charset=utf-8", "User-Agent": "capstone-bib/1.0"})
                cache[doi] = urllib.request.urlopen(req, timeout=60).read().decode()
            b = cache[doi].strip()
            b = re.sub(r"^@(\w+)\{[^,]+,", lambda mm: f"@{mm.group(1)}{{{key},", b, count=1)
            b = re.sub(r",\s*month=\w+", "", b)
            b = re.sub(r",\s*url=\{[^}]*\}", "", b)
            b = re.sub(r"<[^>]+>", "", b).replace("&amp;", r"\&")
            year = re.search(r"\((\d{4})", apa).group(1)       # use the APA year (print year)
            b = re.sub(r"year=\{\d{4}\}", f"year={{{year}}}", b)
            entries.append(b)
            continue
        author = re.split(r"\.\s*\((?:\d{4}|n\.d\.)", apa)[0]
        yr = re.search(r"\((\d{4})", apa)
        body = re.sub(r"^.*?\((?:\d{4}[a-z]?|n\.d\.-?[a-z]?)[^)]*\)\.\s*", "", apa)
        title = re.split(r"\.\s+(?=Retrieved|https?://|Republic|National Oceanic|United Nations|University of|Living Income|GSS Micro|FAO Micro|MyJoyOnline\.|Ministry of Finance, Republic|StataCorp LLC|Blackwell)", body)[0]
        if title.endswith("."):
            title = title[:-1]
        if re.search(r",\s+[A-Z]\.", author):  # people: "Surname, A. B., Surname, C., & Surname, D."
            people = re.findall(r"([^,&]+?),\s*((?:[A-Z][a-z]?\.\s?-?)+)", author.replace("&", "") + ".")
            authors = " and ".join(f"{esc(sn.strip())}, {ini.strip()}" for sn, ini in people)
        else:  # institutions
            authors = " and ".join("{%s}" % esc(a.strip()) for a in re.split(r",\s*&\s*|\s*&\s*", author))
        note = re.search(r"Retrieved ([A-Za-z]+ \d+, \d{4})", apa)
        publisher = re.search(r"\.\s+(Living Income Community of Practice|StataCorp LLC|Blackwell Science|MyJoyOnline|GSS Microdata Catalog|FAO Microdata Catalog)\.", apa)
        fields = [f"  author = {{{authors}}}", f"  title = {{{esc(title)}}}", f"  year = {{{yr.group(1) if yr else 'n.d.'}}}"]
        if publisher:
            fields.append(f"  howpublished = {{{esc(publisher.group(1))}}}")
        u = re.search(r"(https?://\S+)", apa)
        if u and k != "STATA":
            fields.append(f"  url = {{{u.group(1)}}}")
        if note:
            fields.append(f"  note = {{Retrieved {note.group(1)}}}")
        entries.append("@misc{%s,\n%s\n}" % (key, ",\n".join(fields)))
    cache_path.write_text(json.dumps(cache, indent=1))
    text = ("\n\n".join(entries) + "\n").replace("van Vliet, Jiska", "{van Vliet}, Jiska")
    # Protect proper nouns from sentence-casing in APA output.
    proper = ["Ghana", "Ghanaian", "Côte d’Ivoire", "Côte d'Ivoire", "Cote d'Ivoire", "Africa", "African", "West Africa",
              "U.S.", "US", "Brazil", "Bahia", "El Niño", "Python", "Stata", "Matplotlib", "CHIRPS", "CPC", "NOAA",
              "Living Income Benchmark", "Living Income", "Claude", "Opus", "Large", "GLSS", "AHIES", "COCOBOD",
              "Ghana Census of Agriculture", "Living Standards Survey Round 7", "Annual Household Income and Expenditure Survey", "June", "October", "Ministry of Finance", "Government of", "Wageningen", "Bank of Ghana", "Cocoa Board", "Parliament", "Mid-Year", "Ashanti", "Central", "Eastern", "Western Regions", "Series", "Report 1", "U.S. crop", "Stocktaking", "Data set", "Data table", "Cover dated", "September", "DesInventar", "Release", "Sahara", "Cocobod", "Agric Minister", "GH", "Volume"]
    def protect(m):
        t = m.group(2)
        for w in sorted(proper, key=len, reverse=True):
            t = re.sub(r"(?<![{\w])" + re.escape(w) + r"(?![\w}])", "{" + w + "}", t)
        return m.group(1) + t + m.group(3)
    text = re.sub(r"(title\s*=\s*\{)(.*?)(\},?\s*(?:\n|[a-zA-Z]+\s*=))", protect, text)
    text = text.replace("—", "---").replace("–", "--").replace("GH₵", "GHS ")
    (P / "references.bib").write_text(text)
    (P / "bibkeys.json").write_text(json.dumps(keymap, indent=1))
    return keymap


# ------------------------------------------------------------------ figures
def fig_production():
    a = read("capstone_area_2010_2019")
    fig, ax = plt.subplots(figsize=(6.4, 2.6))
    for i, name in enumerate(AREAS, 1):
        s = a[a.area_id == i].sort_values("crop_year_start")
        ax.plot(s.crop_year_start, s.purchases_t / 1000, marker="o", ms=3, lw=1.3, color=COLORS[i - 1], label=name)
    ax.set_xticks(range(2010, 2020), [f"{y}/{str(y + 1)[2:]}" for y in range(2010, 2020)], rotation=0, fontsize=7.5)
    ax.set_ylabel("Thousand tonnes")
    ax.legend(frameon=False, fontsize=7, ncol=3, loc="upper center", bbox_to_anchor=(0.5, -0.14))
    fig.savefig(FIG / "production.pdf")
    plt.close(fig)


def fig_climate():
    a = read("capstone_area_2010_2019")
    fig, axes = plt.subplots(1, 3, figsize=(6.8, 2.3))
    for i, name in enumerate(AREAS, 1):
        s = a[a.area_id == i].sort_values("crop_year_start")
        for ax, col in zip(axes, ["gmet_rain_cal_mm", "dry_months_cy", "hdd30_cy"]):
            ax.plot(s.crop_year_start, s[col], lw=1.1, color=COLORS[i - 1], label=name)
    for ax, t in zip(axes, ["Rainfall, GMet (mm)", "Dry months (< 100 mm)", "Heat degree days > 30 °C"]):
        ax.set_title(t, fontsize=8.5)
        ax.set_xticks([2010, 2013, 2016, 2019])
        ax.tick_params(labelsize=7.5)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=False, fontsize=7,
               bbox_to_anchor=(0.5, -0.17))
    fig.tight_layout()
    fig.savefig(FIG / "climate.pdf")
    plt.close(fig)


def fig_map():
    shutil.copy(ROOT / "handover" / "Cocoa Regions Map - Emmanuel Adutwum.png", FIG / "map.png")


# ------------------------------------------------------------------ tables
def fmt(x, d=1):
    return "" if pd.isna(x) else f"{x:,.{d}f}"


def tab_descriptives():
    a = read("capstone_area_2010_2019")
    rows = []
    for i, name in enumerate(AREAS, 1):
        x = a[a.area_id == i]
        rows.append(f"{name} & {fmt(x.purchases_t.mean() / 1000)} & {fmt(x.purchases_share.mean())} & "
                    f"{fmt(x.gmet_rain_cal_mm.mean(), 0)} & {fmt(x.rain_cy_avg_mm.mean(), 0)} & {fmt(x.dry_months_cy.mean())} & "
                    f"{fmt(x.tmax_cy_c.mean())} & {fmt(x.tmin_cy_c.mean())} & {fmt(x.hdd30_cy.mean(), 0)} \\\\")
    head = ("\\begin{tabularx}{\\textwidth}{Lrrrrrrrr}\n\\toprule\n"
            "Area & \\shortstack{Purchases\\\\(000 t)} & \\shortstack{Share\\\\(\\%)} & \\shortstack{GMet rain\\\\(mm/yr)} & "
            "\\shortstack{Monthly\\\\rain (mm)} & \\shortstack{Dry\\\\months} & \\shortstack{Max\\\\temp.} & "
            "\\shortstack{Min\\\\temp.} & HDD \\\\\n\\midrule\n")
    (TAB / "descriptives.tex").write_text(head + "\n".join(rows) + "\n\\bottomrule\n\\end{tabularx}\n")
    return len(a)


def tab_regression():
    """Regression table from stata/regression_results.csv (written by stata/regression.do)."""
    r = pd.read_csv(ROOT / "stata" / "regression_results.csv").set_index("term")
    rows = [("gmet_rain_cal_mm", "Annual rainfall, GMet (per 100 mm)", 100),
            ("dry_months_cy", "Dry months (rain below 100 mm)", 1),
            ("hdd30_cy", "Heat degree days above 30 \\textdegree{}C", 1)]
    out = []
    for term, label, k in rows:
        b, se, p = r.loc[term, "b"] * k, r.loc[term, "se"] * k, r.loc[term, "p"]
        out.append(f"{label} & {b:.4f} & ({se:.4f}) & {p:.2f} \\\\")
    n, g, r2 = int(r.loc["N", "b"]), int(r.loc["groups", "b"]), r.loc["r2_within", "b"]
    body = ("\\begin{tabularx}{\\textwidth}{Lrrr}\n\\toprule\n"
            "Variable & Coefficient & Std. error & p-value \\\\\n\\midrule\n" + "\n".join(out) +
            f"\n\\midrule\nObservations (area-crop years) & {n} & & \\\\\nCOCOBOD areas & {g} & & \\\\\n"
            f"Within R-squared & {r2:.2f} & & \\\\\n\\bottomrule\n\\end{{tabularx}}\n")
    (TAB / "regression.tex").write_text(body)


def main():
    for d in (FIG, TAB):
        d.mkdir(parents=True, exist_ok=True)
    keys = make_bib()
    fig_production()
    fig_climate()
    fig_map()
    n = tab_descriptives()
    tab_regression()
    print(f"bib entries: {len(keys)}; sample: {n} area-crop years")


if __name__ == "__main__":
    main()
