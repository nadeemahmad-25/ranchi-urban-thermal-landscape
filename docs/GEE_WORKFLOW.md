# GEE workflow: frozen Project 1 inputs

## Use existing data first

The full private archive contains all verified inputs. Do not rerun GEE just to reproduce this portfolio. These consolidated scripts document the complete workflow; they were syntax checked but not live-run in the owner's Earth Engine account as a new combined workflow. Exact agreement checks are the acceptance gate.

## Preparation
1. Open https://code.earthengine.google.com/ with an Earth Engine-enabled project.
2. Replace the placeholder projects/YOUR_PROJECT/assets/RMC_Ward_Map with your authorized ward asset in both files. Ward field: name.
3. Save Step 1 and Step 2 as **separate Code Editor scripts**, copying the entire respective text file. Do not append one under the other.
4. The dissolved city's 10 km buffer defines the study area; the candidate rural ring excludes the city plus its first 2 km buffer. The whole ring is not necessarily rural.

## Step 1: coverage audit
Open [01_coverage_audit.txt](../gee/01_coverage_audit.txt). Run one batch at a time, changing START and END. EXPORT_STATIC=true only for the first batch, false thereafter. Run the audit CSV task; when true, also run the reference-zone TIFF and vector GeoJSON tasks once.

| START | END | Candidate dates | Qualified dates |
|---:|---:|---:|---:|
| 2013 | 2016 | 52 | 20 |
| 2017 | 2019 | 45 | 16 |
| 2020 | 2022 | 60 | 17 |
| 2023 | 2025 | 87 | 22 |
| Total | | 244 | 75 |

Expected console: 53 wards; urban-built median elevation 644.7224 m; full municipal cell count 17,483. Original weighted zone sums approximately municipal 17,256; urban 5,518; cropland 20,031.635; tree cover 4,655.255; mixed rural 38,758.573. Fractional sums reflect the weighted geometry reduction, not literal integer pixel counts.

**Final gate before production:**

- Compare exact dates/product IDs, coverage and pass flags with [candidate dates](../tables/all_candidate_dates.csv) and [qualified manifest](../tables/qualified_date_statistics.csv).
- Compare full-surface annual repeat support and paired support (fractions × 100) against [annual coverage](../tables/annual_coverage_audit.csv). Use the full municipal denominator, not the terrestrial mask.
- At least 60% valid terrestrial coverage in each of four reference zones; at least two dates per seasonal estimate and at least two valid observations for each mapped seasonal cell.
- If the inventory differs, stop and investigate. Do not lower thresholds or replace scenes arbitrarily.

## Step 2: production

Open [02_export_verified_lst.txt](../gee/02_export_verified_lst.txt). This contains the exact verified 75 Landsat product IDs, one per qualified date, for Landsat 8/9. It checks retrieval before creating tasks.

Expected: 75 expected, 75 retrieved, missing IDs empty.

| Output | Dates | Total bands |
|---|---:|---:|
| Ranchi_UTL_2013_2016.tif | 20 | 23 |
| Ranchi_UTL_2017_2019.tif | 16 | 19 |
| Ranchi_UTL_2020_2022.tif | 17 | 20 |
| Ranchi_UTL_2023_2025.tif | 22 | 25 |

Run four tasks only when rebuilding. Grid: EPSG:32645, 100 m, extent [311400,2561500,346900,2601800], 403 rows × 355 columns, float32, NoData −9999. Three context bands (study_mask, municipal_mask, worldcover_2021); date bands LST_YYYYMMDD in °C, with valid water retained.

## Step 3: Colab/Python
Place outputs in local-inputs/ next to the repository. Original 2017–2025 date statistics CSVs Ranchi_P1_Production_YYYY_YYYY.csv and fresh audit CSVs Ranchi_UTL_Coverage_Audit_YYYY_YYYY.csv are both supported. The notebook enforces identical context masks and exact date inventory, validates municipal support where the audit records it, and generates maps, tables and GeoTIFFs. The earlier 2017–2025 archived statistics lack full-surface audit percentages; these are calculated from their aligned rasters, whereas 2013–2016 percentages have independent GEE audit verification.

The static exports should be named Ranchi_P1_Reference_Zones.tif (11 named bands) and Ranchi_P1_Map_Boundaries.geojson. Keep raw geometry private until redistribution permission is verified.
