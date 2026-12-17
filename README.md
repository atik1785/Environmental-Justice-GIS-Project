# Environmental Justice Assessment: Harris County, Texas

**Author:** Md. Akhiruzzaman Bin Altab  
**Email:** atik1785@iastate.edu  
**Course:** URP 5560 – GIS Programming and Automation  
**Completion date:** December 13, 2026

## Project overview

This project develops an automated GIS screening workflow to identify census tracts where socioeconomic vulnerability overlaps with proximity to industrial facilities in Harris County, Texas. The Python toolbox integrates 2024 American Community Survey (ACS) estimates, TIGER/Line census tract boundaries, and EPA Toxics Release Inventory (TRI) facility records. It produces tract-level indices, environmental justice priority classifications, statistical tables, and optional charts.

## Software requirements

- ArcGIS Pro 3.6.0 with a valid license and its bundled Python/ArcPy environment.
- Python standard-library modules: `os`, `csv`, `logging`, `datetime`, `math`, `uuid`, `statistics`, `tempfile`, and `struct`.
- No additional third-party Python packages are imported by the toolbox. Use a writable local project directory.

## Input data and sources

| Dataset | Purpose | Source |
| --- | --- | --- |
| ACS 2024 five-year estimates, B17001 | Poverty | [U.S. Census Bureau](https://data.census.gov/table/ACSDT5Y2024.B17001) |
| ACS 2024 five-year estimates, B15003 | Educational attainment | [U.S. Census Bureau](https://data.census.gov/table/ACSDT5Y2024.B15003) |
| ACS 2024 five-year estimates, C16002 | Limited English-speaking households | [U.S. Census Bureau](https://data.census.gov/table/ACSDT5Y2024.C16002) |
| ACS 2024 five-year estimates, B25070 | Rent burden | [U.S. Census Bureau](https://data.census.gov/table/ACSDT5Y2024.B25070) |
| 2024 Texas TRI basic data (`2024_tx.csv`) | Industrial facility coordinates and identifiers | [EPA TRI Basic Data Files](https://www.epa.gov/toxics-release-inventory-tri-program/tri-basic-data-files-calendar-years-1987-present) |
| 2024 Texas TIGER/Line census tracts | Spatial boundaries | [U.S. Census Bureau TIGER/Line files](https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html) |

The ACS CSV files and Texas TRI CSV are included in the repository. ACS column metadata, table notes, and supporting reference documentation are also provided. The large TIGER/Line dataset is distributed separately through CyBox.

## Repository structure

| Folder | Contents |
| --- | --- |
| `01_Raw_Data/` | Original ACS, TRI and TIGER input data (TIGER requires separate download) |
| `02_Data_Documentation/` | Supporting data documentation and GEOID reference table |
| `03_Processed_Data/` | File geodatabase containing analytical results |
| `04_Python_Scripts/` | `Environmental_Justice.pyt`, the main Python toolbox |
| `05_ArcGIS_Project/` | ArcGIS Pro project and supporting files |
| `06_Outputs/` | Automated tables, charts, execution logs and supporting maps |
| `06_Poster_Maps/` | Four manually prepared maps used in the poster |
| `07_Poster/` | Final project poster PDF |
| `08_AI_Prompts/` | Reserved for supplementary AI development records; representative prompts are documented below |

## Setup and data download

1. Download the repository as a ZIP file or clone it, and extract it to a writable local folder. Keep the existing folder names and structure.
2. Download [TIGER_2024_Texas_Census_Tracts.zip from CyBox](https://iastate.box.com/s/odgql38f1gs2qi65hioctc88kg00pthv).
3. Extract the TIGER archive into `01_Raw_Data/TIGER_2024/`. The archive already contains the `tl_2024_48_tract` subfolder; do not create a second nested folder with the same name.
4. Confirm that the following files exist alongside one another:

```text
01_Raw_Data/TIGER_2024/tl_2024_48_tract/
    tl_2024_48_tract.shp
    tl_2024_48_tract.shx
    tl_2024_48_tract.dbf
    tl_2024_48_tract.prj
    tl_2024_48_tract.cpg
```

Keep all companion files from the archive. The toolbox expects the original filenames and does not download the input datasets automatically. Do not modify the raw input files.

## Running the toolbox

1. Open ArcGIS Pro and create or open a project. The included `.aprx` is optional for running the analytical toolbox; its map layer paths may need repair after relocation.
2. In the Catalog pane, right-click **Folders**, select **Add Folder Connection**, and select the extracted project root directory.
3. Expand `04_Python_Scripts` and `Environmental_Justice.pyt`.
4. Open **Environmental Justice Screening** under the **Environmental Justice Assessment** toolbox.
5. Set the parameters below and click **Run**.
6. Review the geoprocessing messages and execution log. Results are written to the project folders, not to an independently selected output directory.

| Parameter | Required | Description |
| --- | --- | --- |
| Project Root Folder (`DEFolder`) | Yes | The folder directly containing `01_Raw_Data`, `02_Data_Documentation`, `03_Processed_Data`, `04_Python_Scripts`, `05_ArcGIS_Project` and `06_Outputs`. Defaults to the parent of the Python scripts folder. |
| Export Charts (`GPBoolean`) | No | Check to export five charts; default is False. The analytical workflow and CSV reporting run regardless of this setting. |

Only one tool needs to be run. All analytical stages execute sequentially within that tool. No separate script run order or `.atbx` file is required.

### Re-running or testing from scratch

The supplied package includes previously generated results. The toolbox checks existing datasets and may verify and reuse them instead of overwriting them. To test a fresh run, make a separate copy of the project, close any ArcGIS sessions using that copy's geodatabase, and remove the generated `03_Processed_Data/Environmental_Justice_2024.gdb` from the test copy only. Clear existing automated reports and charts in the test copy if desired, retaining the `06_Outputs/Tables`, `06_Outputs/Charts` and other required directories. Restore the TIGER input if necessary and run the toolbox with Export Charts enabled. Do not delete the original raw datasets or the original project. If an input is reported missing, check the root folder, nested directory structure and filenames.

## Analytical workflow

1. **Input validation and spatial preparation:** Validate inputs, extract Harris County census tracts and prepare spatial datasets in NAD83 / UTM zone 15N (EPSG:26915).
2. **Socioeconomic indicators:** Match ACS records by GEOID and calculate the following percentages:

   | Indicator | Definition |
   | --- | --- |
   | Poverty | Population below the poverty threshold divided by the population for whom poverty status is determined |
   | Low educational attainment | Population aged 25 and older without a high school diploma or equivalent divided by the population aged 25 and older |
   | Limited English-speaking households | Limited English-speaking households divided by all households |
   | Rent burden | Households paying at least 30% of income in gross rent divided by households for which the ratio is computed |

3. **Socioeconomic Vulnerability Index (SVI):** Normalize the four indicators using percentile ranks (0–100), averaging ranks for ties. Calculate an equal-weight mean (25% each) using complete cases, classify the results into five quantile-based levels, and compare with a min–max normalization sensitivity analysis.
4. **Industrial facility processing:** Validate coordinates, deduplicate TRI reporting records by facility identifier, and prepare projected facility points. Texas-wide facilities are retained for proximity calculations to capture nearby facilities outside Harris County.
5. **Industrial Proximity Index (IPI):** Use inside representative points for census tracts to calculate nearest-facility distance and counts within 1, 3 and 5 km. Sum inverse-distance weights for facilities within 5 km, with a minimum distance of 0.1 km in the weighting formula. Normalize the resulting scores to percentile ranks (0–1) and classify into five levels.
6. **Combined environmental justice screening:** Group SVI and IPI classes into low (classes 1–2), moderate (class 3) and high (classes 4–5) levels for bivariate classification. Broad priority tracts have both indices in classes 4–5; highest priority tracts have both in class 5. A supplementary combined score multiplies the normalized SVI by the normalized IPI. Spearman correlation summarizes the association between indices.
7. **Reporting and quality assurance:** Validate record counts, GEOID coverage, calculations, spatial relationships and output integrity. Export CSV reports and, optionally, charts.

## Outputs and reference results

The main spatial output is `03_Processed_Data/Environmental_Justice_2024.gdb/Harris_EJ_Final_2024`. The geodatabase also contains intermediate feature classes and analytical tables, including `Tract_EJ_Table`.

- **Tables:** `06_Outputs/Tables/` contains eight CSV reports covering data QA, indicator summaries, vulnerability, proximity, bivariate results, priority classifications, sensitivity analysis and missing data.
- **Charts:** `06_Outputs/Charts/` contains five optional automated PNG charts covering indicator distributions, SVI/IPI, bivariate screening, priority and sensitivity.
- **Logs:** `06_Outputs/Logs/` records execution messages, validation results and errors.
- **Poster and maps:** The four final poster maps in `06_Poster_Maps/` were created manually by the author in ArcGIS Pro, not exported by the Python toolbox. The final poster is in `07_Poster/`.

The included historical reports record 1,115 census tracts, of which 1,106 have complete analytical data and nine have insufficient data. Among the valid tracts, 245 were identified as broad priority (including 68 highest priority tracts). These are reference results from the supplied data and previous execution, not evidence of a new independent run of the submission copy.

## AI Usage and Development

I used ChatGPT in this project to discuss methodological approaches, develop and refine Python code, and troubleshoot execution errors. The following are three representative examples of reconstructed prompts and their implementation.

### Example 1: Data Cleaning

**Prompt:** How can I clean ACS census tract CSV files, select the required estimate fields, standardize GEOIDs, and handle missing or invalid values using Python?

**AI Response:** Suggested separating estimate and margin-of-error fields, standardizing GEOIDs, and validating numerical values.

**Implementation:** I adapted the suggested approach to the four ACS datasets and incorporated dataset-specific indicator calculations, missing-value handling, and data validation checks.

### Example 2: Methodological Refinement

**Prompt:** What normalization and aggregation methods can I use to develop a composite socioeconomic vulnerability index from four indicators?

**AI Response:** Suggested several normalization and aggregation approaches, including percentile ranking and equal weighting.

**Implementation:** I selected percentile-rank normalization and assigned equal weights to the four indicators. The approach was further refined to handle tied values and incomplete observations.

### Example 3: Debugging and Troubleshooting

**Prompt:** My Python Toolbox reports “Missing required datasets: Poverty,” although the dataset exists in the project folder. How can I resolve this error without using hardcoded file paths?

**AI Response:** Suggested checking directory structures, filenames, and relative path configurations.

**Implementation:** I refined the input path configuration and incorporated dataset validation checks, descriptive error messages, and execution logging to improve reliability and portability.

ChatGPT also assisted with final coding-practice review, documentation and repository preparation. The examples above are reconstructed summaries rather than verbatim transcripts.

## Limitations

- The original workflow was run in ArcGIS Pro, but the revised submission toolbox has only been syntax-checked and has not been independently rerun from a clean directory. CyBox download access was confirmed by the author; source links have not been independently live-tested.

- Industrial proximity is a screening proxy, not a measurement of pollutant exposure, toxicity, emissions or health risk. Facility locations receive distance-based weights, not chemical-specific hazard weights.
- Tract representative points are not population-weighted and do not capture within-tract variation.
- ACS sampling uncertainty is not propagated into the composite index. Incomplete observations are excluded from the SVI reference population and combined analysis.
- The TRI source datum was unconfirmed in the supplied records; WGS84 is used as a documented working assumption.
- The index weights, distance thresholds and relative classification rules are methodological choices rather than regulatory standards. The results are specific to the supplied study area and data vintage.
- The toolbox is configured for the supplied 2024 datasets and expected record counts; applying it to another county or year requires code and validation updates.
