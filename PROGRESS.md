# Progress log

## 4 December 2026 (evening): submitted proposal saved

The Capstone 390 proposal as submitted on 4 December 2026 (PDF, Word document and Overleaf zip) is kept unchanged in `submitted/2026-12-04 Capstone 390 Proposal/`. Later revisions go in `proposal/`; compare against this folder to see what changed since submission.

The submitted version is now the working version: `proposal/main.tex` is the submitted Overleaf main.tex (the other Overleaf files were already identical), and the three `handover/Capstone Proposal ...` files are the submitted PDF, Word document and Overleaf zip. The Word file was edited by hand after the PDF, so do not regenerate it with `proposal/make_word.py` without checking the differences first. The Stata files and Excel workbooks are unchanged.

## 4 December 2026: rebuilt after the local folder was lost; proposal revised to Professor Mazumder's minutes

The local project folder disappeared on 3 December 2026 (cause unknown; not removed by any script). The repository was cloned again from GitHub (e45d015) and everything made after that commit was rebuilt: the .venv, the census PDFs and NADMO database (src/regional_context.py), the Turnaround Strategy correction (it is a COCOBOD paper with a cover dated June 2023, posted by the Ministry of Finance in October 2024, not a Ministry of Finance document), and the Stata folder.

stata/: `build_stata_data.py` writes 11 datasets with labels, value labels and sources, `add_sources.do` (notes and characteristics with the APA reference and link for every variable; not run yet because the Stata licence on this computer expired on 13 September 2026), `codebook_sources.csv`, `References.md` and a Word codebook. `references.py` is the single reference list (APA 7, same-author letters, cover-page dates), now including the smallholder sources: van Vliet et al. 2021, Tyszler et al. 2018, Smith and Sarpong 2018, Boansi et al. 2024, Agyeman-Boaten 2024 (all checked on Crossref or the PDF), the MyJoyOnline 2018 roads report, and the GSS farm-level surveys (Census of Agriculture 2017/18, GLSS 7, AHIES).

