#!/usr/bin/env python3
"""Step 1113 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1102 (daemon/keep-alive, lazy SciPy, source-to-
source translation, ccache, parse cache, FFT batching, pushdown, COW
snapshot, ddmin, min-max decimation, dictionary categorical, object pool,
register slots, WAL, bloom filter, inverted help index, hash-consing,
bitmap index, bit-packing, Myers Levenshtein, sweep line, HyperLogLog,
Aho-Corasick, rope, sorting network, radix sort, perfect hashing, cache
blocking, sparse-table RMQ, insort online median, bitset subset-sum,
bidirectional Dijkstra, Fenwick, Halton QMC, beam scheduling, RCM,
suffix array, Chao1 richness, sigma-clip stacking, ALS collaborative
filtering, MCTS job-shop, KMV sketch, kriging, Hopfield, hypervector
trigram lookup, CUSUM, reverse PageRank, sliding-window UCB, particle
filter RUL, consistent hashing, successive halving). None of the seven
mechanisms exists in mr.py under its name (word-boundary grep 2026-12-30:
symspell, sprt, croston, multigrid, heft, isolation_forest,
circuit_breaker all 0). No repo code is imported; plain Python + NumPy
(+ stdlib difflib as the incumbent mr.py itself uses, scipy only for
rankdata). Three seeds are planned up front (1113, 31337, 271828); a
collision survives iff its criterion below holds in at least two of the
three seeds. Thresholds are not moved after seeing numbers.

Pre-registered verdict rules (written before any measurement):
  1. Symmetric-delete index (SymSpell-style spell correction) x
     did-you-mean over a 2500-name synthetic catalog (same morpheme
     recipe and typo recipe as spark 1102, declared synthetic, fresh
     seed): index every delete variant up to 2 deletions of every name;
     query collects candidates sharing a delete variant (query deletes
     up to 2) and ranks candidates only by difflib ratio. Incumbent:
     difflib ratio over the whole catalog, no build cost charged to
     difflib (declared favour); index build + query charged in full to
     SymSpell. 300 typos, half 1 edit, half 2 edits. Survive iff
     accuracy@1(sym) >= 0.98x accuracy@1(difflib) AND
     time(sym) <= time(difflib)/5.
  2. Wald SPRT (sequential analysis) x deciding whether a new lane is
     faster from paired win/loss trials: Bernoulli p0=0.50 vs p1=0.60,
     alpha=beta=0.05, boundaries +-log(19), 12000 reps per hypothesis.
     Incumbent: fixed-sample size from the standard normal-approx
     formula n=((z.95*sqrt(p0(1-p0))+z.95*sqrt(p1(1-p1)))/(p1-p0))^2.
     Survive iff ASN under both p0 and p1 <= 0.70x n_fixed AND both
     error rates <= 0.075. Diagnostic only: ASN at p=0.55.
  3. Croston/SBA intermittent-demand forecasting (inventory theory) x
     spare-parts order-up-to level: occurrence q=0.20/period, size
     1+Poisson(4), history 200 periods, 20000 series, smoothing
     alpha=0.10 for every method (standard textbook value, not tuned).
     SBA rate = (1-alpha/2)*size_hat/interval_hat. Incumbent: simple
     exponential smoothing on the demand series, same alpha. Order-up-to
     S=ceil(rate*L + 1.2816*sqrt(rate*L)), L=5, Poisson lead-time
     approximation declared; cost per cycle = 1*(S-D)+ + 9*(D-S)+ on
     fresh lead-time demand D. Survive iff mean cost(SBA) <=
     0.98x mean cost(SES). Diagnostics only: plain Croston, SES
     alpha=0.02, rate RMSE vs true mean 1.0, service level.
  4. Geometric multigrid V-cycle (PDE numerics) x solving the Poisson
     system behind heat/potential simulation: 127x127 interior grid,
     h=1/128, white-noise RHS (broad spectrum, declared so CG gets no
     smooth-RHS shortcut), Dirichlet zero, relative residual <= 1e-10.
     V(2,2) red-black Gauss-Seidel, full-weighting restriction, bilinear
     prolongation, rediscretized coarse operators, direct coarse solve
     at 7x7. Incumbent: unpreconditioned conjugate gradient, same
     stencil, same tolerance. Timing: 10 fresh solves each, arm order
     alternated per repeat. Work units: fine-grid-equivalent stencil
     sweeps (smoothing+residual per level scaled by (n/127)^2, plus the
     outer residual check). Survive iff V-cycles <= 20 AND work units
     <= 0.35x CG iterations AND mean time(mg) <= 0.70x mean time(cg).
  5. HEFT upward-rank list scheduling (workflow scheduling) x parallel
     fuzz/benchmark DAG on heterogeneous workers: 100-task DAGs,
     edge i<j w.p. 0.08*exp(-(j-i)/20), 4 workers speeds
     0.7/1.0/1.3/1.8 shuffled per DAG, task cost base lognormal(0,0.5)
     /speed * lognormal(0,0.2) affinity noise, communication cost
     lognormal(0,0.5) per edge (CCR~1) paid only across workers,
     200 DAGs. Both arms use earliest-finish-time worker assignment,
     append-only (no insertion scheduling, declared simplification);
     only the priority order differs. Incumbent: topological (index)
     order. Survive iff mean makespan(HEFT)/mean makespan(greedy)
     <= 0.93. Diagnostic only: round-robin assignment.
  6. Isolation forest (ML anomaly detection) x flagging anomalous
     benchmark/quality runs: train 2000 normal points, d=8, AR(1)
     rho=0.5 correlation; test 1800 normal + 200 anomalies (half: shift
     +-2.2 in a random 2 coordinates; half: random 3 coordinates
     scaled x2.5). Forest: 100 trees, subsample 256, depth cap 8,
     standard path-length score. Incumbent: max |z| univariate score
     from train mean/std. Metric: AUC. Survive iff AUC(iso) >=
     AUC(zmax) + 0.05. Diagnostic only: Mahalanobis AUC, build+score
     time.
  7. Circuit breaker (distributed-systems resilience) x calls to a
     flaky oracle/provider: arrivals Poisson 2/s over 3600 s, provider
     up Exp(mean 300 s) / down Exp(mean 20 s) alternating, attempt
     latency 0.2 s, attempt fails if provider down at attempt start or
     with prob 0.01 while up (same arrival trace, outage trace and
     per-(request,attempt) failure uniforms for both arms). Both arms
     retry up to 3 times with backoff 1/2/4 s. Breaker: opens after 5
     consecutive failed attempts, cooldown 5 s, single half-open probe,
     fail-fast (0.001 s, request ends, no further retry) while open;
     straggler completions while open do not move the state (declared).
     Incumbent: naive always-attempt with the same retries. Survive iff
     failed attempts(breaker) <= 0.50x failed attempts(naive) AND
     success rate(breaker) >= success rate(naive) - 0.02.

Usage: spark1113.py [seed_base]   (default 1113)
"""
import os as _os
import sys as _sys

