#!/usr/bin/env python3
"""Step 1182 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1169 (the full excluded-mechanism list is in
the spark1169.py header, plus its seven: A*, Mo's algorithm, randomized
SVD, RANSAC, Merkle tree, Sinkhorn, differential evolution). Candidate
conformal prediction was rejected before registration because
conformalArray already exists in mr.py, and EWMA because ewma already
exists there (grep 2026-12-30). None of the seven mechanisms below
exists in mr.py or BACKLOG-fa.md under its name (grep 2026-12-30:
barnes, minhash, srpt / "shortest remaining", gale, shapley,
"stable marriage", christofides, hnsw, navigable, cuped all 0 in
both). No repo code is imported; plain Python + NumPy only, with exact
brute-force / analytic witnesses inside the script. Three seeds are
declared up front (1182, 771203, 3141592); a collision survives iff
its criterion holds in at least two of the three seeds. Thresholds
below were written before any measurement and are not moved after.

Pre-registered verdict rules:
  1. Barnes-Hut quadtree (astrophysics N-body) x all-pairs force /
     layout computation: N=1500 points uniform in the unit square,
     unit masses, softening eps=0.01 in BOTH arms (declared), opening
     angle theta=0.5; 3 trials per seed. Incumbent/witness: direct
     O(N^2) force. Metrics: mean node interactions per particle and
     RMS relative force error ||F_bh-F_direct||_rms/||F_direct||_rms.
     Survives iff interactions <= 0.20*(N-1) AND rel. error <= 0.02
     (means over trials).
  2. MinHash (sketching, web dedup) x near-duplicate detection over
     help/article token sets: 200 set pairs per seed, |A|=|B|=500
     elements from a universe of 100000, constructed overlap giving
     true Jaccard spread over roughly [0.1,0.9] (exact Jaccard is the
     witness), signature length k=128 universal hash functions
     (a*x+b in uint64 overflow arithmetic, declared). Survives iff
     mean |J_est-J_true| <= 0.045 AND 90th percentile <= 0.09.
  3. SRPT preemptive scheduling (queueing theory) x heavy-tailed job
     / request handling: Poisson arrivals lambda=0.8, Pareto(alpha=
     1.5, x_m=1/3) service with mean 1 (rho=0.8), n=20000 jobs,
     4 trials per seed; responses of the first 2000 jobs discarded as
     warm-up in both arms (declared). Incumbent: FCFS on the identical
     arrival/service stream. Metric: mean response time. Survives iff
     mean SRPT response <= 0.50 x mean FCFS response.
  4. Gale-Shapley deferred acceptance (matching markets) x worker /
     shift assignment with two-sided preferences: n=60 per side,
     uniform random strict preferences both sides, proposers propose;
     20 trials per seed. Witness: exhaustive blocking-pair check.
     Survives iff 0 blocking pairs in every trial AND mean proposer
     rank (1-based) <= 0.65 x mean receiver rank.
  5. Christofides algorithm (approximation algorithms) x delivery /
     inspection routing (TSP): n=11 points uniform in the unit
     square, Euclidean distances, 15 trials per seed. Witness: exact
     Held-Karp optimum. Survives iff mean tour/optimum <= 1.22 AND
     max ratio <= 1.50 (the theorem bound, as a sanity check).
  6. Navigable small-world graph search (ANN indexes, HNSW family) x
     embedding / agent-discovery nearest-neighbour search: N=2500
     points in R^24 from 30 Gaussian clusters (centres N(0,3^2 I),
     points centre+N(0,I)), incremental insertion, degree cap M=16,
     ef_construction=40, ef_search=50, 60 fresh queries per seed from
     the same mixture; single-layer NSW (declared simplification of
     HNSW). Witness: exact brute-force 10-NN. Metric: recall@10 and
     mean distance evaluations per query (search only; build cost
     excluded, declared). Survives iff recall@10 >= 0.90 AND mean
     evaluations <= 0.20*N.
  7. CUPED (online-experimentation variance reduction) x Monte Carlo
     policy / A-B comparison: 4000 simulated experiments per seed,
     n=400 per arm, pre-period covariate X~N(0,1) observed before
     assignment, outcome Y = 0.5*treat + 0.8*X + 0.6*eps (so
     corr(X,Y)=0.8 within arm, Var(Y)=1), theta estimated per
     experiment as pooled cov(Y,X)/var(X), adjusted outcome
     Y - theta*(X - mean X). Incumbent: unadjusted difference in
     means on the identical experiments. Survives iff estimator
     variance ratio (CUPED/unadjusted) <= 0.45 AND |mean CUPED
     estimate - 0.5| <= 0.02.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import heapq
import math
from functools import lru_cache

import numpy as np

SEEDS = [1182, 771203, 3141592]


# 1. Barnes-Hut ------------------------------------------------------------
def c1(rng):
    n, theta, eps = 1500, 0.5, 0.01
    ratios, errs = [], []
    for _ in range(3):
        pts = rng.random((n, 2))
        # direct witness (diff[i, j] = pts[j] - pts[i]: force on i toward j)
        diff = pts[None, :, :] - pts[:, None, :]
        d2 = (diff ** 2).sum(axis=2) + eps ** 2
        np.fill_diagonal(d2, np.inf)
        f_direct = (diff / d2[:, :, None] ** 1.5).sum(axis=1)
        # quadtree: node = [cx, cy, half, mass, comx, comy, children, particle]
        nodes = []

        def build(idx, cx, cy, half, depth):
            me = len(nodes)
            nodes.append(None)
            com = pts[idx].mean(axis=0)
            if len(idx) == 1 or depth >= 40:
                nodes[me] = (cx, cy, half, float(len(idx)), com[0], com[1],
                             None, idx)
                return me
            quads = [[], [], [], []]
            for i in idx:
                q = (1 if pts[i, 0] >= cx else 0) + (2 if pts[i, 1] >= cy else 0)
                quads[q].append(i)
            if sum(1 for q in quads if q) == 1:
                nodes[me] = (cx, cy, half, float(len(idx)), com[0], com[1],
                             None, idx)
                return me
            children = []
            h2 = half / 2.0
            for q, members in enumerate(quads):
                if not members:
                    continue
                ccx = cx + (h2 if q & 1 else -h2)
                ccy = cy + (h2 if q & 2 else -h2)
                children.append(build(np.array(members), ccx, ccy, h2,
                                      depth + 1))
            nodes[me] = (cx, cy, half, float(len(idx)), com[0], com[1],
                         children, None)
            return me

        build(np.arange(n), 0.5, 0.5, 0.5, 0)
        f_bh = np.zeros((n, 2))
        interactions = 0
        for i in range(n):
            px, py = pts[i]
            stack = [0]
            fx = fy = 0.0
            while stack:
                cx, cy, half, mass, comx, comy, children, particle = \
                    nodes[stack.pop()]
                dx, dy = comx - px, comy - py
                dist = math.hypot(dx, dy)
                if children is None:
                    for j in particle:
                        if j == i:
                            continue
                        ddx, ddy = pts[j, 0] - px, pts[j, 1] - py
                        dd2 = ddx * ddx + ddy * ddy + eps ** 2
                        inv = 1.0 / (dd2 * math.sqrt(dd2))
                        fx += ddx * inv
                        fy += ddy * inv
                        interactions += 1
                elif 2.0 * half / max(dist, 1e-12) < theta:
                    dd2 = dist * dist + eps ** 2
                    inv = mass / (dd2 * math.sqrt(dd2))
                    fx += dx * inv
                    fy += dy * inv
                    interactions += 1
                else:
                    stack.extend(children)
            f_bh[i] = (fx, fy)
        ratios.append(interactions / n / (n - 1))
        num = np.sqrt(((f_bh - f_direct) ** 2).sum(axis=1).mean())
        den = np.sqrt((f_direct ** 2).sum(axis=1).mean())
        errs.append(num / den)
    ratio, err = float(np.mean(ratios)), float(np.mean(errs))
    ok = ratio <= 0.20 and err <= 0.02
    return ok, (f"interactions_per_particle={ratio * (n - 1):.1f} "
                f"ratio={ratio:.4f} rel_force_err={err:.5f}")


# 2. MinHash ---------------------------------------------------------------
def c2(rng):
    pairs, size, universe, k = 200, 500, 100000, 128
    a = rng.integers(1, 2 ** 63, size=k, dtype=np.uint64) | np.uint64(1)
    b = rng.integers(0, 2 ** 63, size=k, dtype=np.uint64)
    errs = []
    for _ in range(pairs):
        shared = int(rng.integers(50, 475))
        elems = rng.choice(universe, size=2 * size - shared, replace=False)
        set_a = elems[:size].astype(np.uint64)
        set_b = np.concatenate([elems[:shared],
                                elems[size:]]).astype(np.uint64)
        true_j = shared / (2 * size - shared)
        sig_a = (a[:, None] * set_a[None, :] + b[:, None]).min(axis=1)
        sig_b = (a[:, None] * set_b[None, :] + b[:, None]).min(axis=1)
        est_j = float((sig_a == sig_b).mean())
        errs.append(abs(est_j - true_j))
    errs = np.array(errs)
    mae, p90 = float(errs.mean()), float(np.percentile(errs, 90))
    ok = mae <= 0.045 and p90 <= 0.09
    return ok, f"mae={mae:.4f} p90={p90:.4f} signature={k} ints vs set={size}"


# 3. SRPT ------------------------------------------------------------------
def c3(rng):
    lam, alpha, xm, n, warm = 0.8, 1.5, 1.0 / 3.0, 20000, 2000
    resp_fcfs, resp_srpt = [], []
    for _ in range(4):
        arrivals = np.cumsum(rng.exponential(1.0 / lam, n))
        service = xm * (1.0 - rng.random(n)) ** (-1.0 / alpha)
        # FCFS
        completion = np.empty(n)
        prev = 0.0
        for i in range(n):
            prev = max(arrivals[i], prev) + service[i]
            completion[i] = prev
        resp_fcfs.append((completion - arrivals)[warm:].mean())
        # SRPT, preemptive, event-driven
        resp = np.empty(n)
        heap = []          # (remaining, idx) waiting
        current = None     # [remaining, idx]
        t = 0.0
        nxt = 0
        done = 0
        while done < n:
            next_arr = arrivals[nxt] if nxt < n else math.inf
            finish = t + current[0] if current is not None else math.inf
            if next_arr <= finish:
                if current is not None:
                    current[0] -= next_arr - t
                    heapq.heappush(heap, (current[0], current[1]))
                t = next_arr
                heapq.heappush(heap, (service[nxt], nxt))
                nxt += 1
                rem, idx = heapq.heappop(heap)
                current = [rem, idx]
            else:
                t = finish
                resp[current[1]] = t - arrivals[current[1]]
                done += 1
                if heap:
                    rem, idx = heapq.heappop(heap)
                    current = [rem, idx]
                elif nxt < n:
                    current = None
                    t = arrivals[nxt]
                    heapq.heappush(heap, (service[nxt], nxt))
                    nxt += 1
                    rem, idx = heapq.heappop(heap)
                    current = [rem, idx]
                else:
                    current = None
        resp_srpt.append(resp[warm:].mean())
    fcfs, srpt = float(np.mean(resp_fcfs)), float(np.mean(resp_srpt))
    ratio = srpt / fcfs
    ok = ratio <= 0.50
    return ok, f"fcfs_resp={fcfs:.3f} srpt_resp={srpt:.3f} ratio={ratio:.4f}"


# 4. Gale-Shapley ----------------------------------------------------------
def c4(rng):
    n, trials = 60, 20
    blocking_total = 0
    proposer_ranks, receiver_ranks = [], []
    for _ in range(trials):
        men_prefs = np.array([rng.permutation(n) for _ in range(n)])
        women_prefs = np.array([rng.permutation(n) for _ in range(n)])
        women_rank = np.empty((n, n), dtype=int)
        for w in range(n):
            women_rank[w, women_prefs[w]] = np.arange(n)
        men_rank = np.empty((n, n), dtype=int)
        for m in range(n):
            men_rank[m, men_prefs[m]] = np.arange(n)
        next_proposal = np.zeros(n, dtype=int)
        men_partner = np.full(n, -1)
        women_partner = np.full(n, -1)
        free = list(range(n))
        while free:
            m = free.pop()
            w = men_prefs[m, next_proposal[m]]
            next_proposal[m] += 1
            current = women_partner[w]
            if current == -1:
                women_partner[w] = m
                men_partner[m] = w
            elif women_rank[w, m] < women_rank[w, current]:
                women_partner[w] = m
                men_partner[m] = w
                men_partner[current] = -1
                free.append(current)
            else:
                free.append(m)
        for m in range(n):
            for w in range(n):
                if (men_rank[m, w] < men_rank[m, men_partner[m]] and
                        women_rank[w, m] < women_rank[w, women_partner[w]]):
                    blocking_total += 1
        proposer_ranks.append(
            np.mean([men_rank[m, men_partner[m]] + 1 for m in range(n)]))
        receiver_ranks.append(
            np.mean([women_rank[w, women_partner[w]] + 1 for w in range(n)]))
    pr, rr = float(np.mean(proposer_ranks)), float(np.mean(receiver_ranks))
    ratio = pr / rr
    ok = blocking_total == 0 and ratio <= 0.65
    return ok, (f"blocking_pairs={blocking_total} proposer_rank={pr:.2f} "
                f"receiver_rank={rr:.2f} ratio={ratio:.4f}")


# 5. Christofides ----------------------------------------------------------
def held_karp(dist):
    n = dist.shape[0]
    m = n - 1
    size = 1 << m
    inf = math.inf
    dp = [inf] * (size * m)
    for j in range(m):
        dp[(1 << j) * m + j] = dist[0, j + 1]
    for mask in range(size):
        base = mask * m
        for j in range(m):
            cur = dp[base + j]
            if cur == inf or not (mask >> j) & 1:
                continue
            row = dist[j + 1]
            for k in range(m):
                if not (mask >> k) & 1:
                    nmask = mask | (1 << k)
                    val = cur + row[k + 1]
                    if val < dp[nmask * m + k]:
                        dp[nmask * m + k] = val
    full = (size - 1) * m
    return min(dp[full + j] + dist[j + 1, 0] for j in range(m))


def christofides(dist):
    n = dist.shape[0]
    edges = sorted((dist[i, j], i, j) for i in range(n)
                   for j in range(i + 1, n))
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    mst, degree = [], [0] * n
    for w, i, j in edges:
        ri, rj = find(i), find(j)
        if ri != rj:
            parent[ri] = rj
            mst.append((i, j))
            degree[i] += 1
            degree[j] += 1
    odd = [i for i in range(n) if degree[i] % 2 == 1]
    pos = {v: t for t, v in enumerate(odd)}

    @lru_cache(maxsize=None)
    def matching(mask):
        if mask == 0:
            return 0.0, ()
        i = (mask & -mask).bit_length() - 1
        best = (math.inf, None)
        rest = mask ^ (1 << i)
        mm = rest
        while mm:
            bit = mm & -mm
            j = bit.bit_length() - 1
            sub_cost, sub_pairs = matching(rest ^ bit)
            cost = dist[odd[i], odd[j]] + sub_cost
            if cost < best[0]:
                best = (cost, ((odd[i], odd[j]),) + sub_pairs)
            mm ^= bit
        return best

    _, pairs = matching((1 << len(odd)) - 1)
    multi = mst + list(pairs)
    adj = [[] for _ in range(n)]
    for eid, (i, j) in enumerate(multi):
        adj[i].append((j, eid))
        adj[j].append((i, eid))
    used = [False] * len(multi)
    stack, circuit = [0], []
    while stack:
        v = stack[-1]
        while adj[v] and used[adj[v][-1][1]]:
            adj[v].pop()
        if adj[v]:
            to, eid = adj[v].pop()
            used[eid] = True
            stack.append(to)
        else:
            circuit.append(stack.pop())
    tour, seen = [], set()
    for v in circuit:
        if v not in seen:
            seen.add(v)
            tour.append(v)
    return sum(dist[tour[i], tour[(i + 1) % n]] for i in range(n))


def c5(rng):
    n, trials = 11, 15
    ratios = []
    for _ in range(trials):
        pts = rng.random((n, 2))
        dist = np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(axis=2))
        ratios.append(christofides(dist) / held_karp(dist))
    mean_r, max_r = float(np.mean(ratios)), float(np.max(ratios))
    ok = mean_r <= 1.22 and max_r <= 1.50
    return ok, f"mean_ratio={mean_r:.4f} max_ratio={max_r:.4f} trials={trials}"


# 6. Navigable small-world ANN ---------------------------------------------
def c6(rng):
    n, dim, clusters, m_deg = 2500, 24, 30, 16
    ef_construction, ef_search, queries = 40, 50, 60
    centres = rng.normal(0.0, 3.0, (clusters, dim))
    assign = rng.integers(0, clusters, n)
    pts = centres[assign] + rng.normal(0.0, 1.0, (n, dim))
    adj = [[] for _ in range(n)]

    def search(q, ef, entry, limit):
        """Greedy layer search over nodes < limit; returns (results, evals)
        with results a list of (dist2, node) of size <= ef."""
        d0 = float(((pts[entry] - q) ** 2).sum())
        visited = {entry}
        evals = 1
        candidates = [(d0, entry)]
        results = [(-d0, entry)]          # max-heap by dist via negation
        while candidates:
            d, u = heapq.heappop(candidates)
            if len(results) >= ef and d > -results[0][0]:
                break
            nbrs = [v for v in adj[u] if v < limit and v not in visited]
            if not nbrs:
                continue
            dists = ((pts[nbrs] - q) ** 2).sum(axis=1)
            evals += len(nbrs)
            for v, dv in zip(nbrs, dists):
                visited.add(v)
                dv = float(dv)
                if len(results) < ef or dv < -results[0][0]:
                    heapq.heappush(candidates, (dv, v))
                    heapq.heappush(results, (-dv, v))
                    if len(results) > ef:
                        heapq.heappop(results)
        return sorted((-d, v) for d, v in results), evals

    for new in range(1, n):
        found, _ = search(pts[new], ef_construction, 0, new)
        neighbours = [v for _, v in found[:m_deg]]
        adj[new] = list(neighbours)
        for v in neighbours:
            if new not in adj[v]:
                adj[v].append(new)
            if len(adj[v]) > m_deg:
                d = ((pts[adj[v]] - pts[v]) ** 2).sum(axis=1)
                keep = np.argsort(d)[:m_deg]
                adj[v] = [adj[v][t] for t in keep]
    recalls, eval_counts = [], []
    q_assign = rng.integers(0, clusters, queries)
    q_pts = centres[q_assign] + rng.normal(0.0, 1.0, (queries, dim))
    for qi in range(queries):
        q = q_pts[qi]
        exact = set(np.argsort(((pts - q) ** 2).sum(axis=1))[:10].tolist())
        found, evals = search(q, ef_search, 0, n)
        approx = {v for _, v in found[:10]}
        recalls.append(len(exact & approx) / 10.0)
        eval_counts.append(evals)
    recall = float(np.mean(recalls))
    mean_evals = float(np.mean(eval_counts))
    ok = recall >= 0.90 and mean_evals <= 0.20 * n
    return ok, (f"recall@10={recall:.4f} evals_per_query={mean_evals:.1f} "
                f"eval_ratio={mean_evals / n:.4f}")


# 7. CUPED -----------------------------------------------------------------
def c7(rng):
    reps, n_arm = 4000, 400
    x = rng.normal(0.0, 1.0, (reps, 2 * n_arm))
    treat = np.zeros(2 * n_arm)
    treat[n_arm:] = 1.0
    y = 0.5 * treat[None, :] + 0.8 * x + 0.6 * rng.normal(
        0.0, 1.0, (reps, 2 * n_arm))
    unadjusted = y[:, n_arm:].mean(axis=1) - y[:, :n_arm].mean(axis=1)
    x_centred = x - x.mean(axis=1, keepdims=True)
    theta = (x_centred * (y - y.mean(axis=1, keepdims=True))).sum(axis=1) / \
        (x_centred ** 2).sum(axis=1)
    y_adj = y - theta[:, None] * x_centred
    cuped = y_adj[:, n_arm:].mean(axis=1) - y_adj[:, :n_arm].mean(axis=1)
    var_ratio = float(cuped.var(ddof=1) / unadjusted.var(ddof=1))
    bias = float(cuped.mean() - 0.5)
    ok = var_ratio <= 0.45 and abs(bias) <= 0.02
    return ok, (f"var_ratio={var_ratio:.4f} cuped_mean={cuped.mean():.4f} "
                f"bias={bias:+.4f} theta_mean={theta.mean():.4f}")


COLLISIONS = [
    ("barnes-hut-nbody", c1),
    ("minhash-jaccard", c2),
    ("srpt-queueing", c3),
    ("gale-shapley-matching", c4),
    ("christofides-tsp", c5),
    ("nsw-ann-search", c6),
    ("cuped-variance-reduction", c7),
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
