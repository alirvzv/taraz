#!/usr/bin/env python3
"""Step 1169 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1156 (daemon/keep-alive, lazy SciPy,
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
multigrid, HEFT, isolation forest, circuit breaker, power-of-two
choices, hedged requests, DDSketch, reverse-mode autodiff,
Wagner-Whitin, TinyLFU, coverage-guided fuzzing, Elo rating,
reservoir sampling, tabu search, Shapley attribution, LSM tree,
network coding, GP Bayesian optimisation, auction assignment,
quadtree NN, skip list, Rice coding, ant colony TSP, union-find,
BWT+MTF). Candidates Huffman, Viterbi and k-means++ were rejected
before registration because they already exist in mr.py (grep
2026-12-30). None of the seven mechanisms below exists in mr.py or
BACKLOG-fa.md under its name (grep 2026-12-30: astar/a_star/a-star,
"mo's", "randomized svd"/rsvd, ransac, merkle, sinkhorn/"optimal
transport", "differential evolution" all 0 in both). No repo code is
imported; plain Python + NumPy (+ scipy only as independent witness:
linear_sum_assignment exact optimum in 6). Three seeds are declared
up front (1169, 555002, 2468136); a collision survives iff its
criterion holds in at least two of the three seeds. Thresholds below
were written before any measurement and are not moved after.

Pre-registered verdict rules:
  1. A* search (heuristic graph search) x exact route planning on an
     obstacle grid: 120x120 grid, 20% random obstacles, start (0,0),
     goal (119,119), 8-neighbour moves (diagonal cost sqrt(2), corner
     cutting allowed, declared), octile heuristic, tie-break toward
     larger g; 20 fields per seed, solvable fields only (count
     reported). Incumbent: Dijkstra on the identical graph. Metric:
     settled-node expansions. Survives iff mean A* expansions
     <= 0.55 x mean Dijkstra expansions AND path cost equals
     Dijkstra's on every solvable field (tol 1e-9).
  2. Mo's algorithm (offline query reordering) x batch distinct-count
     range queries over a result array: n=4000 values in [0,1000),
     Q=4000 random inclusive range queries, block size
     int(n/sqrt(Q)), odd-even block ordering (declared). Incumbent:
     naive per-query scan, cost counted analytically as
     sum(r-l+1) element visits. Metric: Mo add/remove moves.
     Survives iff moves <= 0.15 x naive visits AND distinct answers
     verified exact against set() on the first 200 queries.
  3. Randomized SVD (random projection, Halko-Martinsson-Tropp) x
     low-rank approximation of a decaying-spectrum matrix: 300x300,
     singular values s_i = 10*0.92^i + 0.05 (declared spectrum, exact
     optimal rank-20 Frobenius error from the spectrum tail),
     k=20, oversampling p=10, power iterations q=2 with QR
     re-orthonormalisation; 5 trials per seed. Survives iff mean
     Frobenius error <= 1.05 x optimal rank-20 error.
  4. RANSAC (robust estimation, computer vision) x calibration-line
     fitting under gross outliers: n=300, x~U(-5,5), inliers
     y=2x+1+N(0,0.1), 40% outliers y~U(-15,15); RANSAC 200 iterations,
     2-point samples, inlier threshold |residual|<=0.3, least-squares
     refit on the best inlier set; 30 trials per seed. Incumbent:
     ordinary least squares on all points. Metric: parameter error
     sqrt((slope-2)^2+(intercept-1)^2). Survives iff mean RANSAC
     error <= 0.05 AND <= 0.10 x mean OLS error.
  5. Merkle tree (cryptographic hash tree) x incremental verification
     of a large result dataset: N=65536 leaves of 8 random bytes,
     SHA-256 leaf and internal hashes, 8 single-leaf updates per
     seed. Challenger recomputes only the 16-hash path to the root;
     incumbent full rebuild recomputes N-1=65535 internal hashes
     (leaf hashing excluded from both arms, declared). Survives iff
     path hashes <= 0.001 x rebuild hashes AND the path-updated root
     equals the full-rebuild root on every update.
  6. Sinkhorn iteration (entropic regularisation, statistical
     mechanics) x redistribution/transport planning between two
     point sets: n=50 source and 50 target points uniform in the unit
     square, uniform masses 1/n, squared-Euclidean cost,
     eps = 0.01*mean(cost) (declared scale rule), scaling iterations
     capped at 5000, stop when max marginal error <= 1e-10;
     10 trials per seed. Witness optimum: scipy
     linear_sum_assignment. Survives iff mean plan cost
     <= 1.10 x mean exact optimum AND every trial converges with
     max marginal error <= 1e-7 within the cap.
  7. Differential evolution (evolutionary computation) x multimodal
     black-box tuning: Rastrigin d=10 on [-5.12,5.12]^10, DE/rand/1/bin
     with F=0.5, CR=0.9 (declared standard constants), population 100,
     evaluation budget 6000; 5 trials per seed. Incumbent: uniform
     random search with the identical 6000-evaluation budget, best
     kept. Survives iff mean DE best <= 0.20 x mean random-search
     best AND mean DE best <= 5.0.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import hashlib
import heapq
import math

import numpy as np
from scipy.optimize import linear_sum_assignment

SEEDS = [1169, 555002, 2468136]


# 1. A* grid routing ----------------------------------------------------
def grid_search(blocked, use_heuristic):
    n = blocked.shape[0]
    start, goal = (0, 0), (n - 1, n - 1)
    dist = np.full((n, n), np.inf)
    dist[start] = 0.0
    settled = np.zeros((n, n), dtype=bool)
    expansions = 0

    def h(r, c):
        if not use_heuristic:
            return 0.0
        dr, dc = abs(goal[0] - r), abs(goal[1] - c)
        return max(dr, dc) + (math.sqrt(2.0) - 1.0) * min(dr, dc)

    heap = [(h(*start), 0.0, start)]
    while heap:
        _, neg_g, (r, c) = heapq.heappop(heap)
        g = -neg_g
        if settled[r, c] or g > dist[r, c] + 1e-12:
            continue
        settled[r, c] = True
        expansions += 1
        if (r, c) == goal:
            return g, expansions
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if not (0 <= nr < n and 0 <= nc < n) or blocked[nr, nc]:
                    continue
                ng = g + (math.sqrt(2.0) if dr and dc else 1.0)
                if ng < dist[nr, nc] - 1e-12:
                    dist[nr, nc] = ng
                    heapq.heappush(heap, (ng + h(nr, nc), -ng, (nr, nc)))
    return math.inf, expansions


def c1(rng):
    ratios, solvable, exact = [], 0, True
    for _ in range(20):
        blocked = rng.random((120, 120)) < 0.20
        blocked[0, 0] = blocked[-1, -1] = False
        cost_d, exp_d = grid_search(blocked, False)
        if math.isinf(cost_d):
            continue
        solvable += 1
        cost_a, exp_a = grid_search(blocked, True)
        exact = exact and abs(cost_a - cost_d) <= 1e-9
        ratios.append(exp_a / exp_d)
    ratio = float(np.mean(ratios)) if ratios else math.inf
    ok = solvable >= 10 and exact and ratio <= 0.55
    return ok, f"solvable={solvable}/20 exact={exact} expansion_ratio={ratio:.3f}"


# 2. Mo's algorithm ------------------------------------------------------
def c2(rng):
    n, q = 4000, 4000
    a = rng.integers(0, 1000, n)
    lo = rng.integers(0, n, q)
    hi = rng.integers(0, n, q)
    left = np.minimum(lo, hi)
    right = np.maximum(lo, hi)
    naive = int((right - left + 1).sum())
    block = max(1, int(n / math.sqrt(q)))
    order = sorted(
        range(q),
        key=lambda i: (left[i] // block,
                       right[i] if (left[i] // block) % 2 == 0 else -right[i]),
    )
    freq = np.zeros(1000, dtype=np.int64)
    cur_l, cur_r, distinct, moves = 0, -1, 0, 0
    answers = np.zeros(q, dtype=np.int64)
    a_list = a.tolist()
    for i in order:
        l, r = int(left[i]), int(right[i])
        while cur_l > l:
            cur_l -= 1
            v = a_list[cur_l]
            if freq[v] == 0:
                distinct += 1
            freq[v] += 1
            moves += 1
        while cur_r < r:
            cur_r += 1
            v = a_list[cur_r]
            if freq[v] == 0:
                distinct += 1
            freq[v] += 1
            moves += 1
        while cur_l < l:
            v = a_list[cur_l]
            freq[v] -= 1
            if freq[v] == 0:
                distinct -= 1
            cur_l += 1
            moves += 1
        while cur_r > r:
            v = a_list[cur_r]
            freq[v] -= 1
            if freq[v] == 0:
                distinct -= 1
            cur_r -= 1
            moves += 1
        answers[i] = distinct
    exact = all(
        answers[i] == len(set(a_list[int(left[i]):int(right[i]) + 1]))
        for i in range(200)
    )
    ratio = moves / naive
    ok = exact and ratio <= 0.15
    return ok, f"moves={moves} naive_visits={naive} ratio={ratio:.4f} exact200={exact}"


# 3. Randomized SVD ------------------------------------------------------
def c3(rng):
    m = 300
    k, p, qpow = 20, 10, 2
    s = 10.0 * 0.92 ** np.arange(m) + 0.05
    optimal = float(np.sqrt((s[k:] ** 2).sum()))
    errors = []
    for _ in range(5):
        u, _ = np.linalg.qr(rng.standard_normal((m, m)))
        v, _ = np.linalg.qr(rng.standard_normal((m, m)))
        a = (u * s) @ v.T
        omega = rng.standard_normal((m, k + p))
        y = a @ omega
        qq, _ = np.linalg.qr(y)
        for _ in range(qpow):
            qq, _ = np.linalg.qr(a @ (a.T @ qq))
        b = qq.T @ a
        ub, sb, vtb = np.linalg.svd(b, full_matrices=False)
        approx = qq @ ((ub[:, :k] * sb[:k]) @ vtb[:k])
        errors.append(float(np.linalg.norm(a - approx)))
    err = float(np.mean(errors))
    ratio = err / optimal
    ok = ratio <= 1.05
    return ok, f"err={err:.4f} optimal={optimal:.4f} ratio={ratio:.4f}"


# 4. RANSAC line fitting -------------------------------------------------
def c4(rng):
    errs_r, errs_o = [], []
    for _ in range(30):
        n = 300
        x = rng.uniform(-5, 5, n)
        y = 2.0 * x + 1.0 + rng.normal(0, 0.1, n)
        out = rng.random(n) < 0.40
        y[out] = rng.uniform(-15, 15, int(out.sum()))
        # OLS incumbent
        design = np.column_stack([x, np.ones(n)])
        coef_o, *_ = np.linalg.lstsq(design, y, rcond=None)
        errs_o.append(math.hypot(coef_o[0] - 2.0, coef_o[1] - 1.0))
        # RANSAC
        best_inliers, best_coef = None, None
        for _ in range(200):
            i, j = rng.integers(0, n, 2)
            if x[i] == x[j]:
                continue
            slope = (y[j] - y[i]) / (x[j] - x[i])
            intercept = y[i] - slope * x[i]
            inliers = np.abs(y - (slope * x + intercept)) <= 0.3
            if best_inliers is None or inliers.sum() > best_inliers.sum():
                best_inliers, best_coef = inliers, (slope, intercept)
        if best_inliers is not None and best_inliers.sum() >= 10:
            coef_r, *_ = np.linalg.lstsq(
                design[best_inliers], y[best_inliers], rcond=None)
        else:
            coef_r = np.array(best_coef)
        errs_r.append(math.hypot(coef_r[0] - 2.0, coef_r[1] - 1.0))
    err_r, err_o = float(np.mean(errs_r)), float(np.mean(errs_o))
    ratio = err_r / err_o
    ok = err_r <= 0.05 and ratio <= 0.10
    return ok, f"ransac_err={err_r:.4f} ols_err={err_o:.4f} ratio={ratio:.4f}"


# 5. Merkle incremental verification -------------------------------------
def merkle_root(leaf_hashes):
    level = leaf_hashes
    while len(level) > 1:
        level = [
            hashlib.sha256(level[i] + level[i + 1]).digest()
            for i in range(0, len(level), 2)
        ]
    return level[0]


def c5(rng):
    n = 65536
    raw = rng.bytes(n * 8)
    leaves = [raw[i * 8:(i + 1) * 8] for i in range(n)]
    leaf_hashes = [hashlib.sha256(leaf).digest() for leaf in leaves]
    # build full tree levels once for path updates
    levels = [leaf_hashes]
    while len(levels[-1]) > 1:
        prev = levels[-1]
        levels.append([
            hashlib.sha256(prev[i] + prev[i + 1]).digest()
            for i in range(0, len(prev), 2)
        ])
    exact = True
    path_hashes = len(levels) - 1
    for _ in range(8):
        idx = int(rng.integers(0, n))
        leaves[idx] = rng.bytes(8)
        leaf_hashes[idx] = hashlib.sha256(leaves[idx]).digest()
        levels[0][idx] = leaf_hashes[idx]
        pos = idx
        for lvl in range(len(levels) - 1):
            parent = pos // 2
            left = levels[lvl][2 * parent]
            right = levels[lvl][2 * parent + 1]
            levels[lvl + 1][parent] = hashlib.sha256(left + right).digest()
            pos = parent
        exact = exact and levels[-1][0] == merkle_root(leaf_hashes)
    ratio = path_hashes / (n - 1)
    ok = exact and ratio <= 0.001
    return ok, (f"path_hashes={path_hashes} rebuild_hashes={n - 1} "
                f"ratio={ratio:.6f} root_exact={exact}")


# 6. Sinkhorn transport ----------------------------------------------------
def c6(rng):
    n = 50
    ratios, iters, converged = [], [], True
    for _ in range(10):
        src = rng.random((n, 2))
        dst = rng.random((n, 2))
        cost = ((src[:, None, :] - dst[None, :, :]) ** 2).sum(axis=2)
        eps = 0.01 * float(cost.mean())
        kern = np.exp(-cost / eps)
        a = np.full(n, 1.0 / n)
        b = np.full(n, 1.0 / n)
        u = np.ones(n)
        v = np.ones(n)
        marg = math.inf
        it = 0
        for it in range(1, 5001):
            u = a / (kern @ v)
            v = b / (kern.T @ u)
            if it % 50 == 0:
                plan = (u[:, None] * kern) * v[None, :]
                marg = max(float(np.abs(plan.sum(axis=1) - a).max()),
                           float(np.abs(plan.sum(axis=0) - b).max()))
                if marg <= 1e-10:
                    break
        plan = (u[:, None] * kern) * v[None, :]
        marg = max(float(np.abs(plan.sum(axis=1) - a).max()),
                   float(np.abs(plan.sum(axis=0) - b).max()))
        converged = converged and marg <= 1e-7
        plan_cost = float((plan * cost).sum())
        rows, cols = linear_sum_assignment(cost)
        exact_cost = float(cost[rows, cols].sum()) / n
        ratios.append(plan_cost / exact_cost)
        iters.append(it)
    ratio = float(np.mean(ratios))
    ok = converged and ratio <= 1.10
    return ok, (f"cost_ratio={ratio:.4f} mean_iters={np.mean(iters):.0f} "
                f"converged={converged}")


# 7. Differential evolution ------------------------------------------------
def rastrigin(x):
    return 10.0 * x.shape[-1] + (x ** 2 - 10.0 * np.cos(2.0 * np.pi * x)).sum(axis=-1)


def c7(rng):
    d, pop_size, budget = 10, 100, 6000
    lo, hi = -5.12, 5.12
    best_de, best_rs = [], []
    for _ in range(5):
        pop = rng.uniform(lo, hi, (pop_size, d))
        fitness = rastrigin(pop)
        evals = pop_size
        while evals + pop_size <= budget:
            idx = np.arange(pop_size)
            r1 = rng.integers(0, pop_size, pop_size)
            r2 = rng.integers(0, pop_size, pop_size)
            r3 = rng.integers(0, pop_size, pop_size)
            mutant = np.clip(pop[r1] + 0.5 * (pop[r2] - pop[r3]), lo, hi)
            cross = rng.random((pop_size, d)) < 0.9
            jrand = rng.integers(0, d, pop_size)
            cross[idx, jrand] = True
            trial = np.where(cross, mutant, pop)
            trial_fit = rastrigin(trial)
            evals += pop_size
            better = trial_fit <= fitness
            pop[better] = trial[better]
            fitness[better] = trial_fit[better]
        best_de.append(float(fitness.min()))
        samples = rng.uniform(lo, hi, (budget, d))
        best_rs.append(float(rastrigin(samples).min()))
    de, rs = float(np.mean(best_de)), float(np.mean(best_rs))
    ratio = de / rs
    ok = ratio <= 0.20 and de <= 5.0
    return ok, f"de_best={de:.4f} random_best={rs:.4f} ratio={ratio:.4f}"


COLLISIONS = [
    ("astar-grid-routing", c1),
    ("mos-offline-queries", c2),
    ("randomized-svd", c3),
    ("ransac-line-fit", c4),
    ("merkle-incremental", c5),
    ("sinkhorn-transport", c6),
    ("differential-evolution", c7),
]

if __name__ == "__main__":
    wins = {name: 0 for name, _ in COLLISIONS}
    for seed in SEEDS:
        print(f"seed {seed}")
        for name, fn in COLLISIONS:
            rng = np.random.default_rng(seed)
            ok, detail = fn(rng)
            wins[name] += ok
            print(f"  {name}: {'PASS' if ok else 'FAIL'} {detail}", flush=True)
    print("verdicts (survives iff >=2/3 seeds):")
    for name, _ in COLLISIONS:
        print(f"  {name}: {wins[name]}/3 {'ALIVE' if wins[name] >= 2 else 'DEAD'}")
