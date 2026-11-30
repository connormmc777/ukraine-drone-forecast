# MODEL DIAGNOSTICS — five findings from the project's own stored data

Everything below is reproducible with `python3 analysis/model_diagnostics.py`.
No new data was collected and nothing is simulated; these are the files already
in `drone_app/data/`.

- **Author:** Connor McSweeney
- **Date:** 2026-11-29
- **Licence:** CC0 1.0 Universal
- **Status:** findings 1, 2, 4 and 5 are solid. Finding 3 is significant but
  its mechanism is not established.

---

## 1. The oblast model has a distance bias, and it is large

The spatial allocation in `weekly_forecast.csv` was compared against 779
oblast-day observations (`observations.csv`, 5,055 drones, 5 May – 7 Jul 2026).

The error is not noise. It is monotonic in distance from the border:

| oblast | km | observed | model | model / observed |
|---|---|---|---|---|
| Lviv | 900 | 0.04% | 1.60% | **40×** |
| Zakarpattia | 1000 | 0.02% | 0.75% | 38× |
| Rivne | 650 | 0.97% | 4.25% | 4.4× |
| Kyiv City | 280 | 1.92% | 7.74% | 4.0× |
| Kharkiv | 30 | 14.22% | 7.55% | 0.5× |
| Sumy | 25 | 15.13% | 4.91% | **0.3×** |

The model over-states the deep west by up to forty-fold and under-states the
front line by three. Aggregated past the 300 km line: the model says **29%** of
the load goes deep, the observations say **6.9%**.

This matters beyond the model. Any figure derived from that allocation — the
deep-sortie counts in the jet analysis among them — inherits the inflation.

## 2. The missing term is a distance decay with a 195 km half-life

Regressing `ln(observed / model)` on border distance:

    ln(observed/model) = +0.399 − 0.00356 · km        R² = 0.754

That is an exponential decay with length **L = 281 km**, halving every
**195 km**. Multiplying the model's allocation by `exp(−d / 281)` and
renormalising:

| | Pearson r | mean abs share error |
|---|---|---|
| model as shipped | 0.646 | 2.83 pts |
| + distance decay | **0.782** | **1.85 pts** |

**A 35% reduction in spatial error from one multiplicative term.** The
corrected deep share is 9.7% against an observed 6.9% — still high, but no
longer wrong by a factor of four.

The physical reading is straightforward: reach costs fuel, deep targets are
defended on approach for longer, and the model's `target_weight` priced
attractiveness without pricing the cost of getting there.

## 3. Small raids are intercepted *worse* than large ones

77 nights of `daily_totals.csv` (19 Apr – 6 Jul 2026), regressing nightly
intercept rate on raid size and elapsed time:

    intercept_rate ~ ln(raid size) + days          R² = 0.235

| term | coefficient | t |
|---|---|---|
| ln(raid size) | +0.0448 | **+4.43** |
| days elapsed | +0.0005 | +1.89 |

| | median size | mean intercept |
|---|---|---|
| smallest third | 102 | 86.5% |
| middle third | 155 | 88.2% |
| largest third | 272 | **92.7%** |

The saturation intuition — that a bigger raid swamps the defence — is
**backwards in this window**, and the effect survives controlling for the
downward time trend.

The likely mechanism is composition rather than defence behaviour. On the 15
nights carrying a Shahed estimate, raid size correlates −0.465 with Shahed
fraction (big raids are decoy-heavy) and Shahed fraction correlates −0.484 with
intercept rate. Both point the same way: large raids are diluted with cheap,
slow, easily-killed targets, so the *rate* rises while the number of dangerous
leakers does not fall. **n = 15 is too small to call this settled.**

If it holds, it is a direct argument for the "24/7 small-wave coverage"
ask already on the Jet Leakage page: small raids are where the defence is
weakest, and small raids are what the jet fleet enables.

## 4. The weekly total forecast is currently beaten by its own baseline

Eight locked, scored weeks. Over-predicted in **seven of eight**.

| | MAPE |
|---|---|
| model as shipped | 51.3% |
| naive — repeat last week | 42.9% |
| naive — mean of the window | 36.7% |
| scaled by 0.64, in-sample | 26.4% |
| **scaled, leave-one-out** | **33.4%** |

As shipped, the model loses to *predict the average*. The bias is almost purely
multiplicative — aggregate +32% — and a single scalar recovers it, beating both
naive baselines out-of-sample under leave-one-out.

The spatial skill was never the problem. The level was. This is the cheapest
available improvement in the project: one constant.

## 5. `forecast_history.db` cannot be used to tune the total

624,377 scored backtest runs look like a hyperparameter sweep. They are not
usable for the weekly total:

    corr(predicted_total, budget_used) = 1.0000
    predicted_total / budget_used      = 0.990
    runs where budget == actual total  = 128,179  (20.5%)

The "prediction" *is* the budget. Ranking runs by total error selects the runs
that were handed the answer, which is why naive ranking returns MAPE of 0.0%.
**Any tuning of the weekly budget against this table is circular.**

The spatial allocation is unaffected, because a share is budget-free:

| alpha | spatial_r | MAE/oblast |
|---|---|---|
| 0.981 | 0.919 | 4.67 |
| 0.712 | 0.916 | 3.67 |
| **0.641** | **0.892** | **2.00** |
| 0.955 *(deployed)* | 0.801 | 11.44 |

The deployed alpha is not on the frontier. **α ≈ 0.641** gives nearly the best
correlation at by far the lowest per-oblast error.

---

## What to change, in order of payoff

1. **Apply the scalar.** Multiply the weekly budget by ~0.64 until the bias is
   re-measured. Turns a model that loses to its baseline into one that beats it.
2. **Add `exp(−d/281)` to the oblast allocation.** 35% less spatial error.
3. **Move alpha to ~0.641.** Per-oblast MAE from 11.44 to 2.00.
4. **Stop scoring budgets against `backtest_results`,** or re-generate it with
   the budget drawn from information available before the target date.
5. **Re-measure the deep share quarterly.** It is 6.9% on May–Jul data and is
   currently assumed constant everywhere it is used.

## What is not claimed

The observation window for findings 1–3 is May–July 2026; the jet era began in
August. If jets changed the geography of the campaign, the decay length has
moved and the 6.9% with it. Finding 3's mechanism rests on 15 nights. And
`daily_totals.csv` ends 6 July — every analysis here would be sharper with the
missing nights recovered.

---

*Method: bounded arithmetic. Companion to `concepts/botzkrieg-economics.md`.*
