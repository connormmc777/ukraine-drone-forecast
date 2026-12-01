# THERMAL SIGNATURE — satellite fire detections as an independent spatial check

**The idea in one sentence.** The weakest part of this project's forecast is
where it puts the drones, not how many it predicts; NASA FIRMS is the only
free, independent, physically-measured spatial signal available; and over
Donbas it is worthless until a pre-war seasonal baseline removes the
agriculture and the steel.

- **Author:** Connor McSweeney
- **Date:** 2026-11-30
- **Pipeline:** `drone_app/firms_ingest.py`
- **Live page:** dronespredictions.net → 🔥 Thermal Signature
- **Companion:** `concepts/model-diagnostics.md` (the error this attacks)
- **Licence:** CC0 1.0 Universal
- **Status:** **test run, 2026-11-30. The signal FAILED the pre-registered
  threshold and is NOT wired into the forecast.** Night-only thermal excess
  ranks the oblasts at Spearman 0.468 against 779 oblast-day records; the
  deployed allocation scores 0.801 on the same data. The threshold in §5 was
  published before the pull, and §9 reports the outcome against it.

---

## 1. Why the spatial term and not the volume term

`concepts/model-diagnostics.md` measured the deployed oblast allocation
against the 779 oblast-day records in `observations.csv` (5,055 drones,
5 May – 7 Jul 2026) and found an error that is monotonic in distance from
the border:

| oblast | km from border | observed share | model share | ratio |
|---|---|---|---|---|
| Lviv | 900 | 0.04% | 1.60% | **40×** |
| Rivne | 650 | 0.97% | 4.25% | 4.4× |
| Kyiv City | 280 | 1.92% | 7.74% | 4.0× |
| Kharkiv | 30 | 14.22% | 7.55% | 0.5× |
| Sumy | 25 | 15.13% | 4.91% | **0.3×** |

Overall the deployed allocation correlates with observed strikes at
**Pearson 0.637, Spearman 0.801** across the 24 oblasts present in both
(computed fresh for this document; the diagnostics paper reports 0.646 on a
share-error weighting of the same data).

Two things make that the right target for a new data source. First, the
error is large and structural rather than noisy. Second, the evidence
underneath it is thin: **one source, one 9-week window, and the window
closed on 7 July 2026** — before the jet-drone era began in mid-August. Any
independent spatial observable is worth more here than another volume model.

## 2. What FIRMS is, and what it is not

NASA's Fire Information for Resource Management System distributes active-fire
detections from VIIRS (375 m, Suomi-NPP and NOAA-20/21) and MODIS (1 km).
Each detection is a pixel whose thermal signature exceeded a threshold on a
satellite overpass. The archive runs to 2012, the API is free, and the
MAP_KEY arrives by email.

**It is a lagging indicator.** Fires follow strikes. Nothing in this concept
predicts a launch count, and the pipeline is deliberately not wired into the
volume forecast. The claim under test is narrower and, for this project, more
useful: *does thermal excess rank the oblasts by where the load falls better
than the deployed allocation does?*

## 3. The confound is the whole problem

Over eastern Ukraine, most thermal detections have nothing to do with the
war. Donbas is simultaneously:

- **farmland** — stubble and residue burning, concentrated in spring and
  late summer, and historically enormous in Ukraine;
- **heavy industry** — coke batteries, blast furnaces, steel plants,
  gas flares and burning slag heaps, which register as permanent hot pixels.

A raw detection count over Donetsk measures the agricultural calendar and
the location of the steel industry. It would also produce a beautiful,
entirely spurious "war signal" every April and every September.

## 4. Three corrections, in the order applied

**1. Persistent-source mask.** Round every pre-war detection to a ~1 km
cell. Any cell that lit up in ≥ 6 distinct months of the baseline period is
a factory, a flare or a tip — infrastructure, not an event. Those cells are
dropped from the war window *and* the baseline, so the comparison stays
like-for-like.

**2. Night overpass only.** Agricultural burning is a daytime activity
carried out by people; ignitions from munitions burn through the night.
Keeping only `daynight == 'N'` — roughly 01:30 local for Suomi-NPP — removes
most of the farm signal at the cost of about half the observations. This is
the standard OSINT practice and it is a filter, not a fix.

