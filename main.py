"""Undervisited Radar v2: rank under-visited Roblox games by breakout odds.

Reads snapshot JSON files (``*.in``) from an input directory and writes, for
each, a ``<name>.out`` JSON object ``{"ranked": [...]}`` listing the games
predicted most likely to break out (reach 100k visits within 30 days), with
the list length chosen to maximise the expected NDCG-style score under a
mixture over week types.

Model: an ensemble of a depth-4 gradient-boosted tree model and a ridge
regression on the log-margin to 100k visits, over 102 per-game features
(growth fits, levels, quality, launch behaviour, snapshot ranks). Week-type
posterior (none / quiet / normal / viral) scales the probabilities before
the list-length decision. Python standard library only, fully deterministic.
"""

import json
import math
import os
import sys
from bisect import bisect_left


# --------------------------------------------------------------------------
# Small numeric helpers
# --------------------------------------------------------------------------

def mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def clip(x, lo, hi):
    return min(max(x, lo), hi)


def safe_exp(x):
    return math.exp(clip(x, -700.0, 700.0))


def median(xs):
    if not xs:
        return 0.0
    s = sorted(xs)
    m = len(s) // 2
    if len(s) % 2:
        return float(s[m])
    return (s[m - 1] + s[m]) / 2.0


def pstdev(xs):
    if not xs:
        return 0.0
    mu = mean(xs)
    return math.sqrt(sum((x - mu) ** 2 for x in xs) / len(xs))


def slope_pts(pts):
    """Least-squares (slope, intercept) over (x, y) points."""
    if len(pts) < 2:
        return 0.0, (pts[0][1] if pts else 0.0)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    mx = mean(xs)
    my = mean(ys)
    sxx = sum((x - mx) ** 2 for x in xs)
    if sxx == 0:
        return 0.0, my
    slope = sum((x - mx) * (y - my) for x, y in pts) / sxx
    return slope, my - slope * mx


def fit_stats(pts):
    """(slope, intercept, r2, resid, se) for a least-squares line fit."""
    slope, inter = slope_pts(pts)
    if len(pts) < 3:
        return slope, inter, 0.0, 0.5, 0.5
    ys = [p[1] for p in pts]
    my = mean(ys)
    ss_tot = sum((y - my) ** 2 for y in ys)
    ss_res = sum((y - (inter + slope * x)) ** 2 for x, y in pts)
    r2 = 1.0 - ss_res / ss_tot if ss_tot else 0.0
    resid = math.sqrt(ss_res / max(1, len(pts) - 2))
    mx = mean([p[0] for p in pts])
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    se = resid / math.sqrt(sxx) if sxx else 0.5
    return slope, inter, r2, resid, se


def proj_future(level, slope, plat, grow_days):
    """Simulate 30 days of visits: growth `slope` for `grow_days`, then flat."""
    cur = level
    fut = 0.0
    for t in range(30):
        g = slope if t < grow_days else 0.0
        cur *= safe_exp(g + plat)
        fut += cur
    return fut


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-clip(z, -30.0, 30.0)))


# --------------------------------------------------------------------------
# Input parsing and guards
# --------------------------------------------------------------------------

def to_num(x, default=0.0):
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return default
    v = float(x)
    return v if math.isfinite(v) else default


def is_num(x):
    return (not isinstance(x, bool)) and isinstance(x, (int, float)) \
        and math.isfinite(float(x))


def parse_games(data):
    """Return a list of cleaned game dicts; invalid games are dropped."""
    if not isinstance(data, dict):
        return []
    games = data.get("games")
    if not isinstance(games, list):
        return []
    out = []
    seen = set()
    for g in games:
        if not isinstance(g, dict):
            continue
        gid = g.get("id")
        if not isinstance(gid, str) or gid in seen:
            continue
        if not is_num(g.get("visits")):
            continue
        seen.add(gid)
        daily_raw = g.get("daily_visits")
        daily = []
        if isinstance(daily_raw, list):
            for v in daily_raw:
                daily.append(max(0.0, to_num(v, 0.0)))
        out.append({
            "id": gid,
            "visits": max(0.0, float(g["visits"])),
            "fav": max(0.0, to_num(g.get("favorites"), 0.0)),
            "sess": max(0.0, to_num(g.get("avg_session_min"), 0.0)),
            "age": to_num(g.get("days_since_release"), 0.0),
            "daily": daily,
        })
    return out