_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.abspath(__file__))))

import difflib
import heapq
import math
import time

import numpy as np
from scipy.stats import rankdata

SEED = int(_sys.argv[1]) if len(_sys.argv) > 1 else 1113


def report(name, metrics, survive):
    print(f"[{name}] " + " ".join(f"{k}={v}" for k, v in metrics.items())
          + f" -> {'SURVIVE' if survive else 'DEAD'}", flush=True)


# ------------------------------------------------------- 1. SymSpell index
def deletes_upto(word, depth=2):
    result = {word}
    frontier = {word}
    for _ in range(depth):
        new = set()
        for w in frontier:
            for i in range(len(w)):
                new.add(w[:i] + w[i + 1:])
        result |= new
        frontier = new
    return result


def sim_symspell():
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

    t0 = time.perf_counter()
    index = {}
    postings = 0
    for i, n in enumerate(names):
        for v in deletes_upto(n, 2):
            index.setdefault(v, []).append(i)
            postings += 1
    pred_sym, cand_counts = [], []
    for q in queries:
        cand = set()
        for v in deletes_upto(q, 2):
            hit = index.get(v)
            if hit:
                cand.update(hit)
        cand_counts.append(len(cand))
        best_i, best_key = -1, None
        for i in cand:
            r = difflib.SequenceMatcher(None, q, names[i]).ratio()
            key = (-r, abs(len(names[i]) - len(q)), names[i])
            if best_key is None or key < best_key:
                best_key, best_i = key, i
        pred_sym.append(best_i)
    t_sym = time.perf_counter() - t0
    acc_sym = float(np.mean(np.array(pred_sym) == truth))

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

    survive = acc_sym >= 0.98 * acc_dif and t_sym <= t_dif / 5
    report("1 SymSpell did-you-mean",
           dict(acc_sym=f"{acc_sym:.3f}", acc_difflib=f"{acc_dif:.3f}",
                acc_ratio=f"{acc_sym / acc_dif:.3f}",
                t_sym_s=f"{t_sym:.2f}", t_difflib_s=f"{t_dif:.2f}",
                speedup=f"{t_dif / t_sym:.1f}x",
                index_keys=len(index), postings=postings,
                mean_cand=f"{np.mean(cand_counts):.1f}"), survive)


