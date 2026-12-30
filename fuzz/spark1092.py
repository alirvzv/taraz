#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1092 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1081 (daemon/keep-alive, lazy SciPy, source-to-
source translation, ccache, parse cache, FFT batching, pushdown, COW
snapshot, ddmin, min-max decimation, dictionary categorical, object pool,
register slots, WAL, bloom filter, inverted help index, hash-consing,
bitmap index, bit-packing, Myers Levenshtein, sweep line, HyperLogLog,
Aho-Corasick, rope, sorting network, radix sort, perfect hashing, cache
blocking, sparse-table RMQ, insort online median, bitset subset-sum,
bidirectional Dijkstra, Fenwick, Halton QMC, beam scheduling, RCM,
suffix array). None of the seven mechanisms exists in mr.py under its name
(grep 2026-12-30: chao/kriging/mcts/hopfield/minhash/collaborative/
matrix-factorization all 0; dtw exists in core, so DTW was dropped).
No repo code is imported; plain Python + NumPy only.

Pre-registered verdict rules (written before any measurement):
  1. Chao1 species-richness estimator (ecology) x fuzz defect-class census:
     S_true=300 classes, Zipf s=1.1 class probabilities, n=2000 sampled
     findings, 200 reps. Incumbent: observed class count S_obs (naive
     census). Survive iff median |relative error| of Chao1 <= 0.5x that of
     S_obs AND Chao1 <= S_true in >= 80% of reps (lower-bound property).
  2. Sigma-clipped stacking (astronomy) x benchmark timing aggregation:
     clean timings N(10, 0.5) ms, 10% contaminated by xU(2,5) spikes,
     n=30 reps per estimate, 2000 trials, estimand = clean mean 10.
     Incumbents: mean, median, min. Survive iff RMSE(sigma-clip) <=
     0.8x RMSE(median) AND <= 0.5x RMSE(mean).
  3. ALS collaborative filtering (music recommendation) x builtin
     recommendation for users/agents: 400 users, 700 items, usage
     generated from segment-topic structure (12 topics, continuous user
     topic weights, item popularity + noise; NOT an exact low-rank model),
     20% of each user's positives held out. Incumbent: popularity ranking.
     Survive iff recall@10(ALS) >= 1.5x recall@10(popularity).
  4. MCTS (Go) x job-shop scheduling sequencing: 12 instances, 8 jobs x
     5 machines, processing times U[5,20]. Budget: 1500 complete schedules
     per arm. Incumbents: best-of-1500 random priority sequences, and
     greedy most-work-remaining dispatch. MCTS: UCB c=0.25 on reward
     -(makespan-LB)/LB, uniform rollouts. Survive iff mean makespan(MCTS)
     <= 0.98x mean makespan(best-of-N random) AND <= mean makespan(greedy).
  5. KMV bottom-k sketch (genomics MinHash family) x near-duplicate
     detection over help/docs corpus: 400 docs, each a set of ~3000
     shingle ids from 2 of 20 topic pools, all 79,800 pairs, k=128.
     Incumbent: exact set-intersection Jaccard. Survive iff mean absolute
     Jaccard error <= 0.05 AND sketch build+compare time <= exact/3.
  6. Ordinary kriging (geology) x spatial interpolation of a demand /
     facility surface: Gaussian field, exponential covariance sigma^2=1,
     range 2 on [0,10]^2, 150 sampled points, 800 prediction points,
     20 fields. Incumbents: IDW p=2, nearest neighbour. Kriging uses the
     TRUE covariance (declared favour; variogram estimation untested).
     Survive iff mean RMSE(kriging) <= 0.85x mean RMSE(IDW).
  7. Hopfield associative memory (neuroscience) x did-you-mean correction
     over a 1000-name catalog: names encoded as dense +-1 trigram
     hypervectors (dim 256), W = P^T P / 256, synchronous dynamics from
     the typo encoding, then nearest stored pattern. Incumbent: difflib
     SequenceMatcher ratio nearest (what mr.py uses). 300 one-edit typos.
     Survive iff accuracy@1(Hopfield) >= accuracy@1(difflib) AND wall
     time <= difflib. Diagnostic only (not verdict): accuracy of nearest
     pattern BEFORE dynamics (hyperdimensional lookup without Hopfield).
