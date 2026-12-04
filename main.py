import json
import math
import os
import sys


def clip(x, lo, hi):
    return min(max(x, lo), hi)


def mean(xs):
    xs = list(xs)
    if not xs:
        return 0.0
    return sum(xs) / len(xs)


def median(xs):
    s = sorted(xs)
    n = len(s)
    if n == 0:
        return 0.0
    mid = n // 2
    if n % 2 == 1:
        return float(s[mid])
    return (s[mid - 1] + s[mid]) / 2.0


def pstdev(xs):
    xs = list(xs)
    n = len(xs)
    if n == 0:
        return 0.0
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / n)


def slope_pts(pts):
    n = len(pts)
    if n < 2:
        return (0.0, pts[0][1] if pts else 0.0)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    den = sum((p[0] - mx) ** 2 for p in pts)
    if den != 0:
        slope = sum((p[0] - mx) * (p[1] - my) for p in pts) / den
    else:
        slope = 0.0
    intercept = my - slope * mx
    return (slope, intercept)


def fit_stats(pts):
    n = len(pts)
    slope, intercept = slope_pts(pts)
    if n < 3:
        return (slope, intercept, 0.0, 0.5, 0.5)
    mx = sum(p[0] for p in pts) / n
    my = sum(p[1] for p in pts) / n
    ss_res = sum((p[1] - (intercept + slope * p[0])) ** 2 for p in pts)
    ss_tot = sum((p[1] - my) ** 2 for p in pts)
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    resid = math.sqrt(ss_res / max(1, n - 2))
    sxx = sum((p[0] - mx) ** 2 for p in pts)
    se = resid / math.sqrt(sxx) if sxx > 0 else 0.5
    return (slope, intercept, r2, resid, se)


def platform(games):
    est = [g for g in games if g["visits"] >= 25000]
    if not est:
        return (0.0, 0.0)
    slopes = []
    for g in est:
        d = g["d"]
        if d and all(v > 0 for v in d):
            s, _ = slope_pts([(i, math.log(v)) for i, v in enumerate(d)])
            slopes.append(s)
    plat_med = median(slopes) if slopes else 0.0
    ndays = min(len(g["d"]) for g in est)
    tot = []
    for day in range(ndays):
        tot.append(sum(g["d"][day] for g in est))
    plat_slope, _ = slope_pts([(i, math.log(max(1.0, t))) for i, t in enumerate(tot)])
    return (plat_slope, plat_med)


def proj_future(level, slope, plat, grow_days):
    cur = level
    fut = 0.0
    for t in range(30):
        g = slope if t < grow_days else 0.0
        cur *= math.exp(g + plat)
        fut += cur
    return fut


def _num(x, default=0.0):
    if isinstance(x, bool):
        return default
    if isinstance(x, (int, float)):
        v = float(x)
        if math.isnan(v) or math.isinf(v):
            return default
        return v
    return default


def parse_games(raw_games):
    parsed = []
    if not isinstance(raw_games, list):
        return parsed
    for g in raw_games:
        if not isinstance(g, dict):
            continue
        gid = g.get("id")
        if not isinstance(gid, str) or not gid:
            continue
        visits = max(0.0, _num(g.get("visits"), 0.0))
        fav = max(0.0, _num(g.get("favorites"), 0.0))
        sess = max(0.0, _num(g.get("avg_session_min"), 0.0))
        age = max(1.0, _num(g.get("days_since_release"), 1.0))
        raw_d = g.get("daily_visits")
        d = []
        if isinstance(raw_d, list):
            for v in raw_d:
                d.append(max(0.0, _num(v, 0.0)))
        parsed.append(
            {"id": gid, "visits": visits, "fav": fav, "sess": sess, "age": age, "d": d}
        )
    return parsed


def _exp(x):
    return math.exp(clip(x, -60.0, 60.0))


