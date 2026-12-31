#!/usr/bin/env python3
"""Step 1267 spark lane: seven NEW cross-domain collisions aimed at
Taraz's measured gaps (interpreter dispatch and struct field access,
image-processing compatibility from fuzz1257, IE toolbox depth,
real-script numerical fidelity, agent/usage discoverability),
simulated cheaply.

Not repeats of sparks 1060-1253 (excluded-mechanism lists are in the
earlier spark notes; step 1253's seven were bloom filter, copy-on-
write snapshot, delta debugging, front coding, tf-idf, kingman,
branch predictor). None of the seven mechanisms exists in mr.py or
BACKLOG-fa.md under its name (grep -w 2026-12-30: kahan, count-min,
splay, moore-hodgson, dsatur, winograd, "importance sampling" all
0 in both; mr.py untouched). No repo code is imported; plain Python
+ NumPy only, with exact witnesses inside the script. Three seeds
are declared up front (1267, 12671, 126717); a collision survives
iff its criterion holds in at least two of the three seeds.
Thresholds below were written before any measurement and are not
moved after. All seven arms are deterministic counts/objectives
under the declared seeds (no wall clock), so verdicts reproduce
exactly.

Pre-registered verdict rules:
  1. Kahan compensated summation (numerical analysis) x interpreter
     sum fidelity on ill-conditioned input: sequence is one large
     term 10^k (k drawn per seed in {15,16,17}), then 100000 small
     terms uniform in [0.5, 1.5], then the negated large term
     (declared adversarial order). Exact witness: math.fsum.
     Incumbent: naive left-to-right float summation. Collision arm:
     Kahan compensation. Survives iff naive absolute error > 0 and
     Kahan absolute error / naive absolute error <= 0.01.
  2. Count-Min Sketch (streaming algorithms) x hot-builtin profiling
     for dispatch optimization: stream of N=200000 builtin calls
     over D=7377 builtins (the current builtin count) with Zipf
     exponent 1.1 popularity (declared regime). Incumbent: exact
     8-byte counter per builtin. Collision arm: Count-Min Sketch,
     width 1024, depth 5, 4-byte counters, splitmix hashing
     (declared). Survives iff sketch bytes / exact bytes <= 0.40,
     recall of the true top-50 hot builtins in the estimated
     top-50 >= 0.85, and mean relative overestimate on the true
     top-50 <= 0.10.
  3. Splay tree (self-adjusting data structures) x struct field
     lookup under locality: 1024 fields, 30000 accesses drawn Zipf
     exponent 1.2 over a per-seed shuffled field ranking (declared
     locality regime). Incumbent: binary search over the sorted
     field table, comparisons counted. Collision arm: splay tree
     starting from the same balanced shape, node visits counted,
     inorder sequence verified sorted at the end. Survives iff
     splay comparisons / binary-search comparisons <= 0.70 and the
     inorder witness holds.
  4. Moore-Hodgson algorithm (scheduling theory) x IE toolbox
     single-machine tardy-job minimization: n=200 jobs, processing
     times uniform integers 1..49, due dates uniform in
     [0.2, 0.8] * total processing time (declared tight regime).
     Incumbent: earliest-due-date order, tardy jobs counted in
     place. Collision arm: Moore-Hodgson (EDD scan, drop the
     longest job whenever a due date is missed). Exact witness: on
     a separate n=14 instance per seed, brute-force subset search
     must confirm Moore-Hodgson attains the maximum on-time count.
     Survives iff tardy ratio (Moore-Hodgson / EDD) <= 0.80 and
     the brute-force witness holds.
  5. DSATUR coloring (graph theory) x conflict-graph coloring for
     parallel lane/test-shard assignment: random graph G(140, 0.07)
     (declared regime). Incumbent: largest-first greedy coloring
     (degree-descending order). Collision arm: DSATUR (max
     saturation, degree tie-break). Both colorings verified proper
     edge by edge. Survives iff DSATUR colors / greedy colors
     <= 0.95 and both colorings are proper.
  6. Winograd F(2,3) convolution (CNN / signal processing) x image
     filtering compatibility surface: 1-D valid convolution, kernel
     length 3, T=2000 tiles producing 4000 outputs from 4002 normal
     inputs, normal kernel. Incumbent: direct convolution, 6
     multiplications per 2 outputs (counted; additions not counted
     in either arm, declared). Collision arm: Winograd F(2,3),
     4 multiplications per tile, actually executed tile by tile.
     Exact witness: NumPy direct convolution. Survives iff counted
     multiplication ratio <= 0.75 and max absolute error vs the
     witness <= 1e-9.
  7. Importance sampling (rare-event simulation) x IE reliability
     estimation: estimate p = P(Z > 4) for standard normal Z, exact
     witness 0.5 * erfc(4 / sqrt(2)). N=200000 samples in both arms.
     Incumbent: crude Monte Carlo. Collision arm: mean-shift
     importance sampling from N(4, 1) with likelihood-ratio weights
     exp(-4x + 8). Survives iff importance-sampling relative error
     vs the exact witness <= 0.05.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import heapq
import itertools
import math

import numpy as np

SEEDS = [1267, 12671, 126717]


def c1(rng):
    k = int(rng.integers(15, 18))
    big = float(10 ** k)
    smalls = rng.uniform(0.5, 1.5, size=100000)
    values = [big] + [float(x) for x in smalls] + [-big]
    exact = math.fsum(values)
    naive = 0.0
    for x in values:
        naive += x
    total, comp = 0.0, 0.0
    for x in values:
        y = x - comp
        t = total + y
        comp = (t - total) - y
        total = t
    naive_err = abs(naive - exact)
    kahan_err = abs(total - exact)
    ratio = kahan_err / naive_err if naive_err > 0 else float("inf")
    return (naive_err > 0 and ratio <= 0.01,
            {"k": k, "exact": exact, "naive_err": naive_err,
             "kahan_err": kahan_err, "ratio": ratio})


def _splitmix(x):
    x = (x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
    x = ((x ^ (x >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
    x = ((x ^ (x >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
    return x ^ (x >> 31)


def c2(rng):
    D, N, width, depth, top = 7377, 200000, 1024, 5, 50
    weights = 1.0 / np.arange(1, D + 1) ** 1.1
    weights /= weights.sum()
    stream = rng.choice(D, size=N, p=weights)
    exact_counts = np.bincount(stream, minlength=D).astype(np.int64)
    estimates = np.full(D, np.iinfo(np.int64).max, dtype=np.int64)
    for row in range(depth):
        hashed = np.array([_splitmix(int(i) * 0x100000001B3 + row * 0x9E3779B1)
                           % width for i in range(D)])
        counters = np.bincount(hashed, weights=exact_counts,
                               minlength=width).astype(np.int64)
        estimates = np.minimum(estimates, counters[hashed])
    true_top = set(np.argsort(-exact_counts)[:top].tolist())
    est_top = set(np.argsort(-estimates)[:top].tolist())
    recall = len(true_top & est_top) / top
    over = float(np.mean([(estimates[i] - exact_counts[i]) / exact_counts[i]
                          for i in true_top]))
    byte_ratio = (width * depth * 4) / (D * 8)
    return (byte_ratio <= 0.40 and recall >= 0.85 and over <= 0.10,
            {"byte_ratio": byte_ratio, "top50_recall": recall,
             "mean_rel_overestimate": over})


class _Node:
    __slots__ = ("key", "left", "right", "parent")

    def __init__(self, key):
        self.key = key
        self.left = self.right = self.parent = None


def _build_balanced(keys):
    if not keys:
        return None
    mid = len(keys) // 2
    node = _Node(keys[mid])
    node.left = _build_balanced(keys[:mid])
    node.right = _build_balanced(keys[mid + 1:])
    if node.left:
        node.left.parent = node
    if node.right:
        node.right.parent = node
    return node


def _rotate(node):
    parent, grand = node.parent, node.parent.parent
    if parent.left is node:
        parent.left, node.right = node.right, parent
        if parent.left:
            parent.left.parent = parent
    else:
        parent.right, node.left = node.left, parent
        if parent.right:
            parent.right.parent = parent
    parent.parent = node
    node.parent = grand
    if grand:
        if grand.left is parent:
            grand.left = node
        else:
            grand.right = node
    return node


def _splay(root, key):
    node, visits = root, 0
    while node.key != key:
        visits += 1
        node = node.left if key < node.key else node.right
    visits += 1
    while node.parent is not None:
        parent = node.parent
        if parent.parent is None:
            _rotate(node)
        elif (parent.left is node) == (parent.parent.left is parent):
            _rotate(parent)
            _rotate(node)
        else:
            _rotate(node)
            _rotate(node)
    return node, visits


def c3(rng):
    fields, accesses = 1024, 30000
    ranking = rng.permutation(fields)  # ranking[rank] = field id
    weights = 1.0 / np.arange(1, fields + 1) ** 1.2
    weights /= weights.sum()
    ranks = rng.choice(fields, size=accesses, p=weights)
    keys = [int(ranking[r]) for r in ranks]
    sorted_fields = list(range(fields))
    binary_comps = 0
    for key in keys:
        lo, hi = 0, fields - 1
        while True:
            binary_comps += 1
            mid = (lo + hi) // 2
            if sorted_fields[mid] == key:
                break
            if key < sorted_fields[mid]:
                hi = mid - 1
            else:
                lo = mid + 1
    root = _build_balanced(sorted_fields)
    splay_comps = 0
    for key in keys:
        root, visits = _splay(root, key)
        splay_comps += visits
    inorder, stack, node = [], [], root
    while stack or node:
        while node:
            stack.append(node)
            node = node.left
        node = stack.pop()
        inorder.append(node.key)
        node = node.right
    ratio = splay_comps / binary_comps
    return (ratio <= 0.70 and inorder == sorted_fields,
            {"ratio": ratio, "splay_comps": splay_comps,
             "binary_comps": binary_comps,
             "inorder_ok": inorder == sorted_fields})


def _moore_hodgson(p, d):
    order = sorted(range(len(p)), key=lambda i: d[i])
    heap, clock, tardy = [], 0.0, 0
    for i in order:
        heapq.heappush(heap, -p[i])
        clock += p[i]
        if clock > d[i]:
            clock += heapq.heappop(heap)  # drop longest (stored negated)
            tardy += 1
    return tardy


def c4(rng):
    n = 200
    p = rng.integers(1, 50, size=n).astype(float)
    d = rng.uniform(0.2, 0.8, size=n) * p.sum()
    order = sorted(range(n), key=lambda i: d[i])
    clock, edd_tardy = 0.0, 0
    for i in order:
        clock += p[i]
        if clock > d[i]:
            edd_tardy += 1
    mh_tardy = _moore_hodgson(p, d)
    # exact witness on a small instance: brute-force max on-time subset
    m = 14
    ps = rng.integers(1, 50, size=m).astype(float)
    ds = rng.uniform(0.2, 0.8, size=m) * ps.sum()
    best_on_time = 0
    for r in range(m + 1):
        for subset in itertools.combinations(range(m), r):
            clock, feasible = 0.0, True
            for i in sorted(subset, key=lambda i: ds[i]):
                clock += ps[i]
                if clock > ds[i]:
                    feasible = False
                    break
            if feasible:
                best_on_time = max(best_on_time, r)
    witness = (m - _moore_hodgson(ps, ds)) == best_on_time
    ratio = mh_tardy / edd_tardy
    return (ratio <= 0.80 and witness,
            {"ratio": ratio, "mh_tardy": mh_tardy, "edd_tardy": edd_tardy,
             "brute_force_witness": witness})


def c5(rng):
    n, prob = 140, 0.07
    upper = np.triu(rng.random((n, n)) < prob, k=1)
    adjacency = [set(np.flatnonzero(upper[i] | upper[:, i]).tolist())
                 for i in range(n)]
    degree = [len(a) for a in adjacency]

    def proper(color):
        return all(color[i] != color[j]
                   for i in range(n) for j in adjacency[i] if j > i)

    greedy_color = [-1] * n
    for v in sorted(range(n), key=lambda v: -degree[v]):
        used = {greedy_color[u] for u in adjacency[v] if greedy_color[u] >= 0}
        c = 0
        while c in used:
            c += 1
        greedy_color[v] = c
    dsatur_color = [-1] * n
    saturation = [set() for _ in range(n)]
    for _ in range(n):
        v = max((v for v in range(n) if dsatur_color[v] < 0),
                key=lambda v: (len(saturation[v]), degree[v]))
        c = 0
        while c in saturation[v]:
            c += 1
        dsatur_color[v] = c
        for u in adjacency[v]:
            saturation[u].add(c)
    greedy_colors = max(greedy_color) + 1
    dsatur_colors = max(dsatur_color) + 1
    ratio = dsatur_colors / greedy_colors
    return (ratio <= 0.95 and proper(greedy_color) and proper(dsatur_color),
            {"ratio": ratio, "dsatur_colors": dsatur_colors,
             "greedy_colors": greedy_colors,
             "proper": proper(greedy_color) and proper(dsatur_color)})


def c6(rng):
    tiles = 2000
    signal = rng.standard_normal(2 * tiles + 2)
    kernel = rng.standard_normal(3)
    # valid cross-correlation form: out[i] = sum_j signal[i+j] * kernel[j]
    witness = np.array([signal[i:i + 3] @ kernel
                        for i in range(2 * tiles)])
    g0, g1, g2 = kernel
    transformed_kernel = [g0, 0.5 * (g0 + g1 + g2),
                          0.5 * (g0 - g1 + g2), g2]
    out = np.empty(2 * tiles)
    multiplications = 0
    for t in range(tiles):
        d0, d1, d2, d3 = signal[2 * t:2 * t + 4]
        data = [d0 - d2, d1 + d2, -d1 + d2, d3 - d1]
        m = [data[i] * transformed_kernel[i] for i in range(4)]
        multiplications += 4
        out[2 * t] = m[0] + m[1] + m[2]
        out[2 * t + 1] = m[1] - m[2] + m[3]
    direct_multiplications = 6 * tiles
    ratio = multiplications / direct_multiplications
    max_err = float(np.max(np.abs(out - witness)))
    return (ratio <= 0.75 and max_err <= 1e-9,
            {"ratio": ratio, "multiplications": multiplications,
             "direct_multiplications": direct_multiplications,
             "max_err": max_err})


def c7(rng):
    n, threshold = 200000, 4.0
    exact = 0.5 * math.erfc(threshold / math.sqrt(2))
    crude_hits = int(np.sum(rng.standard_normal(n) > threshold))
    crude = crude_hits / n
    shifted = rng.standard_normal(n) + threshold
    weights = np.where(shifted > threshold,
                       np.exp(-threshold * shifted + threshold ** 2 / 2),
                       0.0)
    estimate = float(np.mean(weights))
    rel_err = abs(estimate - exact) / exact
    crude_rel_err = abs(crude - exact) / exact
    return (rel_err <= 0.05,
            {"exact_p": exact, "is_estimate": estimate,
             "rel_err": rel_err, "crude_hits": crude_hits,
             "crude_rel_err": crude_rel_err})


COLLISIONS = [c1, c2, c3, c4, c5, c6, c7]
NAMES = ["kahan compensated summation", "count-min hot-builtin profile",
         "splay field lookup", "moore-hodgson tardy jobs",
         "dsatur conflict coloring", "winograd convolution",
         "importance-sampling rare event"]


def main():
    for name, fn in zip(NAMES, COLLISIONS):
        wins, details = 0, []
        for seed in SEEDS:
            ok, info = fn(np.random.default_rng(seed))
            wins += int(ok)
            details.append(info)
        verdict = "SURVIVES" if wins >= 2 else "DEAD"
        print(f"{name}: {verdict} ({wins}/3 seeds)")
        for seed, info in zip(SEEDS, details):
            print(f"  seed {seed}: {info}")


if __name__ == "__main__":
    main()
