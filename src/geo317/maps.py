"""Cartographic maps (Maps 1-3): Botswana vs Zimbabwe within the Southern African "AIDS belt".

Adapted from the original Colab notebook (notebooks/original_colab_notebook.ipynb).
Differences: reads data/processed/map_values.csv (offline, reproducible), fixes layout/label/logic issues
documented in docs/MAP_REVIEW.md.  Run:  python -m geo317.maps
"""
import io, os, re, textwrap, warnings, zipfile
import numpy as np, pandas as pd, requests
import geopandas as gpd
import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import patheffects as pe
from matplotlib.patches import Rectangle, FancyBboxPatch, Polygon as MPoly
from matplotlib.lines import Line2D
from pyproj import Transformer
from .paths import PROCESSED, EXTERNAL, FIG
warnings.filterwarnings("ignore")

OUT = FIG / "maps"; OUT.mkdir(parents=True, exist_ok=True)

# ---------- 2. Study area, codes, projection ----------
CORE = ["BWA", "ZWE", "ZAF", "NAM", "ZMB", "MOZ", "SWZ", "LSO"]
FOCUS = ["BWA", "ZWE"]
NAME = {"BWA": "Botswana", "ZWE": "Zimbabwe", "ZAF": "South Africa", "NAM": "Namibia",
        "ZMB": "Zambia", "MOZ": "Mozambique", "SWZ": "Eswatini", "LSO": "Lesotho"}
CONTEXT = {"AGO": "Angola", "COD": "DR Congo", "TZA": "Tanzania", "MWI": "Malawi", "MDG": "Madagascar"}

# Africa Albers Equal-Area Conic (area-true, suited to a N–S/E–W regional map)
PROJ = "+proj=aea +lat_1=-10 +lat_2=-30 +lat_0=-20 +lon_0=26 +datum=WGS84 +units=m +no_defs"
tr = Transformer.from_crs(4326, PROJ, always_xy=True)
def P(lon, lat): return tr.transform(lon, lat)

# Map window (lon/lat) — identical for all three maps so they read as a series
W_, E_, S_, N_ = 0.0, 52.0, -37.5, -3.0

# Colours / typography
INK, GREY, OCEAN, LAND = "#1b1b1b", "#6d6d6d", "#d9e8f2", "#ece8df"
NAVY = "#0b2a5b"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": INK})
halo = lambda w=3, c="white": [pe.withStroke(linewidth=w, foreground=c)]

# ---------- values ----------
T = pd.read_csv(PROCESSED / "map_values.csv").set_index("iso3").loc[CORE]
T = T.rename(columns={"peak_prev_pct": "peak", "peak_prev_year": "peak_year", "le_2001": "le2001",
                      "le_2024": "le2024", "years_lost_1990_2001": "drop", "regain_1990_year": "r90"})
PAK = dict(prev=0.2, prev_year=2020, le2024=67.8)   # workbook sheet 4 (P1) and sheet 1
HARD = dict(DEATH_RATE_PEAK={"BWA": (65.5, "2002"), "ZWE": (93.8, "2003-04")})   # tie: see docs/ANALYSIS.md

SHP_DIR = str(EXTERNAL / "ne_shp"); os.makedirs(SHP_DIR, exist_ok=True)
SHP = f"{SHP_DIR}/ne_10m_admin_0_countries.shp"
def fetch_shapefile():
    if os.path.exists(SHP): return
    try:
        z = requests.get("https://naturalearth.s3.amazonaws.com/10m_cultural/ne_10m_admin_0_countries.zip", timeout=120)
        z.raise_for_status(); zipfile.ZipFile(io.BytesIO(z.content)).extractall(SHP_DIR)
    except Exception as e:
        print("Natural Earth S3 failed -> GitHub mirror:", type(e).__name__)
        base = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/10m_cultural/ne_10m_admin_0_countries"
        for ext in ["shp", "dbf", "shx", "prj", "cpg"]:
            open(f"{SHP_DIR}/ne_10m_admin_0_countries.{ext}", "wb").write(requests.get(f"{base}.{ext}", timeout=120).content)
fetch_shapefile()

