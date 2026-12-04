# Undervisited Radar v2 — Rank the Next Roblox Breakout

![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)
![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/tululo12/undervisited-radar-entry/rank.svg)
![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/tululo12/undervisited-radar-entry/reward.svg)

Entry for the make.fun bounty "Undervisited Radar: Rank the Next Roblox
Breakout". Given a snapshot of Roblox games (visits, favorites, average
session length, age, and 14 days of daily visits), it ranks the
under-visited games (fewer than 25,000 visits) most likely to break out to
100,000 visits within 30 days, and chooses how many to list.

## Model v2

- **102 features per game**: shrunk log-linear growth fits over several
  windows (full series, first 12 days, smoothed series, recent 7 days),
  sustained and regression levels, spike-capped levels, projected 30-day
  margins to the 100k threshold at several growth horizons, the slope
  required to break out, volatility, launch behaviour, favorites/session
  quality, age, platform drift from established games, and within-snapshot
  rank/z-score features.
- **Ensemble probability**: a depth-4 gradient-boosted tree model blended
  with a ridge regression on the log-margin to 100k visits, with an age
  gate that suppresses old games.
- **Week-type detection**: a posterior over week types (none / quiet /
  normal / viral) from platform drift, the number of fast growers, and the
  total breakout probability mass; probabilities are rescaled per type.
- **List-length calibration**: the output length L (0–10) maximises the
  expected NDCG-style score, computed exactly by enumerating hit/miss
  patterns of the picks against a Poisson-binomial distribution of the
  remaining games, mixed over the week-type posterior. When no breakout is
  likely, the entry outputs an empty list.

Pure Python 3.13 standard library, fully deterministic, well under a second
per snapshot. Model parameters live in `params.json`; the entry point is
`main.py` (input directory = first argument, output directory = second).
