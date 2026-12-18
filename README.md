<h1 align="center">Botswana vs Zimbabwe<br><sub>HIV/AIDS, life expectancy and the geography of recovery</sub></h1>

<p align="center">
  <img alt="python" src="https://img.shields.io/badge/python-3.10%2B-2b6cb0">
  <img alt="tests" src="https://img.shields.io/badge/tests-5%20passing-2a9d8f">
  <img alt="data" src="https://img.shields.io/badge/data-UNAIDS%202025%20%C2%B7%20World%20Bank%20WDI-6a9a2a">
  <img alt="course" src="https://img.shields.io/badge/course-GEO%20317-0b2a5b">
</p>

> **Why did Botswana's life expectancy recover from HIV/AIDS faster than Zimbabwe's?**
> An audited data pack, a reproducible analysis, six charts and three cartographic maps, with Pakistan as a low-prevalence control.

<p align="center"><img src="figures/maps/Map3_Governance_Recovery.png" width="92%" alt="Map 3: divergent recovery"></p>

## The answer in four lines
1. **"Faster" only holds for time-to-threshold.** Botswana regained its 1990 life expectancy in **2012** vs Zimbabwe's **2015** (pre-AIDS peak: 2016 vs 2019).
2. **Its hole was shallower:** −7.9 vs −13.8 years from 1990 to the shared 2001 trough; peak AIDS deaths per 1,000 people living with HIV were 65.5 vs 93.8.
3. **Treatment started earlier and was state-financed:** national ART in 2002 vs 2004; government paid 78.5 % vs 17.6 % of health spending (2019). Align the ART start years and the 3-year gap shrinks to 1.
4. **Once treatment scaled up, Zimbabwe gained faster** (+12.1 vs +8.0 years in the decade after ART start) – it was climbing from a much lower base.

These are associations and documented history. With **n = 2 and modelled data** nothing here proves a single cause. Details: [`docs/ANALYSIS.md`](docs/ANALYSIS.md).

## Gallery
| | |
|---|---|
| ![](figures/charts/01_life_expectancy.png) | ![](figures/charts/02_aids_death_rate.png) |
| ![](figures/charts/05_art_aligned_recovery.png) | ![](figures/charts/03_hiv_prevalence.png) |
| ![](figures/charts/04_counts_with_uncertainty.png) | ![](figures/charts/06_financing_contrast.png) |

<details><summary><b>Maps 1 and 2</b></summary>

![Map 1](figures/maps/Map1_AIDS_Belt.png)
![Map 2](figures/maps/Map2_Pandemic_Shock.png)

PDF versions sit next to the PNGs in `figures/maps/`.
</details>

## Quick start
```bash
git clone <your-repo-url> && cd <repo>
python -m venv .venv && source .venv/bin/activate
make setup      # pip install -r requirements.txt
make data       # workbook  -> data/processed/*.csv
make test       # recomputes every headline number and checks it against the workbook audit
make charts     # figures/charts/*.png
make maps       # figures/maps/*.png|pdf  (first run downloads Natural Earth 1:10m)
```

## Repository map
```
data/raw/         audited Excel workbook (16 sheets, untouched)
data/processed/   tidy CSVs + map_values.csv (with provenance column)
src/geo317/       extract.py · metrics.py · charts.py · maps.py
tests/            headline numbers recomputed and compared with the workbook
docs/             ANALYSIS.md · MAP_REVIEW.md · WORKBOOK_GUIDE.md
figures/charts/   regenerated, unsmoothed charts
figures/maps/     corrected maps (PNG + PDF)
figures/original/ the supplied Excel charts and maps, unchanged
notebooks/        original Colab notebook, unchanged
```

## What this repo adds to the original materials
* **A review of the supplied maps** ([`docs/MAP_REVIEW.md`](docs/MAP_REVIEW.md)): 15 issues, including a bug (Mozambique "1990 level regained: 1990"), a mislabelled Pakistan "peak", a logic slip ("before post-2008 catch-up" for 2010), a causal claim the evidence does not support, and the fact that the saved notebook run and the supplied PNGs used **different data**.
* **A tie the audit missed:** Zimbabwe's peak death rate is 93.75 in *both* 2003 and 2004 (rounded inputs).
* **Charts without spline smoothing** (the Excel versions overshoot, e.g. around 2020–22), plus Zimbabwe added to the prevalence view and an ART-aligned recovery chart.
* Offline, reproducible map code and automated tests.

## Data caveats (read before citing)
* Life expectancy and all UNAIDS series are **modelled estimates**; UNAIDS public values are rounded to ~2 significant figures.
* UNAIDS rounds are never mixed: sheet 3 (2021 round) is excluded; everything analysed is the **July 2025 round**. A 2026 round exists and is deliberately not used.
* Prevalence for Zimbabwe, South Africa, Zambia and Eswatini is only available 2007–2024 in the workbook; blanks are *not retrieved*, never zero or interpolated.
* Series 3c/4b come via a GitHub mirror of UNAIDS exports; 2019 health-financing figures via a WHO GHED mirror. Direction is corroborated, exact magnitudes are not.
* Non-focus-country values on the maps are transcribed from the first map run (see `data/processed/map_values.csv`).
* 2021 reflects COVID-19 in the UN model; exclude 2020–21 when fitting HIV-era trends.

## Sources & licensing
UNAIDS epidemiological estimates 2025 (CC BY 4.0) · World Bank WDI `SP.DYN.LE00.IN`, `SH.DYN.AIDS.ZS` · FRED mirror · WHO GHED / NHWA · Natural Earth (public domain). Full list: `data/processed/sources.csv`.
No licence file is included – add one (e.g. MIT for code, CC BY 4.0 for figures/docs) before making the repo public.
"# botswana-zimbabwe-hiv-life-expectancy" 