**3. Seasonal baseline.** For each oblast and each ISO week of the year,
take the mean night count over 2017–2021. The published quantity is

    excess(oblast, week) = observed − pre-war mean for that oblast and week

so a normal April in Kharkiv nets to approximately zero and only the
departure survives. The baseline's standard deviation is retained so excess
can also be expressed in sigma, because +20 detections means something
different in Donetsk in April than in Volyn in January.

None of the three is sufficient alone, and together they do not make the
series clean — see §7.

## 5. The test, stated before the result

Pulled thermal excess per oblast is summed over the observation window and
ranked against the same 779 records the deployed allocation was scored on.
Both signals answer one question: *how well does this rank the oblasts by
how much actually landed on them?*

| | Pearson | Spearman |
|---|---|---|
| Deployed oblast allocation | 0.637 | **0.801** |
| FIRMS thermal excess (night-only) | 0.405 | **0.468** |

**Spearman is the figure to read.** Pearson is dominated by Kyiv City and
Kharkiv, which are extreme on both axes; rank correlation asks the question
the allocation actually has to get right.

**Decision rule, fixed in advance:**

- **Spearman > 0.801** → thermal excess carries spatial information the
  deployed model lacks. Worth blending into the allocation as a term, with a
  weight fitted by leave-one-out, not by eye.
- **0.60 – 0.801** → informative but not better. Worth keeping as a
  monitoring series and a change-detector; not worth changing the allocation.
- **< 0.60** → the confounds won. Report the negative result, keep the page
  as a record of what was tried, and do not wire it in.

Publishing the threshold first is the point. The cheapest way to get a
flattering number out of this data would be to choose the mask threshold,
the confidence floor and the night filter after seeing which combination
correlates best, and there are enough knobs here to manufacture almost any
answer.

## 6. Why Donbas specifically

The question that prompted this was whether FIRMS over Donbas could feed the
forecast. Donbas is the hardest case and the most informative one:

- it has **the highest strike density** on the front, so the war signal is
  strongest there;
- it has **the worst confound**, being both the agricultural east and the
  industrial heartland;
- and **half of it is occupied**, which means roughly half the area has no
  comparable ground-truth stream to validate against.

If the method survives Donbas it will survive anywhere in Ukraine. If it
fails, it most likely fails here first.

## 7. Limits, and what would falsify this

**Known weaknesses.**

- **Cloud suppresses detections.** A quiet week may be a cloudy week.
  No cloud-fraction correction is applied, so the series carries an
  unmodelled weather term.
- **Two overpasses a day is a sample, not a census.** A fire that starts
  and burns out between passes is invisible; night-only makes this worse on
  purpose.
- **The baseline years are pre-invasion, not pre-war.** 2017–2021 already
  contains the post-2014 Donbas conflict at low intensity, so the baseline
  over-states "peace" in Donetsk and Luhansk specifically. This biases their
  excess *downward* — the reported Donbas figure is conservative.
- **The mask is blunt.** A 6-month threshold also drops genuinely
  repeatedly-struck sites: a refinery hit monthly looks exactly like a
  refinery flaring monthly. This discards real signal to avoid a worse
  error, and the trade-off is not tuned.
- **Agriculture itself changed.** Mined and abandoned fields do not get
  burned. Some apparent "excess" may be the *absence* of farming measured
  against a baseline that assumed it — an effect running the other way, and
  not separated here.
- **Occupied territory reports differently**, so Luhansk, Crimea and the
  occupied parts of Donetsk and Zaporizhzhia cannot be validated at all.
- **Validation window is 9 weeks** and ends 7 Jul 2026, before the jet era.

**Falsifiers.**

- Thermal excess over 2017–2021 *itself* correlates with the deployed
  allocation at r > 0.5 → the mask and baseline are not removing the
  static industrial and agricultural geography, and the whole signal is
  land use rather than war.
- Excess ranks oblasts no better than population does → it is measuring
  where people and infrastructure are, which the model already knows.
