# LinkedIn post — the jump test (identifying jet Shaheds from sighting data)

Two images: 59_jet_jump_test.png · 60_jet_asymmetry.png
Rebuild with `python3 linkedin_slides/make_jet_test_slides.py`.

Speeds quoted are published figures and sources differ:
propeller Shahed-136 / Geran-2 ~180–185 km/h; Geran-3 ~300–370 km/h in
some reporting and 550–600 in others; Shahed-238 ~500–600 km/h.

---

A way to tell a jet Shahed from a propeller one, using nothing but sighting reports and a clock.

Take two sightings you believe belong to the same airframe, the second further into the interior. Divide the straight-line distance by the elapsed time. A propeller Shahed cruises around 180–185 km/h. The jet variants are reported anywhere from 300 to 600. If the implied speed is above what a propeller can do, the thing you saw was not a propeller.

Two details make that sound rather than sloppy.

The straight line is the shortest path it could possibly have flown. Any real route is longer, so the number you computed is a floor on its speed, never a ceiling. The error runs in the safe direction for a positive identification.

Ground speed is not airspeed. A 185 km/h airframe with a 50 km/h tailwind crosses the ground at 235. So the decision line goes at cruise plus a generous tailwind, not at cruise. Above that line, no propeller airframe accounts for the jump.

Now the part that matters more: the test confirms, and it cannot exclude.

A jet can look slow. Doglegs, orbits and holding patterns shrink the straight-line distance while the airframe is flying fast. The floor you measured sits far below the speed it actually flew. So every sighting that doesn't jump is simply unclassified — not a propeller, just unknown.

And the quiet failure mode is pairing. On a 200-drone night you aren't measuring one airframe, you're assuming two reports belong together. The number of spurious fast pairs grows with the square of the traffic, so the busiest nights manufacture the most phantom jets. An apparent jump is evidence of a jet or of a bad pairing, and those have to be weighed against each other before anyone publishes a number.

Two smaller ones. A five-minute timestamp error on a twenty-minute leg moves the implied speed by a quarter, and civilian sighting times are not telemetry. And speed separates fast from slow, not one airframe from another — a cruise missile clears the line too.

So what do you do with the ambiguous majority? Stop trying to label them.

Over hundreds of pairs, the distribution of implied speeds is a mixture of two populations. Fit the mixture and you recover the jet share of the night without classifying a single track. That is the number that actually drives planning anyway: intercept rates differ sharply by type, so the share is what sets expected leakers, and it is currently taken from intelligence statements rather than measured independently.

You lose the individual answer. You keep the one that changes what you do.

Jet-share and leakage model: dronespredictions.net → ⚡ Jet Leakage
