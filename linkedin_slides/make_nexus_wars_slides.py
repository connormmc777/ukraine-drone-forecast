"""
The Nexus Wars analogy, tested against the data.

    python3 linkedin_slides/make_nexus_wars_slides.py

Writes 65_nexus_lane.png and 66_who_is_adapting.png (1200x1500, house style).

Nexus Wars (SC2 custom map): one lane, two nexuses. You never control a unit.
You buy production and income; units auto-spawn, auto-walk, auto-fight. All the
play is in composition and the econ/army split. The wave meets wherever the two
builds balance, and that meeting point drifts toward whoever is losing.

The claim tested here is whether the strategic air war has that shape, and if
so which player is actually reacting. Two signatures separate a scripted build
order from a reactive one:

  * a build order is monotonic -- it executes what was tooled months ago
  * a reactive player oscillates -- probes, overshoots, corrects

and, net of composition:

  * residual = observed intercept rate - what the propeller/jet mix alone
    predicts. Rising residual = the defence is beating its own mix, i.e.
    learning. Flat or falling = it is just riding the mix.

Data: pages/9_Jet_Leakage.py (WEEKLY), data/observations.csv,
data/daily_totals.csv. See analysis/model_diagnostics.py.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).parent

BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
GRID = "#dedcd4"
ATK = "#c25a1f"      # the attacking wave
DEF = "#14916a"      # the defence
JET = "#8a52a8"      # jet units
ACCENT = "#8b1a2b"
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

# (intercept %, jet share %) by week, Apr 6 -> Nov 9 2026
W = [(92, 0), (91, 0), (92, 2), (91, 3), (91, 5), (90, 8), (90, 10), (89, 12),
     (88, 15), (87, 18), (86, 22), (85, 26), (84, 30), (82, 34), (81, 38),
     (80, 42), (79, 46), (77, 50), (76, 54), (74, 58), (73, 62), (72, 65),
     (71, 68), (70, 70), (69, 72), (68, 74), (67, 76), (66, 78), (66, 79),
     (67, 79), (68, 79), (69, 80)]
IC = np.array([w[0] for w in W], float)
JS = np.array([w[1] for w in W], float)
PEN = 100 - IC                     # % of the wave that reaches the nexus
RESID = IC - (JS / 100 * 0.60 + (1 - JS / 100) * 0.89) * 100

plt.rcParams.update({"font.family": "Lato", "axes.unicode_minus": False})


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


# ------------------------------------------------------------------ slide 65
def slide_lane():
    fig = new_slide()
    chrome(fig, "nexus wars, one lane", "The creep line\nis the intercept rate",
           hsize=35, hy=0.900)

    fig.text(0.065, 0.780,
             "In Nexus Wars you never touch a unit. You buy production, the wave\n"
             "walks itself, and the meeting point drifts toward whoever is losing.\n"
             "Strategic drone war has the same shape — and the same one lane.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.6)

    # ---- the lane ----
    ax = fig.add_axes([0.175, 0.395, 0.745, 0.300])
    ax.set_facecolor(BG)
    t = np.arange(len(PEN))
    ax.fill_between(t, 0, PEN, color=ATK, alpha=0.88, zorder=3)
    ax.fill_between(t, PEN, 100, color=DEF, alpha=0.16, zorder=2)
    ax.plot(t, PEN, color=ATK, lw=2.2, zorder=4)

    ax.set_ylim(0, 100)
    ax.set_xlim(0, len(PEN) - 1)
    ax.invert_yaxis()
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["Russia's nexus", "25%", "halfway", "75%",
                        "Ukraine's nexus"])
    ax.set_xticks([0, 8, 17, 26, 31])
    ax.set_xticklabels(["Apr", "Jun", "Aug", "Oct", "Nov"])
    ax.grid(True, axis="y", color=GRID, lw=0.9)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9.5)

    ax.annotate(f"{PEN[0]:.0f}% of the wave\ngets through", xy=(0.6, PEN[0]),
                xytext=(1.4, 26), color=ATK, fontsize=10.5, fontweight="bold",
                va="center", linespacing=1.4,
                arrowprops=dict(arrowstyle="-", color=ATK, lw=1.1, alpha=0.6))
    ax.annotate(f"{PEN[-1]:.0f}%", xy=(len(PEN) - 1, PEN[-1]),
                xytext=(-8, 24), textcoords="offset points", color=BG,
                fontsize=15, fontweight="bold", ha="right", va="center")
    ax.text(16, 72, "held by the defence", fontsize=11, color="#0e6b4c",
            fontweight="bold", ha="center", alpha=0.9)

    fig.text(0.065, 0.352,
             "The line has moved almost four lengths down the lane since April —\n"
             "8% of the wave arriving, now 31% — while the wave itself got smaller.",
             fontsize=12.4, color=INK2, va="top", linespacing=1.6)

    # ---- the mapping ----
    card(fig, 0.065, 0.082, 0.87, 0.205)
    fig.text(0.095, 0.268, "THE MAPPING HOLDS FURTHER THAN IT SHOULD",
             fontsize=10.5, fontweight="bold", color=ACCENT, va="top")
    pairs = [("one lane, no flanking",
              "93% of drones land inside 300 km of the front"),
             ("you never control a unit",
              "Shahed-class is fire-and-forget; no micro exists"),
             ("you buy production, not units",
              "~3,000 airframes a month, not sorties"),
             ("income vs army split",
              "launch budget vs interceptor stockpile"),
             ("the wave meets where builds balance",
              "the intercept rate IS the meeting point")]
    y = 0.232
    for a, b in pairs:
        fig.text(0.095, y, a, fontsize=11.3, color=INK, va="top",
                 fontweight="bold")
        fig.text(0.495, y, b, fontsize=11.3, color=INK2, va="top")
        y -= 0.031
    save(fig, "65_nexus_lane.png")


# ------------------------------------------------------------------ slide 66
def slide_adapting():
    fig = new_slide()
    chrome(fig, "two build orders, one learner",
           "Nobody was adapting\nuntil September", hsize=35, hy=0.900)

    fig.text(0.065, 0.782,
             "A scripted build order is monotonic — it executes what was tooled\n"
             "months ago. A reacting player oscillates: probes, overshoots,\n"
             "corrects. The two leave different fingerprints.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.6)

    card(fig, 0.065, 0.596, 0.87, 0.098)
    fig.text(0.095, 0.678, "SIGN REVERSALS IN 31 WEEKLY STEPS",
             fontsize=10, fontweight="bold", color=MUT, va="top")
    fig.text(0.098, 0.645, "0", fontsize=30, fontweight="bold", color=JET,
             va="top")
    fig.text(0.155, 0.641, "Russia's jet build.  Never once reversed.\n"
                           "That is a production pipeline, not a decision.",
             fontsize=11.5, color=INK2, va="top", linespacing=1.5)

    # ---- residual chart ----
    ax = fig.add_axes([0.125, 0.310, 0.795, 0.250])
    ax.set_facecolor(BG)
    t = np.arange(len(RESID))
    split = len(RESID) - 8
    ax.axhline(RESID[:split].mean(), color=MUT, lw=1.0, ls=":", zorder=2)
    ax.plot(t[:split + 1], RESID[:split + 1], color=MUT, lw=2.4, zorder=4)
    ax.plot(t[split:], RESID[split:], color=DEF, lw=3.0, zorder=5)
    ax.scatter([t[-1]], [RESID[-1]], s=70, color=DEF, zorder=6, ec=BG, lw=2)

    ax.axvspan(split, len(RESID) - 1, color=DEF, alpha=0.10, zorder=0)
    ax.set_xlim(0, len(RESID) - 1)
    ax.set_xticks([0, 8, 17, 26, 31])
    ax.set_xticklabels(["Apr", "Jun", "Aug", "Oct", "Nov"])
    ax.set_ylabel("doing better than the mix\npredicts  (points)", color=INK2,
                  fontsize=10.5, linespacing=1.4)
    ax.grid(True, axis="y", color=GRID, lw=0.9)
    ax.set_axisbelow(True)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=9.5)

    ax.annotate("24 weeks riding the mix down\n−0.06 pts/week",
                xy=(11, RESID[11]), xytext=(2.0, 0.55), color="#6d6c66",
                fontsize=10.5, fontweight="bold", va="center", linespacing=1.4)
    ax.annotate("the counter arrives\n+0.31 pts/week",
                xy=(len(RESID) - 2, RESID[-2]), xytext=(17.5, 3.5),
                color="#0e6b4c", fontsize=11, fontweight="bold",
                va="center", linespacing=1.4,
                arrowprops=dict(arrowstyle="-", color=DEF, lw=1.2, alpha=0.7))

    fig.text(0.065, 0.268,
             "Net of composition, Ukraine lost ground for 24 weeks, then turned.\n"
             "Since September the intercept rate has climbed 66→69% while the jet\n"
             "share kept rising 72→80%. Beating a harder mix is the real signal.",
             fontsize=12.4, color=INK2, va="top", linespacing=1.6)

    card(fig, 0.065, 0.082, 0.87, 0.100)
    fig.text(0.5, 0.165,
             "Russia played a build order. Ukraine is the only one adapting.",
             fontsize=14.5, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.124,
             "It just took six months to buy the counter.",
             fontsize=14.5, fontweight="bold", color=ACCENT, ha="center",
             va="top")
    save(fig, "66_who_is_adapting.png")


if __name__ == "__main__":
    slide_lane()
    slide_adapting()
