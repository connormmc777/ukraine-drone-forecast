# LinkedIn post — how many deep jet-drone sorties, estimated from sighting pairs

Three images, in order:
61_jet_deep_funnel.png · 62_deep_or_fast.png · 63_jet_magnification.png

Rebuild with `python3 linkedin_slides/make_jet_deep_slides.py`.

Follows the jump-test post (59/60). Launch volume and jet share for Oct–Nov 2026
are this project's own weekly series; published jet-share estimates disagree by a
factor of six, so slide 63 brackets all of them. Speed and range figures are
published bands and sources conflict — see the generator's docstring.

---

Someone asked me a fair question about the jump test: fine, but how many deep jet-drone sorties are we actually talking about? Here is the arithmetic, and the answer is smaller and shakier than I expected.

Six weeks, 5 October to 15 November. Around 4,000 Shahed-class launches. On this project's series roughly 3,100 of those were jet airframes.

Now the funnel. Maybe 15–30% get tasked deep, past the 300 km line. Of those, maybe 5–15% ever produce two timestamped sightings you can honestly pair. Of those pairs, around 60% would land above the decision line.

That leaves 14 to 85 measurable jumps in six weeks. Two to fourteen a week, out of about 520 jet sorties a week.

You are not counting the raids. You are counting your luck.

Run it backwards and that is the useful part: each jumping pair you do observe stands in for roughly 11 to 33 deep sorties. The sighting-pair method is a telescope with enormous magnification and enormous error bars, and anyone quoting a count off it without the denominator is quoting their sampling rate.

It gets worse honestly. Published jet-share estimates run from 12% in one research analysis to two-thirds for daytime launches. Across that whole range the six weeks hold somewhere between 75 and 960 deep jet sorties. A factor of six in the share becomes a factor of forty in the answer.

Then the part I had wrong, and it changes the method.

Capacity to strike deep and fast? They cannot do both on one airframe.

Top speed burns the fuel that buys reach. Ukrainian forces record an actual cruise of 300–350 km/h. The 550–600 km/h intelligence figures describe a sprint, and sprinting the whole way collapses usable reach to roughly 270–450 km — Kharkiv, Dnipro, Kyiv at a stretch, nothing further west. Reporting is consistent that they accelerate on the terminal leg, or over air defences they already know about.

So the fear is real but it is bought, not free. A drone that arrives over Lviv crossed slowly. A drone that arrives fast did not come from far. Warning time to a target 450 km in goes from about 146 minutes at propeller cruise to 83 at jet cruise to 47 at a full sprint — and the 47-minute version gave up half its range to get there.

Which means a jump measured over a long deep-interior leg is the least likely place to find one, because that leg was flown at cruise. Look for jumps on short legs near the target, where the sprint happens and where observers are densest anyway. Same test, better aimed.

What would make this a measurement instead of an estimate: timestamps to the minute, a pairing rule published before the night rather than after, and fitting the implied-speed histogram as a two-population mixture so you recover the share without labelling a single airframe.

Numbers and method: dronespredictions.net → ⚡ Jet Leakage

#Ukraine #AirDefence #Shahed #DroneWarfare #OSINT #Geran #UAV #DefenceAnalysis #Forecasting #MilitaryAnalysis