# --------------------------------------------------------------------------
# Platform drift from established games
# --------------------------------------------------------------------------

def platform_drift(games):
    established = [g for g in games if g["visits"] >= 25000]
    if not established:
        return 0.0, 0.0
    ndays = min(len(g["daily"]) for g in established)
    if ndays == 0:
        return 0.0, 0.0
    slopes = []
    for g in established:
        d = g["daily"]
        if d and all(v > 0 for v in d):
            slopes.append(slope_pts([(i, math.log(v))
                                     for i, v in enumerate(d)])[0])
    plat_med = median(slopes) if slopes else 0.0
    tot = [sum(g["daily"][d] for g in established) for d in range(ndays)]
    plat_slope = slope_pts([(i, math.log(max(1.0, tot[i])))
                            for i in range(ndays)])[0]
    return plat_slope, plat_med


# --------------------------------------------------------------------------
# Per-game features
# --------------------------------------------------------------------------

def game_features(g, plat_slope, plat_med):
    d = g["daily"]
    n = len(d)
    visits = g["visits"]
    fav = g["fav"]
    sess = g["sess"]
    age = g["age"]
    need = 100000.0 - visits

    fav_shrunk = (fav + 2.0) / (visits + 60.0)

    pts = [(i, math.log(d[i])) for i in range(n) if d[i] > 0]
    slope_full_raw, inter, r2, resid, se = fit_stats(pts)
    lvl_reg = safe_exp(inter + slope_full_raw * (n - 1)) if pts else 0.0

    pts12 = [p for p in pts if p[0] < n - 2]
    slope12_raw, inter12, r2_12, resid12, se12 = fit_stats(pts12)
    npos12 = len(pts12)
    slope12 = clip(slope12_raw, -0.12, 0.28) * (npos12 / (npos12 + 2)) \
        if npos12 >= 2 else 0.0
    lvl12 = safe_exp(inter12 + clip(slope12_raw, -0.12, 0.28) * (n - 1)) \
        if pts12 else lvl_reg

    sm = []
    for i in range(n):
        window = [d[j] for j in range(max(0, i - 1), min(n, i + 2))
                  if d[j] > 0]
        sm.append(mean(window) if window else 0.0)
    pts_sm = [(i, math.log(sm[i])) for i in range(n) if sm[i] > 0]
    slope_sm_raw, inter_sm, _, _, _ = fit_stats(pts_sm)
    slope_sm = clip(slope_sm_raw, -0.12, 0.28)
    lvl_sm = safe_exp(inter_sm + slope_sm * (n - 1)) if pts_sm else lvl_reg

    slope_r7 = clip(fit_stats([p for p in pts if p[0] >= n - 7])[0],
                    -0.15, 0.30)
    slope_f7_raw = fit_stats([p for p in pts if p[0] < 7])[0]

    last3 = d[-3:] if n else []
    level3 = mean(last3)

    prior_pos = [v for v in d[:-2] if v > 0] if n else []
    med_prior = median(prior_pos) if prior_pos else 0.0
    spike = max(d[-2:]) / max(1.0, med_prior) if med_prior > 0 and d else 0.0
    cap = 3.0 * med_prior if med_prior > 0 else math.inf
    level_sust = mean([min(v, cap) for v in last3])

    lvl_use = max(1.0, min(lvl_sm, max(level_sust, lvl12 * 1.5)))

    shrink = 1.0 / (1.0 + (se12 / 0.05) ** 2) if npos12 >= 3 else 0.25
    slope_shrunk = clip(slope12 * shrink + slope_sm * (1.0 - shrink) * 0.5,
                        -0.12, 0.28)
    sl_use = slope_shrunk

    def margin(gd):
        return math.log((proj_future(lvl_use, sl_use, plat_med, gd) + 30.0)
                        / (need + 30.0))

    margin7 = margin(7)
    margin14 = margin(14)
    margin21 = margin(21)
    margin30 = margin(30)
    margin10 = margin(10)
    margin17 = margin(17)
    margin24 = margin(24)

    lo, hi = -0.05, 0.6
    for _ in range(40):
        mid = (lo + hi) / 2.0
        if proj_future(lvl_use, mid, plat_med, 30) < need:
            lo = mid
        else:
            hi = mid
    req_slope = (lo + hi) / 2.0

    diffs = [math.log(d[i] / d[i - 1]) for i in range(1, n)
             if d[i] > 0 and d[i - 1] > 0]
    vol = pstdev(diffs) if len(diffs) > 2 else 0.0
    up_share = mean([1.0 if x > 0 else 0.0 for x in diffs])

    nz_idx = [i for i in range(n) if d[i] > 0]
    nz_vals = [d[i] for i in nz_idx]
    npos = len(nz_idx)

    launch_growth = clip(
        math.log((nz_vals[-1] + 1.0) / (nz_vals[0] + 1.0))
        / max(1, nz_idx[-1] - nz_idx[0]), -0.3, 0.3) if npos >= 2 else 0.0
    launch_first = math.log(nz_vals[0] + 1.0) if nz_vals else 0.0
    launch_mean = math.log(mean(nz_vals) + 1.0) if nz_vals else 0.0
    fade = math.log((mean(nz_vals[:3]) + 1.0)
                    / (mean(nz_vals[-3:]) + 1.0)) if npos >= 3 else 0.0

    early_pos = [v for v in d[:7] if v > 0]
    early = mean(early_pos) if early_pos else 0.0
    late_pos = [v for v in d[7:] if v > 0] if n > 7 else []
    late = mean(late_pos) if late_pos else level3
    growth_ratio = math.log((late + 1.0) / (early + 1.0)) if early > 0 else 0.0

    quality = 0.9 * math.log(fav_shrunk) + 0.8 * math.log(sess + 0.5)
    is_flat = 1.0 if abs(slope_shrunk) < 0.03 and npos >= 8 else 0.0
    is_new = 1.0 if age <= 4 else 0.0
    log_lvl_use = math.log(lvl_use + 1.0)
    slope_minus_req = sl_use - req_slope

    f = {}
    f["log_level3"] = math.log(level3 + 1.0)
    f["log_level_sust"] = math.log(level_sust + 1.0)
    f["log_lvl_use"] = log_lvl_use
    f["slope_full"] = clip(slope_full_raw, -0.15, 0.30)
    f["slope12"] = slope12
    f["slope_sm"] = slope_sm
    f["slope_shrunk"] = slope_shrunk
    f["npos12"] = float(npos12)
    f["r2"] = r2
    f["r2_12"] = r2_12
    f["resid12"] = resid12
    f["slope_t"] = clip(slope12_raw / max(se12, 0.005), -8.0, 8.0) \
        if npos12 >= 3 else 0.0
    f["slope_r7"] = slope_r7
    f["accel"] = slope_r7 - clip(slope_f7_raw, -0.15, 0.30)
    f["growth_ratio"] = growth_ratio
    f["spike_log"] = math.log1p(spike)
    f["fav_shrunk"] = fav_shrunk
    f["log_fav_shrunk"] = math.log(fav_shrunk)
    f["sess"] = sess
    f["log_sess"] = math.log(sess + 0.5)
    f["quality"] = quality
    f["age"] = float(age)
    f["log_age"] = math.log(max(age, 1.0))
    f["age_gt45"] = 1.0 if age > 45 else 0.0
    f["log_visits"] = math.log(visits + 1.0)
    f["visits_frac"] = visits / 25000.0
    f["log_need"] = math.log(need)
    f["npos"] = float(npos)
    f["vol"] = vol
    f["up_share"] = up_share
    f["plat_slope"] = plat_slope
    f["plat_med"] = plat_med
    f["margin7"] = margin7
    f["margin14"] = margin14
    f["margin21"] = margin21
    f["margin30"] = margin30
    f["req_slope"] = req_slope
    f["slope_minus_req"] = slope_minus_req
    f["launch_growth"] = launch_growth
    f["launch_first"] = launch_first
    f["launch_mean"] = launch_mean
    f["fade"] = fade
    f["is_new"] = is_new
    f["is_flat"] = is_flat
    f["flat_x_quality"] = is_flat * quality
    f["flat_x_level"] = is_flat * log_lvl_use
    f["flat_x_visitsfrac"] = is_flat * visits / 25000.0
    f["quality_x_slope"] = quality * slope_shrunk
    f["quality_x_margin14"] = quality * margin14
    f["slope_x_level"] = slope_shrunk * log_lvl_use
    f["r2_x_slope"] = r2_12 * slope12
    f["plat_x_slope"] = plat_med * slope_shrunk * 10.0
    f["new_x_quality"] = is_new * quality
    f["new_x_level"] = is_new * log_lvl_use
    f["new_x_plat"] = is_new * plat_med * 10.0

    # --- extra quantities -------------------------------------------------
    fav_share = fav / max(1.0, visits)
    log_fav_share = math.log(fav_share + 0.002)
    launch_level_mean = math.log(mean(nz_vals) + 1.0) if nz_vals else 0.0
    launch_level_last = math.log(nz_vals[-1] + 1.0) if nz_vals else 0.0
    launch_level_first = launch_first
    sl_nz = slope_pts([(i, math.log(v)) for i, v in zip(nz_idx, nz_vals)])[0] \
        if npos >= 2 else 0.0
    launch_slope_shrunk = clip(sl_nz, -0.3, 0.3) * (npos / (npos + 2))
    is_launch = 1.0 if npos <= 7 else 0.0
    launch_quality = 0.9 * log_fav_share + 0.8 * math.log(sess + 0.5)
    days_flat = need / max(1.0, lvl_use)
    log_days_flat = math.log(days_flat + 1.0)
    fav_recent = math.log(fav / max(1.0, sum(d[-7:])) + 0.002)
    last_resid = clip(math.log(d[-1]) - (inter + slope_full_raw * (n - 1)),
                      -1.5, 1.5) if pts and d and d[-1] > 0 else 0.0
    slope_last3 = clip(slope_pts([p for p in pts if p[0] >= n - 3])[0],
                       -0.4, 0.4)
    consec = 0
    i = n - 1
    while i >= 1 and d[i] > d[i - 1] > 0:
        consec += 1
        i -= 1
    drawdown = math.log((d[-1] + 1.0) / (max(d) + 1.0)) if d else 0.0
    if npos >= 3:
        lin_slope_rel = clip(
            slope_pts([(i, float(v)) for i, v in zip(nz_idx, nz_vals)])[0]
            / max(1.0, mean(nz_vals)), -0.5, 0.5)
    else:
        lin_slope_rel = 0.0
    gd_dyn = clip(13.0 + 2.2 * quality - 14.0 * vol + 7.0 * r2_12,
                  4.0, 30.0)
    margin_dyn = math.log(
        (proj_future(lvl_use, slope_shrunk, plat_med, round(gd_dyn)) + 30.0)
        / (need + 30.0))

    f["launch_level_mean"] = launch_level_mean
    f["launch_level_last"] = launch_level_last
    f["launch_level_first"] = launch_level_first
    f["launch_slope_shrunk"] = launch_slope_shrunk
    f["is_launch"] = is_launch
    f["launch_quality"] = launch_quality
    f["launch_x_quality"] = is_launch * launch_quality
    f["launch_x_level"] = is_launch * launch_level_mean
    f["launch_x_favshare"] = is_launch * log_fav_share
    f["launch_x_sess"] = is_launch * math.log(sess + 0.5)
    f["launch_x_plat"] = is_launch * plat_med * 10.0
    f["fav_share_raw"] = fav_share
    f["log_fav_share_raw"] = log_fav_share
    f["fav_recent"] = fav_recent
    f["log_days_flat"] = log_days_flat
    f["days_flat_lt30"] = 1.0 if days_flat < 30 else 0.0
    f["last_resid"] = last_resid
    f["slope_last3"] = slope_last3
    f["consec_up"] = float(consec)
    f["drawdown"] = drawdown
    f["lin_slope_rel"] = lin_slope_rel
    f["margin_dyn"] = margin_dyn
    f["gd_dyn"] = gd_dyn
    f["margin10"] = margin10
    f["margin17"] = margin17
    f["margin24"] = margin24
    f["quality_x_margin30"] = quality * margin30
    f["quality_x_margin_dyn"] = quality * margin_dyn
    f["vol_x_margin14"] = vol * margin14
    f["r2_x_margin14"] = r2_12 * margin14
    f["flat_x_daysflat"] = is_flat * log_days_flat
    f["age_decay_slope"] = safe_exp(-age / 30.0) * slope_shrunk
    f["slope_x_req_gap"] = slope_minus_req * log_lvl_use
    f["sess_x_slope"] = math.log(sess + 0.5) * slope_shrunk
    f["fav_x_slope"] = log_fav_share * slope_shrunk
    return f


