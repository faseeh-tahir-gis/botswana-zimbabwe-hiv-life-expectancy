"""Cross-checks against the figures reported in the workbook's Key_Findings / Final_Audit sheets."""
import pytest
from geo317 import metrics


@pytest.fixture(scope="module")
def data():
    return metrics.load()


def test_life_expectancy_milestones(data):
    m = metrics.life_expectancy_milestones(data[0])
    assert m.loc["trough_year"].tolist() == [2001, 2001]
    assert m.loc["fall_1990_to_trough", "BWA"] == pytest.approx(7.894, abs=1e-3)
    assert m.loc["fall_1990_to_trough", "ZWE"] == pytest.approx(13.794, abs=1e-3)
    assert m.loc["regain_1990_year"].tolist() == [2012, 2015]
    assert m.loc["regain_pre_aids_peak_year"].tolist() == [2016, 2019]
    assert m.loc["years_trough_to_1990"].tolist() == [11, 14]
    assert m.loc["years_art_start_to_1990"].tolist() == [10, 11]
    assert m.loc["years_art_start_to_peak"].tolist() == [14, 15]
    assert m.loc["gain_2008_2014", "BWA"] == pytest.approx(4.506, abs=1e-3)
    assert m.loc["gain_2008_2014", "ZWE"] == pytest.approx(9.65, abs=1e-3)
    assert m.loc["gain_art_start_plus10"].round(1).tolist() == [8.0, 12.1]


def test_mortality(data):
    s = metrics.mortality_summary(data[1])
    # Zimbabwe: 150,000 / 1.6m = 93.75 in BOTH 2003 and 2004 (rounded inputs) -> a tie the workbook reports as 2004
    assert s.loc["peak_rate_tied_years"].tolist() == ["2002", "2003,2004"]
    assert s.loc["peak_rate"].round(1).tolist() == [65.5, 93.8]
    assert s.loc["rate_2010"].round(1).tolist() == [19.1, 53.6]
    assert s.loc["rate_2024"].round(1).tolist() == [10.6, 13.1]
    assert s.loc["change_2010_2024_pct"].round(0).tolist() == [-38.0, -77.0]
    assert s.loc["n_years_at_peak_deaths", "ZWE"] == 5          # plateau, not a point peak


def test_correlations(data):
    r = metrics.le_vs_death_rate_correlation(*data)
    assert r["BWA"] == pytest.approx(-0.915, abs=2e-3)
    assert r["ZWE"] == pytest.approx(-0.975, abs=2e-3)


def test_no_missing_life_expectancy(data):
    assert data[0].shape == (35, 3) and not data[0].isna().any().any()


def test_map_values_match_workbook_for_focus_pair(data):
    import pandas as pd
    from geo317.paths import PROCESSED
    m = pd.read_csv(PROCESSED / "map_values.csv").set_index("iso3")
    ms = metrics.life_expectancy_milestones(data[0])
    for c in ("BWA", "ZWE"):
        assert m.loc[c, "le_2001"] == pytest.approx(ms.loc["trough", c], abs=0.05)
        assert m.loc[c, "le_2024"] == pytest.approx(ms.loc["le_2024", c], abs=0.05)
        assert m.loc[c, "years_lost_1990_2001"] == pytest.approx(ms.loc["fall_1990_to_trough", c], abs=0.05)
        assert m.loc[c, "regain_1990_year"] == ms.loc["regain_1990_year", c]
    prev = pd.read_csv(PROCESSED / "hiv_prevalence.csv", index_col=0)
    for c in ("BWA", "NAM", "MOZ", "LSO"):      # countries with a full series in the workbook
        assert m.loc[c, "peak_prev_pct"] == pytest.approx(prev[c].max(), abs=0.05)
