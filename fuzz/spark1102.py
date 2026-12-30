#!/usr/bin/env python3
"""Step 1102 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1092 (daemon/keep-alive, lazy SciPy, source-to-
source translation, ccache, parse cache, FFT batching, pushdown, COW
snapshot, ddmin, min-max decimation, dictionary categorical, object pool,
register slots, WAL, bloom filter, inverted help index, hash-consing,
bitmap index, bit-packing, Myers Levenshtein, sweep line, HyperLogLog,
Aho-Corasick, rope, sorting network, radix sort, perfect hashing, cache
blocking, sparse-table RMQ, insort online median, bitset subset-sum,
bidirectional Dijkstra, Fenwick, Halton QMC, beam scheduling, RCM,
suffix array, Chao1 richness, sigma-clip stacking, ALS collaborative
filtering, MCTS job-shop, KMV sketch, kriging, Hopfield). Collision 1 is
the diagnostic candidate explicitly nominated by spark 1092 (hypervector
lookup WITHOUT Hopfield dynamics), registered fresh here. None of the
seven mechanisms exists in mr.py under its name (grep 2026-12-30: cusum,
pagerank, bandit, hypervector, trigram, hyperband all 0; kalman,
differential, spectral, annealing, genetic DO exist in core and were
dropped as candidates). No repo code is imported; plain Python + NumPy
(+ stdlib difflib as the incumbent mr.py itself uses).

Pre-registered verdict rules (written before any measurement):
  1. Hyperdimensional trigram lookup (neuroscience-inspired HDC, no
     dynamics) x did-you-mean over a 2500-name synthetic catalog
     (morpheme-composed names, declared synthetic): dim 1024, name =
     normalized sum of random +-1 trigram hypervectors, nearest by
     cosine. 300 typos, half 1 edit, half 2 edits (delete/swap/replace/
     insert). Incumbent: difflib SequenceMatcher ratio nearest (what
     mr.py uses), no build cost charged to difflib (declared favour).
     HDC build+query time charged in full. Survive iff accuracy@1(HDC)
     >= 0.95x accuracy@1(difflib) AND time(HDC) <= time(difflib)/5.
  2. CUSUM chart (statistical quality control) x benchmark regression
     detection: standardized timing series, in-control N(0,1), mean
     shift +0.75 sigma at t=200, horizon 400, 4000 reps. Incumbent:
     one-sided Shewhart 3-sigma. CUSUM k=0.375 (=delta/2), h=6
     (standard-table ARL0 comparable to Shewhart; parameters declared
     from tables, not tuned on this sim). Survive iff median detection
     delay (reps with no pre-shift false alarm) <= 0.70x Shewhart AND
     pre-shift false-alarm rate <= Shewhart + 0.05.
  3. Reverse PageRank (web search) x task criticality in a project
     precedence network: 30 DAGs, n=60 tasks, edge i<j w.p.
     0.08*exp(-(j-i)/15), mean durations lognormal, simulated durations
     lognormal CV=0.5. Ground truth: Monte Carlo criticality index
     (4000 sims/network, P(task on a critical path)). Predictor:
     PageRank (damping 0.85) on the REVERSED precedence graph.
     Incumbents: negative total float from deterministic CPM on mean
     durations, and out-degree. Metric: mean Spearman rho vs CI over
     the 30 networks. Survive iff rho(revPR) >= rho(-slack) + 0.05 AND
     rho(revPR) >= 0.50. Diagnostic only: forward PageRank rho.
  4. Sliding-window UCB bandit (online advertising) x fuzz seed-family
     selection under drift: K=12 families, Bernoulli rewards, means
     redrawn every 2500 steps (base U[0.05,0.45], one arm boosted
     +0.30), horizon 15000, 200 reps. SW-UCB window 1000. Incumbent:
     epsilon-greedy eps=0.1 with exponentially weighted means
     alpha=0.005, Q0=0.3. Metric: mean cumulative regret vs the
     current best arm. Survive iff regret(SW-UCB) <= 0.85x
     regret(eps-greedy).
  5. Particle filter (robot localization) x remaining-useful-life of a
     degrading asset: x_t = x_{t-1} + drift + N(0,0.8), drift per unit
     U[0.8,1.6], observations y = x + N(0,3) for t=1..40, failure at
     x>=100, 300 units. PF: 2000 particles over (x, drift), prior =
     true drift distribution (declared favour: model family and prior
     known), resample at ESS<P/2, drift jitter 0.01 after resampling,
     RUL estimate = median particle (100-x)/drift. Incumbent: OLS
     line on observations extrapolated to the threshold. Survive iff
     RMSE_RUL(PF) <= 0.80x RMSE_RUL(regression).
  6. Consistent hashing (distributed systems) x fuzz shard assignment
     under worker churn: 200000 keys, 8 workers -> 9th added.
     Incumbent: key_id mod n. CH: 150 virtual nodes per worker.
     Survive iff remapped fraction(CH) <= 0.20x remapped fraction
     (modulo) AND max/mean worker load after addition <= 1.25.
     Diagnostic only: worker removal 9->8 remap fraction.
  7. Successive halving (ML hyperparameter tuning) x allocating a fixed
     run budget across candidate configurations: 64 configs, true
     quality mu~N(0,1) redrawn per rep, score at resource r is
     mu + N(0, 2/sqrt(r)) fresh each round (declared simplification),
     budget 512 units, 4000 reps. Incumbent: equal allocation r=8 to
     every config, pick best observed. SHA: rounds r=2,4,8,16 keeping
     64->32->16->8 configs (same total budget), pick best final.
     Metric: mean regret mu_best - mu_picked. Survive iff
     regret(SHA) <= 0.70x regret(equal).

Usage: spark1102.py [seed_base]   (default 1102)
"""
import difflib
import sys
import time
import zlib

