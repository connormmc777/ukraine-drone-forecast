# LinkedIn post — "has the heat signature collapsed?" No. It rose.

Four images, in order:
72_thermal_season.png · 73_thermal_updown.png · 70_thermal_result.png ·
71_thermal_verdict.png

Rebuild with `python3 linkedin_slides/make_firms_slides.py`.
Method, result and this section: `concepts/thermal-signature.md` §9 and §10.

Every figure is computed live from the committed CSVs at render time.
Like-for-like comparison: same weeks of the year, night-only, persistent
industrial pixels masked, same satellite (Suomi-NPP) on both sides.

Pre-war 964 -> 2026 4,362 = +353%. Against the un-corrected baseline it is
still +227%, so the direction does not depend on the correction.

Paragraphs unwrapped so the text pastes into LinkedIn without stray breaks.

---

A reader looked at my NASA fire-detection pull and asked a sharp question: why has Ukraine's heat signature collapsed since the invasion? Armour no longer moving in columns? Vehicles too vulnerable to use? A cooler climate?

Three good hypotheses. I checked. All three answer a question that turns out not to exist — and finding that out cost me a bug.

Start with the premise. Like for like — same weeks of the year, night passes only, industrial hot pixels masked, same satellite on both sides — fire detections over Ukraine are not down. They are up 353%.

And up most where the fighting is. Front line and occupied oblasts, +457%. Centre, +262%. Western rear, +297%. The rise tracks closeness to the border — shelling and drone ignitions, plus fires in mined or abandoned ground nobody can safely put out. A nationwide climate shift would not sort itself by distance from the front.

So why does it plainly look like a collapse? The raw logs do show about 11,800 detections in five days of April 2017 against 3,400 in five days of May 2026 — a peak measured against a trough. Ukraine's fire year has two enormous spikes, spring stubble burning and harvest burning, and the only window where I have ground truth sits in the gap between them. It holds roughly 7% of a normal year's fires; the April peak alone holds 20%. Compare across seasons and you can manufacture a collapse to order. Hence a per-week seasonal baseline rather than a headline total.

Then a physics problem, not a statistics one. Two of the three hypotheses assume satellites can see vehicles. They cannot. VIIRS flags fires of roughly a hundred square metres and up; a tank engine deck is about one square metre. Massed or dispersed, armour is invisible to this instrument. A burning fuel dump registers; the vehicles beside it do not.

That leaves the climate hypothesis, which fire data alone cannot test — and which is not needed, because there is no decline to explain.

Now the bug. My pre-war baseline averaged each oblast-week only over the years that happened to have a fire. A week running 40, 0, 0, 0, 0 across five years was recorded as 40, not 8. Only 18% of oblast-weeks had data in all five years, so the baseline came out 1.22 times too high — and an inflated baseline deflates every excess measured against it. My own code held the exact mechanism that would fabricate the phantom decline I was asked about.

Fixing it moved the headline from 0.462 to 0.468, so the verdict stands: the signal still fails the 0.60 threshold I set before running it, and is still not wired in. But it pushed the pre-war comparator from 0.597 to 0.652 — strengthening the awkward finding that fire detections from before the invasion rank Ukraine's oblasts better than my corrected wartime signal does.

A good question found a real bug in the thing it asked about.

Method, data and code: dronespredictions.net → 🔥 Thermal Signature

#Ukraine #OSINT #RemoteSensing #NASA #DataScience #GIS #OpenData #DefenceAnalysis
