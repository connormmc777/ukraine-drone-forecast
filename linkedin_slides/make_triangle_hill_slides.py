"""
Triangle Hill slides — the Marion formula solved on a 1952 battle.

    python3 linkedin_slides/make_triangle_hill_slides.py

Writes 55..58_triangle_*.png (1200x1500, house style). The game values on the
slides are solved by linear programming at render time, so the pictures and
concepts/marion-triangle-hill.md cannot drift apart.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
from scipy.optimize import linprog

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = Path(__file__).parent

BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
ACCENT = "#8b1a2b"
GOOD, BAD, MID = "#1baf7a", "#e34948", "#eda100"
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

plt.rcParams.update({"font.family": "Lato", "mathtext.fontset": "dejavusans",
                     "axes.unicode_minus": False})


# ------------------------------------------------------------------ the game
ROWS_52 = ["massed artillery", "infantry assault", "air interdiction"]
COLS_52 = ["tunnels /\nreverse slope", "night mass\ncounterattack",
           "porter\nresupply"]
M_52 = np.array([[0.30, 1.20, 0.60],
                 [0.25, 0.80, 0.35],
                 [0.40, 0.50, 0.90]])

ROWS_D = ROWS_52 + ["drone ISR +\nprecision strike"]
M_D = np.array([[0.55, 1.60, 0.95],
                [0.25, 0.80, 0.35],
                [0.40, 0.50, 0.90],
                [0.95, 2.40, 2.10]])

COLS_A = COLS_52 + ["camouflage /\nEW / counter-UAS"]
M_A = np.array([[0.55, 1.60, 0.95, 0.50],
                [0.25, 0.80, 0.35, 0.25],
                [0.40, 0.50, 0.90, 0.40],
                [0.95, 2.40, 2.10, 0.45]])


def game_value(M: np.ndarray):
    """Value of the zero-sum game to the attacker, and the attacker's mix."""
    m, n = M.shape
    shift = max(0.0, -M.min()) + 1.0
    A = M + shift
    c = np.zeros(m + 1); c[-1] = -1.0
    A_ub = np.hstack([-A.T, np.ones((n, 1))])
    A_eq = np.zeros((1, m + 1)); A_eq[0, :m] = 1.0
    r = linprog(c, A_ub=A_ub, b_ub=np.zeros(n), A_eq=A_eq, b_eq=[1.0],
                bounds=[(0, None)] * m + [(None, None)], method="highs")
    return r.x[-1] - shift, r.x[:m]


V52, MIX52 = game_value(M_52)
VD, MIXD = game_value(M_D)
VA, MIXA = game_value(M_A)


# ------------------------------------------------------------------ chrome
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


def cell_colour(v):
    if v >= 1.0:
        return GOOD
    if v >= 0.8:
        return MID
    return BAD


