#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1081 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1070 (daemon/keep-alive, lazy SciPy, source-to-
source translation, ccache, parse cache, FFT batching, pushdown, COW
snapshot, ddmin, min-max decimation, dictionary categorical, object pool,
register slots, WAL, bloom filter, inverted help index, hash-consing,
bitmap index, bit-packing, Myers Levenshtein, sweep line, HyperLogLog,
Aho-Corasick, rope, sorting network, radix sort, perfect hashing, cache
blocking, sparse-table RMQ, insort online median). No repo code is
imported; plain Python + NumPy only. None of the seven mechanisms exists
in mr.py under its name (grep 2026-12-29: no halton/fenwick/bidirectional/
beam/cuthill/suffix-array; only generic words subset/suffix).

Pre-registered verdict rules (written before any measurement):
  1. Bit-parallel big-int shift-or (string algorithms) x subset-sum /
     knapsack feasibility (IE): n=800 weights in 1..500, full reachable
     set. Incumbent: NumPy boolean DP, one shifted OR per item.
     Survive iff >= 5x faster and the reachable set is exactly equal.
  2. Bidirectional Dijkstra (pathfinding) x shortest path on a weighted
     grid 400x400, integer weights 1..10, interior source/target.
     Survive iff settled nodes <= 0.65x plain Dijkstra, wall time
     >= 1.3x faster, and distance exactly equal.
  3. Fenwick tree (competitive programming) x dynamic cumulative sums
     with point updates (inventory): n=1,000,000, 20,000 predetermined
     ops (half point updates, half range-sum queries). Incumbent: NumPy
     slice sum per query (best incumbent, not cumsum recompute).
     Fenwick build is charged. Survive iff >= 5x faster and every
     answer exactly equal (integer data).
  4. Halton quasi-Monte Carlo (finance) x Monte Carlo estimation:
     integral of exp(x+2y) over the unit square, analytic value known,
     N=4,096 points, 64 MC seeds vs 64 Cranley-Patterson shifted Halton
     sets. Survive iff median absolute error <= 0.3x MC median.
     Generation time reported, not gated.
  5. Beam search (NLP decoding) x single-machine weighted tardiness
     1||sum w_j T_j (IE scheduling): n=16, 10 seeded instances, beam
     width 200 with partial cost + per-job optimistic lower bound,
     vs ATC dispatch rule (k=2), exact optimum by subset DP as witness.
     Survive iff beam mean optimality gap <= 0.5x ATC mean gap and
     <= 3 percentage points. Runtimes reported, not gated.
  6. Reverse Cuthill-McKee ordering (FEM) x sparse matvec cache
     locality: 400x400 grid graph, node labels randomly permuted,
     CSR matvec via np.bincount (same kernel both arms, only the
     ordering differs). Ordering build reported with break-even
     iterations, not charged (preprocessing for iterative solvers).
     Survive iff bandwidth cut >= 5x and matvec >= 1.2x faster,
     results exactly equal (small-integer values).
  7. Suffix array (genomics) x repeated substring counting in a text
     corpus (help/docs search): 200,000-char text, 20,000 substring
     queries, overlapping occurrences counted. Incumbent: str.find
     loop (C scan per query). Suffix-array build (doubling + stable
     radix passes) is charged. Survive iff build+queries >= 1.5x
     faster and every count exactly equal.