- Night-only and all-hours pulls give materially different oblast rankings
  → the agricultural filter is doing the work, and the result is a filter
  artefact rather than a measurement.
- A cloud-fraction control removes the correlation → the series is weather.

## 8. Reproducing it

```bash
# pipeline check, no key needed: geometry, mask, baseline, excess arithmetic
python3 drone_app/firms_ingest.py --selftest

# free MAP_KEY, emailed in a minute:
#   https://firms.modaps.eosdis.nasa.gov/api/map_key/

# one-off: the 2017-2021 seasonal baseline and the persistent-source mask
python3 drone_app/firms_ingest.py --map-key YOURKEY --baseline

# the scored window: the dates observations.csv covers, which is the only
# window where a correlation against ground truth can be computed at all
python3 drone_app/firms_ingest.py --map-key YOURKEY \
    --war-from 2026-05-05 --war-to 2026-07-07 --out firms_scored_window.csv

# the filter-artefact falsifier
python3 drone_app/firms_ingest.py --map-key YOURKEY \
    --war-from 2026-05-05 --war-to 2026-07-07 --all-hours \
    --out firms_scored_allhours.csv

# the rolling monitoring window (no ground truth overlap, so no score)
python3 drone_app/firms_ingest.py --map-key YOURKEY --war-days 120
```

`firms_baseline.csv`, `firms_persistent_cells.csv`,
`firms_scored_window.csv` and `firms_scored_allhours.csv` are committed to
this repository, so the table in §9 can be rechecked without a key and
without repeating the 365-call baseline pull.

API shape verified against `firms.modaps.eosdis.nasa.gov/api/area/` on
2026-11-30: bounding boxes are `west,south,east,north`, `DAY_RANGE` is capped
at 5 days per call, `*_SP` products serve the archive years and `*_NRT` the
recent window. The CSV column list is not documented on that page, so the
parser normalises whichever schema arrives rather than assuming one.


## 9. The result, measured 2026-11-30

Pulled with VIIRS_SNPP_SP over 5 May – 7 Jul 2026, the window
`observations.csv` covers: 18,928 raw detections, 3,315 removed by the
persistent-source mask, 2,567 outside Ukraine's oblasts, 178 oblast-weeks
surviving. Scored against the same 779 oblast-day records as the deployed
allocation, on the 24 oblasts present in both.

| signal | Spearman | Pearson |
|---|---|---|
| **Deployed model allocation** | **0.801** | 0.637 |
| Raw thermal count, no corrections applied | 0.662 | 0.430 |
| **Pre-war thermal only, 2017–2021** | **0.652** | 0.272 |
| Thermal excess, all-hours | 0.554 | 0.273 |
| **Thermal excess, night-only — the pre-registered test** | **0.468** | 0.405 |
| Population | 0.210 | 0.180 |

**Verdict under the rule in §5: 0.468 is below 0.60. The confounds won.
Report the negative result and do not wire it in.** That is what this
document does, and the pipeline remains disconnected from the forecast.

### The line that matters

**Fire detections from 2017–2021 — years before the invasion — rank the
oblasts at 0.652, better than the corrected war-time signal at 0.468.**

A signal recorded before any of these strikes happened "predicts" them
better than the signal recorded during them. That is the confound measured
directly rather than argued about. Ukraine's fires and Russia's targets are
both concentrated where the industry, the farmland and the infrastructure
are, so a raw count inherits most of its apparent skill from static
geography. The uncorrected count scores 0.662 — statistically a dead heat
with the pre-war count — and almost all of it is land use, not war.

The corrections work, and that is precisely why the number falls. Removing
the persistent sources, the daytime passes and the pre-war seasonal mean
strips out the geography — and takes most of the apparent skill with it,
because the geography *was* the skill. 0.662 → 0.468 is the price of
honesty, and the 0.462 that survives is real but not competitive.

### Falsifier outcomes

The four falsifiers in §7, scored against what they predicted:

| falsifier | threshold | measured | outcome |
|---|---|---|---|
| Excess is land use, not war | pre-war r > 0.5 | **0.377** | **passed** — corrections did their job |
| Same test on the *raw* count | pre-war r > 0.5 | **0.654** | **fired** — the uncorrected count is land use |
| Excess ranks no better than population | pop ≥ 0.468 | **0.210** | **passed** — excess beats population |
| Night-only is a filter artefact | rankings diverge | **gap 0.085** | **fired, partially** |

The third falsifier is the one to sit with. Night-only scores 0.468 and
all-hours scores 0.554 — the two rankings still agree with each other at
0.897, so the filter is not inventing a signal, but a 0.09 swing in skill
from one defensible filter choice means the headline number is not stable
to a decision made on reasoning rather than data. **Both numbers are below
0.60, so the verdict is unchanged either way** — which is the only reason
this is reportable rather than fatal.

### A fourth finding, not predicted in advance

The deployed model's worst flaw is a distance bias: it over-predicts far
from the border and under-predicts near it. Thermal excess correlates with
distance from the border at **−0.518**; actual strikes correlate at
**−0.883**. The thermal signal has a *weaker* distance gradient than the
strikes it would have to correct. So even blended at a low weight, it would
have pulled the allocation in the wrong direction on exactly the error it
was recruited to fix. This was not among the pre-registered falsifiers; it
is recorded here because it is the most decisive argument against the
method and it was found after the fact.

### What this does not say

It does not say FIRMS is useless for Ukraine. It says **oblast-level
weekly thermal excess does not rank Ukrainian oblasts by drone-strike load
better than a simple distance-and-target model already does.** Narrower
uses are untouched by this result: confirming a specific reported strike,
dating an ignition at a named facility, or measuring damage at a refinery.
Those are point queries, where a detection is evidence about one place at
one time and no spatial ranking is involved.

Two routes might rescue the spatial version, neither attempted here: a
much finer grid, where the aggregation does not average the war signal away
into oblast totals, and an explicit land-use control — cropland fraction
per cell — instead of a pre-war count that absorbs it.

### Three bugs found while running this

Both were introduced by me, both silently returned wrong answers rather
than failing, and both are recorded because the same traps apply to anyone
else building this:

1. **Week-boundary filtering.** Selecting thermal weeks whose *start* fell
   inside the observation window discarded the first partial week — the ISO
   week holding 5 May 2026 starts 4 May. Moved the headline correlation by
   0.12. Fixed to select weeks whose 7-day span *overlaps* the window.
2. **The zero-week baseline inflation.** `weekly_by_oblast` emits no row
   for an oblast-week with no detections, so averaging the pre-war counts
   averaged only over the years that *had* a fire. A week running
   [40, 0, 0, 0, 0] across five years scored 40, not 8. Only 18% of
   oblast-weeks had data in all five years and the baseline came out
   **1.22× too high** — which deflates every excess figure measured
   against it, and is precisely the mechanism that would fabricate the
   "wartime decline" examined in §10. The denominator is now the number of
   years pulled. Correcting it moved the headline from 0.462 to 0.468 and
   the pre-war comparator from 0.597 to 0.652, so the verdict is unchanged
   and the central finding got stronger.
3. **Silent product gaps.** A FIRMS date outside a product's coverage
   returns **zero rows, not an error** — indistinguishable from a quiet
   week. Measured 2026-11-30: `VIIRS_SNPP_SP` served data to 2026-09-01 and
   nothing after; `_NRT` served 2026-08-28 onward and nothing before. A
   120-day pull from either product alone loses months of detections to
   apparent silence. The pipeline now unions both products and prints each
   one's actual coverage.


## 10. "Why has the heat signature collapsed since the invasion?"

It has not. It rose. This section exists because the question was asked in
good faith off the raw pull logs, the premise looked obvious, and it is
wrong in three separate ways — each of which is a trap worth naming.

### Like for like, fires are up, not down

Same weeks of the year, night-only, persistent industrial pixels masked,
and the **same satellite** — Suomi-NPP — on both sides, so no part of the
change is extra platforms coming online:

