// Builds "Meeting Follow-up - Emmanuel Adutwum.docx" from meeting_followup_content.json.
// Run after build_meeting_followup.py:  NODE_PATH=<folder with docx installed> node handover/build_meeting_followup_doc.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
  HeadingLevel, ExternalHyperlink, AlignmentType, LevelFormat, BorderStyle,
} = require("docx");

const dir = __dirname;
const C = JSON.parse(fs.readFileSync(path.join(dir, "meeting_followup_content.json"), "utf8"));
const OUT = path.join(dir, "Meeting Follow-up - Emmanuel Adutwum.docx");
const FONT = "Calibri";
const W = 9360; // text width in DXA (US Letter, 1 inch margins)

const fmt = (n) => (n === null || n === undefined || Number.isNaN(n) ? "" : Math.round(n).toLocaleString("en-US"));
const f1 = (n) => (n === null || n === undefined || Number.isNaN(n) ? "" : Number(n).toFixed(1));
const t = (text, o = {}) => new TextRun({ text, font: FONT, size: 22, ...o });
const link = (text, url) => new ExternalHyperlink({ link: url, children: [t(text, { style: "Hyperlink", color: "0563C1", underline: {} })] });
const p = (children, o = {}) => new Paragraph({ children: Array.isArray(children) ? children : [t(children)], spacing: { after: 120, line: 276 }, ...o });
const h1 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text, font: FONT })] });
const h2 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text, font: FONT })] });
const bullet = (children) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: Array.isArray(children) ? children : [t(children)], spacing: { after: 60 } });

function table(header, rows, widths) {
  const total = widths.reduce((a, b) => a + b, 0);
  const border = { style: BorderStyle.SINGLE, size: 4, color: "BFBFBF" };
  const borders = { top: border, bottom: border, left: border, right: border };
  const cell = (content, w, head) => new TableCell({
    width: { size: w, type: WidthType.DXA },
    borders,
    shading: head ? { type: ShadingType.CLEAR, color: "auto", fill: "4F6D7A" } : undefined,
    margins: { top: 50, bottom: 50, left: 90, right: 90 },
    children: [new Paragraph({ children: typeof content === "string" ? [t(content, { size: 19, bold: head, color: head ? "FFFFFF" : undefined })] : content })],
  });
  return new Table({
    width: { size: total, type: WidthType.DXA },
    columnWidths: widths,
    rows: [
      new TableRow({ tableHeader: true, children: header.map((h, i) => cell(h, widths[i], true)) }),
      ...rows.map((r) => new TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], false)) })),
    ],
  });
}
const small = (text) => [t(text, { size: 19 })];
const smallLink = (text, url) => [new ExternalHyperlink({ link: url, children: [t(text, { size: 19, color: "0563C1", underline: {} })] })];
const space = () => new Paragraph({ children: [], spacing: { after: 60 } });

const D = C.docs;
const body = [];

body.push(new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: "Follow-up to our meeting: cocoa production, economic timeline and temperature", font: FONT })] }));
body.push(p([t("Emmanuel Adutwum, Economics Capstone, Soka University of America. Prepared for Professor Diya Mazumder, 25 November 2026.", { italics: true })]));
body.push(p("At our meeting you asked me to give the link for the cocoa production data I found, and then to collect three things: government documentation on cocoa production in Ghana over the past ten years, news on major changes in Ghana's economy and in Africa as a timeline, and temperature and extreme heat by region and year. This note answers each in turn. Every number is also in the Excel file that comes with it, \"Cocoa Production, Timeline and Temperature - Emmanuel Adutwum.xlsx\", with its source and link."));

// 1
body.push(h1("1. The cocoa production data I found"));
body.push(p([t("Source: ", { bold: true }), t("Ghana Cocoa Board (COCOBOD), Regional Cocoa Purchases. "), link("https://cocobod.gh/cocoa-purchases", "https://cocobod.gh/cocoa-purchases")]));
body.push(bullet([t("Frequency: ", { bold: true }), t("annual, by crop year (October to September), 1969/70 to 2019/20. COCOBOD's table has no row for 1976/77.")]));
body.push(bullet([t("Units: ", { bold: true }), t("tonnes of cocoa beans. COCOBOD counts production as the cocoa it buys from farmers (purchases).")]));
body.push(bullet([t("Regions: ", { bold: true }), t("Ashanti, Brong Ahafo, Eastern, Central, Western and Volta, the cocoa regions before the 2018 split. COCOBOD labels the Western column \"Western North\" in every year, even before 2018; it holds the whole former Western Region. The regions add up exactly to the national total in every year.")]));
body.push(p("COCOBOD has not published regional figures after 2019/20. I have drafted a request to COCOBOD for later years and for district figures."));

