# THE MARION FORMULA AT TRIANGLE HILL — a worked historical case

**Why this battle.** Triangle Hill (Operation Showdown / Shangganling,
14 October – 25 November 1952) is the cleanest instance in the record of a
fight that Clausewitz cannot explain and the Marion formula can. Nothing was
decided. No centre of gravity was struck. Two intact organisations spent
six weeks pricing each other, and the side that could not afford the price
stopped.

- **Author:** Connor McSweeney
- **Date:** 2026-11-25
- **Companion:** `concepts/botzkrieg-economics.md` (§11 states the formula)
- **Licence:** CC0 1.0 Universal
- **Status:** the exchange cells below are **illustrative**, not measured. The
  historical figures are sourced and disputed; see §7.

---

## 1. Two regimes, and why only one of them is Clausewitz

Clausewitz describes a regime where the enemy **organisation** can be killed:
find the centre of gravity, break the command and control that holds the force
together, and the ground comes free afterwards because nobody is left to
contest it. France in 1940 is the pure case. The Wehrmacht did not buy French
territory by the square kilometre — it collapsed the French command system,
and the territory followed at almost no marginal cost. Land was the *output*
of destroying an organisation.

The other regime is the one where neither organisation can be killed. Both
sides have intact command, replaceable units, secure rear areas, and a
political authority that will not surrender. In that regime there is no centre
of gravity to strike, so there is nothing to do but **buy ground at the going
exchange rate**, and the war becomes an accounting problem conducted with
artillery. Time is the currency, because every week of contact bills both
treasuries whether or not the line moves.

Triangle Hill sits entirely in the second regime. So does the current
Russo-Ukrainian front. That is why the formula is worth writing down: the
Clausewitzian vocabulary of decisive points and centres of gravity has no term
for the thing that actually decided it.

## 2. The inputs

**The plan.** Operation Showdown was scoped at **five days and 200 UN
casualties**, for two hill masses north of Kimhwa. That estimate was explicitly
conditional on maximum artillery and air support. Before execution, the
artillery and air assets it depended on were **diverted to the Battle of White
Horse Hill**.

In the formula's terms: the plan computed V for an allocation **a** that was
then reallocated elsewhere. The operation was launched with a different `a`
than the one its exchange estimate had been built on — and nobody recomputed V.

**The outcome.** Forty-two days. The position changed hands repeatedly and the
PVA ended holding its original ground. The attack was halted.

**The casualties.** Sources disagree sharply and the disagreement is itself
evidence of how contested the accounting was:

| | figure | source type |
|---|---|---|
| US 7th Infantry Division | 365 killed, 1,174 wounded, 1 captured | one published UN tally |
| UN total, all units | figures to ~9,000 appear in secondary accounts | contested |
| PVA | ~11,500 | Chinese official |
| PVA | 19,000+ | UN estimate |

The point survives every one of these numbers: the operation cost its planners
between one and two orders of magnitude more than the budget they authorised,
and bought nothing.

## 3. The stations, for both sides

| Station | UN attacker | PVA defender |
|---|---|---|
| RAIL | ample | adequate to the railhead |
| HAUL | adequate | **under air interdiction** |
| GREY | the final slope, under observed fire | **porters carrying up to the tunnels at night** |
| FORCE | available, but see below | abundant, rotated by formation |

Each side was gated at a **different** station, which is the structural fact
that decided it.

The PVA's gate was the last leg: getting ammunition, food and water up to
tunnel positions through interdiction. That gate could be forced open with
bodies — porters, at night, at a price they were prepared to pay.

The UN's gate was not supply and not infantry. It was the **political casualty
tolerance** of a coalition in armistice talks during a US election month. That
gate cannot be forced open by spending anything. It is the one station where no
amount of budget raises the ceiling, which is exactly the condition §3 of the
companion paper says to look for.

## 4. The exchange matrix, as it stood in 1952

Entries are cost imposed on the defender per unit cost spent by the attacker,
**denominated in the attacker's own scarcity** — which is the whole trick.
A casualty was not priced the same by both sides, so the matrix is not
symmetric and is not counted in bodies.

Illustrative cells:

|  | tunnels / reverse slope | night mass counterattack | porter resupply |
|---|---|---|---|
| **massed artillery** | 0.30 | 1.20 | 0.60 |
| **infantry assault** | 0.25 | 0.80 | 0.35 |
| **air interdiction** | 0.40 | 0.50 | 0.90 |

Solving the matrix game for the attacker:

    V(1952) = 0.40        best play: air interdiction