"""
import difflib
import math
import time

import numpy as np

rng_global = np.random.default_rng(1092)


def t_med(fn, reps=3):
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        out = fn()
        ts.append(time.perf_counter() - t0)
    return float(np.median(ts)), out


# ---------------------------------------------------------------- 1. Chao1
def spark1():
    rng = np.random.default_rng(11)
    S, n, reps = 300, 2000, 200
    w = 1.0 / np.arange(1, S + 1) ** 1.1
    p = w / w.sum()
    rel_obs, rel_chao, lower = [], [], 0
    for _ in range(reps):
        draws = rng.choice(S, size=n, p=p)
        counts = np.bincount(draws, minlength=S)
        s_obs = int((counts > 0).sum())
        f1 = int((counts == 1).sum())
        f2 = int((counts == 2).sum())
        chao = s_obs + f1 * (f1 - 1) / (2 * (f2 + 1))  # bias-corrected Chao1
        rel_obs.append(abs(s_obs - S) / S)
        rel_chao.append(abs(chao - S) / S)
        lower += chao <= S
    mo, mc = float(np.median(rel_obs)), float(np.median(rel_chao))
    print(f"1 Chao1: median|relerr| S_obs={mo:.4f} Chao1={mc:.4f} "
          f"ratio={mc/mo:.3f} (need <=0.5); Chao1<=S_true in {lower}/{reps} "
          f"(need >=80%) -> {'SURVIVE' if mc <= 0.5*mo and lower >= 0.8*reps else 'DEAD'}")


# ------------------------------------------------------- 2. sigma-clipping
def sigma_clip_mean(x):
    x = np.asarray(x, dtype=float)
    for _ in range(5):
        med = np.median(x)
        mad = np.median(np.abs(x - med)) * 1.4826
        if mad == 0:
            break
        keep = np.abs(x - med) <= 3 * mad
        if keep.all() or keep.sum() < 3:
            x = x[keep] if keep.sum() >= 3 else x
            break
        x = x[keep]
    return float(x.mean())


def spark2():
    rng = np.random.default_rng(22)
    trials, n, mu = 2000, 30, 10.0
    errs = {k: [] for k in ("mean", "median", "min", "clip")}
    for _ in range(trials):
        x = rng.normal(mu, 0.5, n)
        spike = rng.random(n) < 0.10
        x[spike] *= rng.uniform(2, 5, spike.sum())
        errs["mean"].append(x.mean() - mu)
        errs["median"].append(np.median(x) - mu)
        errs["min"].append(x.min() - mu)
        errs["clip"].append(sigma_clip_mean(x) - mu)
    rmse = {k: float(np.sqrt(np.mean(np.square(v)))) for k, v in errs.items()}
    ok = rmse["clip"] <= 0.8 * rmse["median"] and rmse["clip"] <= 0.5 * rmse["mean"]
    print(f"2 sigma-clip: RMSE mean={rmse['mean']:.4f} median={rmse['median']:.4f} "
          f"min={rmse['min']:.4f} clip={rmse['clip']:.4f}; clip/median="
          f"{rmse['clip']/rmse['median']:.3f} (need <=0.8), clip/mean="
          f"{rmse['clip']/rmse['mean']:.3f} (need <=0.5) -> {'SURVIVE' if ok else 'DEAD'}")


# ------------------------------------------------------------- 3. ALS CF
def spark3():
    rng = np.random.default_rng(33)
    U, I, T = 400, 700, 12
    item_topics = np.zeros((I, T))
    for i in range(I):
        ts = rng.choice(T, size=rng.integers(1, 3), replace=False)
        item_topics[i, ts] = rng.uniform(0.6, 1.0, len(ts))
    user_w = rng.gamma(0.7, 1.0, (U, T))          # sparse continuous tastes
    user_w /= user_w.max(axis=1, keepdims=True)
    pop = rng.normal(0, 0.7, I)                    # item popularity
    logit = 2.2 * (user_w @ item_topics.T) + pop - 2.6 + rng.normal(0, 0.5, (U, I))
    R = (rng.random((U, I)) < 1 / (1 + np.exp(-logit))).astype(float)
    train = R.copy()
    test_pos = []
    for u in range(U):
        pos = np.flatnonzero(R[u])
        hold = rng.choice(pos, size=max(1, int(0.2 * len(pos))), replace=False)
        train[u, hold] = 0
        test_pos.append(set(hold.tolist()))
    # popularity incumbent
    pop_rank = np.argsort(-train.sum(axis=0))
    rec_pop = []
    for u in range(U):
        seen = set(np.flatnonzero(train[u]).tolist())
        top = [i for i in pop_rank if i not in seen][:10]
        rec_pop.append(len(set(top) & test_pos[u]) / len(test_pos[u]))
    # implicit ALS (Hu-Koren-Volinsky), rank 16
    K, alpha, lam, iters = 16, 40.0, 0.1, 15
    X = rng.normal(0, 0.1, (U, K))
    Y = rng.normal(0, 0.1, (I, K))
    for _ in range(iters):
        YtY = Y.T @ Y
        for u in range(U):
            idx = np.flatnonzero(train[u])
            A = YtY + alpha * (Y[idx].T @ Y[idx]) + lam * np.eye(K)
            b = (1 + alpha) * Y[idx].sum(axis=0)
            X[u] = np.linalg.solve(A, b)
        XtX = X.T @ X
        for i in range(I):
            idx = np.flatnonzero(train[:, i])
            A = XtX + alpha * (X[idx].T @ X[idx]) + lam * np.eye(K)
            b = (1 + alpha) * X[idx].sum(axis=0)
            Y[i] = np.linalg.solve(A, b)
    scores = X @ Y.T
    scores[train > 0] = -np.inf
    top10 = np.argpartition(-scores, 10, axis=1)[:, :10]
    rec_als = [len(set(top10[u].tolist()) & test_pos[u]) / len(test_pos[u])
               for u in range(U)]
    rp, ra = float(np.mean(rec_pop)), float(np.mean(rec_als))
    print(f"3 ALS-CF: recall@10 popularity={rp:.4f} ALS={ra:.4f} "
          f"ratio={ra/rp:.2f} (need >=1.5); density={R.mean():.3f} "
          f"-> {'SURVIVE' if ra >= 1.5 * rp else 'DEAD'}")


# --------------------------------------------------------------- 4. MCTS
def jssp_eval(seq, mach_of, proc, J, M):
    cnt = [0] * J
    jr = [0] * J
    mr = [0] * M
    for j in seq:
        k = cnt[j]
        m = mach_of[j][k]
        start = jr[j] if jr[j] > mr[m] else mr[m]
        end = start + proc[j][k]
        jr[j] = end
        mr[m] = end
        cnt[j] = k + 1
    return max(jr)


def spark4():
    rng = np.random.default_rng(44)
    J, M, inst, budget = 8, 5, 12, 1500
    res = {"rand": [], "greedy": [], "mcts": []}
    t_mcts = 0.0
    for _ in range(inst):
        mach_of = [rng.permutation(M).tolist() for _ in range(J)]
        proc = [rng.integers(5, 21, M).tolist() for _ in range(J)]
        lb = max(max(sum(proc[j]) for j in range(J)),
                 max(sum(proc[j][mach_of[j].index(m)] for j in range(J))
                     for m in range(M)))
        # best-of-N random
        base = [j for j in range(J) for _ in range(M)]
        best = min(jssp_eval(rng.permutation(base).tolist(), mach_of, proc, J, M)
                   for _ in range(budget))
        res["rand"].append(best)
        # greedy most-work-remaining
        cnt = [0] * J
        jr = [0] * J
        mr = [0] * M
        rem = [sum(proc[j]) for j in range(J)]
        seq = []
        for _step in range(J * M):
            cand = [j for j in range(J) if cnt[j] < M]
            j = max(cand, key=lambda j: (rem[j], -jr[j]))
            k = cnt[j]
            m = mach_of[j][k]
            end = max(jr[j], mr[m]) + proc[j][k]
            jr[j] = mr[m] = end
            rem[j] -= proc[j][k]
            cnt[j] += 1
            seq.append(j)
        res["greedy"].append(max(jr))
        # MCTS
        t0 = time.perf_counter()

        class Node:
            __slots__ = ("cnt", "jr", "mr", "n", "v", "ch", "seq")

            def __init__(s, cnt, jr, mr, seq):
                s.cnt, s.jr, s.mr, s.seq = cnt, jr, mr, seq
                s.n, s.v, s.ch = 0, 0.0, {}

        def apply(node, j):
            k = node.cnt[j]
            m = mach_of[j][k]
            end = max(node.jr[j], node.mr[m]) + proc[j][k]
            cnt = list(node.cnt); cnt[j] += 1
            jr = list(node.jr); jr[j] = end
            mr = list(node.mr); mr[m] = end
            return Node(tuple(cnt), tuple(jr), tuple(mr), node.seq + (j,))

        root = Node((0,) * J, (0,) * J, (0,) * M, ())
        best_mcts = None
        for _sim in range(budget):
            node, path = root, [root]
            while sum(node.cnt) < J * M:
                avail = [j for j in range(J) if node.cnt[j] < M]
                untried = [j for j in avail if j not in node.ch]
                if untried:
                    j = untried[rng.integers(len(untried))]
                    child = apply(node, j)
                    node.ch[j] = child
                    node = child
                    path.append(node)
                    break
                logn = math.log(node.n)
                j = max(avail, key=lambda j: node.ch[j].v / node.ch[j].n
                        + 0.25 * math.sqrt(logn / node.ch[j].n))
                node = node.ch[j]
                path.append(node)
            # rollout from node
            cnt = list(node.cnt); jr = list(node.jr); mr = list(node.mr)
            seq_r = list(node.seq)
            while sum(cnt) < J * M:
                avail = [j for j in range(J) if cnt[j] < M]
                j = avail[rng.integers(len(avail))]
                k = cnt[j]
                m = mach_of[j][k]
                end = max(jr[j], mr[m]) + proc[j][k]
                jr[j] = mr[m] = end
                cnt[j] += 1
                seq_r.append(j)
            makespan = max(jr)
            if best_mcts is None or makespan < best_mcts:
                best_mcts = makespan
            reward = -(makespan - lb) / lb
            for nd in path:
                nd.n += 1
                nd.v += reward
        t_mcts += time.perf_counter() - t0
        res["mcts"].append(best_mcts)
    mr_ = float(np.mean(res["rand"])); mg = float(np.mean(res["greedy"]))
    mm = float(np.mean(res["mcts"]))
    ok = mm <= 0.98 * mr_ and mm <= mg
    print(f"4 MCTS-JSSP: mean makespan best-of-{budget}-random={mr_:.1f} "
          f"greedy-MWR={mg:.1f} MCTS={mm:.1f}; MCTS/random={mm/mr_:.3f} "
          f"(need <=0.98), MCTS time/inst={t_mcts/inst*1000:.0f}ms "
          f"-> {'SURVIVE' if ok else 'DEAD'}")


# ---------------------------------------------------------------- 5. KMV
def spark5():
    rng = np.random.default_rng(55)
    D, topics, pool, per_doc, k = 400, 20, 4000, 3000, 128
    docs = []
    for _ in range(D):
        ts = rng.choice(topics, size=2, replace=False)
        ids = np.concatenate([ts[0] * pool + rng.integers(0, pool, per_doc * 2 // 3),
                              ts[1] * pool + rng.integers(0, pool, per_doc // 3)])
        docs.append(set(ids.tolist()))

    def exact():
        out = []
        for a in range(D):
            da = docs[a]
            for b in range(a + 1, D):
                db = docs[b]
                inter = len(da & db)
                out.append(inter / (len(da) + len(db) - inter))
        return out

    def sketch():
        sketches = []
        for d in docs:
            h = np.array(sorted(d), dtype=np.uint64)
            h = (h ^ (h >> np.uint64(33))) * np.uint64(0xff51afd7ed558ccd)
            h = (h ^ (h >> np.uint64(33))) * np.uint64(0xc4ceb9fe1a85ec53)
            h = h ^ (h >> np.uint64(33))
            sketches.append(set(np.partition(h, k)[:k].tolist()))
        out = []
        for a in range(D):
            sa = sketches[a]
            for b in range(a + 1, D):
                sb = sketches[b]
                union_bottom = sorted(sa | sb)[:k]
                both = sum(1 for x in union_bottom if x in sa and x in sb)
                out.append(both / k)
        return out

    t_exact, exact_j = t_med(exact, reps=1)
    t_sk, est_j = t_med(sketch, reps=1)
    mae = float(np.mean(np.abs(np.array(exact_j) - np.array(est_j))))
    ok = mae <= 0.05 and t_sk <= t_exact / 3
    print(f"5 KMV-sketch: pairs={len(exact_j)} MAE={mae:.4f} (need <=0.05); "
          f"time exact={t_exact:.2f}s sketch(build+compare)={t_sk:.2f}s "
          f"ratio={t_exact/t_sk:.1f}x (need >=3x) -> {'SURVIVE' if ok else 'DEAD'}")


# ------------------------------------------------------------ 6. kriging
def spark6():
    rng = np.random.default_rng(66)
    n_s, n_p, fields, ell = 150, 800, 20, 2.0
    rmse = {"idw": [], "nn": [], "krig": []}
    for _ in range(fields):
        xs = rng.uniform(0, 10, (n_s, 2))
        xp = rng.uniform(0, 10, (n_p, 2))
        X = np.vstack([xs, xp])
        d = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(-1))
        C = np.exp(-d / ell) + 1e-9 * np.eye(len(X))
        z = np.linalg.cholesky(C) @ rng.normal(size=len(X))
        zs, zp = z[:n_s], z[n_s:]
        dsp = d[n_s:, :n_s]                       # pred x sample distances
        w_idw = 1.0 / np.maximum(dsp, 1e-9) ** 2
        pred_idw = (w_idw @ zs) / w_idw.sum(axis=1)
        pred_nn = zs[np.argmin(dsp, axis=1)]
        K = np.exp(-d[:n_s, :n_s] / ell) + 1e-9 * np.eye(n_s)
        A = np.block([[K, np.ones((n_s, 1))], [np.ones((1, n_s)), np.zeros((1, 1))]])
        rhs = np.vstack([np.exp(-dsp.T / ell), np.ones((1, n_p))])
        W = np.linalg.solve(A, rhs)[:n_s]         # kriging weights
        pred_krig = W.T @ zs
        for name, pred in (("idw", pred_idw), ("nn", pred_nn), ("krig", pred_krig)):
            rmse[name].append(float(np.sqrt(np.mean((pred - zp) ** 2))))
    ri, rn, rk = (float(np.mean(rmse[k])) for k in ("idw", "nn", "krig"))
    print(f"6 kriging: mean RMSE IDW={ri:.4f} NN={rn:.4f} kriging={rk:.4f}; "
          f"kriging/IDW={rk/ri:.3f} (need <=0.85) "
          f"-> {'SURVIVE' if rk <= 0.85 * ri else 'DEAD'}")


# ------------------------------------------------------------ 7. Hopfield
def spark7():
    rng = np.random.default_rng(77)
    syl = ["ba", "cor", "del", "fi", "gan", "hel", "in", "jor", "ka", "lim",
           "mor", "na", "os", "par", "qu", "rin", "sol", "ta", "ur", "vel",
           "win", "xa", "yor", "zan", "mi", "tu", "se", "lo", "ra", "vi"]
    names = set()
    while len(names) < 1000:
        names.add("".join(rng.choice(syl, size=rng.integers(3, 5))))
    names = sorted(names)
    D = 256
    cache = {}

    def encode(name):
        v = np.zeros(D)
        s = f"^{name}$"
        for i in range(len(s) - 2):
            tri = s[i:i + 3]
            if tri not in cache:
                import zlib
                cache[tri] = np.random.default_rng(
                    zlib.crc32(tri.encode())).choice([-1.0, 1.0], D)
            v += cache[tri]
        return np.where(v >= 0, 1.0, -1.0)

    P = np.stack([encode(n) for n in names])
    W = (P.T @ P) / D
    np.fill_diagonal(W, 0.0)
    queries = []
    for _ in range(300):
        idx = int(rng.integers(len(names)))
        s = list(names[idx])
        op = int(rng.integers(4))
        pos = int(rng.integers(len(s)))
        if op == 0:
            s[pos] = chr(ord("a") + int(rng.integers(26)))
        elif op == 1 and len(s) > 3:
            del s[pos]
        elif op == 2 and pos < len(s) - 1:
            s[pos], s[pos + 1] = s[pos + 1], s[pos]
        else:
            s.insert(pos, chr(ord("a") + int(rng.integers(26))))
        queries.append(("".join(s), idx))

    def hopfield():
        acc_dyn = acc_pre = 0
        for q, idx in queries:
            x = encode(q)
            acc_pre += int(np.argmax(P @ x)) == idx
            for _ in range(20):
                x_new = np.where(W @ x >= 0, 1.0, -1.0)
                if (x_new == x).all():
                    break
                x = x_new
            acc_dyn += int(np.argmax(P @ x)) == idx
        return acc_dyn / len(queries), acc_pre / len(queries)

    def incumbent():
        acc = 0
        for q, idx in queries:
            best = max(range(len(names)),
                       key=lambda i: difflib.SequenceMatcher(None, q, names[i]).ratio())
            acc += best == idx
        return acc / len(queries)

    t_h, (acc_h, acc_pre) = t_med(hopfield, reps=1)
    t_d, acc_d = t_med(incumbent, reps=1)
    ok = acc_h >= acc_d and t_h <= t_d
    print(f"7 Hopfield: acc@1 Hopfield={acc_h:.3f} (pre-dynamics diagnostic="
          f"{acc_pre:.3f}) difflib={acc_d:.3f}; time Hopfield={t_h:.2f}s "
          f"difflib={t_d:.2f}s -> {'SURVIVE' if ok else 'DEAD'}")


if __name__ == "__main__":
    print(f"loadavg start: { _os.getloadavg() }")
    for fn in (spark1, spark2, spark3, spark4, spark5, spark6, spark7):
        fn()
    print(f"loadavg end: { _os.getloadavg() }")
