"""
The jump test — telling jet Shaheds from propeller ones out of sighting data.

    python3 linkedin_slides/make_jet_test_slides.py

Writes 59_jet_jump_test.png and 60_jet_asymmetry.png (1200x1500, house style).

Speeds used (published figures, sources differ):
  propeller Shahed-136 / Geran-2 : ~180-185 km/h cruise
  Geran-3 (Telefly JT80)         : ~300-370 km/h
  Shahed-238 (TJ150 / Tolou)     : ~500-600 km/h
The decision line is prop cruise plus a generous tailwind allowance.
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

PROP_KMH = 185.0        # top of the published propeller cruise band
TAILWIND = 50.0         # generous jet-stream-level tailwind allowance
LINE_KMH = PROP_KMH + TAILWIND
JET_KMH = 550.0         # mid of the published jet band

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


# ------------------------------------------------------------------ slide 1
def slide_jump_test():
    fig = new_slide()
    chrome(fig, "telling a jet from a propeller",
           "The jump test", hsize=40, hy=0.895)

    fig.text(0.065, 0.800,
             "Two sightings of the same airframe, further into the interior.\n"
             "Divide the straight-line distance by the elapsed time and you\n"
             "have a lower bound on how fast it was going.",
             fontsize=13, color=INK2, va="top", linespacing=1.62)

    ax = fig.add_axes([0.125, 0.395, 0.795, 0.280])
    ax.set_facecolor(BG)
    t = np.linspace(0, 60, 200)          # minutes
    prop = PROP_KMH * t / 60
    line = LINE_KMH * t / 60
    jet = JET_KMH * t / 60

    ax.fill_between(t, line, 300, color=GREEN, alpha=0.13, zorder=0)
    ax.fill_between(t, prop, line, color=YEL, alpha=0.16, zorder=0)
    ax.fill_between(t, 0, prop, color=MUT, alpha=0.10, zorder=0)

    ax.plot(t, prop, lw=2.0, color=BLUE, zorder=3)
    ax.plot(t, line, lw=2.4, color=INK, ls="--", zorder=4)
    ax.plot(t, jet, lw=2.0, color=GREEN, zorder=3)

    # labels at the right edge, split above/below their own curve
    ax.annotate(f"{PROP_KMH:.0f} km/h propeller cruise", xy=(59.5, prop[-1]),
                xytext=(0, -13), textcoords="offset points", color=BLUE,
                fontsize=9.5, fontweight="bold", ha="right", va="center")
    ax.annotate(f"decision line  {LINE_KMH:.0f} km/h", xy=(59.5, line[-1]),
                xytext=(0, 12), textcoords="offset points", color=INK,
                fontsize=9.5, fontweight="bold", ha="right", va="center")
    ax.annotate(f"{JET_KMH:.0f} km/h jet", xy=(300 * 60 / JET_KMH, 298),
                xytext=(7, 0), textcoords="offset points", color="#0b6b4a",
                fontsize=9.5, fontweight="bold", ha="left", va="top")

    ax.text(7, 282, "faster than any propeller Shahed", fontsize=10.5,
            color="#0b6b4a", fontweight="bold", va="top")
    ax.text(33, 113, "wind could explain it", fontsize=9.5,
            color="#8a6b00", fontweight="bold", ha="center", va="center")
    ax.text(40, 58, "tells you nothing", fontsize=10.5, color=INK2,
            fontweight="bold", ha="center")

    rng = np.random.default_rng(4)
    tt = rng.uniform(8, 52, 16)
    dd = np.concatenate([rng.uniform(0.35, 0.92, 11) * PROP_KMH * tt[:11] / 60,
                         rng.uniform(1.25, 1.9, 5) * LINE_KMH * tt[11:] / 60])
    ax.scatter(tt, np.clip(dd, 0, 292), s=28, color=INK, alpha=0.75, zorder=6)

    ax.set_xlim(0, 60)
    ax.set_ylim(0, 300)
    ax.set_xlabel("minutes between the two sightings", color=INK2, fontsize=10)
    ax.set_ylabel("straight-line km covered", color=INK2, fontsize=10)
    ax.grid(True, alpha=0.14, color=MUT)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)

    fig.text(0.065, 0.330,
             "The straight line is the shortest path it could have flown, so the\n"
             "implied speed is a floor, never a ceiling. That is what makes the\n"
             "test sound in one direction: above the line, no propeller\n"
             "airframe can account for it.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.62)

    card(fig, 0.065, 0.082, 0.87, 0.100)
    fig.text(0.5, 0.165, "Above the line: it was not a propeller Shahed.",
             fontsize=14.5, fontweight="bold", color=INK, ha="center",
             va="top")
    fig.text(0.5, 0.123, "Below the line: you have learned nothing at all.",
             fontsize=14.5, fontweight="bold", color=ACCENT, ha="center",
             va="top")
    return save(fig, "59_jet_jump_test.png")


# ------------------------------------------------------------------ slide 2
def slide_asymmetry():
    fig = new_slide()
    chrome(fig, "why the quiet ones stay unknown",
           "A test that confirms\nbut cannot exclude", hsize=33, hy=0.900)

    items = [
        ("A jet can look slow", GREEN,
         "Doglegs, orbits and holding patterns all shrink the straight-line\n"
         "distance. The floor you measured is far below the speed it flew."),
        ("Pairing is a guess", RED,
         "On a 200-drone night you are not measuring one airframe — you are\n"
         "assuming two reports belong together. Spurious fast pairs grow with\n"
         "the square of the traffic, so busy nights manufacture phantom jets."),
        ("Clocks are soft", YEL,
         "A five-minute timestamp error on a twenty-minute leg moves the\n"
         "implied speed by a quarter. Civilian sighting times are not telemetry."),
        ("Fast is not the same as jet drone", BLUE,
         "A cruise missile clears the line too. Speed separates fast from slow,\n"
         "not one airframe from another."),
    ]
    y = 0.770
    for head, col, body in items:
        fig.patches.append(plt.Rectangle((0.065, y - 0.068), 0.008, 0.082,
                                         transform=fig.transFigure,
                                         facecolor=col, edgecolor="none"))
        fig.text(0.098, y, head, fontsize=15, fontweight="bold", color=INK,
                 va="top")
        fig.text(0.098, y - 0.032, body, fontsize=12.2, color=INK2, va="top",
                 linespacing=1.58)
        y -= 0.148

    card(fig, 0.065, 0.085, 0.87, 0.195)
    fig.text(0.095, 0.258, "SO STOP TRYING TO LABEL EVERY DRONE",
             fontsize=10.5, fontweight="bold", color=ACCENT, va="top")
    fig.text(0.095, 0.222,
             "The ambiguous ones are not a problem to be solved one at a time.\n"
             "Over hundreds of pairs the implied-speed histogram is a mixture of\n"
             "two populations, and fitting it recovers the jet share of the night\n"
             "without labelling a single track. You lose the individual answer\n"
             "and keep the one that actually drives air-defence planning.",
             fontsize=12.4, color=INK2, va="top", linespacing=1.6)
    return save(fig, "60_jet_asymmetry.png")


if __name__ == "__main__":
    slide_jump_test()
    slide_asymmetry()