**No mix of 1952 levers makes the exchange favourable.** The defender held one
counter — tunnels and reverse-slope fortification — that beat every attacker
lever on the board. Artillery had exactly one winning cell, against massed
night counterattack in the open, and the defender was free to simply not play
that column any more often than it chose. The attacker's optimum was 0.40:
losing the exchange by two and a half to one, by construction, before a shot
was fired.

Note what the tunnels were. They were the **λ term** from §11, already run to
completion: a counter-adaptation developed through 1951–52 specifically against
UN firepower. By October 1952 the attacker's best cell had already been
consumed by exposure, and no μ had restored it.

## 5. Solving the formula for the battle

    V       = 0.40        the exchange was lost before contact
    dG/dt   = min(stations) · g(V − 1)

With V below 1, the gate term is negative or zero: the operation could not
convert spending into retained ground at any allocation available to it. It
nonetheless ran for 42 days, because `dG/dt` governs ground, not expenditure —
nothing in the system stops you paying.

What stopped it was the other constraint, the one from the three-termed
objective: casualties against a fixed ceiling K. The operation was authorised
at K = 200 and halted somewhere between five and fifty times that figure, with
G unchanged.

**The formula's verdict on Operation Showdown:** it was not a failure of
execution. It was an operation whose exchange value was below 1 at every
allocation, launched after the one input its estimate depended on had been
reallocated, against the only gate that money cannot open.

## 6. The counterfactual: the same ground, with drones

Add one row to the matrix — persistent ISR with cheap precision strike — and
let it also improve the artillery row, since spotting apertures is most of the
problem:

|  | tunnels | night counterattack | porter resupply |
|---|---|---|---|
| massed artillery | 0.55 | 1.60 | 0.95 |
| infantry assault | 0.25 | 0.80 | 0.35 |
| air interdiction | 0.40 | 0.50 | 0.90 |
| **drone ISR + precision** | **0.95** | **2.40** | **2.10** |

    V(drones, before the counter) = 0.95      best play: drones

The exchange moves from losing 2.5 : 1 to roughly break-even. The gain is not
mainly against the tunnels, which are still rock. It is against the two
columns the defender depended on to **force its own gate open**: the night mass
counterattack and the porter chain. Drones attack the mechanism by which an
army with surplus manpower converts that surplus into supply and pressure. The
cheap input stops being cheap.

Now run §11's decay term. Camouflage, decoys, deeper apertures, emission
control, jamming and counter-UAS fire are the obvious λ response, and the
defender has every incentive to buy it:

|  | tunnels | night counterattack | porters | camouflage / EW / counter-UAS |
|---|---|---|---|---|
| massed artillery | 0.55 | 1.60 | 0.95 | 0.50 |
| infantry assault | 0.25 | 0.80 | 0.35 | 0.25 |
| air interdiction | 0.40 | 0.50 | 0.90 | 0.40 |
| drone ISR + precision | 0.95 | 2.40 | 2.10 | 0.45 |

    V(after counter-adaptation) = 0.50        best play: massed artillery

So the arc is **0.40 → 0.95 → 0.50**. A temporary move to parity, then a
permanent uplift of one tenth, because the spotting improvement to artillery
survives the counter even after the drone cell itself has been bought down.

**Three things drones do not change at Triangle Hill.**

1. **The holding problem.** Taking the crest and owning it are different
   purchases. Something still has to sit on it under shellfire, which is §4 of
   the companion paper: the holding-density term is what gates depth, and no
   drone in 1952 or 2026 relieves it.
2. **The casualty ceiling.** K is political. V can double and K does not move.
   Drones change the composition of the bill, not the authority that refuses to
   pay it.
3. **The symmetry.** Both sides get them. The matrix above gives drones to one
   side for clarity; the real game adds a drone row *and* a drone column, and
   the equilibrium settles at a new, more expensive stalemate.

## 7. Sources, and what is and is not claimed

Historical: planned duration and casualty estimate, the diversion of artillery
and air to White Horse Hill, the 14 October – 25 November dates and the halt
are from published accounts of Operation Showdown. Casualty totals differ
substantially between Chinese official figures, UN tallies and secondary
accounts, and this paper quotes the range rather than picking a side.

Not claimed: every matrix cell is illustrative. Nobody measured the exchange
rate of artillery against tunnels in 1952 and nobody has measured the drone
cells since. The LP that returns 0.40, 0.95 and 0.50 is arithmetic on assumed
inputs, reproducible from `linkedin_slides/make_triangle_hill_slides.py`. What
the exercise demonstrates is the *shape* of the answer: that a dominant
defensive counter sets the value of the whole game, that a new lever buys a
window rather than a victory, and that a political ceiling is a constraint no
exchange rate can argue with.

---

*Companion to `concepts/botzkrieg-economics.md`. Method: bounded arithmetic.*
