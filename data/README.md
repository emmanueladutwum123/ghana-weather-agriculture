# Data

This folder holds every series used in the project. `src/run_all.py` rebuilds all of it.

`raw/` holds files exactly as downloaded. Nothing in `raw/` is edited by hand. `raw/MANIFEST.csv` lists each raw file with its URL, download time (UTC), size and SHA-256 hash. `clean/` holds the series after the cleaning steps described below. `panel/` holds the merged panels.

Most downloads in this version were made on 11 November 2026 (UTC); the CHIRPS download was completed and the COCOBOD files were downloaded on 18 November 2026. The exact time of each file is in `raw/MANIFEST.csv`.

Some raw files are not in the repository. CHIRPS rasters are too large (about 2.4 GB). Files from the Bank of Ghana, the Ghana Statistical Service and the Ministry of Food and Agriculture are left out because none of the three websites states a reuse licence. The scripts download all of these files again. The cleaned series from these sources are committed. Whether that is acceptable is an open question for the author; see "Open questions" at the end.

No value in any file has been estimated, interpolated or filled in. A missing month stays missing.

## Source policy: Ghanaian sources first (decided 18 November 2026)

The main data come from Ghanaian institutions: the Ghana Cocoa Board (COCOBOD), the Bank of Ghana, the Ghana Statistical Service, the Ministry of Food and Agriculture (SRID) and the Ghana Meteorological Agency (GMet, through MoFA's publications). International sources (CHIRPS, NASA POWER, CRU, NOAA, FAOSTAT, World Bank, Eurostat, WFP, geoBoundaries) are kept as supplementary series, labelled as such in `dataset/` and `handover/`. They are used for comparison, and for monthly weather until GMet station data is obtained, because no Ghanaian institution publishes monthly weather data for download.

What each Ghanaian institution offers, checked 18 November 2026:

1. COCOBOD: regional cocoa purchases by crop year, 1969/70 to 2019/20 (website table), and annual reports 2012/13 to 2020/21 with producer price, purchases and achieved FOB price. Downloaded; see "COCOBOD" below. Purchases since 2020/21 and weekly or district data are not published (request letter in `letters/`).
2. GMet: no data download. Station data is requested through the online form at https://www.meteo.gov.gh/data-request/ (draft entries in `letters/gmet_data_request.md`; not yet submitted). GMet's State of the Climate reports (2022, 2025) and Ghana Climate Atlas summary (March 2026) give national and station figures as charts and maps, not tables. Annual station rainfall by region, 2009 to 2021, is printed in MoFA's Facts and Figures (Table 2.9) and is in the dataset.
3. Ghana Open Data Initiative (data.gov.gh): not usable. On 18 November 2026 the HTTPS site did not respond and the HTTP site showed only a default web-server page.
4. Bank of Ghana, Ghana Statistical Service, MoFA: as below.

---

## Outcome series

### Bank of Ghana: monthly cocoa export value

Source: Bank of Ghana (BoG).
URLs: online table at https://www.bog.gov.gh/economic-data/merchandise-trade-flows/ (read through the site's `admin-ajax.php?action=get_wdtable&table_id=30` endpoint); Monthly Statistical Bulletin, latest edition at https://www.bog.gov.gh/publications/statistical-bulletin/ (this run: `Statistical-Bulletin-Monthly_MAR_2026_APPROVED.xlsx`, Table 16 and Table 18).
Script: `src/outcome_bog.py`.
Coverage: January 2005 to March 2026 for cocoa beans and total merchandise exports, 255 months with no gaps. Cocoa products are reported monthly only from January 2020 (75 months). The bean series excludes products in every year: from 2010 to 2019 the annual sum of monthly bean exports is US$621 million to US$937 million below BoG's annual balance-of-payments figure for beans and products together (online table 17), and in 2020 beans plus products (1,480 + 848) equal that annual figure (2,328).
Unit: US$ million, free on board.
Frequency: monthly.
Clean files: `clean/bog_exports_monthly.csv`, `clean/bog_exports_monthly_long.csv` (with the source of each month), `clean/bog_overlap_check.csv`, `clean/bog_cocoa_prices_monthly.csv`.

Known problems. BoG publishes export value only. Neither BoG source gives monthly export volume, so the brief's request for "export volume and value" from BoG can be met for value only. The online table stops in April 2023, and it shows months it has not filled in as 0.00; those are set to missing, not zero. The bulletin gives the same figure (91.06) for April, May and June 2022, for cocoa beans, cocoa products and total exports alike. Three times that figure equals the sum of the online table's three monthly values to within US$0.01 million, so the bulletin spread a quarterly total evenly over the quarter. For those three months the online table's monthly values are used. The two sources overlap for 121 months (January 2013 to April 2023). They differ by more than US$0.05 million in six months, by up to US$55 million (November 2022 and April 2023). The combined series uses the bulletin, the later release, wherever it has a value. Both values for every overlapping month are in `bog_overlap_check.csv`.

### Eurostat Comext: EU imports of cocoa beans from Ghana

Source: Eurostat, dataset DS-045409 "EU trade since 1988 by HS2-4-6 and CN8".
URL: https://ec.europa.eu/eurostat/api/comext/dissemination/statistics/1.0/data/DS-045409 with `freq=M&reporter=EU27_2020&partner=GH&product=1801&flow=1`.
Script: `src/outcome_eurostat.py`.
Coverage: January 2002 to August 2026, 296 months, no gaps.
Unit: tonnes (from QUANTITY_IN_100KG divided by 10) and euro million.
Frequency: monthly.
Clean file: `clean/eurostat_cocoa_imports_monthly.csv`.
Licence: free reuse with acknowledgement (Commission Decision 2011/833/EU). Raw JSON committed.

Known problems. EU27_2020 means the 27 current member states in every year. The United Kingdom is excluded throughout, so UK imports of Ghanaian beans are missing from this series. These are imports recorded at EU customs, so they lag shipment from Ghana by the sea voyage and do not cover beans sold to other destinations (Asia, North America, Ghana's own grinders). The last one or two years are revised by Eurostat and the script downloads them again on each run.

### US Census Bureau: US imports of cocoa beans from Ghana

Status: NOT DOWNLOADED.
URL: https://api.census.gov/data/timeseries/intltrade/imports/hs (HS 1801, country code 7490).
Script: `src/outcome_uscensus.py` (written, not yet run against live data).
Reason: every request without an API key is redirected to https://api.census.gov/data/missing_key.html. A free key is available at https://api.census.gov/data/key_signup.html. With the key set as the environment variable `CENSUS_API_KEY`, the script will run. Its output has not been checked yet.

### WFP food prices

Source: World Food Programme, through the Humanitarian Data Exchange (HDX).
URL: https://data.humdata.org/dataset/wfp-food-prices-for-ghana
Script: `src/outcome_wfp.py`.
Coverage: January 2006 to July 2023. 44 markets, 26 commodities, 39,038 price observations.
Unit: Ghana cedi per the unit WFP reports (for example 100 kg); `price_ghs_per_kg` converts units given in kilograms.
Frequency: monthly (WFP dates each price on the 15th).
Clean files: `clean/wfp_prices_long.csv`; `clean/wfp_prices_monthly_national.csv` (median across markets, per commodity and price type).
Licence: CC BY-IGO. Raw CSV committed.

Known problems. The HDX dataset ends in July 2023, although HDX shows it as modified on 8 November 2026. There is no WFP price for Ghana after July 2023 in this source. The number of observations per year jumps from about 600 in 2018 to over 3,000 from 2019, because WFP added markets and commodities, so national medians before and after 2019 are built from different market sets. Yam is priced per 100 tubers in some rows; those rows have no per-kg price.

### Ghana Statistical Service: quarterly GDP by agricultural sub-sector

Source: Ghana Statistical Service (GSS), "Rebased GDP quarterly bulletin 2006 to 2026Q2", September 2026 edition, sheet "Constant GDP_Agric".
URL: listing at https://statsghana.gov.gh/api/economic-statistics/national-accounts; file served from https://statsghana.gov.gh/api/minio/file?key=...
Script: `src/outcome_gss.py`.
Coverage: 2006 Q1 to 2026 Q2, 82 quarters.
Unit: GHS million at constant 2013 prices.
Frequency: quarterly.
Clean file: `clean/gss_qgdp_agric_constant2013.csv`. Columns: `crops_cocoa` (crops including cocoa), `cocoa`, `livestock`, `forestry_logging`, `fishing`, `total_value_added`, `ow_informal`, plus `status` (final, revised or provisional, from the file's * and ** marks).

Known problems. GSS revises recent quarters. Quarters from 2024 Q4 are marked revised and 2026 Q2 provisional. Cocoa value added is not a direct measure of tonnes produced; it depends on GSS's method for allocating the cocoa season to quarters.

### Ghana Statistical Service: Monthly Indicator of Economic Growth (MIEG)

Source: GSS, "July 2026 MIEG Bulletin" (.xlsb), sheet "MIEG".
Script: `src/outcome_gss.py`.
Coverage: January 2023 to July 2026, 43 months.
Unit: index, 2023 = 100. Year-on-year growth is a fraction (0.0651 means 6.51 percent).
Clean file: `clean/gss_mieg_monthly.csv`.

Known problems. The series starts in January 2023, so it is short. The agriculture index covers crops, fisheries and forestry, and excludes livestock; it has no separate cocoa index. GSS writes 0 for year-on-year growth in 2023, where there is no earlier year to compare with; these are set to missing. GSS states the index is not seasonally adjusted.

### Ghana Statistical Service: regional food CPI

Source: GSS, "October 2026 CPI COICOP Annexes", sheet "Annex3-CPI by Region".
URL: listing at https://statsghana.gov.gh/api/economic-statistics/price-index.
Script: `src/outcome_gss.py`.
Coverage: September 2022 to October 2026, all 16 regions, 50 months each.
Unit: index, average 2021 = 100 (food and non-alcoholic beverages).
Clean file: `clean/gss_cpi_food_region_monthly.csv`.

Known problems. The current base starts in September 2022 in this file. Earlier editions use other bases; they are not spliced on.

### FAOSTAT: annual crop area, production and yield

Source: FAO, FAOSTAT Crops and Livestock Products, bulk file for Africa.
URL: https://bulks-faostat.fao.org/production/Production_Crops_Livestock_E_Africa.zip
Script: `src/outcome_faostat.py`.
Coverage: 1961 to 2024. Cocoa beans, maize, rice, cassava, yams, millet, sorghum.
Unit: hectares, tonnes, kg per hectare.
Frequency: annual.
Clean file: `clean/faostat_ghana_crops_annual.csv` (long form, with FAO flag).
Licence: CC BY 4.0. Raw zip (4.3 MB) committed.

Known problems. FAOSTAT flags each value: A official, E estimated, I imputed, X from an international organisation. Of 1,344 values, 1,063 are A, 211 E, 41 X and 29 I. FAOSTAT and other sources disagree for recent years. FAOSTAT gives 2024 maize as 3.79 million tonnes, up from 3.58 million in 2023, while USDA reported a 36 percent fall (main.tex). FAOSTAT gives 2020 cassava as 24.37 million tonnes; MoFA's 2021 edition gives 22.96 million. For 2024 cocoa, FAOSTAT gives 530,000 tonnes. Phase 2 compares sources in full.

### MoFA SRID: Agriculture in Ghana: Facts and Figures (2018 to 2021 editions)

Source: Ministry of Food and Agriculture (MoFA), Statistics, Research and Information Directorate (SRID).
URL: https://mofa.gov.gh/site/publications/research-reports (PDFs under https://mofa.gov.gh/site/images/pdf/).
Script: `src/outcome_mofa.py`. Tables are extracted from the PDF text with code; the PDFs stay in `raw/mofa/` so each value can be checked against its page.
Coverage: national production and cropped area of 11 crops, 2009 to 2021 (Appendices 15 and 16; each edition covers 5 or 10 years). Annual rainfall for the 10 pre-2018 regions, 2009 to 2021, from the Ghana Meteorological Agency (Table 2.9).
Unit: tonnes, hectares, mm per year.
Frequency: annual.
Clean files: `clean/mofa_production_area_by_edition.csv`, `clean/mofa_regional_rainfall_by_edition.csv`, `clean/mofa_unparsed_rows.csv`.

Known problems. These four editions are the only ones on the MoFA website; nothing after 2021 is posted. The reports do not contain a complete regional or district production panel: district tables list only the ten highest-yielding districts per crop, and regional figures are top-five shares. A full district panel has to be requested (see `letters/`). MoFA revises earlier years between editions; for example, 2019 maize is 2,852,020 t in the 2019 edition and 2,911,884 t in the 2020 and 2021 editions. Every edition's value is kept, tagged by edition. Five table rows could not be read cleanly and are left missing rather than typed in: the 2018 edition's cassava row (wrapped across lines in the PDF), and oil palm rows that have nine numbers for ten years. Table 2.9 in the 2020 and 2021 editions prints Central Region rainfall for 2020 as 30 mm, which cannot be right for an annual total; it is kept as printed and flagged.

### COCOBOD: regional cocoa purchases and annual report figures

Source: Ghana Cocoa Board (COCOBOD).
URLs: https://cocobod.gh/cocoa-purchases (Regional Cocoa Purchases table); annual reports at https://cocobod.gh/resources/annual-report (PDFs under https://cocobod.gh/resource_files/).
Script: `src/outcome_cocobod.py`.
Coverage: purchases by region for 50 crop years, 1969/70 to 2019/20 (1976/77 is not in the table). Annual report highlights for the 2012/13, 2014/15 to 2020/21 reports (the 2013/14 report is not on the website).
Unit: tonnes; producer price in GH cedi per tonne (main crop); achieved FOB price in US$ per tonne.
Frequency: crop year (October to September).
Clean files: `clean/cocobod_regional_purchases.csv` (long: crop_year, region, tonnes), `clean/cocobod_annual_report_highlights.csv` (report, crop_year, item, value, source_line).

Known problems. COCOBOD's table labels the old Western Region column "Western North" in every year, including decades before the 2018 split; "Western South" is N/A throughout. The labels are kept as published. The regions sum to the published total in all 50 years. Purchases are graded and sealed cocoa bought from farmers, COCOBOD's measure of production; beans smuggled out of Ghana are not counted. COCOBOD revises its own figures: 2019/20 purchases are 775,488 t in the 2019/20 report's highlights, 770,694 t in the same report's text and 766,977 t on the website; 2016/17 FOB is US$2,912.43 in the 2016/17 report and US$2,678 in the 2017/18 report. Each report's values are kept, tagged by report. The 2018/19 and 2020/21 reports lay out the highlights so that the code could not read them; those values are left missing, not typed in.

Comparison with FAOSTAT (calendar year against the crop year ending in it): FAOSTAT is within 0.1 percent of COCOBOD in 13 of 50 years, and differs by up to 32 percent in others (2011: FAOSTAT 700,020 t; COCOBOD 2010/11 1,024,553 t). FAOSTAT repeats 858,720 t for 2014, 2015 and 2016. COCOBOD is the main cocoa production series.

### Cocoa and grain prices

World Bank Commodity Price Data (Pink Sheet). URL found each run from https://www.worldbank.org/en/research/commodity-markets (this run: release of 3 November 2026). Script `src/prices_worldbank.py`. Monthly, January 1960 to October 2026. Cocoa in US$ per kg (the World Bank's cocoa price is the ICCO daily price average), maize in US$ per tonne, Thai 5% rice in US$ per tonne. Licence CC BY 4.0; raw file committed. Clean file `clean/worldbank_prices_monthly.csv`. The original `get_data.py` pointed to the January 2025 file; the script now finds the current link.

Bank of Ghana, Statistical Bulletin Table 18: cocoa LIFFE (GBP per tonne, January 2006 to March 2026, 231 months) and CSCE (US$ per tonne, September 2014 to March 2026, 139 months), monthly averages, source given by BoG as Reuters. Clean file `clean/bog_cocoa_prices_monthly.csv`.

ICCO. The ICCO statistics page (https://www.icco.org/statistics/) offers the Quarterly Bulletin of Cocoa Statistics by paid subscription and monthly market reports as PDFs. No ICCO series was downloaded. The Pink Sheet cocoa price is the ICCO price, so a separate ICCO download is not needed for prices. ICCO production estimates by country remain behind the subscription.

### World Bank World Development Indicators

Five annual indicators for Ghana, 1960 to 2025: agriculture value added (percent of GDP and growth), agricultural employment share, cereal yield, CPI inflation. API https://api.worldbank.org/v2/. Script `src/worldbank_indicators.py`. Clean file `clean/worldbank_ghana_annual.csv`. Background only.

---

## Weather series

### CHIRPS v2.0 rainfall, regional averages

Source: Climate Hazards Center, UC Santa Barbara. CHIRPS v2.0, Africa monthly GeoTIFFs, 0.05 degree grid.
URL: https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_monthly/tifs/
Script: `src/weather_chirps.py`.
Coverage: January 1981 to October 2026, 550 months, all 16 regions, no missing month (download completed 18 November 2026).
Unit: mm per month.
Clean file: `clean/chirps_region_monthly.csv` (16 regions).
Method: for each month, the unweighted mean of the grid cells whose centre lies inside the region boundary (geoBoundaries, below). Cell area differs by under 1.5 percent across Ghana's latitudes and is ignored.

Known problems. The first download attempt (11 November 2026) was interrupted when the CHC server began refusing connections (HTTP 429, then timeouts) after the script made parallel requests. The script now downloads one file at a time with back-off, and the download was completed on 18 November 2026. Checks: monthly zone rainfall correlates with CRU national rainfall at 0.79 (cocoa zone), 0.94 (transition) and 0.83 (cereal), and with NASA POWER zone rainfall at 0.85, 0.81 and 0.96. The most recent month or two may still be revised by CHC. CHIRPS v3.0 (released 2025) is also available and is wetter than v2.0 because of a gauge under-catch correction; v2.0 is used because it is the version used in published work so far. CHIRPS is gridded and blends satellite and station data; it is not station data.

### NASA POWER point weather

Source: NASA Langley POWER project, monthly point API, community AG.
URL: https://power.larc.nasa.gov/api/temporal/monthly/point
Script: `src/weather_nasa_power.py`.
Coverage: January 1981 to September 2026, nine sites: Sefwi Wiawso (Western North), Tarkwa (Western), Kumasi (Ashanti), Assin Foso (Central), Koforidua (Eastern), Techiman (Bono East), Tamale (Northern), Tumu (Upper West), Bolgatanga (Upper East).
Unit: rainfall mm per month (the API gives mm per day; multiplied by days in the month), temperature (mean, maximum, minimum) deg C at 2 m, relative humidity percent.
Clean file: `clean/nasa_power_site_monthly.csv`.

Known problems. Each site is the grid cell (about 0.5 by 0.625 degrees) containing the town, not a station and not a regional average. June 2026 rainfall is far outside each site's own history: between 3.0 and 10.3 standard deviations above the 1981 to 2025 June mean (Kumasi 914 mm against a June mean of 235 mm; Techiman 816 mm against 187 mm). Recent POWER precipitation is near-real-time and is replaced later. The value is kept and flagged (`nasa_rain_flag` in the panel). Comparison with CHIRPS (done 18 November 2026): for the same nine regions, CHIRPS June 2026 rainfall is between 0.5 standard deviations below and 1.3 above its own 1981 to 2025 June mean (Kumasi's region, Ashanti: 239 mm against 195 mm; Bono East: 176 mm against 168 mm). CHIRPS shows a wetter than normal June in the south, consistent with the news review, and a normal June in the north. The NASA POWER value is therefore treated as an error in the near-real-time product, not as a real event. It stays in the clean file and panels with its flag, and the planned analysis uses CHIRPS as the main rainfall measure, so the flagged NASA value does not enter it.

### CRU TS 4.09, national average

Source: Climatic Research Unit TS 4.09, through the World Bank Climate Change Knowledge Portal API.
URL: https://cckpapi.worldbank.org/cckp/v1/cru-x0.5_timeseries_{pr,tas,tasmax,tasmin}_timeseries_monthly_1901-2024_mean_historical_cru_ts4.09_mean/GHA
Script: `src/weather_cru_cckp.py`.
Coverage: January 1901 to December 2024, Ghana national average.
Unit: mm per month; deg C.
Clean file: `clean/cru_national_monthly.csv`.
Licence: CC BY 4.0.

Known problems. Only the national average. The API returned empty results for every sub-national code format tried, so regional CRU series were not obtained.

### NOAA CPC daily temperature, regional averages and extreme heat

Source: NOAA Climate Prediction Center, CPC Global Daily Temperature (daily maximum and minimum, 0.5 degree grid, 1979 onward), read through the NOAA PSL OPeNDAP server.
URLs: dataset page https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html; files https://psl.noaa.gov/thredds/dodsC/Datasets/cpc_global_temp/{tmax,tmin}.{year}.nc
Script: `src/weather_temperature_region.py`.
Coverage: 1981 to 2025 (complete calendar years), 16 regions.
Unit: deg C; counts of days; degree days.
Clean files: `clean/temperature_region_daily.csv.gz` (region by day), `clean/temperature_region_annual.csv` (region by year: mean, mean daily maximum and minimum, hottest day, days with maximum of 35 C or more and 40 C or more, nights with minimum of 25 C or more, extreme degree days above 30 C, growing degree days 10 to 30 C, anomaly of mean daily maximum against 1991 to 2020, days with no data).
Method: regional value is the area-weighted mean of the grid cells overlapping the region (geoBoundaries ADM1). Degree days use the single-sine method between daily minimum and maximum, as in Schlenker and Roberts (2009, PNAS 106(37), 15594-15598); the 30 C threshold is theirs for maize and is used for all regions.
Why this source. CPC is built from daily station reports on the WMO Global Telecommunication System, which include GMet's synoptic stations, so it is the closest public substitute for GMet station data. A first version used NASA POWER daily temperature (MERRA-2); it was dropped because its national daily maximum had a correlation of 0.26 with CRU's station-based maximum over 1981 to 2024 and its hot-day count a correlation of 0.04 with ERA5's, and it showed daytime heat falling after 2000 while CRU and ERA5 show it rising. The NASA POWER point temperatures in `clean/nasa_power_site_monthly.csv` likely share this problem; use them for temperature with caution.

Known problems. CPC interpolates between stations, and West Africa has few stations reporting daily, so a cell far from a station is less reliable. Grid cells over the sea have no values and are left out. Comparison with ERA5 and CRU national series (World Bank CCKP), 1981 to 2024: the unweighted average of the 16 regions' mean daily maximum correlates 0.70 with ERA5 and 0.62 with CRU year to year, and trends at 0.20 C per decade (CRU 0.20, ERA5 0.27); the hot-day count (35 C) correlates 0.71 with ERA5's. Daily minimum temperature fails in 2023: grid cells along the Togo border and in the north read 10 to 17 C below normal for months (Oti a flat 15 C from June to November), the regional average is 2.2 C below its 1991-2020 normal while CRU is 0.4 C above. Every 2023 measure that uses the minimum (tmin_mean_c, tmean_c, warm_nights_tmin_ge25, edd_above30, gdd_10_30) is left missing in both clean files; nothing is filled. In 2022 and 2024 CPC minimum reads 0.6 to 0.7 C below CRU (0.4 C or less before 2022); kept, with tmin_quality = caution. A minimum 0.7 C too low lowers edd_above30 by about 4 percent. Columns from the daily maximum are complete for every year. The CPC files have no value on 24 days, all in 1981 to 1992 (1981: 2, 1983: 5, 1984: 1, 1985: 10, 1986: 5, 1992: 1), for every region at once; hot-day counts in those years can be slightly low. Clean annual file also has `tmin_quality` (ok, caution, removed).

### Nino 3.4 index

Source: NOAA Climate Prediction Center. Public domain.
URLs: https://www.cpc.ncep.noaa.gov/data/indices/ersst5.nino.mth.91-20.ascii (ERSSTv5, January 1950 to June 2026 on the download date) and https://www.cpc.ncep.noaa.gov/data/indices/sstoi.indices (OISSTv2, January 1982 to October 2026).
Script: `src/weather_enso.py`.
Unit: deg C, anomaly relative to 1991 to 2020.
Clean file: `clean/nino34_monthly.csv`.

Known problems. The ERSSTv5 file had not been updated past June 2026. The two series are kept as separate columns and are not spliced; their anomalies correlate at 0.988 over the 534 months they share. The panel analysis will use the OISST anomaly because it covers the full sample.

### Region boundaries

Source: geoBoundaries gbOpen, Ghana ADM1 (16 regions), from OpenStreetMap, boundary year 2021.
URL: https://www.geoboundaries.org/api/current/gbOpen/GHA/ADM1/
Licence: CC BY-SA 2.0. Committed.
Script: `src/boundaries.py`.

---

## Regional context and disaster records (added 1 December 2026)

`src/regional_context.py` writes two files.

`data/clean/census2021_region.csv`: one row for Ghana and one for each of the 16 regions, from the Ghana Statistical Service 2021 Population and Housing Census General Report: population and urban population (Vol. 3C, Tables 5.1 and 5.2), Ghanaians by major ethnic group (Vol. 3C, Table 5.5, nine groups), literacy of people aged 6 and older (Vol. 3D, Table 5.1), the share with tertiary education among people aged 3 and older who have ever attended school (Vol. 3D, Table 5.15; tertiary = HND, postgraduate certificate or diploma, bachelor's, master's, doctorate) and employment by industry for people aged 15 and older (Vol. 3E, Table 5.11). Values are read from the PDF tables with `pdftotext -layout`; every share is a ratio of two counts printed in the same table. The script stops unless the regions add up to the printed national total for population, urban population, employed population and Ghanaians. The PDFs are in `data/raw/gss_census/` (not committed: GSS states no reuse licence).

`data/clean/nadmo_desinventar_drought_pest.csv`: every record coded DROUGHT (80) or PEST AND INSECT INFESTATION (59) in NADMO's disaster database (DesInventar Ghana, https://www.desinventar.net/DesInventar/profiletab.jsp?countrycode=gha), with region, district, date, people affected, houses damaged, crop hectares damaged, loss in cedis and NADMO's comment, as entered. Known problems: records start in earnest in 2017; there is no drought record for 2024 even though the June to August 2024 dry spell affected eight regions; some records are miscoded (serial 1110, coded drought, describes a school roof blown off). Counts reflect how district offices report, not only drought.

## Panels

`panel/panel_national_monthly.csv` is the merged monthly panel. One row per month from January 1981. Zone weather columns are unweighted means over the regions (CHIRPS: `cocoa_`, `transition_`, `cereal_` prefixes) or sites (NASA POWER) in each zone, computed only when every member has a value. Outcome and price columns are as in the clean files. Empty cells are missing data.

`panel/panel_region_monthly.csv`: region by month. CHIRPS rainfall for all 16 regions, NASA POWER weather for the 9 regions with a site, GSS regional food CPI.

`panel/panel_market_monthly.csv`: WFP prices by market, commodity, price type and month, with each market's current (post-2018) region found from its coordinates and that region's CHIRPS rainfall. Sekondi/Takoradi lies 0.006 degrees outside the coastline polygon and is placed in the nearest region; the method used for each market is recorded.

`panel/panel_national_quarterly.csv`: GSS agricultural GDP with quarterly rainfall totals and mean temperatures.

`panel/panel_national_annual.csv`: FAOSTAT and MoFA (latest edition for each year) production, area and yield with annual rainfall totals.

---

## Packaged dataset (for readers who do not run the code)

`src/export_dataset.py` (last step of `src/run_all.py`) writes `dataset/`:
`ghana_weather_agriculture_dataset.xlsx` (README, Sources and Codebook sheets, then one sheet per panel),
`ghana_weather_agriculture_dataset.zip` (panel CSVs, codebook and this README) and `codebook.csv`
(one row per panel column with description, unit, source, first and last observation and count).
Values are exactly those in `panel/`; the script stops if any column lacks a codebook entry.

## Sources opened and not downloaded

FAO GIEWS Food Price Monitoring and Analysis tool (https://fpma.fao.org/giews/fpmat4/). It is a JavaScript application; no documented public data API was found. Its Ghana price series overlap the WFP and MoFA prices.

Ghana Meteorological Agency station data. GMet has an online data request form at https://www.meteo.gov.gh/data-request/ with a sector option for academia and research. The page does not state fees. The entries for the form are drafted in `letters/gmet_data_request.md`; the request has not been submitted yet.

COCOBOD weekly purchases, purchases since 2020/21 and district production. Not published. A draft request letter is in `letters/`.

MoFA SRID district production. Not published as a complete panel. A draft request letter is in `letters/`.

ICCO Quarterly Bulletin. Paid subscription.

## Open questions for the author

Whether to commit the cleaned BoG, GSS and MoFA series, given that their websites state no reuse licence. They are committed in this version; the raw files are not.
