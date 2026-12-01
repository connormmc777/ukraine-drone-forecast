"""
Thermal Signature — NASA FIRMS as an independent spatial check.

Why this page exists
--------------------
`analysis/model_diagnostics.py` established that the spatial side of the
forecast is its weakest component: the oblast allocation over-states Lviv by
40x and under-states Sumy by 3x, measured against 779 oblast-day records
that run 5 May - 7 Jul 2026 and then stop. One short window, one source.

FIRMS is the only free, independent, physically-measured spatial signal
available. VIIRS detects thermal anomalies at 375 m on two overpasses a day,
globally, with an archive back to 2012 — which is what makes a pre-war
baseline possible, and a baseline is the whole ballgame over Donbas, where
most heat is farmland and steel rather than war.

What this page does NOT claim
-----------------------------
FIRMS is not a leading indicator. Fires follow strikes. Nothing here feeds
the volume forecast and no number on this page predicts a launch count. The
single question under test is whether thermal excess carries usable
information about WHERE the load falls — the axis the model gets wrong.

Pipeline: `drone_app/firms_ingest.py`. Method: `concepts/thermal-signature.md`.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

APP_DIR = Path(__file__).parent.parent
DATA_DIR = APP_DIR / "data"
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))

WAR = DATA_DIR / "firms_oblast_weekly.csv"
BASELINE = DATA_DIR / "firms_baseline.csv"
MASK = DATA_DIR / "firms_persistent_cells.csv"
SYNTH = DATA_DIR / "firms_oblast_weekly_SYNTHETIC.csv"
SCORED = DATA_DIR / "firms_scored_window.csv"
ALLHOURS = DATA_DIR / "firms_scored_allhours.csv"
FEATURES = DATA_DIR / "oblast_features.csv"
OBS = DATA_DIR / "observations.csv"
MODEL = DATA_DIR / "weekly_forecast.csv"

st.set_page_config(page_title="Thermal Signature", page_icon="🔥",
                   layout="wide")

# Validated categorical palette (light surface, adjacent pairs all pass):
# fire / model / baseline-neutral. Every series is direct-labelled and every
# chart ships a table view. See references/palette.md.
FIRE, MODEL_C, NEUTRAL = "#c25a1f", "#2a78d6", "#8a8984"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#dedcd4"

DONBAS = ("Donetsk", "Luhansk")

st.title("🔥 Thermal Signature — an independent check on *where*")

st.markdown(
    "The forecast's weakest component is its **spatial allocation**. "
    "`model_diagnostics` measured it against 779 oblast-day records from a "
    "single 9-week window and found errors that grow with distance — 40× "
    "over-statement on Lviv, 0.3× on Sumy. One window, one source, and the "
    "window closed on 7 July.\n\n"
    "NASA FIRMS gives a second, physically-measured opinion: satellite "
    "thermal anomalies at 375 m, twice a day, free, with an archive back to "
    "2012. The archive is what matters, because over Donbas most heat is "
    "**agriculture and heavy industry**, not war — and only a pre-war "
    "baseline can separate them."
)

st.info(
    "**What this cannot do.** Fires follow strikes, so this is a lagging "
    "indicator and it feeds nothing in the volume forecast. The only claim "
    "under test is whether thermal excess is informative about *where* the "
    "load lands.",
    icon="⚠️",
)


# ------------------------------------------------------------- the verdict
def scored_table() -> pd.DataFrame | None:
    """Every signal in the comparison, ranked against observed strikes.

    Computed here from the committed CSVs rather than transcribed, so the
    page cannot drift away from the data behind it."""
    if not (SCORED.exists() and OBS.exists()):
        return None
    obs = pd.read_csv(OBS, parse_dates=["observation_date"])
    wk = pd.read_csv(SCORED)
    o = obs.groupby("oblast")["observed_drones"].sum()

    rows = {}
    mod_path = DATA_DIR / "updated_forecast.csv"
    if mod_path.exists():
        mod = pd.read_csv(mod_path)
        if "share" in mod.columns:
            rows["Deployed model allocation"] = mod.groupby("oblast")["share"].sum()
    rows["Raw thermal count (no corrections)"] = \
        wk.groupby("oblast")["detections"].sum()
    if BASELINE.exists():
        base = pd.read_csv(BASELINE)
        weeks = sorted(wk["week"].unique())
        rows["Pre-war thermal only, 2017-21"] = \
            base[base["week"].isin(weeks)].groupby("oblast")["baseline_mean"].sum()
    if ALLHOURS.exists():
        rows["Thermal excess, all-hours"] = \
            pd.read_csv(ALLHOURS).groupby("oblast")["excess"].sum()
    rows["Thermal excess, night-only (the test)"] = \
        wk.groupby("oblast")["excess"].sum()
    if FEATURES.exists():
        feat = pd.read_csv(FEATURES)
        if "pop" in feat.columns:
            rows["Population"] = feat.set_index("oblast")["pop"]

    recs = []
    for name, series in rows.items():
        j = pd.concat([o.rename("obs"), series.rename("sig")], axis=1,
                      join="inner").dropna()
        if len(j) < 5:
            continue
        recs.append({"Signal": name,
                     "Spearman": round(float(j.corr(method="spearman").iloc[0, 1]), 3),
                     "Pearson": round(float(j.corr().iloc[0, 1]), 3),
                     "Oblasts": int(len(j))})
    out = pd.DataFrame(recs).sort_values("Spearman", ascending=False)
    return out.reset_index(drop=True)


FRONT_ZONE = {"Donetsk", "Luhansk", "Zaporizhzhia", "Kherson", "Kharkiv",
              "Autonomous Republic of Crimea", "Sevastopol"}
WEST_ZONE = {"Lviv", "Volyn", "Zakarpattia", "Ivano-Frankivsk", "Ternopil",
             "Rivne", "Chernivtsi", "Khmelnytskyi"}


def temporal_table() -> tuple[pd.DataFrame, pd.DataFrame] | None:
    """Does thermal excess track strikes OVER TIME, with geography removed?

    Sections 5-9 tested whether excess ranks OBLASTS. This tests whether it
    tracks strikes WEEK TO WEEK -- a different question, and the one that
    "before / during / after" is really asking.

    THE TRUNCATION TRAP, and why the full-weeks row is the honest one:
    observations.csv ends 2026-07-07, two days into ISO week 28. That week
    pairs a near-empty strike count against a full week of thermal data and
    acts as a single leverage point. Including it yields +0.212, which could
    be written up as a faint positive. Dropping it yields -0.083. Any
    temporal claim from this panel MUST state which weeks it used.
    """
    if not (SCORED.exists() and OBS.exists()):
        return None
    try:
        from scipy.stats import spearmanr
    except ImportError:
        # p-values need scipy; the rest of the page does not. Degrade,
        # do not take the page down over one expander.
        return None

    wk = pd.read_csv(SCORED)
    obs = pd.read_csv(OBS, parse_dates=["observation_date"])
    obs["week"] = obs["observation_date"].dt.isocalendar().week.astype(int)
    days = obs.groupby("week")["observation_date"].nunique()
    full = set(days[days >= 6].index)          # 6-7 observed days = usable
    ow = (obs.groupby(["oblast", "week"])["observed_drones"]
          .sum().reset_index())
    m = wk.merge(ow, on=["oblast", "week"], how="inner")
    if m.empty:
        return None

    rows = []

    def nat(frame, label, geo):
        n = (frame.groupby("week")
             .agg(exc=("excess", "sum"), obs=("observed_drones", "sum"))
             .reset_index())
        if len(n) < 4:
            return
        r = spearmanr(n["exc"], n["obs"])
        rows.append({"test": label, "geography": geo,
                     "Spearman": round(float(r.statistic), 3),
                     "p": round(float(r.pvalue), 3), "n": len(n)})

    nat(m, "National weekly series, all weeks", "collapsed")
    nat(m[m["week"].isin(full)],
        "National weekly series, full weeks only", "collapsed")

    w = m.copy()
    for col, new in (("excess", "e"), ("observed_drones", "o")):
        w[new] = w[col] - w.groupby("oblast")[col].transform("mean")
    r = spearmanr(w["e"], w["o"])
    rows.append({"test": "Within-oblast (oblast means removed)",
                 "geography": "removed",
                 "Spearman": round(float(r.statistic), 3),
                 "p": round(float(r.pvalue), 3), "n": len(w)})
    for new in ("e", "o"):
        w[new + "2"] = w[new] - w.groupby("week")[new].transform("mean")
    r = spearmanr(w["e2"], w["o2"])
    rows.append({"test": "Two-way demeaned (oblast + week)",
                 "geography": "removed",
                 "Spearman": round(float(r.statistic), 3),
                 "p": round(float(r.pvalue), 3), "n": len(w)})

    # Lag structure. Fires FOLLOW strikes, so a real signal should
    # strengthen at positive lag. If it strengthens at negative lag,
    # that is noise -- effects do not precede causes.
    n = (m[m["week"].isin(full)].groupby("week")
         .agg(exc=("excess", "sum"), obs=("observed_drones", "sum"))
         .reset_index())
    lags = []
    for L in (-2, -1, 0, 1, 2):
        d = pd.DataFrame({"x": n["exc"], "y": n["obs"].shift(-L)}).dropna()
        if len(d) > 3:
            r = spearmanr(d["x"], d["y"])
            lags.append({"lag (weeks)": L,
                         "meaning": ("fires lead strikes" if L < 0
                                     else "same week" if L == 0
                                     else "fires lag strikes"),
                         "Spearman": round(float(r.statistic), 3),
                         "n": len(d)})
    return pd.DataFrame(rows), pd.DataFrame(lags)


def decline_table() -> pd.DataFrame | None:
    """Wartime vs pre-war detections, like for like, by war exposure."""
    if not (SCORED.exists() and BASELINE.exists()):
        return None
    wk = pd.read_csv(SCORED)
    base = pd.read_csv(BASELINE)
    weeks = sorted(wk["week"].unique())
    now = wk.groupby("oblast")["detections"].sum()
    pre = base[base["week"].isin(weeks)].groupby("oblast")["baseline_mean"].sum()
    t = pd.concat([pre.rename("pre"), now.rename("now")], axis=1).fillna(0.0)

    def zone(o):
        return ("Front line and occupied" if o in FRONT_ZONE
                else "Western rear" if o in WEST_ZONE else "Centre")
    t["zone"] = [zone(o) for o in t.index]
    g = t.groupby("zone")[["pre", "now"]].sum()
    g.loc["National"] = g.sum()
    g["change"] = (100 * (g["now"] / g["pre"] - 1)).round(0)
    g = g.reindex(["Front line and occupied", "Centre", "Western rear",
                   "National"])
    return pd.DataFrame({
        "Zone": g.index,
        "Pre-war mean (2017–21)": g["pre"].round(0).astype(int),
        "2026": g["now"].round(0).astype(int),
        "Change": [f"{v:+,.0f}%" for v in g["change"]]})


_sc = scored_table()
if _sc is not None and not _sc.empty:
    _test = _sc[_sc["Signal"].str.contains("night-only")]
    _tv = float(_test["Spearman"].iloc[0]) if not _test.empty else float("nan")
    _mdl = _sc[_sc["Signal"].str.contains("Deployed model")]
    _mv = float(_mdl["Spearman"].iloc[0]) if not _mdl.empty else float("nan")

    st.error(
        f"### The signal failed, and that is the result\n\n"
        f"Night-only thermal excess ranks the oblasts at **Spearman "
        f"{_tv:.3f}**. The deployed allocation scores **{_mv:.3f}** on the "
        f"same 779 records. The threshold published before the pull was "
        f"0.60. **{_tv:.3f} is below it, so the method is reported and not "
        f"wired in.**",
        icon="🚫",
    )

    st.markdown(
        "#### The line that matters\n"
        "**Fire detections from 2017–2021 — years before the invasion — rank "
        "the oblasts better than the corrected war-time signal does.** A "
        "signal recorded before any of these strikes happened 'predicts' "
        "them better than one recorded during them.\n\n"
        "Ukraine's fires and Russia's targets are both concentrated where "
        "the industry, farmland and infrastructure are, so a raw count "
        "inherits most of its apparent skill from static geography. The "
        "corrections work — and that is exactly why the number falls. "
        "Stripping the persistent sources, the daytime passes and the "
        "pre-war seasonal mean removes the geography, and takes most of the "
        "apparent skill with it, because the geography *was* the skill."
    )

    st.dataframe(_sc, use_container_width=True, hide_index=True)
    st.caption(
        "Ranked against drones actually observed, 5 May – 7 Jul 2026, 779 "
        "oblast-day records. Read the Spearman column: Pearson is dominated "
        "by Kyiv City and Kharkiv, which are extreme on both axes. Computed "
        "live from the committed CSVs, not transcribed."
    )

    with st.expander("Falsifier outcomes — the four tests published in advance"):
        st.markdown(
            "| falsifier | threshold | measured | outcome |\n"
            "|---|---|---|---|\n"
            "| Excess is land use, not war | pre-war r > 0.5 | **0.377** | "
            "**passed** — the corrections did their job |\n"
            "| Same test on the *raw* count | pre-war r > 0.5 | **0.654** | "
            "**fired** — the uncorrected count is land use |\n"
            "| Excess ranks no better than population | pop ≥ 0.468 | "
            "**0.210** | **passed** — excess beats population |\n"
            "| Night-only is a filter artefact | rankings diverge | "
            "**gap 0.085** | **fired, partially** |\n\n"
            "The last one is the one to sit with. Night-only scores 0.468 "
            "and all-hours scores 0.554; the two rankings still agree with "
            "each other at 0.897, so the filter is not inventing a signal — "
            "but a 0.09 swing in skill from one defensible filter choice "
            "means the headline number is not stable to a decision made on "
            "reasoning rather than data. Both are below 0.60, so the verdict "
            "is unchanged either way."
        )
        st.markdown(
            "**A fifth finding, not predicted in advance.** The model's "
            "worst flaw is its distance bias. Thermal excess correlates with "
            "distance from the border at **−0.518**; actual strikes "
            "correlate at **−0.883**. The thermal signal has a *weaker* "
            "distance gradient than the strikes it would have to correct — "
            "so even at a low blend weight it would have pulled the "
            "allocation the wrong way on the exact error it was recruited "
            "to fix."
        )

    with st.expander("\"Has the heat signature collapsed since the "
                     "invasion?\" — no, it rose 353%"):
        dec = decline_table()
        if dec is not None:
            st.markdown(
                "Same weeks of the year, night-only, industrial pixels "
                "masked, and the **same satellite** (Suomi-NPP) on both "
                "sides — so none of the change is extra platforms coming "
                "online."
            )
            st.dataframe(dec, use_container_width=True, hide_index=True)
            st.markdown(
                "**Why it looks like a collapse.** The raw pull logs really "
                "do show ~11,800 detections in five days of April 2017 "
                "against ~3,400 in five days of May 2026 — but that sets a "
                "peak against a trough. Ukraine's fire year has two huge "
                "spikes, spring stubble burning and harvest burning. The "
                "scored window sits in the gap between them and holds about "
                "**7%** of a normal year's fires; the April peak alone holds "
                "**20%**. That is the whole reason the method uses a "
                "per-week seasonal baseline.\n\n"
                "**What a thermal satellite cannot see.** VIIRS flags fires "
                "of roughly a hundred square metres and up. A tank engine is "
                "about one square metre. Massed or dispersed, moving or "
                "parked, **armour is invisible to this instrument** — so no "
                "FIRMS series can measure how vehicles are being used, in "
                "either direction.\n\n"
                "**Caveat.** Lviv, Volyn and Rivne have pre-war bases of "
                "11–13 detections over these ten weeks, so their individual "
                "multipliers are very noisy. The zone totals are stable; the "
                "per-oblast ratios are not."
            )
        else:
            st.caption("Needs firms_baseline.csv and firms_scored_window.csv.")

    with st.expander("\"Can you track missiles, drones or artillery — "
                     "before, during, after?\" — no, and here is the test"):
        st.markdown(
            "**The weapons themselves are invisible to this instrument, "
            "for two independent reasons.** VIIRS detection scales as "
            "area x T^4. Against a 100 m² flaming front at ~1100 K as the "
            "rough edge of detectability, a tank engine deck at 500 K sits "
            "at **0.0004x** and a Shahed's piston exhaust at "
            "**0.0001x** — three to four orders of magnitude down. "
            "Separately, **dwell**: Suomi-NPP crosses Ukraine about twice a "
            "day, while a muzzle flash lasts ~30 ms and a cruise missile "
            "crosses one 375 m pixel in ~1.5 s.\n\n"
            "The two barriers bind differently, which is the interesting "
            "part. **Armour and drones fail on brightness** — no revisit "
            "rate would fix them. **Artillery fails on timing**: a muzzle "
            "flash is only one order down on brightness, brighter than a "
            "cruise-missile plume, and is invisible because it lasts 30 "
            "milliseconds. What FIRMS sees is never the weapon, only the "
            "**impact fire** it leaves.\n\n"
            "**So we tested the thing that can be tested**: does thermal "
            "excess track strikes *over time*, with geography taken out? "
            "Sections 5–9 only ever tested whether it ranks *oblasts*."
        )
        tt = temporal_table()
        if tt is not None:
            tests, lags = tt
            st.dataframe(tests, hide_index=True, use_container_width=True)
            st.error(
                "**Remove geography and the signal is zero.** Not weak — "
                "absent, the sign wandering either side of nil with no "
                "p-value below 0.45. Note the first two rows: including the "
                "truncated ISO week 28 (two observed days, against a full "
                "week of thermal data) gives +0.212, reportable as a faint "
                "positive. Drop it and that becomes -0.083. The only "
                "apparent temporal signal here was a truncation artifact."
            )
            st.markdown(
                "**The lag structure agrees.** Fires must *follow* strikes, "
                "so a real signal should strengthen at positive lag. It does "
                "the opposite — which is the shape of noise, not causation."
            )
            st.dataframe(lags, hide_index=True, use_container_width=True)
            st.caption(
                "Nine full weeks from one season, in the low trough of the "
                "fire year, is a very small temporal sample. This cannot "
                "rule out a signal a full year would expose; it rules out "
                "one strong enough to wire in on this evidence. And "
                "\"after\" does not exist — the war is ongoing, so the "
                "post-war seasonal normal that would make a third period "
                "measurable cannot be computed yet."
            )
        else:
            st.caption("Needs firms_scored_window.csv and observations.csv.")

    with st.expander("What this does not say"):
        st.markdown(
            "It does not say FIRMS is useless for Ukraine. It says "
            "**oblast-level weekly thermal excess does not rank Ukrainian "
            "oblasts by drone-strike load better than a simple "
            "distance-and-target model already does.**\n\n"
            "Narrower uses are untouched by this result: confirming a "
            "specific reported strike, dating an ignition at a named "
            "facility, measuring damage at a refinery. Those are point "
            "queries, where a detection is evidence about one place at one "
            "time and no spatial ranking is involved.\n\n"
            "Two routes might rescue the spatial version, neither attempted "
            "here: a much finer grid, where aggregation does not average the "
            "war signal away into oblast totals, and an explicit land-use "
            "control — cropland fraction per cell — instead of a pre-war "
            "count that absorbs it."
        )
    st.divider()


# ----------------------------------------------------------------- loaders
@st.cache_data(show_spinner=False)
def load_csv(path_str: str, mtime: float) -> pd.DataFrame:
    """mtime is in the signature so the cache invalidates on a fresh pull."""
    df = pd.read_csv(path_str)
    for c in ("acq_week_start",):
        if c in df.columns:
            df[c] = pd.to_datetime(df[c], errors="coerce")
    return df


def read(path: Path) -> pd.DataFrame | None:
    if not path.exists():
        return None
    return load_csv(str(path), path.stat().st_mtime)


war = read(WAR)
have_real = war is not None and not war.empty

# ------------------------------------------------------- no data: say so
if not have_real:
    st.warning(
        "**No FIRMS data pulled yet, so this page has no numbers on it.** "
        "That is deliberate — the alternative would be showing you something "
        "invented.",
        icon="🔑",
    )
    st.subheader("Three commands to fill it")
    st.markdown(
        "A MAP_KEY is free and arrives by email in a minute or two from "
        "[firms.modaps.eosdis.nasa.gov/api/map_key/]"
        "(https://firms.modaps.eosdis.nasa.gov/api/map_key/). "
        "It is rate-limited to 5,000 transactions per 10 minutes, which is "
        "far more than this needs."
    )
    st.code(
        "# 1. prove the pipeline runs — no key needed\n"
        "python3 drone_app/firms_ingest.py --selftest\n\n"
        "# 2. build the pre-war seasonal baseline (2017-2021, one-off, slow)\n"
        "python3 drone_app/firms_ingest.py --map-key YOURKEY --baseline\n\n"
        "# 3. the scored window: the dates observations.csv covers, which\n"
        "#    is the only window where a score against ground truth exists\n"
        "python3 drone_app/firms_ingest.py --map-key YOURKEY \\\n"
        "    --war-from 2026-05-05 --war-to 2026-07-07 \\\n"
        "    --out firms_scored_window.csv\n\n"
        "# 4. the rolling monitoring window (no ground-truth overlap)\n"
        "python3 drone_app/firms_ingest.py --map-key YOURKEY --war-days 120",
        language="bash",
    )
    st.caption(
        "Step 2 is the expensive one and only has to run once. Skip it and "
        "step 3 still works, but it writes raw counts with no seasonal "
        "correction — which over Donbas in April measures the stubble "
        "burning, not the war."
    )

    if SYNTH.exists():
        with st.expander("Inspect the pipeline on synthetic data "
                         "(fabricated numbers — not a measurement)"):
            synth = read(SYNTH)
            st.error(
                "Every value below was generated by `--selftest` to exercise "
                "the code. It describes nothing about Ukraine and must never "
                "be quoted.",
                icon="🧪",
            )
            st.dataframe(synth, use_container_width=True, hide_index=True)

# --------------------------------------------------------- data: analyse
else:
    has_excess = "excess" in war.columns and war["excess"].notna().any()
    night_only = bool(war["night_only"].iloc[0]) if "night_only" in war else True

    if "acq_week_start" in war.columns and war["acq_week_start"].notna().any():
        w_lo = war["acq_week_start"].min().date()
        w_hi = war["acq_week_start"].max().date()
    else:
        w_lo = w_hi = None

    if not has_excess:
        st.error(
            "This pull has **no pre-war baseline**, so the seasonal confound "
            "is still in the numbers. Counts below are raw. Run "
            "`--baseline` before reading anything into them.",
            icon="🌾",
        )

    k = st.columns(4)
    k[0].metric("Detections in window", f"{int(war['detections'].sum()):,}")
    k[1].metric("Oblast-weeks", f"{len(war):,}")
    k[2].metric("Window", f"{w_lo} → {w_hi}" if w_lo else "—")
    k[3].metric("Overpass filter", "night only" if night_only else "all hours")

    donbas = war[war["oblast"].isin(DONBAS)]
    if has_excess and not donbas.empty:
        st.metric(
            f"Donbas thermal excess ({' + '.join(DONBAS)})",
            f"{donbas['excess'].sum():+,.0f} detections over pre-war baseline",
        )

    # ---- Donbas over time: observed against its own seasonal baseline ----
    if not donbas.empty:
        st.subheader("Donbas, week by week, against its own pre-war normal")
        agg = (donbas.groupby("acq_week_start")
               .agg(detections=("detections", "sum"),
                    baseline=("baseline_mean", "sum"))
               .reset_index().sort_values("acq_week_start"))

        fig, ax = plt.subplots(figsize=(11, 4.2))
        fig.patch.set_facecolor("white")
        ax.plot(agg["acq_week_start"], agg["detections"], color=FIRE, lw=2.2,
                label="Observed night detections")
        if has_excess:
            ax.plot(agg["acq_week_start"], agg["baseline"], color=NEUTRAL,
                    lw=2.0, ls="--", label="Pre-war seasonal normal")
            ax.fill_between(agg["acq_week_start"], agg["baseline"],
                            agg["detections"],
                            where=agg["detections"] >= agg["baseline"],
                            color=FIRE, alpha=0.18, label="Excess")
        if len(agg):
            last = agg.iloc[-1]
            ax.annotate(f"{last['detections']:,.0f}",
                        xy=(last["acq_week_start"], last["detections"]),
                        xytext=(6, 4), textcoords="offset points",
                        color=FIRE, fontweight="bold", fontsize=10)
        ax.set_ylabel("Detections per week", color=INK2)
        ax.grid(True, axis="y", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
        ax.legend(frameon=False, fontsize=9)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption(
            "Same units on one axis — these are both counts per week, so "
            "there is no second scale to misalign. The dashed line is what "
            "this week of the year normally looks like in these two oblasts, "
            "averaged over 2017-2021, after the persistent-source mask."
        )
        with st.expander("Table view — Donbas weekly"):
            st.dataframe(agg, use_container_width=True, hide_index=True)

    # ---- excess by oblast ----
    if has_excess:
        st.subheader("Thermal excess by oblast")
        by = (war.groupby("oblast")["excess"].sum()
              .sort_values(ascending=True).reset_index())
        fig, ax = plt.subplots(figsize=(10, max(4.0, 0.33 * len(by))))
        fig.patch.set_facecolor("white")
        colors = [FIRE if o in DONBAS else NEUTRAL for o in by["oblast"]]
        ax.barh(by["oblast"], by["excess"], color=colors, height=0.68)
        for y, v in enumerate(by["excess"]):
            ax.text(v + (abs(by["excess"]).max() * 0.01 if v >= 0
                         else -abs(by["excess"]).max() * 0.01),
                    y, f"{v:+,.0f}", va="center",
                    ha="left" if v >= 0 else "right",
                    fontsize=8.5, color=INK2)
        ax.axvline(0, color=INK, lw=1.0)
        ax.set_xlabel("Detections above pre-war seasonal normal", color=INK2)
        ax.grid(True, axis="x", color=GRID, lw=0.8)
        ax.set_axisbelow(True)
        for sp in ("top", "right", "left"):
            ax.spines[sp].set_visible(False)
        ax.tick_params(labelsize=9)
        fig.tight_layout()
        st.pyplot(fig, use_container_width=True)
        plt.close(fig)
        st.caption("Donbas highlighted. Luhansk is almost entirely occupied "
                   "and is not in the forecast's oblast set; it is shown "
                   "because the thermal record does not care who holds the "
                   "ground, and excluded from the test below.")
        with st.expander("Table view — excess by oblast"):
            st.dataframe(by.sort_values("excess", ascending=False),
                         use_container_width=True, hide_index=True)

    # ---- THE TEST ----
    st.subheader("The test: does thermal excess beat the model at *where*?")
    try:
        from firms_ingest import validate_against_observations
        v = validate_against_observations(war)
    except Exception as exc:                            # noqa: BLE001
        v = {"status": f"validation failed: {exc}"}

    if v.get("status") != "ok":
        st.warning(
            f"Not scored: {v.get('status')}. "
            "The 779 observation records run 5 May – 7 Jul 2026; a thermal "
            "pull has to overlap that window to be comparable. Use "
            "`--war-days` large enough to reach back into it, or pull the "
            "archive for those dates with a `_SP` source.",
            icon="📏",
        )
    else:
        st.markdown(
            f"Both columns answer the same question against the same "
            f"{v['n_oblasts']} oblasts and the same "
            f"{v['obs_records']:,} observation records "
            f"({v['obs_window'][0]} → {v['obs_window'][1]}): **how well does "
            f"this signal rank the oblasts by how much actually landed on "
            f"them?**"
        )
        rows = [
            {"signal": "FIRMS thermal excess",
             "pearson r": v.get("pearson_excess"),
             "spearman r": v.get("spearman_excess")},
            {"signal": "Deployed oblast model",
             "pearson r": v.get("pearson_model"),
             "spearman r": v.get("spearman_model")},
        ]
        st.dataframe(pd.DataFrame(rows).round(3),
                     use_container_width=True, hide_index=True)
        pe, pm = v.get("pearson_excess"), v.get("pearson_model")
        if pe is not None and pm is not None:
            if pe > pm:
                st.success(
                    f"Thermal excess ranks the oblasts better than the "
                    f"deployed allocation ({pe:.3f} vs {pm:.3f}). That makes "
                    f"it a candidate input to the spatial term — not a "
                    f"replacement, and not evidence about volume.",
                    icon="✅",
                )
            else:
                st.info(
                    f"Thermal excess does **not** beat the deployed "
                    f"allocation ({pe:.3f} vs {pm:.3f}). Reported as found. "
                    f"A negative result here is the cheapest thing on this "
                    f"page: it says don't wire it in.",
                    icon="➖",
                )
        st.caption(
            "Spearman is the one to read. Pearson is dominated by Kyiv City "
            "and Kharkiv, which are extreme on both axes; rank correlation "
            "asks the question the allocation actually has to get right."
        )

# ------------------------------------------------------- method, always on
st.divider()
st.subheader("The confound, and the three things done about it")
st.markdown(
    "Over Donbas most thermal detections have nothing to do with the war. "
    "Eastern Ukraine is farmland and heavy industry at once: stubble burning "
    "in spring and autumn, coke batteries, steel plants, slag heaps, flares. "
    "Raw counts measure the agricultural calendar. Three corrections, in the "
    "order applied:"
)
st.markdown(
    "1. **Persistent-source mask.** Any ~1 km cell that lit up in ≥6 "
    "distinct months of 2017-2021 is a factory, a flare or a tip, not an "
    "event. Dropped from both the war window and the baseline.\n"
    "2. **Night overpass only.** Agricultural burning is a daytime "
    "activity; strike ignitions burn through the night. Keeping only "
    "`daynight == 'N'` (~01:30 local for Suomi-NPP) removes most of the farm "
    "signal and costs about half the observations. `--all-hours` turns it "
    "off.\n"
    "3. **Seasonal baseline.** For each oblast and each ISO week of the "
    "year, the mean night count over 2017-2021. The reported figure is "
    "**excess = observed − that mean**, so a normal April nets to roughly "
    "zero."
)

counts = []
if MASK.exists():
    try:
        counts.append(f"persistent-source mask: "
                      f"{len(pd.read_csv(MASK)):,} cells")
    except Exception:                                    # noqa: BLE001
        pass
if BASELINE.exists():
    try:
        b = pd.read_csv(BASELINE)
        counts.append(f"baseline: {b['oblast'].nunique()} oblasts × "
                      f"{b['week'].nunique()} weeks of the year")
    except Exception:                                    # noqa: BLE001
        pass
if counts:
    st.caption("Built on this machine — " + "; ".join(counts) + ".")
else:
    st.caption("Neither the mask nor the baseline has been built yet.")

with st.expander("Limits — read before quoting any of this"):
    st.markdown(
        "- **Lagging, not leading.** Fires follow strikes. This cannot "
        "forecast volume and is not wired into anything that does.\n"
        "- **Cloud suppresses detections.** A quiet week can be a cloudy "
        "week. Nothing here corrects for cloud fraction, so the series has a "
        "weather term in it that is not modelled.\n"
        "- **Two overpasses a day is a sample, not a census.** A fire that "
        "starts and burns out between passes is invisible. Night-only makes "
        "this worse, deliberately.\n"
        "- **Occupied territory reports differently.** Luhansk, Crimea and "
        "the occupied parts of Donetsk and Zaporizhzhia have no comparable "
        "ground-truth stream, so the thermal series there cannot be "
        "validated at all. That is exactly half of Donbas.\n"
        "- **The baseline years are pre-invasion, not pre-war.** 2017-2021 "
        "already contains the 2014-onward Donbas conflict at low intensity. "
        "The baseline therefore over-states 'peace' in Donetsk and Luhansk "
        "specifically, which biases their excess *downward*.\n"
        "- **The mask is blunt.** A 6-month threshold drops genuinely "
        "repeatedly-struck sites — a refinery hit monthly looks like a "
        "refinery flaring monthly. This throws away real signal to avoid a "
        "worse error, and the trade is not tuned.\n"
        "- **Agriculture changed.** Mined and abandoned fields do not get "
        "burned. Some of the measured 'excess' over Donbas may be the "
        "*absence* of farming showing up against a baseline that assumed "
        "it — an effect that runs the other way and is not separated here.\n"
        "- **The validation window is 9 weeks and ends 7 Jul 2026.** Any "
        "correlation reported above is measured on that window, which is "
        "before the jet-drone era began in mid-August."
    )

st.caption("Pipeline: `drone_app/firms_ingest.py` · "
           "Method: `concepts/thermal-signature.md` · "
           "Data: NASA FIRMS (VIIRS 375 m), free MAP_KEY · "
           "Diagnostics: `analysis/model_diagnostics.py`")
