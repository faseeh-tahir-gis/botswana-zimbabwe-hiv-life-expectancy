"""Publication-style charts regenerated from the processed CSVs (straight lines, no spline smoothing)."""
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from .paths import PROCESSED, FIG
from . import metrics

BW, ZW, PK = "#2b6cb0", "#c0392b", "#6a9a2a"
OUT = FIG / "charts"; OUT.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "axes.titleweight": "bold", "axes.titlesize": 13,
                     "figure.dpi": 100, "savefig.dpi": 200, "savefig.bbox": "tight"})


def _save(fig, name):
    fig.savefig(OUT / f"{name}.png", facecolor="white"); plt.close(fig); print("saved", name)


def life_expectancy():
    le, _ = metrics.load(); m = metrics.life_expectancy_milestones(le)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for c, col, lab in [("BWA", BW, "Botswana"), ("ZWE", ZW, "Zimbabwe"), ("PAK", PK, "Pakistan (non-HIV reference)")]:
        ax.plot(le.index, le[c], color=col, lw=2.4 if c != "PAK" else 1.8, label=lab, ls="-" if c != "PAK" else "--")
    for c, col in [("BWA", BW), ("ZWE", ZW)]:
        ty = int(m.loc["trough_year", c]); ax.scatter([ty], [m.loc["trough", c]], color=col, zorder=5)
        ry = int(m.loc["regain_1990_year", c]); ax.scatter([ry], [le.loc[ry, c]], marker="D", color=col, zorder=5)
    ax.annotate("Both troughs 2001:\nBotswana 52.2 · Zimbabwe 44.5", (2001, 44.5), (2004.5, 41.5), fontsize=9,
                arrowprops=dict(arrowstyle="-", color="#555"))
    ax.annotate("1990 level regained\nBotswana 2012", (2012, 60.4), (2005.2, 64.8), fontsize=9, color=BW,
                arrowprops=dict(arrowstyle="-", color=BW))
    ax.annotate("Zimbabwe 2015", (2015, 59.0), (2015.5, 54.5), fontsize=9, color=ZW, arrowprops=dict(arrowstyle="-", color=ZW))
    ax.annotate("2021 COVID-19\nmortality dip", (2021, 63.3), (2017.2, 70.5), fontsize=8.5, color="#555",
                arrowprops=dict(arrowstyle="-", color="#888"))
    ax.set(title="Life expectancy at birth, 1990–2024 (years)", xlim=(1990, 2024.5), ylim=(40, 72), ylabel="Years")
    ax.legend(frameon=False, loc="lower right")
    fig.text(0.01, -0.03, "Source: World Bank SP.DYN.LE00.IN (UN WPP, modelled) via FRED; ◆ = year 1990 level regained, ● = trough.", fontsize=8, color="#555")
    _save(fig, "01_life_expectancy")


def death_rate():
    _, un = metrics.load()
    fig, ax = plt.subplots(figsize=(10, 5.2))
    ax.plot(un.index, un["BWA_deaths_per_1000_plhiv"], color=BW, lw=2.4, label="Botswana")
    ax.plot(un.index, un["ZWE_deaths_per_1000_plhiv"], color=ZW, lw=2.4, label="Zimbabwe")
    ax.annotate("Botswana 65.5 (2002)", (2002, 65.5), (2005, 72), fontsize=9, color=BW, arrowprops=dict(arrowstyle="-", color=BW))
    ax.annotate("Zimbabwe 93.8 – tied 2003 and 2004\n(rounded inputs: 150,000 ÷ 1.6 m)", (2003.5, 93.75), (2007, 96), fontsize=9, color=ZW,
                arrowprops=dict(arrowstyle="-", color=ZW))
    ax.annotate("2010:  19.1  vs  53.6", (2010, 36), (2012.5, 50), fontsize=9, arrowprops=dict(arrowstyle="-", color="#555"))
    ax.axvline(2002, color=BW, lw=.8, ls=":"); ax.axvline(2004, color=ZW, lw=.8, ls=":")
    ax.text(2002.2, 2, "Botswana ART\n(2002)", fontsize=8, color=BW); ax.text(2004.2, 12, "Zimbabwe ART\n(2004)", fontsize=8, color=ZW)
    ax.set(title="AIDS-related deaths per 1,000 people living with HIV", xlim=(1990, 2024.5), ylim=(0, 105), ylabel="Deaths per 1,000 PLHIV")
    ax.legend(frameon=False, loc="upper left")
    fig.text(0.01, -0.03, "Calculated from rounded UNAIDS 2025-round counts – differences of 1 per 1,000 are not meaningful.", fontsize=8, color="#555")
    _save(fig, "02_aids_death_rate")


