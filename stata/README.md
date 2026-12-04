# Capstone data in Stata

The variables Professor Mazumder requested, from cocoa production to the climate variables of
2 December 2026, as Stata datasets. Every variable has a label, a unit, its source and its full
APA reference attached.

## Files

| File | What it is |
|---|---|
| `data/capstone_area_2010_2019.dta` | Analysis file: six COCOBOD areas by crop year, 2010/11 to 2019/20 (60 rows): purchases, GMet rainfall, crop-year rainfall, monthly average, dry months, max and min temperature, heat degree days |
| `data/climate_region_2010_2019.dta` | 16 regions by year, 2010 to 2019: monthly average rainfall, dry months, max and min temperature, heat degree days |
| `data/cocoa_national_cropyear.dta` | Ghana cocoa production, 1969/70 to 2025/26, with the source, page and link of every year |
| `data/cocoa_government_figures.dta` | Every cocoa figure found in COCOBOD, Ministry of Finance and SIGA documents, with page and wording |
| `data/cocoa_area_cropyear.dta` | COCOBOD areas by crop year, full period (purchases to 2019/20, weather from 1981/82) |
| `data/climate_region_year.dta` | 16 regions by year, 1981 to 2025, with NADMO drought records |
| `data/climate_region_month.dta` | 16 regions by month: rainfall (to October 2026) and temperature (to December 2025) |
| `data/gmet_rainfall_oldregion_year.dta` | Ghana Meteorological Agency rainfall, 10 pre-2019 regions, 2009 to 2021 |
| `data/census2021_region.dta` | 2021 census by region and land area |
| `data/cocoa_area_national.dta` | Cocoa cropped area, Ghana, 2012 to 2021 (MoFA) |
| `data/nadmo_drought_pest_events.dta` | NADMO drought and pest records |
| `add_sources.do` | Attaches notes and characteristics (source, reference, link, unit) to every variable |
| `codebook_sources.csv` | One row per variable: label, unit, coverage, source, reference keys, link |
| `References.md` | Full reference list, APA 7th edition |
| `Codebook and References - Emmanuel Adutwum.docx` | The codebook and references as a Word document |
| `build_stata_data.py`, `references.py` | The script that builds all of the above, and the reference list it uses |

## Use

From the repository folder, once (needs a current Stata licence):

    do stata/add_sources.do

Then, for example:

    use stata/data/capstone_area_2010_2019, clear
    notes hdd30_cy            // source, reference and method
    char list dry_months_cy[] // source, url and unit
    xtset area_id crop_year_start

## Rebuild

    .venv/bin/python src/regional_context.py
    .venv/bin/python stata/build_stata_data.py

Nothing is filled or estimated: a value missing at the source is missing (`.`) in Stata.