# ------------------------------------------------------------------ 2. SPRT
def sim_sprt():
    rng = np.random.default_rng(SEED + 2)
    p0, p1 = 0.50, 0.60
    bound = math.log(19.0)          # alpha = beta = 0.05
    inc_s = math.log(p1 / p0)
    inc_f = math.log((1 - p1) / (1 - p0))
    z = 1.644854
    n_fixed = math.ceil(((z * math.sqrt(p0 * (1 - p0))
                          + z * math.sqrt(p1 * (1 - p1))) / (p1 - p0)) ** 2)

    def run(p, reps, max_n=3000, chunk=2000):
        stop_sum, decide1, undecided = 0, 0, 0
        for start in range(0, reps, chunk):
            m = min(chunk, reps - start)
            x = rng.random((m, max_n)) < p
            cum = np.cumsum(np.where(x, inc_s, inc_f), axis=1)
            hit = (cum >= bound) | (cum <= -bound)
            has = hit.any(1)
            idx = np.argmax(hit, axis=1)
            idx[~has] = max_n - 1
            final = cum[np.arange(m), idx]
            decide1 += int(np.sum(final >= bound))
            stop_sum += int(np.sum(idx + 1))
            undecided += int(np.sum(~has))
        return stop_sum / reps, decide1 / reps, undecided

    asn0, dec1_0, und0 = run(p0, 12000)
    asn1, dec1_1, und1 = run(p1, 12000)
    asn55, _, _ = run(0.55, 6000)
    err0, err1 = dec1_0, 1.0 - dec1_1
    survive = (asn0 <= 0.70 * n_fixed and asn1 <= 0.70 * n_fixed
               and err0 <= 0.075 and err1 <= 0.075)
    report("2 SPRT lane-decision",
           dict(n_fixed=n_fixed, asn_p0=f"{asn0:.1f}", asn_p1=f"{asn1:.1f}",
                asn_ratio_p0=f"{asn0 / n_fixed:.3f}",
                asn_ratio_p1=f"{asn1 / n_fixed:.3f}",
                err0=f"{err0:.4f}", err1=f"{err1:.4f}",
                asn_p55_diag=f"{asn55:.1f}",
                undecided=f"{und0}+{und1}"), survive)


