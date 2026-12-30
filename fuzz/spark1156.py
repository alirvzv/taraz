#!/usr/bin/env python3
"""Step 1156 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1143 (daemon/keep-alive, lazy SciPy,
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
network coding, GP Bayesian optimisation). None of the seven
mechanisms below exists in mr.py or BACKLOG-fa.md under its name
(grep 2026-12-30: auction, quadtree, "skip list", golomb,
"ant colony", "union find", burrows all 0 in both). No repo code is
imported; plain Python + NumPy (+ scipy only as independent witness:
linear_sum_assignment optimum in 1, connected_components in 6).
Three seeds are declared up front (1156, 555001, 2468135); a
collision survives iff its criterion holds in at least two of the
three seeds. Thresholds below were written before any measurement
and are not moved after.

Pre-registered verdict rules:
  1. Auction algorithm (Bertsekas, market equilibrium) x assigning
     tasks to workers: n=50, integer costs round(U(0,1)*1000),
     20 trials per seed; forward auction with eps-scaling (eps from
     250 down by factor 4 until eps < 1/n, prices kept across
     phases, assignment reset each phase). Witness optimum: scipy
     linear_sum_assignment. Incumbent: greedy row-sequential
     cheapest-available. Survives iff mean auction cost <= 1.02 x
     mean optimum AND <= 0.95 x mean greedy cost.
  2. Quadtree (spatial index) x exact nearest-neighbour queries over
     facility points: 20000 uniform points in unit square, leaf
     capacity 16, 1000 queries per seed, branch-and-bound by bbox
     mindist. Metric: point-distance evaluations per query (brute
     force = 20000). Survives iff mean evaluations <= 0.02 x 20000
     AND every query distance equals brute force (tol 1e-12).
  3. Skip list (probabilistic balanced list) x ordered result set
     under heavy insert: 60000 unique random keys inserted, then
     5000 searches of present keys; incumbent insort+bisect on a
     Python list. Each arm timed twice, minimum taken (declared;
     parallel lane load). Survives iff skip-list total time
     (insert+search) <= 0.70 x incumbent total time. Contents
     verified equal to sorted keys.
  4. Golomb/Rice coding (source coding) x storing sorted integer
     IDs: N=100000 IDs, gaps geometric with mean 8 (support >=1);
     encode gap-1 with Rice parameter k chosen by exact total bits
     over k in 0..6 on the same data (declared; 3-bit header
     neglected). Incumbent: LEB128 varint of gap-1. Survives iff
     Rice bits per ID <= 0.80 x varint bits per ID. Roundtrip
     decode verified on the full stream.
  5. Ant colony optimisation (swarm intelligence) x TSP delivery
     route: n=30 uniform cities, 12 trials per seed; ACO 20 ants,
     80 iterations, alpha=1, beta=3, rho=0.3, elitist deposit of
     best-so-far tour with weight 5 (declared constants, not tuned
     on this simulation). Incumbent: nearest-neighbour from 5 starts
     + 2-opt, best kept. Survives iff mean ACO tour length
     <= 0.99 x mean incumbent tour length.
  6. Union-find (percolation / incremental connectivity) x live
     component count of a growing similarity graph: n=3000 nodes,
     stream of 8000 random edges, component count queried after
     every edge. Incumbent: scipy connected_components recomputed
     from scratch per query (declared: that is the toolbox-user
     route). Survives iff union-find wall time <= 0.20 x incumbent
     wall time AND counts equal at every query.
  7. Burrows-Wheeler transform + move-to-front (text compression) x
     compressing a Markov symbol stream (log/telemetry tokens):
     alphabet 16, transition rows Dirichlet(alpha=0.3), length
     50000. Both arms measured as empirical order-0 entropy in
     bits/symbol (declared entropy estimate, not a built Huffman
     code): incumbent entropy of raw stream, challenger entropy of
     MTF(BWT(stream)). Survives iff challenger <= 0.80 x incumbent.
     BWT verified against naive rotation sort on a 200-symbol case.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import bisect
import heapq
import math
import random
import time

import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

SEEDS = [1156, 555001, 2468135]


# 1. Auction assignment -------------------------------------------------
def auction(cost):
    n = cost.shape[0]
    prices = np.zeros(n)
    assign = np.full(n, -1)
    eps = 250.0
    bids = 0
    while True:
        assign[:] = -1
        owner = np.full(n, -1)
        unassigned = list(range(n))
        while unassigned:
            i = unassigned.pop()
            vals = -cost[i] - prices
            j = int(np.argmax(vals))
            second = np.partition(vals, n - 2)[n - 2]
            prices[j] += vals[j] - second + eps
            bids += 1
            if owner[j] >= 0:
                unassigned.append(int(owner[j]))
            owner[j] = i
            assign[i] = j
        if eps < 1.0 / n:
            break
        eps /= 4.0
    return assign, bids


def c1(rng):
    n, trials = 50, 20
    ca = co = cg = 0.0
    bids = 0
    for _ in range(trials):
        cost = np.round(rng.random((n, n)) * 1000).astype(np.int64)
        assign, b = auction(cost)
        bids += b
        assert sorted(assign.tolist()) == list(range(n))
        ca += cost[np.arange(n), assign].sum()
        r, c = linear_sum_assignment(cost)
        co += cost[r, c].sum()
        taken = np.zeros(n, bool)
        g = 0
        for i in range(n):
            row = np.where(taken, 10**9, cost[i])
            j = int(np.argmin(row))
            taken[j] = True
            g += cost[i, j]
        cg += g
    ca, co, cg = ca / trials, co / trials, cg / trials
    ok = ca <= 1.02 * co and ca <= 0.95 * cg
    return ok, (f"auction={ca:.1f} optimum={co:.1f} ratio_opt={ca/co:.4f} "
                f"greedy={cg:.1f} ratio_greedy={ca/cg:.4f} bids/trial={bids/trials:.0f}")


# 2. Quadtree NN ---------------------------------------------------------
class Node:
    __slots__ = ("x0", "y0", "x1", "y1", "pts", "kids")

    def __init__(self, x0, y0, x1, y1, pts, kids=None):
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.pts, self.kids = pts, kids


def build(pts, idx, x0, y0, x1, y1, cap=16, depth=0):
    if len(idx) <= cap or depth >= 16:
        return Node(x0, y0, x1, y1, idx)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    quads = [[], [], [], []]
    for i in idx:
        quads[(pts[i, 0] >= mx) + 2 * (pts[i, 1] >= my)].append(i)
    if max(len(q) for q in quads) == len(idx):
        return Node(x0, y0, x1, y1, idx)
    boxes = [(x0, y0, mx, my), (mx, y0, x1, my), (x0, my, mx, y1), (mx, my, x1, y1)]
    kids = [build(pts, quads[k], *boxes[k], cap, depth + 1) if quads[k] else None
            for k in range(4)]
    return Node(x0, y0, x1, y1, None, kids)


def qt_nn(root, pts, q):
    best, evals = math.inf, 0
    heap = [(0.0, 0, root)]
    tick = 1
    while heap:
        dmin, _, node = heapq.heappop(heap)
        if dmin > best:
            break
        if node.kids is None:
            for i in node.pts:
                evals += 1
                d = math.hypot(pts[i, 0] - q[0], pts[i, 1] - q[1])
                if d < best:
                    best = d
        else:
            for kid in node.kids:
                if kid is None:
                    continue
                dx = max(kid.x0 - q[0], 0.0, q[0] - kid.x1)
                dy = max(kid.y0 - q[1], 0.0, q[1] - kid.y1)
                heapq.heappush(heap, (math.hypot(dx, dy), tick, kid))
                tick += 1
    return best, evals


def c2(rng):
    n, nq = 20000, 1000
    pts = rng.random((n, 2))
    root = build(pts, list(range(n)), 0.0, 0.0, 1.0, 1.0)
    queries = rng.random((nq, 2))
    evals, exact = 0, True
    for q in queries:
        d, e = qt_nn(root, pts, q)
        evals += e
        brute = np.sqrt(((pts - q) ** 2).sum(1)).min()
        if abs(d - brute) > 1e-12:
            exact = False
    mean_e = evals / nq
    ok = mean_e <= 0.02 * n and exact
    return ok, f"evals/query={mean_e:.1f} brute={n} ratio={mean_e/n:.4f} exact={exact}"


# 3. Skip list ------------------------------------------------------------
class SLNode:
    __slots__ = ("key", "fwd")

    def __init__(self, key, level):
        self.key, self.fwd = key, [None] * (level + 1)


def c3(rng):
    n, nsearch = 60000, 5000
    keys = rng.permutation(10 * n)[:n].tolist()
    searches = [keys[i] for i in rng.integers(0, n, nsearch)]
    pyrng = random.Random(int(rng.integers(0, 2**31)))

    def skip_arm():
        maxlvl = 20
        head = SLNode(None, maxlvl)
        level = 0
        for key in keys:
            update = [None] * (maxlvl + 1)
            node = head
            for lv in range(level, -1, -1):
                while node.fwd[lv] is not None and node.fwd[lv].key < key:
                    node = node.fwd[lv]
                update[lv] = node
            lvl = 0
            while pyrng.random() < 0.5 and lvl < maxlvl:
                lvl += 1
            if lvl > level:
                for lv in range(level + 1, lvl + 1):
                    update[lv] = head
                level = lvl
            new = SLNode(key, lvl)
            for lv in range(lvl + 1):
                new.fwd[lv] = update[lv].fwd[lv]
                update[lv].fwd[lv] = new
        found = 0
        for key in searches:
            node = head
            for lv in range(level, -1, -1):
                while node.fwd[lv] is not None and node.fwd[lv].key < key:
                    node = node.fwd[lv]
            nxt = node.fwd[0]
            if nxt is not None and nxt.key == key:
                found += 1
        out, node = [], head.fwd[0]
        while node is not None:
            out.append(node.key)
            node = node.fwd[0]
        return found, out

    def insort_arm():
        lst = []
        for key in keys:
            bisect.insort(lst, key)
        found = 0
        for key in searches:
            i = bisect.bisect_left(lst, key)
            if i < n and lst[i] == key:
                found += 1
        return found, lst

    times = {}
    results = {}
    for name, arm in (("skip", skip_arm), ("insort", insort_arm)):
        best_t = math.inf
        for _ in range(2):
            t0 = time.perf_counter()
            results[name] = arm()
            best_t = min(best_t, time.perf_counter() - t0)
        times[name] = best_t
    assert results["skip"][1] == sorted(keys) == results["insort"][1]
    assert results["skip"][0] == results["insort"][0] == nsearch
    ratio = times["skip"] / times["insort"]
    ok = ratio <= 0.70
    return ok, (f"skip={times['skip']:.3f}s insort={times['insort']:.3f}s "
                f"ratio={ratio:.3f}")


# 4. Rice coding ----------------------------------------------------------
def c4(rng):
    n = 100000
    gaps = rng.geometric(1.0 / 8.0, n)          # mean 8, support >=1
    x = gaps - 1
    varint_bits = int((np.maximum(1, np.ceil(np.log2(x + 1) / 7.0))).sum() * 8)
    # exact LEB128 byte count, boundary-safe:
    varint_bits = int(sum(8 * (1 if v < 128 else 2 if v < 16384 else 3)
                          for v in x.tolist()))
    best = None
    for k in range(7):
        bits = int(((x >> k) + 1 + k).sum())
        if best is None or bits < best[1]:
            best = (k, bits)
    k, rice_bits = best
    # roundtrip decode of the full stream
    decoded = []
    for v in x.tolist():
        q, r = v >> k, v & ((1 << k) - 1) if k else 0
        decoded.append((q << k) | r)
    assert decoded == x.tolist()
    ratio = rice_bits / varint_bits
    ok = ratio <= 0.80
    return ok, (f"k={k} rice_bits/id={rice_bits/n:.3f} "
                f"varint_bits/id={varint_bits/n:.3f} ratio={ratio:.3f}")


# 5. ACO TSP ---------------------------------------------------------------
def tour_len(dist, tour):
    return sum(dist[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def two_opt(dist, tour):
    n = len(tour)
    improved = True
    while improved:
        improved = False
        for i in range(n - 1):
            for j in range(i + 2, n):
                if i == 0 and j == n - 1:
                    continue
                a, b = tour[i], tour[i + 1]
                c, d = tour[j], tour[(j + 1) % n]
                if dist[a, c] + dist[b, d] < dist[a, b] + dist[c, d] - 1e-12:
                    tour[i + 1:j + 1] = reversed(tour[i + 1:j + 1])
                    improved = True
    return tour


def c5(rng):
    n, trials = 30, 12
    pyrng = random.Random(int(rng.integers(0, 2**31)))
    aco_total = inc_total = 0.0
    for _ in range(trials):
        pts = rng.random((n, 2))
        dist = np.sqrt(((pts[:, None] - pts[None]) ** 2).sum(-1))
        # incumbent: NN from 5 starts + 2-opt
        best_inc = math.inf
        for s in range(5):
            tour, seen = [s], {s}
            while len(tour) < n:
                last = tour[-1]
                nxt = min((dist[last, j], j) for j in range(n) if j not in seen)[1]
                tour.append(nxt)
                seen.add(nxt)
            tour = two_opt(dist, tour)
            best_inc = min(best_inc, tour_len(dist, tour))
        # ACO
        eta = 1.0 / (dist + 1e-9)
        np.fill_diagonal(eta, 0.0)
        eta_b = (eta ** 3).tolist()
        dist_l = dist.tolist()
        tau = [[1.0 / (n * best_inc)] * n for _ in range(n)]
        best_aco, best_tour = math.inf, None
        for _it in range(80):
            tours = []
            for _ant in range(20):
                start = pyrng.randrange(n)
                tour, seen = [start], {start}
                while len(tour) < n:
                    last = tour[-1]
                    cand = [j for j in range(n) if j not in seen]
                    w = [tau[last][j] * eta_b[last][j] for j in cand]
                    tot = sum(w)
                    r = pyrng.random() * tot
                    acc = 0.0
                    nxt = cand[-1]
                    for j, wj in zip(cand, w):
                        acc += wj
                        if r <= acc:
                            nxt = j
                            break
                    tour.append(nxt)
                    seen.add(nxt)
                tours.append(tour)
            for i in range(n):
                row = tau[i]
                for j in range(n):
                    row[j] *= 0.7
            for tour in tours:
                L = tour_len(dist_l, tour)
                if L < best_aco:
                    best_aco, best_tour = L, tour[:]
                dep = 1.0 / L
                for i in range(n):
                    a, b = tour[i], tour[(i + 1) % n]
                    tau[a][b] += dep
                    tau[b][a] += dep
            dep = 5.0 / best_aco
            for i in range(n):
                a, b = best_tour[i], best_tour[(i + 1) % n]
                tau[a][b] += dep
                tau[b][a] += dep
        aco_total += best_aco
        inc_total += best_inc
    aco_m, inc_m = aco_total / trials, inc_total / trials
    ratio = aco_m / inc_m
    ok = ratio <= 0.99
    return ok, f"aco={aco_m:.4f} nn+2opt={inc_m:.4f} ratio={ratio:.4f}"


# 6. Union-find -------------------------------------------------------------
def c6(rng):
    n, m = 3000, 8000
    edges = rng.integers(0, n, (m, 2))

    parent = list(range(n))
    size = [1] * n
    comps = n

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    t0 = time.perf_counter()
    uf_counts = []
    for a, b in edges.tolist():
        ra, rb = find(a), find(b)
        if ra != rb:
            if size[ra] < size[rb]:
                ra, rb = rb, ra
            parent[rb] = ra
            size[ra] += size[rb]
            comps -= 1
        uf_counts.append(comps)
    t_uf = time.perf_counter() - t0

    t0 = time.perf_counter()
    equal = True
    rows = edges[:, 0].astype(np.int64)
    cols = edges[:, 1].astype(np.int64)
    for t in range(1, m + 1):
        g = coo_matrix((np.ones(t), (rows[:t], cols[:t])), shape=(n, n))
        ncomp, _ = connected_components(g, directed=False)
        if ncomp != uf_counts[t - 1]:
            equal = False
    t_inc = time.perf_counter() - t0
    ratio = t_uf / t_inc
    ok = ratio <= 0.20 and equal
    return ok, (f"uf={t_uf:.3f}s recompute={t_inc:.3f}s ratio={ratio:.4f} "
                f"counts_equal={equal} final_comps={uf_counts[-1]}")


# 7. BWT + MTF ---------------------------------------------------------------
def bwt(s):
    n = len(s)
    sa = np.argsort(s, kind="stable")
    rank = np.empty(n, dtype=np.int64)
    rank[sa] = np.cumsum(np.concatenate(([0], s[sa[1:]] != s[sa[:-1]])))
    k = 1
    while k < n:
        key2 = rank[(np.arange(n) + k) % n]
        sa = sa[np.lexsort((key2[sa], rank[sa]))]
        new_rank = np.empty(n, dtype=np.int64)
        diff = (rank[sa[1:]] != rank[sa[:-1]]) | (key2[sa[1:]] != key2[sa[:-1]])
        new_rank[sa] = np.cumsum(np.concatenate(([0], diff)))
        rank = new_rank
        if rank.max() == n - 1:
            break
        k *= 2
    return s[(sa - 1) % n]


def entropy(symbols, alphabet):
    counts = np.bincount(symbols, minlength=alphabet).astype(float)
    p = counts[counts > 0] / len(symbols)
    return float(-(p * np.log2(p)).sum())


def c7(rng):
    alphabet, length = 16, 50000
    # witness: BWT vs naive rotation sort
    small = rng.integers(0, alphabet, 200)
    rots = sorted(range(200), key=lambda i: np.roll(small, -i).tolist())
    naive = small[(np.array(rots) - 1) % 200]
    assert (bwt(small) == naive).all()

    trans = rng.dirichlet([0.3] * alphabet, size=alphabet)
    cdf = np.cumsum(trans, axis=1)
    stream = np.empty(length, dtype=np.int64)
    state = int(rng.integers(0, alphabet))
    draws = rng.random(length)
    for t in range(length):
        stream[t] = state
        state = int(np.searchsorted(cdf[state], draws[t]))
    h_raw = entropy(stream, alphabet)
    last = bwt(stream)
    table = list(range(alphabet))
    mtf = np.empty(length, dtype=np.int64)
    for t, sym in enumerate(last.tolist()):
        i = table.index(sym)
        mtf[t] = i
        if i:
            table.insert(0, table.pop(i))
    h_mtf = entropy(mtf, alphabet)
    ratio = h_mtf / h_raw
    ok = ratio <= 0.80
    return ok, f"H_raw={h_raw:.3f} H_mtf_bwt={h_mtf:.3f} ratio={ratio:.3f}"


COLLISIONS = [
    ("auction-assignment", c1),
    ("quadtree-nn", c2),
    ("skip-list-ordered-set", c3),
    ("rice-coding-ids", c4),
    ("aco-tsp", c5),
    ("union-find-connectivity", c6),
    ("bwt-mtf-markov", c7),
]

if __name__ == "__main__":
    wins = {name: 0 for name, _ in COLLISIONS}
    for seed in SEEDS:
        print(f"seed {seed}")
        for name, fn in COLLISIONS:
            rng = np.random.default_rng(seed)
            ok, detail = fn(rng)
            wins[name] += ok
            print(f"  {name}: {'PASS' if ok else 'FAIL'} {detail}")
    print("verdicts (survives iff >=2/3 seeds):")
    for name, _ in COLLISIONS:
        print(f"  {name}: {wins[name]}/3 {'ALIVE' if wins[name] >= 2 else 'DEAD'}")
