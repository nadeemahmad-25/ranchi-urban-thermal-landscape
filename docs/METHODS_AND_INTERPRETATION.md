# Scientific methods, decisions and interpretation

## 1. What, how and why

Absolute LST describes where surfaces are hot or cool; conventional built-up SUHI quantifies a simultaneous urban–rural temperature contrast; matched-period changes describe differences between sampled periods. These three objectives are related but distinct. Persistent hotspots and cooling interventions are separate follow-up projects.

| Decision | What/how | Why |
|---|---|---|
| Study area | 53 dissolved municipal wards, 175.32 km² geometry; 17,483 raster cells, 174.83 km² | Administrative reporting domain; boundary rasterization accounts for area difference. |
| Rural context | 10 km municipal buffer; exclude first 2 km outside the city from candidate rural ring | Nearby comparison; reduce immediate fringe contamination. |
| Land cover | Fixed ESA WorldCover 2021 class fractions | Consistent reference geometry, not retrospectively reconstructed land-use changes. |
| Terrain | SRTM; elevation within ±50 m of urban median 644.72 m, slope ≤5° | Reduce gross topographic mismatch; does not eliminate local climate differences. |
| Grid | UTM zone 45N, 100 m; geographic WGS84 graticule display | Metric area and distance, close to native thermal support; labels familiar to users. |
| Seasons | April–May and October–November, 2013–2025 | Contrasting vegetation/moisture conditions, not complete season climatologies. |
| Imagery | Landsat 8/9 Collection 2 Tier 1 L2SP daytime overpasses | Consistent surface-temperature science product; Landsat 9 supplies additional dates. |

### Two different masks
Full municipal LST includes all valid surfaces, including water. Dominant 2021 WorldCover is contextual, not a thermal landscape mask. Grey cells inside the city are insufficient/missing valid data, **not excluded land-cover classes**, zero temperature or cool spots. Outside the municipal boundary is outside the mapping domain.

For conventional SUHI and reflectance indices the fixed terrestrial masks exclude cells with ≥10% combined water, wetland and snow/ice fractions, require ≥99% WorldCover support, and use a terrain screen for the urban and rural zones. Urban: ≥60% built within municipality. Rural: ≤10% built outside 2 km and within 10 km buffer; cropland and tree-cover reference subclasses each ≥60% cover. Mixed rural is the full eligible rural zone, including the subclasses (not independent replicates). Approximate weighted reference areas: urban 55.18 km², cropland 200.32, tree cover 46.55, mixed rural 387.59, terrestrial municipal 172.56. These are static analytical areas, not annually reconstructed land use.

**Dynamic World** begins mid-2015, is probabilistic and would not supply a comparable classification across the entire 2013–2025 record. It may improve future contemporary hotspot or dynamic land-cover analysis, but this project does not use or validate it. Historical-mask sensitivity, alternative buffers and boundary vintage remain journal-level considerations.

## 2. Qualifying dates: why screen coverage?

Filter footprint, season and L2SP processing. Group same-day scenes; every final qualified date contains one product. Convert ST_B10 to °C: DN × 0.00341802 + 149 − 273.15. Surface reflectance: DN × 0.0000275 − 0.2.

Reject QA_PIXEL bits 0–5 (fill, dilated cloud, cirrus, cloud, shadow, snow), nonzero QA_RADSAT, ST_B10 ≤0 and ST_CDIST <100 raw units (~1 km from clouds). Terrestrial metrics additionally reject water (bit 7); full municipal mapping retains valid water. Mean-aggregate to 100 m with ≥70% valid contributing support. Joint LST/NDVI/NDMI analysis requires nonnegative component reflectances, denominator >0.0001 and simultaneous valid index and LST cells.

Each candidate date must reach **≥60% valid coverage in each of urban, cropland, tree cover and mixed rural**, not merely across the city or entire Landsat scene. The same rule is applied for joint LST/index coverage. All 75 dates pass both tests. The original weighted zonal reducer is retained.

Full municipal repeat coverage is the number of cells with ≥2 valid thermal observations divided by all 17,483 municipal cells. A seasonal estimate requires ≥2 qualifying dates and every mapped seasonal cell needs ≥2 valid observations. Pre/post pairing requires both seasons' repeat support at that cell. A date may pass terrestrial qualification while sections of city remain missing.