Timing: interleaved ABAB repetitions, minimum reported (parallel lanes
load this machine; load noise is additive positive). Deterministic
seeds everywhere. Every arm's result is asserted equal to its
baseline/oracle before timing is trusted.
"""
import heapq
import random
import time

import numpy as np


def interleaved(fa, fb, reps=5):
    ta, tb, oa, ob = [], [], None, None
    for r in range(reps):
        arms = [(fa, ta), (fb, tb)] if r % 2 == 0 else [(fb, tb), (fa, ta)]
        for fn, acc in arms:
            t0 = time.perf_counter(); out = fn(); acc.append((time.perf_counter() - t0) * 1e3)
            if fn is fa: oa = out
            else: ob = out
    return min(ta), oa, min(tb), ob


def once(fn):
    t0 = time.perf_counter(); out = fn()
    return (time.perf_counter() - t0) * 1e3, out


# ------------------------------------------------- 1 bit-parallel subset sum
def spark1_bitset():
    rng = np.random.default_rng(1081)
    weights = rng.integers(1, 501, 800).tolist()
    total = sum(weights)

    def numpy_dp():
        reach = np.zeros(total + 1, dtype=bool)
        reach[0] = True
        for w in weights:
            reach[w:] |= reach[:-w]
        return reach

    def bitset_dp():
        bits = 1
        for w in weights:
            bits |= bits << w
        return bits

    reach = numpy_dp()
    bits = bitset_dp()
    raw = bits.to_bytes((total + 8) // 8, "little")
    unpacked = np.unpackbits(np.frombuffer(raw, dtype=np.uint8),
                              bitorder="little")[:total + 1].astype(bool)
    assert np.array_equal(reach, unpacked)
    tn, _, tb, _ = interleaved(numpy_dp, bitset_dp, 7)
    ratio = tn / tb
    print(f"1 bitset subset-sum: numpy-DP {tn:.2f} ms, big-int shift-or {tb:.3f} ms, "
          f"ratio {ratio:.1f}x, items 800, total {total:,}, reachable {int(reach.sum()):,}")
    print(f"  verdict: {'SURVIVE' if ratio >= 5 else 'DEAD'}")
    return ratio


# ------------------------------------------- 2 bidirectional Dijkstra (grid)
def spark2_bidirectional():
    rng = np.random.default_rng(2081)
    R = C = 400
    wr = rng.integers(1, 11, (R, C - 1))  # right edges
    wd = rng.integers(1, 11, (R - 1, C))  # down edges
    src = 200 * C + 80
    dst = 200 * C + 320
    INF = float("inf")

    def neighbours(u):
        i, j = divmod(u, C)
        if j + 1 < C: yield u + 1, int(wr[i, j])
        if j > 0: yield u - 1, int(wr[i, j - 1])
        if i + 1 < R: yield u + C, int(wd[i, j])
        if i > 0: yield u - C, int(wd[i - 1, j])

    def dijkstra():
        dist = [INF] * (R * C)
        dist[src] = 0
        heap = [(0, src)]
        settled = 0
        while heap:
            d, u = heapq.heappop(heap)
            if d > dist[u]:
                continue
            settled += 1
            if u == dst:
                return d, settled
            for v, w in neighbours(u):
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        raise AssertionError("unreachable")

    def bidirectional():
        dist_f = [INF] * (R * C); dist_f[src] = 0
        dist_b = [INF] * (R * C); dist_b[dst] = 0
        heap_f = [(0, src)]; heap_b = [(0, dst)]
        mu = INF
        settled = 0

        def clean(heap, dist):
            while heap and heap[0][0] > dist[heap[0][1]]:
                heapq.heappop(heap)
            return heap[0][0] if heap else INF

        while heap_f and heap_b:
            top_f = clean(heap_f, dist_f)
            top_b = clean(heap_b, dist_b)
            if top_f + top_b >= mu:
                break
            if top_f <= top_b:
                d, u = heapq.heappop(heap_f)
                if d > dist_f[u]:
                    continue
                settled += 1
                if dist_b[u] != INF:
                    mu = min(mu, d + dist_b[u])
                for v, w in neighbours(u):
                    nd = d + w
                    if nd < dist_f[v]:
                        dist_f[v] = nd
                        heapq.heappush(heap_f, (nd, v))
                    if dist_b[v] != INF:
                        mu = min(mu, nd + dist_b[v])
            else:
                d, u = heapq.heappop(heap_b)
                if d > dist_b[u]:
                    continue
                settled += 1
                if dist_f[u] != INF:
                    mu = min(mu, d + dist_f[u])
                for v, w in neighbours(u):
                    nd = d + w
                    if nd < dist_b[v]:
                        dist_b[v] = nd
                        heapq.heappush(heap_b, (nd, v))
                    if dist_f[v] != INF:
                        mu = min(mu, nd + dist_f[v])
        return mu, settled

    d_plain, s_plain = dijkstra()
    d_bi, s_bi = bidirectional()
    assert d_plain == d_bi, (d_plain, d_bi)
    tp, _, tb, _ = interleaved(dijkstra, bidirectional, 5)
    ratio = tp / tb
    settled_ratio = s_bi / s_plain
    print(f"2 bidirectional Dijkstra: plain {tp:.1f} ms settled {s_plain:,}, "
          f"bidirectional {tb:.1f} ms settled {s_bi:,} ({settled_ratio:.2f}x), "
          f"time ratio {ratio:.2f}x, distance {d_plain}")
    ok = settled_ratio <= 0.65 and ratio >= 1.3
    print(f"  verdict: {'SURVIVE' if ok else 'DEAD'}")
    return ratio


# ------------------------------------------------------- 3 Fenwick dynamic sum
def spark3_fenwick():
    rng = np.random.default_rng(3081)
    n = 1_000_000
    a0 = rng.integers(0, 101, n).astype(np.int64)
    ops = []
    for _ in range(20_000):
        if rng.random() < 0.5:
            ops.append((0, int(rng.integers(0, n)), int(rng.integers(-50, 51))))
        else:
            l = int(rng.integers(0, n - 1))
            r = int(rng.integers(l + 1, n + 1))
            ops.append((1, l, r))

    def slice_arm():
        a = a0.copy()
        out = []
        for kind, x, y in ops:
            if kind == 0:
                a[x] += y
            else:
                out.append(int(a[x:y].sum()))
        return out

    def fenwick_arm():
        # vectorised linear build, charged: tree[i] = P[i] - P[i-lowbit(i)]
        P = np.empty(n + 1, dtype=np.int64)
        P[0] = 0
        np.cumsum(a0, out=P[1:])
        idx = np.arange(1, n + 1)
        tree = np.empty(n + 1, dtype=np.int64)
        tree[0] = 0
        tree[1:] = P[idx] - P[idx - (idx & -idx)]
        t = tree.tolist()
        out = []
        for kind, x, y in ops:
            if kind == 0:
                i = x + 1
                while i <= n:
                    t[i] += y
                    i += i & -i
            else:
                s = 0
                i = y
                while i > 0:
                    s += t[i]
                    i -= i & -i
                i = x
                while i > 0:
                    s -= t[i]
                    i -= i & -i
                out.append(s)
        return out

    assert slice_arm() == fenwick_arm()
    ts, _, tf, _ = interleaved(slice_arm, fenwick_arm, 3)
    ratio = ts / tf
    nq = sum(1 for o in ops if o[0] == 1)
    print(f"3 fenwick dynamic sum: slice-sum {ts:.1f} ms, fenwick(build charged) "
          f"{tf:.1f} ms, ratio {ratio:.1f}x, n={n:,}, ops 20,000 ({nq:,} queries)")
    print(f"  verdict: {'SURVIVE' if ratio >= 5 else 'DEAD'}")
    return ratio


# ---------------------------------------------------------- 4 Halton QMC vs MC
def spark4_halton():
    N = 4096
    analytic = (np.e - 1.0) * (np.exp(2.0) - 1.0) / 2.0

    def radical_inverse(base):
        idx = np.arange(1, N + 1, dtype=np.float64)
        out = np.zeros(N)
        f = 1.0 / base
        while np.any(idx > 0):
            out += f * (idx % base)
            idx //= base
            f /= base
        return out

    t_gen, halton = once(lambda: np.column_stack(
        [radical_inverse(2), radical_inverse(3)]))

    def estimate(pts):
        return float(np.exp(pts[:, 0] + 2.0 * pts[:, 1]).mean())

    rng = np.random.default_rng(4081)
    mc_err, hal_err = [], []
    for _ in range(64):
        mc_err.append(abs(estimate(rng.random((N, 2))) - analytic))
        shift = rng.random(2)
        hal_err.append(abs(estimate((halton + shift) % 1.0) - analytic))
    mc_med = float(np.median(mc_err))
    hal_med = float(np.median(hal_err))
    ratio = hal_med / mc_med
    print(f"4 halton QMC: MC median |err| {mc_med:.5f}, shifted-Halton median "
          f"|err| {hal_med:.6f}, error ratio {ratio:.3f}x, N={N:,}, 64 trials each, "
          f"halton generation {t_gen:.2f} ms")
    print(f"  verdict: {'SURVIVE' if ratio <= 0.3 else 'DEAD'}")
    return ratio


# ------------------------------------------- 5 beam search x weighted tardiness
def spark5_beam():
    import math
    n = 16
    width = 200
    instances = []
    for s in range(10):
        r = random.Random(5081 + s)
        p = [r.randint(1, 20) for _ in range(n)]
        w = [r.randint(1, 10) for _ in range(n)]
        total = sum(p)
        d = [r.randint(int(0.3 * total), int(0.9 * total)) for _ in range(n)]
        instances.append((p, w, d))

    def optimum(p, w, d):
        size = 1 << n
        psum = [0] * size
        for mask in range(1, size):
            b = mask & -mask
            psum[mask] = psum[mask ^ b] + p[b.bit_length() - 1]
        INF = float("inf")
        dp = [INF] * size
        dp[0] = 0
        for mask in range(size):
            base = dp[mask]
            t = psum[mask]
            for j in range(n):
                if not mask >> j & 1:
                    c = base + w[j] * max(0, t + p[j] - d[j])
                    nm = mask | (1 << j)
                    if c < dp[nm]:
                        dp[nm] = c
        return dp[size - 1]

    def atc(p, w, d, k=2.0):
        remaining = set(range(n))
        t = 0
        cost = 0
        pbar = sum(p) / n
        while remaining:
            j = max(remaining, key=lambda j: (w[j] / p[j]) *
                    math.exp(-max(d[j] - p[j] - t, 0) / (k * pbar)))
            t += p[j]
            cost += w[j] * max(0, t - d[j])
            remaining.remove(j)
        return cost

    def beam(p, w, d):
        # state: (score, mask, cost, t); score = cost + optimistic LB where
        # each remaining job completes no earlier than t + p_j
        states = [(0, 0, 0, 0)]
        for _layer in range(n):
            cand = {}
            for _score, mask, cost, t in states:
                for j in range(n):
                    if mask >> j & 1:
                        continue
                    nt = t + p[j]
                    ncost = cost + w[j] * max(0, nt - d[j])
                    nmask = mask | (1 << j)
                    lb = 0
                    for m in range(n):
                        if not nmask >> m & 1:
                            late = nt + p[m] - d[m]
                            if late > 0:
                                lb += w[m] * late
                    score = ncost + lb
                    prev = cand.get(nmask)
                    if prev is None or ncost < prev[2]:
                        cand[nmask] = (score, nmask, ncost, nt)
            states = sorted(cand.values())[:width]
        return min(s[2] for s in states)

    gaps_atc, gaps_beam = [], []
    t_opt = t_atc = t_beam = 0.0
    for p, w, d in instances:
        tt, opt = once(lambda: optimum(p, w, d)); t_opt += tt
        tt, c_atc = once(lambda: atc(p, w, d)); t_atc += tt
        tt, c_beam = once(lambda: beam(p, w, d)); t_beam += tt
        assert c_atc >= opt and c_beam >= opt
        denom = opt if opt > 0 else 1
        gaps_atc.append(100.0 * (c_atc - opt) / denom)
        gaps_beam.append(100.0 * (c_beam - opt) / denom)
    mean_atc = sum(gaps_atc) / len(gaps_atc)
    mean_beam = sum(gaps_beam) / len(gaps_beam)
    print(f"5 beam scheduling: ATC mean gap {mean_atc:.2f}% (max {max(gaps_atc):.2f}%), "
          f"beam({width}) mean gap {mean_beam:.2f}% (max {max(gaps_beam):.2f}%), "
          f"n={n}, 10 instances; time/instance opt-DP {t_opt/10:.0f} ms, "
          f"ATC {t_atc/10:.2f} ms, beam {t_beam/10:.1f} ms")
    ok = mean_beam <= 0.5 * mean_atc and mean_beam <= 3.0
    print(f"  verdict: {'SURVIVE' if ok else 'DEAD'}")
    return mean_beam


# ------------------------------------------------------ 6 RCM x sparse matvec
def spark6_rcm():
    rng = np.random.default_rng(6081)
    R = C = 400
    n = R * C
    us, vs = [], []
    for i in range(R):
        for j in range(C):
            u = i * C + j
            if j + 1 < C: us.append(u); vs.append(u + 1)
            if i + 1 < R: us.append(u); vs.append(u + C)
    us = np.array(us); vs = np.array(vs)
    perm = rng.permutation(n)  # node -> permuted label
    rows = np.concatenate([perm[us], perm[vs], np.arange(n)])
    cols = np.concatenate([perm[vs], perm[us], np.arange(n)])
    order0 = np.argsort(rows, kind="stable")
    rows0, cols0 = rows[order0], cols[order0]
    bw0 = int(np.abs(rows0 - cols0).max())
    x0 = rng.integers(1, 6, n).astype(np.float64)

    def matvec(rows_, cols_, x_):
        return np.bincount(rows_, weights=x_[cols_], minlength=n)

    def build_rcm():
        adj = [[] for _ in range(n)]
        for a, b in zip(rows0.tolist(), cols0.tolist()):
            if a != b:
                adj[a].append(b)
        degree = [len(a) for a in adj]
        start = min(range(n), key=lambda u: degree[u])
        seen = [False] * n
        order = []
        queue = [start]
        seen[start] = True
        head = 0
        while head < len(queue):
            u = queue[head]; head += 1
            order.append(u)
            for v in sorted(adj[u], key=lambda v: degree[v]):
                if not seen[v]:
                    seen[v] = True
                    queue.append(v)
        assert len(order) == n
        order.reverse()  # RCM
        pos = np.empty(n, dtype=np.int64)
        pos[np.array(order)] = np.arange(n)
        r2, c2 = pos[rows0], pos[cols0]
        o = np.argsort(r2, kind="stable")
        return r2[o], c2[o], pos

    t_build, (rows1, cols1, pos) = once(build_rcm)
    bw1 = int(np.abs(rows1 - cols1).max())
    x1 = np.empty(n); x1[pos] = x0
    y0 = matvec(rows0, cols0, x0)
    y1 = matvec(rows1, cols1, x1)
    y1_back = y1[pos]  # y1[pos[u]] == y0[u], so gather by pos to map back
    assert np.array_equal(y0, y1_back)
    t0, _, t1, _ = interleaved(lambda: matvec(rows0, cols0, x0),
                               lambda: matvec(rows1, cols1, x1), 15)
    ratio = t0 / t1
    breakeven = t_build / (t0 - t1) if t0 > t1 else float("inf")
    print(f"6 RCM matvec: bandwidth {bw0:,} -> {bw1:,} ({bw0/bw1:.1f}x cut), "
          f"matvec permuted {t0:.3f} ms, RCM {t1:.3f} ms, ratio {ratio:.2f}x, "
          f"nnz {len(rows0):,}, build {t_build:.0f} ms, break-even "
          f"{breakeven:,.0f} matvecs")
    ok = bw0 / bw1 >= 5 and ratio >= 1.2
    print(f"  verdict: {'SURVIVE' if ok else 'DEAD'}")
    return ratio


# ------------------------------------------------- 7 suffix array x substring
def spark7_suffix():
    rng = random.Random(7081)
    words = ("matrix vector solver sparse dense eigen value singular "
             "gradient hessian newton iteration convergence tolerance "
             "inventory queue scheduling tardiness makespan flow shop "
             "reliability simulation variance sample estimate forecast "
             "linear program constraint objective dual primal simplex "
             "network shortest path spanning tree matching assignment "
             "regression correlation distribution quantile median mean "
             "function builtin dispatch interpreter compiler runtime").split()
    parts, length = [], 0
    while length < 200_000:
        w = rng.choice(words)
        parts.append(w)
        length += len(w) + 1
    text = " ".join(parts)[:200_000]
    n = len(text)
    queries = []
    for _ in range(20_000):
        pos = rng.randrange(0, n - 14)
        queries.append(text[pos:pos + rng.randint(9, 13)])

    def count_baseline():
        out = []
        for pat in queries:
            cnt, start = 0, 0
            while True:
                i = text.find(pat, start)
                if i < 0:
                    break
                cnt += 1
                start = i + 1
            out.append(cnt)
        return out

    def build_sa(s):
        m = len(s)
        sa = np.arange(m)
        rank = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64)
        k = 1
        while True:
            second = np.where(sa + k < m,
                              rank[np.minimum(sa + k, m - 1)] + 1, 0)
            sa = sa[np.argsort(second, kind="stable")]
            first = rank[sa]
            sa = sa[np.argsort(first, kind="stable")]
            first = rank[sa]
            second = np.where(sa + k < m,
                              rank[np.minimum(sa + k, m - 1)] + 1, 0)
            diff = np.empty(m, dtype=bool)
            diff[0] = True
            diff[1:] = (first[1:] != first[:-1]) | (second[1:] != second[:-1])
            new_rank = np.empty(m, dtype=np.int64)
            new_rank[sa] = np.cumsum(diff) - 1
            rank = new_rank
            if rank[sa[-1]] == m - 1:
                return sa
            k *= 2

    # SA correctness on a small witness before timing
    small = "banana bandana banana"
    sa_small = build_sa(small)
    assert [small[i:] for i in sa_small] == sorted(small[i:] for i in range(len(small)))

    def sa_arm():
        sa = build_sa(text)
        sa_list = sa.tolist()
        out = []
        for pat in queries:
            m = len(pat)
            lo, hi = 0, n
            while lo < hi:
                mid = (lo + hi) // 2
                if text[sa_list[mid]:sa_list[mid] + m] < pat:
                    lo = mid + 1
                else:
                    hi = mid
            left = lo
            lo, hi = left, n
            while lo < hi:
                mid = (lo + hi) // 2
                if text[sa_list[mid]:sa_list[mid] + m] <= pat:
                    lo = mid + 1
                else:
                    hi = mid
            out.append(lo - left)
        return out

    counts = count_baseline()
    assert counts == sa_arm()
    tb, _, ts, _ = interleaved(count_baseline, sa_arm, 3)
    ratio = tb / ts
    print(f"7 suffix-array substring: find-loop {tb:.1f} ms, SA build+queries "
          f"{ts:.1f} ms, ratio {ratio:.2f}x, text {n:,} chars, queries 20,000, "
          f"mean occurrences/query {sum(counts)/len(counts):.1f}")
    print(f"  verdict: {'SURVIVE' if ratio >= 1.5 else 'DEAD'}")
    return ratio


if __name__ == "__main__":
    print(f"loadavg {_os.getloadavg()}")
    spark1_bitset()
    spark2_bidirectional()
    spark3_fenwick()
    spark4_halton()
    spark5_beam()
    spark6_rcm()
    spark7_suffix()