world = gpd.read_file(SHP)
world = world.cx[-20:75, -50:25].copy()                       # crop in lon/lat first (fast)
# 'ADM0_A3' is the safe ISO-style key (ISO_A3 is -99 for a few countries)
world["iso3"] = world["ADM0_A3"]
world_p = world.to_crs(PROJ)
core_p = world_p[world_p.iso3.isin(CORE)].set_index("iso3").loc[CORE]
corridor = core_p.dissolve()                                  # one polygon = the 8-country corridor
print("Core countries loaded:", len(core_p), "| projection: Africa Albers Equal-Area Conic")

# projected window
edge = ([(x, S_) for x in np.linspace(W_, E_, 80)] + [(E_, y) for y in np.linspace(S_, N_, 80)] +
        [(x, N_) for x in np.linspace(E_, W_, 80)] + [(W_, y) for y in np.linspace(N_, S_, 80)])
ex, ey = tr.transform(*zip(*edge))
XMIN, XMAX, YMIN, YMAX = min(ex), max(ex), min(ey), max(ey)
print(f"Window aspect (w/h): {(XMAX-XMIN)/(YMAX-YMIN):.2f}")
FIG_W, FIG_H = 15.0, 11.6

def new_map(title, subtitle):
    fig = plt.figure(figsize=(FIG_W, FIG_H), facecolor="white")
    ratio = (XMAX - XMIN) / (YMAX - YMIN)
    h = 0.735; w = h * FIG_H * ratio / FIG_W
    if w > 0.90: w = 0.90; h = w * FIG_W / (FIG_H * ratio)
    x0 = (1 - w) / 2; y0 = 0.128
    ax = fig.add_axes([x0, y0, w, h]); ax.set_facecolor(OCEAN)
    ax.set_xlim(XMIN, XMAX); ax.set_ylim(YMIN, YMAX); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_linewidth(1.6)
    # title block
    fig.text(x0, 0.972, title, fontsize=22, fontweight="bold", ha="left", va="top", color=INK)
    fig.text(x0, 0.938, subtitle, fontsize=11, ha="left", va="top", color="#444", linespacing=1.4)
    fig.add_artist(plt.Line2D([x0, x0 + w], [0.883, 0.883], color=INK, lw=1.2))
    # outer neatline
    fig.add_artist(Rectangle((0.012, 0.012), 0.976, 0.976, fill=False, ec=INK, lw=1.0, transform=fig.transFigure))
    return fig, ax, (x0, y0, w, h)

def draw_base(ax, atl=(5.5, -22, 90)):
    world_p.plot(ax=ax, color=LAND, edgecolor="#a8a39a", linewidth=0.5, zorder=1)
    for iso, nm in CONTEXT.items():
        g = world_p[world_p.iso3 == iso]
        if len(g):
            pt = g.geometry.iloc[0].representative_point() if iso != "MDG" else g.geometry.iloc[0].centroid
            ax.text(pt.x, pt.y, nm.upper(), fontsize=7.5, color="#8a857b", ha="center", va="center", style="italic", zorder=3)
    for txt, lon, lat, rot in [("ATLANTIC OCEAN",)+tuple(atl), ("INDIAN OCEAN", 47.5, -34.2, 0)]:
        x, y = P(lon, lat)
        ax.text(x, y, txt, fontsize=10, color="#5d89a8", style="italic", ha="center", va="center",
                rotation=rot, zorder=3, fontweight="bold")

def graticule(ax, step=10):
    xl, yl = ax.get_xlim(), ax.get_ylim()
    lats = np.linspace(-70, 20, 400); lons = np.linspace(-30, 90, 400)
    for lon in range(-10, 90, step):
        xs, ys = tr.transform(np.full_like(lats, lon), lats)
        ax.plot(xs, ys, color="#7d98ad", lw=0.55, ls=(0, (2, 3)), zorder=2)
        if ys.min() < yl[0] < ys.max():
            x = np.interp(yl[0], ys, xs)
            if xl[0] < x < xl[1]:
                ax.text(x, yl[0], f"{abs(lon)}°{'E' if lon>=0 else 'W'}", ha="center", va="top", fontsize=8.5,
                        color=INK, transform=ax.transData, clip_on=False)
    for lat in range(-60, 10, step):
        xs, ys = tr.transform(lons, np.full_like(lons, lat))
        ax.plot(xs, ys, color="#7d98ad", lw=0.55, ls=(0, (2, 3)), zorder=2)
        if xs.min() < xl[0] < xs.max():
            y = np.interp(xl[0], xs, ys)
            if yl[0] < y < yl[1]:
                ax.text(xl[0], y, f"{abs(lat)}°{'S' if lat<0 else 'N'}", ha="right", va="center", fontsize=8.5,
                        color=INK, clip_on=False)

