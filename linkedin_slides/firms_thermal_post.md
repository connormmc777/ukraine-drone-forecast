# LinkedIn post — FIRMS thermal signature as a spatial input

Three images, in order:
67_thermal_confound.png · 68_thermal_bar.png · 69_thermal_rule.png

Rebuild with `python3 linkedin_slides/make_firms_slides.py`.
Method: `concepts/thermal-signature.md`. Pipeline: `drone_app/firms_ingest.py`.

The deployed allocation's skill (Pearson 0.637 / Spearman 0.801 against 779
oblast-day records, 5,055 drones, 5 May – 7 Jul 2026, 24 oblasts) is computed
at render time from observations.csv + updated_forecast.csv — not hard-coded.

The FIRMS side is deliberately blank. No MAP_KEY has been used yet, so no
thermal number appears anywhere in this post, on the slides, or on the page.

Paragraphs unwrapped so the text pastes into LinkedIn without stray breaks.

---

Someone suggested I feed NASA fire detections over Donbas into my drone strike forecast. I built the pipeline. Before I run it, here is the threshold it has to clear — published first, on purpose.

Thermal detections cannot predict strike volume. Fires follow strikes. Anything built on them lags, and I am not wiring it into the volume forecast.

But that is not where my model is weak.

My spatial allocation — which oblast the load falls on — scores a rank correlation of 0.80 against 779 oblast-day records. The errors inside it are not noise. They grow with distance from the border: 40 times too high on Lviv, 3 times too low on Sumy. And the evidence underneath is one source, one nine-week window that closed on 7 July.

That thinness is the argument for a second opinion here. Fire detections are free, physically measured, twice a day at 375 metres, archived to 2012.

Then the problem that nearly kills it.

Over Donbas, most of the heat is not the war. Eastern Ukraine is farmland and heavy industry at once: stubble burning every spring, coke batteries, blast furnaces, flares, slag heaps. A raw count over Donetsk measures the harvest calendar and the steel industry — and would manufacture a beautiful, entirely spurious war signal every April.

Three corrections, in order.

Mask persistent sources: any one-kilometre cell lit in six or more months of 2017-21 is a factory, not an event. Keep the night pass only: farm burning is daytime work, munition fires burn through the night. Subtract the pre-war normal, per oblast per week of the year, so an ordinary April nets to zero.

None of the three is sufficient. Cloud suppresses detections, so a quiet week may be a cloudy week. The baseline years already contain the post-2014 conflict, biasing Donbas excess downward. And mined, abandoned fields do not get burned — so some apparent excess may be the absence of farming, measured against a baseline that assumed it.

Now the part that matters more than the result.

Between the mask threshold, the confidence floor, the night filter and the baseline years, I could manufacture almost any correlation I wanted after seeing the data. So the decision rule goes out before the number.

Above 0.80 rank: it beats my allocation, and I blend it in with a weight fitted by leave-one-out. Between 0.60 and 0.80: informative, not better — keep it as a monitoring series. Below 0.60: the confounds won, publish the negative result, do not wire it in.

The sharpest falsifier: if thermal excess over the pre-war years correlates with my allocation at better than 0.5, the mask and baseline are not removing land use, and the signal is agriculture rather than war.

The pipeline is built and self-tested. The result needs one free API key, and then it either clears the bar or it does not.

Method, falsifiers and code: dronespredictions.net → 🔥 Thermal Signature

#Ukraine #OSINT #RemoteSensing #NASA #DataScience #Forecasting #GIS #DroneWarfare #OpenData #DefenceAnalysis
