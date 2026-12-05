"""Reference list for the capstone (APA 7th edition): data sources, documents, methods and the
studies on smallholder cocoa farmers. The literature review papers are added from
handover/climate_cocoa_regions_content.py (LIT) by the scripts that use this file.

Journal articles were checked against Crossref. Government document dates were read from the
cover page (budget statements: the date presented to Parliament). Where a document shows no
publication date, APA's (n.d.) is used, with letters for the same author (n.d.-a, n.d.-b, ...).
Retrieval dates are download dates (data/raw/MANIFEST.csv) or the date the page was opened.

Each entry: key -> (APA reference, URL, short citation used in variable notes and tables).
"""

REFS = {
    # ---------------- Ghana Cocoa Board ----------------------------------------------------
    "COCOBOD_AR1617": (
        "Ghana Cocoa Board. (n.d.-a). 48th annual report and financial statements, 30 September 2017. https://cocobod.gh/resource_files/48th-annual-report-and-financial-statements-2016-2017.pdf",
        "https://cocobod.gh/resource_files/48th-annual-report-and-financial-statements-2016-2017.pdf", "Ghana Cocoa Board (n.d.-a), 48th annual report"),
    "COCOBOD_AR1718": (
        "Ghana Cocoa Board. (n.d.-b). 49th annual report and financial statements, 30 September 2018. https://cocobod.gh/resource_files/49th-annual-report-and-financial-statements-2017-2018.pdf",
        "https://cocobod.gh/resource_files/49th-annual-report-and-financial-statements-2017-2018.pdf", "Ghana Cocoa Board (n.d.-b), 49th annual report"),
    "COCOBOD_AR1920": (
        "Ghana Cocoa Board. (n.d.-c). 51st annual report and consolidated financial statements, 30 September 2020. https://cocobod.gh/resource_files/51st-annual-report-and-financial-statements-2019-2020.pdf",
        "https://cocobod.gh/resource_files/51st-annual-report-and-financial-statements-2019-2020.pdf", "Ghana Cocoa Board (n.d.-c), 51st annual report"),
    "COCOBOD_AR2021": (
        "Ghana Cocoa Board. (n.d.-d). 52nd annual report and consolidated financial statements, 30 September 2021. https://cocobod.gh/resource_files/52nd-annual-report-and-financial-statements-2020-2021.pdf",
        "https://cocobod.gh/resource_files/52nd-annual-report-and-financial-statements-2020-2021.pdf", "Ghana Cocoa Board (n.d.-d), 52nd annual report"),
    "COCOBOD_WEB": (
        "Ghana Cocoa Board. (n.d.-e). Regional cocoa purchases, 1969/70 to 2019/20 [Data table]. Retrieved November 19, 2026, from https://cocobod.gh/cocoa-purchases",
        "https://cocobod.gh/cocoa-purchases", "Ghana Cocoa Board (n.d.-e), Regional cocoa purchases"),
    "COCOBOD_TURN": (
        "Ghana Cocoa Board. (2024). Turnaround strategy paper [Cover dated June 2023; file posted by the Ministry of Finance, October 2024]. Ministry of Finance, Republic of Ghana. https://mofep.gov.gh/sites/default/files/reports/economic/Cocobod-Turnaround-Strategy.pdf",
        "https://mofep.gov.gh/sites/default/files/reports/economic/Cocobod-Turnaround-Strategy.pdf", "Ghana Cocoa Board (2024), Turnaround strategy paper"),
    "COCOBOD_PRICE2025": (
        "Ghana Cocoa Board. (2025, August). Government announces producer price of cocoa for the 2025/2026 cocoa season. Retrieved December 1, 2026, from https://cocobod.gh/news/government-announces-producer-price-of-cocoa-for-the-20252026-cocoa-season",
        "https://cocobod.gh/news/government-announces-producer-price-of-cocoa-for-the-20252026-cocoa-season", "Ghana Cocoa Board (2025), Producer price 2025/26"),
    "COCOBOD_REFORM": (
        "Ghana Cocoa Board. (2026, February). Press release on cocoa sector reforms for financial viability and long-term sustainability. Retrieved December 1, 2026, from https://cocobod.gh/news/press-release-on-cocoa-sector-reforms-for-financial-viability-and-long-term-sustainability",
        "https://cocobod.gh/news/press-release-on-cocoa-sector-reforms-for-financial-viability-and-long-term-sustainability", "Ghana Cocoa Board (2026), Press release on cocoa sector reforms"),
    # ---------------- Ministry of Finance and SIGA -----------------------------------------
    "MOF_B2021": (
        "Ministry of Finance. (2021a, March 12). The budget statement and economic policy of the Government of Ghana for the 2021 financial year. Republic of Ghana. https://mofep.gov.gh/sites/default/files/budget-statements/2021-Budget-Statement_v3.pdf",
        "https://mofep.gov.gh/sites/default/files/budget-statements/2021-Budget-Statement_v3.pdf", "Ministry of Finance (2021a), 2021 budget statement"),
    "MOF_B2022": (
        "Ministry of Finance. (2021b, November 17). The budget statement and economic policy of the Government of Ghana for the 2022 financial year. Republic of Ghana. https://mofep.gov.gh/sites/default/files/budget-statements/2022_Budget_Statement_v3.pdf",
        "https://mofep.gov.gh/sites/default/files/budget-statements/2022_Budget_Statement_v3.pdf", "Ministry of Finance (2021b), 2022 budget statement"),
    "MOF_B2023": (
        "Ministry of Finance. (2022, November 24). The budget statement and economic policy of the Government of Ghana for the 2023 financial year. Republic of Ghana. https://mofep.gov.gh/sites/default/files/budget-statements/2023-Budget-Statement-V5.pdf",
        "https://mofep.gov.gh/sites/default/files/budget-statements/2023-Budget-Statement-V5.pdf", "Ministry of Finance (2022), 2023 budget statement"),
    "MOF_B2027": (
        "Ministry of Finance. (2026, November). The budget statement and economic policy of the Government of Ghana for the 2027 financial year. Republic of Ghana. https://mofep.gov.gh/sites/default/files/budget-statements/2027-Budget-Statement-and-Economic-Policy_.pdf",
        "https://mofep.gov.gh/sites/default/files/budget-statements/2027-Budget-Statement-and-Economic-Policy_.pdf", "Ministry of Finance (2026), 2027 budget statement"),
    "SIGA_SOR2025": (
        "State Interests and Governance Authority. (n.d.). 2025 state ownership report. Retrieved November 26, 2026, from https://siga.gov.gh/resource-category/state-ownership-reports/",
        "https://siga.gov.gh/resource-category/state-ownership-reports/", "State Interests and Governance Authority (n.d.), 2025 state ownership report"),
    # ---------------- Ghana Statistical Service, MoFA, NADMO --------------------------------
    "GSS_3C": (
        "Ghana Statistical Service. (2021a). Ghana 2021 population and housing census: General report, Volume 3C: Background characteristics. https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemelist/2021%20PHC%20General%20Report%20Vol%203C_Background%20Characteristics_181121.pdf",
        "https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemelist/2021%20PHC%20General%20Report%20Vol%203C_Background%20Characteristics_181121.pdf", "Ghana Statistical Service (2021a), Census Vol. 3C"),
    "GSS_3D": (
        "Ghana Statistical Service. (2021b). Ghana 2021 population and housing census: General report, Volume 3D: Literacy and education. https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemesub/2021%20PHC%20General%20Report%20Vol%203D_Literacy%20and%20Education.pdf",
        "https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemesub/2021%20PHC%20General%20Report%20Vol%203D_Literacy%20and%20Education.pdf", "Ghana Statistical Service (2021b), Census Vol. 3D"),
    "GSS_3E": (
        "Ghana Statistical Service. (2021c). Ghana 2021 population and housing census: General report, Volume 3E: Economic activity. https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemesub/2021%20PHC%20General%20Report%20Vol%203E_Economic%20Activity.pdf",
        "https://census2021.statsghana.gov.gh/gssmain/fileUpload/reportthemesub/2021%20PHC%20General%20Report%20Vol%203E_Economic%20Activity.pdf", "Ghana Statistical Service (2021c), Census Vol. 3E"),
    "GSS_GLSS7": (
        "Ghana Statistical Service. (n.d.-a). Ghana Living Standards Survey Round 7 (GLSS 7) 2017 [Data set]. GSS Microdata Catalog. Retrieved December 1, 2026, from https://microdata.statsghana.gov.gh/index.php/catalog/97",
        "https://microdata.statsghana.gov.gh/index.php/catalog/97", "Ghana Statistical Service (n.d.-a), GLSS 7"),
    "GSS_AHIES": (
        "Ghana Statistical Service. (n.d.-b). Annual Household Income and Expenditure Survey (AHIES) 2022-2024 [Data set]. GSS Microdata Catalog. Retrieved December 1, 2026, from https://microdata.statsghana.gov.gh/index.php/catalog/128",
        "https://microdata.statsghana.gov.gh/index.php/catalog/128", "Ghana Statistical Service (n.d.-b), AHIES"),
    "GCA2018": (
        "Ghana Statistical Service, & Ministry of Food and Agriculture. (2018). Ghana Census of Agriculture 2017/2018 [Data set]. FAO Microdata Catalog. Retrieved December 4, 2026, from https://microdata.fao.org/index.php/catalog/3005",
        "https://microdata.fao.org/index.php/catalog/3005", "Ghana Statistical Service and Ministry of Food and Agriculture (2018), Census of Agriculture"),
    "MOFA_FF2018": (
        "Ministry of Food and Agriculture, Statistics, Research and Information Directorate. (2018). Agriculture in Ghana: Facts and figures 2018. https://mofa.gov.gh/site/images/pdf/AGRIC%20IN%20GHANA%20F&F_2018.pdf",
        "https://mofa.gov.gh/site/images/pdf/AGRIC%20IN%20GHANA%20F&F_2018.pdf", "Ministry of Food and Agriculture (2018), Facts and figures 2018"),
    "MOFA_FF2019": (
        "Ministry of Food and Agriculture, Statistics, Research and Information Directorate. (2019). Agriculture in Ghana: Facts and figures 2019. https://mofa.gov.gh/site/images/pdf/2019%20AGRICULTURE%20FACT%20AND%20FIGURES.pdf",
        "https://mofa.gov.gh/site/images/pdf/2019%20AGRICULTURE%20FACT%20AND%20FIGURES.pdf", "Ministry of Food and Agriculture (2019), Facts and figures 2019"),
    "MOFA_FF2020": (
        "Ministry of Food and Agriculture, Statistics, Research and Information Directorate. (2020). Agriculture in Ghana: Facts and figures 2020. https://mofa.gov.gh/site/images/pdf/2020%20Agriculture%20In%20Ghana%20Facts%20&%20Figures_%20MASTER.pdf",
        "https://mofa.gov.gh/site/images/pdf/2020%20Agriculture%20In%20Ghana%20Facts%20&%20Figures_%20MASTER.pdf", "Ministry of Food and Agriculture (2020), Facts and figures 2020"),
    "MOFA_FF2021": (
        "Ministry of Food and Agriculture, Statistics, Research and Information Directorate. (2021). Agriculture in Ghana: Facts and figures 2021. https://mofa.gov.gh/site/images/pdf/AGRICULTURE%20IN%20GHANA%20(Facts%20&%20Figures)%202021.pdf",
        "https://mofa.gov.gh/site/images/pdf/AGRICULTURE%20IN%20GHANA%20(Facts%20&%20Figures)%202021.pdf", "Ministry of Food and Agriculture (2021), Facts and figures 2021"),
    "NADMO_DI": (
        "National Disaster Management Organisation. (n.d.). DesInventar disaster loss database: Ghana [Data set]. United Nations Office for Disaster Risk Reduction. Retrieved December 1, 2026, from https://www.desinventar.net/DesInventar/download/DI_export_gha.zip",
        "https://www.desinventar.net/DesInventar/profiletab.jsp?countrycode=gha", "National Disaster Management Organisation (n.d.), DesInventar Ghana"),
    # ---------------- International data (supplementary) -----------------------------------
    "CHIRPS": (
        "Funk, C., Peterson, P., Landsfeld, M., Pedreros, D., Verdin, J., Shukla, S., Husak, G., Rowland, J., Harrison, L., Hoell, A., & Michaelsen, J. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. Scientific Data, 2, Article 150066. https://doi.org/10.1038/sdata.2015.66",
        "https://doi.org/10.1038/sdata.2015.66", "Funk et al. (2015), CHIRPS v2.0"),
    "CHIRPS_DATA": (
        "Climate Hazards Center. (n.d.). CHIRPS v2.0 Africa monthly precipitation [Data set]. University of California, Santa Barbara. Retrieved November 11, 2026, from https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_monthly/tifs/",
        "https://data.chc.ucsb.edu/products/CHIRPS/v2.0/africa_monthly/tifs/", "Climate Hazards Center (n.d.), CHIRPS v2.0 data"),
    "CPC": (
        "NOAA Physical Sciences Laboratory. (n.d.). CPC global unified temperature [Data set]. National Oceanic and Atmospheric Administration. Retrieved November 26, 2026, from https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html",
        "https://psl.noaa.gov/data/gridded/data.cpc.globaltemp.html", "NOAA PSL (n.d.), CPC global unified temperature"),
    "GEOB": (
        "Runfola, D., Anderson, A., Baier, H., Crittenden, M., Dowker, E., Fuhrig, S., Goodman, S., Grimsley, G., Layko, R., Melville, G., Mulder, M., Oberman, R., Panganiban, J., Peck, A., Seitz, L., Shea, S., Slevin, H., Youngerman, R., & Hobbs, L. (2020). geoBoundaries: A global database of political administrative boundaries. PLOS ONE, 15(4), Article e0231866. https://doi.org/10.1371/journal.pone.0231866",
        "https://doi.org/10.1371/journal.pone.0231866", "Runfola et al. (2020), geoBoundaries"),
    # ---------------- Methods and software -------------------------------------------------
    "SR2009": (
        "Schlenker, W., & Roberts, M. J. (2009). Nonlinear temperature effects indicate severe damages to U.S. crop yields under climate change. Proceedings of the National Academy of Sciences, 106(37), 15594-15598. https://doi.org/10.1073/pnas.0906865106",
        "https://doi.org/10.1073/pnas.0906865106", "Schlenker and Roberts (2009)"),
    "WL2001": (
        "Wood, G. A. R., & Lass, R. A. (2001). Cocoa (4th ed.). Blackwell Science. https://doi.org/10.1002/9780470698983",
        "https://doi.org/10.1002/9780470698983", "Wood and Lass (2001)"),
    "SCHROTH2017": (
        "Schroth, G., Läderach, P., Martinez-Valle, A. I., & Bunn, C. (2017). From site-level to regional adaptation planning for tropical commodities: Cocoa in West Africa. Mitigation and Adaptation Strategies for Global Change, 22(6), 903-927. https://doi.org/10.1007/s11027-016-9707-y",
        "https://doi.org/10.1007/s11027-016-9707-y", "Schroth et al. (2017)"),
    "STATA": (
        "StataCorp. (2025). Stata statistical software: Release 19. StataCorp LLC.",
        "https://www.stata.com", "StataCorp (2025)"),
    "PANDAS": (
        "McKinney, W. (2010). Data structures for statistical computing in Python. In Proceedings of the 9th Python in Science Conference (pp. 56-61). https://doi.org/10.25080/Majora-92bf1922-00a",
        "https://doi.org/10.25080/Majora-92bf1922-00a", "McKinney (2010)"),
    "MATPLOTLIB": (
        "Hunter, J. D. (2007). Matplotlib: A 2D graphics environment. Computing in Science & Engineering, 9(3), 90-95. https://doi.org/10.1109/MCSE.2007.55",
        "https://doi.org/10.1109/MCSE.2007.55", "Hunter (2007)"),
    # ---------------- Smallholder cocoa farmers: income, poverty, credit, roads ------------
    "VANVLIET2021": (
        "van Vliet, J. A., Slingerland, M. A., Waarts, Y. R., & Giller, K. E. (2021). A living income for cocoa producers in Côte d'Ivoire and Ghana? Frontiers in Sustainable Food Systems, 5, Article 732831. https://doi.org/10.3389/fsufs.2021.732831",
        "https://doi.org/10.3389/fsufs.2021.732831", "van Vliet et al. (2021)"),
    "TYSZLER2018": (
        "Tyszler, M., Bymolt, R., & Laven, A. (2018). Analysis of the income gap of cocoa producing households in Ghana: Comparison of actual incomes with the Living Income Benchmark. Living Income Community of Practice. https://www.cocoainitiative.org/sites/default/files/resources/INCOME-GAP-FOR-COCOA-GROWING-HH-IN-GHANA.pdf",
        "https://www.cocoainitiative.org/sites/default/files/resources/INCOME-GAP-FOR-COCOA-GROWING-HH-IN-GHANA.pdf", "Tyszler et al. (2018)"),
    "SMITH2018": (
        "Smith, S., & Sarpong, D. (2018). Living income report: Rural Ghana, cocoa growing areas of Ashanti, Central, Eastern, and Western Regions (Series 1, Report 1). Living Income Community of Practice. https://www.cocoainitiative.org/sites/default/files/resources/LIVING-INCOME-REPORT-FOR-GHANA.pdf",
        "https://www.cocoainitiative.org/sites/default/files/resources/LIVING-INCOME-REPORT-FOR-GHANA.pdf", "Smith and Sarpong (2018)"),
    "BOANSI2024": (
        "Boansi, D., Gyasi, M., Nuamah, S., Tham-Agyekum, E. K., Ankuyi, F., Frimpong, R., Gbafah, A., & Gyan, C. B. (2024). Impact of agricultural credit on productivity, cost and returns from cocoa production in Ghana. Cogent Economics & Finance, 12(1), Article 2402035. https://doi.org/10.1080/23322039.2024.2402035",
        "https://doi.org/10.1080/23322039.2024.2402035", "Boansi et al. (2024)"),
    "AGYEMANBOATEN2024": (
        "Agyeman-Boaten, S. Y. (2024). Determinants of poverty in rural cocoa farming communities in Ghana: Unidimensional and multidimensional analysis. Cogent Economics & Finance, 12(1), Article 2397808. https://doi.org/10.1080/23322039.2024.2397808",
        "https://doi.org/10.1080/23322039.2024.2397808", "Agyeman-Boaten (2024)"),
    # ---------------- News ------------------------------------------------------------------
    "NEWS_ROADS2018": (
        "MyJoyOnline. (2018, July 16). The district that leads in cocoa production but its roads lead to hell. MyJoyOnline. https://www.myjoyonline.com/the-district-that-leads-in-cocoa-production-but-its-roads-lead-to-hell/",
        "https://www.myjoyonline.com/the-district-that-leads-in-cocoa-production-but-its-roads-lead-to-hell/", "MyJoyOnline (2018)"),
    "NEWS_BOAFO2024": (
        "MyJoyOnline. (2024a, March 28). Cocobod attributes low production of cocoa beans to bad weather. https://www.myjoyonline.com/cocobod-attributes-low-production-of-cocoa-beans-to-bad-weather/",
        "https://www.myjoyonline.com/cocobod-attributes-low-production-of-cocoa-beans-to-bad-weather/", "MyJoyOnline (2024a)"),
    "NEWS_DRY2024": (
        "MyJoyOnline. (2024b, August 26). Dry spell: Affected farmers have lost investment of GH₵3.5bn - Agric Minister. https://www.myjoyonline.com/dry-spell-affected-farmers-have-lost-investment-of-3-5bn-cedis-agric-minister/",
        "https://www.myjoyonline.com/dry-spell-affected-farmers-have-lost-investment-of-3-5bn-cedis-agric-minister/", "MyJoyOnline (2024b)"),
    "NEWS_FALL2026": (
        "MyJoyOnline. (2026, July 31). Ghana's cocoa production is expected to fall 16% next season. https://www.myjoyonline.com/ghanas-cocoa-production-is-expected-to-fall-16-next-season/",
        "https://www.myjoyonline.com/ghanas-cocoa-production-is-expected-to-fall-16-next-season/", "MyJoyOnline (2026)"),
    "NEWS_LOWRAINS2013": (
        "MyJoyOnline. (2013, October 16). Low rains to reduce cocoa harvest. https://www.myjoyonline.com/low-rains-to-reduce-cocoa-harvest/",
        "https://www.myjoyonline.com/low-rains-to-reduce-cocoa-harvest/", "MyJoyOnline (2013)"),
    "NEWS_BILL2026": (
        "Ghana News Agency. (2026, July 31). Parliament passes Ghana COCOBOD Bill to strengthen cocoa sector regulation. https://gna.org.gh/2026/07/parliament-passes-ghana-cocobod-bill-to-strengthen-cocoa-sector-regulation/",
        "https://gna.org.gh/2026/07/parliament-passes-ghana-cocobod-bill-to-strengthen-cocoa-sector-regulation/", "Ghana News Agency (2026)"),
    # ---------------- Soka University of America ------------------------------------------
    "SUA_CAL": (
        "Soka University of America. (n.d.). Academic calendar. University Catalog. Retrieved December 4, 2026, from https://catalog.soka.edu/academic-calendar",
        "https://catalog.soka.edu/academic-calendar", "Soka University of America (n.d.), Academic calendar"),
    # ---------------- Generative AI ---------------------------------------------------------
    "AI": (
        "Anthropic. (2026). Claude (Opus 5.5 version) [Large language model]. https://claude.ai",
        "https://claude.ai", "Anthropic (2026)"),
}

# The CPC data provider asks users to include this acknowledgment.
CPC_ACK = ("CPC Global Unified Temperature data provided by the NOAA PSL, Boulder, Colorado, USA, "
           "from their website at https://psl.noaa.gov")
