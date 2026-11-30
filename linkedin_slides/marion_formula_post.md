# LinkedIn post — the Marion Formula (document post)

Attach `botzkrieg_economics_paper.pdf` (8 pages; §11 is the formula).
Rebuild it after editing `concepts/botzkrieg-economics.md`:
`python3 linkedin_slides/make_botzkrieg_paper_pdf.py`

Paragraphs are unwrapped so the text pastes into LinkedIn without stray breaks.
The paper link 404s until `concepts/` is committed and pushed.

---

Everyone quotes the exchange ratio — a $600 drone against a $200,000 vehicle. That number is a category error. It isn't a ratio. It's a matrix, and the other side is holding the far end of it.

Here is the formalisation. I'm calling it the Marion formula: combat interconnection, and the shifting of the scale.

Two sides allocate. You spread a(t) across levers — escort density, long-haul autonomy, rail repair, holding automation, dispersal, timing. They spread d(t) across counters — radio FPV, fibre FPV, operator training, ISR dwell, EW, artillery. Between you sits the exchange matrix M(t), where M_ij is the cost imposed per unit cost spent when lever i meets counter j. A cell above 1 is a cell you are winning.

The scale is a matrix game:

V(t) = max over a of min over d of a' M(t) d

You maximise exactly what they minimise, over one shared matrix. Neither side sets V. The pair sets it. That is the interconnection.

Winning the exchange still doesn't take ground, because ground is gated by the slowest station in your own line:

dG/dt = min over k of S_k(a,t) · g(V − 1)

An exchange advantage converts only where the binding constraint is also the thing you are funding.

And the matrix moves, because use reveals:

dM_ij/dt = − λ_j · u_ij(t) · M_ij + μ_i(t)

u is exposure, how hard you are using that lever. λ is their counter-adaptation rate. μ is your innovation rate restoring the cell. Their matrix obeys the mirror equation with your λ. Two coupled flows over one shared matrix — that is the dance.

Three things fall out of it.

An advantage has to be rationed. Exposure sits inside the decay term, so using a winning cell consumes it. The optimal use rate is interior: hard enough to matter before the cell decays, restrained enough not to teach the counter. That is an exhaustible-resource problem, not a procurement decision.

The two optimisations are coupled through your own allocation. a moves the gate and the decay at once, so spending to win a ratio can close the gate and burn the cell in the same quarter.

Stasis is an equilibrium, not a failure. When both sides are gated at a station neither can elevate — force generation, for both — dG/dt goes to zero while V oscillates near 1 and both treasuries keep emptying. A static front line is not an absence of optimisation. It is two optimisations cancelling.

So ground goes to whichever side sustains three conditions together: a binding station its budget can actually move, μ beating the other side's λ in the cells it depends on, and a re-allocation period shorter than the enemy's counter-adaptation period.

The honest limit: λ, μ and u are estimated nowhere, and M is not measured. This is structure, not calibration. Its value is that it says what would have to be measured.

Paper, §11: github.com/connormmc777/ukraine-drone-forecast/blob/main/concepts/botzkrieg-economics.md
