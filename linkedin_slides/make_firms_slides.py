"""
Thermal Signature — FIRMS as an independent spatial check.

    python3 linkedin_slides/make_firms_slides.py

Writes 67_thermal_confound.png, 68_thermal_bar.png and 69_thermal_rule.png
(1200x1500, house style).

Every number on these slides is either measured from this repository's own
data or labelled as pending. Specifically:

  * the deployed allocation's skill (Pearson 0.637 / Spearman 0.801 against
    779 oblast-day records, 5,055 drones, 5 May - 7 Jul 2026) is computed
    live at render time from data/observations.csv and
    data/updated_forecast.csv -- it is not hard-coded;
  * the distance-bias ratios come from concepts/model-diagnostics.md;
  * the FIRMS side is deliberately blank, because no MAP_KEY has been used
    yet. Nothing on these slides invents a thermal measurement.

Method: concepts/thermal-signature.md
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).parent
DATA = HERE.parent / "drone_app" / "data"

BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
GRID = "#dedcd4"
FIRE = "#c25a1f"      # thermal / the new signal
MODEL = "#2a78d6"     # the deployed allocation
ACCENT = "#8b1a2b"
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

plt.rcParams.update({"font.family": "Lato", "axes.unicode_minus": False})


def model_skill() -> dict:
    """The bar FIRMS has to clear, measured from the repo at render time."""
    obs = pd.read_csv(DATA / "observations.csv", parse_dates=["observation_date"])
    mod = pd.read_csv(DATA / "updated_forecast.csv")
    o = obs.groupby("oblast")["observed_drones"].sum()
    m = mod.groupby("oblast")["share"].sum()
    j = pd.concat([o, m], axis=1, join="inner").dropna()
    return {
        "pearson": float(j.corr().iloc[0, 1]),
        "spearman": float(j.corr(method="spearman").iloc[0, 1]),
        "oblasts": int(len(j)),
        "records": int(len(obs)),
        "drones": int(obs["observed_drones"].sum()),
        "lo": obs["observation_date"].min().date(),
        "hi": obs["observation_date"].max().date(),
    }


def new_slide():
    fig = plt.figure(figsize=(8, 10), dpi=150)
    fig.patch.set_facecolor(BG)
    return fig


def chrome(fig, eyebrow, headline, hsize=34, hy=0.905):
    fig.text(0.065, 0.955, eyebrow.upper(), fontsize=11.5, fontweight="bold",
             color="#5b6472")
    fig.text(0.065, hy, headline, fontsize=hsize, fontweight="bold",
             color=INK, va="top", linespacing=1.22)
    fig.text(0.5, 0.030, FOOT, fontsize=9, color=MUT, ha="center")


def card(fig, x, y, w, h, fc=CARD):
    fig.patches.append(FancyBboxPatch(
        (x, y), w, h, transform=fig.transFigure, facecolor=fc, edgecolor="none",
        boxstyle="round,pad=0.012,rounding_size=0.018", zorder=0))


def save(fig, name):
    out = HERE / name
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    print("wrote", out.name)


# ------------------------------------------------------------------ slide 67
def slide_confound():
    fig = new_slide()
    chrome(fig, "firms over donbas", "Most of the heat\nis not the war",
           hsize=35, hy=0.900)

    fig.text(0.065, 0.782,
             "Satellites see fires, not strikes. Eastern Ukraine is farmland\n"
             "and heavy industry at once — so a raw detection count over\n"
             "Donetsk measures the harvest calendar and the steel industry.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.6)

    card(fig, 0.065, 0.500, 0.87, 0.208)
    fig.text(0.095, 0.690, "WHAT LIGHTS UP A PIXEL OVER DONBAS",
             fontsize=10.5, fontweight="bold", color=ACCENT, va="top")
    rows = [("Stubble burning", "spring and late summer, enormous, seasonal"),
            ("Coke and steel", "permanent hot pixels, same place every pass"),
            ("Gas flares, slag heaps", "burn continuously, never an event"),
            ("Wildfire", "hot, dry, and worst in exactly the war months"),
            ("Strike ignitions", "the one class anybody wants to count")]
    y = 0.652
    for a, b in rows:
        is_last = a == "Strike ignitions"
        fig.text(0.095, y, a, fontsize=11.3, va="top", fontweight="bold",
                 color=FIRE if is_last else INK)
        fig.text(0.445, y, b, fontsize=11.3, color=INK2, va="top")
        y -= 0.034

    fig.text(0.065, 0.470,
             "Three corrections, applied in this order:",
             fontsize=12.4, color=INK, va="top", fontweight="bold")

    steps = [("1", "Mask persistent sources",
              "any ~1 km cell lit in 6+ months of 2017–21 is\n"
              "a factory, not an event — dropped from both sides"),
             ("2", "Keep the night pass only",
              "farm burning is daytime work; munition fires burn\n"
              "through the night. Costs half the observations"),
             ("3", "Subtract the pre-war normal",
              "per oblast, per week of the year, 2017–21 mean —\n"
              "so a normal April nets to about zero")]
    y = 0.420
    for n, head, body in steps:
        fig.text(0.072, y, n, fontsize=20, fontweight="bold", color=FIRE,
                 va="top")
        fig.text(0.125, y + 0.002, head, fontsize=12.6, fontweight="bold",
                 color=INK, va="top")
        fig.text(0.125, y - 0.030, body, fontsize=11.2, color=INK2,
                 va="top", linespacing=1.5)
        y -= 0.098

    card(fig, 0.065, 0.082, 0.87, 0.068)
    fig.text(0.5, 0.133,
             "None of the three is enough on its own.",
             fontsize=14, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.104,
             "The limits are published with the method.",
             fontsize=13, color=ACCENT, ha="center", va="top")
    save(fig, "67_thermal_confound.png")


# ------------------------------------------------------------------ slide 68
def slide_bar(sk: dict):
    fig = new_slide()
    chrome(fig, "the bar it has to clear",
           "My own model scores\n0.80 on where", hsize=35, hy=0.900)

    fig.text(0.065, 0.776,
             f"Measured against {sk['records']} oblast-day records — "
             f"{sk['drones']:,} drones,\n"
             f"{sk['lo']} to {sk['hi']}, {sk['oblasts']} oblasts. This is the "
             f"number a new\nspatial signal has to beat to be worth wiring in.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.6)

    ax = fig.add_axes([0.175, 0.512, 0.725, 0.196])
    ax.set_facecolor(BG)
    labels = ["Spearman\n(rank)", "Pearson\n(level)"]
    vals = [sk["spearman"], sk["pearson"]]
    ax.barh(labels, vals, color=MODEL, height=0.52)
    for i, v in enumerate(vals):
        ax.text(v + 0.015, i, f"{v:.3f}", va="center", fontsize=15,
                fontweight="bold", color=MODEL)
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.grid(True, axis="x", color=GRID, lw=0.9)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=10)
    ax.set_xlabel("correlation with where drones actually landed", color=INK2,
                  fontsize=10.5)

    fig.text(0.065, 0.448,
             "Read the rank figure. The level figure is carried by Kyiv City\n"
             "and Kharkiv, which are extreme on both axes.",
             fontsize=12.0, color=INK2, va="top", linespacing=1.6)

    card(fig, 0.065, 0.196, 0.87, 0.180)
    fig.text(0.095, 0.360, "AND WHERE IT GOES WRONG",
             fontsize=10.5, fontweight="bold", color=ACCENT, va="top")
    fig.text(0.095, 0.330,
             "The error is not noise. It grows with distance from the border:",
             fontsize=11.3, color=INK2, va="top")
    bias = [("Lviv", "900 km", "40× too high"),
            ("Kyiv City", "280 km", "4× too high"),
            ("Sumy", "25 km", "3× too low")]
    y = 0.292
    for ob, km, err in bias:
        fig.text(0.105, y, ob, fontsize=11.6, fontweight="bold", color=INK,
                 va="top")
        fig.text(0.300, y, km, fontsize=11.6, color=MUT, va="top")
        fig.text(0.450, y, err, fontsize=11.6, fontweight="bold", color=FIRE,
                 va="top")
        y -= 0.034
    card(fig, 0.065, 0.082, 0.87, 0.068)
    fig.text(0.5, 0.133, "That thinness is the whole argument",
             fontsize=14, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.104, "for a second, independent opinion.",
             fontsize=13, color=ACCENT, ha="center", va="top")
    save(fig, "68_thermal_bar.png")


# ------------------------------------------------------------------ slide 69
def slide_rule(sk: dict):
    fig = new_slide()
    chrome(fig, "pre-registered", "The threshold,\npublished first",
           hsize=35, hy=0.900)

    fig.text(0.065, 0.780,
             "There are enough knobs here — mask threshold, confidence floor,\n"
             "night filter, baseline years — to manufacture almost any answer\n"
             "after the fact. So the decision rule goes out before the result.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.6)

    bands = [(f"Rank > {sk['spearman']:.2f}",
              "Beats the deployed allocation.",
              "Blend it in as a spatial term, weight by leave-one-out.",
              FIRE),
             (f"{0.60:.2f} – {sk['spearman']:.2f}",
              "Informative, not better.",
              "Keep as a monitoring series. Do not touch the allocation.",
              MUT),
             ("Below 0.60",
              "The confounds won.",
              "Publish the negative result. Do not wire it in.",
              INK2)]
    y = 0.690
    for band, verdict, action, col in bands:
        card(fig, 0.065, y - 0.118, 0.87, 0.118)
        fig.text(0.095, y - 0.010, band, fontsize=17, fontweight="bold",
                 color=col, va="top")
        fig.text(0.095, y - 0.052, verdict, fontsize=12.6, fontweight="bold",
                 color=INK, va="top")
        fig.text(0.095, y - 0.082, action, fontsize=11.4, color=INK2,
                 va="top")
        y -= 0.138

    fig.text(0.065, 0.264,
             "What FIRMS cannot do, stated plainly:",
             fontsize=12.4, color=INK, va="top", fontweight="bold")
    fig.text(0.065, 0.228,
             "Fires follow strikes. This is a lagging indicator and it feeds\n"
             "nothing that forecasts volume. The only question on the table is\n"
             "whether it is informative about WHERE.",
             fontsize=11.8, color=INK2, va="top", linespacing=1.55)

    card(fig, 0.065, 0.082, 0.87, 0.068)
    fig.text(0.5, 0.133, "Pipeline built and self-tested.",
             fontsize=14, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.104, "The result is pending one free API key.",
             fontsize=13, color=ACCENT, ha="center", va="top")
    save(fig, "69_thermal_rule.png")


if __name__ == "__main__":
    sk = model_skill()
    print(f"measured from repo: pearson {sk['pearson']:.3f}, "
          f"spearman {sk['spearman']:.3f}, {sk['oblasts']} oblasts, "
          f"{sk['records']} records, {sk['drones']:,} drones")
    slide_confound()
    slide_bar(sk)
    slide_rule(sk)
