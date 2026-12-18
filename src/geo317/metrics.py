"""Recomputes every headline number in the project directly from the processed CSVs."""
import numpy as np
import pandas as pd
from .paths import PROCESSED

# Highest pre-1990 value in the same FRED/World Bank series (outside the 1990-2024 table);
# INPUTS taken from workbook sheet 1, not derivable from the 1990-2024 data.
PRE_AIDS_PEAK = {"BWA": (63.706, 1984), "ZWE": (60.982, 1986)}
ART_START = {"BWA": 2002, "ZWE": 2004}   # national public-sector programmes (workbook Final_Audit C3-C4)


def load():
    le = pd.read_csv(PROCESSED / "life_expectancy.csv", index_col=0)
    un = pd.read_csv(PROCESSED / "unaids_2025_botswana_zimbabwe.csv", index_col=0)
    return le, un


def life_expectancy_milestones(le: pd.DataFrame) -> pd.DataFrame:
    rows = {}
    for c in ["BWA", "ZWE"]:
        s = le[c]; ty = int(s.idxmin()); after = s.loc[ty:]
        peak, peak_year = PRE_AIDS_PEAK[c]
        r90 = int(after[after >= s.loc[1990]].index.min())
        rpk = int(after[after >= peak].index.min())
        rows[c] = dict(le_1990=s.loc[1990], trough=s.min(), trough_year=ty, le_2024=s.loc[2024],
                       fall_1990_to_trough=s.loc[1990] - s.min(), fall_from_pre_aids_peak=peak - s.min(),
                       regain_1990_year=r90, regain_pre_aids_peak_year=rpk,
                       years_trough_to_1990=r90 - ty, years_art_start_to_1990=r90 - ART_START[c],
                       years_art_start_to_peak=rpk - ART_START[c],
                       gain_art_start_plus10=s.loc[ART_START[c] + 10] - s.loc[ART_START[c]],
                       gain_2008_2014=s.loc[2014] - s.loc[2008])
    return pd.DataFrame(rows)


def mortality_summary(un: pd.DataFrame) -> pd.DataFrame:
    rows = {}
    for c in ["BWA", "ZWE"]:
        r = un[f"{c}_deaths_per_1000_plhiv"]
        d = un[f"{c}_deaths"]
        rows[c] = dict(peak_rate=r.max(), peak_rate_year=int(r.idxmax()),
                     peak_rate_tied_years=",".join(str(int(y)) for y in r.index[np.isclose(r, r.max())]),
                       rate_2010=r.loc[2010], rate_2015=r.loc[2015], rate_2024=r.loc[2024],
                       deaths_peak=d.max(), n_years_at_peak_deaths=int((d == d.max()).sum()),
                       deaths_2024=d.loc[2024], change_2010_2024_pct=100 * (d.loc[2024] / d.loc[2010] - 1))
    return pd.DataFrame(rows)


def le_vs_death_rate_correlation(le, un):
    out = {}
    yrs = range(1990, 2020)       # COVID years excluded, as in the workbook
    for c in ["BWA", "ZWE"]:
        out[c] = np.corrcoef(le.loc[yrs, c], un.loc[yrs, f"{c}_deaths_per_1000_plhiv"])[0, 1]
    return out


def report():
    le, un = load()
    print(life_expectancy_milestones(le).round(2).T, "\n")
    print(mortality_summary(un).round(1).T, "\n")
    print({k: round(v, 3) for k, v in le_vs_death_rate_correlation(le, un).items()})


if __name__ == "__main__":
    report()
