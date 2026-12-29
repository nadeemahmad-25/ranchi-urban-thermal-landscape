# Ranchi Urban Thermal Landscape (2013–2025)

**Seasonal Dynamics of the Urban Thermal Landscape and Surface Urban Heat Island in Ranchi, India (2013–2025)**

A reproducible geospatial research project by **Nadeem Ahmad, PhD** | Google Earth Engine · Python · Google Colab · Landsat 8/9

This project distinguishes absolute land surface temperature (LST) from the urban–rural thermal contrast and examines seasonal reversals and period-dependent thermal change in Ranchi, a plateau city in eastern India.

## Research objectives

1. **Seasonal thermal landscape:** Characterize April–May (pre-monsoon) and October–November (post-monsoon) clear-sky daytime LST.
2. **Relative thermal behaviour:** Assess seasonal variability and reversals of the surface urban heat island (SUHI), including sensitivity to rural-reference choice and observation coverage.
3. **Thermal change and surface characteristics:** Quantify matched early-to-recent thermal change and explore associations with vegetation and moisture-related spectral characteristics.

## Key findings

### 1. Seasonal thermal landscape

- Of 244 candidate acquisition dates, **75 qualified** (40 pre-monsoon and 35 post-monsoon), including 20 of the 52 candidates from 2013–2016.
- The record supports **22 seasonal composites and 10 paired years**, with four explicitly labelled single-date snapshots rather than seasonal estimates.

![Annual thermal landscape, 2024](figures/annual_LST/Ranchi_LST_2024.png)

The 2024 example illustrates the seasonal contrast in absolute surface temperature across the municipality. Seasonal differences are calculated on cells supported in both seasons. [Explore the LST maps for Ranchi (2013–2025)](figures/annual_LST) 

### 2. Seasonal reversal of the surface urban heat island

SUHI intensity is calculated as the same-date mean LST of fixed urban built-up cells minus the mean LST of terrestrial rural-reference cells. Seasonal SUHI is the median of the qualifying date-level contrasts. The mixed rural zone is the primary reference, with additional comparisons against cropland and tree-cover references.

- **Negative pre-monsoon SUHI in 10 of 12 supported seasons** and **positive post-monsoon SUHI in 9 of 10 supported seasons** relative to the mixed rural reference.
- The dominant seasonal pattern persists under stricter 70% and 80% reference-coverage thresholds and a Landsat-8-only sensitivity test, although the supported seasons change.
- In 2024, the mixed-rural SUHI shifts from −1.05°C pre-monsoon to +1.81°C post-monsoon. A negative SUHI does not imply low absolute surface temperatures or the absence of local heat hotspots.

![Annual LST and SUHI series, 2013–2025](figures/04_Annual_LST_and_SUHI.png)

### 3. Matched-period thermal change and spectral associations

| Period comparison | Season | Median LST change | Common municipal grid coverage |
|---|---|---:|---:|
| 2017–2019 to 2023–2025 | Pre-monsoon | +1.71°C | 96.01% |
| 2017–2019 to 2023–2025 | Post-monsoon | +0.75°C | 74.19% |
| 2013–2015 to 2023–2025 | Pre-monsoon | −0.30°C | 89.24% |

The six-year and ten-year midpoint comparisons have different baselines and common spatial support. Their contrasting results illustrate why a period contrast should not be interpreted as a long-term warming or cooling trend. A post-monsoon decadal estimate is not supported because 2013 and 2015 have only single-date snapshots.

![Pre-monsoon decadal change](figures/06_PreMonsoon_Decadal_Change.png)

Same-date rural-minus-urban spectral contrasts were positively associated with urban-minus-rural LST. The descriptive Spearman correlations were:

| Spectral index contrast | Pre-monsoon (40 dates) | Post-monsoon (35 dates) |
|---|---:|---:|
| NDVI (greenness) | +0.52 | +0.98 |
| NDMI (moisture-related) | +0.53 | +0.97 |

![Seasonal associations of SUHI with NDVI and NDMI contrasts](figures/07_NDVI_NDMI_SUHI_Associations.png)

These associations suggest that differences in vegetation and moisture-related surface characteristics are relevant to seasonal SUHI behaviour, but do not establish causality. NDMI is a spectral proxy, not a direct measurement of soil moisture or evapotranspiration.

## Repository contents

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
| [Early/recent contrast](figures/05_Early_Recent_Thermal_Change.png) | 2017–2019 vs 2023–2025 |
| [Decadal contrast](figures/06_PreMonsoon_Decadal_Change.png) | 2013–2015 vs 2023–2025 |
| [Spectral associations](figures/07_NDVI_NDMI_SUHI_Associations.png) | Descriptive, same-date relationships |
| [Tables](tables/) | Candidate dates, coverage, results and sensitivity |

## Reproducibility and validation

### Reproduce the analysis

