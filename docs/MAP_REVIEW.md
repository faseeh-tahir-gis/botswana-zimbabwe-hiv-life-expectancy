# Review of the three supplied maps

Method: each PNG was inspected against the workbook, the notebook source, and the notebook's saved outputs.
`src/geo317/maps.py` is the corrected rebuild; originals are kept in `figures/original/`.

## What the maps do well
* Same projection (Africa Albers Equal-Area Conic, 10°S/30°S, 26°E) and window for all three, so they read as a series.
* Focus/corridor outlines, locator inset, scale bar, graticule, sourced footers, and an honest "n = 2" disclaimer on Map 3.
* Sequential palettes with sensible direction (dark = worse on Map 2, darker = higher on Map 3).

## Problems found and how the rebuild handles them
| # | Map | Issue | Fix |
|---|---|---|---|
| 1 | all | Second subtitle line is struck through by the header rule | Layout re-spaced |
| 2 | 1 | Pakistan "0.2 %" sits in a "Peak prevalence" panel, but it is a **single 2020 estimate** (workbook P1) | Relabelled "(2020 estimate, not a peak)" |
| 3 | 1 | Stacked orange+red bar looks like a composition, not a 13–30 % range | Three separate bars (highest peak, lowest peak, Pakistan) |
| 4 | 1 | "Eight core countries" is a selection (Malawi, Angola etc. omitted) | Stated in subtitle |
| 5 | 1–3 | **Provenance mismatch.** The saved notebook run used a workbook fallback (Zimbabwe 17.8 %/2007, Zambia 11.9 %/2014, most LE cells NaN); the PNGs show API-run values (Zimbabwe 29.6 %/1995 …). The footer on the saved notebook map even warns "PEAKS MAY BE UNDERSTATED" | Values used by the PNGs are transcribed into `data/processed/map_values.csv` with a provenance column; script runs offline |
| 6 | 2 | "2001 mortality collapse" applies to Botswana/Zimbabwe only. Zambia −0.8 and Mozambique **+5.9** reflect different 1990 baselines / trough years, not absence of an epidemic | Subtitle + footnote |
| 7 | 2 | Zimbabwe peak death-rate "(2004)" is a tie with 2003 (see ANALYSIS §4) | "2003–04, tied years" |
| 8 | 2 | Namibia 52.0 yrs is shaded in the 48–52 class; rounding hides that it is <52 while Botswana (52.2) is in the next class | Class preserved; placeholder 51.95 disclosed in CSV |
| 9 | 2–3 | Callout arrows cross other countries' labels | Arrows re-routed |
| 10 | 3 | **Bug:** Mozambique "1990 LE regained: 1990" – its trough *is* 1990, so the "first year ≥ 1990 level after the trough" is trivially 1990 | "never fell below 1990 level" |
| 11 | 3 | Zimbabwe panel: "AIDS deaths still 53.6 … in 2010, before post-2008 catch-up" – 2010 is *after* 2008 | Reworded; catch-up dated 2008–14 |
| 12 | 3 | "Economic contraction and hyperinflation **delayed** national ART" is a causal claim; workbook evidence (E13, E15) says ART started *during* the crisis | "began April 2004, during …" |
| 13 | 3 | Title/subtitle "Governance & … State capacity, early leadership and domestic financing" implies cause, contradicting the footer | Title "Divergent recovery"; subtitle says "documented history, not proven cause" |
| 14 | 3 | "Free universal ART" – the 2002 Masa programme was free national ART; "Treat All" arrived 2016 | "Free national ART programme" |
| 15 | 3 | Oversized, half-empty Botswana panel | Resized |

## Remaining caveats (not changed)
* The north arrow is drawn vertical; on a conic projection true north tilts a few degrees away from 26°E.
* Scale bar is valid only near the standard parallels.
* Non-focus values (South Africa, Zambia, Namibia, Mozambique, Eswatini, Lesotho LE series) are not in the workbook; they are transcribed from the supplied PNG labels. `src/geo317/` does not fetch them – reproduce with the World Bank API (`SP.DYN.LE00.IN`, `SH.DYN.AIDS.ZS`) when online and compare with `map_values.csv`.
* Eswatini and Lesotho are too small to hold labels; leader lines are used.