import numpy as np

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 1102


def report(name, metrics, survive):
    print(f"[{name}] " + " ".join(f"{k}={v}" for k, v in metrics.items())
          + f" -> {'SURVIVE' if survive else 'DEAD'}")


# ---------------------------------------------------------------- 1. HDC
def sim_hdc():
    rng = np.random.default_rng(SEED + 1)
    pre = ["get", "set", "is", "calc", "make", "find", "sort", "read",
            "write", "plot", "fit", "solve", "check", "build", "parse",
            "merge", "split", "count", "sum", "max", "min", "mean",
            "load", "save", "draw", "test", "run", "eval", "conv", "fft"]
    mid = ["data", "file", "matrix", "vector", "table", "image", "signal",
           "model", "graph", "tree", "list", "array", "cell", "struct",
           "text", "date", "time", "path", "node", "edge", "grid", "mesh",
           "wave", "freq", "phase", "power", "energy", "cost", "price",
           "stock", "queue", "server", "worker", "task", "job", "route"]
    suf = ["", "s", "er", "ing", "ed", "ly", "2d", "3d", "all", "one",
           "idx", "val", "num", "str", "mat", "vec", "fun", "opt", "cfg",
           "info", "size", "type", "mode", "list", "map", "set"]
    names = set()
    while len(names) < 2500:
        n = (rng.choice(pre) + rng.choice(mid) + rng.choice(suf)
             if rng.random() < 0.7 else rng.choice(mid) + rng.choice(suf))
        if len(n) >= 4:
            names.add(str(n))
    names = sorted(names)
    letters = "abcdefghijklmnopqrstuvwxyz0123456789"
    queries, truth = [], []
    for _ in range(300):
        i = int(rng.integers(len(names)))
        w = list(names[i])
        for _ in range(1 if rng.random() < 0.5 else 2):
            op = int(rng.integers(4))
            pos = int(rng.integers(len(w)))
            if op == 0 and len(w) > 3:
                del w[pos]
            elif op == 1 and pos + 1 < len(w):
                w[pos], w[pos + 1] = w[pos + 1], w[pos]
            elif op == 2:
                w[pos] = letters[int(rng.integers(len(letters)))]
            else:
                w.insert(pos, letters[int(rng.integers(len(letters)))])
        queries.append("".join(w))
        truth.append(i)
    truth = np.array(truth)

    dim = 1024
    cache = {}

    def encode(word):
        s = "^^" + word + "$$"
        v = np.zeros(dim)
        for j in range(len(s) - 2):
            tri = s[j:j + 3]
            hv = cache.get(tri)
            if hv is None:
                r = np.random.default_rng(zlib.crc32(tri.encode()))
                hv = r.choice([-1.0, 1.0], size=dim)
                cache[tri] = hv
            v += hv
        n = np.linalg.norm(v)
        return v / n if n > 0 else v

    t0 = time.perf_counter()
    cat = np.array([encode(n) for n in names])
    q = np.array([encode(w) for w in queries])
    pred_hdc = np.argmax(q @ cat.T, axis=1)
    t_hdc = time.perf_counter() - t0
    acc_hdc = float(np.mean(pred_hdc == truth))

    t0 = time.perf_counter()
    pred_dif = []
    for w in queries:
        best_i, best_r = -1, -1.0
        for i, n in enumerate(names):
            r = difflib.SequenceMatcher(None, w, n).ratio()
            if r > best_r:
                best_i, best_r = i, r
        pred_dif.append(best_i)
    t_dif = time.perf_counter() - t0
    acc_dif = float(np.mean(np.array(pred_dif) == truth))

    survive = acc_hdc >= 0.95 * acc_dif and t_hdc <= t_dif / 5
    report("1 HDC did-you-mean",
           dict(acc_hdc=f"{acc_hdc:.3f}", acc_difflib=f"{acc_dif:.3f}",
                acc_ratio=f"{acc_hdc / acc_dif:.3f}",
                t_hdc_s=f"{t_hdc:.2f}", t_difflib_s=f"{t_dif:.2f}",
                speedup=f"{t_dif / t_hdc:.1f}x"), survive)