# ------------------------------------------------------------ 3. Croston/SBA
def sim_croston():
    rng = np.random.default_rng(SEED + 3)
    n_series, T, L, q, alpha = 20000, 200, 5, 0.20, 0.10
    occ = rng.random((n_series, T)) < q
    sizes = 1 + rng.poisson(4, (n_series, T))
    demand = np.where(occ, sizes, 0).astype(float)

    level = demand[:, 0].copy()                 # SES alpha=0.10
    level02 = demand[:, 0].copy()               # diagnostic SES alpha=0.02
    for t in range(1, T):
        level += alpha * (demand[:, t] - level)
        level02 += 0.02 * (demand[:, t] - level02)
    rate_ses, rate_ses02 = level, level02

    size_hat = np.zeros(n_series)
    int_hat = np.ones(n_series)
    last = np.full(n_series, -1)
    seen = np.zeros(n_series, bool)
    for t in range(T):
        d = demand[:, t]
        mask = d > 0
        interval = (t - last).astype(float)
        first = mask & ~seen
        upd = mask & seen
        size_hat[first] = d[first]
        int_hat[first] = interval[first]
        size_hat[upd] += alpha * (d[upd] - size_hat[upd])
        int_hat[upd] += alpha * (interval[upd] - int_hat[upd])
        last[mask] = t
        seen |= mask
    rate_croston = size_hat / int_hat
    rate_sba = (1 - alpha / 2) * rate_croston

    occ_l = rng.random((n_series, L)) < q
    sizes_l = 1 + rng.poisson(4, (n_series, L))
    d_lead = np.where(occ_l, sizes_l, 0).sum(1).astype(float)

    def cost(rate):
        s = np.ceil(rate * L + 1.281552 * np.sqrt(np.maximum(rate, 0) * L))
        c = float(np.mean(np.maximum(s - d_lead, 0)
                          + 9 * np.maximum(d_lead - s, 0)))
        return c, float(np.mean(s)), float(np.mean(d_lead <= s))

    c_ses, s_ses, svc_ses = cost(rate_ses)
    c_sba, s_sba, svc_sba = cost(rate_sba)
    c_cro, _, _ = cost(rate_croston)
    c_ses02, _, _ = cost(rate_ses02)
    rmse_ses = float(np.sqrt(np.mean((rate_ses - 1.0) ** 2)))
    rmse_sba = float(np.sqrt(np.mean((rate_sba - 1.0) ** 2)))
    survive = c_sba <= 0.98 * c_ses
    report("3 SBA spare-parts stock",
           dict(cost_ses=f"{c_ses:.3f}", cost_sba=f"{c_sba:.3f}",
                cost_ratio=f"{c_sba / c_ses:.3f}",
                meanS_ses=f"{s_ses:.2f}", meanS_sba=f"{s_sba:.2f}",
                svc_ses=f"{svc_ses:.3f}", svc_sba=f"{svc_sba:.3f}",
                rate_rmse_ses=f"{rmse_ses:.3f}",
                rate_rmse_sba=f"{rmse_sba:.3f}",
                cost_croston_diag=f"{c_cro:.3f}",
                cost_ses02_diag=f"{c_ses02:.3f}"), survive)


# ------------------------------------------------------------- 4. Multigrid
def apply_a(u, h):
    n = u.shape[0]
    up = np.zeros((n + 2, n + 2))
    up[1:-1, 1:-1] = u
    return (4 * u - up[:-2, 1:-1] - up[2:, 1:-1]
            - up[1:-1, :-2] - up[1:-1, 2:]) / (h * h)


def cg_solve(f, h, tol=1e-10, maxiter=5000):
    u = np.zeros_like(f)
    r = f.copy()
    p = r.copy()
    rs = float(np.sum(r * r))
    f_norm = math.sqrt(float(np.sum(f * f)))
    for it in range(1, maxiter + 1):
        ap = apply_a(p, h)
        a = rs / float(np.sum(p * ap))
        u += a * p
        r -= a * ap
        rs_new = float(np.sum(r * r))
        if math.sqrt(rs_new) / f_norm <= tol:
            return u, it
        p = r + (rs_new / rs) * p
        rs = rs_new
    return u, maxiter


_MASK_CACHE = {}
_COARSE_CACHE = {}


def smooth(u, fh2, sweeps=2):
    n = u.shape[0]
    if n not in _MASK_CACHE:
        ii, jj = np.indices((n, n))
        _MASK_CACHE[n] = ((ii + jj) % 2 == 0, (ii + jj) % 2 == 1)
    for _ in range(sweeps):
        for mask in _MASK_CACHE[n]:
            up = np.zeros((n + 2, n + 2))
            up[1:-1, 1:-1] = u
            u_all = (fh2 + up[:-2, 1:-1] + up[2:, 1:-1]
                     + up[1:-1, :-2] + up[1:-1, 2:]) / 4.0
            u[mask] = u_all[mask]
    return u