| Year | Pre dates | Post dates | Pre repeat coverage | Post repeat coverage | Paired coverage |
|---|---:|---:|---:|---:|---:|
| 2013 | 2 | 1 | 92.6% | 0.0% | 0.0% |
| 2014 | 3 | 3 | 100.0% | 89.4% | 89.4% |
| 2015 | 3 | 1 | 100.0% | 0.0% | 0.0% |
| 2016 | 4 | 3 | 99.9% | 91.0% | 91.0% |
| 2017 | 3 | 2 | 100.0% | 83.7% | 83.7% |
| 2018 | 3 | 3 | 100.0% | 95.3% | 95.3% |
| 2019 | 3 | 2 | 100.0% | 95.5% | 95.5% |
| 2020 | 2 | 3 | 100.0% | 98.1% | 98.1% |
| 2021 | 1 | 1 | 0.0% | 0.0% | 0.0% |
| 2022 | 6 | 4 | 100.0% | 100.0% | 100.0% |
| 2023 | 4 | 6 | 96.7% | 100.0% | 96.7% |
| 2024 | 2 | 2 | 99.4% | 92.5% | 91.9% |
| 2025 | 4 | 4 | 98.8% | 98.1% | 96.9% |

The 2013 post, 2015 post, 2021 pre and 2021 post maps are snapshots (one date), not seasonal estimates. Do not interpolate 2021. Supported: 22/26 seasonal composites, ten paired years. Clear-sky coverage is not a complete weather time series.

## 3. Absolute LST and relative thermal behaviour

LST is radiometric surface temperature, not ambient air temperature. The annual seasonal cell value is the median of valid qualified dates (≥2). The municipal mean/median describes mapped cells, not the entire city's days or residents. The paired difference is pre minus post at jointly supported cells.

Conventional SUHI = same-date mean temperature of fixed urban-built cells minus same-date mean temperature of fixed terrestrial rural reference cells; annual seasonal SUHI is the median of qualified-date differences. Main reference: mixed rural; cropland and tree cover show reference sensitivity.

A rural-relative map subtracts each date's mixed-rural mean from each valid municipal pixel, then takes the pixelwise temporal median. It displays each surface, including a lake or park, relative to the reference. The map's spatial mean is not the conventional built-up SUHI. Median of same-date departures need not equal the difference between separate seasonal medians.

Absolute LST legends fixed within each season (pre 30–55°C, post 20–40°C), paired difference 0–30°C, rural-relative −6 to +6°C, change −5 to +5°C. The display saturates at limits; calculation remains unclipped. Separate absolute scales reveal intra-season patterns; identical colours across seasons do not imply identical temperatures. Zero-centred relative and change scales preserve sign.

### Annual results
| Year | Pre SUHI (°C) | Post SUHI (°C) | Pre ΔNDVI / ΔNDMI | Post ΔNDVI / ΔNDMI |
|---|---:|---:|---:|---:|
| 2013 | -1.63 | +1.44† | +0.003 / -0.064 | +0.178 / +0.136† |
| 2014 | -0.90 | +0.51 | +0.034 / -0.046 | +0.136 / +0.075 |
| 2015 | -1.31 | -0.31† | +0.020 / -0.063 | +0.095 / +0.001† |
| 2016 | -1.85 | +1.55 | -0.005 / -0.065 | +0.201 / +0.133 |
| 2017 | -2.91 | +1.17 | +0.006 / -0.058 | +0.156 / +0.083 |
| 2018 | -1.48 | +2.34 | +0.034 / -0.051 | +0.219 / +0.149 |
| 2019 | -0.97 | +1.21 | +0.039 / -0.046 | +0.173 / +0.127 |
| 2020 | +0.31 | -0.02 | +0.089 / -0.021 | +0.115 / +0.034 |
| 2021 | -2.16† | +0.54† | +0.019 / -0.056† | +0.128 / +0.097† |
| 2022 | -0.99 | +1.50 | +0.055 / -0.031 | +0.199 / +0.152 |
| 2023 | -1.50 | +2.18 | +0.048 / -0.048 | +0.210 / +0.165 |
| 2024 | -1.05 | +1.81 | +0.070 / -0.025 | +0.197 / +0.150 |
| 2025 | +1.02 | +0.95 | +0.090 / -0.010 | +0.141 / +0.102 |

† Single-date snapshot rather than seasonal estimate. Index contrasts are rural minus urban, based on simultaneous joint-valid cells.