# --------------------------------------------------------------- 2. CUSUM
def sim_cusum():
    rng = np.random.default_rng(SEED + 2)
    reps, T, shift_at, delta = 4000, 400, 200, 0.75
    X = rng.standard_normal((reps, T))
    X[:, shift_at:] += delta
    # Shewhart one-sided 3 sigma
    hit = X > 3.0
    alarm_sh = np.where(hit.any(1), np.argmax(hit, axis=1), T)
    # CUSUM k=delta/2, h=6
    k, h = delta / 2, 6.0
    S = np.zeros(reps)
    alarm_cu = np.full(reps, T)
    alive = np.ones(reps, bool)
    for t in range(T):
        S = np.maximum(0.0, S + X[:, t] - k)
        newly = alive & (S > h)
        alarm_cu[newly] = t
        alive &= ~newly

    def stats(alarm):
        fa = float(np.mean(alarm < shift_at))
        ok = (alarm >= shift_at) & (alarm < T)
        delay = float(np.median(alarm[ok] - shift_at)) if ok.any() else float("nan")
        det = float(np.mean(ok))
        return fa, delay, det

    fa_sh, d_sh, det_sh = stats(alarm_sh)
    fa_cu, d_cu, det_cu = stats(alarm_cu)
    survive = d_cu <= 0.70 * d_sh and fa_cu <= fa_sh + 0.05
    report("2 CUSUM regression-detect",
           dict(fa_shewhart=f"{fa_sh:.3f}", fa_cusum=f"{fa_cu:.3f}",
                delay_shewhart=f"{d_sh:.0f}", delay_cusum=f"{d_cu:.0f}",
                delay_ratio=f"{d_cu / d_sh:.3f}",
                detect_shewhart=f"{det_sh:.3f}", detect_cusum=f"{det_cu:.3f}"),
           survive)


# ------------------------------------------------------------ 3. PageRank
def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    return float(np.corrcoef(ra, rb)[0, 1])


def pagerank(adj, damping=0.85):
    n = adj.shape[0]
    out = adj.sum(1)
    M = np.zeros_like(adj)
    nz = out > 0
    M[nz] = adj[nz] / out[nz, None]
    M[~nz] = 1.0 / n
    pr = np.full(n, 1.0 / n)
    for _ in range(200):
        new = (1 - damping) / n + damping * (M.T @ pr)
        if np.max(np.abs(new - pr)) < 1e-12:
            pr = new
            break
        pr = new
    return pr