// 2
body.push(h1("2. Government documentation on cocoa production, 2016/17 to 2025/26"));
body.push(p("The table gives one figure per crop year, each from a Ghanaian government document. COCOBOD's annual reports stop at 2020/21, so later years come from the Ministry of Finance's budget statements, its COCOBOD Turnaround Strategy, and the State Interests and Governance Authority (SIGA), which reports on state enterprises. Page numbers are PDF page numbers."));
const seen = new Set();
const main = C.cocoa.filter((r) => (seen.has(r.year) ? false : seen.add(r.year)));
body.push(table(["Crop year", "Tonnes", "Measure", "Source"],
  main.map((r) => [r.year, fmt(r.tonnes), r.measure, smallLink(`${D[r.doc][0]}${r.page ? ", p. " + r.page : ""}`, D[r.doc][1])]),
  [1100, 1200, 2200, 4860]));
body.push(space());
body.push(p("Three points about these figures."));
body.push(bullet("Documents revise their own numbers. For 2019/20, the 2019/20 annual report gives 775,488 tonnes, the 2020/21 report gives 770,694, and COCOBOD's website gives 766,977. For 2020/21, the annual report gives 1,047,385 and the 2022 Budget gives 1,045,500. All versions are on the sheet \"Cocoa - government figures\"."));
body.push(bullet("For 2023/24 and 2024/25 the only government figures I found are COCOBOD's purchases for its financial year (October to September, the same months as the crop year), from management accounts reported to SIGA. Purchases miss beans smuggled out of Ghana, which COCOBOD and the Ministry of Finance both name as a problem in those years."));
body.push(bullet("2025/26 is production up to August 2026 as reported in the 2027 Budget; the same paragraph gives cumulative purchases of 690,000 tonnes."));

body.push(h2("What the government documents say caused the changes"));
for (const s of C.statements) {
  body.push(bullet([t(`${s.period}: `, { bold: true }), t(s.text + " "), new ExternalHyperlink({ link: D[s.doc][1], children: [t(`(${D[s.doc][0]}, p. ${s.page})`, { color: "0563C1", underline: {} })] })]));
}

body.push(h2("A second government measure: cocoa in GDP"));
body.push(p("The Ghana Statistical Service reports the value added of the cocoa sector in its quarterly GDP. It moves with the tonnage above: down in 2024, up in 2025. GSS revises recent years; the 2025 Budget reported a 22.4 percent fall for 2024, and the September 2026 GSS bulletin gives 21.5 percent."));
body.push(table(["Year", "Cocoa value added (GH¢ million, 2013 prices)", "Growth (%)"],
  C.gss.map((r) => [String(r.year), fmt(r.cocoa_ghs_m), r.growth_pct === null ? "" : f1(r.growth_pct)]), [1500, 4800, 3060]));
body.push(p([t("Source: Ghana Statistical Service, Rebased GDP quarterly bulletin 2006 to 2026Q2 (September 2026), ", { size: 19 }), new ExternalHyperlink({ link: "https://statsghana.gov.gh/", children: [t("statsghana.gov.gh", { size: 19, color: "0563C1", underline: {} })] }), t(". Quarters are added to calendar years.", { size: 19 })], { spacing: { before: 60, after: 120 } }));

body.push(h2("The documents, with links"));
const used = ["AR1617", "AR1718", "AR1920", "AR2021", "B2021", "B2022", "B2023", "B2025", "B2026", "B2027", "MY2024", "MY2026", "TURN", "SIGA"];
for (const k of used) body.push(bullet([link(D[k][0], D[k][1])]));
body.push(p("All Ministry of Finance budget statements, from 2000 to 2027, are listed at https://mofep.gov.gh/publications/budget-statements. COCOBOD's annual reports are at https://cocobod.gh/resources/annual-report."));

// 3
body.push(h1("3. Timeline of major economic changes, 2020 to 2026"));
body.push(p("I used Ghanaian outlets (Ghana News Agency, Graphic, Citi Newsroom, MyJoyOnline) and government documents wherever one reported the event. I opened every link on 25 November 2026."));
for (const area of ["Ghana", "Africa"]) {
  body.push(h2(area === "Ghana" ? "Ghana" : "Africa and West Africa"));
  const rows = C.timeline.filter((r) => r.area === area).map((r) => [r.date, r.event, smallLink(r.source, r.url)]);
  body.push(table(["Date", "What happened", "Source"], rows, [1500, 5100, 2760]));
}
body.push(space());
body.push(p("Read together, the timeline shows the economy moving from crisis (2022: debt default, 54 percent inflation, IMF programme) to stabilisation (2025 and 2026: single-digit inflation, a stronger cedi, 6 percent growth, the end of the IMF programme). Cocoa went through its own crisis in 2023/24 and recovered in 2025/26, and a strong El Nino is now forecast for the 2026/27 season."));