Ten-year analysis file, as requested: `stata/data/capstone_area_2010_2019.dta`, six COCOBOD areas by crop years 2010/11 to 2019/20 (60 rows, no missing values), with COCOBOD purchases, GMet rainfall from MoFA (the 10 pre-2019 regions map exactly onto COCOBOD's six areas), CHIRPS crop-year rainfall, monthly average, dry months, CPC maximum and minimum temperature and heat degree days. `climate_region_2010_2019.dta` has the 2 December climate variables for all 16 regions.

Short workbook: `handover/Capstone Data 2010-2020 - Emmanuel Adutwum.xlsx` (built by `handover/build_capstone_excel.py`), nine sheets with a source line each and an APA reference sheet.

Proposal: `proposal/main.tex` (Springer sn-jnl, numeric citations) rewritten around the meeting minutes (small-scale farmers' incomes, poverty, credit, roads, price setting, weather), the ten-year data, a simple fixed-effects regression, and the seven sections of the Capstone 390 grading sheet. `proposal/make_assets.py` builds the figures, the descriptive table and `references.bib` (Crossref BibTeX for DOIs, proper nouns protected, APA print years); `proposal/make_word.py` makes the Word version with pandoc and APA 7 (apa.csl). Outputs in handover/: PDF, Word document and Overleaf zip. The text is an AI-assisted draft, labelled at the top of main.tex and in the Declarations; Emmanuel rewrites it and fills the `% TODO Emmanuel:` items (IRB confirmation, timeline dates, budget amounts, the model with Professor Mazumder). Due date per the grading sheet: first Friday of December (4 December 2026), 5 pm.

## 3 December 2026: climate variables by region and year

Professor Mazumder asked for climate change variables by year and region: monthly average rainfall, number of dry months, maximum and minimum temperature, and the number of heat degree days. Delivered `handover/Climate Variables by Region and Year - Emmanuel Adutwum.xlsx`, built by `handover/build_climate_variables.py` from CHIRPS (rainfall) and NOAA CPC daily temperature. 16 regions, 1981 to 2025, plus the six COCOBOD purchase areas (land-area-weighted) and a region-by-month sheet to October 2026.

Definitions chosen (stated in the workbook): a dry month has under 100 mm of rain, the cocoa threshold of Wood and Lass (2001) as used by Schroth et al. (2017, Mitigation and Adaptation Strategies for Global Change 22(6): 903-927, checked on Crossref); under 50 mm is given as a stricter count; also the longest run of dry months and dry months from November to March (the dry season crosses the new year). Monthly average rainfall = annual total / 12. Heat degree days = degree days above 30 C (Schlenker and Roberts 2009), the same measure as the 26 November temperature work. 2023 minimum-based values stay blank; 2022 and 2024 marked caution. GMet rainfall is annual only, so dry months cannot be counted from Ghanaian data until GMet station data arrive. Not committed yet.

## 1 December 2026: Professor Mazumder's 30 November requests

She asked (keep the rainfall data as it is) for: (1) news on drought and other climate effects on agriculture and cocoa in Ghana, with key quotes, the drought years, and a government database of disasters; (2) the cocoa harvest timeline; (3) the regions of Ghana against what we have, whether all cocoa regions are covered, and a map; (4) a list of papers on climate change and agriculture (cocoa, Ghana, Africa, world); (5) sources for regional demographic variables (population, cocoa land against total land, ethnicity, poverty, education, income); (6) government cocoa programmes with policy details.

Delivered in `handover/`: "Climate, Cocoa and Regions - Emmanuel Adutwum.docx" and ".xlsx" and "Cocoa Regions Map - Emmanuel Adutwum.png", built by `handover/build_climate_cocoa_regions.py` from `handover/climate_cocoa_regions_content.py` (quotes, lists, links) and the new `src/regional_context.py` (census and NADMO files). 15 news quotes copied word for word (12 Ghanaian outlets or institutions); 27 papers checked against Crossref; census values for 16 regions; 15 programmes. All links opened 1 December 2026.

Findings worth remembering. COCOBOD's regional purchases table has six usable columns, not seven: its "Western North" column is the whole pre-2019 Western Region and "Western South" is empty, so weather must be averaged to six areas (Western + Western North; Ashanti; Bono + Bono East + Ahafo; Eastern; Central; Volta, with Oti assumed inside Volta, to confirm with COCOBOD). Western + Western North were 52 percent of purchases in 2010/11 to 2019/20. NADMO's DesInventar database is the government disaster database (80 drought records, none for 2024). The driest cocoa-region years in CHIRPS are 1983, 2013, 2015 and 1998, which match the 1982/83 and 2015/16 droughts in the news. The government's February 2026 press release gives actual 2023/24 production of 432,145 t. No Ghanaian source publishes cocoa area by region (MoFA has 1,913 thousand ha nationally for 2021); GSS poverty report PDFs moved when its site was rebuilt, so poverty and income are given as sources only. Not committed yet.

## 29 November 2026: weather workbook for Professor Mazumder

Delivered `handover/Weather by Region - Rainfall and Temperature - Emmanuel Adutwum.xlsx`, built by `handover/build_weather_workbook.py`, in the same layout as the production workbook, with a source line on every sheet and a Sources sheet (website, direct link, how to download). Rainfall: GMet annual rainfall for the 10 pre-2019 regions, 2009 to 2021, as printed in MoFA Facts and Figures Table 2.9 (the only Ghanaian regional rainfall table online; all four editions agree; Central 2020 printed as 30 mm left blank), and CHIRPS for the 16 regions, 1981 to 2025 annual and monthly to October 2026. Temperature: NOAA CPC, 16 regions, 1981 to 2025 (2023 minimum-based values blank, see 26 November). GMet and CHIRPS agree in level (GMet 0.77 to 1.03 times CHIRPS) but year to year only in some regions (correlation 0.82 Western, -0.25 Brong Ahafo; Brong Ahafo 2013 is 1,814 mm in GMet and 902 mm in CHIRPS, checked against the PDF). All links tested 29 November 2026 except the World Bank portal page, which refuses automated requests.

## 26 November 2026: Professor Mazumder's 25 November requests, temperature finished

Temperature by region and year is done from NOAA CPC daily maximum and minimum (`src/weather_temperature_region.py`), 16 regions, 1981 to 2025. NASA POWER was dropped for temperature (see `data/README.md`).

Checked against ERA5 and CRU national series: the daily maximum agrees (correlation 0.70 with ERA5 and 0.62 with CRU; trend 0.20 C per decade, same as CRU). The daily minimum is wrong in 2023 (grid cells along the Togo border and in the north 10 to 17 C below normal for months; CRU shows 2023 slightly warm). Every 2023 measure that uses the minimum, extreme degree days included, is left missing; 2022 and 2024 read 0.6 to 0.7 C low and are kept with `tmin_quality = caution` (about 4 percent lower extreme degree days).

Delivered in `handover/`: "Cocoa Production, Timeline and Temperature - Emmanuel Adutwum.xlsx" (built by `handover/build_meeting_followup.py`) and "Meeting Follow-up - Emmanuel Adutwum.docx" (built by `handover/build_meeting_followup_doc.js` with the docx npm package). Not committed yet.

## 19 November 2026: Professor Mazumder's request (one variable, and papers)

She asked for one variable, production across regions and time for Ghana (or across countries over time if that is too hard), and two or three papers on the research question.

Findings: the only public region-by-year production series for Ghana is COCOBOD cocoa purchases, 1969/70 to 2019/20. No Ghanaian institution publishes production by month. MoFA gives other crops nationally, or by region only as top-five three-year averages (Facts and Figures 2024, on srid.mofa.gov.gh); its open data page (srid.mofa.gov.gh/datasets) has national cropped area 2019 to 2023 only.

Delivered in `handover/`: "Crop Production by Region and Country - Emmanuel Adutwum.xlsx" (COCOBOD by region with a chart; FAOSTAT production of 7 crops in 16 West African countries, 1961 to 2024, with flags), built and checked by `handover/build_production_workbook.py`; and "Production Data and Related Research - Emmanuel Adutwum.docx" with seven papers, each checked against Crossref and its abstract (Albright et al. 2026 PNAS; Schlenker and Lobell 2010; Dell, Jones and Olken 2014; Schroth et al. 2016; Laderach et al. 2013; Asante and Amuakwa-Mensah 2015; Asitoakor et al. 2022).


## 18 November 2026 (later): Ghanaian sources first

Emmanuel reported that Professor Mazumder wants the sources to be Ghanaian. Decision (Emmanuel, 18 November 2026): Ghanaian institutions are the main data; international sources stay as clearly labelled supplementary series until Ghana Meteorological Agency (GMet) station data is obtained.

Checked what each Ghanaian institution publishes (details in `data/README.md`, "Source policy"):

1. COCOBOD: added. `src/outcome_cocobod.py` downloads regional cocoa purchases for 50 crop years (1969/70 to 2019/20; regions sum to the total in every year) and reads producer price, purchases and achieved FOB price from the 2012/13 to 2020/21 annual reports (36 values read; the 2018/19 and 2020/21 layouts could not be read and are left missing). COCOBOD is now the main cocoa production series; FAOSTAT differs from it by up to 32 percent in some years.
2. GMet: no download. Draft entries for its online request form are in `letters/gmet_data_request.md`. Emmanuel to submit.
3. data.gov.gh: not responding.

Outputs updated: `handover/cocoa_weather_climate_dataset.xlsx` now lists Ghanaian sheets first (GH_) and international ones as SUPP_; the full dataset's Sources sheet has an origin column; the COCOBOD letter now names GMet as the weather source.

Word document for Professor Mazumder: `handover/Capstone Data Sources - Emmanuel Adutwum.docx`. It describes the topic, names the 20 variables, and gives each one's website, search steps and direct download link (all 38 links tested 18 November 2026). The ChatGPT handover files were removed at Emmanuel's request.

Not yet done: COCOBOD series are not in the merged panels yet (they are crop-year data; add to the annual panel in Phase 2).


## 18 November 2026: Phase 1 complete, dataset packaged

CHIRPS v2.0 download finished: 550 months (January 1981 to October 2026), 16 regions, no missing month. Panels rebuilt with CHIRPS rainfall.

June 2026 check done. CHIRPS June 2026 rainfall is between 0.5 SD below and 1.3 SD above normal in the nine regions with a NASA site, against 3 to 10 SD above for NASA POWER. The NASA value is treated as an error in the near-real-time product; it stays in the files with its flag, and CHIRPS is the main rainfall measure. Details in `data/README.md`.

Packaged dataset for Professor Mazumder in `dataset/`: an Excel workbook (README, Sources, Codebook and the five panels), a zip of the CSVs with the codebook and data README, and `codebook.csv`. Built by `src/export_dataset.py`, now the last step of `make all`.

## 11 November 2026: Phase 1 (data), mostly done

Done. One download and cleaning script per source in `src/`; `make all` reruns everything. Raw files, cleaned series and merged panels are in `data/`, and `data/README.md` documents every series. Draft data request letters to COCOBOD and MoFA SRID are in `letters/` (not sent).

Still running. CHIRPS rainfall: 89 of 549 monthly files downloaded. The CHC server began refusing connections after the script first made parallel requests; the script now downloads one file at a time with back-off. When it finishes, rerun `src/weather_chirps.py` and `src/build_panel.py`, then commit the regional rainfall file and the updated panels.

Decisions made:

1. US Census import data is skipped for now. It needs a free API key, and the EU import series already gives a complete monthly series. Record the missing US data as a limitation.
2. Cleaned Bank of Ghana, GSS and MoFA series are committed. Their raw files are not, because none of the three websites states a reuse licence; the scripts download them.
3. Code licence: MIT.
4. CHIRPS v2.0 is the main rainfall series (the version used in published work so far). v3.0 exists and is wetter.
5. The paper is checked with `tectonic` for now. `pdflatex` is not installed; it has to be installed before Phase 4 is finished.

Open checks before Phase 2:

1. Compare NASA POWER June 2026 rainfall (3 to 10 standard deviations above normal at every site) with CHIRPS for the same month, and decide whether to drop it.
2. Confirm CHIRPS covers all 549 months, or list the missing months.

Waiting on Emmanuel (not urgent):

1. Send the letters in `letters/` after filling in the bracketed items. The COCOBOD address is not yet confirmed.
2. Install `pdflatex` before the paper is final.

## Next: Phase 2 (describe the data)

Summary statistics, coverage tables, plots of each outcome against rainfall and temperature, seasonal patterns, and where sources disagree (2023/24 cocoa: USDA 531,000 t, ICCO 480,000 t; 2024 maize: FAOSTAT up 6 percent, USDA down 36 percent; MoFA revisions across editions). No regressions.

## Later

Phase 3: propose a specification before running anything; justify the lags from the agronomy literature; report every specification run. Phase 4: extend `paper/main.tex` into the full paper with a `.bib` file, and update the news review.
