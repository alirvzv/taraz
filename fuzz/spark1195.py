#!/usr/bin/env python3
"""Step 1195 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1182 (excluded-mechanism lists are in the
spark1128-fa.md / SPARK-1182-fa.md notes and the spark1169.py header,
which together cover, among others: power-of-two choices, hedged
requests, DDSketch, reverse-mode autodiff, Wagner-Whitin, TinyLFU,
coverage-guided fuzzing, Barnes-Hut, MinHash, SRPT, Gale-Shapley,
Christofides, NSW/HNSW, CUPED, A*, Mo's algorithm, randomized SVD,
RANSAC, Merkle, Sinkhorn, differential evolution, successive halving,
BWT+MTF, reservoir sampling, quadtree NN, skip list, LSM, network
coding, GP Bayesian optimisation, ant colony, union-find).
Candidates rejected BEFORE registration because they already exist in
mr.py (grep 2026-12-30): pcg (preconditioned conjugate gradients),
Clarke-Wright vrp, levinson, icp/procrustes. None of the seven
mechanisms below exists in mr.py or BACKLOG-fa.md under its name
(grep 2026-12-30: "alias method"/vose, "diamond search"/"block
matching", pinch/"heat exchanger", "active learning", "rate
monotonic", celf/"influence maximization", "d-optimal"/fedorov all
0 in both; "edf" occurs only inside other words). No repo code is
imported; plain Python + NumPy only, with exact witnesses inside the
script. Three seeds are declared up front (1195, 602210, 2718281);
a collision survives iff its criterion holds in at least two of the
three seeds. Thresholds below were written before any measurement
and are not moved after.

Pre-registered verdict rules:
  1. Alias method (Vose; discrete-event simulation sampling) x
     categorical sampling over a large support: n=50000 categories,
     p_i proportional to (rank+10)^-0.8, ranks permuted per seed;
     M=200000 draws. Incumbent: inverse-CDF binary search, counted
     comparisons per draw by vectorised bisection on the same CDF.
     Declared op model: one alias draw = 1 uniform + 1 comparison
     = 2 ops (table build O(n) excluded, break-even reported only
     as a diagnostic). Witnesses: exact implied-probability
     reconstruction from the table, and grouped total variation of
     the draws over 100 equal-rank groups. Survives iff mean op
     ratio (alias/binary-search) <= 0.20 AND max implied-probability
     error <= 1e-10 AND grouped TV <= 0.03.
  2. Diamond search (video-codec motion estimation) x block
     matching: 40 trials per seed, fresh smoothed random texture
     (box-blurred Gaussian field, sd 35) per trial, 16x16 block,
     true integer motion uniform in [-14,14]^2, pixel noise sd 1.5
     on the current block, search range +-16. Incumbent/witness:
     full search over all 33x33=1089 candidate positions minimising
     SAD. Diamond search: large diamond pattern (9 points) iterated
     to centre minimum, then small diamond pattern (5 points);
     unique evaluated positions counted. Survives iff mean evaluated
     positions <= 0.15 x 1089 AND diamond motion vector equals the
     full-search motion vector in >= 0.85 of trials.
  3. Pinch analysis / problem-table algorithm (process systems
     engineering) x heat-exchanger-network utility targeting:
     200 stream sets per seed, 4 hot streams (supply U(180,260),
     target U(60,120)) and 4 cold streams (supply U(30,80), target
     U(140,220)), heat-capacity flow rates U(1,4) kW/K, dTmin=10 K.
     Incumbent: no heat integration (hot utility = total cold duty).
     Witness: first-law balance QHmin-QCmin = cold duty - hot duty
     and a feasible heat cascade (all residuals >= 0, pinch
     residual 0). Survives iff mean QHmin / no-integration hot
     utility <= 0.55 AND max balance error <= 1e-9 (kW).
  4. Uncertainty-sampling active learning (machine learning) x
     labelling budget for logistic classification: 16 paired trials
     per seed, d=20 features (6 informative, w norm 2.2, 14 noise),
     labels sign(x.w) with 2% flips (declared), pool 6000, test
     5000 fresh, initial labelled 30, batches of 10 to a total
     budget of 230 labels; logistic regression by Newton iterations,
     L2 lambda=1 (intercept unpenalised) in both arms. Incumbent:
     random acquisition on the identical dataset/initial set/test
     set (paired, declared). Survives iff mean test-accuracy gain
     (active - random) >= 0.012.
  5. Earliest-deadline-first vs rate-monotonic scheduling
     (real-time systems) x periodic task-set schedulability:
     2000 task sets per seed, 5-12 tasks, periods log-uniform
     [10,1000], total utilisation U(0.80,0.95) split by UUniFast,
     deadline = period. RM verdict by exact response-time analysis;
     EDF verdict by the exact utilisation test U<=1 (theorem,
     declared as the witness, not a discovery). Survives iff the
     EDF schedulable fraction exceeds the RM fraction by >= 0.15.
  6. CELF lazy greedy (social-network influence maximisation,
     submodular optimisation) x seed-set selection under the
     independent-cascade model: 6 trials per seed, directed
     Erdos-Renyi graph n=150, mean out-degree 6, activation
     probability 0.12 per edge (subcritical regime, declared),
     objective = mean reachable-set size over R=120 sampled
     live-edge graphs, k=10 seeds. Incumbent: naive greedy
     evaluating every non-selected candidate each round. One
     marginal-gain evaluation = gain computed over all R live
     graphs (declared unit). Survives iff CELF evaluations
     <= 0.35 x naive evaluations AND CELF objective >= 0.999 x
     naive objective.
  7. Fedorov exchange D-optimal design (design of experiments) x
     exact experimental design for a quadratic response surface:
     candidate grid 11x11 over [-1,1]^2, model [1,x,y,x^2,xy,y^2]
     (p=6), exact design size n=12, replicates allowed in both
     arms (declared). 8 Fedorov runs from random starts per seed,
     exchange ratio by the determinant-lemma formula, verified
     against brute-force slogdet at every accepted swap.
     Incumbent: 300 random designs (with replacement) per seed,
     median taken. Survives iff mean det(X'X) ratio (Fedorov /
     random median) >= 2.0 AND mean max-prediction-variance ratio
     over the candidate grid <= 0.70.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import heapq
import math

import numpy as np

SEEDS = [1195, 602210, 2718281]


# 1. Alias method ----------------------------------------------------------
def c1(rng):
    n, m = 50000, 200000
    ranks = np.arange(n)
    p = (ranks + 10.0) ** -0.8
    p /= p.sum()
    group_of_rank = ranks // 500          # 100 equal-rank groups
    perm = rng.permutation(n)             # category i gets rank perm[i]
    p_cat = np.empty(n)
    p_cat[perm] = p                       # p_cat[category] by its rank
    group_cat = np.empty(n, dtype=int)
    group_cat[perm] = group_of_rank
    # Vose alias table
    scaled = p_cat * n
    prob = np.zeros(n)
    alias = np.arange(n)
    small = [i for i in range(n) if scaled[i] < 1.0]
    large = [i for i in range(n) if scaled[i] >= 1.0]
    while small and large:
        s = small.pop()
        l = large.pop()
        prob[s] = scaled[s]
        alias[s] = l
        scaled[l] = scaled[l] - (1.0 - scaled[s])
        (small if scaled[l] < 1.0 else large).append(l)
    for i in small + large:
        prob[i] = 1.0
    # exact implied-probability witness
    implied = prob / n + np.bincount(alias, weights=1.0 - prob,
                                      minlength=n) / n
    max_err = float(np.abs(implied - p_cat).max())
    # alias draws
    col = rng.integers(0, n, m)
    coin = rng.random(m)
    draws = np.where(coin < prob[col], col, alias[col])
    emp = np.bincount(group_cat[draws], minlength=100) / m
    theo = np.bincount(group_cat, weights=p_cat, minlength=100)
    tv = 0.5 * float(np.abs(emp - theo).sum())
    # incumbent: inverse-CDF binary search, counted comparisons
    cdf = np.cumsum(p_cat)
    u = rng.random(m)
    lo = np.zeros(m, dtype=np.int64)
    hi = np.full(m, n - 1, dtype=np.int64)
    comps = np.zeros(m, dtype=np.int64)
    active = lo < hi
    while active.any():
        mid = (lo + hi) // 2
        go_right = cdf[mid] < u
        lo = np.where(active & go_right, mid + 1, lo)
        hi = np.where(active & ~go_right, mid, hi)
        comps += active
        active = lo < hi
    mean_comp = float(comps.mean())
    ratio = 2.0 / mean_comp
    breakeven = 5.0 * n / (mean_comp - 2.0)   # diagnostic, declared model
    ok = ratio <= 0.20 and max_err <= 1e-10 and tv <= 0.03
    return ok, (f"op ratio {ratio:.4f} (2 vs {mean_comp:.2f} comps), "
                f"max implied-p err {max_err:.2e}, grouped TV {tv:.4f}, "
                f"diagnostic break-even ~{breakeven:.0f} draws")


# 2. Diamond search block matching -----------------------------------------
def _blur(a, r):
    pad = np.pad(a, r, mode="edge")
    cs = np.cumsum(np.cumsum(pad, axis=0), axis=1)
    cs = np.pad(cs, ((1, 0), (1, 0)), mode="constant")
    w = 2 * r + 1
    out = (cs[w:, w:] - cs[:-w, w:] - cs[w:, :-w] + cs[:-w, :-w])
    return out / (w * w)


def c2(rng):
    trials, blk, sr = 40, 16, 16
    evals, recovered, sad_ratios = [], 0, []
    ldsp = [(0, 0), (2, 0), (-2, 0), (0, 2), (0, -2),
            (1, 1), (1, -1), (-1, 1), (-1, -1)]
    sdsp = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)]
    for _ in range(trials):
        tex = _blur(_blur(rng.normal(0, 1, (192, 192)), 2), 2)
        tex = 128 + 35 * tex / tex.std()
        by = bx = 80
        dy, dx = rng.integers(-14, 15, 2)
        cur = tex[by + dy:by + dy + blk, bx + dx:bx + dx + blk] \
            + rng.normal(0, 1.5, (blk, blk))
        # full-search witness over offsets [-16,16]^2
        window = tex[by - sr:by + sr + blk, bx - sr:bx + sr + blk]
        patches = np.lib.stride_tricks.sliding_window_view(
            window, (blk, blk))[:2 * sr + 1, :2 * sr + 1]
        sad_full = np.abs(patches - cur).sum(axis=(2, 3))
        fi = int(np.argmin(sad_full))
        full_mv = (fi % (2 * sr + 1) - sr, fi // (2 * sr + 1) - sr)
        # diamond search
        cache = {}

        def sad_at(ox, oy):
            if (ox, oy) not in cache:
                patch = tex[by + oy:by + oy + blk, bx + ox:bx + ox + blk]
                cache[(ox, oy)] = float(np.abs(patch - cur).sum())
            return cache[(ox, oy)]

        centre = (0, 0)
        for _step in range(60):
            pts = [(min(sr, max(-sr, centre[0] + px)),
                    min(sr, max(-sr, centre[1] + py))) for px, py in ldsp]
            best = min(set(pts),
                       key=lambda q: (sad_at(*q),
                                      abs(q[0] - centre[0])
                                      + abs(q[1] - centre[1]), q))
            if best == centre:
                break
            centre = best
        pts = [(min(sr, max(-sr, centre[0] + px)),
                min(sr, max(-sr, centre[1] + py))) for px, py in sdsp]
        final = min(set(pts), key=lambda q: (sad_at(*q), q))
        evals.append(len(cache))
        recovered += int(final == full_mv)
        sad_ratios.append(sad_at(*final) / float(sad_full.min()))
    mean_eval = float(np.mean(evals))
    ratio = mean_eval / float((2 * sr + 1) ** 2)
    rec = recovered / trials
    ok = ratio <= 0.15 and rec >= 0.85
    return ok, (f"evaluated {mean_eval:.1f}/1089 positions (ratio "
                f"{ratio:.4f}), MV recovery {rec:.3f}, mean SAD ratio "
                f"{float(np.mean(sad_ratios)):.4f}")


# 3. Pinch analysis ---------------------------------------------------------
def _pinch(hot, cold, dtmin):
    # hot/cold rows: (supply, target, CP); shifted temps
    temps = sorted({s - dtmin / 2 for s, t, cp in hot}
                   | {t - dtmin / 2 for s, t, cp in hot}
                   | {s + dtmin / 2 for s, t, cp in cold}
                   | {t + dtmin / 2 for s, t, cp in cold}, reverse=True)
    cascade = [0.0]
    for hi_t, lo_t in zip(temps[:-1], temps[1:]):
        mid = 0.5 * (hi_t + lo_t)
        width = hi_t - lo_t
        cp_hot = sum(cp for s, t, cp in hot
                     if t - dtmin / 2 <= mid <= s - dtmin / 2)
        cp_cold = sum(cp for s, t, cp in cold
                      if s + dtmin / 2 <= mid <= t + dtmin / 2)
        cascade.append(cascade[-1] + (cp_hot - cp_cold) * width)
    qh = -min(0.0, min(cascade))
    qc = qh + cascade[-1]
    return qh, qc


def c3(rng):
    trials = 200
    ratios, ratios20, bal_err = [], [], 0.0
    for _ in range(trials):
        hot, cold = [], []
        for _i in range(4):
            hot.append((rng.uniform(180, 260), rng.uniform(60, 120),
                        rng.uniform(1, 4)))
            cold.append((rng.uniform(30, 80), rng.uniform(140, 220),
                         rng.uniform(1, 4)))
        qh, qc = _pinch(hot, cold, 10.0)
        qh20, _qc20 = _pinch(hot, cold, 20.0)
        hot_duty = sum(cp * (s - t) for s, t, cp in hot)
        cold_duty = sum(cp * (t - s) for s, t, cp in cold)
        ratios.append(qh / cold_duty)
        ratios20.append(qh20 / cold_duty)
        bal_err = max(bal_err, abs((qh - qc) - (cold_duty - hot_duty)))
    mean_ratio = float(np.mean(ratios))
    ok = mean_ratio <= 0.55 and bal_err <= 1e-9
    return ok, (f"mean QHmin/no-integration {mean_ratio:.4f} "
                f"(dTmin=20 diagnostic {float(np.mean(ratios20)):.4f}), "
                f"max balance err {bal_err:.2e} kW")


# 4. Active learning --------------------------------------------------------
def _fit_logistic(X, y, lam=1.0):
    n, d = X.shape
    Xb = np.hstack([X, np.ones((n, 1))])
    w = np.zeros(d + 1)
    pen = np.full(d + 1, lam)
    pen[-1] = 0.0
    for _ in range(30):
        z = Xb @ w
        p = 1.0 / (1.0 + np.exp(-z))
        g = Xb.T @ (p - y) + pen * w
        s = p * (1.0 - p)
        H = Xb.T @ (Xb * s[:, None]) + np.diag(pen + 1e-8)
        step = np.linalg.solve(H, g)
        w -= step
        if np.abs(step).max() < 1e-10:
            break
    return w


def _predict(w, X):
    z = X @ w[:-1] + w[-1]
    return 1.0 / (1.0 + np.exp(-z))


def c4(rng):
    trials, d, pool_n, test_n = 16, 20, 6000, 5000
    gains, acc_a, acc_r = [], [], []
    for _ in range(trials):
        w_true = np.zeros(d)
        w_true[:6] = rng.normal(0, 1, 6)
        w_true *= 2.2 / np.linalg.norm(w_true)

        def make(n):
            X = rng.normal(0, 1, (n, d))
            y = (X @ w_true > 0).astype(float)
            flip = rng.random(n) < 0.02
            y[flip] = 1.0 - y[flip]
            return X, y

        X_pool, y_pool = make(pool_n)
        X_test, y_test = make(test_n)
        init = rng.choice(pool_n, 30, replace=False)
        arms = {}
        for arm in ("active", "random"):
            labelled = list(init)
            labelled_set = set(int(i) for i in init)
            while len(labelled) < 230:
                w = _fit_logistic(X_pool[labelled], y_pool[labelled])
                unlab = np.array([i for i in range(pool_n)
                                  if i not in labelled_set])
                if arm == "active":
                    p = _predict(w, X_pool[unlab])
                    pick = unlab[np.argsort(np.abs(p - 0.5))[:10]]
                else:
                    pick = rng.choice(unlab, 10, replace=False)
                labelled.extend(int(i) for i in pick)
                labelled_set.update(int(i) for i in pick)
            w = _fit_logistic(X_pool[labelled], y_pool[labelled])
            acc = float(np.mean((_predict(w, X_test) > 0.5)
                                == (y_test > 0.5)))
            arms[arm] = acc
        acc_a.append(arms["active"])
        acc_r.append(arms["random"])
        gains.append(arms["active"] - arms["random"])
    mean_gain = float(np.mean(gains))
    ok = mean_gain >= 0.012
    return ok, (f"test acc active {float(np.mean(acc_a)):.4f} vs random "
                f"{float(np.mean(acc_r)):.4f}, mean paired gain "
                f"{mean_gain:+.4f} at 230 labels")


# 5. EDF vs rate-monotonic --------------------------------------------------
def c5(rng):
    sets = 2000
    rm_ok = 0
    band = [[0, 0], [0, 0]]     # [rm_ok, total] for U<0.875, U>=0.875
    for _ in range(sets):
        n = int(rng.integers(5, 13))
        total_u = rng.uniform(0.80, 0.95)
        # UUniFast split
        utils, sum_u = [], total_u
        for i in range(1, n):
            next_sum = sum_u * rng.random() ** (1.0 / (n - i))
            utils.append(sum_u - next_sum)
            sum_u = next_sum
        utils.append(sum_u)
        utils = np.array(utils)
        rng.shuffle(utils)
        periods = np.exp(rng.uniform(math.log(10), math.log(1000), n))
        execs = utils * periods
        order = np.argsort(periods)          # RM priority: short period
        sched = True
        for pos, idx in enumerate(order):
            r = execs[idx]
            for _it in range(10000):
                r_new = execs[idx] + sum(
                    math.ceil(r / periods[j] - 1e-12) * execs[j]
                    for j in order[:pos])
                if r_new > periods[idx] + 1e-9:
                    sched = False
                    break
                if abs(r_new - r) < 1e-10:
                    r = r_new
                    break
                r = r_new
            if not sched:
                break
        rm_ok += int(sched)
        b = 0 if total_u < 0.875 else 1
        band[b][0] += int(sched)
        band[b][1] += 1
    rm_frac = rm_ok / sets
    advantage = 1.0 - rm_frac      # EDF fraction is 1.0 (U<=0.95<1)
    ok = advantage >= 0.15
    return ok, (f"RM schedulable {rm_frac:.4f} vs EDF 1.0000, advantage "
                f"{advantage:.4f}; RM by U band "
                f"{band[0][0] / max(band[0][1], 1):.3f} (U<0.875), "
                f"{band[1][0] / max(band[1][1], 1):.3f} (U>=0.875)")


# 6. CELF lazy greedy -------------------------------------------------------
def c6(rng):
    trials, n, k, reps = 6, 150, 10, 120
    ratios, obj_ratios, spreads = [], [], []
    for _ in range(trials):
        adj = rng.random((n, n)) < 6.0 / (n - 1)
        np.fill_diagonal(adj, False)
        # reachable bitsets per live-edge graph
        reach = []
        for _g in range(reps):
            live = adj & (rng.random((n, n)) < 0.12)
            live_adj = [[int(v) for v in np.flatnonzero(live[i])]
                        for i in range(n)]
            masks = []
            for src in range(n):
                seen = 1 << src
                stack = [src]
                while stack:
                    u = stack.pop()
                    for v in live_adj[u]:
                        if not (seen >> v) & 1:
                            seen |= 1 << v
                            stack.append(v)
                masks.append(seen)
            reach.append(masks)

        def gain(cand, covered, cur_total):
            tot = 0
            for g in range(reps):
                tot += (covered[g] | reach[g][cand]).bit_count()
            return tot / reps - cur_total / reps

        # naive greedy
        covered = [0] * reps
        cur_total = 0
        selected, naive_evals = [], 0
        for _r in range(k):
            best, best_gain = None, -1.0
            for cand in range(n):
                if cand in selected:
                    continue
                naive_evals += 1
                gv = gain(cand, covered, cur_total)
                if gv > best_gain:
                    best, best_gain = cand, gv
            selected.append(best)
            for g in range(reps):
                covered[g] |= reach[g][best]
            cur_total = sum(c.bit_count() for c in covered)
        naive_obj = cur_total / reps
        # CELF lazy greedy
        covered = [0] * reps
        cur_total = 0
        selected, celf_evals = [], 0
        heap = []
        for cand in range(n):
            celf_evals += 1
            heapq.heappush(heap, (-gain(cand, covered, cur_total), cand, 0))
        for rnd in range(k):
            while True:
                neg_gain, cand, stamp = heapq.heappop(heap)
                if stamp == rnd:
                    chosen = cand
                    break
                celf_evals += 1
                gv = gain(cand, covered, cur_total)
                heapq.heappush(heap, (-gv, cand, rnd))
            selected.append(chosen)
            for g in range(reps):
                covered[g] |= reach[g][chosen]
            cur_total = sum(c.bit_count() for c in covered)
        celf_obj = cur_total / reps
        ratios.append(celf_evals / naive_evals)
        obj_ratios.append(celf_obj / naive_obj)
        spreads.append(naive_obj)
    mean_ratio = float(np.mean(ratios))
    mean_obj = float(np.mean(obj_ratios))
    ok = mean_ratio <= 0.35 and mean_obj >= 0.999
    return ok, (f"CELF/naive evaluations {mean_ratio:.4f} "
                f"(naive {k * n - k * (k - 1) // 2}), objective ratio "
                f"{mean_obj:.5f}, mean spread {float(np.mean(spreads)):.1f}"
                f"/{n} nodes")


# 7. Fedorov exchange D-optimal design --------------------------------------
def c7(rng):
    grid = np.linspace(-1, 1, 11)
    gx, gy = np.meshgrid(grid, grid)
    x, y = gx.ravel(), gy.ravel()
    V = np.column_stack([np.ones_like(x), x, y, x * x, x * y, y * y])
    n_cand, n_des = V.shape[0], 12
    # random-design incumbent
    rand_idx = rng.integers(0, n_cand, (300, n_des))
    X_rand = V[rand_idx]                              # (300,12,6)
    M_rand = np.einsum("rni,rnj->rij", X_rand, X_rand)
    sign, logdet_rand = np.linalg.slogdet(M_rand)
    logdet_rand = np.where(sign > 0, logdet_rand, -np.inf)
    med_logdet = float(np.median(logdet_rand))
    inv_rand = np.linalg.pinv(M_rand)
    pred_rand = np.einsum("ij,rjk,ik->ri", V, inv_rand, V)
    med_maxpred = float(np.median(pred_rand.max(axis=1)))
    # Fedorov exchange runs
    det_ratios, pred_ratios, verify_err = [], [], 0.0
    for _run in range(8):
        while True:
            idx = rng.integers(0, n_cand, n_des)
            s, ld = np.linalg.slogdet(V[idx].T @ V[idx])
            if s > 0:
                break
        for _it in range(200):
            X = V[idx]
            M = X.T @ X
            Minv = np.linalg.inv(M)
            A = V @ Minv
            d_cand = np.einsum("ij,ij->i", A, V)
            cross = A @ X.T                           # (cand, design)
            d_des = np.einsum("ij,ij->i", X @ Minv, X)
            ratio = (1.0 - d_des)[None, :] * (1.0 + d_cand)[:, None] \
                + cross ** 2
            flat = int(np.argmax(ratio))
            j, i = flat // n_des, flat % n_des
            if ratio[j, i] <= 1.0 + 1e-10:
                break
            old_ld = np.linalg.slogdet(M)[1]
            idx[i] = j
            new_ld = np.linalg.slogdet(V[idx].T @ V[idx])[1]
            verify_err = max(verify_err,
                             abs(math.exp(new_ld - old_ld) - ratio[j, i])
                             / ratio[j, i])
        X = V[idx]
        M = X.T @ X
        ld = np.linalg.slogdet(M)[1]
        det_ratios.append(math.exp(ld - med_logdet))
        pred = np.einsum("ij,jk,ik->i", V, np.linalg.inv(M), V)
        pred_ratios.append(float(pred.max()) / med_maxpred)
    mean_det = float(np.mean(det_ratios))
    mean_pred = float(np.mean(pred_ratios))
    ok = mean_det >= 2.0 and mean_pred <= 0.70
    return ok, (f"det ratio vs random median {mean_det:.2f}, max-pred-var "
                f"ratio {mean_pred:.4f} (random median max pred var "
                f"{med_maxpred:.3f}), exchange-formula verify err "
                f"{verify_err:.2e}")


COLLISIONS = [
    ("1 alias-method sampling", c1),
    ("2 diamond-search block matching", c2),
    ("3 pinch analysis HEN", c3),
    ("4 active learning uncertainty", c4),
    ("5 EDF vs rate-monotonic", c5),
    ("6 CELF lazy greedy influence", c6),
    ("7 Fedorov D-optimal design", c7),
]


def main():
    for name, fn in COLLISIONS:
        wins = 0
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            ok, detail = fn(rng)
            wins += int(ok)
            print(f"{name} seed={seed}: {'PASS' if ok else 'FAIL'} {detail}")
        print(f"{name}: {'SURVIVES' if wins >= 2 else 'DEAD'} "
              f"({wins}/3 seeds)")


if __name__ == "__main__":
    main()
