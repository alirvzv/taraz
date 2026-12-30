#!/usr/bin/env python3
"""Step 1143 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1128 (daemon/keep-alive, lazy SciPy,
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
Wagner-Whitin, TinyLFU, coverage-guided fuzzing). None of the seven
mechanisms below exists in mr.py under its name (word grep
2026-12-30: elo, reservoir, tabu, lsm, bayesian, shapley all 0;
"network coding" 0; pid exists as the Control Toolbox controller and
viterbi exists, so PID-control and Viterbi collisions were dropped
before registration). No repo code is imported; plain Python + NumPy
(+ scipy.stats.norm for the EI formula only). Three seeds are
declared up front (1143, 777001, 1357911); a collision survives iff
its criterion holds in at least two of the three seeds. Thresholds
below were written before any measurement and are not moved after.

Pre-registered verdict rules:
  1. Elo rating (chess) x ranking benchmark configurations from an
     unbalanced, assortative pairwise schedule: 60 configs, true
     skill N(0,200), 6000 matches; pair sampling is assortative
     (opponent drawn with weight exp(-|skill diff|/150), declared
     synthetic schedule bias) and activity is lognormal per config;
     win prob logistic in skill diff / 400. Elo starts at 1500,
     K=32, sequential in match order. Incumbent: Laplace-smoothed
     win rate. Metric: Spearman vs true skill, mean over 30 trials
     per seed. Survives iff mean Spearman(Elo) >= Spearman(win
     rate) + 0.03 AND Spearman(Elo) >= 0.85.
  2. Reservoir sampling (streaming algorithms) x retaining a
     representative sample of a drifting telemetry/fuzz stream:
     N=200000 values x_t ~ N(3t/N, 1) (mean drift 0 -> 3, declared),
     sample size k=1000. Incumbent: ring buffer (latest k, the
     usual logging retention). Challenger: Algorithm R reservoir.
     Metric: two-sample KS distance between retained sample and the
     full stream. Survives iff KS(reservoir) <= 0.40 * KS(ring)
     AND KS(reservoir) <= 0.05. First-k KS is diagnostic only.
  3. Tabu search (metaheuristics) x quadratic assignment facility
     layout (IE): n=14, distances Euclidean from random points,
     flows symmetric random with 40% zeros (declared), 20 instances
     per seed. Both arms get the same swap-evaluation budget:
     300 neighborhood scans of 91 swaps each (a scan counts 91
     evaluations in both arms). Tabu: best admissible swap each
     scan, tenure 7, aspiration on best-ever. Incumbent: repeated
     best-improvement descent from random starts until the scan
     budget is spent, best local optimum kept. Survives iff mean
     tabu cost <= 0.97 * mean restart-descent cost.
  4. Shapley value (cooperative game theory) x attributing a
     regression/speedup to interacting commits: n=10 players,
     v(S) = sum a_i + sum_{i<j in S} b_ij, a_i ~ N(1,0.5),
     b_ij ~ N(0,0.5) (declared interaction strength), 50 games per
     seed. Exact Shapley by 2^10 subset enumeration is the witness.
     Challenger: Monte Carlo permutation estimator, M=1000
     permutations (declared cost asymmetry: ~11000 v-evaluations
     vs the incumbent's 11). Incumbent: leave-one-out attribution
     v(N)-v(N\\i). Metric: RMSE vs exact Shapley over players,
     averaged over games. Survives iff MC RMSE <= 0.20 * LOO RMSE.
  5. LSM tree (database storage) x write-heavy results index:
     60000 unique random keys inserted, then 5000 point lookups of
     present keys. Incumbent: bisect.insort into a Python list +
     bisect lookup. Challenger: memtable (dict + append list)
     flushed every 2000 keys into a sorted run; runs merged into
     one whenever more than 2 runs exist (compaction via built-in
     sorted() over the runs, declared); lookup checks memtable
     then runs newest-first with bisect. Timing: perf_counter,
     each arm measured twice, minimum taken (declared, parallel
     lanes load the box); incumbent arm runs first. Survives iff
     insert time <= 0.50 * insort insert time AND lookup time
     <= 5.0 * bisect lookup time.
  6. Random linear network coding over GF(2) (information theory)
     x gossip dissemination of a dataset to workers: 40 nodes, one
     source holds k=24 packets, complete graph; each round every
     node sends one packet to a uniformly random peer. Uncoded arm:
     a uniformly random packet it holds. Coded arm: uniform random
     GF(2) combination of its current subspace (basis kept as
     bitmask rows, Gaussian elimination on ints). Metric: rounds
     until every node can decode (rank k / holds all k), mean over
     100 trials per seed, cap 500 rounds. Survives iff mean coded
     rounds <= 0.75 * mean uncoded rounds.
  7. Gaussian-process Bayesian optimization with expected
     improvement (machine learning) x tuning two continuous
     parameters: Branin function on its standard domain (global
     min 0.397887, declared witness), inputs scaled to unit cube,
     outputs standardized per trial. BO: 5 initial random points +
     25 EI iterations, RBF kernel lengthscale 0.25 fixed (declared,
     no hyperparameter fitting), signal variance 1, noise 1e-6,
     EI maximized over 5000 random candidates per iteration
     (declared). Incumbent: random search, same total 30
     evaluations. Metric: regret = best f - 0.397887, median over
     40 trials per seed. Survives iff median BO regret
     <= 0.40 * median random-search regret.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import bisect
import heapq
import time

import numpy as np
from scipy.stats import norm as _norm


def spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    ra -= ra.mean(); rb -= rb.mean()
    return float(ra @ rb / np.sqrt((ra @ ra) * (rb @ rb)))


# ---------------------------------------------------------------- 1 Elo
def c1_elo(rng):
    n, matches, trials = 60, 6000, 30
    sp_elo, sp_wr = [], []
    for _ in range(trials):
        skill = rng.normal(0, 200, n)
        activity = rng.lognormal(0, 0.7, n)
        act_p = activity / activity.sum()
        elo = np.full(n, 1500.0)
        wins = np.zeros(n); played = np.zeros(n)
        for _m in range(matches):
            i = rng.choice(n, p=act_p)
            w = np.exp(-np.abs(skill - skill[i]) / 150.0) * activity
            w[i] = 0.0
            j = rng.choice(n, p=w / w.sum())
            p_i = 1.0 / (1.0 + 10.0 ** (-(skill[i] - skill[j]) / 400.0))
            i_wins = rng.random() < p_i
            e_i = 1.0 / (1.0 + 10.0 ** (-(elo[i] - elo[j]) / 400.0))
            s_i = 1.0 if i_wins else 0.0
            elo[i] += 32.0 * (s_i - e_i)
            elo[j] += 32.0 * ((1.0 - s_i) - (1.0 - e_i))
            wins[i if i_wins else j] += 1
            played[i] += 1; played[j] += 1
        winrate = (wins + 1.0) / (played + 2.0)
        sp_elo.append(spearman(elo, skill))
        sp_wr.append(spearman(winrate, skill))
    e, w_ = float(np.mean(sp_elo)), float(np.mean(sp_wr))
    return {"spearman_elo": e, "spearman_winrate": w_, "gap": e - w_,
            "alive": bool(e >= w_ + 0.03 and e >= 0.85)}


# ------------------------------------------------------- 2 reservoir
def _ks(sample, full_sorted):
    s = np.sort(sample)
    cdf_s = np.arange(1, len(s) + 1) / len(s)
    cdf_f = np.searchsorted(full_sorted, s, side="right") / len(full_sorted)
    cdf_f_left = np.searchsorted(full_sorted, s, side="left") / len(full_sorted)
    return float(max(np.max(np.abs(cdf_s - cdf_f)),
                     np.max(np.abs(cdf_s - cdf_f_left))))


def c2_reservoir(rng):
    N, k = 200_000, 1000
    t = np.arange(N)
    x = rng.normal(3.0 * t / N, 1.0)
    full_sorted = np.sort(x)
    ring = x[-k:]
    first = x[:k]
    reservoir = list(x[:k])
    for idx in range(k, N):
        j = rng.integers(0, idx + 1)
        if j < k:
            reservoir[j] = x[idx]
    ks_res = _ks(np.array(reservoir), full_sorted)
    ks_ring = _ks(ring, full_sorted)
    ks_first = _ks(first, full_sorted)
    return {"ks_reservoir": ks_res, "ks_ring": ks_ring,
            "ks_first_diag": ks_first, "ratio": ks_res / ks_ring,
            "alive": bool(ks_res <= 0.40 * ks_ring and ks_res <= 0.05)}


# ---------------------------------------------------------- 3 tabu QAP
def _qap_cost(p, F, D):
    return float(np.sum(F * D[np.ix_(p, p)]))


def _swap_delta(p, a, b, F, D):
    # p: list facility-at-position; swap positions a,b. F,D: lists of lists.
    # cost(p) = sum_{x,y} F[x][y] * D[p[x]][p[y]] (p[facility] = position);
    # swap exchanges the positions of facilities a and b.
    pa, pb = p[a], p[b]
    delta = 0.0
    for k in range(len(p)):
        if k == a or k == b:
            continue
        pk = p[k]
        delta += F[a][k] * (D[pb][pk] - D[pa][pk])
        delta += F[k][a] * (D[pk][pb] - D[pk][pa])
        delta += F[b][k] * (D[pa][pk] - D[pb][pk])
        delta += F[k][b] * (D[pk][pa] - D[pk][pb])
    delta += F[a][b] * (D[pb][pa] - D[pa][pb])
    delta += F[b][a] * (D[pa][pb] - D[pb][pa])
    return delta


def c3_tabu(rng):
    n, scans_budget, instances = 14, 300, 20
    tabu_costs, ls_costs = [], []
    for _ in range(instances):
        pts = rng.random((n, 2))
        D = np.sqrt(((pts[:, None, :] - pts[None, :, :]) ** 2).sum(-1))
        F = rng.random((n, n))
        F[rng.random((n, n)) < 0.4] = 0.0
        F = (F + F.T) / 2.0
        np.fill_diagonal(F, 0.0)
        Fl, Dl = F.tolist(), D.tolist()

        # tabu arm
        p = list(rng.permutation(n))
        cur = _qap_cost(np.array(p), F, D)
        best = cur
        tabu_until = {}
        for scan in range(scans_budget):
            best_move, best_delta = None, None
            for a in range(n):
                for b in range(a + 1, n):
                    d = _swap_delta(p, a, b, Fl, Dl)
                    if tabu_until.get((a, b), -1) > scan and cur + d >= best:
                        continue
                    if best_delta is None or d < best_delta:
                        best_delta, best_move = d, (a, b)
            a, b = best_move
            p[a], p[b] = p[b], p[a]
            cur += best_delta
            tabu_until[(a, b)] = scan + 7
            if cur < best:
                best = cur
        tabu_costs.append(best)

        # restart-descent arm, same scan budget
        scans_used = 0
        best_ls = np.inf
        while scans_used < scans_budget:
            p = list(rng.permutation(n))
            cur = _qap_cost(np.array(p), F, D)
            while scans_used < scans_budget:
                scans_used += 1
                best_move, best_delta = None, 0.0
                for a in range(n):
                    for b in range(a + 1, n):
                        d = _swap_delta(p, a, b, Fl, Dl)
                        if d < best_delta:
                            best_delta, best_move = d, (a, b)
                if best_move is None:
                    break
                a, b = best_move
                p[a], p[b] = p[b], p[a]
                cur += best_delta
            if cur < best_ls:
                best_ls = cur
        ls_costs.append(best_ls)
    mt, ml = float(np.mean(tabu_costs)), float(np.mean(ls_costs))
    return {"tabu_mean": mt, "restart_ls_mean": ml, "ratio": mt / ml,
            "alive": bool(mt <= 0.97 * ml)}


# -------------------------------------------------------- 4 Shapley MC
def c4_shapley(rng):
    n, games, M = 10, 50, 1000
    mc_err, loo_err = [], []
    subsets = [np.array([i for i in range(n) if mask >> i & 1])
               for mask in range(1 << n)]
    import math
    fact = [math.factorial(i) for i in range(n + 1)]
    for _ in range(games):
        a = rng.normal(1.0, 0.5, n)
        B = rng.normal(0, 0.5, (n, n))
        B = np.triu(B, 1); B = B + B.T

        def v(mask):
            idx = subsets[mask]
            if len(idx) == 0:
                return 0.0
            return float(a[idx].sum() + 0.5 * B[np.ix_(idx, idx)].sum())

        vals = np.array([v(m) for m in range(1 << n)])
        exact = np.zeros(n)
        for i in range(n):
            for mask in range(1 << n):
                if mask >> i & 1:
                    continue
                s = bin(mask).count("1")
                w = fact[s] * fact[n - s - 1] / fact[n]
                exact[i] += w * (vals[mask | (1 << i)] - vals[mask])
        loo = np.array([vals[(1 << n) - 1] - vals[((1 << n) - 1) ^ (1 << i)]
                        for i in range(n)])
        mc = np.zeros(n)
        for _m in range(M):
            perm = rng.permutation(n)
            mask, prev = 0, 0.0
            for i in perm:
                mask |= 1 << int(i)
                cur = vals[mask]
                mc[i] += cur - prev
                prev = cur
        mc /= M
        mc_err.append(float(np.sqrt(np.mean((mc - exact) ** 2))))
        loo_err.append(float(np.sqrt(np.mean((loo - exact) ** 2))))
    mm, ml = float(np.mean(mc_err)), float(np.mean(loo_err))
    return {"mc_rmse": mm, "loo_rmse": ml, "ratio": mm / ml,
            "alive": bool(mm <= 0.20 * ml)}


# ------------------------------------------------------------- 5 LSM
def c5_lsm(rng):
    N, lookups = 60_000, 5000
    keys = rng.choice(10 * N, size=N, replace=False).tolist()
    probe = [keys[i] for i in rng.integers(0, N, lookups)]

    def incumbent():
        lst = []
        t0 = time.perf_counter()
        for kkey in keys:
            bisect.insort(lst, kkey)
        t_ins = time.perf_counter() - t0
        t0 = time.perf_counter()
        hits = 0
        for kkey in probe:
            i = bisect.bisect_left(lst, kkey)
            if i < len(lst) and lst[i] == kkey:
                hits += 1
        return t_ins, time.perf_counter() - t0, hits

    def challenger():
        mem_dict, mem_list, runs = {}, [], []
        t0 = time.perf_counter()
        for kkey in keys:
            mem_dict[kkey] = 1
            mem_list.append(kkey)
            if len(mem_list) >= 2000:
                runs.append(sorted(mem_list))
                mem_dict, mem_list = {}, []
                if len(runs) > 2:
                    runs = [sorted(heapq.merge(*runs))]
        t_ins = time.perf_counter() - t0
        t0 = time.perf_counter()
        hits = 0
        for kkey in probe:
            if kkey in mem_dict:
                hits += 1
                continue
            for run in reversed(runs):
                i = bisect.bisect_left(run, kkey)
                if i < len(run) and run[i] == kkey:
                    hits += 1
                    break
        return t_ins, time.perf_counter() - t0, hits, len(runs)

    inc = [incumbent() for _ in range(2)]
    cha = [challenger() for _ in range(2)]
    inc_ins = min(r[0] for r in inc); inc_look = min(r[1] for r in inc)
    cha_ins = min(r[0] for r in cha); cha_look = min(r[1] for r in cha)
    assert inc[0][2] == lookups and cha[0][2] == lookups
    return {"insort_insert_s": inc_ins, "lsm_insert_s": cha_ins,
            "insert_ratio": cha_ins / inc_ins,
            "bisect_lookup_s": inc_look, "lsm_lookup_s": cha_look,
            "lookup_ratio": cha_look / inc_look, "runs_left": cha[0][3],
            "alive": bool(cha_ins <= 0.50 * inc_ins
                          and cha_look <= 5.0 * inc_look)}


# ------------------------------------------------- 6 network coding
def _basis_insert(basis, mask):
    while mask:
        pivot = mask.bit_length() - 1
        if pivot in basis:
            mask ^= basis[pivot]
        else:
            basis[pivot] = mask
            return True
    return False


def c6_netcode(rng):
    nodes, k, trials, cap = 40, 24, 100, 500
    coded_rounds, uncoded_rounds = [], []
    for _ in range(trials):
        # uncoded
        held = [set() for _ in range(nodes)]
        held[0] = set(range(k))
        rounds = cap
        for r in range(1, cap + 1):
            sends = []
            for u in range(nodes):
                if held[u]:
                    pkt = list(held[u])[rng.integers(len(held[u]))]
                    peer = int(rng.integers(nodes))
                    sends.append((peer, pkt))
            for peer, pkt in sends:
                held[peer].add(pkt)
            if all(len(h) == k for h in held):
                rounds = r
                break
        uncoded_rounds.append(rounds)
        # coded
        bases = [dict() for _ in range(nodes)]
        for i in range(k):
            bases[0][i] = 1 << i
        rounds = cap
        for r in range(1, cap + 1):
            sends = []
            for u in range(nodes):
                if bases[u]:
                    mask = 0
                    for vec in bases[u].values():
                        if rng.random() < 0.5:
                            mask ^= vec
                    if mask:
                        sends.append((int(rng.integers(nodes)), mask))
            for peer, mask in sends:
                _basis_insert(bases[peer], mask)
            if all(len(b) == k for b in bases):
                rounds = r
                break
        coded_rounds.append(rounds)
    mc, mu = float(np.mean(coded_rounds)), float(np.mean(uncoded_rounds))
    return {"coded_rounds": mc, "uncoded_rounds": mu, "ratio": mc / mu,
            "alive": bool(mc <= 0.75 * mu)}


# ------------------------------------------------------------ 7 GP-BO
def _branin(u):
    x1 = -5.0 + 15.0 * u[..., 0]
    x2 = 15.0 * u[..., 1]
    a, b, c = 1.0, 5.1 / (4 * np.pi ** 2), 5.0 / np.pi
    r_, s, t = 6.0, 10.0, 1.0 / (8 * np.pi)
    return (a * (x2 - b * x1 ** 2 + c * x1 - r_) ** 2
            + s * (1 - t) * np.cos(x1) + s)


def c7_bo(rng):
    trials, n_init, n_iter, ls = 40, 5, 25, 0.25
    fmin = 0.397887
    bo_regret, rs_regret = [], []
    for _ in range(trials):
        X = rng.random((n_init, 2))
        y = _branin(X)
        for _it in range(n_iter):
            mu_y, sd_y = y.mean(), y.std() + 1e-12
            yz = (y - mu_y) / sd_y
            d2 = ((X[:, None, :] - X[None, :, :]) ** 2).sum(-1)
            K = np.exp(-0.5 * d2 / ls ** 2) + 1e-6 * np.eye(len(X))
            L = np.linalg.cholesky(K)
            alpha = np.linalg.solve(L.T, np.linalg.solve(L, yz))
            cand = rng.random((5000, 2))
            d2c = ((cand[:, None, :] - X[None, :, :]) ** 2).sum(-1)
            Ks = np.exp(-0.5 * d2c / ls ** 2)
            mu_c = Ks @ alpha
            V = np.linalg.solve(L, Ks.T)
            var_c = np.maximum(1.0 - (V ** 2).sum(0), 1e-12)
            sd_c = np.sqrt(var_c)
            best_z = yz.min()
            imp = best_z - mu_c
            z = imp / sd_c
            ei = imp * _norm.cdf(z) + sd_c * _norm.pdf(z)
            x_new = cand[int(np.argmax(ei))]
            X = np.vstack([X, x_new])
            y = np.append(y, _branin(x_new[None, :])[0])
        bo_regret.append(float(y.min() - fmin))
        rs = _branin(rng.random((n_init + n_iter, 2)))
        rs_regret.append(float(rs.min() - fmin))
    mb = float(np.median(bo_regret)); mr_ = float(np.median(rs_regret))
    return {"bo_median_regret": mb, "random_median_regret": mr_,
            "ratio": mb / mr_, "alive": bool(mb <= 0.40 * mr_)}


COLLISIONS = [
    ("elo", c1_elo), ("reservoir", c2_reservoir), ("tabu_qap", c3_tabu),
    ("shapley_mc", c4_shapley), ("lsm", c5_lsm),
    ("network_coding", c6_netcode), ("gp_bo", c7_bo),
]


def main():
    seeds = [int(s) for s in _sys.argv[1:]] or [1143, 777001, 1357911]
    for seed in seeds:
        print(f"seed={seed}")
        for idx, (name, fn) in enumerate(COLLISIONS, 1):
            rng = np.random.default_rng(seed * 100 + idx)
            res = fn(rng)
            alive = res.pop("alive")
            fields = " ".join(f"{k}={v:.6g}" if isinstance(v, float)
                              else f"{k}={v}" for k, v in res.items())
            print(f"  {idx} {name}: {fields} alive={alive}")


if __name__ == "__main__":
    main()
