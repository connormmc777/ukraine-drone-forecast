# LinkedIn post — the master timeline

One image: 64_master_timeline.png
Rebuild with `python3 linkedin_slides/make_master_timeline.py`.

Everything on the chart comes from the repo:
  Shahed-class launches / intercept % / jet share % — pages/9_Jet_Leakage.py
  locked predictions + scored actuals — data/weekly_actuals_archive/*.json
  deep vs near-front (7/93 at 300 km) — MEASURED from data/observations.csv
    (the oblast model says 29%; it overstates deep oblasts ~4x — see
     analysis/model_diagnostics.py)

Forecast record: over-predicted in 7 of 8 scored weeks, +32% in aggregate,
mean absolute error 51%, median 35%, best 13%, worst 141%.

---

I put every series I track onto one timeline. Volume, the deep versus near-front split, the intercept rate, the jet share, the forecast forward — and, because it would be dishonest to leave it off, how my own predictions actually scored.

Start with the bad news about me.

Eight weeks were locked and scored against what came. I over-predicted in seven of them. In aggregate I called 15,659 and 11,833 arrived: 32% too high. Median miss 35%, worst week 141%. The blue dashed line sits above the black one almost everywhere, and that is my model being wrong in a consistent direction, which is the most useful kind of wrong because it is correctable.

Now the war.

Launch volume is down 56% since April — about 1,420 Shahed-class a week then, about 620 now. Every headline treats that as Ukraine winning the air defence fight.

Look at the bottom panel before you agree.

The intercept rate has fallen from 92% to 69%. Twenty-three points, almost monotonically, over the same months the launch count collapsed. The two lines cross in mid-August, which is when jet-powered airframes passed propellers as the majority of what gets launched.

That is the whole story in one picture. Fewer drones, each far more likely to arrive. Volume down 56% and interception down 23 points very nearly cancel. The pressure on the ground has not fallen anywhere near as much as the launch count suggests, and on some weeks it has not fallen at all.

Two things I want to be straight about, because the chart shows both rather than hiding them.

The black line sits above the orange and grey stack. They are not the same measurement. The stack is Shahed-class only; the black line is every aerial target, decoys and missiles included. The gap between them is the decoy economy, and it is not small.

And the split: 7% of drones go deep, past the 300 km line, against 93% near the front. I had this badly wrong until I checked it. My oblast model says 29%. The 779 oblast-day records I actually hold say 7%. The model over-states deep oblasts by a factor that grows with distance — 40x on Lviv, 4x on Rivne — while under-stating Sumy and Kharkiv by three. It is missing a decay term, and fitting one recovers a half-life of 195 km and cuts spatial error by a third. The published figure is the measured one.

Forward, the shaded zone holds volume roughly flat and lets the jet share keep drifting up. One note there: the blend formula I use returns about 66% interception at today's jet share while the observed series ends at 69%. The formula is three points pessimistic. Rather than draw a step that would be my model's error dressed up as an event, the forecast carries the formula's change off the observed level. Small choice, but the alternative is a lie in chart form.

Chart, data and method: dronespredictions.net

#Ukraine #AirDefence #DroneWarfare #Shahed #Forecasting #OSINT #DataVisualization #Analytics #DefenceAnalysis #Geran