// 4
body.push(h1("4. Temperature and extreme heat by region and year"));
body.push(p("The Excel file has temperature for each of Ghana's 16 regions and every year from 1981 to 2025, with these measures:"));
body.push(bullet([t("Mean daily maximum temperature: ", { bold: true }), t("the average of each day's highest temperature over the year.")]));
body.push(bullet([t("Extreme temperature: ", { bold: true }), t("the hottest day of the year, the number of hot days (maximum of 35 C or more), very hot days (40 C or more) and warm nights (minimum of 25 C or more).")]));
body.push(bullet([t("Extreme heat degree days above 30 C: ", { bold: true }), t("how far and for how long temperature went above 30 C during the year; one degree above 30 C for a whole day counts as one. This is the measure Schlenker and Roberts (2009) use: crop yields rise with temperature up to about 29 to 32 C and fall steeply above it. I read \"extreme hdd\" in my notes as this heat measure, since heating degree days measure cold and do not apply to Ghana.")]));
body.push(p("Average per year in each region, for the 1991-2020 normal and for the last ten years:"));
const R = C.region.slice().sort((a, b) => b.edd_1625 - a.edd_1625);
body.push(table(["Region", "Mean daily max (C) 1991-2020", "2016-2025", "Hot days 1991-2020", "2016-2025", "Extreme degree days 1991-2020", "2016-2025 (without 2023)"],
  R.map((r) => [r.region, f1(r.tmax_9120), f1(r.tmax_1625), fmt(r.hot_9120), fmt(r.hot_1625), fmt(r.edd_9120), fmt(r.edd_1625)]),
  [1660, 1300, 1100, 1300, 1100, 1800, 1100]));
body.push(space());
body.push(p("Every region is hotter in 2016-2025 than in its 1991-2020 normal. The mean daily maximum is 0.6 C (Volta) to 1.4 C (Ashanti) higher. The Upper East, North East, Upper West and Northern regions have the most heat: 182 to 198 hot days a year and 570 to 654 extreme degree days in 2016-2025, against 2 to 10 hot days and 163 to 216 extreme degree days in Central, Western and Greater Accra. The largest relative rise in extreme heat is in the cocoa belt and the south: extreme degree days are 46 to 54 percent above normal in Ashanti, Ahafo and Central and 42 to 49 percent above in Bono, Eastern and Western, against 17 to 22 percent in the Upper East, Upper West and North East. The 2016-2025 averages of extreme degree days leave out 2023 (see below), so they average nine years."));

body.push(h2("Where the temperature data come from"));
body.push(p("No Ghanaian institution publishes daily temperature for download. The Ghana Meteorological Agency (GMet) supplies station data on request, and my request is drafted. Until it arrives, the figures come from NOAA's CPC Global Daily Temperature, which is built from daily reports of weather stations, Ghana's synoptic stations among them, spread over a half-degree grid (about 55 km). Each region's value is the average of the grid cells that cover it."));
body.push(p("I checked these figures against two other series for Ghana as a whole, ERA5 and CRU (World Bank Climate Change Knowledge Portal, which gives no regional series). For the daily maximum the three agree: the average of my regions correlates 0.70 with ERA5 and 0.62 with CRU from year to year, and all three warm at about the same rate from 1981 to 2024 (0.20 C per decade in CPC and CRU, 0.27 in ERA5); hot days correlate 0.71 with ERA5's count. The daily minimum does not pass the check in 2023. In parts of Oti, Volta and the north the NOAA grid reads 10 to 17 C below normal for months, which points to bad station reports from near the Togo and Burkina Faso borders, while CRU puts 2023 slightly warmer than normal. I left every 2023 value that uses the daily minimum blank (mean minimum, mean temperature, warm nights and extreme degree days) and put nothing in its place; maximum temperature and hot days for 2023 are complete. In 2022 and 2024 the minimum reads about 0.6 to 0.7 C lower than CRU, which lowers extreme degree days by about 4 percent; those years are kept and marked 'caution' in the Excel file. An earlier source, NASA POWER, failed this check outright (correlation 0.26 with CRU and a cooling trend) and is not used."));
for (const s of C.temp_sources) body.push(bullet([link(s.name, s.url)]));

// 5
body.push(h1("5. What is still outstanding"));
body.push(bullet("Ghana Meteorological Agency station data (daily temperature and rainfall), to replace the gridded temperature with Ghanaian station records."));
body.push(bullet("COCOBOD regional and district production after 2019/20, which COCOBOD does not publish; a request letter is drafted."));
body.push(bullet("An official COCOBOD crop-year total for 2023/24 and 2024/25 (the figures above are financial-year purchases)."));

const doc = new Document({
  creator: "Emmanuel Adutwum",
  title: "Follow-up to our meeting",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 36, bold: true, color: "1F3A4D" }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 28, bold: true, color: "1F3A4D" }, paragraph: { spacing: { before: 300, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 24, bold: true, color: "4F6D7A" }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: body }],
});

const S = C.summary_text || {};
Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("Wrote", OUT); });
module.exports = { S };
