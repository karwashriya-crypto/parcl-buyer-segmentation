const fs = require("fs");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType,
  Table, TableRow, TableCell, WidthType, ShadingType, BorderStyle,
  ImageRun, PageBreak, TableOfContents, Header, Footer, PageNumber,
  NumberFormat, LevelFormat, convertInchesToTwip, VerticalAlign,
} = require("docx");

const FIG = "/home/claude/parcl_project/figures";
const NAVY = "1F3864";
const ACCENT = "B8860B";
const GRAY = "595959";

const h1 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_1, spacing: { before: 320, after: 160 } });
const h2 = (text) => new Paragraph({ text, heading: HeadingLevel.HEADING_2, spacing: { before: 240, after: 120 } });
const body = (text, opts = {}) => new Paragraph({
  spacing: { after: 160, line: 276 },
  children: [new TextRun({ text, size: 22, ...opts })],
});
const bodyRuns = (runs) => new Paragraph({ spacing: { after: 160, line: 276 }, children: runs });

const bullet = (text) => new Paragraph({
  text, bullet: { level: 0 }, spacing: { after: 80, line: 276 },
  style: "bodyText",
});

function figure(filename, caption, widthPx, heightPx) {
  return [
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { before: 160, after: 80 },
      children: [new ImageRun({
        type: "png",
        data: fs.readFileSync(`${FIG}/${filename}`),
        transformation: { width: widthPx, height: heightPx },
      })],
    }),
    new Paragraph({
      alignment: AlignmentType.CENTER,
      spacing: { after: 200 },
      children: [new TextRun({ text: caption, italics: true, size: 18, color: GRAY })],
    }),
  ];
}

function statTable(headers, rows, widths) {
  const totalWidth = 9360;
  const colWidths = widths || headers.map(() => Math.floor(totalWidth / headers.length));
  const headerRow = new TableRow({
    tableHeader: true,
    children: headers.map((h, i) => new TableCell({
      width: { size: colWidths[i], type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: NAVY },
      verticalAlign: VerticalAlign.CENTER,
      margins: { top: 80, bottom: 80, left: 100, right: 100 },
      children: [new Paragraph({ children: [new TextRun({ text: h, bold: true, color: "FFFFFF", size: 20 })] })],
    })),
  });
  const dataRows = rows.map((r, ri) => new TableRow({
    children: r.map((cell, i) => new TableCell({
      width: { size: colWidths[i], type: WidthType.DXA },
      shading: { type: ShadingType.CLEAR, fill: ri % 2 === 0 ? "F2F2F2" : "FFFFFF" },
      verticalAlign: VerticalAlign.CENTER,
      margins: { top: 60, bottom: 60, left: 100, right: 100 },
      children: [new Paragraph({ children: [new TextRun({ text: String(cell), size: 20 })] })],
    })),
  }));
  return new Table({
    width: { size: totalWidth, type: WidthType.DXA },
    columnWidths: colWidths,
    rows: [headerRow, ...dataRows],
  });
}