RANK_KEYS = ["margin14", "slope_shrunk", "quality", "log_lvl_use",
             "margin_dyn", "launch_quality"]


def add_rank_features(feat_list):
    m = len(feat_list)
    for key in RANK_KEYS:
        vals = [f[key] for f in feat_list]
        svals = sorted(vals)
        mu = mean(vals)
        sd = pstdev(vals) if m > 1 else 1.0
        if sd == 0:
            sd = 1.0
        denom = max(1, m - 1)
        for f in feat_list:
            f["rank_" + key] = bisect_left(svals, f[key]) / denom
            f["z_" + key] = (f[key] - mu) / sd


# --------------------------------------------------------------------------
# Probability model
# --------------------------------------------------------------------------

def game_probability(x, age, P):
    f_score = P["gbm_init"]
    lr = P["gbm_lr"]
    for tree in P["trees"]:
        node = tree[0]
        while node[0] >= 0:
            node = tree[node[2]] if x[node[0]] <= node[1] else tree[node[3]]
        f_score += lr * node[4]
    p_gbm = sigmoid(f_score)

    mu = P["ridge_mu"]
    sd = P["ridge_sd"]
    w = P["ridge_w"]
    pred = P["ridge_ymean"] + sum(w[i] * (x[i] - mu[i]) / sd[i]
                                  for i in range(len(x)))
    p_ridge = sigmoid(P["ksig"] * pred / P["ridge_sigma"])

    wg = P["wg"]
    p = clip(wg * p_gbm + (1.0 - wg) * p_ridge, 0.001, 0.999)
    if age >= 60:
        p = 0.001
    elif age > 45:
        p = min(p, 0.05)
    return p


