"""
Diagnostics on the forecast model, run against the repo's own stored data.

    python3 analysis/model_diagnostics.py

Five analyses, each reproducible from files already in the repo:

  1. SPATIAL BIAS      the oblast model's error is monotonic in distance
  2. DECAY FIT         recover the missing decay term and measure the gain
  3. SATURATION        does raid size change the intercept rate?
  4. BIAS RECALIBRATION is the weekly total forecast beating a naive baseline?
  5. SWEEP INTEGRITY   can forecast_history.db be used to tune the model?

Nothing here is simulated. Every number traces to:
    drone_app/data/observations.csv            779 oblast-day observations
    drone_app/data/oblast_features.csv         border_dist, pop, energy
    drone_app/data/weekly_forecast.csv         the model's oblast allocation
    drone_app/data/daily_totals.csv            77 nights, launched/intercepted
    drone_app/data/weekly_actuals_archive/     8 locked, scored predictions
    drone_app/data/forecast_history.db         624,377 backtest runs
"""
from __future__ import annotations

import collections
import csv
import json
import math
import sqlite3
import statistics as st
from datetime import date
from pathlib import Path

import numpy as np

DATA = Path(__file__).parent.parent / "drone_app" / "data"
RULE = "=" * 72


def head(n, title):
    print(f"\n{RULE}\n{n}. {title}\n{RULE}")


def load_spatial():
    feat = {r["oblast"]: float(r["border_dist"])
            for r in csv.DictReader(open(DATA / "oblast_features.csv"))}
    obs = collections.Counter()
    for r in csv.DictReader(open(DATA / "observations.csv")):
        obs[r["oblast"]] += float(r["observed_drones"])
    mod = {r["oblast"]: float(r["Week total"])
           for r in csv.DictReader(open(DATA / "weekly_forecast.csv"))}
    T, M = sum(obs.values()), sum(mod.values())
    return feat, {o: obs.get(o, 0) / T for o in mod}, {o: mod[o] / M for o in mod}