def sim_pagerank():
    rng = np.random.default_rng(SEED + 3)
    n, nets, sims = 60, 30, 4000
    sig_ln = np.sqrt(np.log(1.25))  # CV = 0.5
    rhos = dict(revpr=[], fwdpr=[], slack=[], outdeg=[])
    for _ in range(nets):
        ii, jj = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
        p = np.where(jj > ii, 0.08 * np.exp(-(jj - ii) / 15.0), 0.0)
        adj = (rng.random((n, n)) < p).astype(float)  # adj[i,j]: i before j
        mean_d = np.exp(rng.normal(0, 0.5, n))
        preds = [np.where(adj[:, j] > 0)[0] for j in range(n)]
        succs = [np.where(adj[i, :] > 0)[0] for i in range(n)]
        # deterministic CPM on mean durations -> total float
        es = np.zeros(n)
        for j in range(n):
            if len(preds[j]):
                es[j] = np.max(es[preds[j]] + mean_d[preds[j]])
        proj = np.max(es + mean_d)
        lf = np.full(n, proj)
        for i in range(n - 1, -1, -1):
            if len(succs[i]):
                lf[i] = np.min(lf[succs[i]] - mean_d[succs[i]])
        slack = (lf - mean_d) - es
        # Monte Carlo criticality index
        D = np.exp(rng.normal(np.log(mean_d) - sig_ln**2 / 2, sig_ln,
                              size=(sims, n)))
        ES = np.zeros((sims, n))
        for j in range(n):
            if len(preds[j]):
                ES[:, j] = np.max(ES[:, preds[j]] + D[:, preds[j]], axis=1)
        T = np.max(ES + D, axis=1)
        LF = np.repeat(T[:, None], n, axis=1)
        for i in range(n - 1, -1, -1):
            if len(succs[i]):
                LF[:, i] = np.min(LF[:, succs[i]] - D[:, succs[i]], axis=1)
        ci = np.mean(np.abs((LF - D) - ES) < 1e-9, axis=0)
        rhos["revpr"].append(spearman(pagerank(adj.T.copy()), ci))
        rhos["fwdpr"].append(spearman(pagerank(adj), ci))
        rhos["slack"].append(spearman(-slack, ci))
        rhos["outdeg"].append(spearman(adj.sum(1), ci))
    m = {k: float(np.mean(v)) for k, v in rhos.items()}
    survive = m["revpr"] >= m["slack"] + 0.05 and m["revpr"] >= 0.50
    report("3 PageRank criticality",
           dict(rho_revpr=f"{m['revpr']:.3f}", rho_fwdpr_diag=f"{m['fwdpr']:.3f}",
                rho_negslack=f"{m['slack']:.3f}", rho_outdeg=f"{m['outdeg']:.3f}"),
           survive)


