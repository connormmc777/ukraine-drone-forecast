"""
How many deep jet-drone sorties? Estimating from sighting pairs.

    python3 linkedin_slides/make_jet_deep_slides.py

Writes 61_jet_deep_funnel.png, 62_deep_or_fast.png, 63_jet_magnification.png
(1200x1500, house style).

Launch volume and jet share for Oct-Nov 2026 are this project's own weekly
series (drone_app/pages/9_Jet_Leakage.py). Published jet-share estimates
disagree by a factor of six, so slide 63 brackets the whole range instead of
resting on one figure.

Speed / range figures are published bands and sources conflict:
  propeller Geran-2          ~180-185 km/h
  Geran-3 recorded cruise    ~300-350 km/h  (UA forces)
  Geran-3 intel flight speed ~550-600 km/h
  range                      ~600 km (IISS Jan 2026) to ~1,000 km (UA
                             reporting); 2,500 km appears in some
                             intelligence-sourced figures
Reporting also says the airframes sprint only on the terminal leg or over
known air defences, because top speed burns the fuel that buys reach.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).parent

BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
ACCENT = "#8b1a2b"
BLUE, YEL, GREEN, RED = "#2a78d6", "#eda100", "#1baf7a", "#e34948"
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

# ---- weekly series, Oct 2026 onward (launches, jet share %) ----
WEEKS = [("Oct 5", 710, 76), ("Oct 12", 700, 78), ("Oct 19", 680, 79),
         ("Oct 26", 660, 79), ("Nov 2", 640, 79), ("Nov 9", 620, 80)]

DEEP_LO, DEEP_HI = 0.15, 0.30   # share of jet sorties tasked past ~300 km
PAIR_LO, PAIR_HI = 0.05, 0.15   # share of deep transits yielding a timed pair
JUMP = 0.60                     # P(pair clears the 235 km/h line | jet)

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
    return out


# ------------------------------------------------------------------ slide 61
def slide_funnel():
    launches = sum(L for _, L, _ in WEEKS)
    jets = sum(L * s / 100 for _, L, s in WEEKS)
    deep = (jets * DEEP_LO, jets * DEEP_HI)
    pair = (deep[0] * PAIR_LO, deep[1] * PAIR_HI)
    jump = (pair[0] * JUMP, pair[1] * JUMP)

    fig = new_slide()
    chrome(fig, "six weeks, 5 oct - 15 nov 2026",
           "What a sighting pair\nis a sample of", hsize=36, hy=0.900)

    fig.text(0.065, 0.780,
             "Follow the launch count down to the handful of pairs anyone could\n"
             "actually time. Every step is a share, and every share is a guess.",
             fontsize=13, color=INK2, va="top", linespacing=1.62)

    stages = [
        ("Shahed-class launched", f"{launches:,}", launches, launches, MUT),
        ("jet airframes among them", f"{jets:,.0f}", jets, jets, BLUE),
        ("tasked deep (past ~300 km)", f"{deep[0]:,.0f}–{deep[1]:,.0f}",
         deep[0], deep[1], YEL),
        ("yield a usable timed pair", f"{pair[0]:,.0f}–{pair[1]:,.0f}",
         pair[0], pair[1], GREEN),
        ("that pair clears the line", f"{jump[0]:,.0f}–{jump[1]:,.0f}",
         jump[0], jump[1], ACCENT),
    ]

    ax = fig.add_axes([0.065, 0.315, 0.875, 0.395])
    ax.set_facecolor(BG)
    ax.set_xscale("log")
    ax.set_xlim(1, 6000)
    ax.set_ylim(-0.7, len(stages) - 0.3)
    ax.invert_yaxis()

    for i, (label, txt, lo, hi, col) in enumerate(stages):
        if lo == hi:
            ax.barh(i, lo - 1, left=1, height=0.46, color=col, alpha=0.80,
                    edgecolor="none")
        else:
            ax.barh(i, hi - 1, left=1, height=0.46, color=col, alpha=0.26,
                    edgecolor="none")
            ax.barh(i, hi - lo, left=lo, height=0.46, color=col, alpha=0.85,
                    edgecolor="none")
        ax.text(1.25, i - 0.40, label.upper(), fontsize=10.5,
                fontweight="bold", color=INK2, va="bottom")
        ax.text(hi * 1.22, i, txt, fontsize=15, fontweight="bold",
                color=INK, va="center", ha="left")

    ax.set_xticks([1, 10, 100, 1000])
    ax.set_xticklabels(["1", "10", "100", "1,000"])
    ax.set_xlabel("airframes over the six weeks  (log scale)",
                  color=INK2, fontsize=10)
    ax.set_yticks([])
    ax.grid(True, axis="x", alpha=0.14, color=MUT)
    for sp in ("top", "right", "left"):
        ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)

    fig.text(0.065, 0.252,
             "Roughly three thousand jet airframes flew. Between fourteen and\n"
             "eighty-five of them left a measurable jump. That is the sample.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.62)

    card(fig, 0.065, 0.082, 0.87, 0.090)
    fig.text(0.5, 0.157,
             f"2 to 14 jumping pairs a week, out of ~520 jet sorties.",
             fontsize=15, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.119,
             "You are not counting the raids. You are counting your luck.",
             fontsize=14, fontweight="bold", color=ACCENT, ha="center",
             va="top")
    return save(fig, "61_jet_deep_funnel.png")


# ------------------------------------------------------------------ slide 62
def slide_deep_or_fast():
    fig = new_slide()
    chrome(fig, "the constraint everyone skips",
           "Deep or fast.\nNot both.", hsize=40, hy=0.898)

    fig.text(0.065, 0.742,
             "Top speed burns the fuel that buys reach. Ukrainian forces record\n"
             "a cruise of 300–350 km/h; intelligence figures of 550–600 km/h\n"
             "describe a sprint the airframe cannot afford to hold.",
             fontsize=13, color=INK2, va="top", linespacing=1.62)

    ax = fig.add_axes([0.135, 0.385, 0.785, 0.248])
    ax.set_facecolor(BG)

    # two published anchors, interpolated between
    v = np.linspace(180, 600, 200)
    # reach falls off as speed rises; anchored at 325 -> 1.00 and 575 -> 0.45
    frac = np.clip(1.0 - 0.55 * (v - 325) / (575 - 325), 0.30, 1.35)
    ax.fill_between(v, 600 * frac, 1000 * frac, color=BLUE, alpha=0.18,
                    zorder=1)
    ax.plot(v, 1000 * frac, color=BLUE, lw=2.0, zorder=3)
    ax.plot(v, 600 * frac, color=BLUE, lw=1.6, ls="--", zorder=3)

    for depth, name, col, side in ((350, "Dnipro", MUT, "l"),
                                   (450, "Kyiv", INK2, "r"),
                                   (700, "Odesa", MUT, "r"),
                                   (1050, "Lviv", ACCENT, "r")):
        ax.axhline(depth, color=col, lw=1.0, ls=":", alpha=0.75, zorder=2)
        xx, ha = (598, "right") if side == "r" else (184, "left")
        ax.text(xx, depth + 16, name, fontsize=9, color=col,
                fontweight="bold", ha=ha, va="bottom")

    ax.axvspan(300, 350, color=GREEN, alpha=0.12, zorder=0)
    ax.axvspan(550, 600, color=RED, alpha=0.12, zorder=0)
    ax.text(325, 1355, "recorded cruise", fontsize=9, color="#0b6b4a",
            fontweight="bold", ha="center", va="top")
    ax.text(575, 1355, "sprint", fontsize=9, color="#9b2b2b",
            fontweight="bold", ha="center", va="top")

    ax.set_xlim(180, 600)
    ax.set_ylim(0, 1400)
    ax.set_xlabel("km/h held for the whole flight", color=INK2, fontsize=10)
    ax.set_ylabel("usable reach, km", color=INK2, fontsize=10)
    ax.grid(True, alpha=0.13, color=MUT)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)

    fig.text(0.065, 0.330,
             "Sprint the whole way and the reach collapses to 270–450 km —\n"
             "Kharkiv, Dnipro, Kyiv at a stretch, and nothing further west.\n"
             "Reporting is consistent on this: they accelerate on the terminal\n"
             "leg, or over air defences they already know about.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.62)

    card(fig, 0.065, 0.082, 0.87, 0.150)
    fig.text(0.095, 0.212, "WHAT THAT DOES TO THE JUMP TEST",
             fontsize=10.5, fontweight="bold", color=ACCENT, va="top")
    fig.text(0.095, 0.178,
             "A jump measured over a long deep-interior leg is the least\n"
             "likely place to find one, because that leg was flown at cruise.\n"
             "Look for jumps on short legs close to the target — which is also\n"
             "where observers are densest. Same test, better aimed.",
             fontsize=12.4, color=INK2, va="top", linespacing=1.6)
    return save(fig, "62_deep_or_fast.png")


# ------------------------------------------------------------------ slide 63
def slide_magnification():
    fig = new_slide()
    chrome(fig, "one pair stands for how many?",
           "The denominator\nnobody has", hsize=37, hy=0.900)

    fig.text(0.065, 0.762,
             "Invert the funnel and each jumping pair you observe stands in for\n"
             "11 to 33 deep sorties. The magnification is the finding, and the\n"
             "error bar is the point.",
             fontsize=13, color=INK2, va="top", linespacing=1.62)

    L6 = sum(L for _, L, _ in WEEKS)
    rows = [("research analysis, illustrative", 0.125),
            ("7th Rapid Response Corps, “up to”", 0.20),
            ("UA Air Force, 26 Aug attack", 0.33),
            ("early-Sept attack, ~half of 163", 0.50),
            ("Ihnat, daytime peak", 0.66),
            ("this project’s series, Nov", 0.80)]

    fig.text(0.075, 0.666, "PUBLISHED JET SHARE", fontsize=9.5,
             fontweight="bold", color=MUT, va="top")
    fig.text(0.575, 0.666, "SHARE", fontsize=9.5, fontweight="bold",
             color=MUT, va="top", ha="center")
    fig.text(0.700, 0.666, "DEEP SORTIES", fontsize=9.5, fontweight="bold",
             color=MUT, va="top", ha="center")
    fig.text(0.885, 0.666, "PAIRS", fontsize=9.5, fontweight="bold",
             color=MUT, va="top", ha="center")

    y = 0.634
    for name, s in rows:
        j = L6 * s
        fig.text(0.075, y, name, fontsize=12, color=INK, va="top")
        fig.text(0.575, y, f"{s*100:.0f}%", fontsize=12, color=INK2,
                 va="top", ha="center")
        fig.text(0.700, y, f"{j*DEEP_LO:,.0f}–{j*DEEP_HI:,.0f}",
                 fontsize=12, color=INK2, va="top", ha="center")
        fig.text(0.885, y, f"{j*DEEP_LO*PAIR_LO*JUMP:.0f}–"
                           f"{j*DEEP_HI*PAIR_HI*JUMP:.0f}",
                 fontsize=12, fontweight="bold", color=INK, va="top",
                 ha="center")
        y -= 0.040
        fig.patches.append(plt.Rectangle((0.075, y + 0.007), 0.81, 0.0012,
                                         transform=fig.transFigure,
                                         facecolor="#dedcd4", edgecolor="none"))

    fig.text(0.065, 0.382,
             f"Across every published share, the six weeks hold 75 to 960\n"
             f"deep jet sorties and 2 to 87 pairs that could show a jump.\n"
             f"A factor of six in the share becomes a factor of forty here.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.62)

    items = [
        ("Timestamps, not estimates", GREEN,
         "A five-minute error on a short leg swamps the measurement."),
        ("Published pairing rules", BLUE,
         "Spurious fast pairs grow with the square of the traffic. State the\n"
         "rule before the night, not after."),
        ("Fit the share, don’t count the jets", ACCENT,
         "The implied-speed histogram is a two-population mixture. Fit it and\n"
         "you get the share without labelling one airframe."),
    ]
    y = 0.300
    for head, col, body in items:
        fig.patches.append(plt.Rectangle((0.065, y - 0.046), 0.008, 0.060,
                                         transform=fig.transFigure,
                                         facecolor=col, edgecolor="none"))
        fig.text(0.098, y, head, fontsize=13.5, fontweight="bold", color=INK,
                 va="top")
        fig.text(0.098, y - 0.026, body, fontsize=11.8, color=INK2, va="top",
                 linespacing=1.55)
        y -= 0.082
    return save(fig, "63_jet_magnification.png")


if __name__ == "__main__":
    slide_funnel()
    slide_deep_or_fast()
    slide_magnification()