def restrict(r):
    n = r.shape[0]
    rp = np.zeros((n + 2, n + 2))
    rp[1:-1, 1:-1] = r
    c = rp[2:-1:2, 2:-1:2]
    u_ = rp[1:-2:2, 2:-1:2]
    d_ = rp[3::2, 2:-1:2]
    l_ = rp[2:-1:2, 1:-2:2]
    r_ = rp[2:-1:2, 3::2]
    ul = rp[1:-2:2, 1:-2:2]
    ur = rp[1:-2:2, 3::2]
    dl = rp[3::2, 1:-2:2]
    dr = rp[3::2, 3::2]
    return (4 * c + 2 * (u_ + d_ + l_ + r_) + (ul + ur + dl + dr)) / 16.0


def prolong(ec):
    m = ec.shape[0]
    n = 2 * m + 1
    ef = np.zeros((n, n))
    ef[1::2, 1::2] = ec
    top = np.vstack([np.zeros((1, m)), ec])
    bottom = np.vstack([ec, np.zeros((1, m))])
    ef[0::2, 1::2] = 0.5 * (top + bottom)
    left = np.hstack([np.zeros((m, 1)), ec])
    right = np.hstack([ec, np.zeros((m, 1))])
    ef[1::2, 0::2] = 0.5 * (left + right)
    p = np.zeros((m + 2, m + 2))
    p[1:-1, 1:-1] = ec
    ef[0::2, 0::2] = 0.25 * (p[:-1, :-1] + p[:-1, 1:]
                             + p[1:, :-1] + p[1:, 1:])
    return ef


def vcycle(u, f, h, work):
    n = u.shape[0]
    if n <= 7:
        if n not in _COARSE_CACHE:
            a = np.zeros((n * n, n * n))
            for k in range(n * n):
                e = np.zeros((n, n))
                e.ravel()[k] = 1.0
                a[:, k] = apply_a(e, h).ravel()
            _COARSE_CACHE[n] = a
        return np.linalg.solve(_COARSE_CACHE[n], f.ravel()).reshape(n, n)
    work[0] += 5.0 * (n / 127.0) ** 2
    u = smooth(u, f * h * h, 2)
    r = f - apply_a(u, h)
    rc = restrict(r)
    ec = vcycle(np.zeros_like(rc), rc, 2 * h, work)
    u = u + prolong(ec)
    u = smooth(u, f * h * h, 2)
    return u


def mg_solve(f, h, tol=1e-10, max_cycles=50):
    u = np.zeros_like(f)
    work = [0.0]
    f_norm = math.sqrt(float(np.sum(f * f)))
    for cycle in range(1, max_cycles + 1):
        u = vcycle(u, f, h, work)
        work[0] += 1.0
        r = f - apply_a(u, h)
        if math.sqrt(float(np.sum(r * r))) / f_norm <= tol:
            return u, cycle, work[0]
    return u, max_cycles, work[0]


def sim_multigrid():
    rng = np.random.default_rng(SEED + 4)
    n, h = 127, 1.0 / 128.0
    f = rng.standard_normal((n, n))
    reps = 10
    t_cg = t_mg = 0.0
    cg_it = mg_cycles = 0
    mg_work = 0.0
    u_cg = u_mg = None
    for rep in range(reps):
        arms = ("cg", "mg") if rep % 2 == 0 else ("mg", "cg")
        for arm in arms:
            t0 = time.perf_counter()
            if arm == "cg":
                u_cg, cg_it = cg_solve(f, h)
                t_cg += time.perf_counter() - t0
            else:
                u_mg, mg_cycles, mg_work = mg_solve(f, h)
                t_mg += time.perf_counter() - t0
    t_cg /= reps
    t_mg /= reps
    sol_diff = float(np.max(np.abs(u_cg - u_mg)))
    survive = (mg_cycles <= 20 and mg_work <= 0.35 * cg_it
               and t_mg <= 0.70 * t_cg)
    report("4 Multigrid Poisson",
           dict(cg_iter=cg_it, mg_cycles=mg_cycles,
                mg_work=f"{mg_work:.1f}",
                work_ratio=f"{mg_work / cg_it:.3f}",
                t_cg_ms=f"{t_cg * 1000:.1f}", t_mg_ms=f"{t_mg * 1000:.1f}",
                time_ratio=f"{t_mg / t_cg:.3f}",
                sol_maxdiff=f"{sol_diff:.2e}"), survive)


