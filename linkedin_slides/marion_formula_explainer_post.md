# LinkedIn post — the Marion Formula, explained

The plain-language version. The denser statement-first version is in
`marion_formula_post.md`; post one or the other, not both.

Attach `botzkrieg_economics_paper.pdf` (8 pages; §11 is the formula).
Paragraphs are unwrapped so the text pastes without stray line breaks.

---

If the last mile isn't the bottleneck, what actually decides whether ground moves? Here is the formula, which I'm calling the Marion formula.

Start with the number everyone quotes: a $600 FPV drone destroying a $200,000 vehicle. It sounds decisive and explains nothing, because it is one cell of a grid.

Your side has levers — escort swarms, long-haul autonomy, rail repair, holding automation, dispersal, timing. Theirs has counters — radio FPV, fibre-optic FPV, operator training, ISR dwell, EW. Every pairing has its own rate. An escort swarm that beats radio-guided FPV does little against a fibre-optic drone, which emits nothing to scan for. Dispersal that frustrates artillery raises your own cost per ton. That grid of pairings is the exchange matrix M.

So the quantity that matters is not a ratio. It is the value of a matrix game:

V(t) = max over a of min over d of a' M(t) d

You choose an allocation a across your levers. They choose d across their counters. You are maximising precisely what they are minimising, on one shared matrix. Neither side picks the exchange rate — the pair of choices picks it. That is the interconnection, and it is why "our drone is cheaper than their missile" is an observation, never a strategy.

Second equation. Winning the exchange still doesn't take ground: it is gated by the slowest station in your own supply line:

dG/dt = min over k of S_k(a,t) · g(V − 1)

Read it as: ground accrues only when you are winning the exchange and the money is going to the binding constraint. Win the exchange somewhere that isn't binding and the left-hand side stays at zero. That is most defence spending.

Third equation, the one that names the thing:

dM_ij/dt = − λ_j · u_ij · M_ij + μ_i

Every cell decays as you use it. u is exposure, how hard you lean on that lever. λ is how fast they counter it once they have seen it. μ is how fast you restore the cell with something new. Their matrix decays the same way, driven by your λ. Two coupled flows over one shared matrix, each side's best move feeding the other's decay. That is the dance — and why no piece of hardware stays an answer for long.

Three things fall out.

An advantage has to be rationed, because using a winning cell consumes it. There is an optimal rate of use: hard enough to matter, restrained enough not to teach the counter.

Stasis is an equilibrium, not a failure. When both sides are gated at a station neither can elevate, ground stops moving while both keep spending. That is what a frozen front line is — two optimisations cancelling.

Ground goes to whoever holds three conditions at once: a binding station their budget can actually move, innovation faster than the other side's counter-adaptation, and a reallocation cycle shorter than the enemy's.

The honest limit: λ, μ, u and M are measured nowhere. This is structure, not calibration — it says what would have to be measured.

Paper: github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/botzkrieg-economics.md
