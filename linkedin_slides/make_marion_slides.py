"""
Marion Formula slides — the three equations, shown.

    python3 linkedin_slides/make_marion_slides.py

Writes 51_marion_formula.png, 52_marion_symbols.png, 53_marion_matrix.png
(1200x1500, the house style used by the other carousels in this folder).
Equations are set with matplotlib mathtext; labels are Lato.
"""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

HERE = Path(__file__).parent

BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
ACCENT = "#8b1a2b"
WIN, LOSE = "#1baf7a", "#e34948"
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

plt.rcParams.update({
    "font.family": "Lato",
    "mathtext.fontset": "dejavusans",
    "axes.unicode_minus": False,
})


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
EQUATIONS = [
    (r"$V(t)\ =\ \max_{a}\ \min_{d}\ \ a^{T} M(t)\, d$",
     "THE SCALE",
     "You maximise exactly what they minimise, over one\n"
     "shared exchange matrix. Neither side sets the rate.\n"
     "The pair of choices sets it."),
    (r"$\frac{dG}{dt}\ =\ \min_{k}\ S_k(a,t)\ \cdot\ g(V-1)$",
     "THE GATE",
     "Winning the exchange is not taking ground. Ground is\n"
     "still the slowest station in your own supply line —\n"
     "so an advantage converts only where it binds."),
    (r"$\frac{dM_{ij}}{dt}\ =\ -\lambda_j\, u_{ij}\, M_{ij}\ +\ \mu_i$",
     "THE DANCE",
     "Use reveals. Every cell decays as you lean on it, at\n"
     "their counter-adaptation rate. Their matrix decays the\n"
     "same way, driven by yours."),
]


def slide_formula():
    fig = new_slide()
    chrome(fig, "the marion formula", "Three equations,\none front line",
           hsize=36, hy=0.900)

    y = 0.725
    for eq, label, gloss in EQUATIONS:
        card(fig, 0.065, y - 0.090, 0.87, 0.090)
        fig.text(0.093, y - 0.012, label, fontsize=10.5, fontweight="bold",
                 color=ACCENT, va="top")
        fig.text(0.5, y - 0.062, eq, fontsize=20, color=INK, ha="center",
                 va="center")
        fig.text(0.065, y - 0.112, gloss, fontsize=12.5, color=INK2, va="top",
                 linespacing=1.6)
        y -= 0.215

    fig.text(0.065, 0.072,
             "Structure, not calibration — the paper says so, and says what\n"
             "would have to be measured.",
             fontsize=11.5, color=MUT, va="top", style="italic",
             linespacing=1.6)
    return save(fig, "51_marion_formula.png")


# ------------------------------------------------------------------ slide 2
SYMBOLS = [
    (r"$a$", "your allocation", "across escort density, long-haul autonomy,\n"
                                "rail repair, holding automation, dispersal, timing"),
    (r"$d$", "their allocation", "across radio FPV, fibre FPV, operator\n"
                                 "training, ISR dwell, EW, artillery"),
    (r"$M_{ij}$", "the exchange matrix", "cost imposed per unit cost spent when\n"
                                         "your lever i meets their counter j"),
    (r"$S_k$", "the four stations", "rail, haul, the grey-zone last mile, and the\n"
                                    "force to hold what you take"),
    (r"$u_{ij}$", "exposure", "how hard you are leaning on that cell —\n"
                              "and therefore how fast you are teaching it"),
    (r"$\lambda_j\,/\,\mu_i$", "their counter rate / your innovation rate",
     "who refreshes the matrix faster is the\n"
     "only durable advantage in the system"),
]


def slide_symbols():
    fig = new_slide()
    chrome(fig, "reading it", "What each term is", hsize=36)

    y = 0.790
    for sym, name, body in SYMBOLS:
        fig.text(0.075, y - 0.030, sym, fontsize=21, color=ACCENT,
                 va="center", ha="left")
        fig.text(0.215, y, name, fontsize=14.5, fontweight="bold", color=INK,
                 va="top")
        fig.text(0.215, y - 0.030, body, fontsize=12, color=INK2, va="top",
                 linespacing=1.55)
        y -= 0.108

    card(fig, 0.065, 0.055, 0.87, 0.085)
    fig.text(0.5, 0.120, "A ratio is one cell.",
             fontsize=16, color=INK, ha="center", va="top")
    fig.text(0.5, 0.086, "The front runs on the whole grid.",
             fontsize=17, fontweight="bold", color=ACCENT, ha="center",
             va="top")
    return save(fig, "52_marion_symbols.png")