# ------------------------------------------------------------------ 5. HEFT
def schedule(order, preds, cost, comm, rule):
    n, w_count = cost.shape
    avail = np.zeros(w_count)
    finish = np.zeros(n)
    worker_of = np.full(n, -1)
    for t in order:
        t = int(t)
        workers = range(w_count) if rule == "eft" else [t % w_count]
        best = None
        for w in workers:
            start = avail[w]
            for p in preds[t]:
                cand = finish[p] + (comm[p, t] if worker_of[p] != w else 0.0)
                if cand > start:
                    start = cand
            fin = start + cost[t, w]
            key = (fin, start, w)
            if best is None or key < best[0]:
                best = (key, w, fin)
        _, w, fin = best
        avail[w] = fin
        finish[t] = fin
        worker_of[t] = w
    return float(np.max(finish))


def sim_heft():
    rng = np.random.default_rng(SEED + 5)
    n, w_count, dags = 100, 4, 200
    ii, jj = np.indices((n, n))
    dist = jj - ii
    prob = np.where(dist > 0, 0.08 * np.exp(-np.maximum(dist, 0) / 20.0), 0.0)
    sum_heft = sum_greedy = sum_rr = 0.0
    ratio_sum = 0.0
    for _ in range(dags):
        base = rng.lognormal(0.0, 0.5, n)
        speeds = rng.permutation(np.array([0.7, 1.0, 1.3, 1.8]))
        cost = base[:, None] / speeds[None, :] \
            * rng.lognormal(0.0, 0.2, (n, w_count))
        edges = rng.random((n, n)) < prob
        comm = np.where(edges, rng.lognormal(0.0, 0.5, (n, n)), 0.0)
        preds = [np.where(edges[:, t])[0] for t in range(n)]
        succs = [np.where(edges[t])[0] for t in range(n)]
        avg_cost = cost.mean(1)
        rank = np.zeros(n)
        for t in range(n - 1, -1, -1):
            tail = max((comm[t, s] + rank[s] for s in succs[t]), default=0.0)
            rank[t] = avg_cost[t] + tail
        order_heft = np.argsort(-rank)
        order_greedy = np.arange(n)
        m_heft = schedule(order_heft, preds, cost, comm, "eft")
        m_greedy = schedule(order_greedy, preds, cost, comm, "eft")
        m_rr = schedule(order_greedy, preds, cost, comm, "rr")
        sum_heft += m_heft
        sum_greedy += m_greedy
        sum_rr += m_rr
        ratio_sum += m_heft / m_greedy
    mean_heft, mean_greedy, mean_rr = (sum_heft / dags, sum_greedy / dags,
                                       sum_rr / dags)
    survive = mean_heft / mean_greedy <= 0.93
    report("5 HEFT workflow-sched",
           dict(makespan_heft=f"{mean_heft:.2f}",
                makespan_greedy=f"{mean_greedy:.2f}",
                ratio=f"{mean_heft / mean_greedy:.3f}",
                mean_ratio_diag=f"{ratio_sum / dags:.3f}",
                makespan_rr_diag=f"{mean_rr:.2f}"), survive)


# -------------------------------------------------------- 6. Isolation forest
def auc_score(y, score):
    ranks = rankdata(score)
    npos = int(np.sum(y == 1))
    nneg = int(np.sum(y == 0))
    return float((np.sum(ranks[y == 1]) - npos * (npos + 1) / 2)
                 / (npos * nneg))


