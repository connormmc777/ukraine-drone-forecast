# LinkedIn post — the Nexus Wars analogy

Two images, in order:
65_nexus_lane.png · 66_who_is_adapting.png

Rebuild with `python3 linkedin_slides/make_nexus_wars_slides.py`.

Key numbers: 93% of drones land inside 300 km of the front (observations.csv);
creep line 8% -> 31%; jet share 0 sign reversals in 31 weekly steps, lag-1
autocorr of differences +0.85; residual vs composition -0.06 pts/wk for 24
weeks then +0.31 pts/wk for 8.

Caveat stated in the post: the weekly series is smoother than observational
data would be (max step 2 pts vs real nightly sd of 6 pts).

---

There is a StarCraft II map called Nexus Wars. One lane, two bases, and you never control a unit. You buy production and income; your army spawns on a timer and walks itself into the enemy's. All the skill is in what you buy and when. The wave meets where the two builds balance, and that point drifts toward whoever is losing.

Eight months of Ukrainian air defence data and I cannot unsee it.

One lane is not a metaphor: 93% of drones land inside 300 km of the front. You never control a unit is literal — Shahed-class is fire-and-forget. And Russia does not buy sorties, it buys production, roughly 3,000 airframes a month.

The creep line is the intercept rate. The share of the wave that gets through is exactly where the two builds balance. April, 8% arrived. Now 31%. The line moved four lengths down the lane while the wave itself got smaller.

So who is actually playing well?

Here is the thing I did not expect. Only one side is running a feedback loop.

To learn from a system you need three things: an error signal, the means to act on it, and a cycle shorter than the game.

Ukraine has all three. The error signal is the nightly intercept rate — a loss function evaluated every single night, by location and by target type. The update is reallocation: what gets bought, what gets positioned where, which crews fly. The cycle is weeks. That is a closed loop, and it leaves a measurable fingerprint.

Russia's loop is open. Jet share went 0% to 80% over 32 weeks with zero sign reversals. A system responding to feedback oscillates — probes, overshoots, corrects. A clean monotonic ramp is tooling locked in long before, executing on schedule. Russia's update latency is a factory retooling cycle, measured in quarters. It is not reacting to last night. It cannot.

Now the part that reframes it. Take the intercept rate net of composition — observed, minus what the propeller-to-jet mix alone predicts. If the defence is learning, that residual rises.

For 24 weeks it fell, 0.06 points a week. Then it turned: plus 0.31 a week, intercept climbing 66% to 69% while the jet share kept rising 72% to 80%.

That plateau was not ignorance. The gradient was visible from May. A learner that knows the direction but has no budget to move cannot descend. Ukraine spent 24 weeks with a correct error signal and no capacity to act on it, and eight weeks actually moving once the capacity arrived.

The asymmetry is not intelligence. It is update latency, and whether you can afford the step.

Two honesties. My weekly series is smoother than real data would be, so "zero reversals" partly measures my curve, not Russia. And the analogy breaks where it matters: no nexus here has hit points, and income in the game is automatic, while here it is sanctions, supply chains and allied funding.

Charts and method: dronespredictions.net

#Ukraine #AirDefence #DroneWarfare #Strategy #MachineLearning #OSINT #SystemsThinking #Forecasting #DataAnalysis #DefenceAnalysis
