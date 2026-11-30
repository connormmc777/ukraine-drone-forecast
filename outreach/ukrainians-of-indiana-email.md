# Email — Ukrainians of Indiana

Audience: diaspora community organization. Advocacy and fundraising use, not
technical review. Every link below resolves TODAY (concepts/marion-triangle-hill.md
and concepts/model-diagnostics.md are deliberately NOT linked — still unpushed).

Contact details are left as a placeholder on purpose; add your own before sending.

---

**Subject:** Eight months of open-source analysis on the drone war — what the numbers say, free for you to use

Dear Ukrainians of Indiana,

My name is Connor McSweeney. For the past eight months I have been running an open-source analysis project on the Russian drone campaign against Ukraine — forecasting weekly strike volumes by oblast, scoring my own predictions in public, and modeling what actually limits Ukraine's ability to take ground back. Everything is free, public domain, and reproducible: no paywall, no consulting pitch, no patents.

I am writing because several of the findings are directly useful for advocacy, and one of them contradicts a story that is being told in the American press right now in a way that works against Ukraine's interests.

**1. The most important finding: drone numbers are down, but more drones are getting through than before.**

Russian launch volume has fallen about 56% since April — roughly 1,420 Shahed-class drones a week then, roughly 620 now. Nearly every Western headline reads that as Ukraine winning the air war.

Over the same months, the interception rate fell from about 92% to about 69%.

Those two changes very nearly cancel. The number of drones that actually reach their targets each week has not fallen meaningfully, and in some weeks it has risen. The cause is a shift in airframe: in mid-August, jet-powered drones (Geran-3 / Shahed-238 class) passed propeller models as the majority of what Russia launches. Jets are faster, harder to intercept, and far more expensive to shoot down.

**Why this matters to you:** "drone attacks are down" is being used as an argument that the emergency has passed and aid can taper. The data says the pressure on Ukrainian cities has not meaningfully eased — the composition changed, not the threat. That is a correction worth making every time you hear it, and you can point to the chart rather than arguing from impression.

**2. Jet drones trade speed for range — they cannot do both.**

Russia's jet drones are reported at 550–600 km/h, which has caused real alarm about deep strikes. Ukrainian forces record an actual cruise of 300–350 km/h. Sprinting the whole way collapses usable range to roughly 270–450 km. A drone that arrives over Lviv crossed slowly; a drone that arrives fast did not come from far.

Measured against 779 oblast-day records I hold, about 93% of drones land within 300 km of the front line and only about 7% go deep. The threat is concentrated near the front and in the east, not evenly spread. Warning time to a target 450 km inside Ukraine drops from about 146 minutes at propeller speed to 83 at jet cruise, and 47 only in a full sprint that sacrifices half the range.

**3. Small raids get through better than large ones — the opposite of what everyone assumes.**

Across 77 nights of matched data, the biggest raids were intercepted at about 92.7% and the smallest third at about 86.5%. Large waves are diluted with cheap decoys; small waves are where the defense is thinnest. This is a concrete argument for round-the-clock coverage against small waves, not just surge response — and small waves are exactly what the jet fleet makes cheap for Russia.

**4. The improvement since September came from money arriving — and from knowing what your own equipment does.**

Ukraine's interception rate stopped falling in September and has climbed since, from about 66% to about 69% — while the share of hard-to-kill jet drones kept rising. That is a real reversal, and it is tempting to read it as Ukraine simply out-thinking Russia.

I built a simulation to test that reading and it did not survive. I set up two artificial air campaigns, one where the defense can learn from every night's results and one where it cannot learn at all, then asked whether you could tell them apart from the intercept numbers alone.

You cannot, and the reason matters.

**The September turn is the funding, not the cleverness.** A defense with no learning capacity whatsoever, handed the same budget increase at the same moment, produces the same apparent turning point in 53% of runs — more often than the learner did. Every behavioral signature I proposed for "this side is adapting" came out at roughly coin-flip accuracy. Only one measurement separated the two worlds reliably: the sheer level of capability on hand.

**And then the finding I did not expect, which is the practical one.** I ran three defenses with identical budgets, identical information, and identical decision rules — the only difference was how well each understood its own weapons. Final capability, on a 0-to-1 scale where 0.834 is the theoretical ceiling:

- A defense that never adapts at all, frozen on its opening plan: 0.649
- A defense that learns only from overall outcomes — "we did worse last week, try something else": 0.652
- A defense that knows the actual engagement physics and tracks the kill probability of each interceptor type against each threat type: 0.825

Learning from headline results bought essentially nothing over standing still. Learning with instrumented knowledge of its own systems captured almost the entire available gain. The reason is that the first kind of learner is accurate about the setup it already has and badly wrong about the setup it is considering, so it cannot tell which direction to move.

**Why this matters to you:** two things, and the second is the one I had not seen argued anywhere.

First, the turn in the numbers is the money showing up. It is not evidence that Ukraine has solved the problem with ingenuity and needs less support — it is evidence that support converts directly into intercepted drones. The twenty-four weeks before it were not a failure of skill; they were a period when the direction was obvious and the budget was not there to move.