def sim_isolation():
    rng = np.random.default_rng(SEED + 6)
    d, n_train, n_norm, n_anom = 8, 2000, 1800, 200
    idx = np.arange(d)
    sigma = 0.5 ** np.abs(idx[:, None] - idx[None, :])
    chol = np.linalg.cholesky(sigma)

    def gen_normal(m):
        return rng.standard_normal((m, d)) @ chol.T

    train = gen_normal(n_train)
    test_norm = gen_normal(n_norm)
    anom = gen_normal(n_anom)
    half = n_anom // 2
    for i in range(half):
        dims = rng.choice(d, size=2, replace=False)
        signs = rng.choice(np.array([-1.0, 1.0]), size=2)
        anom[i, dims] += 2.2 * signs
    for i in range(half, n_anom):
        dims = rng.choice(d, size=3, replace=False)
        anom[i, dims] *= 2.5
    x_test = np.vstack([test_norm, anom])
    y = np.array([0] * n_norm + [1] * n_anom)

    mu = train.mean(0)
    sd = train.std(0)
    score_z = np.max(np.abs((x_test - mu) / sd), axis=1)
    cov_inv = np.linalg.inv(np.cov(train, rowvar=False) + 1e-6 * np.eye(d))
    diff = x_test - mu
    score_maha = np.einsum("ij,jk,ik->i", diff, cov_inv, diff)

    psi, n_trees, max_depth = 256, 100, 8
    c_table = np.zeros(psi + 1)
    harm = 0.0
    for s in range(2, psi + 1):
        harm += 1.0 / (s - 1)
        c_table[s] = 2 * harm - 2 * (s - 1) / s

    t0 = time.perf_counter()
    trees = []
    for _ in range(n_trees):
        sub = rng.choice(n_train, size=psi, replace=False)
        feat, split, left, right, size = [-1], [0.0], [-1], [-1], [psi]
        stack = [(0, sub, 0)]
        while stack:
            node, indices, depth = stack.pop()
            if len(indices) <= 1 or depth >= max_depth:
                continue
            ftr = int(rng.integers(d))
            col = train[indices, ftr]
            lo, hi = float(col.min()), float(col.max())
            if lo == hi:
                continue
            sp = float(rng.uniform(lo, hi))
            mask = col < sp
            if mask.all() or (~mask).all():
                continue
            feat[node], split[node] = ftr, sp
            left_id = len(feat)
            right_id = left_id + 1
            feat += [-1, -1]
            split += [0.0, 0.0]
            left += [-1, -1]
            right += [-1, -1]
            size += [int(mask.sum()), int((~mask).sum())]
            left[node], right[node] = left_id, right_id
            stack.append((left_id, indices[mask], depth + 1))
            stack.append((right_id, indices[~mask], depth + 1))
        trees.append((np.array(feat), np.array(split), np.array(left),
                      np.array(right), np.array(size)))

    n_test = x_test.shape[0]
    path_sum = np.zeros(n_test)
    for feat, split, left, right, size in trees:
        node = np.zeros(n_test, dtype=int)
        depth_arr = np.zeros(n_test)
        active = np.ones(n_test, bool)
        for _ in range(max_depth + 2):
            ftr = feat[node]
            internal = active & (ftr >= 0)
            if not internal.any():
                break
            rows = np.where(internal)[0]
            go_left = x_test[rows, ftr[rows]] < split[node[rows]]
            node[rows] = np.where(go_left, left[node[rows]],
                                  right[node[rows]])
            depth_arr[rows] += 1
            active = np.zeros(n_test, bool)
            active[rows] = True
        path_sum += depth_arr + c_table[size[node]]
    score_iso = -path_sum / n_trees
    t_iso = time.perf_counter() - t0

    auc_iso = auc_score(y, score_iso)
    auc_z = auc_score(y, score_z)
    auc_maha = auc_score(y, score_maha)
    survive = auc_iso >= auc_z + 0.05
    report("6 IsolationForest anomaly",
           dict(auc_iso=f"{auc_iso:.3f}", auc_zmax=f"{auc_z:.3f}",
                auc_gain=f"{auc_iso - auc_z:.3f}",
                auc_maha_diag=f"{auc_maha:.3f}",
                t_iso_s=f"{t_iso:.2f}"), survive)