# ------------------------------------------------------------------ slide 3
def slide_matrix():
    fig = new_slide()
    chrome(fig, "why it is a matrix", "One cell is not\nthe exchange rate",
           hsize=36, hy=0.900)

    rows = ["escort\nswarm", "dispersal +\ntiming", "holding\nautomation"]
    cols = ["radio\nFPV", "fibre-optic\nFPV", "artillery"]
    # illustrative only -- M is not measured anywhere in the repository
    cells = [[1, 0, 0],
             [0, 1, 1],
             [0, 0, 1]]

    ax = fig.add_axes([0.255, 0.420, 0.600, 0.300])
    ax.set_facecolor(BG)
    for i in range(3):
        for j in range(3):
            win = cells[i][j]
            ax.add_patch(Rectangle((j + 0.04, i + 0.04), 0.92, 0.92,
                                   facecolor=WIN if win else LOSE,
                                   alpha=0.90, edgecolor=BG, lw=2.5))
            ax.text(j + 0.5, i + 0.5, "win" if win else "lose",
                    ha="center", va="center", fontsize=10.5,
                    fontweight="bold", color="#ffffff")
    ax.set_xlim(0, 3); ax.set_ylim(0, 3)
    ax.set_xticks([0.5, 1.5, 2.5]); ax.set_xticklabels(cols, fontsize=10.5)
    ax.set_yticks([0.5, 1.5, 2.5]); ax.set_yticklabels(rows, fontsize=10.5)
    ax.invert_yaxis()
    ax.tick_params(length=0, colors=INK2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_title("their counters  →", fontsize=10.5, color=MUT, loc="left",
                 pad=10)
    fig.text(0.112, 0.570, "your\nlevers\n↓", fontsize=10.5, color=MUT,
             ha="center", va="center", linespacing=1.5)

    fig.text(0.065, 0.370,
             "Illustrative cells, not measured values.",
             fontsize=10.5, color=MUT, va="top", style="italic")

    fig.text(0.065, 0.320,
             "An escort swarm beats radio-guided FPV and does little\n"
             "against a fibre-optic drone, which emits nothing to scan for.\n"
             "No single lever wins the row. No single counter wins the\n"
             "column. That is why the answer is a mix, and why the mix\n"
             "has to move when the grid does.",
             fontsize=13, color=INK2, va="top", linespacing=1.65)

    fig.text(0.065, 0.120,
             "And every green cell is being spent as it is used.",
             fontsize=14.5, fontweight="bold", color=ACCENT, va="top")
    return save(fig, "53_marion_matrix.png")


# ------------------------------------------------------------------ slide 4
def slide_worked():
    """The formula run against the operation the model is calibrated on."""
    import sys
    sys.path.insert(0, str(HERE.parent / "drone_app"))
    from lastmile_sim import (Params, SCENARIOS, load_axes,      # noqa: E402
                              simulate_axis)

    p = Params()
    a = load_axes().iloc[0].copy()
    a["front_dist_km"] = 77.0          # where the operation stood at its peak
    s0 = simulate_axis(a, p, SCENARIOS[0], weeks=26)
    s2 = simulate_axis(a, p, SCENARIOS[2], weeks=26)   # + escorted last mile
    grey_weeks = int((s0.binding == "GREY").sum())
    end_w = int(s0.week.max())
    tot0, tot2 = s0.cum_km2.max(), s2.cum_km2.max()

    fig = new_slide()
    chrome(fig, "the formula, run on a real operation",
           "The gate moved in\nthree weeks", hsize=36, hy=0.900)

    ax = fig.add_axes([0.115, 0.430, 0.805, 0.285])
    ax.set_facecolor(BG)
    ax.axvspan(0.5, grey_weeks + 0.5, color=WIN, alpha=0.12, zorder=0)
    ax.axvspan(grey_weeks + 0.5, end_w + 0.5, color="#eda100", alpha=0.10,
               zorder=0)
    for col, c, lab in (("GREY", WIN, "last mile"), ("HAUL", "#eda100", "haul"),
                        ("FORCE", LOSE, "force")):
        ax.plot(s0.week, s0[col], lw=2.0, color=c, zorder=3)
        ax.annotate(lab, xy=(s0.week.iloc[-1], s0[col].iloc[-1]),
                    xytext=(5, 0), textcoords="offset points", color=c,
                    fontsize=9.5, fontweight="bold", va="center")
    ax.plot(s0.week, s0.rate, lw=4.0, color=INK, alpha=0.88, zorder=4)
    # after week 4 the actual rate IS the haul curve; label it inside the plot
    ax.text(8.8, 4.0, "what it actually advanced", color=INK, fontsize=9.5,
            fontweight="bold", ha="left", va="center")
    ax.text(2, 101, "last mile\nis the gate", fontsize=9.5, color="#0b6b4a",
            fontweight="bold", ha="center", va="top", linespacing=1.4)
    ax.text(11, 101, "haul is the gate, and stays the gate", fontsize=9.5,
            color="#8a6b00", fontweight="bold", ha="center", va="top")
    ax.set_xlim(0.5, end_w + 1.5)
    ax.set_ylim(0, 110)
    ax.set_xticks(list(range(2, end_w + 1, 2)))     # weeks are whole numbers
    ax.set_xlabel("week of the operation", color=INK2, fontsize=9.5)
    ax.set_ylabel("km² per week", color=INK2, fontsize=9.5)
    ax.grid(True, alpha=0.14, color=MUT)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)

    fig.text(0.065, 0.370,
             f"Starting 77 km from its railhead, the last mile was the binding\n"
             f"station for {grey_weeks} weeks. Then the advance itself pushed the line\n"
             f"past the 90-km rail envelope, the haul leg took over, and the\n"
             f"rate fell from 49 to 8 km²/week. Culmination in week {end_w}.",
             fontsize=12.8, color=INK2, va="top", linespacing=1.62)

    card(fig, 0.065, 0.120, 0.87, 0.105)
    fig.text(0.5, 0.205,
             f"Escorted autonomous last mile, same {end_w} weeks:",
             fontsize=13, color=INK, ha="center", va="top")
    fig.text(0.5, 0.168,
             f"{tot0:,.0f} km²  →  {tot2:,.0f} km².   One km².",
             fontsize=18, fontweight="bold", color=ACCENT, ha="center",
             va="top")

    fig.text(0.065, 0.082,
             "The lever was winning its cell. The gate had moved off it — and\n"
             "what moved the gate was the advance the lever paid for.",
             fontsize=12.4, color=INK, va="top", linespacing=1.6)
    return save(fig, "54_marion_worked_example.png")


if __name__ == "__main__":
    slide_formula()
    slide_symbols()
    slide_matrix()
    slide_worked()
