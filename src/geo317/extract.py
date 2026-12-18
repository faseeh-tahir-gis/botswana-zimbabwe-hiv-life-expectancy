"""Turn the audited Excel workbook into tidy CSVs (no value is filled or interpolated)."""
import pandas as pd
from .paths import RAW, PROCESSED

ISO = {"Botswana": "BWA", "Zimbabwe": "ZWE", "Pakistan": "PAK", "Namibia": "NAM",
       "South Africa": "ZAF", "Zambia": "ZMB", "Mozambique": "MOZ", "Lesotho": "LSO", "Eswatini": "SWZ"}


def _table(sheet: str, first_col: str = "Year") -> pd.DataFrame:
    raw = pd.read_excel(RAW, sheet_name=sheet, header=None)
    h = raw.index[raw[0].astype(str).str.strip() == first_col][0]
    t = raw.iloc[h + 1:].copy()
    t.columns = [str(c) for c in raw.iloc[h]]
    if first_col == "Year":
        t = t[pd.to_numeric(t[first_col], errors="coerce").notna()]
        t[first_col] = t[first_col].astype(int)
    else:  # text identifiers such as E1, P1, S1
        t = t[t[first_col].astype(str).str.match(r"^[A-Z]+\d+$")]
    return t.set_index(first_col)


def _num(df):
    return df.apply(pd.to_numeric, errors="coerce")


def life_expectancy() -> pd.DataFrame:
    t = _num(_table("1_LifeExpectancy")[["Botswana", "Zimbabwe", "Pakistan"]])
    return t.rename(columns=ISO)


def prevalence() -> pd.DataFrame:
    t = _num(_table("2_HIV_Prevalence"))
    return t.rename(columns=ISO)


def unaids_bw_zw() -> pd.DataFrame:
    t = _table("3c_UNAIDS2025_BW_ZW")
    names = ["deaths", "deaths_lo", "deaths_hi", "new_inf", "new_inf_lo", "new_inf_hi",
             "plhiv", "plhiv_lo", "plhiv_hi", "art_cov", "deaths_per_1000_plhiv"]
    out = {}
    for k, pre in enumerate(["BWA", "ZWE"]):
        block = t.iloc[:, k * 11: k * 11 + 11]
        block.columns = [f"{pre}_{n}" for n in names]
        out[pre] = _num(block)
    return pd.concat(out.values(), axis=1)


def pakistan_unaids() -> pd.DataFrame:
    t = _table("4b_Pakistan_UNAIDS2025")
    t = t.iloc[:, :12]
    t.columns = ["deaths", "deaths_lo", "deaths_hi", "new_inf", "new_inf_lo", "new_inf_hi",
                 "plhiv", "plhiv_lo", "plhiv_hi", "prevalence_15_49", "art_cov", "deaths_per_1000_plhiv"]
    return t  # keeps censored text such as '<100' untouched


def evidence() -> pd.DataFrame:
    return _table("5_Evidence_Policy", "ID").reset_index()


def health_financing() -> pd.DataFrame:
    raw = pd.read_excel(RAW, sheet_name="6_Health_Financing", header=None)
    h = raw.index[raw[0].astype(str).str.startswith("Indicator")][0]
    t = raw.iloc[h + 1:, :10].copy(); t.columns = [str(c) for c in raw.iloc[h]][:10]
    return t[t.iloc[:, 1].notna()].reset_index(drop=True)


def anchors(sheet="3b_Anchor_Points") -> pd.DataFrame:
    return _table(sheet, "ID").reset_index()


def sources() -> pd.DataFrame:
    return _table("Sources_References", "Ref").reset_index()


def run():
    PROCESSED.mkdir(parents=True, exist_ok=True)
    jobs = {"life_expectancy": life_expectancy(), "hiv_prevalence": prevalence(),
            "unaids_2025_botswana_zimbabwe": unaids_bw_zw(), "pakistan_unaids_2025": pakistan_unaids(),
            "evidence_policy": evidence(), "health_financing_2019": health_financing(),
            "anchor_points": anchors(), "pakistan_single_year": anchors("4_Pakistan_HIV"),
            "sources": sources()}
    for name, df in jobs.items():
        df.to_csv(PROCESSED / f"{name}.csv", index=df.index.name is not None)
        print(f"{name:34s} {df.shape}")


if __name__ == "__main__":
    run()
