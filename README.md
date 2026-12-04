# Undervisited Radar — Breakout Forecaster

![make.fun](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4.svg)
![rank](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/tululo12/undervisited-radar-entry/rank.svg)
![reward](https://make.fun/badge/u-janzen-madsen-2-undervisited-radar-rank-the-next-3384a9d4/tululo12/undervisited-radar-entry/reward.svg)

Entry for the make.fun bounty "Undervisited Radar: Rank the Next Roblox
Breakout". The program reads a snapshot of game records from `/input/<id>.in`
and writes a ranked list of at most 10 eligible game ids (visits under 25,000)
to `/output/<id>.out`, likeliest to pass 100,000 visits within 30 days first.

## How it works

- Each eligible game gets a breakout probability from an ensemble of two
  models fitted on the 12 public practice snapshots:
  - a gradient-boosted tree ensemble (160 depth-3 trees, logistic loss), and
  - a ridge regression on the log margin between a mechanistic 30-day
    projection of the game's daily visits and the visits it still needs.
- Both models share 55 features per game: spike-resistant visit levels,
  smoothed and shrunk log-linear growth slopes with fit quality (R², residual,
  t-statistic), a one-day spike detector, favorites/session quality signals,
  age, mechanistic projection margins at 7/14/21/30 days, the growth slope the
  game would need to break out, the platform drift estimated from established
  games (25,000+ visits), and interactions between them.
- Eligible games are ranked by probability, and the list length is chosen to
  maximize the expected final points: the choice weighs the 0.2/0.4/0.6 score
  bars on breakout weeks against the chance that nothing breaks out (where
  only an empty list scores), under a Poisson-binomial distribution over the
  remaining eligible games.

The program is deterministic, uses only the Python standard library, and runs
in well under the 2-second per-case cap. Fitted parameters live in
`params.json`.

## Files

- `main.py` — the entrypoint (Python 3.13).
- `params.json` — fitted model parameters (feature order, tree ensemble,
  ridge weights).
- `LICENSE` — MIT license.