Second, hardware alone underperforms badly. The same dollars produce roughly four times the improvement when the force can measure which interceptor actually kills which threat, at what rate, in what conditions. That means test ranges, telemetry on engagements, systematic after-action data collection, and the analysts to use it are not overhead — they are the multiplier on everything else in the aid package. They are also unglamorous, cheap, and almost never in the headline ask.

**5. The six capability requests the data supports.**

These come straight off the model and have been outstanding since 17 August 2026, the day Ukrainian intelligence publicly confirmed jet-drone production had passed piston production:

- APKWS-class guided rockets for F-16s and helicopters, at scale
- 2026 interceptor-missile deliveries restored to the 2025 pace
- Funding to mass-produce Ukrainian jet-interceptor drones
- Ukrainian interceptor-drone production at thousands per month
- Forward radar and sensor networks for jet-drone early warning
- A 24/7 small-wave coverage doctrine

If your organization speaks to congressional offices, these six are specific, cheap relative to their effect, and each one is traceable to a number rather than a preference.

One more I would add on the strength of the simulation above, which is not on the published list: **funding for engagement instrumentation and the analysis capacity to use it** — the measurement layer that turns interceptor deliveries into four times the effect. It is the cheapest line item on the page and the easiest one to cut from a budget.

**6. On the ground: it is track and troops, not robot trucks.**

I built a constraint model of how an advance actually works — rail capacity, long-haul trucking, the last mile through the drone kill-zone, and the troops needed to hold what you take. The rate of advance is the slowest of those four, so money spent on any other one returns nothing.

I expected the model to endorse autonomous resupply trucks, the fashionable ask. It did not. Across six real axes and seven scenarios, the last mile is never the binding constraint. Robot convoys and escort swarms bought 0 km² of ground over 26 weeks — 1,077 km² with ordinary crewed trucks, 1,077 km² with robots. What did move it: 30 km of repaired forward rail (1,283 km²) and doubling force generation (2,079 km²).

**Why this matters to you:** if someone approaches your organization for funding or endorsement of autonomous logistics, the honest read is that it is not where the constraint sits. Forward rail repair, and anything that lets fewer soldiers hold the same ground — sensors, remote weapon stations, uncrewed screening — are where the same dollar buys ground. Ukraine's binding constraint is manpower, so substituting machines for soldiers in the *holding* role is the only move that attacks it.

**7. One concept, released into the public domain so nobody can lock it up.**

Fiber-optic-guided FPV drones are radio-silent and there is no fielded Western counter. I published a design for a mobile escort swarm with a dedicated tether-cutting class, as a defensive publication under CC0 — permanently free for Ukrainian builders and anyone else, with no patent claim reserved. If you know engineers or volunteer workshops who could use it, please pass it on. That is the entire reason it exists.

**8. What I got wrong, stated plainly.**

I think you should know the error rate of anyone handing you numbers.

My own weekly forecasts over-predicted in seven of eight scored weeks, by 32% in aggregate. And I published a figure saying 29% of drones strike deep into Ukraine before checking it against my own observation records, which say 7%. My spatial model was over-stating western oblasts by up to forty-fold. I found the cause, corrected it publicly, and the fix is documented. Every prediction is locked in a database before the week starts and scored afterward, so the record cannot be cherry-picked.

The simulation in section 4 cost me a finding too. My first version of it showed a beautiful, clean signature of learning — and then I checked the magnitudes and found that the exploration term in my own code was 103 times larger than the learning term. I had been measuring the fingerprint of trying things at random, not the fingerprint of learning. With the randomness switched off, the learner and the non-learner matched to three decimal places. I rebuilt it.

And the honest limit on that whole simulation: none of my artificial campaigns actually reproduces Ukraine's real trajectory. My best-performing simulated defense bottoms out well above where the real interception rate bottomed out. So that section tells you what is and is not detectable in principle — it does not tell you which of those worlds Ukraine is actually in. The funding conclusion and the instrumentation conclusion both survive that caveat; a claim about who is smarter would not.

I would rather give you a number with its error bars than a confident number you later have to retract in a meeting.

**How you can use this**

All of it is yours. Quote it, screenshot the charts, forward it to congressional staff, hand it to journalists, use it in a newsletter — no permission needed and no attribution required, though I am glad to be credited. If it would help, I can put together a one-page version for a specific audience, or walk through any of it on a call.

If anyone in your network holds data I do not — nightly figures, regional sighting records, anything from Ukraine directly — that would improve this work more than anything else I could do on my own.

Slava Ukraini.

Connor McSweeney
dronespredictions.net
[add your phone / preferred email here before sending]

**Links**

- Live dashboard and all charts: https://dronespredictions.net
- All code and data: https://github.com/connormmc777/ukraine-drone-forecast
- Jet-drone leakage analysis: https://dronespredictions.net → ⚡ Jet Leakage
- Ground-constraint model: https://dronespredictions.net → 🚚 Last-Mile Sim
- The ground paper: https://github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/botzkrieg-economics.md
- The public-domain escort-swarm design: https://github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/lictor-mesh.md
- The learning-vs-funding simulation, code and every number (section 4): https://lnkd.in/ggSbDcwD