Use the full private reproducibility bundle, keeping the repository folder next to `local-inputs/`. The original input datasets have been verified; no Google Earth Engine (GEE) rerun is required when reproducing the analysis with these inputs.

Open the notebook in Google Colab or run the following commands from the repository folder:

```bash
pip install -r requirements.txt
python code/urban_thermal_landscape.py --input ../local-inputs --output ../reproduced-results
```

The analysis module enforces the frozen acquisition inventory, spatial grid and data coverage requirements. The public repository includes code, documentation, figures and summary tables; access to the private input bundle is required for the workflow above.

### Reproducibility validation

The consolidated GEE and Python workflows were execution-validated in December 2026 through two stages:

- **Stage A — Analytical reproducibility:** Reproduction in Google Colab using the original verified input datasets.
- **Stage B — End-to-end reproducibility:** Independent regeneration of GEE inputs followed by execution of the unchanged Python analysis module in Google Colab.

Comparison of Stages A and B confirmed:

- Numerical equivalence of all nine result tables within floating-point tolerance.
- Byte-for-byte identity of all six derived GeoTIFF rasters.
- Exact agreement of analysis metadata.
- Successful reproduction of all 31 research figures.

The private input datasets remain subject to their respective access and redistribution conditions.

## Data and limitations

The analysis uses USGS Landsat 8/9 Collection 2 Tier 1 Level 2, ESA WorldCover 2021 v200, NASA/USGS SRTM and Ranchi Municipal Corporation ward boundaries (53 wards). All data are aligned to a 100 m analytical grid in EPSG:32645 (UTM zone 45N); map graticules display WGS84 geographic coordinates. Absolute LST covers valid municipal surfaces, including water, while SUHI uses fixed 2021 terrestrial masks and screened urban and rural reference zones.

### Satellite data sources

- **USGS Landsat 8/9 Collection 2 Tier 1 Level 2:** Public-domain satellite imagery provided by the U.S. Geological Survey. [Dataset citation](https://doi.org/10.5066/P9OGBGM6).
- **ESA WorldCover 2021 v200:** Distributed under the [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/). The dataset was processed to derive fixed terrestrial land-cover masks on the analytical grid. [Dataset citation](https://doi.org/10.5281/zenodo.7254221).

  © ESA WorldCover project 2021 / Contains modified Copernicus Sentinel data (2021) processed by ESA WorldCover consortium.
- **NASA/USGS SRTM:** Digital elevation data provided by NASA, USGS and JPL-Caltech, used for terrain-based reference-zone delineation. [Dataset documentation](https://developers.google.com/earth-engine/datasets/catalog/USGS_SRTMGL1_003).

### Administrative boundary sources

- **Ranchi Municipal Corporation ward boundaries (53 wards):** Locally supplied boundaries cross-validated against the openly available [Bharatlas Swachh Bharat Mission ward dataset](https://bharatlas.com/view/sbm_wards?bbox=85.253,23.243,85.404,23.428), distributed under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/).
- **Ranchi district boundaries:** Obtained from [India-WRIS](https://indiawris.gov.in/wris/#/geoSpatialData) during preliminary study-area assessment.

### Scientific limitations

- The results describe sampled clear-sky daytime surface temperatures, not air-temperature UHI, human heat exposure or complete seasonal climatologies. Observation timing and available coverage vary across years.
- Single-date snapshots are not seasonal estimates. Period comparisons use matched spatial support and do not establish climatic trends or attribution.
- Fixed 2021 land-cover masks support consistent comparisons but do not reconstruct historical land-cover change. The results are sensitive to the choice of rural reference.
- NDVI and NDMI associations are descriptive; they do not establish the causes of urban–rural thermal contrasts.

### Scientific context

Seasonal variation in surface urban heat islands in India has been documented in previous research:

- [Shastri et al. (2017)](https://www.nature.com/articles/srep40178). Scientific Reports, 7, 40178. DOI: 10.1038/srep40178.
- [Kumar et al. (2017)](https://www.nature.com/articles/s41598-017-14213-2). Scientific Reports, 7, 14054. DOI: 10.1038/s41598-017-14213-2.

This project provides a Ranchi-specific, coverage-aware assessment of seasonal surface thermal conditions, rural-reference sensitivity and matched-period thermal change.

### Related projects

- [Ranchi Urban Heat Hotspots (2013–2025)](https://github.com/nadeemahmad-25/ranchi-urban-heat-heatspots) — A complementary geospatial study examining the spatial distribution, temporal persistence, ward-level patterns and surface characteristics of intra-urban pre-monsoon heat hotspots.

## License

The original source code in this repository is licensed under the [MIT License](LICENSE).

Research figures, analytical results, documentation and third-party datasets are not covered by this software license unless explicitly stated otherwise.

Third-party data remain subject to their respective licensing and redistribution conditions.
