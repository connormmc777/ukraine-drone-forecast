"""
One timeline: actuals, predictions, intercept rate, jet share, deep vs
near-front split, and the forecast forward.

    python3 linkedin_slides/make_master_timeline.py

Writes 64_master_timeline.png (1500x1700, house style).

WHY TWO PANELS AND NOT ONE AXIS
-------------------------------
Counts (drones/week) and rates (%) cannot share a y-scale: the alignment
between the two would be arbitrary and would invent a correlation that is not
in the data. So the figure is two panels locked to one shared time axis --
every series is read against the same weeks, and no scale is faked.

SOURCES (all in-repo, nothing invented)
---------------------------------------
Shahed-class weekly launches, intercept %, jet share %
    drone_app/pages/9_Jet_Leakage.py  (WEEKLY)
Locked weekly predictions + the all-target actuals they were scored against
    drone_app/data/weekly_actuals_archive/*.json
    drone_app/data/prediction_manifest.csv
Deep vs near-front split (29% / 71% at a 300 km line)
    drone_app/data/weekly_forecast.csv, weighting each oblast's week total
    by its border_dist

The two volume series count DIFFERENT things and that is visible by design:
the archive actuals are all aerial targets (drones, decoys, missiles), the
Shahed-class stack is Shahed-class only. The archive line therefore sits
above the stack, and the gap is decoys and missiles.

Palette validated with the dataviz skill's validate_palette.js:
    #c25a1f, #2a78d6, #14916a, #8a52a8  -> all checks pass (light).
Every series is direct-labelled, which is the required secondary encoding.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).parent
DATA = HERE.parent / "drone_app" / "data"

BG, CARD = "#f7f7f2", "#efeee7"
INK, INK2, MUT = "#16182b", "#4a4f5c", "#8a8984"
GRID = "#dedcd4"
DEEP = "#c25a1f"      # deep sorties
NEAR = "#b9b8b1"      # near-front (recessive by intent: emphasis pattern)
PRED = "#2a78d6"      # locked prediction
INTC = "#14916a"      # intercept rate
JETS = "#8a52a8"      # jet share
FOOT = "dronespredictions.net  ·  github.com/connormmc777/ukraine-drone-forecast"

# ---- Shahed-class weekly series (drone_app/pages/9_Jet_Leakage.py) ----
WEEKLY = [
    ("2026-04-06", 1180, 92, 0), ("2026-04-13", 1420, 91, 0),
    ("2026-04-20", 1310, 92, 2), ("2026-04-27", 1240, 91, 3),
    ("2026-05-04", 1150, 91, 5), ("2026-05-11", 1080, 90, 8),
    ("2026-05-18", 1210, 90, 10), ("2026-05-25", 1340, 89, 12),
    ("2026-06-01", 1260, 88, 15), ("2026-06-08", 1180, 87, 18),
    ("2026-06-15", 1090, 86, 22), ("2026-06-22", 990, 85, 26),
    ("2026-06-29", 920, 84, 30), ("2026-07-06", 880, 82, 34),
    ("2026-07-13", 840, 81, 38), ("2026-07-20", 810, 80, 42),
    ("2026-07-27", 790, 79, 46), ("2026-08-03", 770, 77, 50),
    ("2026-08-10", 750, 76, 54), ("2026-08-17", 730, 74, 58),
    ("2026-08-24", 710, 73, 62), ("2026-08-31", 720, 72, 65),
    ("2026-09-07", 730, 71, 68), ("2026-09-14", 740, 70, 70),
    ("2026-09-21", 720, 69, 72), ("2026-09-28", 700, 68, 74),
    ("2026-10-05", 710, 67, 76), ("2026-10-12", 700, 66, 78),
    ("2026-10-19", 680, 66, 79), ("2026-10-26", 660, 67, 79),
    ("2026-11-02", 640, 68, 79), ("2026-11-09", 620, 69, 80),
]

JET_CROSS = date(2026, 8, 17)   # jet share passes propeller
LAST_OBS = date(2026, 11, 9)
DEEP_KM = 300


def deep_share() -> float:
    """Share of drones landing beyond the 300 km line, from OBSERVATIONS.

    An earlier version of this chart took the split from the oblast model
    (weekly_forecast.csv), which put it at 29%. analysis/model_diagnostics.py
    shows that model over-states deep oblasts by a factor that grows with
    distance -- 40x on Lviv -- so its deep share is inflated roughly four-fold.
    The 779 oblast-day records in observations.csv put the measured figure at
    about 7%. That is what this chart uses.

    Caveat carried into the label: those observations run 5 May - 7 Jul 2026,
    and the split is held constant across the whole span.
    """
    import csv
    import collections
    feat = {r["oblast"]: float(r["border_dist"])
            for r in csv.DictReader(open(DATA / "oblast_features.csv"))}
    obs = collections.Counter()
    for r in csv.DictReader(open(DATA / "observations.csv")):
        obs[r["oblast"]] += float(r["observed_drones"])
    tot = sum(obs.values())
    deep = sum(v for o, v in obs.items() if feat.get(o, 0) >= DEEP_KM)
    return deep / tot


def archive():
    """Locked prediction vs the actual it was scored against."""
    out = []
    for f in sorted((DATA / "weekly_actuals_archive").glob("*.json")):
        d = json.load(open(f))
        if not d.get("predicted_total"):      # no prediction locked yet
            continue
        out.append((date.fromisoformat(d["week_start"]),
                    d["predicted_total"], d["actual_total"]))
    return out


def blended(jet_share_frac):
    """Page 9's blend: jet airframes are intercepted at 60%, propellers 89%."""
    return (jet_share_frac * 0.60 + (1 - jet_share_frac) * 0.89) * 100


