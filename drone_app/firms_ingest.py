"""
NASA FIRMS thermal-anomaly ingestion, as an independent spatial check on the
drone-strike forecast.

    python3 drone_app/firms_ingest.py --map-key YOURKEY --war-days 120
    python3 drone_app/firms_ingest.py --map-key YOURKEY --baseline      # one-off
    python3 drone_app/firms_ingest.py --selftest                        # no key

WHY THIS EXISTS
---------------
`analysis/model_diagnostics.py` found that the oblast allocation in
`weekly_forecast.csv` has a distance bias: it over-states Lviv by 40x and
under-states Sumy by 3x, measured against 779 oblast-day records that run
5 May - 7 Jul 2026 and then stop. The spatial side of the model is the part
with the least data behind it and the largest known error.

FIRMS is the only independent, continuously-updating, physically-measured
spatial signal available for free. Satellites detect thermal anomalies at
375 m (VIIRS) twice a day. Strikes that start fires show up in it, and the
record is global, keyless-free, and goes back to 2012 -- which is what makes
a pre-war baseline possible.

WHAT IT CANNOT DO
-----------------
It is not a leading indicator. Fires follow strikes; nothing here predicts
tomorrow's launch count, and no part of this module feeds the volume
forecast. The only claim on offer is that thermal excess is informative
about *where* the load lands, which is precisely the weak axis.

THE CONFOUND, AND THE THREE THINGS DONE ABOUT IT
------------------------------------------------
Over Donbas, most thermal detections have nothing to do with the war.
Eastern Ukraine is farmland and heavy industry at once: stubble burning in
spring and autumn, coke batteries, steel plants, slag heaps and flares.
Raw counts measure the agricultural calendar, not the campaign. Three
corrections, in the order they are applied:

  1. PERSISTENT-SOURCE MASK. Any ~1 km cell that lit up in at least
     `--persist-months` distinct months of the pre-war period is a factory,
     a flare or a tip, not an event. Dropped outright, war and baseline
     alike.

  2. NIGHT ONLY (default). Agricultural burning is a daytime activity;
     ignitions from strikes burn through the night. Keeping only the
     `daynight == 'N'` overpass (~01:30 local for SNPP) removes most of the
     farm signal at the cost of roughly half the observations. `--all-hours`
     turns it off and the page reports both.

  3. SEASONAL BASELINE. For each oblast and each ISO week of the year, the
     mean night count over the pre-war years (default 2017-2021). The
     reported quantity is EXCESS = observed - baseline, so a normal April
     in Kharkiv nets to about zero and only the departure survives.

None of the three is sufficient on its own and the residual confound is
real: cloud cover suppresses detections, the two overpasses are a sample
rather than a census, and occupied territory is not reported the way
Ukrainian-controlled territory is. Limits are listed at the bottom of
`concepts/thermal-signature.md`.

API NOTES (verified against firms.modaps.eosdis.nasa.gov/api/ on 2026-11-30)
----------------------------------------------------------------------------
    /api/area/csv/[MAP_KEY]/[SOURCE]/[AREA_COORDINATES]/[DAY_RANGE]/[DATE]

  * AREA_COORDINATES is "west,south,east,north" -- longitude first.
  * DAY_RANGE is 1..5. Longer spans are chunked here.
  * DATE is optional; without it the endpoint returns the most recent days.
  * MAP_KEY is free (firms.modaps.eosdis.nasa.gov/api/map_key/, emailed) and
    rate-limited to 5000 transactions per 10 minutes.
  * SOURCE: *_NRT products are near-real-time, *_SP are standard processing
    and are what the archive years must come from.

The CSV column list is NOT documented on the endpoint page, so the parser
below normalises whatever arrives rather than assuming a schema: it accepts
either the VIIRS fields (bright_ti4 / bright_ti5, letter confidence) or the
MODIS ones (brightness / bright_t31, numeric confidence).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import math
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR / "data"
GEOJSON = DATA_DIR / "ukraine_oblasts.geojson"

WAR_OUT = DATA_DIR / "firms_oblast_weekly.csv"
BASELINE_OUT = DATA_DIR / "firms_baseline.csv"
MASK_OUT = DATA_DIR / "firms_persistent_cells.csv"
SELFTEST_OUT = DATA_DIR / "firms_oblast_weekly_SYNTHETIC.csv"

API = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"
MAX_DAY_RANGE = 5                      # API ceiling, not a choice

# Ukraine, generous: west, south, east, north (longitude first).
UKRAINE_BBOX = (22.0, 44.0, 40.5, 52.5)

# The two oblasts the Donbas question is actually about. Luhansk is almost
# entirely occupied and is NOT in the forecast's oblast set (see
# acled_ingest.OBLAST_CANONICAL, which maps it to None); it is collected
# here because the thermal record does not care who holds the ground, and
# is reported separately rather than mixed into the forecast comparison.
DONBAS = ("Donetsk", "Luhansk")

PREWAR_YEARS = (2017, 2018, 2019, 2020, 2021)
INVASION = date(2022, 2, 24)

# ---------------------------------------------------------------- geometry


def _rings(geom: dict) -> list[list[list[float]]]:
    """Every linear ring in a Polygon or MultiPolygon, outer rings first."""
    t = geom.get("type")
    if t == "Polygon":
        return [geom["coordinates"]]
    if t == "MultiPolygon":
        return list(geom["coordinates"])
    raise ValueError(f"unsupported geometry {t!r}")


def _in_ring(lon: float, lat: float, ring: list[list[float]]) -> bool:
    """Ray-casting point-in-polygon. Avoids a shapely/geopandas dependency,
    which the app's venv has but a bare `python3` run does not."""
    inside = False
    n = len(ring)
    j = n - 1
    for i in range(n):
        xi, yi = ring[i][0], ring[i][1]
        xj, yj = ring[j][0], ring[j][1]
        if (yi > lat) != (yj > lat):
            denom = yj - yi
            if denom != 0.0 and lon < (xj - xi) * (lat - yi) / denom + xi:
                inside = not inside
        j = i
    return inside


