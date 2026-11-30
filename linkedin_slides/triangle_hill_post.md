# LinkedIn post — the Marion Formula at Triangle Hill

Four images, in order:
55_triangle_not_clausewitz.png · 56_triangle_matrix_1952.png ·
57_triangle_with_drones.png · 58_triangle_verdict.png

Rebuild with `python3 linkedin_slides/make_triangle_hill_slides.py`
(the game values are solved by LP at render time).

Case study: `concepts/marion-triangle-hill.md`.

---

Clausewitz describes a war in which you can kill the enemy's organisation. France, 1940: German manoeuvre collapsed French command, and the territory followed at almost no marginal cost. Land was the output of destroying an army.

Triangle Hill, October 1952, is the other regime. Intact command on both sides, replaceable units, secure rear areas, no centre of gravity to strike. When neither organisation can be killed there is nothing to do but buy ground at the going exchange rate, and time bills both treasuries whether or not the line moves.

So I solved it with the Marion formula.

The plan: five days, 200 casualties, conditional on maximum artillery and air support. Before execution those assets were diverted to White Horse Hill. The operation launched on a different allocation than the one its estimate was built on, and nobody recomputed the exchange.

The result: 42 days, the hill changing hands repeatedly, the defenders ending on their original ground. Casualty tallies differ by an order of magnitude across Chinese official figures, UN tallies and secondary accounts. Every one of them is far above the 200 the operation was authorised at.

The matrix — attacker's levers against defender's counters, illustrative cells, read as cost imposed per unit cost spent:

massed artillery — 0.30 vs tunnels, 1.20 vs night counterattack, 0.60 vs porter resupply
infantry assault — 0.25 / 0.80 / 0.35
air interdiction — 0.40 / 0.50 / 0.90

Solving the game: V = 0.40. Losing the exchange 2.5 to 1 at every allocation. One defensive counter — tunnels and reverse-slope fortification, itself built over the previous year against UN firepower — beat every lever on the board. No mix worked.

Then the gates, and this is the part worth keeping. Each side was gated at a different station. The defender's gate was supply: ammunition, water and food up to the tunnels through interdiction. That gate could be forced open with bodies, at a price they had decided to pay. The attacker's gate was neither supply nor infantry. It was the political casualty tolerance of a coalition in armistice talks during an election month. No budget raises that ceiling.

Now add drones. Persistent ISR, cheap precision strike, better spotting for the guns: V goes from 0.40 to 0.95. The gain is not against the tunnels, which are still rock. It is against the two columns the defender used to force its own gate open.

Then run the decay term. Camouflage, emission control, jamming, counter-UAS: V falls back to 0.50. A window, not a victory. What survives is the spotting uplift — 0.40 to 0.50, permanent, and still under 1.

Three things drones never touch. The crest still has to be held by somebody. The ceiling is political, and V cannot argue with it. And both sides get them.

Cells are illustrative and the solve is arithmetic on assumptions. The shape is the claim.

Case: github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/marion-triangle-hill.md