# -------------------------------------------------------------- 4. Bandit
def sim_bandit():
    rng = np.random.default_rng(SEED + 4)
    K, T, reps, seg = 12, 15000, 200, 2500
    nseg = T // seg
    means = np.zeros((reps, nseg, K))
    for s in range(nseg):
        base = rng.uniform(0.05, 0.45, size=(reps, K))
        best = rng.integers(K, size=reps)
        base[np.arange(reps), best] = np.minimum(
            base[np.arange(reps), best] + 0.30, 0.90)
        means[:, s, :] = base
    best_mean = means.max(axis=2)  # (reps, nseg)
    seg_of = np.arange(T) // seg
    rows = np.arange(reps)

    # --- sliding-window UCB, window 1000
    W = 1000
    cnt = np.zeros((reps, K))
    tot = np.zeros((reps, K))
    hist_arm = np.zeros((reps, T), dtype=np.int64)
    hist_rew = np.zeros((reps, T))
    regret_sw = 0.0
    for t in range(T):
        s = seg_of[t]
        with np.errstate(divide="ignore", invalid="ignore"):
            bonus = np.sqrt(2.0 * np.log(max(min(t, W), 2)) / cnt)
        score = np.where(cnt > 0, tot / np.maximum(cnt, 1) + bonus, np.inf)
        arm = np.argmax(score, axis=1)
        mu = means[rows, s, arm]
        rew = (rng.random(reps) < mu).astype(float)
        regret_sw += float(np.mean(best_mean[:, s] - mu))
        hist_arm[:, t] = arm
        hist_rew[:, t] = rew
        np.add.at(cnt, (rows, arm), 1)
        np.add.at(tot, (rows, arm), rew)
        if t >= W:
            old_arm, old_rew = hist_arm[:, t - W], hist_rew[:, t - W]
            np.add.at(cnt, (rows, old_arm), -1)
            np.add.at(tot, (rows, old_arm), -old_rew)

    # --- epsilon-greedy, exponentially weighted means
    Q = np.full((reps, K), 0.3)
    regret_eg = 0.0
    for t in range(T):
        s = seg_of[t]
        greedy = np.argmax(Q, axis=1)
        explore = rng.random(reps) < 0.1
        arm = np.where(explore, rng.integers(K, size=reps), greedy)
        mu = means[rows, s, arm]
        rew = (rng.random(reps) < mu).astype(float)
        regret_eg += float(np.mean(best_mean[:, s] - mu))
        Q[rows, arm] += 0.005 * (rew - Q[rows, arm])

    survive = regret_sw <= 0.85 * regret_eg
    report("4 SW-UCB fuzz-seed bandit",
           dict(regret_swucb=f"{regret_sw:.1f}", regret_epsgreedy=f"{regret_eg:.1f}",
                ratio=f"{regret_sw / regret_eg:.3f}"), survive)


# ------------------------------------------------------ 5. Particle filter
def sim_particle():
    rng = np.random.default_rng(SEED + 5)
    units, P, t_obs, Dfail = 300, 2000, 40, 100.0
    sig_w, sig_v = 0.8, 3.0
    drift_true = rng.uniform(0.8, 1.6, units)
    x = np.zeros(units)
    Y = np.zeros((units, t_obs))
    for t in range(t_obs):
        x = x + drift_true + rng.normal(0, sig_w, units)
        Y[:, t] = x + rng.normal(0, sig_v, units)
    # true RUL from t_obs
    rul_true = np.zeros(units)
    xc = x.copy()
    alive = xc < Dfail
    steps = np.zeros(units)
    while alive.any() and steps.max() < 500:
        xc = np.where(alive, xc + drift_true + rng.normal(0, sig_w, units), xc)
        steps += alive
        alive = xc < Dfail
    rul_true = steps
    # incumbent: OLS extrapolation
    tt = np.arange(1, t_obs + 1, dtype=float)
    tbar, ybar = tt.mean(), Y.mean(1)
    slope = ((tt - tbar) * (Y - ybar[:, None])).sum(1) / ((tt - tbar) ** 2).sum()
    intercept = ybar - slope * tbar
    rul_reg = np.maximum((Dfail - (intercept + slope * t_obs)) / slope, 0)
    # particle filter per unit
    rul_pf = np.zeros(units)
    for u in range(units):
        xp = np.zeros(P)
        dp = rng.uniform(0.8, 1.6, P)
        for t in range(t_obs):
            xp = xp + dp + rng.normal(0, sig_w, P)
            logw = -0.5 * ((Y[u, t] - xp) / sig_v) ** 2
            w = np.exp(logw - logw.max())
            w /= w.sum()
            ess = 1.0 / np.sum(w ** 2)
            if ess < P / 2:
                idx = rng.choice(P, size=P, p=w)
                xp, dp = xp[idx], dp[idx] + rng.normal(0, 0.01, P)
        rul_pf[u] = np.median(np.maximum((Dfail - xp) / dp, 0))
    rmse_reg = float(np.sqrt(np.mean((rul_reg - rul_true) ** 2)))
    rmse_pf = float(np.sqrt(np.mean((rul_pf - rul_true) ** 2)))
    survive = rmse_pf <= 0.80 * rmse_reg
    report("5 Particle-filter RUL",
           dict(rmse_regression=f"{rmse_reg:.2f}", rmse_pf=f"{rmse_pf:.2f}",
                ratio=f"{rmse_pf / rmse_reg:.3f}",
                mean_true_rul=f"{rul_true.mean():.1f}"), survive)