- **Positive SUHI**: selected urban built-up surfaces are warmer than the rural reference at overpass time. Plausible mechanisms are reduced latent cooling, impervious materials, surface properties and rural vegetation. None is directly measured.
- **Negative SUHI**: selected built-up surfaces are cooler than the rural reference (surface urban cool island). Does not mean the city is cool in absolute terms or lacks heat hazard. Dry pre-monsoon cropland and bare surfaces can be very warm; shading, irrigation or surface-property differences are hypotheses, not observed causes.
- Near-zero contrast can be sensitive to reference and date. In 2020 post, mixed rural SUHI is −0.02°C while the tree cover reference yields +3.02°C. Individual dates cross zero; not a robust negative season.
- 2024 illustrates reversal: −1.05°C pre to +1.81°C post relative to mixed rural. Rural-minus-urban NDMI changes −0.025 to +0.150; tree-cover reference gives +1.71°C even pre. Interpret the reference rather than asserting universal urban heating/cooling.
- 2025 differs from the dominant pattern: +1.02°C pre and +0.95°C post. Pre date contrasts span −0.20 to +1.59°C and ΔNDMI is slightly negative: moisture contrast alone does not explain the positive pre SUHI. Meteorology, timing, surface composition and greenness are plausible additional controls.

### Sensitivity
| Test | Pre negative / supported | Post positive / supported |
|---|---:|---:|
| 60% | 10/12 | 9/10 |
| 70% | 10/12 | 8/9 |
| 80% | 10/12 | 7/8 |
| Landsat 8 only | 10/12 | 7/8 |

These are date-based zonal-intensity sensitivities, not regenerated map sensitivities. The supported years change under tighter qualification. Reference comparisons in the SUHI table show how sign and magnitude depend on crop/tree/mixed land. Missing independent checks useful for a journal: dynamic/historical masks, alternate buffer/terrain definitions, month/date sampling, emissivity/thermal QA uncertainty, common-year/cell support.

## 4. Thermal change and baseline selection

Take the median of three annual composites in each period (equal weight per year). Require all six seasonal-year values at a cell before subtracting recent minus early. Summarize change only on common cells.

| Comparison | Season | Median change | Common coverage |
|---|---|---:|---:|
| 2017–19 → 2023–25 (6-year midpoint separation) | Pre | +1.71°C | 96.01%; 167.86 km² |
| 2017–19 → 2023–25 | Post | +0.75°C | 74.19%; 129.71 km² |
| 2013–15 → 2023–25 (10-year midpoint separation) | Pre | −0.30°C | 89.24%; 156.02 km² |

Pre-monsoon decade: 39.86% of common cells warm, 26.16% cool by >1°C. Baseline choice matters, and common spatial support also differs between comparisons; these results do not isolate a causal baseline effect. Early post cannot be constructed under the three-year rule (2013 and 2015 have single dates). The six-year comparison should not be called a decade. No interpolated seasons, no trend or attribution claims.

## 5. Vegetation and moisture-related characteristics

NDVI = (NIR − red)/(NIR + red), proxy for greenness. NDMI = (NIR − SWIR1)/(NIR + SWIR1), moisture-related spectral index affected by canopy water and surface conditions, not measured soil moisture, evapotranspiration or irrigation. Using joint valid cells within each zone compute rural-minus-urban NDVI/NDMI and urban-minus-rural LST for each date. Separate seasons to avoid conflating seasonal cycles.

| Index difference | Pre ρ (n=40) | Post ρ (n=35) |
|---|---:|---:|
| NDVI | +0.52 | +0.98 |
| NDMI | +0.53 | +0.97 |

Greater rural greenness/moisture contrast tends to coincide with more positive sampled SUHI. Strong association is not causal: repeated dates within years, shared processes, collinearity, calendar timing, weather, nonrandom coverage and seasonal differences matter. Treat Spearman coefficients as descriptive; no independent-replicate significance claims.

## 6. What is scientifically defensible?

Aligned GeoTIFFs and fixed shared context bands were validated. Full-municipal coverage and seasonal support for 2013–2016 reproduced the independent audit. The 75-date inventory agrees with all archived date records. Static 2021 classes used retrospectively cannot demonstrate historical class membership or urbanization-induced warming. Clear-sky sampling, mixed pixels, changing satellite availability and emissivity gaps remain. No ground-based air temperature validation.

Seasonally different daytime SUHI signs in India have precedent; see Shastri et al., Scientific Reports (2017), https://doi.org/10.1038/srep40178 and Kumar et al., Scientific Reports (2017), https://doi.org/10.1038/s41598-017-14213-2. The contribution here is a transparent Ranchi-specific, coverage-aware thermal atlas, multiple references, season-specific interpretation and baseline-aware change. A future manuscript needs an explicit Ranchi literature novelty review and targeted sensitivity tests; journal publishability is not established by this portfolio.

The project is frozen as a descriptive 2013–2025 study. Project 2 (heat hotspots) should use its own spatial persistence criteria; Project 3 needs separate cooling/resilience model data.