# --------------------------------------------------------------------------
# Week-type posterior and list-length choice
# --------------------------------------------------------------------------

TYPES = ["none", "quiet", "normal", "viral"]


def week_posterior(plat_med, feat_list, probs, P):
    wf = [plat_med * 100.0,
          float(sum(1 for f in feat_list if f["slope_shrunk"] > 0.10)),
          sum(probs),
          float(sum(1 for p in probs if p > 0.05))]
    scale = P["type_scale"]
    weights = []
    for t in TYPES:
        cen = P["type_centroids"][t]
        dist = sum(((wf[i] - cen[i]) * scale[i]) ** 2 for i in range(4))
        weights.append(P["type_prior"][t] * math.exp(-dist))
    total = sum(weights)
    if total <= 0:
        return {t: 0.25 for t in TYPES}
    return {t: weights[i] / total for i, t in enumerate(TYPES)}


W = [1.0 / math.log2(i + 2) for i in range(10)]
WSUM = [0.0]
for _w in W:
    WSUM.append(WSUM[-1] + _w)
BARS = (0.2, 0.4, 0.6)


def other_distribution(other_probs):
    """Poisson-binomial count distribution truncated at 12 (mass folds in)."""
    dist = [1.0] + [0.0] * 12
    for p in other_probs:
        nd = [0.0] * 13
        for k in range(13):
            if dist[k] == 0.0:
                continue
            nd[k] += dist[k] * (1.0 - p)
            nd[min(k + 1, 12)] += dist[k] * p
        dist = nd
    return dist


