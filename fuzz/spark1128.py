#!/usr/bin/env python3
"""Step 1128 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1113 (daemon/keep-alive, lazy SciPy,
source-to-source translation, ccache, parse cache, FFT batching,
pushdown, COW snapshot, ddmin, min-max decimation, dictionary
categorical, object pool, register slots, WAL, bloom filter, inverted
help index, hash-consing, bitmap index, bit-packing, Myers, sweep
line, HyperLogLog, Aho-Corasick, rope, sorting network, radix sort,
perfect hashing, cache blocking, sparse-table RMQ, insort online
median, bitset subset-sum, bidirectional Dijkstra, Fenwick, Halton
QMC, beam scheduling, RCM, suffix array, Chao1, sigma-clip, ALS,
MCTS job-shop, KMV sketch, kriging, Hopfield, hypervector trigram,
CUSUM, reverse PageRank, sliding-window UCB, particle filter RUL,
consistent hashing, successive halving, SymSpell, SPRT, Croston/SBA,
multigrid, HEFT, isolation forest, circuit breaker). None of the seven
mechanisms below exists in mr.py under its name (grep 2026-12-30:
hedged, ddsketch, wagner, tinylfu, coverage-guided, autodiff,
reverse-mode all 0; "power of two" occurs only as FFT length). No
repo code is imported; plain Python + NumPy only. Three seeds are
declared up front (1128, 424243, 987654); a collision survives iff
its criterion holds in at least two of the three seeds. Thresholds
below were written before any measurement and are not moved after.

Pre-registered verdict rules:
  1. Power-of-two-choices load balancing (distributed systems) x
     dispatching unit tasks to 1000 workers: 10000 tasks, 40 trials
     per seed, dispatcher sees exact queue lengths (declared
     idealisation; stale-snapshot variant is diagnostic only).
     Incumbent: uniform random assignment. Survives iff mean max
     load ratio (P2C/random) <= 0.80.
  2. Hedged requests (Dean & Barroso tail-at-scale) x oracle/provider
     call latency: latency mixture 90% lognormal(median 100ms,
     sigma 0.5) + 10% lognormal(median 800ms, sigma 0.7), declared
     synthetic, independent redraw for the hedge (declared; a
     correlated-slowdown variant is diagnostic only). Hedge starts a
     second independent request after a fixed 250ms delay if the
     first has not finished. N=200000 per seed. Survives iff p99
     latency ratio (hedged/single) <= 0.60 AND extra-request
     fraction <= 0.15.
  3. DDSketch quantile sketch (streaming algorithms) x p99 benchmark
     latency tracking with bounded memory: alpha=0.02,
     gamma=(1+alpha)/(1-alpha), N=200000 lognormal(median 100,
     sigma 0.8) with 1% of values multiplied by 20 (declared).
     Survives iff relative error at p50, p95 and p99 each <= 0.045
     AND bucket count <= 300 (vs storing all 200000 values).
  4. Reverse-mode automatic differentiation (compiler/PL) x gradient
     of a scalar model f(x), n=64,
     f = sum_{i<n-1} sin(x_i)*x_{i+1} + sum_i exp(-0.5*x_i^2):
     tape-based reverse mode counting every elementary arithmetic
     op executed in forward and backward passes. Incumbent: central
     finite differences (2n evaluations, same op counting per
     evaluation). Independent witness: complex-step derivative.
     Survives iff AD op count <= 0.10 * central-FD op count AND max
     gradient error vs complex-step <= 1e-10. Wall time is reported
     only, not part of the criterion (parallel lanes load the box).
  5. Wagner-Whitin lot sizing (operations research) x production
     planning: T=52 periods, demand Poisson with seasonal mean
     55+35*sin(2*pi*t/52+phase), setup K=800, holding h=1 per
     unit-period, 200 instances per seed. Incumbent: Silver-Meal
     heuristic (strongest simple heuristic, declared). Survives iff
     mean cost ratio (WW/Silver-Meal) <= 0.98, i.e. the heuristic
     leaves at least ~2% on the table on average. Sanity: WW cost
     must never exceed Silver-Meal (optimality witness).
  6. TinyLFU admission (cache systems, admission-only variant with
     exact frequency counters and periodic halving, declared; no
     window cache) x catalog/help cache under scan pollution:
     cache 200 entries; stream = 30 blocks of (7000 Zipf requests
     over 5000 hot items, p(rank) ~ 1/(rank+10)) + (3000 sequential
     never-repeated scan items), 300000 requests. Incumbent: plain
     LRU. Survives iff TinyLFU hit ratio >= LRU hit ratio + 0.05.
  7. Coverage-guided fuzzing (AFL-style evolutionary input
     generation) x branch coverage of a synthetic 16-byte record
     parser with nested range/equality branches (declared synthetic
     target, branch list in code): budget 30000 executions per arm.
     Incumbent: uniform random inputs. Guided arm: corpus of inputs
     that hit a new branch, mutations = set random byte to random
     value / small delta / boundary value (1-4 per child).
     Survives iff guided branches hit >= random branches hit + 5
     AND guided hits >= 80% of all branches.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import json
import math
import time
from collections import OrderedDict

import numpy as np


# ---------------------------------------------------------------- 1. P2C
def c1_p2c(rng):
    bins, tasks, trials = 1000, 10000, 40
    max_rand, max_p2c, max_stale = [], [], []
    for _ in range(trials):
        choices = rng.integers(0, bins, size=(tasks, 2))
        loads = np.zeros(bins, dtype=np.int64)
        for a, b in choices:
            loads[a if loads[a] <= loads[b] else b] += 1
        max_p2c.append(loads.max())
        loads_r = np.bincount(rng.integers(0, bins, size=tasks), minlength=bins)
        max_rand.append(loads_r.max())
        # diagnostic: decisions on a snapshot refreshed every 50 tasks
        loads_s = np.zeros(bins, dtype=np.int64)
        snap = loads_s.copy()
        for i, (a, b) in enumerate(choices):
            if i % 50 == 0:
                snap = loads_s.copy()
            loads_s[a if snap[a] <= snap[b] else b] += 1
        max_stale.append(loads_s.max())
    mr, mp, ms = map(lambda v: float(np.mean(v)), (max_rand, max_p2c, max_stale))
    return {"max_load_random": mr, "max_load_p2c": mp, "ratio": mp / mr,
            "diag_max_load_stale50": ms, "diag_stale_ratio": ms / mr,
            "survives": bool(mp / mr <= 0.80)}


# ------------------------------------------------------------- 2. hedged
def _latency(rng, n):
    slow = rng.random(n) < 0.10
    lat = np.exp(rng.normal(math.log(100.0), 0.5, n))
    lat[slow] = np.exp(rng.normal(math.log(800.0), 0.7, slow.sum()))
    return lat


def c2_hedged(rng):
    n, delay = 200_000, 250.0
    l1, l2 = _latency(rng, n), _latency(rng, n)
    hedged = np.where(l1 <= delay, l1, np.minimum(l1, delay + l2))
    extra = float(np.mean(l1 > delay))
    p99_s, p99_h = np.quantile(l1, 0.99), np.quantile(hedged, 0.99)
    # diagnostic: correlated slowdown - hedge redraw shares the slow state
    l2c = np.where(l1 > 400.0, np.exp(rng.normal(math.log(800.0), 0.7, n)), l2)
    hedged_c = np.where(l1 <= delay, l1, np.minimum(l1, delay + l2c))
    return {"p99_single_ms": float(p99_s), "p99_hedged_ms": float(p99_h),
            "p99_ratio": float(p99_h / p99_s), "extra_fraction": extra,
            "mean_single_ms": float(l1.mean()), "mean_hedged_ms": float(hedged.mean()),
            "diag_p99_ratio_correlated": float(np.quantile(hedged_c, 0.99) / p99_s),
            "survives": bool(p99_h / p99_s <= 0.60 and extra <= 0.15)}


# ------------------------------------------------------------ 3. DDSketch
def c3_ddsketch(rng):
    n, alpha = 200_000, 0.02
    gamma = (1 + alpha) / (1 - alpha)
    x = np.exp(rng.normal(math.log(100.0), 0.8, n))
    x[rng.random(n) < 0.01] *= 20.0
    idx = np.ceil(np.log(x) / math.log(gamma)).astype(np.int64)
    buckets, counts = np.unique(idx, return_counts=True)
    cum = np.cumsum(counts)

    def sketch_q(q):
        i = int(np.searchsorted(cum, q * n))
        i = min(i, len(buckets) - 1)
        return 2.0 * gamma ** buckets[i] / (gamma + 1.0)

    errs = {}
    for q in (0.50, 0.95, 0.99):
        exact = float(np.quantile(x, q))
        errs[f"p{int(q*100)}_rel_err"] = abs(sketch_q(q) - exact) / exact
    return {**errs, "buckets": int(len(buckets)),
            "stored_values_exact": n,
            "survives": bool(max(errs.values()) <= 0.045 and len(buckets) <= 300)}


# ------------------------------------------------------- 4. reverse-mode AD
class Var:
    __slots__ = ("v", "parents", "tape", "ops")
    def __init__(self, v, tape, parents=()):
        self.v, self.tape, self.parents = v, tape, parents
        tape.append(self)
    def __add__(self, o):
        o = o if isinstance(o, Var) else Var(float(o), self.tape)
        self.tape_ops[0] += 1
        return Var(self.v + o.v, self.tape, ((self, 1.0), (o, 1.0)))
    __radd__ = __add__
    def __mul__(self, o):
        o = o if isinstance(o, Var) else Var(float(o), self.tape)
        self.tape_ops[0] += 1
        return Var(self.v * o.v, self.tape, ((self, o.v), (o, self.v)))
    __rmul__ = __mul__
    def sin(self):
        self.tape_ops[0] += 1
        return Var(math.sin(self.v), self.tape, ((self, math.cos(self.v)),))
    def exp(self):
        self.tape_ops[0] += 1
        e = math.exp(self.v)
        return Var(e, self.tape, ((self, e),))


def _f_tape(x):
    tape, ops = [], [0]
    Var.tape_ops = ops
    vs = [Var(float(v), tape) for v in x]
    total = Var(0.0, tape)
    for i in range(len(vs) - 1):
        total = total + vs[i].sin() * vs[i + 1]
    for v in vs:
        total = total + (-0.5 * v * v).exp()
    adj = {id(total): 1.0}
    grads = [0.0] * len(vs)
    index = {id(v): i for i, v in enumerate(vs)}
    for node in reversed(tape):
        a = adj.get(id(node), 0.0)
        if id(node) in index:
            grads[index[id(node)]] += a
        for parent, local in node.parents:
            ops[0] += 2  # one multiply + one accumulate, as executed below
            adj[id(parent)] = adj.get(id(parent), 0.0) + a * local
    return total.v, np.array(grads), ops[0]


def _f_counted(x, ops):
    total = 0.0
    for i in range(len(x) - 1):
        ops[0] += 3  # sin, mul, add
        total += math.sin(x[i]) * x[i + 1]
    for v in x:
        ops[0] += 4  # mul, mul by -0.5, exp, add
        total += math.exp(-0.5 * v * v)
    return total


def c4_ad(rng):
    n = 64
    x = rng.normal(0.0, 1.0, n)
    _, grad_ad, ops_ad = _f_tape(x)
    # complex-step witness (vectorised, not op-counted)
    def f_np(z):
        return np.sum(np.sin(z[:-1]) * z[1:]) + np.sum(np.exp(-0.5 * z * z))
    grad_cs = np.empty(n)
    for i in range(n):
        z = x.astype(complex); z[i] += 1j * 1e-20
        grad_cs[i] = f_np(z).imag / 1e-20
    err = float(np.max(np.abs(grad_ad - grad_cs)))
    # central FD with counted ops
    ops_fd = [0]
    h = 1e-6
    grad_fd = np.empty(n)
    for i in range(n):
        xp, xm = x.copy(), x.copy(); xp[i] += h; xm[i] -= h
        grad_fd[i] = (_f_counted(xp, ops_fd) - _f_counted(xm, ops_fd)) / (2 * h)
    t0 = time.perf_counter()
    for _ in range(200):
        _f_tape(x)
    t_ad = (time.perf_counter() - t0) / 200
    t0 = time.perf_counter()
    for _ in range(20):
        o = [0]
        for i in range(n):
            xp, xm = x.copy(), x.copy(); xp[i] += h; xm[i] -= h
            _f_counted(xp, o); _f_counted(xm, o)
    t_fd = (time.perf_counter() - t0) / 20
    return {"n": n, "ops_ad": ops_ad, "ops_central_fd": ops_fd[0],
            "ops_ratio": ops_ad / ops_fd[0], "max_err_vs_complex_step": err,
            "diag_fd_max_err": float(np.max(np.abs(grad_fd - grad_cs))),
            "diag_time_ratio_ad_over_fd": t_ad / t_fd,
            "survives": bool(ops_ad / ops_fd[0] <= 0.10 and err <= 1e-10)}


# ----------------------------------------------------- 5. Wagner-Whitin
def _ww_cost(d, K, h):
    T = len(d)
    pd = np.concatenate([[0.0], np.cumsum(d)])
    pkd = np.concatenate([[0.0], np.cumsum(np.arange(T) * d)])
    F = np.full(T + 1, np.inf); F[0] = 0.0
    for t in range(1, T + 1):
        for j in range(t):
            # order at j covers periods j..t-1; holding on k=j+1..t-1
            hold = h * ((pkd[t] - pkd[j + 1]) - j * (pd[t] - pd[j + 1])) if t > j + 1 else 0.0
            F[t] = min(F[t], F[j] + K + hold)
    return F[T]


def _silver_meal_cost(d, K, h):
    T, t, cost = len(d), 0, 0.0
    while t < T:
        best_j, best_avg = t, np.inf
        j = t
        while j < T:
            hold = h * sum(d[k] * (k - t) for k in range(t + 1, j + 1))
            avg = (K + hold) / (j - t + 1)
            if avg <= best_avg:
                best_avg, best_j = avg, j
                j += 1
            else:
                break
        cost += K + h * sum(d[k] * (k - t) for k in range(t + 1, best_j + 1))
        t = best_j + 1
    return cost


def c5_ww(rng):
    T, K, h, inst = 52, 800.0, 1.0, 200
    ratios, violations = [], 0
    for _ in range(inst):
        phase = rng.uniform(0, 2 * math.pi)
        lam = 55 + 35 * np.sin(2 * math.pi * np.arange(T) / T + phase)
        d = rng.poisson(lam).astype(float)
        ww, sm = _ww_cost(d, K, h), _silver_meal_cost(d, K, h)
        violations += int(ww > sm + 1e-9)
        ratios.append(ww / sm)
    ratios = np.array(ratios)
    return {"mean_ratio_ww_over_silver_meal": float(ratios.mean()),
            "median_ratio": float(np.median(ratios)),
            "min_ratio": float(ratios.min()),
            "ww_worse_than_sm_count": violations,
            "survives": bool(ratios.mean() <= 0.98 and violations == 0)}


# ------------------------------------------------------------ 6. TinyLFU
def c6_tinylfu(rng):
    C, hot = 200, 5000
    ranks = np.arange(1, hot + 1)
    p = 1.0 / (ranks + 10.0); p /= p.sum()
    stream = []
    scan_id = hot
    for _ in range(30):
        stream.extend(rng.choice(hot, size=7000, p=p).tolist())
        stream.extend(range(scan_id, scan_id + 3000)); scan_id += 3000

    def run_lru():
        cache, hits = OrderedDict(), 0
        for it in stream:
            if it in cache:
                hits += 1; cache.move_to_end(it)
            else:
                cache[it] = 1
                if len(cache) > C:
                    cache.popitem(last=False)
        return hits / len(stream)

    def run_tinylfu():
        cache, hits, freq, since_age = OrderedDict(), 0, {}, 0
        W = 10 * C
        for it in stream:
            freq[it] = freq.get(it, 0) + 1
            since_age += 1
            if since_age >= W:
                freq = {k: v // 2 for k, v in freq.items() if v >= 2}
                since_age = 0
            if it in cache:
                hits += 1; cache.move_to_end(it)
            elif len(cache) < C:
                cache[it] = 1
            else:
                victim = next(iter(cache))
                if freq.get(it, 0) > freq.get(victim, 0):
                    del cache[victim]; cache[it] = 1
        return hits / len(stream)

    lru, tlfu = run_lru(), run_tinylfu()
    return {"hit_ratio_lru": lru, "hit_ratio_tinylfu": tlfu,
            "gain": tlfu - lru, "requests": len(stream),
            "survives": bool(tlfu >= lru + 0.05)}


# ------------------------------------------- 7. coverage-guided fuzzing
BRANCHES = 20

def _target(b):
    """Synthetic 16-byte record parser; returns set of branch ids hit."""
    hit = set()
    if b[0] >= 200:                                    # nested chain A
        hit.add(0)
        if b[1] >= 200:
            hit.add(1)
            if b[2] >= 200:
                hit.add(2)
                if b[3] >= 200:
                    hit.add(3)
                    if b[4] >= 200:
                        hit.add(4)
    elif b[0] < 10:
        hit.add(5)
    if b[5] < 16:                                      # chain B
        hit.add(6)
        if abs(b[6] - b[7]) < 16:
            hit.add(7)
            if b[8] + b[9] > 400:
                hit.add(8)
    elif b[5] >= 240:
        hit.add(9)
    if 100 <= b[10] <= 110:                            # chain C
        hit.add(10)
        if 100 <= b[11] <= 110:
            hit.add(11)
            if 100 <= b[12] <= 110:
                hit.add(12)
                if (b[13] + b[14]) % 16 == 0:
                    hit.add(13)
                    if b[15] >= 250:
                        hit.add(14)
    if b[13] == b[14]:
        hit.add(15)
    if b[15] == 0:
        hit.add(16)
    if b[6] > 250 and b[7] > 250:
        hit.add(17)
    if sum(b) > 3000:
        hit.add(18)
    if sum(b) < 500:
        hit.add(19)
    return hit


def c7_fuzz(rng):
    budget = 30_000
    seen_r = set()
    for _ in range(budget):
        seen_r |= _target(rng.integers(0, 256, 16, dtype=np.uint8).tolist())
    corpus, seen_g = [], set()
    for _ in range(20):
        inp = rng.integers(0, 256, 16, dtype=np.uint8).tolist()
        h = _target(inp)
        if h - seen_g:
            corpus.append(inp)
        seen_g |= h
    execs = 20
    while execs < budget:
        child = list(corpus[rng.integers(0, len(corpus))])
        for _ in range(rng.integers(1, 5)):
            pos = int(rng.integers(0, 16))
            op = rng.integers(0, 3)
            if op == 0:
                child[pos] = int(rng.integers(0, 256))
            elif op == 1:
                child[pos] = int(np.clip(child[pos] + rng.integers(-32, 33), 0, 255))
            else:
                child[pos] = int(rng.choice([0, 10, 100, 110, 200, 240, 250, 255]))
        h = _target(child)
        execs += 1
        if h - seen_g:
            seen_g |= h
            if len(corpus) < 200:
                corpus.append(child)
            else:
                corpus[int(rng.integers(0, len(corpus)))] = child
    return {"branches_total": BRANCHES, "branches_random": len(seen_r),
            "branches_guided": len(seen_g), "corpus_size": len(corpus),
            "missing_guided": sorted(set(range(BRANCHES)) - seen_g),
            "missing_random": sorted(set(range(BRANCHES)) - seen_r),
            "survives": bool(len(seen_g) >= len(seen_r) + 5
                             and len(seen_g) >= 0.8 * BRANCHES)}


COLLISIONS = [("p2c", c1_p2c), ("hedged", c2_hedged), ("ddsketch", c3_ddsketch),
              ("reverse_ad", c4_ad), ("wagner_whitin", c5_ww),
              ("tinylfu", c6_tinylfu), ("coverage_fuzz", c7_fuzz)]

if __name__ == "__main__":
    seed = int(_sys.argv[1]) if len(_sys.argv) > 1 else 1128
    out = {"seed": seed}
    for i, (name, fn) in enumerate(COLLISIONS):
        out[name] = fn(np.random.default_rng(seed + 1009 * i))
    print(json.dumps(out, ensure_ascii=False, indent=1))
