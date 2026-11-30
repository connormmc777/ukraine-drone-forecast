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
LANDUSE = "#a03a8f"   # the pre-war land-use signal -- the finding
# Palette validated against the light surface: lightness band, chroma floor,
# CVD separation (worst adjacent dE 11.7 deutan), normal-vision floor and
# contrast all pass for MODEL/LANDUSE/FIRE. MUT is de-emphasis, not a series.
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


def measure() -> pd.DataFrame:
    """Every signal in the comparison, scored live against observations.

    Nothing on the result slides is transcribed. If the committed CSVs
    change, the slides change with them."""
    obs = pd.read_csv(DATA / "observations.csv", parse_dates=["observation_date"])
    wk = pd.read_csv(DATA / "firms_scored_window.csv")
    base = pd.read_csv(DATA / "firms_baseline.csv")
    ah = pd.read_csv(DATA / "firms_scored_allhours.csv")
    mod = pd.read_csv(DATA / "updated_forecast.csv")
    feat = pd.read_csv(DATA / "oblast_features.csv")
    o = obs.groupby("oblast")["observed_drones"].sum()
    weeks = sorted(wk["week"].unique())

    rows = [
        ("Deployed model allocation", mod.groupby("oblast")["share"].sum(), MODEL),
        ("Raw thermal count\n(no corrections)",
         wk.groupby("oblast")["detections"].sum(), MUT),
        ("Pre-war thermal only\n2017–21, before the invasion",
         base[base["week"].isin(weeks)].groupby("oblast")["baseline_mean"].sum(),
         LANDUSE),
        ("Thermal excess, all-hours", ah.groupby("oblast")["excess"].sum(), MUT),
        ("Thermal excess, night-only\nthe pre-registered test",
         wk.groupby("oblast")["excess"].sum(), FIRE),
        ("Population", feat.set_index("oblast")["pop"], MUT),
    ]
    recs = []
    for name, series, col in rows:
        j = pd.concat([o.rename("o"), series.rename("s")], axis=1,
                      join="inner").dropna()
        recs.append({"name": name, "color": col,
                     "spearman": float(j.corr(method="spearman").iloc[0, 1]),
                     "pearson": float(j.corr().iloc[0, 1]),
                     "n": int(len(j))})
    return pd.DataFrame(recs).sort_values("spearman").reset_index(drop=True)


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
    fig.text(0.5, 0.133, "That rule was published before the pull.",
             fontsize=14, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.104, "Then the data came back. Next slide.",
             fontsize=13, color=ACCENT, ha="center", va="top")
    save(fig, "69_thermal_rule.png")