def list_value(L, pick_probs, all_probs, other_dist):
    if L == 0:
        v = 5.0
        for p in all_probs:
            v *= (1.0 - p)
        return v
    passes = [0.0, 0.0, 0.0]
    for mask in range(1 << L):
        prob = 1.0
        gain = 0.0
        hits = 0
        for i in range(L):
            if mask & (1 << i):
                prob *= pick_probs[i]
                gain += W[i]
                hits += 1
            else:
                prob *= (1.0 - pick_probs[i])
        if prob == 0.0:
            continue
        for t_o in range(13):
            pt = other_dist[t_o]
            if pt == 0.0:
                continue
            total_hits = hits + t_o
            if total_hits == 0:
                s = 0.0
            else:
                s = gain / WSUM[max(L, min(total_hits, 10))]
            wgt = prob * pt
            for b in range(3):
                if s >= BARS[b]:
                    passes[b] += wgt
    return 2.0 * (passes[0] + passes[1] + passes[2])


def choose_ranked(ranked_ids, probs_by_rank, posterior, P):
    """ranked_ids/probs_by_rank: eligible games sorted by (-p, id)."""
    top_n = min(10, len(ranked_ids))
    sum_p = sum(probs_by_rank)
    vmix = [0.0] * (top_n + 1)
    for t in TYPES:
        post = posterior[t]
        if post == 0.0:
            continue
        mu_t = P["type_mu"][t]
        if mu_t == 0 or sum_p <= 0:
            scaled = [0.0] * len(probs_by_rank)
        else:
            c = mu_t / sum_p
            scaled = [min(p * c, 0.999) for p in probs_by_rank]
        other_dist = other_distribution(scaled[10:])
        for L in range(top_n + 1):
            vmix[L] += post * list_value(L, scaled[:L], scaled, other_dist)
    vmax = max(vmix)
    if vmix[0] >= vmax - 1e-9:
        return []
    eps = P["eps"]
    chosen = 0
    for L in range(top_n + 1):
        if vmix[L] >= vmax - eps:
            chosen = L
    return ranked_ids[:chosen]


