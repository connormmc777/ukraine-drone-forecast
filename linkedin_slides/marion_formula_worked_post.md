# LinkedIn post — the Marion Formula, with the worked example

Four images, in order:
51_marion_formula.png · 52_marion_symbols.png · 53_marion_matrix.png ·
54_marion_worked_example.png

Rebuild them with `python3 linkedin_slides/make_marion_slides.py`.
Paragraphs are unwrapped so the body pastes into LinkedIn cleanly.

The week-by-week figures are model output from `drone_app/lastmile_sim.py`,
starting the calibration axis at 77 km. The two observed anchors the model
reproduces are 49 km²/wk at 77 km and 28 km²/wk at 95 km.

---

Ukraine ran the Botzkrieg test on the Dobropillia–Pokrovsk axis. Here is the formula that explains how it ended, and then the week-by-week.

Three equations. I'm calling them the Marion formula.

V(t) = max over a of min over d of a' M(t) d

dG/dt = min over k of S_k(a,t) · g(V − 1)

dM_ij/dt = − λ_j · u_ij · M_ij + μ_i

The first is the scale. You allocate a across your levers — escort swarms, autonomy, rail repair, holding automation, dispersal, timing. They allocate d across their counters — radio FPV, fibre FPV, operators, ISR, EW, artillery. The exchange matrix M sits between you, and you are maximising precisely what they are minimising. Neither side sets the rate. The pair sets it.

The second is the gate. Winning the exchange is not taking ground: ground is the slowest station in your own supply line, so an advantage converts only where it binds.

The third is the dance. Every cell decays as you use it, at their counter-adaptation rate. Use reveals.

Now the operation, with its fighting line 77 km from its own railhead.

Weeks 1–3: the last mile is the gate, at 49 km²/week. This is the window where an escorted autonomous convoy is worth something — the cell is live and it is the binding one.

Week 4: the advance has pushed the line past the 90-km rail envelope. The haul leg becomes the gate. 47.6 km²/week, then 39.9, then 29.5.

Week 18: 8 km²/week. Culmination at 412 km², with the line now 107.7 km from its railhead.

Run the same 18 weeks with an escorted autonomous last mile and the model returns 413 km². One square kilometre.

That is the gate term doing its work. The lever was winning its cell for three weeks. Then the gate moved — and what moved it was the advance the lever had paid for. The allocation changed which station binds. The two optimisations are coupled through your own spending, which is the part a procurement list cannot see.

The third equation is the sequel. Had the escort run all 18 weeks, exposure would have taught the counter, and their adaptation rate would have eaten the cell before the next operation needed it. An advantage has to be rationed, not simply deployed.

What the formula says to do instead: find the station that actually binds, check your budget can move it, and get your reallocation cycle inside the enemy's counter-adaptation cycle. On this axis that meant forward rail repair — the one lever that moves the envelope instead of stretching it.

Honest limit: the exchange matrix and the adaptation rates are measured nowhere, and the station model is fitted to five observations from one campaign. Structure, not calibration.

Paper: github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/botzkrieg-economics.md