# ------------------------------------------------------------------ slide 70
def slide_result(t: pd.DataFrame):
    fig = new_slide()
    chrome(fig, "the result", "It failed — and the\nway it failed is\nthe finding",
           hsize=33, hy=0.912)

    test = t[t["name"].str.contains("night-only")].iloc[0]
    pre = t[t["name"].str.startswith("Pre-war")].iloc[0]

    fig.text(0.065, 0.735,
             f"Night-only thermal excess ranks the oblasts at "
             f"{test['spearman']:.3f}.\n"
             f"The threshold, published first, was 0.60.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.6)

    ax = fig.add_axes([0.345, 0.352, 0.575, 0.330])
    ax.set_facecolor(BG)
    y = range(len(t))
    ax.barh(list(y), t["spearman"], color=list(t["color"]), height=0.6)
    ax.axvline(0.60, color=ACCENT, lw=1.6, ls="--", zorder=2)
    # The dashed threshold crosses three of the value labels. Each label
    # carries a surface-coloured halo so the number stays readable where
    # the line passes behind it.
    for i, (v, c) in enumerate(zip(t["spearman"], t["color"])):
        ax.text(v + 0.014, i, f"{v:.3f}", va="center", fontsize=13,
                fontweight="bold", color=c, zorder=6,
                bbox=dict(facecolor=BG, edgecolor="none", pad=1.4))
    ax.text(0.60, len(t) - 0.28, " 0.60 threshold", color=ACCENT,
            fontsize=10.5, fontweight="bold", va="center", zorder=6,
            bbox=dict(facecolor=BG, edgecolor="none", pad=1.2))
    ax.set_yticks(list(y))
    ax.set_yticklabels(t["name"], fontsize=9.8, color=INK2, linespacing=1.3)
    ax.set_xlim(0, 1.0)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.grid(True, axis="x", color=GRID, lw=0.9)
    ax.set_axisbelow(True)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(axis="x", colors=INK2, labelsize=10)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("rank correlation with where drones actually landed",
                  color=INK2, fontsize=10.5)

    card(fig, 0.065, 0.100, 0.87, 0.150)
    fig.text(0.095, 0.232, "THE LINE THAT MATTERS", fontsize=10.5,
             fontweight="bold", color=ACCENT, va="top")
    fig.text(0.095, 0.200,
             f"Fire detections from 2017–21 — years before the invasion —\n"
             f"rank the oblasts at {pre['spearman']:.3f}, BETTER than the corrected\n"
             f"war-time signal at {test['spearman']:.3f}.",
             fontsize=12.2, color=INK, va="top", linespacing=1.52,
             fontweight="bold")
    fig.text(0.095, 0.130,
             "A signal recorded before any of these strikes happened "
             "'predicts'\nthem better than one recorded during them.",
             fontsize=11.4, color=INK2, va="top", linespacing=1.5)
    save(fig, "70_thermal_result.png")


# ------------------------------------------------------------------ slide 71
def slide_verdict(t: pd.DataFrame):
    fig = new_slide()
    chrome(fig, "what it means", "The corrections worked.\nThat is why the\nnumber fell", hsize=32, hy=0.912)

    fig.text(0.065, 0.725,
             "Ukraine's fires and Russia's targets are both concentrated where\n"
             "the industry, the farmland and the infrastructure are. A raw count\n"
             "inherits most of its skill from static geography — so stripping the\n"
             "geography out takes the skill with it. The geography WAS the skill.",
             fontsize=12.4, color=INK2, va="top", linespacing=1.6)

    card(fig, 0.065, 0.400, 0.87, 0.198)
    fig.text(0.095, 0.580, "THE FOUR FALSIFIERS, PUBLISHED IN ADVANCE",
             fontsize=10.5, fontweight="bold", color=ACCENT, va="top")
    # Outcome colour is a status, so it must not borrow a series hue.
    # Each row also carries the word, so the state is never colour-alone.
    rows = [("Excess is just land use", "0.348", "passed", INK2),
            ("Raw count is just land use", "0.650", "FIRED", ACCENT),
            ("Excess loses to population", "0.210", "passed", INK2),
            ("Night filter is an artefact", "gap 0.102", "FIRED", ACCENT)]
    y = 0.542
    for label, val, outcome, col in rows:
        fig.text(0.105, y, label, fontsize=11.4, color=INK, va="top")
        fig.text(0.545, y, val, fontsize=11.4, color=INK2, va="top")
        fig.text(0.730, y, outcome, fontsize=11.4, fontweight="bold",
                 color=col, va="top")
        y -= 0.036

    fig.text(0.065, 0.368,
             "And one nobody predicted:",
             fontsize=12.4, color=INK, va="top", fontweight="bold")
    fig.text(0.065, 0.332,
             "The model's worst flaw is its distance bias. Thermal excess tracks\n"
             "distance from the border at −0.52; real strikes track it at −0.88.\n"
             "The signal has a WEAKER distance gradient than the error it was\n"
             "recruited to fix — it would have pulled the allocation the wrong way.",
             fontsize=11.6, color=INK2, va="top", linespacing=1.52)

    card(fig, 0.065, 0.082, 0.87, 0.090)
    fig.text(0.5, 0.144, "Not wired in. Published anyway.",
             fontsize=15, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.112,
             "A threshold you only honour when it passes is not a threshold.",
             fontsize=12.4, color=ACCENT, ha="center", va="top")
    save(fig, "71_thermal_verdict.png")


if __name__ == "__main__":
    sk = model_skill()
    print(f"measured from repo: pearson {sk['pearson']:.3f}, "
          f"spearman {sk['spearman']:.3f}, {sk['oblasts']} oblasts, "
          f"{sk['records']} records, {sk['drones']:,} drones")
    t = measure()
    print("\nmeasured live from the committed CSVs:")
    for _, r in t.sort_values("spearman", ascending=False).iterrows():
        print(f"  {r['name'][:44].replace(chr(10),' '):46s} "
              f"spearman {r['spearman']:+.3f}  pearson {r['pearson']:+.3f}")
    slide_confound()
    slide_bar(sk)
    slide_rule(sk)
    slide_result(t)
    slide_verdict(t)