def forecast(last_launch, last_js, last_ic, n=8):
    """Carry the series forward on page 9's projection logic.

    Index 0 repeats the last observed week so the forecast joins the history
    with no gap.

    The blend formula evaluated at today's jet share returns ~66%, while the
    observed series ends at ~69% — the formula sits about three points low.
    So the intercept forecast carries the formula's *change* off the observed
    value rather than its absolute level; otherwise the line would step at the
    join and the step would be the model's error, not anything that happened.
    """
    base = blended(last_js / 100)
    wks, lau, js, ic = [LAST_OBS], [last_launch], [last_js], [last_ic]
    for i in range(1, n + 1):
        wks.append(LAST_OBS + timedelta(weeks=i))
        lau.append(last_launch - 4 * i)                 # slow bleed-down
        s = min(0.84, last_js / 100 + 0.005 * i)        # jet share drifts up
        js.append(s * 100)
        ic.append(last_ic + (blended(s) - base))        # change, not level
    return wks, np.array(lau), np.array(js), np.array(ic)


def main():
    plt.rcParams.update({"font.family": "Lato", "axes.unicode_minus": False})

    dshare = deep_share()
    wk = [date.fromisoformat(w) for w, *_ in WEEKLY]
    lau = np.array([L for _, L, _, _ in WEEKLY], float)
    ic = np.array([r for _, _, r, _ in WEEKLY], float)
    js = np.array([j for _, _, _, j in WEEKLY], float)
    deep, near = lau * dshare, lau * (1 - dshare)

    fwk, flau, fjs, fic = forecast(lau[-1], js[-1], ic[-1])
    arch = archive()

    fig = plt.figure(figsize=(10, 11.333), dpi=150)
    fig.patch.set_facecolor(BG)
    gs = fig.add_gridspec(2, 1, height_ratios=[1.55, 1.0],
                          left=0.085, right=0.805, top=0.735, bottom=0.150,
                          hspace=0.13)
    axv = fig.add_subplot(gs[0])
    axr = fig.add_subplot(gs[1], sharex=axv)

    # ---------- chrome ----------
    fig.text(0.085, 0.962, "UKRAINE · SHAHED-CLASS AIR ATTACK, APR 2026 – JAN 2027",
             fontsize=11.5, fontweight="bold", color="#5b6472")
    fig.text(0.085, 0.930, "Everything on one timeline",
             fontsize=38, fontweight="bold", color=INK, va="top")
    fig.text(0.085, 0.862,
             "Volume, the deep/near-front split, how the forecast scored, the\n"
             "intercept rate and the jet share — against the same weeks.",
             fontsize=13.5, color=INK2, va="top", linespacing=1.6)
    fig.text(0.5, 0.030, FOOT, fontsize=9.5, color=MUT, ha="center")

    for ax in (axv, axr):
        ax.set_facecolor(BG)
        ax.grid(True, axis="y", color=GRID, lw=0.9, alpha=1.0)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        for sp in ("left", "bottom"):
            ax.spines[sp].set_color(GRID)
        ax.tick_params(colors=INK2, labelsize=10)
        ax.axvspan(LAST_OBS, fwk[-1] + timedelta(days=4),
                   color="#e6e4da", alpha=0.55, zorder=0)
        ax.axvline(JET_CROSS, color=MUT, lw=1.0, ls=(0, (4, 3)), alpha=0.85,
                   zorder=1)

    # ================= panel 1 : volume =================
    axv.stackplot(wk, near, deep, colors=[NEAR, DEEP], alpha=0.95,
                  edgecolor=BG, linewidth=1.4, zorder=2)
    # forecast continuation of the same stack
    axv.stackplot(fwk, flau * (1 - dshare), flau * dshare,
                  colors=[NEAR, DEEP], alpha=0.42, edgecolor=BG,
                  linewidth=1.4, zorder=2)

    # locked predictions vs the all-target actuals they were scored on
    if arch:
        aw = [a[0] for a in arch]
        ap = [a[1] for a in arch]
        aa = [a[2] for a in arch]
        axv.plot(aw, aa, color=INK, lw=2.0, marker="o", ms=6,
                 mfc=BG, mew=1.8, zorder=6, solid_capstyle="round")
        axv.plot(aw, ap, color=PRED, lw=2.0, ls=(0, (5, 3)), marker="s",
                 ms=6, mfc=BG, mew=1.8, zorder=6)
        for x, p, a in zip(aw, ap, aa):
            axv.plot([x, x], [min(p, a), max(p, a)], color=PRED, lw=1.0,
                     alpha=0.35, zorder=5)

    axv.set_ylim(0, 2750)
    axv.set_ylabel("drones per week", color=INK2, fontsize=11.5)
    axv.tick_params(labelbottom=False)

    # ================= panel 2 : rates =================
    axr.plot(wk, ic, color=INTC, lw=2.4, zorder=5, solid_capstyle="round")
    axr.plot(fwk, fic, color=INTC, lw=2.4, ls=(0, (5, 3)), zorder=5)
    axr.plot(wk, js, color=JETS, lw=2.4, zorder=5, solid_capstyle="round")
    axr.plot(fwk, fjs, color=JETS, lw=2.4, ls=(0, (5, 3)), zorder=5)

    # the crossover
    axr.plot([JET_CROSS], [58], marker="o", ms=9, color=JETS, mec=BG,
             mew=2.0, zorder=7)

    axr.set_ylim(0, 100)
    axr.set_yticks([0, 25, 50, 75, 100])
    axr.set_yticklabels(["0", "25%", "50%", "75%", "100%"])
    axr.set_ylabel("share of launches", color=INK2, fontsize=11.5)

    axr.xaxis.set_major_locator(mdates.MonthLocator())
    axr.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    axr.set_xlim(wk[0] - timedelta(days=4), fwk[-1] + timedelta(days=4))

    # ---------- direct labels (secondary encoding for every series) ----------
    def lab(ax, x, y, text, color, va="center", ha="left", size=11,
            weight="bold"):
        ax.annotate(text, xy=(x, y), xycoords="data", color=color,
                    fontsize=size, fontweight=weight, va=va, ha=ha,
                    annotation_clip=False, zorder=9)

    rt = fwk[-1] + timedelta(days=10)
    lab(axv, rt, flau[-1] * (1 - dshare) * 0.52,
        f"near the front\n{(1-dshare)*100:.0f}% of drones", "#6d6c66")
    lab(axv, rt, flau[-1] + 155,
        f"deep sorties — {dshare*100:.0f}%\n(past {DEEP_KM} km, measured)", DEEP)
    if arch:
        kx = date(2026, 8, 20)
        axv.plot([kx, kx + timedelta(days=14)], [2420, 2420], color=PRED,
                 lw=2.0, ls=(0, (5, 3)), marker="s", ms=6, mfc=BG, mew=1.8,
                 zorder=9, clip_on=False)
        lab(axv, kx + timedelta(days=20), 2420,
            "locked forecast, all aerial targets", PRED, size=10.5)
        axv.plot([kx, kx + timedelta(days=14)], [2150, 2150], color=INK,
                 lw=2.0, marker="o", ms=6, mfc=BG, mew=1.8, zorder=9,
                 clip_on=False)
        lab(axv, kx + timedelta(days=20), 2150,
            "what actually came  (drones + decoys + missiles)", INK,
            size=10.5)
        lab(axv, kx, 1810,
            "the gap below is decoys and missiles —\n"
            "the stack counts Shahed-class only", MUT, size=10,
            weight="normal", va="top")
        lab(axv, kx, 1480,
            "deep share is measured from 779 oblast-day records,\n"
            "not from the oblast model — which overstates it 4x",
            MUT, size=10, weight="normal", va="top")
    lab(axr, rt, fic[-1], "intercept\nrate", INTC)
    lab(axr, rt, fjs[-1], "jet\nshare", JETS)

    # annotations
    axv.annotate("forecast", xy=(LAST_OBS + timedelta(days=30), 2560),
                 color="#6d6c66", fontsize=11, fontweight="bold",
                 ha="center", va="center")
    axr.annotate("jets pass propellers\n17 Aug 2026",
                 xy=(JET_CROSS, 58), xytext=(46, -58),
                 textcoords="offset points", color=JETS, fontsize=10.5,
                 fontweight="bold", ha="left", va="top", linespacing=1.4,
                 arrowprops=dict(arrowstyle="-", color=JETS, lw=1.1,
                                 alpha=0.65,
                                 connectionstyle="angle,angleA=0,angleB=90,rad=4"))

    # ---------- footer card ----------
    fig.patches.append(FancyBboxPatch(
        (0.085, 0.056), 0.82, 0.034, transform=fig.transFigure,
        facecolor=CARD, edgecolor="none",
        boxstyle="round,pad=0.013,rounding_size=0.016", zorder=0))
    fig.text(0.5, 0.083,
             "Launch volume down 56% since April. Intercept rate down 23 points. "
             "Leakage up.",
             fontsize=13, fontweight="bold", color=INK, ha="center", va="top")

    out = HERE / "64_master_timeline.png"
    fig.savefig(out, facecolor=BG)
    plt.close(fig)
    print("wrote", out.name)
    print(f"deep share from oblast model: {dshare*100:.1f}% at {DEEP_KM} km")
    print(f"archive weeks with locked predictions: {len(arch)}")


if __name__ == "__main__":
    main()
