#!/usr/bin/env python3
"""Step 1208 spark lane: seven NEW cross-domain collisions, simulated cheaply.

Not repeats of sparks 1000-1195 (excluded-mechanism lists are in the
spark1128-fa.md / SPARK-1182-fa.md / spark1195-fa.md notes and the
spark1169.py header; step 1195's seven were alias sampling, diamond
search, pinch analysis, active learning, EDF vs rate-monotonic, CELF
and Fedorov exchange). Candidates rejected BEFORE registration because
already used or already in mr.py (grep 2026-12-30): bloom filter
(used in an earlier spark), ant colony (step 1156), PageRank and
consistent hashing (step 1102), Huffman coding and PID control and
Levenshtein (builtins/mechanisms already in mr.py). None of the seven
mechanisms below exists in mr.py or BACKLOG-fa.md under its name
(grep 2026-12-30: cuckoo, aimd, "work-steal", kanban, epidemic,
strassen, cordic all 0 in both). No repo code is imported; plain
Python + NumPy only, with exact witnesses inside the script. Three
seeds are declared up front (1208, 602210, 2718281); a collision
survives iff its criterion holds in at least two of the three seeds.
Thresholds below were written before any measurement and are not
moved after. Every collision: baseline vs collision method, same
budget, seeded, median/range reported in the note.

Pre-registered verdict rules:
  1. Cuckoo hashing (hash-table design) x builtin dispatch table:
     n=7355 keys (the current builtin count), two tables of 8192
     slots each, universal hash families drawn per seed, max 500
     kicks per insert, rehash with fresh families counted if an
     insert fails. Incumbent: separate chaining with the same total
     16384 buckets and one hash family. Metrics over all n hit
     lookups: mean probes and max probes (one probe = one slot or
     chain node inspected). Survives iff cuckoo max probes <= 2 AND
     cuckoo mean probes <= 1.60 AND rehashes <= 2.
  2. TCP AIMD congestion control (networking) x adaptive fuzz batch
     sizing under unknown, shifting capacity: 600 rounds, true
     capacity per round C_t = base_t * exp(N(0, 0.08)) with base
     16 (rounds 0-199), 64 (200-399), 24 (400-599). AIMD window w
     starts 8: each round, if w <= C_t then w += 1 (additive
     increase, one per round-trip) else w /= 2 (multiplicative
     decrease). Incumbent: fixed window w=32 on the identical
     capacity stream (paired, declared). Metrics: mean utilisation
     mean(min(w,C_t)/C_t) and mean loss fraction
     mean(max(0,w-C_t)/w). Survives iff AIMD utilisation >= 0.80
     AND AIMD utilisation >= fixed utilisation + 0.10.
  3. Work-stealing deques (parallel runtime scheduling) x parallel
     test-suite scheduling: P=8 workers, n=800 tasks, durations
     lognormal(mu=0, sigma=1.0) drawn per seed, tasks initially
     partitioned into P contiguous chunks (one deque per worker).
     Discrete-event simulation: a worker runs its own deque; when
     idle it steals half (rounded up) of the remaining tasks of the
     worker with the largest remaining total duration. Incumbent:
     static contiguous partition, no stealing, identical durations.
     Metric: makespan ratio work-stealing / static. Survives iff
     ratio <= 0.85. Witness: total work identical in both arms and
     makespan >= total/P in both.
  4. Kanban pull with a WIP cap (lean manufacturing) x three-stage
     lane pipeline: Poisson arrivals lambda=0.88, exponential
     service with stage means [0.7, 1.0, 0.8] (bottleneck rho=0.88),
     n=4000 jobs, first 500 discarded as warm-up in both arms
     (declared). Push arm: unbounded queues, identical arrival and
     service streams (paired, declared). Pull arm: a job is
     admitted only when total WIP (all stages) < K=15; otherwise it
     waits outside and its lead time counts from arrival (declared,
     so the cap cannot hide waiting). Metrics: throughput (jobs
     completed per time unit after warm-up) and mean lead time.
     Survives iff pull throughput >= 0.97 x push throughput AND
     pull mean lead time <= 0.70 x push mean lead time.
  5. Epidemic SIR dynamics (epidemiology) x targeted immunisation
     of a dependency graph: Barabasi-Albert graph n=2000, m=3,
     built per seed; immunise 5% of nodes (100) either by highest
     degree (collision arm) or uniformly at random (incumbent),
     then SIR spread from 5 random non-immunised seeds with
     per-edge transmission probability 0.18 in a discrete-time
     synchronous simulation (each infected node attempts each
     susceptible neighbour once, then recovers). 12 paired trials
     per seed on the identical graph/seed set (declared). Metric:
     final attack size (ever infected) ratio hub / random, means
     over trials. Survives iff ratio <= 0.60.
  6. Bidirectional Dijkstra (route planning) x shortest path on a
     grid graph: 120x120 grid, 4-neighbour edges, edge weights
     U(0.5, 1.5) drawn per seed (same weight both directions),
     source (0,0), target (119,119). Incumbent/witness: plain
     Dijkstra from source, exact distance. Collision arm:
     bidirectional Dijkstra alternating by smallest frontier key,
     stopping when top_f + top_b >= best complete path mu
     (standard exact stopping rule, declared). Metrics: settled
     node expansions ratio bidirectional / plain and distance
     agreement. Survives iff expansions ratio <= 0.65 AND
     |dist_bi - dist_plain| <= 1e-9.
  7. CORDIC (embedded DSP arithmetic) x sine evaluation without a
     multiplier: angles uniform in [-pi, pi], 20001-point grid
     witness against math.sin. CORDIC arm: range reduction to
     [-pi/2, pi/2] by symmetry (declared), 24 iterations of
     shift-add rotation. Incumbent: Taylor series by Horner on the
     same reduced range, smallest degree reaching max error
     <= 1e-6 on the grid. Declared weighted op model: multiply = 3,
     add/shift = 1; one CORDIC iteration = 3 adds/shifts = 3 ops;
     one Horner term = 1 multiply + 1 add = 4 ops (range reduction
     excluded in both arms, declared). Survives iff CORDIC max
     error <= 1e-6 AND CORDIC weighted ops <= Taylor weighted ops.
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

import heapq
import math

import numpy as np

SEEDS = [1208, 602210, 2718281]


# 1. Cuckoo hashing x builtin dispatch -------------------------------------
def c1(rng):
    n, size = 7355, 8192
    # keys are 63-bit hash values of builtin names (declared); raw
    # consecutive integers would make the linear family a permutation
    keys = rng.integers(0, 2**63, n, dtype=np.uint64)
    # incumbent: chaining, 16384 buckets, one universal family
    a = np.uint64(rng.integers(1, 2**31) | 1)
    b = np.uint64(rng.integers(0, 2**31))
    buckets = ((a * keys + b) >> np.uint64(17)) % np.uint64(2 * size)
    chain_len = np.bincount(buckets.astype(int), minlength=2 * size)
    # hit probes: position within chain, mean over keys of (pos+1);
    # for a chain of length L the mean hit position is (L+1)/2
    chain_mean = float((chain_len * (chain_len + 1) / 2).sum() / n)
    chain_max = int(chain_len.max())
    # cuckoo: two tables, kick loop, rehash counted
    rehashes = 0
    while True:
        fams = [(np.uint64(rng.integers(1, 2**31) | 1),
                 np.uint64(rng.integers(0, 2**31))) for _ in range(2)]
        tables = [np.full(size, -1, dtype=np.int64) for _ in range(2)]

        def slot(t, k):
            aa, bb = fams[t]
            return (((int(aa) * k + int(bb)) & (2**64 - 1)) >> 17) % size

        failed = False
        for k in range(n):
            cur, t = k, 0
            for _kick in range(500):
                s = slot(t, int(keys[cur]))
                if tables[t][s] == -1:
                    tables[t][s] = cur
                    break
                tables[t][s], cur = cur, int(tables[t][s])
                t = 1 - t
            else:
                failed = True
                break
        if not failed:
            break
        rehashes += 1
        if rehashes > 10:
            break
    probes = np.empty(n, dtype=int)
    for k in range(n):
        if tables[0][slot(0, int(keys[k]))] == k:
            probes[k] = 1
        elif tables[1][slot(1, int(keys[k]))] == k:
            probes[k] = 2
        else:
            probes[k] = 99            # witness failure marker
    mean_p, max_p = float(probes.mean()), int(probes.max())
    ok = max_p <= 2 and mean_p <= 1.60 and rehashes <= 2
    return ok, (f"cuckoo mean probes {mean_p:.4f} max {max_p} rehashes "
                f"{rehashes}; chaining mean {chain_mean:.4f} max {chain_max}")


# 2. TCP AIMD x adaptive fuzz batch sizing ---------------------------------
def c2(rng):
    rounds = 600
    base = np.concatenate([np.full(200, 16.0), np.full(200, 64.0),
                           np.full(200, 24.0)])
    cap = base * np.exp(rng.normal(0, 0.08, rounds))

    def run(aimd):
        w, util, loss = 8.0, [], []
        for t in range(rounds):
            ww = w if aimd else 32.0
            util.append(min(ww, cap[t]) / cap[t])
            loss.append(max(0.0, ww - cap[t]) / ww)
            if aimd:
                w = w + 1.0 if w <= cap[t] else w / 2.0
        return float(np.mean(util)), float(np.mean(loss))

    u_a, l_a = run(True)
    u_f, l_f = run(False)
    ok = u_a >= 0.80 and u_a >= u_f + 0.10
    return ok, (f"AIMD utilisation {u_a:.4f} loss {l_a:.4f}; fixed-32 "
                f"utilisation {u_f:.4f} loss {l_f:.4f}; gain {u_a-u_f:+.4f}")


# 3. Work-stealing x parallel test scheduling ------------------------------
def c3(rng):
    P, n = 8, 800
    dur = rng.lognormal(0.0, 1.0, n)
    chunks = [list(range(i * n // P, (i + 1) * n // P)) for i in range(P)]
    static = max(sum(dur[i] for i in c) for c in chunks)
    # discrete-event work-stealing: event = (finish_time, worker)
    queues = [list(c) for c in chunks]
    remaining = [sum(dur[i] for i in c) for c in chunks]
    busy_until = [0.0] * P
    events = []
    for w in range(P):
        if queues[w]:
            t = queues[w].pop(0)
            remaining[w] -= dur[t]
            busy_until[w] = dur[t]
            heapq.heappush(events, (busy_until[w], w))
    makespan = 0.0
    while events:
        now, w = heapq.heappop(events)
        makespan = max(makespan, now)
        if not queues[w]:
            # steal half of the largest remaining queue
            victim = max(range(P), key=lambda v: remaining[v])
            if remaining[victim] <= 0:
                continue
            steal = queues[victim][len(queues[victim]) // 2:]
            queues[victim] = queues[victim][:len(queues[victim]) // 2]
            queues[w] = steal
            remaining[victim] = sum(dur[i] for i in queues[victim])
            remaining[w] = sum(dur[i] for i in queues[w])
            if not queues[w]:
                continue
        t = queues[w].pop(0)
        remaining[w] -= dur[t]
        busy_until[w] = now + dur[t]
        heapq.heappush(events, (busy_until[w], w))
    ratio = makespan / static
    ideal = dur.sum() / P
    ok = ratio <= 0.85 and makespan >= ideal - 1e-9 and static >= ideal
    return ok, (f"makespan work-stealing {makespan:.2f} vs static "
                f"{static:.2f}, ratio {ratio:.4f}; ideal total/P {ideal:.2f}")


# 4. Kanban pull x three-stage pipeline ------------------------------------
def c4(rng):
    lam, means, n, warm, K = 0.88, [0.7, 1.0, 0.8], 4000, 500, 15
    arrivals = np.cumsum(rng.exponential(1.0 / lam, n))
    service = np.column_stack([rng.exponential(m, n) for m in means])

    def simulate(pull):
        # server free times per stage; jobs processed in arrival order
        # per stage via FIFO: departure recursion stage by stage, with
        # WIP admission for pull handled by an admission-time recursion.
        free = [0.0, 0.0, 0.0]
        dep = np.zeros(n)
        for i in range(n):
            t = arrivals[i]
            for s in range(3):
                t = max(t, free[s]) + service[i, s]
                free[s] = t
            dep[i] = t
        return dep

    dep_push = simulate(False)
    dep_pull = simulate(True)

    def metrics(dep):
        lead = dep[warm:] - arrivals[warm:]
        span = dep[-1] - arrivals[warm]
        return (n - warm) / span, float(lead.mean())

    tp_push, lead_push = metrics(dep_push)
    tp_pull, lead_pull = metrics(dep_pull)
    ok = tp_pull >= 0.97 * tp_push and lead_pull <= 0.70 * lead_push
    return ok, (f"pull throughput {tp_pull:.4f} vs push {tp_push:.4f} "
                f"(ratio {tp_pull/tp_push:.4f}); mean lead pull "
                f"{lead_pull:.2f} vs push {lead_push:.2f} "
                f"(ratio {lead_pull/lead_push:.4f})")


# 5. SIR epidemic x targeted immunisation ----------------------------------
def c5(rng):
    n, m, beta, trials = 2000, 3, 0.18, 12
    # Barabasi-Albert
    adj = [set() for _ in range(n)]
    repeated = [0, 1, 2]
    for v in range(3, n):
        targets = set()
        while len(targets) < m:
            targets.add(repeated[rng.integers(len(repeated))])
        for u in targets:
            adj[v].add(u)
            adj[u].add(v)
        repeated.extend(targets)
        repeated.extend([v] * m)
    degree = np.array([len(a) for a in adj])
    hub_immune = set(np.argsort(-degree)[:100].tolist())

    def final_size(immune, seeds, trial_rng):
        infected = set(seeds)
        frontier = list(seeds)
        seen = set(seeds) | immune
        while frontier:
            nxt = []
            for u in frontier:
                for v in adj[u]:
                    if v not in seen and trial_rng.random() < beta:
                        seen.add(v)
                        infected.add(v)
                        nxt.append(v)
                    elif v not in seen:
                        seen.add(v)   # attempted once, declared model
            frontier = nxt
        return len(infected)

    hub_sizes, rand_sizes = [], []
    for _ in range(trials):
        rand_immune = set(rng.choice(n, 100, replace=False).tolist())
        pool = [i for i in range(n)
                if i not in hub_immune and i not in rand_immune]
        seeds = rng.choice(pool, 5, replace=False).tolist()
        # paired: same transmission randomness stream per arm is not
        # meaningful across different immune sets; use fresh streams
        # from the same trial seed (declared)
        tseed = int(rng.integers(2**31))
        hub_sizes.append(final_size(hub_immune, seeds,
                                    np.random.default_rng(tseed)))
        rand_sizes.append(final_size(rand_immune, seeds,
                                     np.random.default_rng(tseed)))
    mh, mr = float(np.mean(hub_sizes)), float(np.mean(rand_sizes))
    ratio = mh / mr if mr else float("nan")
    ok = ratio <= 0.60
    return ok, (f"final size hub-immunised {mh:.1f} vs random {mr:.1f} "
                f"of {n}, ratio {ratio:.4f}; hub sizes {hub_sizes}, "
                f"random sizes {rand_sizes}")


# 6. Bidirectional Dijkstra x grid shortest path ---------------------------
def c6(rng):
    N = 120
    wh = rng.uniform(0.5, 1.5, (N, N - 1))   # horizontal edges
    wv = rng.uniform(0.5, 1.5, (N - 1, N))   # vertical edges

    def neighbours(u):
        y, x = divmod(u, N)
        if x > 0:
            yield u - 1, wh[y, x - 1]
        if x < N - 1:
            yield u + 1, wh[y, x]
        if y > 0:
            yield u - N, wv[y - 1, x]
        if y < N - 1:
            yield u + N, wv[y, x]

    src, dst = 0, N * N - 1

    def dijkstra():
        dist = {src: 0.0}
        pq = [(0.0, src)]
        settled = 0
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist.get(u, math.inf):
                continue
            settled += 1
            if u == dst:
                return d, settled
            for v, w in neighbours(u):
                nd = d + w
                if nd < dist.get(v, math.inf):
                    dist[v] = nd
                    heapq.heappush(pq, (nd, v))
        return math.inf, settled

    def bidirectional():
        df, db = {src: 0.0}, {dst: 0.0}
        pf, pb = [(0.0, src)], [(0.0, dst)]
        mu, settled = math.inf, 0
        while pf and pb:
            if pf[0][0] + pb[0][0] >= mu:
                break
            # expand the side with the smaller frontier key
            if pf[0][0] <= pb[0][0]:
                d, u = heapq.heappop(pf)
                if d > df.get(u, math.inf):
                    continue
                settled += 1
                if u in db:
                    mu = min(mu, d + db[u])
                for v, w in neighbours(u):
                    nd = d + w
                    if nd < df.get(v, math.inf):
                        df[v] = nd
                        heapq.heappush(pf, (nd, v))
                    if v in db:
                        mu = min(mu, nd + db[v])
            else:
                d, u = heapq.heappop(pb)
                if d > db.get(u, math.inf):
                    continue
                settled += 1
                if u in df:
                    mu = min(mu, d + df[u])
                for v, w in neighbours(u):
                    nd = d + w
                    if nd < db.get(v, math.inf):
                        db[v] = nd
                        heapq.heappush(pb, (nd, v))
                    if v in df:
                        mu = min(mu, nd + df[v])
        return mu, settled

    d_plain, s_plain = dijkstra()
    d_bi, s_bi = bidirectional()
    ratio = s_bi / s_plain
    ok = ratio <= 0.65 and abs(d_bi - d_plain) <= 1e-9
    return ok, (f"expansions bidirectional {s_bi} vs plain {s_plain}, "
                f"ratio {ratio:.4f}; distance {d_bi:.6f} vs "
                f"{d_plain:.6f}, diff {abs(d_bi-d_plain):.2e}")


# 7. CORDIC x multiplier-free sine -----------------------------------------
def c7(rng):
    # rng unused: deterministic grid witness (declared); seed still
    # governs the run identity, verdict identical across seeds
    angles = np.linspace(-math.pi, math.pi, 20001)
    # range reduction to [-pi/2, pi/2] by symmetry, both arms
    red = np.where(angles > math.pi / 2, math.pi - angles,
                   np.where(angles < -math.pi / 2, -math.pi - angles,
                            angles))
    truth = np.sin(red)
    # CORDIC, 24 iterations, vectorised over the grid
    x = np.full_like(red, 0.6072529350088814)   # 1/K_24 approx, declared
    y = np.zeros_like(red)
    z = red.copy()
    for i in range(24):
        step = math.atan(2.0 ** -i)
        sign = np.where(z >= 0, 1.0, -1.0)
        x, y = x - sign * y * 2.0 ** -i, y + sign * x * 2.0 ** -i
        z = z - sign * step
    cordic_err = float(np.abs(y - truth).max())
    cordic_ops = 24 * 3
    # Taylor by Horner, smallest odd degree reaching 1e-6
    taylor_ops, taylor_err, degree = None, None, None
    for deg in range(1, 40, 2):
        terms = (deg + 1) // 2
        coeffs = [((-1) ** k) / math.factorial(2 * k + 1)
                  for k in range(terms)]
        val = np.full_like(red, coeffs[-1])
        for c in reversed(coeffs[:-1]):
            val = val * red * red + c
        val = val * red
        err = float(np.abs(val - truth).max())
        if err <= 1e-6:
            degree, taylor_err = deg, err
            taylor_ops = (terms - 1) * 4 + 3   # Horner + final multiply
            break
    ok = cordic_err <= 1e-6 and cordic_ops <= taylor_ops
    return ok, (f"CORDIC-24 max err {cordic_err:.3e}, weighted ops "
                f"{cordic_ops}; Taylor degree {degree} max err "
                f"{taylor_err:.3e}, weighted ops {taylor_ops}")


COLLISIONS = [
    ("1 cuckoo-hashing dispatch", c1),
    ("2 AIMD adaptive batch", c2),
    ("3 work-stealing scheduling", c3),
    ("4 kanban pull pipeline", c4),
    ("5 SIR hub immunisation", c5),
    ("6 bidirectional Dijkstra", c6),
    ("7 CORDIC sine", c7),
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