def draw_matrix(fig, rect, M, rows, cols, fsz=9.0):
    ax = fig.add_axes(rect)
    ax.set_facecolor(BG)
    nr, nc = M.shape
    for i in range(nr):
        for j in range(nc):
            v = M[i, j]
            ax.add_patch(Rectangle((j + 0.04, i + 0.04), 0.92, 0.92,
                                   facecolor=cell_colour(v), alpha=0.92,
                                   edgecolor=BG, lw=2.5))
            ax.text(j + 0.5, i + 0.5, f"{v:.2f}", ha="center", va="center",
                    fontsize=fsz + 1.5, fontweight="bold", color="#ffffff")
    ax.set_xlim(0, nc); ax.set_ylim(0, nr)
    ax.set_xticks(np.arange(nc) + 0.5)
    ax.set_xticklabels(cols, fontsize=fsz, linespacing=1.4)
    ax.set_yticks(np.arange(nr) + 0.5)
    ax.set_yticklabels(rows, fontsize=fsz, linespacing=1.4)
    ax.invert_yaxis()
    ax.tick_params(length=0, colors=INK2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    return ax


# ------------------------------------------------------------------ slide 1
def slide_regimes():
    fig = new_slide()
    chrome(fig, "two regimes of war", "This one isn't\nClausewitz", hsize=38,
           hy=0.895)

    card(fig, 0.065, 0.515, 0.87, 0.175)
    fig.text(0.095, 0.668, "FRANCE, 1940", fontsize=11, fontweight="bold",
             color=INK2, va="top")
    fig.text(0.095, 0.632,
             "Kill the organisation and the ground follows.",
             fontsize=15.5, fontweight="bold", color=INK, va="top")
    fig.text(0.095, 0.595,
             "Command and control collapses, and territory transfers at almost\n"
             "no marginal cost. Land is the output of destroying an army.\n"
             "This is the regime Clausewitz describes.",
             fontsize=12.5, color=INK2, va="top", linespacing=1.6)

    card(fig, 0.065, 0.300, 0.87, 0.180)
    fig.text(0.095, 0.458, "TRIANGLE HILL, 1952", fontsize=11,
             fontweight="bold", color=ACCENT, va="top")
    fig.text(0.095, 0.422,
             "Neither organisation can be killed.",
             fontsize=15.5, fontweight="bold", color=INK, va="top")
    fig.text(0.095, 0.385,
             "Intact command on both sides, replaceable units, secure rears,\n"
             "no centre of gravity to strike. So there is nothing to do but buy\n"
             "ground at the going exchange rate, and time bills both treasuries\n"
             "whether or not the line moves.",
             fontsize=12.5, color=INK2, va="top", linespacing=1.6)

    fig.text(0.065, 0.225,
             "Clausewitz has no term for the thing that decided it.",
             fontsize=15.5, fontweight="bold", color=INK, va="top")
    fig.text(0.065, 0.175,
             "The second regime is an accounting problem conducted with\n"
             "artillery — and it is where the current front sits too.",
             fontsize=13, color=INK2, va="top", linespacing=1.6)
    return save(fig, "55_triangle_not_clausewitz.png")


# ------------------------------------------------------------------ slide 2
def slide_1952():
    fig = new_slide()
    chrome(fig, "operation showdown, 14 oct 1952",
           "Planned at five days\nand 200 casualties", hsize=33, hy=0.900)

    fig.text(0.065, 0.755,
             "It ran 42 days, changed hands repeatedly, and ended with the\n"
             "defenders on their original ground. Casualty tallies differ by an\n"
             "order of magnitude between sources. Every one of them is far\n"
             "above the budget the operation was authorised at.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.62)

    draw_matrix(fig, [0.300, 0.395, 0.590, 0.215], M_52, ROWS_52, COLS_52)
    fig.text(0.300, 0.638,
             "cost imposed on the defender per unit cost spent by the attacker",
             fontsize=9.5, color=MUT, va="bottom")
    fig.text(0.090, 0.500, "attacker's\nlevers", fontsize=10, color=MUT,
             ha="center", va="center", linespacing=1.5)
    fig.text(0.065, 0.360, "Illustrative cells, not measured values.",
             fontsize=10.5, color=MUT, va="top", style="italic")

    card(fig, 0.065, 0.185, 0.87, 0.120)
    fig.text(0.5, 0.288, "Solving the matrix game for the attacker:",
             fontsize=12.5, color=INK2, ha="center", va="top")
    fig.text(0.5, 0.246, f"V  =  {V52:.2f}", fontsize=27, fontweight="bold",
             color=ACCENT, ha="center", va="top")
    fig.text(0.5, 0.206, "losing the exchange 2.5 to 1, at every allocation",
             fontsize=12.5, color=INK2, ha="center", va="top")

    fig.text(0.065, 0.135,
             "One defensive counter — tunnels and reverse-slope fortification —\n"
             "beat every lever on the board. There was no mix that worked. The\n"
             "exchange was lost before the first shot.",
             fontsize=12.8, color=INK, va="top", linespacing=1.62)
    return save(fig, "56_triangle_matrix_1952.png")


# ------------------------------------------------------------------ slide 3
def slide_drones():
    fig = new_slide()
    chrome(fig, "the same ground, with drones",
           "A window, not\na victory", hsize=36, hy=0.900)

    draw_matrix(fig, [0.330, 0.520, 0.560, 0.215], M_D, ROWS_D, COLS_52,
                fsz=8.6)
    fig.text(0.065, 0.480,
             "Persistent ISR with cheap precision strike, and better spotting\n"
             "for the guns. The gain is not against the tunnels, which are still\n"
             "rock. It is against the two columns the defender used to force its\n"
             "own supply gate open: the night counterattack and the porter chain.",
             fontsize=12.4, color=INK2, va="top", linespacing=1.6)

    xs = [0, 1, 2]
    vals = [V52, VD, VA]
    labs = ["1952\nas fought", "drones arrive\nbefore the counter",
            "after camouflage,\nEW, counter-UAS"]
    ax = fig.add_axes([0.150, 0.180, 0.760, 0.170])
    ax.set_facecolor(BG)
    ax.axhline(1.0, color=MUT, lw=1.0, ls="--")
    ax.text(2.46, 1.02, "break-even", fontsize=9, color=MUT, va="bottom",
            ha="right")
    ax.bar(xs, vals, 0.5, color=[BAD, MID, BAD], alpha=0.92)
    for x, v in zip(xs, vals):
        ax.annotate(f"{v:.2f}", xy=(x, v), xytext=(0, 5),
                    textcoords="offset points", ha="center", fontsize=12,
                    fontweight="bold", color=INK)
    ax.set_xticks(xs); ax.set_xticklabels(labs, fontsize=10, linespacing=1.5)
    ax.set_ylim(0, 1.35)
    ax.set_ylabel("V", color=INK2, fontsize=11)
    ax.grid(True, axis="y", alpha=0.14, color=MUT)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)

    fig.text(0.065, 0.112,
             f"The cell is bought down as it is used. What survives is the "
             f"spotting\nuplift to the guns: {V52:.2f} to {VA:.2f}, permanent, "
             f"and still under 1.",
             fontsize=12.6, color=INK, va="top", linespacing=1.6)
    return save(fig, "57_triangle_with_drones.png")


# ------------------------------------------------------------------ slide 4
def slide_verdict():
    fig = new_slide()
    chrome(fig, "what drones do not change",
           "The gate is political.\nV cannot argue with it.", hsize=31,
           hy=0.900)

    items = [
        ("The holding problem",
         "Taking the crest and owning it are different purchases. Something\n"
         "still has to sit on it under shellfire."),
        ("The casualty ceiling",
         "The attacker's binding station was not supply and not infantry. It\n"
         "was what a coalition in armistice talks would pay in an election\n"
         "month. No budget raises that ceiling."),
        ("The symmetry",
         "Both sides get them. Add a drone row and a drone column and the\n"
         "equilibrium settles at a new, more expensive stalemate."),
    ]
    y = 0.740
    for head, body in items:
        fig.text(0.065, y, head, fontsize=15.5, fontweight="bold", color=INK,
                 va="top")
        fig.text(0.065, y - 0.038, body, fontsize=12.6, color=INK2, va="top",
                 linespacing=1.6)
        y -= 0.165

    card(fig, 0.065, 0.175, 0.87, 0.115)
    fig.text(0.5, 0.272,
             "Each side was gated at a different station.",
             fontsize=14.5, color=INK, ha="center", va="top")
    fig.text(0.5, 0.228,
             "One gate could be forced open with bodies.",
             fontsize=13, color=INK2, ha="center", va="top")
    fig.text(0.5, 0.196,
             "The other could not be forced open with anything.",
             fontsize=14, fontweight="bold", color=ACCENT, ha="center",
             va="top")

    fig.text(0.065, 0.120,
             "Not a failure of execution. An operation whose exchange value\n"
             "was below 1 at every allocation, launched after the one input its\n"
             "estimate depended on had been reallocated elsewhere.",
             fontsize=12.6, color=INK, va="top", linespacing=1.6)
    return save(fig, "58_triangle_verdict.png")


if __name__ == "__main__":
    print(f"V(1952) = {V52:.2f} | V(drones) = {VD:.2f} | V(adapted) = {VA:.2f}")
    slide_regimes()
    slide_1952()
    slide_drones()
    slide_verdict()