def pearson(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return float(np.corrcoef(a, b)[0, 1])


def analysis_1_and_2():
    feat, obs, mod = load_spatial()
    head(1, "SPATIAL BIAS — is the error related to distance from the border?")
    by = sorted(mod, key=lambda o: feat[o])
    near = [o for o in by if feat[o] < 300]
    deep = [o for o in by if feat[o] >= 300]
    print(f"  near-front oblasts (<300 km, n={len(near):2d}): "
          f"observed {sum(obs[o] for o in near)*100:5.1f}%  "
          f"model {sum(mod[o] for o in near)*100:5.1f}%")
    print(f"  deep oblasts      (>=300 km, n={len(deep):2d}): "
          f"observed {sum(obs[o] for o in deep)*100:5.1f}%  "
          f"model {sum(mod[o] for o in deep)*100:5.1f}%")
    ratios = [(feat[o], mod[o] / obs[o]) for o in by if obs[o] > 0]
    rho = pearson([r[0] for r in ratios], [math.log(r[1]) for r in ratios])
    print(f"\n  corr(distance, log model/observed) = {rho:+.3f}")
    print("  -> the model over-states deep oblasts and under-states the front,")
    print("     and it does so smoothly with distance. That is a missing term,")
    print("     not noise.")

    head(2, "DECAY FIT — recover the missing term")
    x = np.array([feat[o] for o in mod], float)
    y = np.array([math.log((obs[o] + 1e-4) / mod[o]) for o in mod])
    b, a = np.polyfit(x, y, 1)
    pred = a + b * x
    r2 = 1 - ((y - pred) ** 2).sum() / ((y - y.mean()) ** 2).sum()
    print(f"  ln(observed/model) = {a:+.3f} {b:+.5f} * km     R2 = {r2:.3f}")
    print(f"  decay length L = {-1/b:.0f} km   (halves every {math.log(2)/-b:.0f} km)")

    corr = {o: mod[o] * math.exp(b * feat[o]) for o in mod}
    s = sum(corr.values())
    corr = {o: v / s for o, v in corr.items()}
    ks = sorted(mod)
    mae_b = np.mean([abs(obs[o] - mod[o]) for o in ks]) * 100
    mae_c = np.mean([abs(obs[o] - corr[o]) for o in ks]) * 100
    print(f"\n  {'':22}{'r':>8}{'MAE (pts)':>12}")
    print(f"  {'model as shipped':22}"
          f"{pearson([obs[o] for o in ks], [mod[o] for o in ks]):8.3f}{mae_b:12.2f}")
    print(f"  {'+ distance decay':22}"
          f"{pearson([obs[o] for o in ks], [corr[o] for o in ks]):8.3f}{mae_c:12.2f}")
    print(f"  -> {(1-mae_c/mae_b)*100:.0f}% lower error from one multiplicative term.")

    print("\n  deep share (>=300 km), three ways:")
    print(f"    observed            {sum(obs[o] for o in deep)*100:5.1f}%")
    print(f"    model as shipped    {sum(mod[o] for o in deep)*100:5.1f}%")
    print(f"    model + decay       {sum(corr[o] for o in deep)*100:5.1f}%")
    return b


def analysis_3():
    head(3, "SATURATION — does a bigger raid get through more easily?")
    rec = []
    for r in csv.DictReader(open(DATA / "daily_totals.csv")):
        if not (r["launched"] and r["intercepted"]):
            continue
        L, I = float(r["launched"]), float(r["intercepted"])
        if L <= 0:
            continue
        t = (date.fromisoformat(r["date"]) - date(2026, 4, 19)).days
        sh = float(r["shaheds_estimated"]) if r["shaheds_estimated"] else None
        rec.append((t, L, min(I / L, 1.0), sh))

    t = np.array([x[0] for x in rec], float)
    L = np.array([x[1] for x in rec], float)
    y = np.array([x[2] for x in rec], float)
    print(f"  {len(rec)} nights, 19 Apr - 6 Jul 2026. "
          f"median raid {np.median(L):.0f}, median intercept {np.median(y)*100:.1f}%")

    X = np.column_stack([np.ones(len(t)), np.log(L), t])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, k = X.shape
    se = np.sqrt(np.diag(resid @ resid / (n - k) * np.linalg.inv(X.T @ X)))
    r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
    print(f"\n  intercept_rate ~ ln(raid size) + time        R2 = {r2:.3f}")
    for nm, bb, ee in zip(["constant", "ln(raid size)", "days elapsed"], beta, se):
        print(f"    {nm:16}{bb:+10.5f}   se {ee:.5f}   t {bb/ee:+6.2f}")

    s = sorted(rec, key=lambda z: z[1])
    third = len(s) // 3
    print()
    for nm, g in (("smallest", s[:third]), ("middle", s[third:2*third]),
                  ("largest", s[2*third:])):
        print(f"    {nm:9} third  median {np.median([q[1] for q in g]):4.0f} launched"
              f"   mean intercept {np.mean([q[2] for q in g])*100:5.1f}%")
    print("\n  -> SMALL raids are intercepted WORSE, and it survives controlling")
    print("     for the time trend. The saturation intuition is backwards here.")

    sub = [x for x in rec if x[3]]
    if len(sub) > 6:
        frac = np.array([x[3] / x[1] for x in sub])
        print(f"\n  composition check (n={len(sub)} nights with a Shahed estimate):")
        print(f"    corr(raid size, Shahed fraction)      "
              f"{pearson([x[1] for x in sub], frac):+.3f}  big raids are decoy-heavy")
        print(f"    corr(Shahed fraction, intercept rate) "
              f"{pearson(frac, [x[2] for x in sub]):+.3f}  denser Shaheds, worse rate")
        print("    -> consistent with dilution, but n is small. Suggestive only.")


def analysis_4():
    head(4, "BIAS RECALIBRATION — is the weekly total forecast earning its keep?")
    P, A = [], []
    for f in sorted((DATA / "weekly_actuals_archive").glob("*.json")):
        d = json.load(open(f))
        if d.get("predicted_total"):
            P.append(d["predicted_total"])
            A.append(d["actual_total"])
    P, A = np.array(P, float), np.array(A, float)

    def mape(p, a):
        return float(np.mean(np.abs(p - a) / a) * 100)

    ks = np.linspace(0.3, 1.2, 901)
    best = min(ks, key=lambda k: mape(k * P, A))
    loo = []
    for i in range(len(P)):
        m = np.ones(len(P), bool)
        m[i] = False
        k = min(ks, key=lambda k: mape(k * P[m], A[m]))
        loo.append(abs(k * P[i] - A[i]) / A[i] * 100)

    print(f"  {len(P)} locked weeks.  Over-predicted in "
          f"{int((P > A).sum())} of {len(P)}.")
    print(f"\n  {'model as shipped':28}MAPE {mape(P, A):5.1f}%   "
          f"bias {(P.sum()/A.sum()-1)*100:+.0f}%")
    print(f"  {'naive: last week':28}MAPE "
          f"{float(np.mean(np.abs(A[:-1]-A[1:])/A[1:])*100):5.1f}%")
    print(f"  {'naive: mean of the window':28}MAPE "
          f"{mape(np.full(len(A), A.mean()), A):5.1f}%")
    print(f"  {'scaled by '+f'{best:.2f}'+' (in-sample)':28}MAPE "
          f"{mape(best*P, A):5.1f}%")
    print(f"  {'scaled, leave-one-out':28}MAPE {np.mean(loo):5.1f}%   <- honest")
    print("\n  -> As shipped the model is beaten by 'predict the average'.")
    print("     One scalar fixes that. The skill was always there; the level was not.")


def analysis_5():
    head(5, "SWEEP INTEGRITY — can forecast_history.db tune the model?")
    c = sqlite3.connect(DATA / "forecast_history.db")
    n = c.execute("select count(*) from backtest_results where actual_total>0").fetchone()[0]
    eq = c.execute("select count(*) from backtest_results "
                   "where actual_total>0 and abs(budget_used-actual_total)<1").fetchone()[0]
    pb = list(c.execute("select predicted_total, budget_used from backtest_results "
                        "where actual_total>0 limit 200000"))
    P = np.array([x[0] for x in pb], float)
    B = np.array([x[1] for x in pb], float)
    print(f"  {n:,} scored runs.")
    print(f"  corr(predicted_total, budget_used) = {pearson(P, B):.4f}"
          f"   predicted/budget = {np.mean(P/B):.3f}")
    print(f"  runs where budget was set to the actual total: "
          f"{eq:,} ({eq/n*100:.1f}%)")
    print("\n  -> The 'prediction' IS the budget. Ranking runs by total error just")
    print("     finds the ones handed the answer. Do NOT tune the total on this.")

    print("\n  The spatial allocation is still valid — a share is budget-free:")
    rows = list(c.execute("""select alpha_used, avg(spatial_r) sr,
        avg(mae_per_oblast) m, count(*) n from backtest_results
        where spatial_r is not null group by alpha_used order by sr desc"""))
    print(f"    {'alpha':>8}{'spatial_r':>11}{'MAE/oblast':>12}{'runs':>9}")
    for a, sr, m, nn in rows[:4]:
        print(f"    {a:8.3f}{sr:11.3f}{m:12.2f}{nn:9,d}")
    dep = min(rows, key=lambda r: abs(r[0] - 0.9577))
    print(f"    {dep[0]:8.3f}{dep[1]:11.3f}{dep[2]:12.2f}{dep[3]:9,d}  <- deployed")
    bestr = max(rows, key=lambda r: r[1])
    bal = min(rows[:8], key=lambda r: r[2])
    print(f"\n  best correlation : alpha {bestr[0]:.3f}  r {bestr[1]:.3f} "
          f"(but MAE/oblast {bestr[2]:.2f})")
    print(f"  best all-round   : alpha {bal[0]:.3f}  r {bal[1]:.3f}, "
          f"MAE/oblast {bal[2]:.2f}  <- recommended")


if __name__ == "__main__":
    print("MODEL DIAGNOSTICS — dronespredictions")
    analysis_1_and_2()
    analysis_3()
    analysis_4()
    analysis_5()
    print(f"\n{RULE}\n")