# --------------------------------------------------------- 7. Circuit breaker
def sim_breaker():
    rng = np.random.default_rng(SEED + 7)
    horizon = 3600.0
    arrivals = np.cumsum(rng.exponential(0.5, 20000))
    arrivals = arrivals[arrivals < horizon]
    n_req = len(arrivals)
    starts, states = [0.0], [True]
    t, up = 0.0, True
    while t < horizon + 120:
        t += rng.exponential(300.0 if up else 20.0)
        up = not up
        starts.append(t)
        states.append(up)
    starts = np.array(starts)
    states = np.array(states)
    fail_u = rng.random((n_req, 4))
    backoff = [1.0, 2.0, 4.0]

    def is_up(tt):
        k = int(np.searchsorted(starts, tt, side="right")) - 1
        return bool(states[k])

    def run(use_breaker):
        events = []
        seq = 0
        for i in range(n_req):
            heapq.heappush(events, (float(arrivals[i]), seq, 0, i, 0,
                                    False, False))
            seq += 1
        success = np.zeros(n_req, bool)
        finish = np.full(n_req, np.nan)
        attempts = failed_attempts = fail_fast = 0
        consec_fail = 0
        is_open = False
        open_until = -1.0
        probe_in_flight = False
        while events:
            tt, _, kind, req, attempt, succ, is_probe = heapq.heappop(events)
            if kind == 0:                       # attempt start
                probe = False
                if use_breaker and is_open:
                    if tt < open_until or probe_in_flight:
                        fail_fast += 1
                        finish[req] = tt + 0.001
                        continue
                    probe = True
                    probe_in_flight = True
                attempts += 1
                succ = is_up(tt) and fail_u[req, attempt] >= 0.01
                heapq.heappush(events, (tt + 0.2, seq, 1, req, attempt,
                                        succ, probe))
                seq += 1
            else:                               # attempt completion
                if succ:
                    success[req] = True
                    finish[req] = tt
                    if use_breaker:
                        if is_probe:
                            is_open = False
                            probe_in_flight = False
                            consec_fail = 0
                        elif not is_open:
                            consec_fail = 0
                else:
                    failed_attempts += 1
                    if use_breaker:
                        if is_probe:
                            probe_in_flight = False
                            is_open = True
                            open_until = tt + 5.0
                            consec_fail = 5
                        elif not is_open:
                            consec_fail += 1
                            if consec_fail >= 5:
                                is_open = True
                                open_until = tt + 5.0
                    if attempt < 3:
                        heapq.heappush(events,
                                       (tt + backoff[attempt], seq, 0, req,
                                        attempt + 1, False, False))
                        seq += 1
                    else:
                        finish[req] = tt
        latency = finish - arrivals
        return dict(success=float(np.mean(success)), attempts=attempts,
                    failed=failed_attempts, fail_fast=fail_fast,
                    mean_lat=float(np.mean(latency)),
                    p95_lat=float(np.percentile(latency, 95)))

    naive = run(False)
    breaker = run(True)
    survive = (breaker["failed"] <= 0.50 * naive["failed"]
               and breaker["success"] >= naive["success"] - 0.02)
    report("7 CircuitBreaker oracle",
           dict(n_req=n_req,
                succ_naive=f"{naive['success']:.4f}",
                succ_breaker=f"{breaker['success']:.4f}",
                succ_gap=f"{breaker['success'] - naive['success']:+.4f}",
                failed_naive=naive["failed"],
                failed_breaker=breaker["failed"],
                failed_ratio=f"{breaker['failed'] / naive['failed']:.3f}",
                fail_fast=breaker["fail_fast"],
                mean_lat_naive=f"{naive['mean_lat']:.3f}",
                mean_lat_breaker=f"{breaker['mean_lat']:.3f}",
                p95_lat_naive=f"{naive['p95_lat']:.2f}",
                p95_lat_breaker=f"{breaker['p95_lat']:.2f}"), survive)


if __name__ == "__main__":
    print(f"spark1113 seed={SEED}")
    sim_symspell()
    sim_sprt()
    sim_croston()
    sim_multigrid()
    sim_heft()
    sim_isolation()
    sim_breaker()
