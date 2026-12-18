# Analysis: what the data and maps say

**Question.** Why did Botswana's life expectancy recover from HIV/AIDS faster than Zimbabwe's?
Every number below is recomputed from the workbook by `src/geo317/metrics.py` and asserted in `tests/test_metrics.py`.

## 1. "Faster" depends on the metric
| Metric | Botswana | Zimbabwe | Who is "faster"? |
|---|---|---|---|
| Life expectancy 1990 → 2001 trough (years lost) | −7.9 (60.1 → 52.2) | −13.8 (58.3 → 44.5) | Botswana fell less |
| Fall from the *pre-AIDS peak* to trough | −11.5 (63.7 in 1984) | −16.5 (61.0 in 1986) | Botswana fell less |
| Year 1990 level regained | 2012 | 2015 | **Botswana, by 3 years** |
| Year pre-AIDS peak regained | 2016 | 2019 | **Botswana, by 3 years** |
| Years, ART start → 1990 level regained | 10 (2002→2012) | 11 (2004→2015) | gap shrinks to 1 year |
| Gain in the 10 years after ART start | +8.0 | +12.1 | **Zimbabwe** |
| Gain 2008 → 2014 | +4.5 | +9.7 | **Zimbabwe** |
| 2024 level | 69.3 | 63.1 | Botswana (+6.2) |

The research question is true only for *time-to-threshold*. Zimbabwe, starting from a deeper hole, climbed faster once treatment scaled up (chart `05_art_aligned_recovery.png`).

## 2. Mortality
Deaths per 1,000 people living with HIV (calculated from rounded UNAIDS 2025-round counts):

| | peak | 2010 | 2015 | 2024 |
|---|---|---|---|---|
| Botswana | 65.5 (2002) | 19.1 | 13.7 | 10.6 |
| Zimbabwe | 93.8 (**2003 and 2004 tie**) | 53.6 | 23.6 | 13.1 |

* Absolute deaths: Botswana peaked at 19,000 (2002; 2001 and 2003 are within bounds); Zimbabwe sat on a **150,000 plateau for five years (2000–04)**. Do not quote a point peak year for either.
* Deaths fell 2010→2024 by −38 % (Botswana) vs −77 % (Zimbabwe): the mirror image of "Botswana moved first".
* Correlation of life expectancy with death rate, 1990–2019: r = −0.92 (BWA), −0.98 (ZWE). Near-definitional – the model builds life expectancy from the same mortality assumptions.

## 3. Candidate explanations (workbook `Key_Findings` §4)
| Factor | Evidence | Causal claim possible? |
|---|---|---|
| Earlier ART (Botswana Jan 2002, Zimbabwe Apr 2004) | Strongest association; aligning ART start shrinks the gap from 3 to 1 year | Mechanism is causal in the literature; the *Botswana–Zimbabwe gap* is not isolated |
| Domestic financing | Gov. share of health spending 2019: **78.5 % vs 17.6 %**; gov. spend per head PPP $881 vs $37 (24×); donors = 80–95 % of Zimbabwe's HIV spend | No – acts through ART coverage |
| Economic/political context | Zimbabwe: ~9 years of contraction to 2008, hyperinflation | No |
| Workforce | Nurses per 10,000: 34.4 vs 19.4 (2013–18 profiles) | No |
| Prevention | New infections peaked 1995 (BWA, 36,000) and 1991 (ZWE, 290,000) | Small effect on short-run life expectancy |

**n = 2, modelled data.** No analysis here can attribute the difference to a single cause.

## 4. Things this repo found that the workbook/maps did not flag
1. **Tie in Zimbabwe's peak death-rate year.** 150,000 ÷ 1.6 m gives 93.75 in both 2003 and 2004. The workbook, Map 2 and Map 3 say "2004"; `idxmax` says 2003. Reported here as "2003–04".
2. **Map values came from two different runs.** The notebook as saved could not reach the World Bank API and fell back to the workbook (Zimbabwe peak 17.8 % in 2007, Zambia 11.9 %, no data for most LE values), yet the supplied PNGs show Zimbabwe 29.6 % (1995), Zambia 14.0 % (1997) etc. See `docs/MAP_REVIEW.md`.
3. **Pre-AIDS-peak framing flips nothing but sharpens the story**: relative to each country's own pre-epidemic high, Botswana lost 11.5 years and Zimbabwe 16.5 – the 1990 baseline understates both (1990 was already mid-epidemic).