def game_features(g, plat_slope, plat_med):
    d = g["d"]
    n = len(d)
    visits = g["visits"]
    fav = g["fav"]
    sess = g["sess"]
    age = g["age"]
    need = 100000.0 - visits
    fav_shrunk = (fav + 2.0) / (visits + 60.0)

    pts = [(i, math.log(v)) for i, v in enumerate(d) if v > 0]
    slope_full, inter, r2, _resid_full, _se_full = fit_stats(pts)
    lvl_reg = _exp(inter + slope_full * (n - 1)) if pts else 0.0

    pts12 = [(i, math.log(v)) for i, v in enumerate(d) if v > 0 and i < n - 2]
    slope12_raw, inter12, r2_12, resid12, se12 = fit_stats(pts12)
    npos12 = len(pts12)
    slope12_c = clip(slope12_raw, -0.12, 0.28)
    slope12 = slope12_c * (npos12 / (npos12 + 2)) if npos12 >= 2 else 0.0
    lvl12 = _exp(inter12 + slope12_c * (n - 1)) if pts12 else lvl_reg

    sm = []
    for i in range(n):
        vals = [d[j] for j in (i - 1, i, i + 1) if 0 <= j < n and d[j] > 0]
        sm.append(mean(vals) if vals else 0.0)
    pts_sm = [(i, math.log(v)) for i, v in enumerate(sm) if v > 0]
    slope_sm_raw, inter_sm, _r2_sm, _res_sm, _se_sm = fit_stats(pts_sm)
    slope_sm = clip(slope_sm_raw, -0.12, 0.28)
    lvl_sm = _exp(inter_sm + slope_sm * (n - 1)) if pts_sm else lvl_reg

    slope_r7 = clip(
        fit_stats([(i, math.log(v)) for i, v in enumerate(d) if v > 0 and i >= n - 7])[0],
        -0.15,
        0.30,
    )
    slope_f7_raw = fit_stats(
        [(i, math.log(v)) for i, v in enumerate(d) if v > 0 and i < 7]
    )[0]

    last3 = d[-3:]
    level3 = mean(last3)
    prior_vals = [v for v in d[:-2] if v > 0]
    med_prior = median(prior_vals) if prior_vals else 0.0
    if med_prior:
        spike = max(d[-2:]) / max(1.0, med_prior)
        cap = 3.0 * med_prior
    else:
        spike = 0.0
        cap = float("inf")
    level_sust = mean([min(v, cap) for v in last3])

    lvl_use = max(1.0, min(lvl_sm, max(level_sust, lvl12 * 1.5)))
    shrink = 1.0 / (1.0 + (se12 / 0.05) ** 2) if npos12 >= 3 else 0.25
    slope_shrunk = clip(slope12 * shrink + slope_sm * (1.0 - shrink) * 0.5, -0.12, 0.28)
    sl_use = slope_shrunk

    margins = {}
    for gd in (7, 14, 21, 30):
        margins[gd] = math.log(
            (proj_future(lvl_use, sl_use, plat_med, gd) + 30.0) / (need + 30.0)
        )

    lo, hi = -0.05, 0.6
    for _ in range(40):
        mid = (lo + hi) / 2.0
        if proj_future(lvl_use, mid, plat_med, 30) < need:
            lo = mid
        else:
            hi = mid
    req_slope = (lo + hi) / 2.0

    diffs = [
        math.log(d[i] / d[i - 1])
        for i in range(1, n)
        if d[i] > 0 and d[i - 1] > 0
    ]
    vol = pstdev(diffs) if len(diffs) > 2 else 0.0
    up_share = mean([1.0 if x > 0 else 0.0 for x in diffs]) if diffs else 0.0

    nz_idx = [i for i, v in enumerate(d) if v > 0]
    nz_vals = [d[i] for i in nz_idx]
    npos = len(nz_vals)
    if npos >= 2:
        launch_growth = clip(
            math.log((nz_vals[-1] + 1.0) / (nz_vals[0] + 1.0))
            / max(1, nz_idx[-1] - nz_idx[0]),
            -0.3,
            0.3,
        )
    else:
        launch_growth = 0.0
    launch_first = math.log(nz_vals[0] + 1.0) if nz_vals else 0.0
    launch_mean = math.log(mean(nz_vals) + 1.0) if nz_vals else 0.0
    if npos >= 3:
        fade = math.log((mean(nz_vals[:3]) + 1.0) / (mean(nz_vals[-3:]) + 1.0))
    else:
        fade = 0.0

    early_vals = [v for v in d[:7] if v > 0]
    early = mean(early_vals) if early_vals else 0.0
    late_vals = [v for v in d[7:] if v > 0]
    late = mean(late_vals) if (n > 7 and late_vals) else level3
    growth_ratio = math.log((late + 1.0) / (early + 1.0)) if early > 0 else 0.0

    quality = math.log(fav_shrunk) * 0.9 + math.log(sess + 0.5) * 0.8
    is_new = 1 if age <= 4 else 0
    is_flat = 1 if (abs(slope_shrunk) < 0.03 and npos >= 8) else 0

    log_lvl_use = math.log(lvl_use + 1.0)
    if npos12 >= 3:
        slope_t = clip(slope12_raw / max(se12, 0.005), -8.0, 8.0)
    else:
        slope_t = 0.0

    return {
        "log_level3": math.log(level3 + 1.0),
        "log_level_sust": math.log(level_sust + 1.0),
        "log_lvl_use": log_lvl_use,
        "slope_full": clip(slope_full, -0.15, 0.30),
        "slope12": slope12,
        "slope_sm": slope_sm,
        "slope_shrunk": slope_shrunk,
        "npos12": npos12,
        "r2": r2,
        "r2_12": r2_12,
        "resid12": resid12,
        "slope_t": slope_t,
        "slope_r7": slope_r7,
        "accel": slope_r7 - clip(slope_f7_raw, -0.15, 0.30),
        "growth_ratio": growth_ratio,
        "spike_log": math.log1p(spike),
        "fav_shrunk": fav_shrunk,
        "log_fav_shrunk": math.log(fav_shrunk),
        "sess": sess,
        "log_sess": math.log(sess + 0.5),
        "quality": quality,
        "age": age,
        "log_age": math.log(age),
        "age_gt45": 1 if age > 45 else 0,
        "log_visits": math.log(visits + 1.0),
        "visits_frac": visits / 25000.0,
        "log_need": math.log(need),
        "npos": npos,
        "vol": vol,
        "up_share": up_share,
        "plat_slope": plat_slope,
        "plat_med": plat_med,
        "margin7": margins[7],
        "margin14": margins[14],
        "margin21": margins[21],
        "margin30": margins[30],
        "req_slope": req_slope,
        "slope_minus_req": sl_use - req_slope,
        "launch_growth": launch_growth,
        "launch_first": launch_first,
        "launch_mean": launch_mean,
        "fade": fade,
        "is_new": is_new,
        "is_flat": is_flat,
        "flat_x_quality": is_flat * quality,
        "flat_x_level": is_flat * log_lvl_use,
        "flat_x_visitsfrac": is_flat * visits / 25000.0,
        "quality_x_slope": quality * slope_shrunk,
        "quality_x_margin14": quality * margins[14],
        "slope_x_level": slope_shrunk * log_lvl_use,
        "r2_x_slope": r2_12 * slope12,
        "plat_x_slope": plat_med * slope_shrunk * 10.0,
        "new_x_quality": is_new * quality,
        "new_x_level": is_new * log_lvl_use,
        "new_x_plat": is_new * plat_med * 10.0,
    }