| zone | pre-war mean | 2026 | change |
|---|---|---|---|
| Front line and occupied | 437 | 2,433 | **+457%** |
| Centre | 462 | 1,672 | **+262%** |
| Western rear | 65 | 257 | **+297%** |
| **National** | **964** | **4,362** | **+353%** |

Against the *uncorrected* baseline of §9's bug, the same comparison still
gives **+227%**. The direction does not depend on the correction.

The increase is largest on the front line and smallest in the centre, and
the 2026/pre-war ratio correlates with distance from the border at
**−0.34**: the closer to the fighting, the bigger the rise. That gradient
is the signature of a war-driven increase — shelling and drone ignitions,
and fires in mined or abandoned ground that nobody can safely go and put
out. A nationwide weather or policy shift would not produce it.

### Why it looks like a collapse: the calendar, not the war

The raw per-chunk pull logs really do show ~11,800 detections in five days
of April 2017 against ~3,400 in five days of May 2026. That comparison sets
a peak against a trough.

Ukraine's fire year has two enormous spikes — spring stubble burning around
weeks 13–18 and harvest burning around weeks 29–33. The scored window
(weeks 19–28) sits in the gap between them and holds about **7%** of a
normal year's fires. The April peak alone holds **20%**. Comparing across
seasons can manufacture a "collapse" or a "surge" at will, which is the
entire reason the method uses a per-week seasonal baseline.

### What a thermal satellite cannot see at all

Two of the three proposed explanations — that armour no longer moves in
massed columns, and that vehicles have become too vulnerable to use — rest
on a premise that does not hold: **FIRMS cannot see vehicles.**

VIIRS active-fire detection flags fires on the order of a hundred square
metres and up, or much smaller ones only if they are extremely hot. A tank
engine deck is on the order of one square metre at a few hundred Kelvin.
Massed or dispersed, moving or parked, armour is invisible to this
instrument. A burning fuel dump registers; the vehicles that were parked
beside it do not. **No FIRMS series can speak to how armour is being used**,
so those two hypotheses cannot be tested with this data — and need not be,
because the decline they were invented to explain is not there.

The third hypothesis, a hotter or drier climate, is not testable from FIRMS
alone: it would need temperature, precipitation and fuel-moisture data this
project does not carry. What can be said is that it is not *needed* — there
is no decline to explain — and that the front-line gradient above points
away from a nationwide meteorological cause.

### Caveats on the table above

Several oblasts have tiny pre-war bases over these ten weeks — Lviv 11,
Volyn 13, Rivne 13 — so their individual ratios are extremely noisy and
should not be quoted singly. The zone totals are stable; the per-oblast
multipliers are not. The occupied-territory caveat from §7 also still
applies: Luhansk, Crimea and occupied Donetsk and Zaporizhzhia have no
ground-truth stream at all.

## 11. "Can you track the heat of missiles, drones or artillery — before, during and after?"

Three separate questions hide in this one. Two are answered by physics and
one by arithmetic, and the third answer is a new negative result.

### 11.1 The weapons themselves: no, and not for want of trying

VIIRS detection is driven by radiance, which scales as area x T^4. Taking a
100 m^2 flaming front at ~1100 K as the rough edge of 375 m detectability
(the NOAA ATBD publishes 50%-detection curves against fire area and
temperature; the edge is a band, not a line, and it moves with view angle
and background):

| source | area x T^4, relative to the detection edge |
|---|---|
| flaming front, 100 m^2 @ 1100 K | 1.00x (the edge) |
| artillery muzzle flash, 3 m^2 @ 1500 K | 0.10x |
| cruise-missile plume, 2 m^2 @ 1200 K | 0.028x |
| tank engine deck, 1 m^2 @ 500 K | 0.0004x |
| Shahed piston exhaust, 0.02 m^2 @ 800 K | 0.0001x |

And a second, independent barrier: **dwell**. Suomi-NPP crosses Ukraine
about twice a day. A muzzle flash is hot for ~30 ms; a cruise missile
crosses a single 375 m pixel in ~1.5 s; a Shahed takes ~6.8 s. Even
granting infinite sensitivity, the chance the sensor is looking at that
pixel in that instant is of order 1e-5.