# --------------------------------------------------------------------------
# Snapshot processing and entry point
# --------------------------------------------------------------------------

def process_snapshot(data, P):
    games = parse_games(data)
    plat_slope, plat_med = platform_drift(games)
    eligible = [g for g in games if g["visits"] < 25000]
    if not eligible or P is None:
        return []
    feat_list = [game_features(g, plat_slope, plat_med) for g in eligible]
    add_rank_features(feat_list)
    names = P["feature_names"]
    probs = []
    for g, f in zip(eligible, feat_list):
        x = [f[name] for name in names]
        probs.append(game_probability(x, g["age"], P))
    order = sorted(range(len(eligible)),
                   key=lambda i: (-probs[i], eligible[i]["id"]))
    ranked_ids = [eligible[i]["id"] for i in order]
    probs_by_rank = [probs[i] for i in order]
    posterior = week_posterior(plat_med, feat_list, probs, P)
    return choose_ranked(ranked_ids, probs_by_rank, posterior, P)


def load_params():
    candidates = []
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        candidates.append(os.path.join(bot_dir, "params.json"))
    candidates.append(os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "params.json"))
    candidates.append(os.path.join(os.getcwd(), "params.json"))
    for path in candidates:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                return json.load(fh)
        except (OSError, ValueError):
            continue
    return None


def main(argv):
    in_dir = argv[1] if len(argv) > 1 else os.environ.get(
        "MAKEFUN_INPUT_DIR", "/input")
    out_dir = argv[2] if len(argv) > 2 else os.environ.get(
        "MAKEFUN_OUTPUT_DIR", "/output")
    params = load_params()
    os.makedirs(out_dir, exist_ok=True)
    try:
        names = sorted(os.listdir(in_dir))
    except OSError:
        names = []
    for name in names:
        if not name.endswith(".in"):
            continue
        ranked = []
        try:
            with open(os.path.join(in_dir, name), "r",
                      encoding="utf-8") as fh:
                data = json.load(fh)
            ranked = process_snapshot(data, params)
        except Exception:
            ranked = []
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w",
                  encoding="utf-8") as fh:
            fh.write(json.dumps({"ranked": ranked}))


if __name__ == "__main__":
    main(sys.argv)
