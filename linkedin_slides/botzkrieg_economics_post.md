# LinkedIn post — Botzkrieg Economics (document post)

Attach `botzkrieg_economics_paper.pdf` (7 pages: thesis card, then the paper).
LinkedIn renders it as a swipeable document. Post body below; the body is
under the 3,000-character limit.

Rebuild the PDF after editing `concepts/botzkrieg-economics.md`:
`python3 linkedin_slides/make_botzkrieg_paper_pdf.py`

---

I built a model to ask whether robot logistics would help Ukraine retake ground. It said no. So I wrote the paper on what would.

The thesis, outlined:

1. The objective is a min(). An advance is four stations in series — rail, haul, the last mile through the drone kill-zone, and the force to hold what you take. Ground taken is the slowest of the four. So the gradient is zero in every direction except one: money spent on a station that isn't the slowest returns exactly nothing.

2. The binding station is force, not logistics. Across six real axes and seven scenarios, the last mile never binds. Robot convoys and escort swarms buy 0 km² over 26 weeks. I expected the opposite.

3. So the robot programme that matters is the one that holds ground, not the one that hauls supplies. Advance 12.9 km on a 13.4-km wedge and you create 25.7 km of new flank — a 2.9× holding bill for the ground you just took. That is why offensives culminate on a schedule, not at a terrain feature. Cut the troops needed per km of perimeter and depth becomes affordable. Nothing else moves that column.

4. Every lever has an interior optimum. Optimal convoy dispersal scales with the square root of convoy value. The operating window should end when the next hour's expected loss exceeds what it delivers — autonomy's real gift isn't 22 hours a day, it's choosing which hours, and stopping.

5. Impose cost on the enemy's constraint, not his cheapest input. Nobody out-buys a drone factory at $600 an airframe. What's scarce over there is trained operator crews and ISR dwell. Dispersal, timing and jamming are worth it because they tax that — so the metric is operator-hours denied per ton delivered, not dollars.

6. The weapon is the loop, not the hardware. Measure the four stations, elevate the lowest, expect counter-adaptation, re-measure. You win when your re-optimisation cycle is shorter than their counter-adaptation cycle. Two forces with identical inventories and different loop speeds produce different front lines.

7. Which is why the lines hold where they are. Both sides are force-limited. Russia doesn't run this programme — not because it can't buy the hardware, but because automating the station you already hold in surplus buys nothing. Same rule, read from the other chair. Ukraine's constraint is manpower, so substituting capital for manpower is the only move that attacks its own binding station.

Ground moves when three things arrive together: forward rail repair, a fall in holding density, and a loop that reallocates between them faster than the enemy adapts. One or two of the three gives you a bulge that culminates.

The weak point is named in the paper: the holding-density term is assumed, not fitted — the most important number in the argument and the least supported one.

Paper: github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/botzkrieg-economics.md — also attached above.
Model, parameters and falsifiers: dronespredictions.net → 🚚 Last-Mile Sim