def ax2data(ax, fx, fy):
    return ax.transLimits.inverted().transform((fx, fy))

def north_arrow(ax, fx=0.955, fy=0.88):
    x, y = ax2data(ax, fx, fy); s = (ax.get_ylim()[1]-ax.get_ylim()[0]) * 0.055
    ax.add_patch(MPoly([[x, y+s], [x-s*.38, y-s*.5], [x, y-s*.2]], closed=True, fc=INK, ec=INK, zorder=30))
    ax.add_patch(MPoly([[x, y+s], [x+s*.38, y-s*.5], [x, y-s*.2]], closed=True, fc="white", ec=INK, lw=1, zorder=30))
    ax.text(x, y+s*1.2, "N", ha="center", va="bottom", fontsize=14, fontweight="bold", zorder=30)

def scale_bar(ax, fx=0.30, fy=0.035, km=(0, 250, 500, 1000)):
    x0, y0 = ax2data(ax, fx, fy); hgt = (ax.get_ylim()[1]-ax.get_ylim()[0]) * 0.008
    ax.add_patch(Rectangle((x0-km[1]*1000*0.0, y0-hgt*3), km[-1]*1000+ 80000, hgt*7.5, fc="white", ec="none", alpha=.75, zorder=28))
    for i in range(len(km)-1):
        ax.add_patch(Rectangle((x0+km[i]*1000, y0), (km[i+1]-km[i])*1000, hgt, fc=INK if i % 2 == 0 else "white", ec=INK, lw=1, zorder=30))
        ax.text(x0+km[i]*1000, y0-hgt*1.2, str(km[i]), ha="center", va="top", fontsize=8.5, zorder=30)
    ax.text(x0+km[-1]*1000, y0-hgt*1.2, f"{km[-1]} km", ha="center", va="top", fontsize=8.5, zorder=30)
    ax.text(x0, y0+hgt*2.2, "Scale (valid near the standard parallels)", ha="left", fontsize=7.5, color=GREY, zorder=30)

def footer(fig, geom, left, right=None):
    x0, y0, w, h = geom
    left = "\n".join(textwrap.fill(p, 110) for p in left.split("\n"))
    fig.text(x0, y0-0.040, left, fontsize=7.6, color="#333", ha="left", va="top", linespacing=1.45)
    if right: fig.text(x0+w, y0-0.040, right, fontsize=7.6, color="#333", ha="right", va="top", linespacing=1.45)

def finish(fig, ax, geom, src_left):
    ax.set_xlabel(""); ax.set_ylabel(""); graticule(ax); north_arrow(ax); scale_bar(ax)
    footer(fig, geom, src_left,
           "Projection: Africa Albers Equal-Area Conic (lat₁ 10°S, lat₂ 30°S, lon₀ 26°E)\nDatum: WGS 84 · Boundaries: Natural Earth 1:10m (public domain)")

def legend_box(ax, rect, title, colors, labels, note=None, extra=None):
    ia = ax.inset_axes(rect); ia.set_xlim(0, 1); ia.set_ylim(0, 1); ia.set_xticks([]); ia.set_yticks([])
    for s in ia.spines.values(): s.set_linewidth(1.2)
    ia.set_zorder(40)
    n = len(colors); top = 0.68; stepy = (0.68 - (0.04 if not note else 0.16)) / n
    ia.text(0.05, 0.96, title, fontsize=9.2, fontweight="bold", va="top", ha="left", linespacing=1.25)
    for i, (c, l) in enumerate(zip(colors, labels)):
        y = top - (i+1)*stepy + stepy*0.12
        ia.add_patch(Rectangle((0.05, y), 0.16, stepy*0.78, fc=c, ec=INK, lw=0.6))
        ia.text(0.27, y+stepy*0.39, l, va="center", fontsize=8.6)
    if note: ia.text(0.05, 0.03, note, fontsize=7.6, color=GREY, va="bottom", style="italic")
    return ia

