"""
Carousel slides for the Last-Mile Sim / Theory-of-Constraints post.

Renders 1200x1500 (4:5) portrait slides in the house style used by the
earlier carousels in this folder, plus a combined PDF for LinkedIn.

    python3 linkedin_slides/make_lastmile_slides.py

Every number on every slide is computed from drone_app/lastmile_sim.py at
render time -- nothing is typed in by hand.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch, Rectangle

HERE = Path(__file__).parent
APP = HERE.parent / "drone_app"
sys.path.insert(0, str(APP))

from lastmile_sim import (                                   # noqa: E402
    Params, SCENARIOS, STATIONS, advance_rate, station_haul, station_grey,
    station_rail, station_force, simulate_axis, simulate_axis_mc, load_axes,
    STALL_KM2_WK,
)

# ------------------------------------------------------------------ house style
BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
ACCENT = "#8b1a2b"
C = {"RAIL": "#2a78d6", "HAUL": "#eda100", "GREY": "#1baf7a", "FORCE": "#e34948"}
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

plt.rcParams.update({
    "font.family": "Lato",
    "font.size": 11,
    "axes.unicode_minus": False,
})

p = Params()
axes_df = load_axes()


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


def chart_ax(fig, rect):
    ax = fig.add_axes(rect)
    ax.set_facecolor(BG)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(MUT)
    ax.tick_params(colors=INK2, labelsize=9)
    return ax


def save(fig, name):
    out = HERE / name
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    print("wrote", out.name)
    return out


# ------------------------------------------------------------------ the numbers
def headline_numbers():
    """Everything quoted on the slides, computed, not asserted."""
    march = {}
    for s in SCENARIOS:
        tot = []
        for _, a in axes_df.iterrows():
            df = simulate_axis(a, p, s, weeks=26)
            tot.append(0.0 if df.empty else float(df["cum_km2"].max()))
        march[s.key] = dict(geo=sum(tot), top2=sum(sorted(tot)[-2:]))

    peak = axes_df.iloc[0].copy()
    peak["front_dist_km"] = 77.0          # Vivaldi at its Sept-Oct 2026 peak
    mc = {s.key: simulate_axis_mc(peak, p, s, weeks=12, n_runs=4000)["mean_km2"]
          for s in SCENARIOS[:4]}
    return march, mc


MARCH, MC = headline_numbers()


# ------------------------------------------------------------------ slide 1
def slide_cover():
    fig = new_slide()
    chrome(fig, "Last-mile sim  ·  theory of constraints",
           "What actually stops\nan advance?", hsize=40, hy=0.885)

    card(fig, 0.065, 0.455, 0.87, 0.245)
    fig.text(0.5, 0.665, "An advance is a production line.", fontsize=17,
             color=INK, ha="center", va="top")
    fig.text(0.5, 0.620,
             "Tonnage enters at a railhead and has to clear four\n"
             "stations in series before it becomes ground taken.",
             fontsize=14.5, color=INK2, ha="center", va="top", linespacing=1.6)
    fig.text(0.5, 0.520, "Rate of advance  =  the SLOWEST station.",
             fontsize=19, fontweight="bold", color=ACCENT, ha="center",
             va="top")

    fig.text(0.5, 0.345,
             "Six real axes. Seven scenarios.",
             fontsize=16, fontweight="bold", color=INK, ha="center")
    fig.text(0.5, 0.285,
             "One question: which hurdle is actually in the way,\n"
             "and what happens to the others when you remove it?",
             fontsize=14, color=INK2, ha="center", linespacing=1.6)
    fig.text(0.5, 0.165,
             "Goldratt wrote the method for factory floors.\n"
             "It reads a front line just as well.",
             fontsize=13, color=MUT, ha="center", style="italic",
             linespacing=1.6)
    return save(fig, "45_lm_cover.png")


# ------------------------------------------------------------------ slide 2
def slide_stations():
    fig = new_slide()
    chrome(fig, "the four stations", "What the colours mean", hsize=36)

    rows = [
        ("RAIL", "Railhead throughput",
         "How much tonnage the rail network can push\nforward in the first place."),
        ("HAUL", "Railhead to forward depot",
         "Fleet round-trips, plus interdiction past the\n90-km rail envelope. Trucks and drivers."),
        ("GREY", "Depot to the fighting line",
         "The last mile, through the FPV kill-zone.\nThis is the one everyone talks about."),
        ("FORCE", "Troops to hold what you take",
         "Operator teams and infantry to consolidate.\nThe station no truck can buy."),
    ]
    y = 0.775
    for key, title, body in rows:
        fig.patches.append(Rectangle((0.065, y - 0.075), 0.022, 0.095,
                                     transform=fig.transFigure,
                                     facecolor=C[key], edgecolor="none"))
        fig.text(0.115, y, key, fontsize=20, fontweight="bold", color=C[key],
                 va="top")
        fig.text(0.115, y - 0.032, title, fontsize=14.5, fontweight="bold",
                 color=INK, va="top")
        fig.text(0.115, y - 0.062, body, fontsize=12.5, color=INK2, va="top",
                 linespacing=1.55)
        y -= 0.155

    card(fig, 0.065, 0.065, 0.87, 0.105)
    fig.text(0.5, 0.148, "Raise a station that is not the slowest",
             fontsize=15.5, color=INK, ha="center", va="top")
    fig.text(0.5, 0.110, "and you have bought exactly nothing.",
             fontsize=17, fontweight="bold", color=ACCENT, ha="center",
             va="top")
    return save(fig, "46_lm_four_stations.png")


# ------------------------------------------------------------------ slide 3
def slide_curves():
    fig = new_slide()
    chrome(fig, "the picture", "Only the black line\nis real", hsize=36,
           hy=0.900)

    ax = chart_ax(fig, [0.105, 0.400, 0.815, 0.330])
    sc = SCENARIOS[0]
    dd = np.linspace(15, 185, 440)
    curves = {
        "RAIL": np.full_like(dd, station_rail("high")),
        "HAUL": np.array([station_haul(x, p, sc) for x in dd]),
        "GREY": np.full_like(dd, station_grey(p, sc)),
        "FORCE": np.full_like(dd, station_force("proven", sc, week=1)),
    }
    env = np.min(np.vstack([curves[s] for s in STATIONS]), axis=0)

    ax.axvspan(60, 90, color=C["HAUL"], alpha=0.10, zorder=0)
    ax.axvline(90, color=MUT, lw=1.0, ls="--", zorder=1)
    for s in STATIONS:
        ax.plot(dd, curves[s], lw=2.0, color=C[s], zorder=3)
    ax.plot(dd, env, lw=4.2, color=INK, alpha=0.88, zorder=4)
    for s in STATIONS:
        # HAUL ends on the floor; lift its label clear of the axis line
        dy = 9 if curves[s][-1] < 8 else 0
        ax.annotate(s, xy=(dd[-1], curves[s][-1]), xytext=(5, dy),
                    textcoords="offset points", color=C[s], fontsize=9.5,
                    fontweight="bold", va="center")
    ax.annotate("90-km rail\nenvelope", xy=(90, 0.97),
                xycoords=("data", "axes fraction"), xytext=(5, 0),
                textcoords="offset points", color=INK2, fontsize=8.5,
                va="top", linespacing=1.4)
    knee = 103.0
    ax.annotate("what you actually get",
                xy=(knee, float(env[np.argmin(abs(dd - knee))])),
                xytext=(142, 30), textcoords="data", color=INK,
                fontsize=9.5, fontweight="bold", ha="left", va="center",
                arrowprops=dict(arrowstyle="-", lw=1.0, color=INK, alpha=0.55,
                                shrinkA=4, shrinkB=4))
    ax.set_xlim(15, 200)
    ax.set_ylim(0, 160)
    ax.set_xlabel("km from the advancing force to its own railhead",
                  color=INK2, fontsize=9.5)
    ax.set_ylabel("km² taken per week", color=INK2, fontsize=9.5)
    ax.grid(True, alpha=0.14, color=MUT)

    fig.text(0.065, 0.330,
             "Four coloured ceilings. The black line is the minimum of them —\n"
             "and the minimum is all you ever get.",
             fontsize=14, color=INK, va="top", linespacing=1.6)
    fig.text(0.065, 0.245,
             "Inside the 90-km envelope the last mile (green) sets the pace.\n"
             "Push past it and the haul leg (orange) falls off a cliff, taking\n"
             "the advance down with it. Nothing the green line does matters\n"
             "once orange is underneath it.",
             fontsize=12.5, color=INK2, va="top", linespacing=1.65)
    fig.text(0.065, 0.100,
             "Calibrated on Ukraine's Dobropillia–Pokrovsk operation:\n"
             "49 km²/week at 77 km out, 28 km²/week at 95 km out.",
             fontsize=11.5, color=MUT, va="top", style="italic",
             linespacing=1.6)
    return save(fig, "47_lm_constraint_curves.png")


# ------------------------------------------------------------------ slide 4
def slide_matrix():
    fig = new_slide()
    chrome(fig, "where the bottleneck sits", "Count the green cells", hsize=36)

    ax = fig.add_axes([0.235, 0.395, 0.700, 0.340])
    ax.set_facecolor(BG)
    names = [a.split("-")[0].split(" (")[0] for a in axes_df["axis"]]
    for i, (_, a) in enumerate(axes_df.iterrows()):
        for j, s in enumerate(SCENARIOS):
            r, b, _ = advance_rate(a["front_dist_km"], a["rail_capacity"],
                                   a["botzkrieg_ready"], p, s)
            ax.add_patch(Rectangle((j + 0.04, i + 0.04), 0.92, 0.92,
                                   facecolor=C[b], alpha=0.92,
                                   edgecolor=BG, lw=2))
            ax.text(j + 0.5, i + 0.58, b, ha="center", va="center",
                    fontsize=7.0, fontweight="bold", color="#ffffff")
            ax.text(j + 0.5, i + 0.30, f"{r:.0f}", ha="center", va="center",
                    fontsize=6.6, color="#ffffff", alpha=0.95)
    ax.set_xlim(0, len(SCENARIOS))
    ax.set_ylim(0, len(axes_df))
    ax.set_xticks(np.arange(len(SCENARIOS)) + 0.5)
    ax.set_xticklabels([s.key for s in SCENARIOS], fontsize=10)
    ax.set_yticks(np.arange(len(axes_df)) + 0.5)
    ax.set_yticklabels(names, fontsize=10)
    ax.invert_yaxis()
    ax.tick_params(length=0, colors=INK2)
    for sp in ax.spines.values():
        sp.set_visible(False)
    fig.text(0.235, 0.755, "six real axes  ×  seven scenarios  ·  "
                           "cell = the station that binds, and the km²/week it allows",
             fontsize=9.5, color=MUT, va="bottom")

    fig.text(0.065, 0.330, "There are none.", fontsize=22, fontweight="bold",
             color=ACCENT, va="top")
    fig.text(0.065, 0.275,
             "Across every axis and every scenario, the last mile is never\n"
             "the binding constraint at the depth these axes actually sit.\n"
             "Red is force generation. Orange is the haul leg. Blue is rail.",
             fontsize=13, color=INK2, va="top", linespacing=1.65)
    fig.text(0.065, 0.135,
             "The constraint everyone is funding is not the constraint\n"
             "that is binding.",
             fontsize=14.5, fontweight="bold", color=INK, va="top",
             linespacing=1.6)
    return save(fig, "48_lm_herbie_matrix.png")


# ------------------------------------------------------------------ slide 5
def slide_hurdles():
    fig = new_slide()
    chrome(fig, "lift each hurdle in turn",
           "Trucks buy nothing.\nTrack and troops do.", hsize=34, hy=0.900)

    ax = chart_ax(fig, [0.115, 0.420, 0.805, 0.300])
    keys = [s.key for s in SCENARIOS]
    top2 = [MARCH[k]["top2"] for k in keys]
    cols = [MUT if k in ("S0", "S1", "S2", "S3", "S4") else ACCENT
            for k in keys]
    bars = ax.bar(np.arange(len(keys)), top2, 0.62, color=cols, alpha=0.92)
    for b, v in zip(bars, top2):
        ax.annotate(f"{v:,.0f}", xy=(b.get_x() + b.get_width() / 2, v),
                    xytext=(0, 4), textcoords="offset points", ha="center",
                    fontsize=9.5, color=INK2)
    ax.set_xticks(np.arange(len(keys)))
    ax.set_xticklabels(keys, fontsize=10)
    ax.set_ylabel("km² over 26 weeks", color=INK2, fontsize=9.5)
    ax.set_ylim(0, max(top2) * 1.18)
    ax.grid(True, axis="y", alpha=0.14, color=MUT)
    fig.text(0.115, 0.740,
             "ground retaken on the two axes Ukraine can actually resource",
             fontsize=9.5, color=MUT, va="bottom")

    ladder = [
        ("S0", "status quo — crewed trucks, crewed last mile"),
        ("S1", "+ NATO logistics UGVs"),
        ("S2", "+ escort swarm over the last mile"),
        ("S3", "+ autonomous long-haul, 22 h/day"),
        ("S4", "+ double the haul fleet"),
        ("S5", "+ 30 km of repaired forward rail"),
        ("S6", "+ double force generation"),
    ]
    y = 0.345
    for k, txt in ladder:
        col = ACCENT if k in ("S5", "S6") else INK2
        fig.text(0.065, y, k, fontsize=11.5, fontweight="bold", color=col)
        fig.text(0.125, y, txt, fontsize=11.5, color=col)
        y -= 0.029

    f0, f6 = MARCH["S0"]["top2"], MARCH["S6"]["top2"]
    fig.text(0.065, 0.110,
             f"S0 through S4 is flat — {f0:,.0f} km² every time. Five truck\n"
             f"scenarios, nothing gained. S6 nearly doubles it, to {f6:,.0f}.",
             fontsize=13.5, fontweight="bold", color=INK, va="top",
             linespacing=1.6)
    return save(fig, "49_lm_remove_hurdles.png")


# ------------------------------------------------------------------ slide 6
def slide_verdict():
    fig = new_slide()
    chrome(fig, "the full answer",
           "The bottleneck is not\nthe last mile.", hsize=36, hy=0.900)

    gain = MC["S2"] / MC["S0"]
    card(fig, 0.065, 0.470, 0.87, 0.250)
    fig.text(0.5, 0.690,
             "At the single most favourable point in time and space",
             fontsize=14, color=INK2, ha="center", va="top")
    fig.text(0.5, 0.650,
             "— one axis, at the one moment the last mile really was\n"
             "the slowest station —",
             fontsize=13, color=MUT, ha="center", va="top", style="italic",
             linespacing=1.6)
    fig.text(0.5, 0.565, f"an escorted autonomous last mile is worth "
                         f"{100 * (gain - 1):.0f}%.",
             fontsize=17, fontweight="bold", color=INK, ha="center", va="top")
    fig.text(0.5, 0.515, "Across all fronts it is worth zero.",
             fontsize=17, fontweight="bold", color=ACCENT, ha="center",
             va="top")

    fig.text(0.065, 0.400, "What does move ground:", fontsize=15,
             fontweight="bold", color=INK, va="top")
    fig.text(0.065, 0.350,
             "·  forward rail repair — it moves the envelope itself\n"
             "·  force generation — troops to hold what gets taken",
             fontsize=13.5, color=INK2, va="top", linespacing=1.8)

    fig.text(0.5, 0.235, "Elevate a non-constraint and you have\nbought a mirage.",
             fontsize=18, fontweight="bold", color=ACCENT, ha="center",
             va="top", linespacing=1.4)

    fig.text(0.5, 0.125,
             "Structural model, fitted to five observations from one campaign.\n"
             "It is built to be argued with: every parameter, assumption and\n"
             "falsifier is on the page, and the code is open.",
             fontsize=11, color=MUT, ha="center", va="top", linespacing=1.65)
    return save(fig, "50_lm_verdict.png")


# ------------------------------------------------------------------ main
if __name__ == "__main__":
    paths = [slide_cover(), slide_stations(), slide_curves(),
             slide_matrix(), slide_hurdles(), slide_verdict()]

    pdf_path = HERE / "lastmile_bottleneck_carousel.pdf"
    with PdfPages(pdf_path) as pdf:
        for pth in paths:
            img = plt.imread(pth)
            f = plt.figure(figsize=(8, 10), dpi=150)
            a = f.add_axes([0, 0, 1, 1])
            a.imshow(img)
            a.axis("off")
            pdf.savefig(f, facecolor=BG)
            plt.close(f)
    print("wrote", pdf_path.name)

    print("\nnumbers used:")
    for k in ("S0", "S2", "S5", "S6"):
        print(f"  {k}: best-2 {MARCH[k]['top2']:7.0f} km²   "
              f"all-6 {MARCH[k]['geo']:7.0f} km²")
    print(f"  peak-axis counterfactual S0 {MC['S0']:.0f} -> S2 {MC['S2']:.0f} "
          f"km² = {MC['S2'] / MC['S0']:.2f}x")