# geoBoundaries' ADM1 spellings -> the names used in oblast_features.csv and
# observations.csv. Keyed on shapeISO where the name alone is ambiguous.
#
# The trap: the file carries BOTH "Kyiv Oblast" (UA-32) and "Kyiv" (UA-30,
# the city, a separate 839 km2 ADM1 unit). Stripping " Oblast" collapses the
# two into one name and silently merges the capital into the surrounding
# oblast -- which matters here more than anywhere, because Kyiv City is the
# single most-struck unit in observations.csv.
ISO_CANONICAL = {
    "UA-30": "Kyiv City",
    "UA-32": "Kyiv Oblast",
}
NAME_CANONICAL = {
    "Odessa": "Odesa",
    "Zaporizhia": "Zaporizhzhia",
}

# Collected because the thermal record does not care who holds the ground,
# but outside the forecast's oblast set, so never mixed into the comparison
# against observations.csv.
OUTSIDE_FORECAST = ("Luhansk", "Autonomous Republic of Crimea", "Sevastopol")


class OblastIndex:
    """Point -> oblast name, with a bounding-box pre-filter.

    Polygons are tested smallest-first so that an enclave beats the unit
    that surrounds it: Kyiv City sits inside Kyiv Oblast's bounding box and
    must win the lookup."""

    def __init__(self, path: Path = GEOJSON):
        gj = json.loads(path.read_text())
        self.entries = []
        for feat in gj["features"]:
            props = feat.get("properties", {})
            raw = (props.get("shapeName") or props.get("name")
                   or props.get("NAME_1") or "").strip()
            iso = (props.get("shapeISO") or "").strip()
            name = ISO_CANONICAL.get(iso)
            if not name:
                stripped = raw[:-len(" Oblast")].strip() \
                    if raw.endswith(" Oblast") else raw
                name = NAME_CANONICAL.get(stripped, stripped)
            if not name:
                continue
            for poly in _rings(feat["geometry"]):
                outer, holes = poly[0], poly[1:]
                xs = [p[0] for p in outer]
                ys = [p[1] for p in outer]
                bbox = (min(xs), min(ys), max(xs), max(ys))
                self.entries.append({
                    "name": name,
                    "bbox": bbox,
                    "area": (bbox[2] - bbox[0]) * (bbox[3] - bbox[1]),
                    "outer": outer,
                    "holes": holes,
                })
        if not self.entries:
            raise RuntimeError(f"no usable polygons in {path}")
        self.entries.sort(key=lambda e: e["area"])

    @property
    def names(self) -> list[str]:
        return sorted({e["name"] for e in self.entries})

    def lookup(self, lon: float, lat: float) -> str | None:
        for e in self.entries:
            w, s, x, n = e["bbox"]
            if not (w <= lon <= x and s <= lat <= n):
                continue
            if not _in_ring(lon, lat, e["outer"]):
                continue
            if any(_in_ring(lon, lat, h) for h in e["holes"]):
                continue
            return e["name"]
        return None

    def assign(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add an `oblast` column. Unmatched points (sea, Russia, Belarus,
        Moldova) get NaN and are dropped by the caller, loudly."""
        cache: dict[tuple[float, float], str | None] = {}
        out = []
        for lon, lat in zip(df["longitude"].to_numpy(),
                            df["latitude"].to_numpy()):
            # ~1 km cache key: FIRMS repeats pixel centres constantly.
            key = (round(float(lon), 2), round(float(lat), 2))
            if key not in cache:
                cache[key] = self.lookup(float(lon), float(lat))
            out.append(cache[key])
        df = df.copy()
        df["oblast"] = out
        return df


# ------------------------------------------------------------------ client


def _normalise(df: pd.DataFrame) -> pd.DataFrame:
    """Map whichever schema arrived onto one set of names.

    VIIRS gives bright_ti4/bright_ti5 and a letter confidence (l/n/h);
    MODIS gives brightness/bright_t31 and a 0-100 confidence. Both are
    accepted; `confidence_rank` is the common 0/1/2 encoding."""
    df = df.rename(columns={c: c.strip().lower() for c in df.columns})

    if "bright_ti4" in df.columns:
        df["brightness_k"] = pd.to_numeric(df["bright_ti4"], errors="coerce")
    elif "brightness" in df.columns:
        df["brightness_k"] = pd.to_numeric(df["brightness"], errors="coerce")
    else:
        df["brightness_k"] = np.nan

    for col in ("latitude", "longitude", "frp"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
        else:
            df[col] = np.nan

    conf = df.get("confidence")
    if conf is None:
        df["confidence_rank"] = 1
    else:
        as_num = pd.to_numeric(conf, errors="coerce")
        if as_num.notna().mean() > 0.5:          # MODIS: 0-100
            df["confidence_rank"] = pd.cut(
                as_num, [-1, 29, 79, 101], labels=[0, 1, 2]).astype(float)
        else:                                     # VIIRS: l / n / h
            df["confidence_rank"] = (conf.astype(str).str.strip().str.lower()
                                     .map({"l": 0, "n": 1, "h": 2}))
        df["confidence_rank"] = df["confidence_rank"].fillna(1).astype(int)

    if "daynight" in df.columns:
        df["night"] = (df["daynight"].astype(str).str.strip().str.upper()
                       .eq("N"))
    else:
        df["night"] = False

    df["acq_date"] = pd.to_datetime(df.get("acq_date"), errors="coerce")
    df = df.dropna(subset=["latitude", "longitude", "acq_date"])
    keep = ["latitude", "longitude", "acq_date", "frp", "brightness_k",
            "confidence_rank", "night"]
    return df[keep].reset_index(drop=True)


def fetch_window(map_key: str, source: str, start: date, days: int,
                 bbox=UKRAINE_BBOX, timeout: int = 90) -> pd.DataFrame:
    """One API call. `days` must be 1..5."""
    if not 1 <= days <= MAX_DAY_RANGE:
        raise ValueError(f"day range {days} outside 1..{MAX_DAY_RANGE}")
    area = ",".join(str(c) for c in bbox)
    url = f"{API}/{map_key}/{source}/{area}/{days}/{start.isoformat()}"
    r = requests.get(url, timeout=timeout)
    r.raise_for_status()
    body = r.text.strip()
    # The endpoint signals trouble with a plain-text body, not a status code.
    if not body or "," not in body.split("\n", 1)[0]:
        raise RuntimeError(f"FIRMS returned no table for {start}: {body[:200]!r}")
    low = body[:400].lower()
    for bad in ("invalid", "error", "exceeded", "unauthorized"):
        if bad in low and "latitude" not in low:
            raise RuntimeError(f"FIRMS error for {start}: {body[:200]!r}")
    return _normalise(pd.read_csv(io.StringIO(body)))


def fetch_range(map_key: str, source: str, start: date, end: date,
                bbox=UKRAINE_BBOX, verbose: bool = True) -> pd.DataFrame:
    """Walk [start, end] in 5-day chunks. One failed chunk is reported and
    skipped rather than losing the whole pull."""
    frames, failures = [], []
    cur = start
    while cur <= end:
        span = min(MAX_DAY_RANGE, (end - cur).days + 1)
        try:
            part = fetch_window(map_key, source, cur, span, bbox)
            frames.append(part)
            if verbose:
                print(f"  {cur} +{span}d  {len(part):6d} detections")
        except Exception as exc:                        # noqa: BLE001
            failures.append((cur, span, str(exc)[:120]))
            if verbose:
                print(f"  {cur} +{span}d  FAILED: {str(exc)[:120]}")
        cur += timedelta(days=span)
    if failures and verbose:
        print(f"  {len(failures)} of "
              f"{len(frames) + len(failures)} chunks failed")
    if not frames:
        raise RuntimeError("every chunk failed; no data pulled")
    out = pd.concat(frames, ignore_index=True)
    out.attrs["failed_chunks"] = failures
    return out


def fetch_both(map_key: str, source: str, start: date, end: date,
               bbox=UKRAINE_BBOX) -> pd.DataFrame:
    """Union the archive and near-real-time products over one window.

    Neither product covers a long window on its own, and -- the trap -- a
    date outside a product's coverage returns ZERO ROWS, not an error. That
    is indistinguishable from a genuinely quiet week. Measured 2026-11-30:
    VIIRS_SNPP_SP served data to 2026-09-01 and nothing after; _NRT served
    2026-08-28 onward and nothing before. A 120-day pull from either one
    alone loses months of detections to apparent silence.

    So pull both, report each product's actual coverage, and de-duplicate
    on the overlap."""
    base = source.replace("_NRT", "").replace("_SP", "")
    frames = []
    for suffix in ("_SP", "_NRT"):
        prod = base + suffix
        try:
            part = fetch_range(map_key, prod, start, end, bbox, verbose=False)
        except Exception as exc:                        # noqa: BLE001
            print(f"  {prod:18s} unavailable: {str(exc)[:80]}")
            continue
        if part.empty:
            print(f"  {prod:18s} returned nothing")
            continue
        d = pd.to_datetime(part["acq_date"], errors="coerce")
        print(f"  {prod:18s} {len(part):7,} detections, "
              f"covering {d.min().date()} .. {d.max().date()}")
        frames.append(part)
    if not frames:
        raise RuntimeError("neither product returned data for this window")
    out = pd.concat(frames, ignore_index=True)
    keys = [c for c in ("latitude", "longitude", "acq_date", "acq_time")
            if c in out.columns]
    if keys:
        before = len(out)
        out = out.drop_duplicates(subset=keys)
        if before != len(out):
            print(f"  de-duplicated {before - len(out):,} rows in the "
                  f"product overlap")
    return out


# ---------------------------------------------------------------- pipeline


def cell_id(df: pd.DataFrame, places: int = 2) -> pd.Series:
    """~1 km grid key, used for the persistent-source mask."""
    return (df["latitude"].round(places).astype(str) + "_"
            + df["longitude"].round(places).astype(str))


def persistent_cells(prewar: pd.DataFrame, min_months: int = 6) -> set[str]:
    """Cells that lit up in >= min_months distinct pre-war months: steel,
    coke, flares, tips. These are infrastructure, not events."""
    d = prewar.copy()
    d["cell"] = cell_id(d)
    d["ym"] = d["acq_date"].dt.to_period("M")
    months = d.groupby("cell")["ym"].nunique()
    return set(months[months >= min_months].index)


def weekly_by_oblast(df: pd.DataFrame, night_only: bool = True,
                     min_confidence: int = 1) -> pd.DataFrame:
    """Detections per oblast per ISO week, after the quality filters."""
    d = df[df["confidence_rank"] >= min_confidence]
    if night_only:
        d = d[d["night"]]
    if d.empty:
        return pd.DataFrame(columns=["oblast", "year", "week", "detections",
                                     "frp_sum"])
    iso = d["acq_date"].dt.isocalendar()
    d = d.assign(year=iso["year"].to_numpy(), week=iso["week"].to_numpy())
    g = (d.groupby(["oblast", "year", "week"])
          .agg(detections=("latitude", "size"), frp_sum=("frp", "sum"))
          .reset_index())
    return g


def seasonal_baseline(prewar_weekly: pd.DataFrame,
                      n_years: int | None = None) -> pd.DataFrame:
    """Mean and sd of the pre-war count, per oblast per week-of-year.

    THE ZERO-WEEK TRAP. An oblast-week with no detections produces no row
    at all upstream, so a plain .mean() averages only over the years that
    happened to have a fire. A week that ran [40, 0, 0, 0, 0] across five
    years came out as 40, not 8 -- the baseline was inflated 1.22x overall,
    and only 18% of oblast-weeks had data in all five years. An inflated
    baseline deflates every excess figure computed against it, which is
    exactly how you manufacture a phantom 'wartime decline'.

    The denominator is therefore the number of years PULLED, not the number
    with a fire in them, and the sd is taken over the zero-filled vector.

    The sd is kept so the page can express excess in standard deviations as
    well as in raw counts -- a +20 excess means something different in
    Donetsk in April than in Volyn in January."""
    if n_years is None:
        n_years = int(prewar_weekly["year"].nunique())
    n_years = max(int(n_years), 1)
    g = (prewar_weekly.groupby(["oblast", "week"])["detections"]
         .agg(total="sum", sumsq=lambda x: float((x.astype(float) ** 2).sum()),
              years_with_fire="size")
         .reset_index())
    g["baseline_mean"] = g["total"] / n_years
    if n_years > 1:
        var = (g["sumsq"] - n_years * g["baseline_mean"] ** 2) / (n_years - 1)
        g["baseline_sd"] = np.sqrt(var.clip(lower=0.0))
    else:
        g["baseline_sd"] = np.nan
    g["baseline_years"] = n_years
    return g[["oblast", "week", "baseline_mean", "baseline_sd",
              "baseline_years", "years_with_fire"]]


def excess(war_weekly: pd.DataFrame, baseline: pd.DataFrame) -> pd.DataFrame:
    """EXCESS = observed - pre-war seasonal mean, per oblast-week."""
    m = war_weekly.merge(baseline, on=["oblast", "week"], how="left")
    m["baseline_mean"] = m["baseline_mean"].fillna(0.0)
    m["excess"] = m["detections"] - m["baseline_mean"]
    sd = m["baseline_sd"].replace(0.0, np.nan)
    m["excess_sd"] = m["excess"] / sd
    return m


def validate_against_observations(exc: pd.DataFrame,
                                  obs_path: Path = DATA_DIR / "observations.csv",
                                  model_path: Path = DATA_DIR / "updated_forecast.csv"
                                  ) -> dict:
    """THE TEST THIS MODULE EXISTS FOR.

    observations.csv holds 779 oblast-day records of drones actually
    reported over each oblast. If thermal excess carries spatial
    information about where the campaign lands, then the oblast ranking by
    summed excess should agree with the oblast ranking by observed drones
    over the same window -- and the question worth asking is whether it
    agrees BETTER than the deployed model's own allocation does.

    Returns Spearman and Pearson r for excess-vs-observed and, where
    weekly_forecast.csv is readable, the same pair for model-vs-observed on
    the identical oblast set. No claim is made here; the numbers are
    reported and the page prints them side by side."""
    out: dict = {"status": "ok"}
    if not obs_path.exists():
        return {"status": "no observations.csv"}

    obs = pd.read_csv(obs_path, parse_dates=["observation_date"])
    lo, hi = obs["observation_date"].min(), obs["observation_date"].max()
    out["obs_window"] = (lo.date().isoformat(), hi.date().isoformat())
    out["obs_records"] = int(len(obs))

    if "acq_week_start" in exc.columns:
        # week_start() yields datetime.date, and read_csv yields str; either
        # one raises TypeError against a Timestamp. Coerce, do not compare.
        wk_start = pd.to_datetime(exc["acq_week_start"], errors="coerce")
        out["thermal_window"] = (
            wk_start.min().date().isoformat() if wk_start.notna().any() else None,
            wk_start.max().date().isoformat() if wk_start.notna().any() else None)
        # A week counts if its 7-day span OVERLAPS the window. Testing the
        # week's start instead silently discards the first partial week --
        # the ISO week holding 5 May 2026 starts 4 May -- which moved the
        # headline correlation by 0.12 when this was wrong.
        e = exc[(wk_start <= hi) & (wk_start + pd.Timedelta(days=6) >= lo)]
    else:
        e = exc
    if e.empty:
        return {"status": "no thermal weeks overlap the observation window",
                "obs_window": out["obs_window"],
                "thermal_window": out.get("thermal_window"),
                "fix": "pull the observation window itself: "
                       f"--war-from {lo.date()} --war-to {hi.date()}"}

    obs_by = obs.groupby("oblast")["observed_drones"].sum()
    exc_by = e.groupby("oblast")["excess"].sum()
    joined = pd.concat([obs_by, exc_by], axis=1, join="inner").dropna()
    out["n_oblasts"] = int(len(joined))
    if len(joined) < 5:
        return {"status": f"only {len(joined)} oblasts overlap", **out}

    out["pearson_excess"] = float(joined.corr().iloc[0, 1])
    out["spearman_excess"] = float(joined.corr(method="spearman").iloc[0, 1])

    if model_path.exists():
        try:
            mod = pd.read_csv(model_path)
            # updated_forecast.csv carries the deployed allocation as `share`;
            # weekly_forecast.csv expresses the same thing as `Week total`.
            col = next((c for c in ("share", "Week total", "predicted_drones",
                                    "predicted") if c in mod.columns), None)
            out["model_column"] = col
            if col:
                mod_by = mod.groupby("oblast")[col].sum()
                j2 = pd.concat([obs_by, mod_by], axis=1, join="inner").dropna()
                out["n_oblasts_model"] = int(len(j2))
                out["pearson_model"] = float(j2.corr().iloc[0, 1])
                out["spearman_model"] = float(j2.corr(method="spearman").iloc[0, 1])
        except Exception as exc_:                       # noqa: BLE001
            out["model_error"] = str(exc_)[:160]
    return out


def week_start(year: int, week: int) -> date:
    return date.fromisocalendar(int(year), int(week), 1)


# -------------------------------------------------------------------- runs


def run_baseline(map_key: str, source: str, years=PREWAR_YEARS,
                 persist_months: int = 6, night_only: bool = True) -> None:
    print(f"Pre-war baseline, {years[0]}-{years[-1]}, source={source}")
    print("This is a large pull. It is a one-off; the result is cached in "
          f"{BASELINE_OUT.name}.")
    idx = OblastIndex()
    frames = []
    for y in years:
        print(f" {y}")
        frames.append(fetch_range(map_key, source,
                                  date(y, 1, 1), date(y, 12, 31)))
    raw = pd.concat(frames, ignore_index=True)
    print(f"{len(raw):,} pre-war detections in the box")

    mask = persistent_cells(raw, persist_months)
    pd.DataFrame({"cell": sorted(mask)}).to_csv(MASK_OUT, index=False)
    print(f"{len(mask):,} persistent cells masked -> {MASK_OUT.name}")

    raw = raw[~cell_id(raw).isin(mask)]
    tagged = idx.assign(raw)
    dropped = int(tagged["oblast"].isna().sum())
    tagged = tagged.dropna(subset=["oblast"])
    print(f"{dropped:,} detections outside Ukraine's oblasts, dropped")

    wk = weekly_by_oblast(tagged, night_only=night_only)
    base = seasonal_baseline(wk)
    base.to_csv(BASELINE_OUT, index=False)
    print(f"baseline for {base['oblast'].nunique()} oblasts x "
          f"{base['week'].nunique()} weeks -> {BASELINE_OUT.name}")


def run_war(map_key: str, source: str, days: int, night_only: bool = True,
            end: date | None = None, start: date | None = None,
            out_name: str | None = None) -> None:
    end = end or date.today()
    start = start or (end - timedelta(days=days - 1))
    if start > end:
        raise SystemExit(f"--war-from {start} is after --war-to {end}")
    print(f"War window {start} .. {end}")
    idx = OblastIndex()
    raw = fetch_both(map_key, source, start, end)
    print(f"{len(raw):,} detections in the box")

    if MASK_OUT.exists():
        mask = set(pd.read_csv(MASK_OUT)["cell"].astype(str))
        before = len(raw)
        raw = raw[~cell_id(raw).isin(mask)]
        print(f"persistent-source mask removed {before - len(raw):,} "
              f"({len(mask):,} cells)")
    else:
        print("WARNING: no persistent-source mask. Run --baseline first, or "
              "industrial heat will be counted as war signal.")

    tagged = idx.assign(raw)
    dropped = int(tagged["oblast"].isna().sum())
    tagged = tagged.dropna(subset=["oblast"])
    print(f"{dropped:,} detections outside Ukraine's oblasts, dropped")

    wk = weekly_by_oblast(tagged, night_only=night_only)
    if wk.empty:
        print("no rows survived the filters; nothing written")
        return
    wk["acq_week_start"] = [week_start(y, w) for y, w in
                            zip(wk["year"], wk["week"])]

    if BASELINE_OUT.exists():
        base = pd.read_csv(BASELINE_OUT)
        wk = excess(wk, base)
    else:
        print("WARNING: no baseline; writing raw counts with excess = NaN. "
              "Seasonal confound NOT removed.")
        wk["baseline_mean"] = np.nan
        wk["excess"] = np.nan
        wk["excess_sd"] = np.nan

    wk["night_only"] = night_only
    dest = DATA_DIR / out_name if out_name else WAR_OUT
    wk.to_csv(dest, index=False)
    print(f"{len(wk):,} oblast-weeks -> {dest.name}")

    donbas = wk[wk["oblast"].isin(DONBAS)]
    if not donbas.empty and donbas["excess"].notna().any():
        print(f"\nDonbas ({' + '.join(DONBAS)}): "
              f"{donbas['detections'].sum():,.0f} detections, "
              f"excess {donbas['excess'].sum():+,.0f} over baseline")

    v = validate_against_observations(wk)
    print("\nvalidation against observations.csv:")
    for k, val in v.items():
        print(f"  {k}: {val}")


def run_selftest() -> None:
    """Exercise every stage on generated data, with no API key.

    This proves the geometry, the mask, the baseline and the excess
    arithmetic run end to end. The numbers it prints are MANUFACTURED and
    describe nothing about Ukraine. The output file carries _SYNTHETIC in
    its name and the Streamlit page refuses to read it unless explicitly
    asked, so it cannot be mistaken for a measurement."""
    print("SELFTEST -- synthetic data. Every number below is fabricated.\n")
    idx = OblastIndex()
    print(f"geometry: {len(idx.entries)} polygons, "
          f"{len(idx.names)} oblasts")
    checks = [(37.80, 48.00, "Donetsk"),        # Donetsk city
              (39.30, 48.57, "Luhansk"),        # Luhansk city
              (30.52, 50.45, "Kyiv City"),      # the enclave
              (30.00, 50.90, "Kyiv Oblast"),    # just outside it
              (24.03, 49.84, "Lviv"),
              (30.73, 46.48, "Odesa"),          # spelling normalised
              (35.14, 47.84, "Zaporizhzhia"),   # spelling normalised
              (2.35, 48.86, None)]              # Paris: must miss
    bad = 0
    for lon, lat, want in checks:
        got = idx.lookup(lon, lat)
        ok = got == want
        bad += 0 if ok else 1
        print(f"  ({lon}, {lat}) -> {got!r}  "
              f"[{'ok' if ok else 'MISMATCH, want ' + repr(want)}]")
    if bad:
        raise SystemExit(f"{bad} geometry check(s) failed")

    feat = DATA_DIR / "oblast_features.csv"
    if feat.exists():
        known = set(pd.read_csv(feat)["oblast"])
        unmatched = sorted(set(idx.names) - known - set(OUTSIDE_FORECAST))
        print(f"\nnames not in oblast_features.csv: {unmatched or 'none'}")
        missing = sorted(known - set(idx.names))
        print(f"forecast oblasts with no polygon: {missing or 'none'}")
        if unmatched or missing:
            raise SystemExit("oblast name sets do not line up")

    rng = np.random.default_rng(20261130)
    def frame(start: date, n_days: int, per_day: int, factory: bool):
        rows = []
        for d in range(n_days):
            day = start + timedelta(days=d)
            for _ in range(per_day):
                rows.append({"latitude": 48.0 + rng.normal(0, 0.4),
                             "longitude": 37.8 + rng.normal(0, 0.4),
                             "acq_date": day, "frp": abs(rng.normal(8, 4)),
                             "brightness_k": 320.0, "confidence_rank": 2,
                             "night": bool(rng.random() < 0.5)})
            if factory:
                rows.append({"latitude": 48.123, "longitude": 37.456,
                             "acq_date": day, "frp": 40.0,
                             "brightness_k": 350.0, "confidence_rank": 2,
                             "night": True})
        return pd.DataFrame(rows)

    prewar = pd.concat([frame(date(y, 3, 1), 120, 3, True)
                        for y in PREWAR_YEARS], ignore_index=True)
    prewar["acq_date"] = pd.to_datetime(prewar["acq_date"])
    mask = persistent_cells(prewar, 6)
    print(f"\npersistent cells found: {len(mask)} (the planted factory "
          f"should be one of them)")
    assert mask, "mask should have caught the planted factory"

    prewar_clean = prewar[~cell_id(prewar).isin(mask)]
    base = seasonal_baseline(weekly_by_oblast(idx.assign(prewar_clean)))
    print(f"baseline rows: {len(base)}")

    war = frame(date(2026, 3, 1), 60, 9, True)           # 3x the pre-war rate
    war["acq_date"] = pd.to_datetime(war["acq_date"])
    war_clean = war[~cell_id(war).isin(mask)]
    wk = weekly_by_oblast(idx.assign(war_clean))
    wk["acq_week_start"] = [week_start(y, w) for y, w in
                            zip(wk["year"], wk["week"])]
    exc = excess(wk, base)
    print(f"war oblast-weeks: {len(exc)}, "
          f"total excess {exc['excess'].sum():+.0f} (should be clearly "
          f"positive: the synthetic war rate is 3x the synthetic baseline)")
    assert exc["excess"].sum() > 0

    exc["night_only"] = True
    exc.to_csv(SELFTEST_OUT, index=False)
    print(f"\nwrote {SELFTEST_OUT.name} -- synthetic, not for publication")
    print("\nPipeline runs end to end. Real numbers need a MAP_KEY:")
    print("  https://firms.modaps.eosdis.nasa.gov/api/map_key/")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1],
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--map-key", help="FIRMS MAP_KEY (free, emailed)")
    p.add_argument("--source", default="VIIRS_SNPP_NRT",
                   help="use a *_SP product for the baseline years")
    p.add_argument("--war-days", type=int, default=120)
    p.add_argument("--war-from", help="YYYY-MM-DD; overrides --war-days. "
                   "Use the observations.csv window to score the test.")
    p.add_argument("--war-to", help="YYYY-MM-DD; defaults to today")
    p.add_argument("--out", help="write to this filename in drone_app/data "
                   "instead of firms_oblast_weekly.csv")
    p.add_argument("--baseline", action="store_true",
                   help="build the pre-war seasonal baseline (large, one-off)")
    p.add_argument("--all-hours", action="store_true",
                   help="keep daytime detections too (more agricultural noise)")
    p.add_argument("--persist-months", type=int, default=6)
    p.add_argument("--selftest", action="store_true",
                   help="run the pipeline on synthetic data, no key needed")
    a = p.parse_args(argv)

    if a.selftest:
        run_selftest()
        return 0
    if not a.map_key:
        p.error("--map-key is required (or use --selftest). "
                "Free key: https://firms.modaps.eosdis.nasa.gov/api/map_key/")

    night = not a.all_hours
    if a.baseline:
        src = a.source if a.source.endswith("_SP") else "VIIRS_SNPP_SP"
        if src != a.source:
            print(f"baseline needs archive data; using {src}")
        run_baseline(a.map_key, src, persist_months=a.persist_months,
                     night_only=night)
    run_war(a.map_key, a.source, a.war_days, night_only=night,
            start=date.fromisoformat(a.war_from) if a.war_from else None,
            end=date.fromisoformat(a.war_to) if a.war_to else None,
            out_name=a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