def classify(v, edges):
    if pd.isna(v): return None
    return int(np.clip(np.searchsorted(edges, v, side="right") - 1, 0, len(edges) - 2))

def class_labels(edges, unit=""):
    return [f"{edges[i]:g}–{edges[i+1]:g}{unit}" for i in range(len(edges)-1)]

def paint(ax, values, edges, colors, nodata="#d0d0d0"):
    for iso in CORE:
        k = classify(values.get(iso, np.nan), edges)
        fc = colors[k] if k is not None else nodata
        gpd.GeoSeries([core_p.loc[iso, "geometry"]], crs=PROJ).plot(
            ax=ax, facecolor=fc, edgecolor="#444", linewidth=0.8, zorder=5,
            hatch=None if k is not None else "////")

def outline_focus(ax):
    gpd.GeoSeries(corridor.geometry.iloc[0].boundary, crs=PROJ).plot(ax=ax, color=INK, linewidth=2.8, linestyle=(0, (7, 3.5)), zorder=12)
    for iso in FOCUS:
        gpd.GeoSeries([core_p.loc[iso, "geometry"]], crs=PROJ).boundary.plot(ax=ax, color=NAVY, linewidth=4.2, zorder=13)

# Placement helpers --------------------------------------------------------
def rp(iso):
    pt = core_p.loc[iso, "geometry"].representative_point(); return pt.x, pt.y

# Where country labels sit if the polygon is too small (lon, lat in the ocean) + leader lines
EXT = {"SWZ": (38.8, -24.8), "LSO": (37.2, -27.9)}
# Manual nudges (lon,lat) for crowded labels
NUDGE = {"ZAF": (-1.2, 0.0), "MOZ": (0.8, -2.2), "ZMB": (0, 0), "NAM": (-0.5, 1.8), "BWA": (0.2, -0.3), "ZWE": (0.4, 0.3)}

def anchor(iso):
    x, y = rp(iso)
    if iso in NUDGE:
        lon, lat = tr.transform(x, y, direction="INVERSE"); dx, dy = NUDGE[iso]; return P(lon+dx, lat+dy)
    return x, y

def leader(ax, iso, color="#222"):
    x1, y1 = rp(iso); x2, y2 = P(*EXT[iso])
    ax.annotate("", xy=(x1, y1), xytext=(x2, y2), arrowprops=dict(arrowstyle="-", color=color, lw=1.0, shrinkA=0, shrinkB=0), zorder=14)
    ax.plot([x1], [y1], marker="o", ms=3, color=color, zorder=15)
    return x2, y2

def text_halo(ax, x, y, s, **kw):
    t = ax.text(x, y, s, zorder=kw.pop("zorder", 20), **kw); t.set_path_effects(halo(3)); return t

def panel(ax, x, y, w, h, title, bullets, color, wrap=44, fs=8.4, head=None):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.002,rounding_size=0.006", transform=ax.transAxes,
                                fc="white", ec=color, lw=2.2, zorder=40))
    ax.add_patch(Rectangle((x, y+h-0.042), w, 0.042, transform=ax.transAxes, fc=color, ec=color, zorder=41))
    ax.text(x+0.01, y+h-0.021, title, transform=ax.transAxes, color="white", fontweight="bold", fontsize=10.2, va="center", zorder=42)
    body = "\n".join(textwrap.fill(b, wrap, initial_indent="• ", subsequent_indent="   ") for b in bullets)
    ax.text(x+0.01, y+h-0.055, body, transform=ax.transAxes, fontsize=fs, va="top", ha="left", linespacing=1.38, zorder=42)

