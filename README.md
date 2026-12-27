# NYC Street Tree Census: Data Interoperability and Analysis

An environmental data analysis project exploring differences in street tree health and species richness across the five boroughs of New York City using Python, CSV, XML, and Matplotlib.

I originally completed this project in December 2025 for CS 214 / LIS 487 (Data Interoperability). I revisited it in December 2026 to make the project accessible through my portfolio and to verify the original results.

## Table of Contents

- [Technical and Analytical Skills Practiced](#technical-and-analytical-skills-practiced)
- [Introduction](#introduction)
- [Background on the Dataset](#background-on-the-dataset)
- [Research Questions](#research-questions)
- [Data Transformation and Analysis](#data-transformation-and-analysis)
- [A Look at the Analysis](#a-look-at-the-analysis)
- [Key Findings](#key-findings)
- [Repository Index](#repository-index)
- [How to Run](#how-to-run)
- [Sources](#sources)

## Technical and Analytical Skills Practiced

- **Large dataset processing and data cleaning:** Read and wrote CSV files using `DictReader` and `DictWriter` (UTF-8, headers, line endings). Filtered 683,788 records to 652,172; reduced 45 columns to nine, normalized whitespace, and handled missing values.
- **Data interoperability and hierarchical data modeling:** Converted cleaned CSV records to XML using `lxml.etree`. Designed nested elements and attributes, specified measurement units, and serialized the same records into both formats, including an XML declaration and formatted XML output.
- **Modular Python programming:** Used functions with parameters and return values, `main()` entry points, loops, conditionals, lists, list comprehensions, dictionaries, and sets.
- **Data type conversion and defensive programming:** Converted strings to integers and floating point values; used dictionary defaults, missing data checks, expected category checks, and division by zero guards in summary calculations.
- **Exploratory data analysis and descriptive statistics:** Aggregated categorical data with nested dictionaries, generated reusable summary tables, and calculated frequencies, relative frequencies, percentages, and percentage point differences.
- **Sorting, ranking, and species richness:** Used lambda functions and sorting to select the ten most common species, identified highest and lowest health percentages, and used sets to compare distinct nonblank species names against borough tree counts.
- **Data visualization:** Created grouped and single-series bar charts with Matplotlib, including custom bar positions, axes, tick labels, titles, legends, and layout; exported figures as PNG files.
- **File-based data pipelines and reproducibility:** Ran three interconnected Python scripts from the command line, reused intermediate CSVs, and checked record counts and console output. The 2026 revision verified original outputs, corrected tie handling, and documented dependencies and dataset checksums.
- **Programmatic reporting and scientific communication:** Generated a text report using file writing, formatted strings, and conditional logic. Discussed ecological and environmental justice implications and analytical limitations in the report, presentation, and visualizations.

**Tools and formats:** Python, `csv`, `lxml.etree`, Matplotlib, CSV, XML, PNG, plain text, and command-line execution. Git and dependency documentation were added for the portfolio revision.

## Introduction

I wanted to work with a dataset that would allow me to put the data interoperability skills I was learning to use in the context of environmental science. Specifically, I was interested in what the distribution and condition of street trees in NYC could tell me about differences in the urban environment across boroughs. Given my interest in environmental justice, I also wanted to get a better sense of what kinds of questions this data could help me ask about access to healthy green spaces. I chose this particular dataset because there was enough information to explore several different aspects of street tree health, and because working with a file of this size gave me a meaningful opportunity to practice data transformation.

## Background on the Dataset

I used the [2015 Street Tree Census - Tree Data](https://data.cityofnewyork.us/Environment/2015-Street-Tree-Census-Tree-Data/uvpi-gqnh) dataset from NYC Open Data. The census was conducted by NYC Parks, volunteers, and partner organizations between May 2015 and October 2016. It contains information about street trees under NYC Parks' jurisdiction, including their location, species, diameter, and observed health.

The source describes 666,134 planted street trees at the time of the census. The specific CSV I used had **683,788 records**, including 652,173 marked Alive, 13,961 Dead, and 17,654 Stump. Those are different measures, so I used the actual record count from my file when documenting the transformation. One living tree had a blank health rating, leaving **652,172 records** in my cleaned dataset.

| Variables retained | Description |
|---|---|
| `tree_id` | Tree record identifier |
| `borough` | NYC borough |
| `status`, `health` | Tree status and observed health classification (Good, Fair, Poor) |
| `spc_common`, `spc_latin` | Common and scientific species names |
| `tree_dbh` | Diameter at breast height in inches |
| `latitude`, `longitude` | Geographic coordinates |

The compressed cleaned dataset in this repository is the exact CSV I generated for the project, before this portfolio update. It is a historical snapshot rather than an inventory of NYC's current tree population.

## Research Questions

1. How does the distribution of Good, Fair, and Poor health ratings differ across the five boroughs?
2. Among the ten most commonly recorded street tree species, which have the highest and lowest shares of trees rated Good?
3. How does recorded species richness vary across boroughs?

## Data Transformation and Analysis

### Part 1: Cleaning and transforming the data

I started by filtering the original CSV to living trees with a nonblank health rating and keeping the nine fields listed above. Dead trees and stumps were excluded because I wanted to compare recorded health among living trees. I saved the result as `trees_clean.csv` for use in the later scripts. This meant that I could work with the fields relevant to my questions without reading the entire raw census file each time.

I then converted the cleaned data into XML using `lxml.etree`. Each tree became an individual element with its ID as an attribute. I grouped the common and scientific species names as attributes of the species element, and nested the coordinates inside a location element. I used the value `unknown` in the XML when a species name was missing; the corresponding CSV fields remain blank. A portion of the resulting structure is shown below.

```xml
<tree id="180683">
  <borough>Queens</borough>
  <status>Alive</status>
  <health>Fair</health>
  <species common="red maple" latin="Acer rubrum"/>
  <diameter unit="inches">3</diameter>
  <location>
    <latitude>40.72309177</latitude>
    <longitude>-73.84421522</longitude>
  </location>
</tree>
```

The full XML file is generated by [trees_part1.py](trees_part1.py). The [sample XML](data/trees_sample.xml) contains the first three records from the original output. I kept CSV as the working format for the later analyses, while XML demonstrates how the same set of records can be represented in a different format.

### Part 2: Summaries and visualization

[trees_part2.py](trees_part2.py) reads the cleaned CSV and tallies the health classifications in dictionaries. I calculated the percentage of trees within each health category relative to the number of records in the same borough or species. For the species chart, I selected the ten most common nonblank common names by number of trees, rather than choosing the ten species with the best ratings.

The script saves two summary CSVs and uses Matplotlib to create the figures below.

### Part 3: Comparative analysis

[trees_part3.py](trees_part3.py) reads the summary files and identifies the highest and lowest shares of Good health. It also reads the cleaned CSV to count unique nonblank common species names within each borough. This latter portion was especially interesting to me because it let me examine another aspect of the dataset beyond the health ratings in the charts.

## A Look at the Analysis

![Grouped bar chart of Good, Fair, and Poor health ratings for each borough](figures/borough_health_chart.png)

*Figure 1. Distribution of health ratings by borough, expressed as a percentage of living trees with recorded health in each borough.*

I chose percentages rather than raw counts for this chart because Queens has a substantially larger number of recorded street trees than Manhattan. This allowed me to compare the distribution of health ratings without having the bars primarily reflect the size of each borough's tree population.

![Bar chart comparing the percentage in Good health among the ten most common street tree species](figures/species_health_chart.png)

*Figure 2. Percentage of trees rated Good among the ten most frequently recorded species labels in the cleaned dataset.*

Norway maple stood out to me in the second chart. While most of these species had around 80% or more of their recorded trees rated Good, the proportion for Norway maple was about 62%.

## Key Findings

| Research question | Main result | Interpretation |
|---|---|---|
| Borough health | Bronx: 82.65% Good; Manhattan: 75.86% Good (6.79 percentage points apart) | Recorded health varies by borough even after accounting for different numbers of living trees. |
| Health among the ten most common species | Japanese zelkova: 86.42% Good; Norway maple: 62.15% Good (24.27 percentage points apart) | There is considerable variation among common species. This comparison raises questions about the conditions in which different species are planted. |
| Species richness | Bronx, Brooklyn, and Queens tie at 132 distinct common names; Staten Island has 131 and Manhattan has 128. | The absolute numbers of recorded species labels are fairly similar despite large differences in tree counts. |

The species richness results are particularly interesting when considered alongside the number of trees recorded in each borough:

| Borough | Living records with health ratings | Distinct nonblank common names |
|---|---:|---:|
| Bronx | 80,585 | 132 |
| Brooklyn | 169,744 | 132 |
| Manhattan | 62,427 | 128 |
| Queens | 237,974 | 132 |
| Staten Island | 101,442 | 131 |

I would be cautious about interpreting these results as direct measures of resilience or environmental equity. The health ratings are observations from a historical census, and the denominator excludes dead trees and stumps. I did not account for species age, planting history, or differences in environmental exposure. Species richness here measures the number of distinct recorded common names, not their relative abundance or the evenness of the species distribution. Five records in the cleaned dataset have missing common names and are excluded from the species name count.

If I were to revisit this project, I would be interested in looking at tree canopy coverage, maintenance records, and demographic information at a more granular geographic level. The fact that a borough has a high percentage of trees rated Good does not necessarily mean that its residents have better access to trees, and there is quite a bit I would want to explore before making claims about environmental justice.

## Repository Index

| File or directory | Description |
|---|---|
| [trees_part1.py](trees_part1.py) | Part 1: filters the original census CSV, selects the relevant columns, and creates a cleaned CSV and full XML document. |
| [trees_part2.py](trees_part2.py) | Part 2: creates the borough and species summary CSVs and generates both charts. |
| [trees_part3.py](trees_part3.py) | Part 3: compares health percentages and species richness, then writes the findings to a text file. |
| [data/trees_clean.csv.gz](data/trees_clean.csv.gz) | Compressed, exact copy of the original cleaned CSV (652,172 records). |
| [data/trees_sample.xml](data/trees_sample.xml) | First three records from the XML transformation, included as a readable example. |
| [results/borough_health_summary.csv](results/borough_health_summary.csv) | Health counts and percentages for each borough. |
| [results/species_health_summary.csv](results/species_health_summary.csv) | Health counts and percentages for the ten most common species labels. |
| [results/part3_findings.txt](results/part3_findings.txt) | Findings generated by the public version of Part 3. |
| [figures/borough_health_chart.png](figures/borough_health_chart.png) | Original borough health chart from the project. |
| [figures/species_health_chart.png](figures/species_health_chart.png) | Original common species health chart from the project. |
| [docs/final_report.pdf](docs/final_report.pdf) | Public version of the written report, covering the data, methods, and results. |
| [docs/presentation.pdf](docs/presentation.pdf) | Public adaptation of the original class presentation, with the original figures. |
| [requirements.txt](requirements.txt) | Python dependencies used to test the portfolio version. |
| [.gitignore](.gitignore) | Excludes the large raw CSV, generated uncompressed CSV and XML, and local development files. |

The report and presentation are public versions of my original class materials. I kept my name for attribution but removed my student ID, private submission links, and other private course details. I omitted the original academic reflection and included a note in the report explaining the omission. I also removed decorative presentation artwork whose source I could not verify. I have the full original versions available privately.

I made a few limited changes when preparing this repository in 2026. The scripts use the folder structure above, and Part 3 now reports all boroughs tied for the highest or lowest species richness. The original code reported Queens alone because it retained only the first borough encountered at the maximum count. I verified the original numerical results and clarified some interpretations in the report, presentation, and findings file. The original cleaning, aggregation, and plotting methods remain unchanged.

## How to Run

### 1. Set up the environment

Clone or download this repository, then open a terminal in its root directory. The public version was tested with Python 3.12 and the package versions in [requirements.txt](requirements.txt). I did not record the exact versions from my original environment, so small differences in the appearance of regenerated charts are possible.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, use `.\.venv\Scripts\Activate.ps1` instead of the `source` command. Use `python3` in place of `python` if necessary on your system.

### 2. Option A: Reproduce the charting and analysis using the included snapshot

The compressed CSV allows the original dataset used for Parts 2 and 3 to be recovered without downloading the much larger raw census file.

```bash
python -c "import gzip, shutil; shutil.copyfileobj(gzip.open('data/trees_clean.csv.gz', 'rb'), open('data/trees_clean.csv', 'wb'))"
python trees_part2.py
python trees_part3.py
```

The scripts will regenerate the summary CSVs, figures, and findings in their respective directories. If running in a headless environment, set the Matplotlib backend to `Agg` (for example, `MPLBACKEND=Agg python trees_part2.py` on macOS/Linux).

### 3. Option B: Run the entire workflow, including the CSV to XML transformation

Download the full CSV using the Export option on the [official dataset page](https://data.cityofnewyork.us/Environment/2015-Street-Tree-Census-Tree-Data/uvpi-gqnh). Save it in the `data/` directory as `2015_Street_Tree_Census_-_Tree_Data.csv`. Alternatively, the direct [CSV export](https://data.cityofnewyork.us/api/views/uvpi-gqnh/rows.csv?accessType=DOWNLOAD) is available from the NYC Open Data portal.

From the repository root, run:

```bash
python trees_part1.py
python trees_part2.py
python trees_part3.py
```

Part 1 generates `data/trees_clean.csv` and `data/trees.xml`, which are intentionally excluded from Git. The original full raw CSV and full XML output are about 210 and 207 MiB, respectively. The scripts load large intermediate structures into memory, so allow sufficient RAM and at least 500 MiB of disk space beyond the repository itself. GitHub's normal per-file limit is 100 MiB; the raw and full XML files are reproducible locally rather than stored here.

The NYC Open Data export can change over time. To check whether it matches the original project CSV byte for byte, compare its SHA-256 hash with:

```text
3df86e147c828dfc150677aa67a70ba6f954dcf835ca30b5e031f3ce48866ce2
```

The exact decompressed cleaned snapshot has SHA-256:

```text
5995331af9d7a35d5e5614cf7dd532be6f42c44f895982cf598d804ba7301ed1
```

If the full download differs, Option A remains available to reproduce the saved analysis. Running Part 1 on a new export will overwrite the local uncompressed cleaned CSV, not the compressed snapshot.

### Expected results

On my original CSV, Part 1 read 683,788 records and retained 652,172 living tree records with health information. Part 2 generated five borough summary rows and ten species summary rows. Part 3 identified the 6.79 percentage point borough health gap and the three-way tie in recorded species richness. The summary CSVs and figures are included so that the analysis can also be reviewed without running the code.

## Sources

- NYC Parks and Recreation. *[2015 Street Tree Census - Tree Data](https://data.cityofnewyork.us/Environment/2015-Street-Tree-Census-Tree-Data/uvpi-gqnh).* NYC Open Data. Census collection period: 2015–2016. The original CSV was used in December 2025. The included compressed snapshot is my filtered nine-column derivative of that CSV.
- [NYC Open Data Terms of Use](https://data.cityofnewyork.us/stories/s/Terms-of-Use/k9k7-3cje) and [NYC Open Data Technical Standards Manual](https://cityofnewyork.github.io/opendatatsm/publicpolicies.html).
- [Python csv documentation](https://docs.python.org/3/library/csv.html), [lxml documentation](https://lxml.de/tutorial.html), [Matplotlib documentation](https://matplotlib.org/stable/).

The city dataset is attributed to NYC Parks and NYC Open Data. The included data is subject to the source terms. The original course scripts cite earlier class exercises and documentation in their comments.