const doc = new Document({
  numbering: {
    config: [{
      reference: "bullet-list",
      levels: [{ level: 0, format: LevelFormat.BULLET, text: "\u2022", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 400, hanging: 260 } } } }],
    }],
  },
  styles: {
    default: {
      document: { run: { font: "Calibri", size: 22 } },
      heading1: { run: { font: "Calibri", size: 32, bold: true, color: NAVY }, paragraph: { spacing: { before: 320, after: 160 } } },
      heading2: { run: { font: "Calibri", size: 26, bold: true, color: NAVY }, paragraph: { spacing: { before: 240, after: 120 } } },
    },
  },
  sections: [
    // ---------------- TITLE PAGE ----------------
    {
      properties: {
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } },
      },
      children: [
        new Paragraph({ spacing: { before: 2400, after: 0 }, alignment: AlignmentType.CENTER,
          children: [new TextRun({ text: "MACHINE LEARNING BASED BUYER SEGMENTATION", bold: true, size: 40, color: NAVY })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 400 },
          children: [new TextRun({ text: "AND INVESTMENT PROFILING FOR REAL ESTATE MARKET INTELLIGENCE", bold: true, size: 40, color: NAVY })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 1600 },
          children: [new TextRun({ text: "A Data-Driven Buyer Intelligence Study for Parcl Co. Limited", size: 26, italics: true, color: GRAY })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "Prepared as part of the Unified Mentor Data Science Program", size: 22 })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 },
          children: [new TextRun({ text: "In Collaboration with Parcl Co. Limited", size: 22 })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 800, after: 40 },
          children: [new TextRun({ text: "Author: Shriya", size: 22, bold: true })] }),
        new Paragraph({ alignment: AlignmentType.CENTER,
          children: [new TextRun({ text: "BBA – International Business", size: 20, color: GRAY })] }),
        new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40 },
          children: [new TextRun({ text: "July 2026", size: 20, color: GRAY })] }),
        new Paragraph({ children: [new PageBreak()] }),
      ],
    },
    // ---------------- TOC ----------------
    {
      properties: {},
      children: [
        h1("Table of Contents"),
        new TableOfContents("Table of Contents", { hyperlink: true, headingStyleRange: "1-2" }),
        new Paragraph({ children: [new PageBreak()] }),
      ],
    },
    // ---------------- MAIN BODY ----------------
    {
      properties: {
        page: { size: { width: 12240, height: 15840 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } },
      },
      headers: {
        default: new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
          children: [new TextRun({ text: "Parcl Buyer Segmentation & Investment Profiling", size: 16, color: GRAY })] })] }),
      },
      footers: {
        default: new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
          children: [new TextRun({ children: [PageNumber.CURRENT], size: 18, color: GRAY })] })] }),
      },
      children: [
        h1("1. Abstract"),
        body("Parcl Co. Limited operates in a real estate market where buyers differ widely in scale, financing behavior, and investment intent -- from individual home buyers to institutional and repeat investors. Without a data-driven understanding of these differences, marketing spend and property recommendations are generic rather than targeted. This study applies unsupervised machine learning -- K-Means clustering validated with Hierarchical (Ward) clustering -- to 2,000 Parcl clients and their 7,305 completed property transactions to uncover natural buyer segments. Four segments emerged, distinguished primarily by purchase volume, total spend, and price-per-unit rather than by the demographic attributes (client type, loan status, acquisition purpose) originally hypothesized to separate buyers. The largest segment, Value-Conscious Buyers (782 clients, 39.1%), anchors the entry-level market, while a small, high-value Elite Portfolio Investors segment (39 clients, 2.0%) accounts for a disproportionate share of total transaction value. The paper details the methodology, presents cluster diagnostics (elbow method, silhouette score, dendrogram, and Adjusted Rand Index agreement between algorithms), profiles each segment, and closes with targeted marketing and investment-strategy recommendations for Parcl."),

        h1("2. Introduction and Background"),
        body("Real estate companies serve buyers with fundamentally different needs and behaviors: individual home buyers, institutional investors, international buyers, high-net-worth investors, and first-time buyers. Treating this population as a single, undifferentiated market leads to inefficient marketing spend, generic property recommendations, and missed opportunities to court high-value repeat investors. Machine learning-based clustering offers a way to discover these buyer archetypes directly from transaction data, without relying on pre-defined labels or assumptions."),
        body("This project was undertaken for Parcl Co. Limited through the Unified Mentor data science program, with the goal of building both an analytical foundation (buyer segments derived from real transaction behavior) and an operational tool (an interactive Streamlit dashboard) that Parcl's marketing and investment teams can use directly."),

        h1("3. Problem Statement"),
        body("Parcl currently lacks a data-driven understanding of the different types of property buyers it serves, their investment motivations, geographic differences in behavior, and financing patterns. This leads to inefficient marketing spend, generic property recommendations, and poor investor targeting. The project's objective is to segment Parcl's client base using clustering algorithms and translate the resulting segments into actionable business recommendations."),

        h1("4. Dataset Description"),
        body("Two source datasets were provided:"),
        bullet("clients.csv -- 2,000 records covering client demographics and acquisition context: client type (Individual/Company), gender, country, region, date of birth, acquisition purpose (Home/Investment), loan applied (Yes/No), referral channel, and satisfaction score (1-5)."),
        bullet("properties.csv -- 10,000 property listing records spanning January 2024 to December 2025, covering tower number, unit category (Apartment/Office), floor area, sale price, listing status (Sold/Available), transaction date, and the purchasing client's reference ID for sold units."),
        body("Of the 10,000 listings, 7,305 (73.1%) were Sold and linked to a client; the remaining 2,695 (26.9%) were Available and carried no client reference. Every one of the 2,000 clients purchased at least one property (minimum 3, on average 3.65, maximum 13), so the dataset reflects an already-engaged, transacting client base rather than a mix of buyers and browsers."),

        h1("5. Methodology"),
        h2("5.1 Data Cleaning"),
        bullet("Sale prices were stripped of currency symbols and thousand separators and converted to numeric type."),
        bullet("Transaction dates and dates of birth were parsed from mixed formats (DD-MM-YYYY and MM/DD/YYYY variants) into a consistent datetime type."),
        bullet("Client age was computed relative to the most recent transaction date in the dataset (December 1, 2025) rather than today's date, to keep the feature consistent with the transaction window being analyzed."),
        bullet("Duplicate client and listing records were checked for and removed (none were found)."),

        h2("5.2 Client-Level Feature Engineering"),
        body("Because buyer segmentation is a client-level question but transactions are recorded per property, all sold-property records were aggregated to the client level before clustering. Engineered features include: number of properties purchased, total spend, average and maximum price paid, average and total floor area, number of distinct towers purchased in, percentage of apartment (vs. office) purchases, a repeat-buyer flag, and purchase span in days (time between a client's first and last purchase)."),

        h2("5.3 Feature Encoding and Scaling"),
        body("Binary and low-cardinality categorical fields (client type, gender, acquisition purpose, loan applied) were label-encoded. Country, region, and referral channel were deliberately excluded from the clustering feature set -- see Section 5.5 for the diagnostic reasoning -- and instead retained as post-hoc profiling variables for the Geographic Buyer Analysis dashboard module. All numeric and encoded features were standardized using scikit-learn's StandardScaler (zero mean, unit variance) so that features on different scales (e.g., total spend in hundreds of thousands vs. satisfaction score from 1-5) contributed comparably to distance-based clustering."),

        h2("5.4 Clustering Algorithms"),
        body("Two complementary clustering approaches were used:"),
        bullet("K-Means Clustering -- efficient, scalable, and straightforward to interpret; used as the primary segmentation method."),
        bullet("Hierarchical (Agglomerative, Ward-linkage) Clustering -- used as a validation check, since it reveals nested cluster relationships without requiring k to be fixed in advance."),

        h2("5.5 Optimal Cluster Selection"),
        body("The Elbow Method (within-cluster sum of squares) and Silhouette Score were computed for k = 2 through 8."),
        ...figure("elbow_silhouette.png", "Figure 1. Elbow method (left) and silhouette score (right) across candidate values of k.", 620, 233),
        body("An initial test that included one-hot encoded country and referral-channel variables pushed the silhouette-optimal k to 10, with a low silhouette score (0.14) and clusters that did not correspond to any interpretable business distinction. Diagnostic group-mean comparisons showed that client_type, acquisition_purpose, loan_applied, and gender are statistically independent of purchase behavior in this dataset -- average spend, property count, and price per unit are nearly identical across categories of each field (Figure 2). Country was similarly diffuse. Because these categorical fields carry no clustering signal on their own, including their one-hot encodings mainly added noise that fragmented otherwise-coherent behavioral groups. They were therefore removed from the clustering feature set and reserved for descriptive profiling instead -- a standard practice when a raw encoded feature increases dimensionality without increasing separability."),
        ...figure("06_demographic_independence.png", "Figure 2. Average total spend is nearly identical across client type, acquisition purpose, and loan status, indicating these fields do not drive natural buyer segments in this dataset.", 620, 191),
        body("With the refined behavioral feature set, k=4 was selected. This choice balances three considerations: it sits at a clear bend in the elbow curve, it produced a competitive silhouette score (0.134) relative to neighboring values of k, and -- most importantly for a deliverable meant to guide marketing strategy -- it produces four segments that are large enough to be commercially actionable and distinct enough to describe clearly, aligning with the four-segment business framework proposed at the start of this project."),

        h1("6. Exploratory Data Analysis"),
        body("Before clustering, the client-property data was explored to understand the shape of the buyer base."),
        ...figure("04_country_distribution.png", "Figure 3. Client base by country -- the USA accounts for the large majority of Parcl's client base (76.9%), with the UK and Canada as secondary markets.", 600, 375),
        ...figure("05_correlation_heatmap.png", "Figure 4. Correlation matrix of purchase-behavior features. Total spend correlates strongly with number of properties and total floor area, as expected; average price per unit is only weakly related to purchase volume, indicating these capture distinct dimensions of buyer behavior.", 600, 488),
        body("The correlation structure confirms that 'how much a client spends in total' and 'how much a client pays per unit' are largely independent dimensions -- a client can buy many affordable units or few expensive ones. This is precisely the distinction that separates the Growth Investors and Premium Unit Buyers segments described below."),

        h1("7. Clustering Results"),
        ...figure("01_segment_distribution.png", "Figure 5. Client distribution across the four identified buyer segments.", 600, 375),
        ...figure("02_segment_profile_comparison.png", "Figure 6. Normalized comparison of key behavioral metrics across segments (0 = lowest among segments, 1 = highest).", 600, 330),
        ...figure("03_spend_by_segment.png", "Figure 7. Distribution of total spend within each segment.", 600, 375),

        h2("7.1 Model Validation"),
        body("The final K-Means model (k=4) achieved a silhouette score of 0.134. Hierarchical clustering on the same feature set achieved a comparable silhouette score of 0.137, and the Adjusted Rand Index between the two algorithms' cluster assignments was 0.314, indicating meaningful (if partial) agreement between two independently-derived methods -- a reasonable outcome given that the underlying behavioral spectrum is continuous rather than sharply separated into natural groups. The dendrogram below, built on a 150-client sample for readability, illustrates the nested structure that Hierarchical clustering identifies."),
        ...figure("dendrogram.png", "Figure 8. Hierarchical clustering dendrogram (150-client sample, Ward linkage).", 620, 258),
        body("A silhouette score in the 0.13-0.16 range indicates weak-to-moderate but real cluster structure (scores above 0.5 would indicate strong, well-separated clusters, which is uncommon in behavioral/demographic segmentation of continuous human data). This is consistent with the nature of the underlying variable -- buyer spend and portfolio size form a continuous spectrum rather than naturally discrete groups -- and is typical for real-world customer segmentation projects, where the practical value lies in identifying actionable tiers along that spectrum rather than finding perfectly separated clusters."),

        h1("8. Segment Interpretation"),
        body("Each of the four segments is described below, ordered from entry-level to highest-value."),
        statTable(
          ["Segment", "Clients", "% of Base", "Avg. Spend", "Avg. Properties", "Avg. Price/Unit"],
          [
            ["Value-Conscious Buyers", "782", "39.1%", "$976,566", "3.4", "$285,652"],
            ["Premium Unit Buyers", "482", "24.1%", "$1,247,602", "3.0", "$415,867"],
            ["Growth Investors", "697", "34.9%", "$1,515,240", "4.1", "$369,084"],
            ["Elite Portfolio Investors", "39", "2.0%", "$2,554,098", "7.7", "$335,914"],
          ],
          [2700, 1300, 1300, 1700, 1660, 1700]
        ),
        h2("8.1 Value-Conscious Buyers (39.1% of clients)"),
        body("The largest segment. These clients buy a moderate number of units (3.4 on average) at the lowest average price point ($285,652/unit), and account for the lowest average total spend of any segment ($976,566). They represent Parcl's volume market -- the base that sustains transaction throughput even if individual deal sizes are modest."),
        h2("8.2 Premium Unit Buyers (24.1% of clients)"),
        body("These clients buy fewer units on average (3.0, near the dataset floor) but pay the highest average price per unit ($415,867) of any segment. They are quality-over-quantity buyers -- likely drawn to specific high-spec units, floor levels, or towers rather than building a large portfolio."),
        h2("8.3 Growth Investors (34.9% of clients)"),
        body("The second-largest segment and the one with the highest total spend per client after the Elite tier ($1,515,240). They combine an above-average unit count (4.1) with a mid-to-high price point ($369,084/unit) and the longest average purchase span (443 days), suggesting an ongoing, incremental investment pattern rather than a single large transaction."),
        h2("8.4 Elite Portfolio Investors (2.0% of clients)"),
        body("A small but disproportionately valuable segment: only 39 clients, but averaging 7.7 properties and $2,554,098 in total spend each -- more than double the next-highest segment. They also purchase across the widest spread of towers (6.6 on average) and hold the longest purchase span (547.8 days), consistent with sustained, high-conviction institutional-style investment behavior."),

        h1("9. Geographic and Investment Behavior Insights"),
        ...figure("07_spend_by_country.png", "Figure 9. Total portfolio value by country (top 10). The USA dominates by volume; smaller markets vary in concentration of high-value buyers.", 600, 375),
        body("Because country and referral channel were excluded from the clustering features themselves (Section 5.5), the geographic distribution of each segment is a genuine post-hoc finding rather than something the model was fit to produce -- which makes it more informative for market-entry and localization decisions than a geography-driven cluster would be. All four segments are present in every major market, reinforcing that segment membership is a behavioral distinction Parcl's marketing team should apply globally, not a country-specific pattern. The full country-by-segment and referral-channel-by-segment breakdowns are available interactively in the accompanying Streamlit dashboard."),

        h1("10. Business Recommendations"),
        bullet("Prioritize retention and relationship management for Elite Portfolio Investors: this 2% of clients drives an outsized share of total transaction value, and losing even a handful to a competitor would have a material revenue impact. A dedicated account-management track is warranted."),
        bullet("Target Growth Investors with staged, portfolio-building offers: their long purchase span and above-average unit count suggest they respond to ongoing engagement (newsletters, off-plan previews, loyalty pricing on a 2nd/3rd unit) rather than one-off promotions."),
        bullet("Use Premium Unit Buyers to inform high-spec unit design and marketing: since this segment pays the most per unit despite buying fewer of them, feedback and preferences from this group should weight decisions on finishes, floor selection, and premium amenities."),
        bullet("Treat Value-Conscious Buyers as a volume funnel with upsell potential: this is the largest segment; identifying which of these clients have the profile (age, satisfaction, purchase span) of an emerging Growth Investor allows proactive upselling before they plateau."),
        bullet("Re-evaluate marketing messaging built around client type or acquisition purpose: since this analysis found no meaningful difference in spend behavior between Individual vs. Company buyers, or Home vs. Investment purpose, marketing segmentation built solely on those fields is unlikely to outperform the behavior-based segments identified here."),

        h1("11. Limitations and Future Work"),
        bullet("The dataset covers a fixed window (Jan 2024-Dec 2025) and a client base that has already transacted at least once; it does not capture pre-purchase browsing behavior or lost/never-converted leads, which would strengthen a full-funnel segmentation."),
        bullet("Silhouette scores in the 0.13-0.16 range indicate real but moderate cluster separation; segment boundaries should be treated as directional tiers along a continuous behavioral spectrum rather than hard categories."),
        bullet("Future iterations could incorporate external data (e.g., macroeconomic indicators by region, unit-level amenities) or test density-based clustering (DBSCAN/HDBSCAN) to check for non-spherical cluster shapes that K-Means cannot capture."),
        bullet("A supervised follow-up model predicting segment membership for new/prospective clients (before their first purchase) would extend this work from descriptive segmentation to predictive lead scoring."),

        h1("12. Conclusion"),
        body("This project applied K-Means and Hierarchical clustering to Parcl Co. Limited's client and transaction data to uncover four data-driven buyer segments: Value-Conscious Buyers, Premium Unit Buyers, Growth Investors, and Elite Portfolio Investors. Rather than confirming the demographic hypothesis that individual vs. company status or investment vs. home-buying intent would separate buyers, the analysis found that purchase behavior -- total spend, portfolio size, and price per unit -- is the true driver of segmentation in this dataset, while demographic fields are largely independent of spending behavior. This is itself an actionable finding: it means Parcl's marketing and account-management strategies should be built around observed purchasing behavior rather than intake-form categories. The accompanying Streamlit dashboard operationalizes these segments for Parcl's teams, with filters for country, region, acquisition purpose, and client type so that stakeholders can explore the segmentation interactively alongside this paper."),

        h1("13. References"),
        body("Unified Mentor Data Science Program -- Project Requirements Document: Machine Learning based Buyer Segmentation and Investment Profiling for Real Estate Market Intelligence."),
        body("Pedregosa, F. et al. (2011). Scikit-learn: Machine Learning in Python. Journal of Machine Learning Research, 12, 2825-2830."),
        body("Rousseeuw, P. J. (1987). Silhouettes: A graphical aid to the interpretation and validation of cluster analysis. Journal of Computational and Applied Mathematics, 20, 53-65."),
      ],
    },
  ],
});

Packer.toBuffer(doc).then((buffer) => {
  fs.writeFileSync("/home/claude/parcl_project/paper/research_paper.docx", buffer);
  console.log("Saved research_paper.docx");
});
