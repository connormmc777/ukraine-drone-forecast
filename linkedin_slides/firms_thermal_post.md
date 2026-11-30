# LinkedIn post — FIRMS thermal signature: the negative result

Five images, in order:
67_thermal_confound.png · 68_thermal_bar.png · 69_thermal_rule.png ·
70_thermal_result.png · 71_thermal_verdict.png

Rebuild with `python3 linkedin_slides/make_firms_slides.py`.
Method and full result: `concepts/thermal-signature.md` §9.
Pipeline: `drone_app/firms_ingest.py`.

Every figure on the slides is computed live from the committed CSVs
(firms_scored_window.csv, firms_scored_allhours.csv, firms_baseline.csv,
observations.csv, updated_forecast.csv) at render time — none is typed in.

The test was run on 2026-11-30 against a real FIRMS MAP_KEY. Night-only
thermal excess scored Spearman 0.462; the pre-registered pass mark was
0.60; the deployed allocation scores 0.801. The signal is NOT wired in.

Paragraphs unwrapped so the text pastes into LinkedIn without stray breaks.

---

Someone suggested I feed NASA fire detections into my Ukraine drone-strike forecast. I built the pipeline, published the pass mark before I ran it, and then it failed.

So here is the failure. That was the deal.

First, what it was pointed at. Fires follow strikes, so thermal data cannot predict how many drones fly — it lags. But my model's weakest component is spatial: which oblast the load falls on. That scores 0.80 on rank against 779 oblast-day records, from one source over a single nine-week window. A free, independent, physically-measured second opinion was worth testing there.

The threshold went out first, in public, before the pull. Above 0.80, blend it in. Between 0.60 and 0.80, keep it as a monitoring series. Below 0.60, publish the negative result and do not wire it in.

Night-only thermal excess scored 0.462.

Now the part I did not expect.

Fire detections from 2017 to 2021 — years before the invasion — rank the oblasts at 0.597. Better than the corrected war-time signal at 0.462.

A signal recorded before any of these strikes happened "predicts" them better than one recorded during them.

That is the confound, measured instead of argued about. Ukraine's fires and Russia's targets both cluster where the industry, the farmland and the infrastructure are. The uncorrected count scores 0.662, and almost all of that is static geography, not war.

So the corrections worked, and that is exactly why the number fell. Masking the permanent industrial hot pixels, dropping the daytime agricultural passes and subtracting the pre-war seasonal mean strips the geography out — and takes the apparent skill with it. The geography was the skill. 0.662 down to 0.462 is the price of being honest about it.

Of the four falsifiers I published in advance, two passed and two fired. The uncomfortable one: night-only scores 0.462, all-hours 0.564. A 0.10 swing from a filter choice I made by reasoning, not by data. Both sit below 0.60, so the verdict holds either way — the only reason this is reportable rather than fatal.

And one nobody predicted. My model's worst flaw is a distance bias: too high far from the border, too low near it. Thermal excess tracks border distance at −0.52. Real strikes track it at −0.88. The signal has a weaker distance gradient than the error it was recruited to fix — even at a low weight it would have pulled the allocation the wrong way.

This does not say FIRMS is useless here. Confirming a reported strike, dating an ignition at a named facility, measuring damage at a refinery — those are point queries, untouched by this. What failed is oblast-level weekly ranking.

The pipeline, the baseline, both scored windows and the method are committed. Anyone can recheck the table without a key.

A threshold you only honour when it passes is not a threshold.

dronespredictions.net → 🔥 Thermal Signature

#Ukraine #OSINT #RemoteSensing #NASA #DataScience #Forecasting #OpenData #NegativeResults #GIS #DefenceAnalysis