# ------------------------------------------------- 6. Consistent hashing
def sim_conhash():
    rng = np.random.default_rng(SEED + 6)
    keys, workers, vnodes = 200000, 8, 150
    key_pos = rng.random(keys)
    key_id = rng.integers(0, 2**31, keys)
    remap_mod = float(np.mean(key_id % workers != key_id % (workers + 1)))

    def assign(nw, ring_pos, ring_owner):
        idx = np.searchsorted(ring_pos, key_pos) % len(ring_pos)
        return ring_owner[idx]

    pos8 = rng.random(workers * vnodes)
    own8 = np.repeat(np.arange(workers), vnodes)
    order = np.argsort(pos8)
    ring8_pos, ring8_own = pos8[order], own8[order]
    a8 = assign(workers, ring8_pos, ring8_own)
    pos9 = np.concatenate([pos8, rng.random(vnodes)])
    own9 = np.concatenate([own8, np.full(vnodes, workers)])
    order = np.argsort(pos9)
    ring9_pos, ring9_own = pos9[order], own9[order]
    a9 = assign(workers + 1, ring9_pos, ring9_own)
    remap_ch = float(np.mean(a8 != a9))
    load = np.bincount(a9, minlength=workers + 1)
    max_mean = float(load.max() / load.mean())
    survive = remap_ch <= 0.20 * remap_mod and max_mean <= 1.25
    report("6 Consistent-hashing shards",
           dict(remap_modulo=f"{remap_mod:.3f}", remap_ch=f"{remap_ch:.3f}",
                ratio=f"{remap_ch / remap_mod:.3f}",
                max_mean_load=f"{max_mean:.3f}"), survive)


# -------------------------------------------------- 7. Successive halving
def sim_sha():
    rng = np.random.default_rng(SEED + 7)
    reps, configs, sigma = 4000, 64, 2.0
    mu = rng.normal(0, 1, size=(reps, configs))
    mu_best = mu.max(1)
    # equal allocation r=8
    obs = mu + rng.normal(0, sigma / np.sqrt(8), size=mu.shape)
    pick_eq = np.argmax(obs, axis=1)
    regret_eq = float(np.mean(mu_best - mu[np.arange(reps), pick_eq]))
    # successive halving r=2,4,8,16 keeping 32,16,8 then pick
    alive_idx = np.tile(np.arange(configs), (reps, 1))
    for r, keep in [(2, 32), (4, 16), (8, 8)]:
        mu_alive = np.take_along_axis(mu, alive_idx, axis=1)
        obs = mu_alive + rng.normal(0, sigma / np.sqrt(r), size=mu_alive.shape)
        top = np.argsort(-obs, axis=1)[:, :keep]
        alive_idx = np.take_along_axis(alive_idx, top, axis=1)
    mu_alive = np.take_along_axis(mu, alive_idx, axis=1)
    obs = mu_alive + rng.normal(0, sigma / np.sqrt(16), size=mu_alive.shape)
    pick_sha = alive_idx[np.arange(reps), np.argmax(obs, axis=1)]
    regret_sha = float(np.mean(mu_best - mu[np.arange(reps), pick_sha]))
    survive = regret_sha <= 0.70 * regret_eq
    report("7 Successive-halving budget",
           dict(regret_equal=f"{regret_eq:.3f}", regret_sha=f"{regret_sha:.3f}",
                ratio=f"{regret_sha / regret_eq:.3f}"), survive)


if __name__ == "__main__":
    print(f"spark1102 seed_base={SEED}")
    sim_hdc()
    sim_cusum()
    sim_pagerank()
    sim_bandit()
    sim_particle()
    sim_conhash()
    sim_sha()
