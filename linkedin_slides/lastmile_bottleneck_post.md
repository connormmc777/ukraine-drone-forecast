# LinkedIn post — Last-Mile Sim / Theory of Constraints

Slides, in order:
45_lm_cover · 46_lm_four_stations · 47_lm_constraint_curves ·
48_lm_herbie_matrix · 49_lm_remove_hurdles · 50_lm_verdict
(or upload `lastmile_bottleneck_carousel.pdf` as a document post)

Every figure quoted below is computed by `drone_app/lastmile_sim.py`
and re-rendered by `make_lastmile_slides.py`. If the model changes,
re-run the script and re-check the numbers in this copy.

---

A question I kept getting asked: if NATO handed Ukraine autonomous last-mile
logistics trucks — robot resupply driving through the drone kill-zone — how
much more ground would that take back?

So I built the model. The answer wasn't the one I expected.

The method is Goldratt's Theory of Constraints, the one from *The Goal*,
written about factory floors. An advance is a production line. Tonnage enters
at a railhead and has to clear four stations in series before it becomes ground
retaken:

🔵 RAIL — what the railhead can push forward
🟠 HAUL — railhead to forward depot: truck round-trips, plus interdiction past
the ~90 km rail envelope
🟢 GREY — depot to the fighting line: the last mile, through the FPV kill-zone
🔴 FORCE — the troops to actually hold what you take

The rate of advance is the MINIMUM of those four. That is the entire model.
On the chart you get four coloured ceilings and a black line underneath them —
the black line is the minimum, and the minimum is all you ever get.

Then I lifted the hurdles one at a time. Logistics UGVs. An escort swarm over
the last mile. Autonomous long-haul running 22 hours a day. Double the fleet.
Thirty km of repaired forward rail. Double the force generation. And watched
where the bottleneck moved.

Across six real axes and seven scenarios, the last mile is never the binding
constraint at the depth those axes actually sit. Not one green cell on the
matrix.

Ground retaken over 26 weeks, on the two axes Ukraine can actually resource:
1,077 km² with status-quo crewed trucks. 1,077 km² with robot convoys and
escort swarms. Identical. Five scenarios of logistics spending, zero extra
ground.

What does move it: 30 km of repaired forward rail (1,283 km²) and doubling
force generation (2,079 km²). Track and troops.

Even at the single most favourable moment on the whole map — Dobropillia–
Pokrovsk at 77 km from its railhead in September–October, the one point where
the last mile genuinely was the slowest station — an escorted autonomous last
mile buys 4%.

Caveat, loudly: this is a structural model fitted to five observations from one
campaign. It is built to be argued with, and every parameter, assumption and
falsifier is on the page.

But the shape of the result survives the uncertainty, because it turns on
ordering rather than levels: the constraint everyone is funding is not the
constraint that is binding.

Model, assumptions and falsifiers: dronespredictions.net → 🚚 Last-Mile Sim
Code: github.com/connormmc777/ukraine-drone-forecast

#Logistics #Ukraine #TheoryOfConstraints #DefenceTech #Autonomy