def prevalence():
    from .extract import ISO
    p = pd.read_csv(PROCESSED / "hiv_prevalence.csv", index_col=0).rename(columns={v: k for k, v in ISO.items()})
    cols = {"Botswana": "#2b6cb0", "Zimbabwe": "#c0392b", "Lesotho": "#7b5ea7", "Eswatini": "#d98c1f",
            "South Africa": "#2a9d8f", "Namibia": "#a33", "Mozambique": "#6a9a2a", "Zambia": "#555"}
    fig, axs = plt.subplots(1, 2, figsize=(13, 5), sharey=True)
    for c in ["Botswana", "Namibia", "Mozambique", "Lesotho"]:
        axs[0].plot(p.index, p[c], color=cols[c], lw=2.2, label=c)
    axs[0].set(title="Full 1990–2024 series (4 of 8 countries)", ylabel="% of population aged 15–49", xlim=(1990, 2024.5), ylim=(0, 31))
    axs[0].legend(frameon=False, loc="lower right")
    for c in p.columns:
        s = p[c].dropna(); axs[1].plot(s.index, s, color=cols[c], lw=3.2 if c in ("Botswana", "Zimbabwe") else 1.5, label=c)
    axs[1].set(title="All eight countries, 2007–2024 (the window all share)", xlim=(2007, 2024.5))
    axs[1].legend(frameon=False, ncol=2, fontsize=8, loc="upper right")
    axs[1].annotate("Zimbabwe: 1990–2006 not retrieved\n(its prevalence peaked in the 1990s)", (2007, 17.8), (2008, 4), fontsize=8.5, color=ZW,
                    arrowprops=dict(arrowstyle="-", color=ZW))
    fig.suptitle("HIV prevalence, ages 15–49 (%)", fontweight="bold", fontsize=14, y=1.02)
    fig.text(0.01, -0.03, "UNAIDS 2025 round via World Bank SH.DYN.AIDS.ZS. Prevalence is a poor recovery metric: ART keeps people alive, which keeps prevalence high.", fontsize=8, color="#555")
    _save(fig, "03_hiv_prevalence")


def counts_with_bounds():
    _, un = metrics.load()
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.4))
    for ax, key, title in zip(axs, ["deaths", "new_inf", "plhiv"],
                              ["AIDS-related deaths", "New HIV infections", "People living with HIV"]):
        for c, col, lab in [("BWA", BW, "Botswana"), ("ZWE", ZW, "Zimbabwe")]:
            ax.plot(un.index, un[f"{c}_{key}"], color=col, lw=2, label=lab)
            ax.fill_between(un.index, un[f"{c}_{key}_lo"], un[f"{c}_{key}_hi"], color=col, alpha=.18, lw=0)
        ax.set_title(title, fontsize=11); ax.set_xlim(1990, 2024)
        ax.yaxis.set_major_formatter(mpl.ticker.FuncFormatter(lambda v, _: f"{v/1000:.0f}k" if v < 1e6 else f"{v/1e6:.1f}m"))
    axs[0].legend(frameon=False)
    fig.suptitle("UNAIDS 2025 round, central estimates with 95% bounds (absolute numbers – the two populations differ in size)", fontweight="bold", y=1.03)
    _save(fig, "04_counts_with_uncertainty")


def art_aligned():
    le, _ = metrics.load()
    fig, ax = plt.subplots(figsize=(10, 5.2))
    for c, col, lab in [("BWA", BW, "Botswana (ART 2002)"), ("ZWE", ZW, "Zimbabwe (ART 2004)")]:
        y0 = metrics.ART_START[c]; s = le[c].loc[y0 - 2: y0 + 20]
        ax.plot(s.index - y0, s - le.loc[y0, c], color=col, lw=2.4, label=lab)
    ax.axhline(0, color="#888", lw=.8); ax.axvline(0, color="#888", lw=.8, ls=":")
    ax.annotate("+8.0 yrs after 10 years", (10, 8.0), (11.5, 2), fontsize=9, color=BW, arrowprops=dict(arrowstyle="-", color=BW))
    ax.annotate("+12.1 yrs after 10 years", (10, 12.06), (3.5, 13.5), fontsize=9, color=ZW, arrowprops=dict(arrowstyle="-", color=ZW))
    ax.set(title="Life expectancy change since each country's national ART start",
           xlabel="Years since national ART programme began", ylabel="Change in life expectancy (years)", xlim=(-2, 20))
    ax.legend(frameon=False, loc="upper left")
    fig.text(0.01, -0.03, "Time-shift illustration only (n = 2). Zimbabwe gained more because it started from a much deeper hole (44.5 vs 52.2); the 2021 dip falls in year 17–19.", fontsize=8, color="#555")
    _save(fig, "05_art_aligned_recovery")


def financing():
    hf = pd.read_csv(PROCESSED / "health_financing_2019.csv")
    rows = hf[hf.iloc[:, 0].str.contains("% of current health expenditure\\)|per capita, PPP|Nursing", regex=True) & hf.iloc[:, 0].str.contains("Domestic general government health expenditure \\(%|per capita, PPP|Nursing")]
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.8))
    for ax, (_, r), t in zip(axs, rows.iterrows(), ["Government share of\nhealth spending, 2019 (%)",
                                                    "Gov. health spend per person,\n2019 (PPP int$)",
                                                    "Nurses per 10,000 people\n(2013–18 profile)"]):
        v = [float(r.iloc[2]), float(r.iloc[3])]
        b = ax.bar(["Botswana", "Zimbabwe"], v, color=[BW, ZW], width=.55)
        ax.bar_label(b, fmt="%.1f", padding=2); ax.set_title(t, fontsize=10); ax.grid(False); ax.set_ylim(0, max(v) * 1.2)
    fig.suptitle("Documented capacity and financing contrast (WHO GHED mirror – ratios more robust than levels)", fontweight="bold", y=1.04, fontsize=11)
    _save(fig, "06_financing_contrast")


def main():
    life_expectancy(); death_rate(); prevalence(); counts_with_bounds(); art_aligned(); financing()


if __name__ == "__main__":
    main()