def callout_arrow(ax, iso, fx, fy, color, rad=0.15, target=None):
    x1, y1 = P(*target) if target else rp(iso)
    ax.annotate("", xy=(x1, y1), xytext=(fx, fy), xycoords="data", textcoords="axes fraction",
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.2, connectionstyle=f"arc3,rad={rad}", shrinkB=2), zorder=39)

def save(fig, stem):
    fig.savefig(OUT / f"{stem}.png", dpi=200, facecolor="white"); fig.savefig(OUT / f"{stem}.pdf", facecolor="white")
    print("saved", stem)


def map1():
    """Map 1: peak prevalence."""
    E1 = [10, 15, 20, 25, 30]
    C1 = ["#fed976", "#fd8d3c", "#e31a1c", "#800026"]      # sequential yellow → dark red (ColorBrewer YlOrRd)

    fig, ax, geom = new_map(
        "Map 1 · The Southern African “AIDS Belt”",
        "Peak HIV prevalence (% of population aged 15–49), 1990–2024, in the eight selected core countries (Malawi, Angola etc. not shown).\n"
        "Botswana and Zimbabwe sit at the epicentre — Botswana’s faster recovery was not due to lower regional exposure.")
    draw_base(ax, atl=(7.0, -30.5, 0))
    paint(ax, T["peak"].to_dict(), E1, C1)
    outline_focus(ax)

    # country labels
    for iso in CORE:
        s = f"{T.loc[iso,'name'].upper()}\n{T.loc[iso,'peak']:.1f}%  ({int(T.loc[iso,'peak_year'])})"
        big = iso in FOCUS
        if iso in EXT:
            x, y = leader(ax, iso)
            text_halo(ax, x, y, s, fontsize=8.2, ha="left", va="center", fontweight="bold")
        else:
            x, y = anchor(iso)
            text_halo(ax, x, y, s, fontsize=10.5 if big else 8.4, ha="center", va="center", fontweight="bold", color=NAVY if big else INK)

    # AIDS-belt label
    x, y = P(19.5, -7.6)
    t = ax.text(x, y, "SOUTHERN AFRICAN\nAIDS BELT", fontsize=13, fontweight="bold", color=INK, ha="center", va="center", zorder=30, linespacing=1.15)
    t.set_path_effects(halo(4))
    tx, ty = P(17.0, -17.3)
    ax.annotate("", xy=(tx, ty), xytext=(x, y-130000), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.6), zorder=30)

    # legend (lower right)
    leg = legend_box(ax, [0.69, 0.012, 0.30, 0.215], "Peak HIV prevalence\n(% of ages 15–49)", C1, class_labels(E1, " %"))
    # extra legend symbols (dashed belt + bold focus border)
    leg_ax = leg
    leg_ax.plot([0.56, 0.74], [0.70, 0.70], color=INK, lw=2.4, ls=(0, (5, 2.5)))
    leg_ax.text(0.77, 0.70, "AIDS-belt\ncorridor", fontsize=8, va="center")
    leg_ax.plot([0.56, 0.74], [0.38, 0.38], color=NAVY, lw=4)
    leg_ax.text(0.77, 0.38, "Focus\nstates", fontsize=8, va="center")

    # ---- Inset A: world locator ----
    wl = gpd.read_file(SHP).to_crs("ESRI:54030")
    ia = ax.inset_axes([0.012, 0.715, 0.265, 0.27]); ia.set_zorder(40)
    wl.plot(ax=ia, color="#e6e2d8", edgecolor="#b5b0a6", linewidth=0.25)
    wl[wl.ADM0_A3.isin(CORE)].plot(ax=ia, color="#e31a1c", edgecolor="#800026", linewidth=0.3)
    wl[wl.ADM0_A3 == "PAK"].plot(ax=ia, color="#2b6cb0", edgecolor="#12345a", linewidth=0.3)
    ia.set_facecolor("#eef5fa"); ia.set_xticks([]); ia.set_yticks([]); ia.set_ylim(-5.9e6, 8.6e6)
    ia.set_xlabel(""); ia.set_ylabel(""); ia.set_title("Locator: world (Robinson)", fontsize=8, pad=2, fontweight="bold")
    px, py = wl[wl.ADM0_A3 == "PAK"].geometry.iloc[0].representative_point().coords[0]
    ia.annotate("Pakistan", (px, py), xytext=(px, py+3.3e6), fontsize=7.5, color="#12345a", ha="center", fontweight="bold",
                arrowprops=dict(arrowstyle="-", color="#12345a", lw=0.8))
    for s in ia.spines.values(): s.set_linewidth(1.2)

    # ---- Inset B: regional peaks vs Pakistan (control) – separate bars, no stacking ----
    lo_i, hi_i = T["peak"].idxmin(), T["peak"].idxmax()
    ib = ax.inset_axes([0.012, 0.395, 0.265, 0.30]); ib.set_zorder(40)
    ib.set_xticks([]); ib.set_yticks([]); ib.set_xlim(0, 1); ib.set_ylim(0, 1)
    for s_ in ib.spines.values(): s_.set_linewidth(1.2)
    ib.text(0.05, 0.94, "Control case: Pakistan", fontsize=9, fontweight="bold", va="top")
    ib.text(0.05, 0.84, "HIV prevalence, % of ages 15–49", fontsize=7.6, color=GREY, va="top")
    mx = 30.0
    for y_, val, col, lab in [(0.62, T.loc[hi_i, "peak"], "#800026", f"Highest regional peak: {T.loc[hi_i,'name']} {T.loc[hi_i,'peak']:.1f} %"),
                              (0.44, T.loc[lo_i, "peak"], "#fd8d3c", f"Lowest regional peak: {T.loc[lo_i,'name']} {T.loc[lo_i,'peak']:.1f} %"),
                              (0.26, PAK["prev"], "#2b6cb0", f"Pakistan: {PAK['prev']} %  ({PAK['prev_year']} estimate, not a peak)")]:
        ib.add_patch(Rectangle((0.05, y_-0.06), 0.9*(val/mx), 0.06, fc=col, ec=INK, lw=.6))
        ib.text(0.05, y_+0.012, lab, fontsize=7.8, va="bottom", fontweight="bold")
    ib.text(0.05, 0.04, f"Life expectancy 2024: Pakistan {PAK['le2024']} yrs\n(Botswana 69.3 · Zimbabwe 63.1)", fontsize=7.8, va="bottom", linespacing=1.35)

    finish(fig, ax, geom,
           "Data: World Bank WDI SH.DYN.AIDS.ZS (UNAIDS estimates, July 2025 round); Pakistan: workbook sheets 1 & 4.\n"
           "Provenance of every mapped value: data/processed/map_values.csv (workbook sheets 1, 2, 4 + values transcribed from the first map run).\nGeographic argument after de Blij: shared exposure, divergent outcomes.")
    save(fig, "Map1_AIDS_Belt"); plt.close(fig)


