# Ranchi Urban Thermal Landscape (2013–2025)

**Seasonal Dynamics of the Urban Thermal Landscape and Surface Urban Heat Island in Ranchi, India (2013–2025)**

A reproducible geospatial study by **Nadeem Ahmad, PhD** | Google Earth Engine · Python · Landsat 8/9



This project distinguishes absolute surface temperature from the urban–rural thermal contrast and examines seasonal reversals and period-dependent thermal change in a plateau city in eastern India.

![Annual thermal landscape, 2024](figures/annual_LST/Ranchi_LST_2024.png)

## Research objectives

1. Characterize April–May and October–November clear-sky daytime land surface temperature (LST).
2. Assess seasonal variability and reversals of surface urban heat island (SUHI), including rural-reference sensitivity.
3. Quantify matched early-to-recent thermal change and explore associations with vegetation and moisture-related spectral characteristics.

## Findings

- 244 candidate acquisition dates; **75 qualified** (40 pre-monsoon, 35 post-monsoon). The 2013–2016 extension contributes 20 of 52 candidate dates.
- **22 supported seasonal composites**, 10 paired years, four explicitly labelled single-date snapshots.
- Negative pre-monsoon SUHI in **10 of 12** supported seasons and positive post-monsoon SUHI in **9 of 10**. The dominant pattern persists under 70% and 80% reference coverage and a Landsat-8-only sensitivity test.
- Matched 2017–2019 to 2023–2025 median LST change: +1.71°C pre and +0.75°C post. True ten-year midpoint contrast (2013–2015 to 2023–2025): **−0.30°C pre**, on 89.24% common support. Post-monsoon decadal change is not supported.

![Pre-monsoon decadal change](figures/06_PreMonsoon_Decadal_Change.png)

These are sampled daytime surface contrasts, not climatic trends, air-temperature UHI, human heat exposure or causal attribution.

## Portfolio contents

| Component | Contents |
|---|---|
| [Methods and interpretation](docs/METHODS_AND_INTERPRETATION.md) | Scientific reasoning, annual results, limitations |
| [GEE workflow](docs/GEE_WORKFLOW.md) | Audit, exact grid, production export |
| [GEE step 1](gee/01_coverage_audit.txt) | Copyable audit and static context export |
| [GEE step 2](gee/02_export_verified_lst.txt) | Copyable frozen 75-product manifest and LST export |
| [Colab notebook](notebooks/Ranchi_UTL_2013_2025.ipynb) | Reproducible analysis and inspection |
| [Python source](code/urban_thermal_landscape.py) | Processing, QA, analysis and cartography |
| [Study area](figures/01_Study_Area_and_Land_Cover.png) | Wards and fixed reference zones |
| [Annual LST maps](figures/annual_LST/) | 13 map sheets |
| [Annual rural-relative temperature maps](figures/annual_SUHI/) | 13 map sheets |
| [Annual series](figures/04_Annual_LST_and_SUHI.png) | Seasonal estimates and snapshots |
| [Early/recent contrast](figures/05_Early_Recent_Thermal_Change.png) | 2017–19 vs 2023–25 |
| [Decadal contrast](figures/06_PreMonsoon_Decadal_Change.png) | 2013–15 vs 2023–25 |
| [Spectral associations](figures/07_NDVI_NDMI_SUHI_Associations.png) | Descriptive, same-date relationships |
| [Tables](tables/) | Candidate dates, coverage, results and sensitivity |

## Reproduce

Use the full private reproducibility bundle, keeping the
repository folder next to `local-inputs/`.

The original input datasets have been verified; no Google
Earth Engine (GEE) rerun is required to reproduce the
existing analysis.

Open the notebook in Google Colab or run the following
commands from the repository folder:

    pip install -r requirements.txt
    python code/urban_thermal_landscape.py --input ../local-inputs --output ../reproduced-results

The analysis module enforces the frozen acquisition inventory,
spatial grid and data coverage requirements.

### Reproducibility validation

The consolidated GEE and Python workflows were
execution-validated in December 2026 through two stages:

- **Stage A — Analytical reproducibility:** Reproduction
  in Google Colab using the original verified input datasets.
- **Stage B — End-to-end reproducibility:** Independent
  regeneration of GEE inputs followed by execution of the
  unchanged Python analysis module in Google Colab.

Validation confirmed:

- Numerical equivalence of all nine result tables.
- Byte-for-byte identity of all six derived GeoTIFF rasters
  between Stages A and B.
- Exact agreement of analysis metadata.
- Successful reproduction of all 31 research figures,
  with negligible rendering differences.

The private input datasets remain subject to their
respective access and redistribution conditions.

## Data and limitations

USGS Landsat 8/9 Collection 2 Tier 1 Level 2; ESA WorldCover 2021 v200; NASA/USGS SRTM; locally supplied Ranchi Municipal Corporation ward boundaries (53). EPSG:32645, 100 m analytical grid, WGS84 geographic graticules on map figures. Full valid municipal surface for LST; fixed 2021 terrestrial masks for SUHI. 

#### Satellite data sources:

- **USGS Landsat 8/9 Collection 2 Tier 1 Level 2:** Public-domain satellite imagery provided by the U.S. Geological Survey. [Dataset citation](https://doi.org/10.5066/P9OGBGM6).
- **ESA WorldCover 2021 v200:** Distributed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/). The dataset was processed to derive fixed terrestrial land-cover masks on the analytical grid. [Dataset citation](https://doi.org/10.5281/zenodo.7254221).
- **NASA/USGS SRTM:** Digital elevation data provided by NASA, USGS and JPL-Caltech, used for terrain-based reference-zone delineation. [Dataset documentation](https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003).

#### Administrative boundary sources:

- Ranchi Municipal Corporation ward boundaries (53 wards):
  originally obtained from the publicly accessible
  [Google My Maps KML dataset](https://www.google.com/maps/d/viewer?mid=1KnAh4ERpaUKLuhi-KFGspipRtwGpTJBW).

- Equivalent ward boundaries were cross-checked against the
  [Bharatlas Swachh Bharat Mission ward dataset](https://bharatlas.com/view/sbm_wards?bbox=85.253,23.243,85.404,23.428),
  which is distributed under CC0 1.0.

- Ranchi district boundaries were obtained from
  [India-WRIS](https://indiawris.gov.in/wris/#/geoSpatialData)
  during preliminary study-area assessment.

The original KML dataset is retained in the private reproducibility bundle. The openly licensed Bharatlas dataset provides an alternative source for accessing the corresponding ward boundaries.

#### Scientific context:

- [Shastri et al. (2017)](https://www.nature.com/articles/srep40178).
  Scientific Reports, 7, 40178. DOI: 10.1038/srep40178.

- [Kumar et al. (2017)](https://www.nature.com/articles/s41598-017-14213-2).
  Scientific Reports, 7, 14054. DOI: 10.1038/s41598-017-14213-2.

This project is a reproducible research portfolio demonstration, not a published manuscript or a claim of unprecedented novelty.

## License

The original source code in this repository is licensed
under the MIT License.

Research figures, analytical results, documentation,
and third-party datasets are not covered by this
software license unless explicitly stated otherwise.

Third-party data remain subject to their respective
licensing and redistribution conditions.