def sigmoid(z):
    return 1.0 / (1.0 + math.exp(-clip(z, -30.0, 30.0)))


def load_params():
    here = os.path.dirname(os.path.abspath(__file__))
    bases = [here]
    bot_dir = os.environ.get("MAKEFUN_BOT_DIR")
    if bot_dir:
        bases.append(bot_dir)
    bases.append(os.getcwd())
    for base in bases:
        path = os.path.join(base, "params.json")
        try:
            with open(path, "r", encoding="utf-8-sig") as fh:
                return json.load(fh)
        except Exception:
            continue
    return None


def predict_p(x, params):
    total = params["gbm_init"]
    lr = params["gbm_lr"]
    for nodes in params["trees"]:
        i = 0
        steps = 0
        while nodes[i][0] >= 0 and steps < 200:
            feat, thr, left, right, _val = nodes[i]
            i = left if x[feat] <= thr else right
            steps += 1
        total += lr * nodes[i][4]
    pg = sigmoid(total)
    mu = params["ridge_mu"]
    sd = params["ridge_sd"]
    w = params["ridge_w"]
    pred = params["ridge_ymean"]
    for i in range(len(x)):
        if sd[i] != 0:
            pred += ((x[i] - mu[i]) / sd[i]) * w[i]
    pr = sigmoid(1.7 * pred / params["ridge_sigma"])
    return min(0.999, max(0.001, 0.5 * pg + 0.5 * pr))