def map2():
    """Map 2: 2001 shock."""
    E2 = [40, 44, 48, 52, 56, 60]
    C2 = ["#99000d", "#cb181d", "#fb6a4a", "#fcae91", "#fee5d9"]    # dark red = lowest life expectancy

    fig, ax, geom = new_map(
        "Map 2 · Pandemic shock: the 2001 mortality collapse",
        "Life expectancy at birth in 2001 (shading) and years lost since 1990 (circles).\n"
        "Zimbabwe lost 13.8 years against Botswana’s 7.9 (1.75×). 2001 is the shared trough of these two only; other countries bottomed in other years.")
    draw_base(ax, atl=(5.5, -11, 90))
    paint(ax, T["le2001"].to_dict(), E2, C2)
    outline_focus(ax)

    SYM = 62          # marker area per year lost (pt²)
    for iso in CORE:
        d = T.loc[iso, "drop"]; le01 = T.loc[iso, "le2001"]
        has = pd.notna(d) and d > 0                      # circles only where life expectancy actually fell
        dtxt = (f"−{d:.1f} yrs" if has else (f"+{-d:.1f} yrs (gain)" if pd.notna(d) else ""))
        lab = f"{T.loc[iso,'name'].upper()}\n{le01:.1f} yrs" if pd.notna(le01) else f"{T.loc[iso,'name'].upper()}\nno data"
        if iso in EXT:
            x, y = leader(ax, iso)
            r = (d*SYM)**.5*4500 if has else 0
            if has: ax.scatter([x+90000], [y], s=d*SYM, fc=NAVY, ec="white", lw=1, alpha=.88, zorder=22)
            text_halo(ax, x+190000+r, y, lab+("\n"+dtxt if dtxt else ""), fontsize=8, ha="left", va="center", fontweight="bold")
            continue
        x, y = anchor(iso); big = iso in FOCUS
        text_halo(ax, x, y+210000, lab, fontsize=10.5 if big else 8.2, ha="center", va="bottom", fontweight="bold", color=NAVY if big else INK)
        if has:
            ax.scatter([x], [y], s=d*SYM, fc=NAVY, ec="white", lw=1.2, alpha=.88, zorder=22)
            text_halo(ax, x, y-(d*SYM)**.5*6500-40000, dtxt, fontsize=10 if big else 8, ha="center", va="top", fontweight="bold", color=NAVY)
        elif dtxt:
            text_halo(ax, x+300000, y-60000, dtxt, fontsize=8, ha="center", va="top", fontweight="bold", color=GREY)

    # Callouts: peak AIDS-death rate (UNAIDS 2025 round, sheet 3c)
    bw, zw = HARD["DEATH_RATE_PEAK"]["BWA"], HARD["DEATH_RATE_PEAK"]["ZWE"]
    panel(ax, 0.008, 0.29, 0.225, 0.205, "BOTSWANA", [
        f"Life expectancy 1990 → 2001: 60.1 → 52.2 yrs (−7.9)",
        f"Peak AIDS deaths: {bw[0]} per 1,000 people living with HIV ({bw[1]})"], "#b2182b", wrap=27, fs=9)
    callout_arrow(ax, "BWA", 0.233, 0.43, "#b2182b", rad=-0.12, target=(21.3, -21.6))
    panel(ax, 0.69, 0.012, 0.30, 0.175, "ZIMBABWE", [
        f"Life expectancy 1990 → 2001: 58.3 → 44.5 yrs (−13.8)",
        f"Peak AIDS deaths: {zw[0]} per 1,000 people living with HIV ({zw[1]}, tied years)"], "#67000d", wrap=40, fs=9)
    callout_arrow(ax, "ZWE", 0.705, 0.187, "#67000d", rad=0.0, target=(31.0, -20.9))

    # legends
    legend_box(ax, [0.012, 0.012, 0.215, 0.14], "Life expectancy at birth,\n2001 (years)", C2, [f"{E2[i]}–{E2[i+1]}" for i in range(5)])
    # symbol legend
    sl = ax.inset_axes([0.012, 0.16, 0.215, 0.12]); sl.set_zorder(40); sl.set_xticks([]); sl.set_yticks([]); sl.set_xlim(0, 1); sl.set_ylim(0, 1)
    for s_ in sl.spines.values(): s_.set_linewidth(1.2)
    sl.text(0.06, 0.93, "Life expectancy lost,\n1990 → 2001 (years)", fontsize=8.6, fontweight="bold", va="top", linespacing=1.2)
    for i, v in enumerate([4, 8, 14]):
        sl.scatter([0.18 + i*0.30], [0.30], s=v*SYM, fc=NAVY, ec="white", alpha=.88); sl.text(0.18+i*0.30, 0.04, f"{v}", ha="center", fontsize=8.5)

    finish(fig, ax, geom,
           "Data: World Bank SP.DYN.LE00.IN (UN WPP, modelled); Botswana/Zimbabwe from workbook sheet 1; deaths per 1,000 PLHIV from sheet 3c (UNAIDS 2025 round).\n"
           "Dark red = lowest life expectancy. Circle area ∝ years lost 1990→2001; Mozambique rose (+5.9) and Zambia barely moved because 1990 baselines differ.")
    save(fig, "Map2_Pandemic_Shock"); plt.close(fig)


