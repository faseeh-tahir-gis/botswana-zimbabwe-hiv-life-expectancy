# Data

| Path | What it is |
|---|---|
| `raw/GEO317_HIV_LifeExpectancy_Data.xlsx` | The audited workbook (16 sheets). **Never edited**; everything else derives from it. |
| `processed/life_expectancy.csv` | World Bank SP.DYN.LE00.IN, 1990–2024: BWA, ZWE, PAK (complete, 105/105) |
| `processed/hiv_prevalence.csv` | World Bank SH.DYN.AIDS.ZS (UNAIDS 2025 round), 8 countries. **Blank = not retrieved**, not zero. |
| `processed/unaids_2025_botswana_zimbabwe.csv` | AIDS deaths, new infections, PLHIV with 95 % bounds + deaths per 1,000 PLHIV. `*_art_cov` is empty by design. |
| `processed/pakistan_unaids_2025.csv` | Pakistan deaths / PLHIV with bounds. Censored values such as `<100` are kept as text. |
| `processed/pakistan_single_year.csv`, `anchor_points.csv` | Single-year figures (surveys, estimates, statements) – never splice into series. |
| `processed/evidence_policy.csv` | 21 sourced findings on treatment policy, financing, capacity. |
| `processed/health_financing_2019.csv` | Same-vintage government health spending, nurse density, ratios. |
| `processed/sources.csv` | 55 sources with indicator code, provider, host, URL. |
| `processed/map_values.csv` | Values used by Maps 1–3 **with a provenance column** (see `docs/MAP_REVIEW.md`). |
| `external/` | Natural Earth shapefile cache (git-ignored, downloaded on demand). |

Rules inherited from the workbook: UNAIDS rounds are never mixed (sheet 3 is the 2021 round and is excluded from analysis); no missing value is interpolated.