The two barriers bind differently, which is worth stating precisely:

- **Armour and drones fail on brightness.** Three to four orders of
  magnitude below threshold. No revisit rate would fix it.
- **Artillery fails on timing.** A muzzle flash is only one order down on
  brightness — brighter than a cruise-missile plume. It is invisible
  because it lasts 30 milliseconds, not because it is dim.

This is why the question "are they driving fewer tanks" cannot be put to
FIRMS in either direction. A burning fuel dump registers; the vehicles
beside it do not. Launch detection of this kind does exist — SBIRS GEO
carries a staring sensor specifically for low-signature theatre
ballistic missiles — but it is a dedicated missile-warning constellation
in geostationary orbit, not a public land-product feed.

**What FIRMS can see is the consequence**: the impact fire. The burning
refinery, substation, grain store or apartment block. That is the signal
Sections 1-10 measure, and all of it is effect, never cause.

### 11.2 "Before and during": already measured, and it rose

Section 10 has this. Like for like, +353% nationally, +457% at the front.
There is no decline to track.

### 11.3 "Over time": a new test, and it returns nothing

Sections 5-9 tested whether thermal excess ranks **oblasts**. It scored
0.468 and failed. It never tested whether thermal excess tracks strikes
**over time** — a different question, and the one "before, during, after"
is really asking. Run on the same 122 oblast-week panel:

| test | geography | Spearman | p | n |
|---|---|---|---|---|
| oblast ranking (Section 9) | in | 0.468 | — | 20 oblasts |
| national weekly series, weeks 19-28 | collapsed | +0.212 | 0.56 | 10 weeks |
| **national weekly series, full weeks 19-27** | collapsed | **-0.083** | 0.83 | 9 weeks |
| within-oblast, oblast means removed | removed | +0.066 | 0.47 | 122 |
| two-way demeaned (oblast + week) | removed | +0.041 | 0.66 | 122 |

(Restricting the within-oblast test to full weeks only moves it to -0.072,
p=0.45, n=113. Both sides of nil, neither significant: that is the point.)

**Remove geography and the signal is zero.** Not weak — absent, with the
sign wandering either side of nil and no p-value below 0.45.

Note the second and third rows. Including ISO week 28 gives +0.212, which
one could report as a faint positive. Week 28 holds **two days** of
observations (the file ends 2026-07-07), so it pairs a near-empty strike
count with a full week of thermal data and lands as a single leverage
point. Drop it and +0.212 becomes **-0.083**. The only apparent temporal
signal in this dataset was a truncation artifact — the same class of
error as the zero-week trap in Section 10, found the same way, by asking
what the comparison was actually made of.

The lag structure says the same thing. Fires must *follow* strikes, so a
real signal should strengthen at positive lag. It does the opposite:
lag +1 scores -0.333, lag -1 scores +0.333. That is the shape of noise,
not of causation.

**Why this matters more than the spatial failure.** Section 9's finding
was that the apparent skill was static geography. This is the other half:
once that geography is removed, nothing remains. The spatial test failed
because it was measuring the map; the temporal test fails because there
was never anything else. Both halves had to be checked, and only this one
closes the question.

**Caveat, stated plainly.** Nine weeks is a very small temporal sample
from a single season, in the low trough of the fire year (Section 10).
This result cannot rule out a temporal signal that a full year, or a
higher-intensity window, would expose. It does rule out one strong enough
to have been worth wiring in on this evidence — which was the decision in
front of me.

### 11.4 "After": there is no after

The war is ongoing as of 2026-12-01. The third period does not exist yet,
and the baseline that would make it measurable — a post-war seasonal
normal — cannot be computed until several post-war fire years have run.
The honest answer is that this is a two-period comparison that will
become a three-period one, and the pipeline is built to extend.

Reproduce: `drone_app/firms_ingest.py` for the panel; the temporal figures
recompute from `firms_scored_window.csv` and `observations.csv` with no
API key.

---

*Method: bounded arithmetic, and a threshold published before the result.
Data: NASA FIRMS (VIIRS 375 m), free. Companion to
`concepts/model-diagnostics.md`.*