def map3():
    """Map 3: divergent recovery."""
    E3 = [52, 56, 60, 64, 68, 72]
    C3 = ["#edf8fb", "#b2e2e2", "#66c2a4", "#2ca25f", "#006d2c"]    # BuGn: darker = higher 2024 life expectancy

    fig, ax, geom = new_map(
        "Map 3 · Divergent recovery, 2001–2024",
        "Life expectancy at birth in 2024 (shading) and the year each country regained its 1990 level.\n"
        "Botswana regained its 1990 level three years sooner and led by 6.2 years in 2024 (69.3 vs 63.1); governance context is documented history, not proven cause.")
    draw_base(ax, atl=(5.5, -9, 90))
    paint(ax, T["le2024"].to_dict(), E3, C3)
    outline_focus(ax)

    for iso in CORE:
        le24 = T.loc[iso, "le2024"]; r90 = T.loc[iso, "r90"]; big = iso in FOCUS
        head = T.loc[iso, "name"].upper()
        line2 = f"{le24:.1f} yrs (2024)" if pd.notna(le24) else "no data"
        st = T.loc[iso, "regain_1990_status"]
        line3 = (f"1990 LE regained: {int(r90)}" if st == "regained"
                 else "never fell below 1990 level" if st == "never_below_1990" else "1990 level not regained")
        if iso == "BWA":
            txt = f"{head}\n{line2}\n1990 LE regained: 2012\npre-AIDS peak: 2016"
        elif iso == "ZWE":
            txt = f"{head}\n{line2}\n1990 LE regained: 2015\npre-AIDS peak: 2019"
        else:
            txt = f"{head}\n{line2}\n{line3}"
        if iso in EXT:
            x, y = leader(ax, iso); text_halo(ax, x, y, txt, fontsize=7.8, ha="left", va="center", fontweight="bold")
        else:
            x, y = anchor(iso)
            text_halo(ax, x, y, txt, fontsize=7.3 if big else 6.8, ha="center", va="center", fontweight="bold", color=INK, linespacing=1.2)

    # Governance panels: Atlantic (Botswana) and Indian Ocean (Zimbabwe)
    panel(ax, 0.008, 0.33, 0.225, 0.385, "BOTSWANA · state-led", [
        "Free national ART programme (Masa) launched 2002, with the ACHAP partnership.",
        "Government paid 78.5% of health spending ($881 PPP per capita, 2019).",
        "34.4 nurses per 10,000 people.",
        "AIDS deaths fell to 19.1 per 1,000 PLHIV by 2010 (10.6 in 2024).",
        "Regained 1990 life expectancy in 2012; pre-AIDS peak in 2016."], "#006d2c", wrap=28, fs=9)
    callout_arrow(ax, "BWA", 0.233, 0.345, "#006d2c", rad=-0.04, target=(21.6, -22.6))
    panel(ax, 0.62, 0.012, 0.37, 0.225, "ZIMBABWE · crisis-constrained", [
        "National ART programme began April 2004, during economic contraction and hyperinflation.",
        "Government paid 17.6% of health spending ($37 PPP per capita); donors funded 80–95% of HIV spending.",
        "19.4 nurses per 10,000 people.",
        "AIDS deaths 53.6 per 1,000 PLHIV in 2010 (13.1 in 2024); fastest life-expectancy gains came 2008–14.",
        "Regained 1990 life expectancy in 2015; pre-AIDS peak in 2019."], "#7a4a00", wrap=60, fs=8.2)
    callout_arrow(ax, "ZWE", 0.645, 0.237, "#7a4a00", rad=0.0, target=(31.0, -20.9))

    legend_box(ax, [0.012, 0.012, 0.215, 0.135], "Life expectancy,\n2024 (years)", C3, [f"{E3[i]}–{E3[i+1]}" for i in range(5)])

    finish(fig, ax, geom,
           "Data: World Bank SP.DYN.LE00.IN; Botswana/Zimbabwe milestones from workbook sheet 1; governance indicators from sheets 5 & 6 (WHO GHED mirror, 2019; UNICEF 2024; WHO NHWA).\n"
           "Associations and documented history — with n = 2 and modelled data, the maps cannot isolate any single cause. Nurse densities pool 2013–18 profiles.")
    save(fig, "Map3_Governance_Recovery"); plt.close(fig)


def main():
    map1(); map2(); map3()


if __name__ == "__main__":
    main()