def choose_L(top, all_scored):
    weights = [1.0 / math.log2(i + 2) for i in range(10)]
    wsum = [0.0]
    for k in range(10):
        wsum.append(wsum[-1] + weights[k])
    top_ps = [p for _gid, p in top]
    other_ps = [p for _gid, p in all_scored[len(top):]]
    dist = [1.0] + [0.0] * 12
    for p in other_ps:
        nd = [0.0] * 13
        for k in range(13):
            if dist[k] == 0.0:
                continue
            nd[k] += dist[k] * (1.0 - p)
            nd[min(k + 1, 12)] += dist[k] * p
        dist = nd
    p_t0 = 1.0
    for _gid, p in all_scored:
        p_t0 *= 1.0 - p
    bars = (0.2, 0.4, 0.6)
    best_L = 0
    best_value = 5.0 * p_t0
    for L in range(1, len(top) + 1):
        sub = top_ps[:L]
        passed = [0.0, 0.0, 0.0]
        for mask in range(1 << L):
            prob = 1.0
            gain = 0.0
            hits = 0
            for i in range(L):
                if (mask >> i) & 1:
                    prob *= sub[i]
                    gain += weights[i]
                    hits += 1
                else:
                    prob *= 1.0 - sub[i]
            if prob < 1e-12:
                continue
            for t_other, pt in enumerate(dist):
                if pt < 1e-9:
                    continue
                total_hits = hits + t_other
                if total_hits == 0:
                    score = 0.0
                else:
                    score = gain / wsum[max(L, min(total_hits, 10))]
                wgt = prob * pt
                for bi, bar in enumerate(bars):
                    if score >= bar:
                        passed[bi] += wgt
        value = 2.0 * (passed[0] + passed[1] + passed[2])
        if value > best_value:
            best_value = value
            best_L = L
    return best_L


def solve_snapshot(raw_games, params):
    if params is None:
        return []
    games = parse_games(raw_games)
    plat_slope, plat_med = platform(games)
    feature_names = params["feature_names"]
    scored = []
    seen = set()
    for g in games:
        if g["visits"] >= 25000:
            continue
        if g["id"] in seen:
            continue
        seen.add(g["id"])
        feats = game_features(g, plat_slope, plat_med)
        x = [float(feats[name]) for name in feature_names]
        scored.append((g["id"], predict_p(x, params)))
    scored.sort(key=lambda item: (-item[1], item[0]))
    top = scored[:10]
    length = choose_L(top, scored)
    return [gid for gid, _p in top[:length]]


def main():
    if len(sys.argv) > 1:
        in_dir = sys.argv[1]
    else:
        in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    if len(sys.argv) > 2:
        out_dir = sys.argv[2]
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    params = load_params()
    try:
        names = sorted(os.listdir(in_dir))
    except Exception:
        return
    for name in names:
        if not name.endswith(".in"):
            continue
        in_path = os.path.join(in_dir, name)
        if not os.path.isfile(in_path):
            continue
        picks = []
        try:
            with open(in_path, "r", encoding="utf-8-sig") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                raw_games = data.get("games", [])
            elif isinstance(data, list):
                raw_games = data
            else:
                raw_games = []
            picks = solve_snapshot(raw_games, params)
        except Exception:
            picks = []
        out_path = os.path.join(out_dir, name[:-3] + ".out")
        with open(out_path, "w", encoding="utf-8") as fh:
            fh.write(json.dumps({"ranked": picks}) + "\n")
        os.chmod(out_path, 0o644)


if __name__ == "__main__":
    main()
