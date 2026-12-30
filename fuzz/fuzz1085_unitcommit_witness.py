#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness: unit commitment (step 1085,
samples/ie-course/unitcommit1085.m).

The .m solver is dynamic programming over signed
run-length states with merit-order dispatch for each
commitment subset.  Nothing here trusts that DP or
the merit order:

1. Every printed optimum -- base, reserve sweep,
   start-up sweep and all six variants -- is
   re-derived from a binary MILP formulation (commit
   u, start-up y, shut-down w, continuous dispatch p,
   minimum up/down as window constraints on y and w)
   solved by HiGHS branch-and-cut through
   scipy.optimize.milp: a different formulation and a
   different algorithm, sharing no code with the DP.
   The 16% reserve level must come back infeasible.
2. Every printed schedule (optimum and both
   heuristics) is checked feasible from first
   principles (demand, reserve, Pmin/Pmax, minimum
   up/down runs including the initial run) and priced
   with dispatch re-solved as an LP by HiGHS
   (scipy.optimize.linprog), not by merit order.
3. The two heuristics are reimplemented in Python
   from their stated rules and must reproduce the
   printed schedules exactly.
4. The script's local functions are extracted
   verbatim and driven by Taraz on seeded random small
   fleets (minimum up/down times down to 1, random
   initial states, some infeasible); each ucExact
   optimum is checked against exhaustive enumeration
   of feasible commitment schedules and against the
   MILP, and each heuristic schedule against the
   Python reimplementation.

Headline: optimum 214280 against 218910 for the
priority list (+2.16%) and 219220 for the myopic
cheapest subset (+2.31%); both heuristics shut the
mid-merit unit through the midday valley, the
optimum keeps it on.
"""
import os
import random
import subprocess
import sys
import tempfile
import time

import numpy as np
from scipy.optimize import milp, linprog, LinearConstraint, Bounds
from scipy import sparse

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
# unit rows: Pmin Pmax a b S minup mindown initOn initH
U0 = [(100, 400, 800, 12, 9000, 6, 4, 1, 10),
      (80, 300, 600, 14, 7000, 5, 3, 1, 10),
      (90, 250, 1500, 15, 5000, 4, 3, 0, 10),
      (40, 200, 300, 24, 1800, 3, 2, 0, 10),
      (20, 120, 120, 36, 700, 2, 1, 0, 10)]
D0 = [680, 780, 920, 1020, 980, 820, 660, 600, 680,
      880, 1060, 1120, 980, 780]
RES = 0.08


def close(a, b, tol=1e-6):
    return abs(a - b) <= tol * max(1.0, abs(b))


# ---------- independent exact method 1: MILP ----------

def milp_optimum(U, D, res, su_mult=1.0, force_on=(),
                 force_off=()):
    """Binary UC formulation solved by HiGHS.
    Returns optimum cost, or None if infeasible."""
    N, T = len(U), len(D)
    # variable blocks: u (N*T), y (N*T), w (N*T), p (N*T)
    def idx(block, i, t):
        return block * N * T + i * T + t
    nvar = 4 * N * T
    c = np.zeros(nvar)
    lb = np.zeros(nvar)
    ub = np.ones(nvar)
    integrality = np.zeros(nvar)
    for i in range(N):
        for t in range(T):
            c[idx(0, i, t)] = U[i][2]
            c[idx(1, i, t)] = U[i][4] * su_mult
            c[idx(3, i, t)] = U[i][3]
            ub[idx(3, i, t)] = U[i][1]
            integrality[idx(0, i, t)] = 1
    # initial minimum up/down remainder forces u
    for i in range(N):
        if U[i][7] and U[i][8] < U[i][5]:
            for t in range(min(T, U[i][5] - U[i][8])):
                lb[idx(0, i, t)] = 1.0
        if not U[i][7] and U[i][8] < U[i][6]:
            for t in range(min(T, U[i][6] - U[i][8])):
                ub[idx(0, i, t)] = 0.0
    for (i, t) in force_on:
        lb[idx(0, i, t)] = 1.0
    for (i, t) in force_off:
        ub[idx(0, i, t)] = 0.0

    rows, lo, hi = [], [], []

    def add(terms, l, h):
        rows.append(terms)
        lo.append(l)
        hi.append(h)

    for t in range(T):
        add([(idx(3, i, t), 1.0) for i in range(N)],
            D[t], D[t])                      # demand
        add([(idx(0, i, t), U[i][1]) for i in range(N)],
            D[t] * (1 + res), np.inf)        # reserve
    for i in range(N):
        for t in range(T):
            # Pmin u <= p (p <= Pmax u via ub on p? no:
            # p bound is Pmax, so add p - Pmax u <= 0)
            add([(idx(3, i, t), 1.0),
                 (idx(0, i, t), -U[i][0])], 0.0, np.inf)
            add([(idx(3, i, t), 1.0),
                 (idx(0, i, t), -U[i][1])], -np.inf, 0.0)
            prev = U[i][7] if t == 0 else None
            # y >= u_t - u_{t-1}
            if t == 0:
                add([(idx(1, i, t), 1.0),
                     (idx(0, i, t), -1.0)], -prev, np.inf)
                add([(idx(2, i, t), 1.0),
                     (idx(0, i, t), 1.0)], prev, np.inf)
            else:
                add([(idx(1, i, t), 1.0),
                     (idx(0, i, t), -1.0),
                     (idx(0, i, t - 1), 1.0)], 0.0, np.inf)
                add([(idx(2, i, t), 1.0),
                     (idx(0, i, t), 1.0),
                     (idx(0, i, t - 1), -1.0)], 0.0, np.inf)
            # minimum up: starts in window <= u_t
            k0 = max(0, t - U[i][5] + 1)
            add([(idx(1, i, k), 1.0)
                 for k in range(k0, t + 1)] +
                [(idx(0, i, t), -1.0)], -np.inf, 0.0)
            # minimum down: shut-downs in window <= 1-u_t
            k0 = max(0, t - U[i][6] + 1)
            add([(idx(2, i, k), 1.0)
                 for k in range(k0, t + 1)] +
                [(idx(0, i, t), 1.0)], -np.inf, 1.0)
    A = sparse.lil_matrix((len(rows), nvar))
    for r, terms in enumerate(rows):
        for j, v in terms:
            A[r, j] = v
    res_milp = milp(
        c=c,
        constraints=LinearConstraint(A.tocsr(), lo, hi),
        bounds=Bounds(lb, ub),
        integrality=integrality,
        options={"mip_rel_gap": 0.0})
    if res_milp.status == 2 or res_milp.x is None:
        return None
    if not res_milp.success:
        raise RuntimeError("MILP status %s: %s"
                           % (res_milp.status,
                              res_milp.message))
    return float(res_milp.fun)


# ---------- independent exact method 2: enumeration ----------

def dispatch_cost(U, D, res, sub, t):
    N = len(U)
    on = [i for i in range(N) if sub >> i & 1]
    cap = sum(U[i][1] for i in on)
    pmin = sum(U[i][0] for i in on)
    if cap < D[t] * (1 + res) - 1e-9 or pmin > D[t] + 1e-9:
        return None
    p = {i: U[i][0] for i in on}
    rem = D[t] - pmin
    for i in sorted(range(N), key=lambda i: U[i][3]):
        if i in p:
            add = min(rem, U[i][1] - U[i][0])
            p[i] += add
            rem -= add
    if rem > 1e-6:
        return None
    return sum(U[i][2] + U[i][3] * p[i] for i in on)


def brute_optimum(U, D, res):
    """Exhaustive DFS over commitment subsets period by
    period, pruning only on dispatch infeasibility and
    minimum up/down counters.  No memoisation: every
    feasible schedule is visited and priced."""
    N, T = len(U), len(D)
    init = tuple(
        min(U[i][8], U[i][5] if U[i][7] else U[i][6])
        * (1 if U[i][7] else -1) for i in range(N))
    dc = [[dispatch_cost(U, D, res, sub, t)
           for sub in range(1 << N)] for t in range(T)]
    best = [None]

    def dfs(t, counters, cost):
        if best[0] is not None and cost >= best[0]:
            return
        if t == T:
            best[0] = cost
            return
        for sub in range(1 << N):
            if dc[t][sub] is None:
                continue
            ok, ns, su = True, [], 0.0
            for i in range(N):
                want = sub >> i & 1
                c = counters[i]
                if want and c < 0:
                    if -c < U[i][6]:
                        ok = False
                        break
                    ns.append(1)
                    su += U[i][4]
                elif not want and c > 0:
                    if c < U[i][5]:
                        ok = False
                        break
                    ns.append(-1)
                elif want:
                    ns.append(min(c + 1, U[i][5]))
                else:
                    ns.append(-min(-c + 1, U[i][6]))
            if ok:
                dfs(t + 1, tuple(ns), cost + dc[t][sub] + su)

    dfs(0, init, 0.0)
    return best[0]


# ---------- schedule feasibility + LP pricing ----------

def schedule_feasible(U, D, res, sched):
    N, T = len(U), len(D)
    for t in range(T):
        cap = sum(U[i][1] for i in range(N) if sched[i][t])
        pmin = sum(U[i][0] for i in range(N) if sched[i][t])
        if cap < D[t] * (1 + res) - 1e-9:
            return False
        if pmin > D[t] + 1e-9 or cap < D[t] - 1e-9:
            return False
    for i in range(N):
        runs, start = [], 0
        for t in range(1, T + 1):
            if t == T or sched[i][t] != sched[i][start]:
                runs.append((start, t - 1, sched[i][start]))
                start = t
        for a, b, v in runs:
            length = b - a + 1
            if a == 0 and v == U[i][7]:
                length += U[i][8]
            need = U[i][5] if v else U[i][6]
            if length < need and b < T - 1:
                return False
    return True


def price_lp(U, D, res, sched):
    """Price a schedule with dispatch as an LP (HiGHS),
    not merit order.  Returns (total, noload, fuel,
    startup, starts) or None if dispatch infeasible."""
    N, T = len(U), len(D)
    noload = fuel = startup = 0.0
    starts = 0
    for t in range(T):
        on = [i for i in range(N) if sched[i][t]]
        if not on:
            return None
        r = linprog(c=[U[i][3] for i in on],
                    A_eq=[[1.0] * len(on)], b_eq=[D[t]],
                    bounds=[(U[i][0], U[i][1]) for i in on],
                    method="highs")
        if not r.success:
            return None
        fuel += float(r.fun)
        noload += sum(U[i][2] for i in on)
        for i in range(N):
            prev = U[i][7] if t == 0 else sched[i][t - 1]
            if sched[i][t] and not prev:
                startup += U[i][4]
                starts += 1
    return noload + fuel + startup, noload, fuel, startup, starts


# ---------- heuristics, reimplemented from stated rules ----------

def counters0(U):
    return [min(U[i][8], U[i][5] if U[i][7] else U[i][6])
            * (1 if U[i][7] else -1) for i in range(len(U))]


def advance(U, counters, on):
    for i in range(len(U)):
        c = counters[i]
        counters[i] = ((1 if c < 0 else min(c + 1, U[i][5]))
                       if on[i] else
                       (-1 if c > 0
                        else -min(-c + 1, U[i][6])))


def priority(U, D, res):
    N, T = len(U), len(D)
    rank = sorted(range(N),
                  key=lambda i: U[i][2] / U[i][1] + U[i][3])
    counters = counters0(U)
    sched = [[0] * T for _ in range(N)]
    for t in range(T):
        on = [1 if counters[i] > 0
              and counters[i] < U[i][5] else 0
              for i in range(N)]
        cap = sum(U[i][1] for i in range(N) if on[i])
        for i in rank:
            if cap >= D[t] * (1 + res) - 1e-9:
                break
            if on[i] or (counters[i] < 0
                         and -counters[i] < U[i][6]):
                continue
            on[i] = 1
            cap += U[i][1]
        pmin = sum(U[i][0] for i in range(N) if on[i])
        for i in reversed(rank):
            if pmin <= D[t] + 1e-9:
                break
            if on[i] and not (counters[i] > 0
                              and counters[i] < U[i][5]):
                on[i] = 0
                pmin -= U[i][0]
        for i in range(N):
            sched[i][t] = on[i]
        advance(U, counters, on)
    return sched


def myopic(U, D, res):
    N, T = len(U), len(D)
    counters = counters0(U)
    sched = [[0] * T for _ in range(N)]
    for t in range(T):
        best = None
        for sub in range(1 << N):
            d = dispatch_cost(U, D, res, sub, t)
            if d is None:
                continue
            ok, su = True, 0.0
            for i in range(N):
                want = sub >> i & 1
                c = counters[i]
                if want and c < 0:
                    if -c < U[i][6]:
                        ok = False
                        break
                    su += U[i][4]
                elif not want and c > 0 and c < U[i][5]:
                    ok = False
                    break
            if ok and (best is None
                       or d + su < best[0] - 1e-9):
                best = (d + su, sub)
        if best is None:
            return [[0] * T for _ in range(N)]
        on = [best[1] >> i & 1 for i in range(N)]
        for i in range(N):
            sched[i][t] = on[i]
        advance(U, counters, on)
    return sched


# ---------- script checks ----------

def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "unitcommit1085.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), int(tok[4]), float(tok[6])]
          == [5, 14, RES], "PARAM")
    for tok in by["UNIT"]:
        i = int(tok[1])
        check([float(x) for x in tok[2:]]
              == [float(x) for x in U0[i - 1]],
              "UNIT %d" % i)
    check([float(x) for x in by["DEMAND"][0][1:]]
          == [float(x) for x in D0], "DEMAND")

    def sched_of(key):
        rows = {}
        for tok in by[key]:
            rows[int(tok[1])] = [int(float(x))
                                 for x in tok[2:]]
        return [rows[i] for i in sorted(rows)]

    opt = float(by["OPT"][0][1])
    milp_base = milp_optimum(U0, D0, RES)
    check(close(opt, milp_base), "OPT vs MILP")
    check(close(opt, 214280.0), "OPT headline")
    check(close(float(by["OPTPRICE"][0][1]), opt)
          and by["OPTPRICE"][0][3] == "1", "OPTPRICE")
    sched = sched_of("OPTSCHED")
    check(schedule_feasible(U0, D0, RES, sched),
          "OPTSCHED feasible")
    priced = price_lp(U0, D0, RES, sched)
    check(priced is not None and close(priced[0], opt),
          "OPTSCHED LP price = OPT")
    tok = by["OPTDECOMP"][0]
    check(close(float(tok[1]), priced[1])
          and close(float(tok[2]), priced[2])
          and close(float(tok[3]), priced[3])
          and int(tok[5]) == priced[4] == 4,
          "OPTDECOMP vs LP pricing")
    check(close(priced[1], 39160.0)
          and close(priced[2], 165820.0)
          and close(priced[3], 9300.0),
          "decomposition headline")
    # printed dispatch: rows sum to demand, within bounds,
    # zero where off, and prices at the optimum
    P = {}
    for tok in by["OPTP"]:
        P[int(tok[1])] = [float(x) for x in tok[2:]]
    P = [P[i] for i in sorted(P)]
    ok = True
    for t in range(14):
        if abs(sum(P[i][t] for i in range(5)) - D0[t]) > 1e-6:
            ok = False
        for i in range(5):
            if sched[i][t]:
                if not (U0[i][0] - 1e-9 <= P[i][t]
                        <= U0[i][1] + 1e-9):
                    ok = False
            elif P[i][t] != 0:
                ok = False
    check(ok, "OPTP demand and bounds")
    fuel_p = sum(U0[i][3] * P[i][t]
                 for i in range(5) for t in range(14))
    check(close(fuel_p, priced[2]), "OPTP fuel = LP fuel")
    check(sched[2][6:9] == [1, 1, 1],
          "unit 3 stays on through valley in optimum")

    for key, fn, headline in (
            ("HEUR1", priority, 218910.0),
            ("HEUR2", myopic, 219220.0)):
        tok = by[key][0]
        cost, gap = float(tok[1]), float(tok[3])
        starts, feas = int(tok[5]), int(tok[7])
        hs = sched_of(key + "SCHED")
        want = fn(U0, D0, RES)
        check(hs == want, key + " schedule vs reimpl")
        check(schedule_feasible(U0, D0, RES, hs)
              and feas == 1, key + " feasible")
        hp = price_lp(U0, D0, RES, hs)
        check(hp is not None and close(hp[0], cost)
              and hp[4] == starts, key + " LP price")
        check(close(cost, headline), key + " headline")
        check(close(gap, 100 * (cost - opt) / opt, 1e-9),
              key + " gap pct")
        check(hs[2][7] == 0,
              key + " shuts unit 3 in valley")

    for tok in by["SWEEPRES"]:
        r, c = float(tok[1]), tok[2]
        want = milp_optimum(U0, D0, r)
        if want is None:
            check(c == "Inf",
                  "SWEEPRES %g infeasible in both" % r)
        else:
            check(close(float(c), want),
                  "SWEEPRES %g vs MILP" % r)
    check(len(by["SWEEPRES"]) == 5, "SWEEPRES coverage")
    for tok in by["SWEEPSU"]:
        m, c = float(tok[1]), float(tok[2])
        check(close(c, milp_optimum(U0, D0, RES, su_mult=m)),
              "SWEEPSU %g vs MILP" % m)
    check(len(by["SWEEPSU"]) == 4, "SWEEPSU coverage")

    Umt = [u[:5] + (1, 1) + u[7:] for u in U0]
    Up0 = list(U0)
    Up0[2] = (0,) + U0[2][1:]
    Dshave = list(D0)
    Dshave[11] = 1080
    variants = {
        "dem90": (U0, [d * 0.9 for d in D0], {}),
        "mintime1": (Umt, D0, {}),
        "u3offvalley": (U0, D0,
                        {"force_off": [(2, 6), (2, 7), (2, 8)]}),
        "u3onall": (U0, D0,
                    {"force_on": [(2, t) for t in range(14)]}),
        "u3pmin0": (Up0, D0, {}),
        "peakshave": (U0, Dshave, {}),
    }
    seen = {}
    for tok in by["VARIANT"]:
        seen[tok[1]] = float(tok[2])
    check(sorted(seen) == sorted(variants),
          "VARIANT coverage")
    for name, (Uv, Dv, kw) in variants.items():
        check(close(seen[name],
                    milp_optimum(Uv, Dv, RES, **kw)),
              "VARIANT %s vs MILP" % name)
    check(close(seen["u3offvalley"] - opt, 1320.0),
          "valley shutdown penalty 1320")
    check(close(opt - seen["peakshave"], 960.0),
          "peak shave saving 960")

    # Taraz unitcommitment builtin comparison: re-run
    # the builtin on the mapped data and reproduce the
    # printed cost and schedule; its schedule must be
    # feasible under this script's model and LP-price
    # at or below the builtin's own (ramp-constrained)
    # cost, which sits above the DP optimum.
    builtin_cost = float(by["BUILTIN"][0][1])
    bsched = sched_of("BUILTINSCHED")
    check(close(builtin_cost, 215700.0),
          "BUILTIN headline")
    check(close(builtin_cost - opt, 1420.0),
          "BUILTIN 1420 above optimum")
    check(schedule_feasible(U0, D0, RES, bsched),
          "BUILTINSCHED feasible under script model")
    bp = price_lp(U0, D0, RES, bsched)
    check(bp is not None and bp[0] <= builtin_cost + 1e-6
          and bp[0] >= opt - 1e-6,
          "BUILTINSCHED LP price between OPT and BUILTIN")
    gen = "; ".join(
        "%g %g 0 %g %g %g %g %g %g %g %g"
        % (u[0], u[1], u[3], u[2], u[4], u[5], u[6],
           u[1], u[1], u[7]) for u in U0)
    snippet = ("gen = [%s];\n"
               "load = [%s];\n"
               "[ub, info] = unitcommitment(gen, load, %r);\n"
               "fprintf('BCOST %%.10g\\n', info.totalCost);\n"
               "for i = 1:5\n"
               "    fprintf('BSCHED %%d %%s\\n', i, "
               "sprintf('%%g ', ub(i, :)));\n"
               "end\n"
               % (gen, " ".join(str(d) for d in D0), RES))
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write(snippet)
        path = fh.name
    try:
        bout = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"), path],
            capture_output=True, text=True, cwd=ROOT)
    finally:
        os.unlink(path)
    check(bout.returncode == 0, "builtin snippet runs")
    bcost, brows = None, {}
    for line in bout.stdout.splitlines():
        tok = line.split()
        if tok and tok[0] == "BCOST":
            bcost = float(tok[1])
        elif tok and tok[0] == "BSCHED":
            brows[int(tok[1])] = [int(float(x))
                                  for x in tok[2:]]
    check(bcost is not None
          and close(bcost, builtin_cost),
          "BUILTIN reproduced by re-running builtin")
    check([brows[i] for i in sorted(brows)] == bsched,
          "BUILTINSCHED reproduced")
    return checks


# ---------- random cross-checks ----------

def random_instances(rng, count):
    instances = []
    while len(instances) < count:
        N = rng.randint(3, 4)
        T = rng.randint(5, 8)
        U = []
        for _ in range(N):
            pmax = rng.choice([60, 80, 100, 120, 150, 200])
            pmin = rng.choice([0, 10, 20, 30, 40])
            if pmin >= pmax:
                pmin = pmax // 4
            U.append((pmin, pmax,
                      rng.choice([0, 50, 120, 300, 600, 1000]),
                      rng.randint(8, 45),
                      rng.choice([0, 200, 500, 1200, 3000]),
                      rng.randint(1, 4), rng.randint(1, 4),
                      rng.randint(0, 1), rng.randint(1, 6)))
        aflc = [u[2] / u[1] + u[3] for u in U]
        if len(set(aflc)) < N:
            continue          # priority rank must be strict
        cap = sum(u[1] for u in U)
        D = [round(cap * rng.uniform(0.30, 0.88))
             for _ in range(T)]
        res = rng.choice([0.0, 0.05, 0.10])
        instances.append((U, D, res))
    # degenerate: single unit; minup=mindown=1 fleet;
    # infeasible demand above capacity
    instances.append(([(10, 100, 100, 10, 500, 2, 2, 0, 5)],
                      [50, 80, 30, 90], 0.05))
    instances.append(([(0, 100, 0, 10, 0, 1, 1, 0, 1),
                       (0, 100, 0, 20, 0, 1, 1, 0, 1)],
                      [150, 50, 150], 0.0))
    instances.append(([(10, 100, 100, 10, 500, 1, 1, 1, 3)],
                      [500, 50], 0.0))
    return instances


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    with open(os.path.join(ROOT, "samples", "ie-course",
                           "unitcommit1085.m")) as fh:
        src = fh.read()
    funcs = src[src.index("\nfunction ") + 1:]
    check("function [cost, sched] = ucExact" in funcs,
          "solver functions extracted from script")

    rng = random.Random(1085)
    instances = random_instances(rng, 36)
    lines = []
    for idx, (U, D, res) in enumerate(instances):
        N, T = len(U), len(D)
        umat = "; ".join(" ".join(str(x) for x in u)
                         for u in U)
        lines.append("U = [%s];" % umat)
        lines.append("D = [%s];" % " ".join(str(d) for d in D))
        lines.append(
            "[c, s] = ucExact(U, D, %r, 1, zeros(%d, %d), "
            "zeros(%d, %d));" % (res, N, T, N, T))
        lines.append(
            "fprintf('RAND %d %%.10g %%s\\n', c, "
            "sprintf('%%g ', s'));" % idx)
        lines.append("s1 = ucPriority(U, D, %r);" % res)
        lines.append(
            "[c1, ~, ~, ~, ~, ~, f1] = "
            "ucPrice(U, D, %r, s1, 1);" % res)
        lines.append(
            "fprintf('RANDH1 %d %%.10g %%d %%s\\n', c1, f1, "
            "sprintf('%%g ', s1'));" % idx)
        lines.append("s2 = ucMyopic(U, D, %r);" % res)
        lines.append(
            "[c2, ~, ~, ~, ~, ~, f2] = "
            "ucPrice(U, D, %r, s2, 1);" % res)
        lines.append(
            "fprintf('RANDH2 %d %%.10g %%d %%s\\n', c2, f2, "
            "sprintf('%%g ', s2'));" % idx)
    gen = "\n".join(lines) + "\n\n" + funcs
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write(gen)
        path = fh.name
    try:
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"), path],
            capture_output=True, text=True, cwd=ROOT)
    finally:
        os.unlink(path)
    check(out.returncode == 0, "random driver runs")
    if out.returncode != 0:
        print(out.stderr[-2000:])
    got = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok and tok[0] in ("RAND", "RANDH1", "RANDH2"):
            got[(tok[0], int(tok[1]))] = tok[2:]
    check(len(got) == 3 * len(instances), "RAND coverage")

    n_infeasible = 0
    for idx, (U, D, res) in enumerate(instances):
        N, T = len(U), len(D)
        brute = brute_optimum(U, D, res)
        milp_c = milp_optimum(U, D, res)
        check((brute is None) == (milp_c is None)
              and (brute is None or close(brute, milp_c)),
              "RAND %d enumeration vs MILP" % idx)
        tok = got.get(("RAND", idx))
        if tok is None:
            check(False, "RAND %d present" % idx)
            continue
        if brute is None:
            n_infeasible += 1
            check(tok[0] == "Inf",
                  "RAND %d infeasible in Taraz too" % idx)
        else:
            c = float(tok[0])
            flat = [int(float(x)) for x in tok[1:]]
            sched = [flat[i * T:(i + 1) * T]
                     for i in range(N)]
            check(close(c, brute),
                  "RAND %d ucExact optimum" % idx)
            check(schedule_feasible(U, D, res, sched),
                  "RAND %d schedule feasible" % idx)
            priced = price_lp(U, D, res, sched)
            check(priced is not None
                  and close(priced[0], brute),
                  "RAND %d schedule LP-prices at optimum"
                  % idx)
        for key, fn in (("RANDH1", priority),
                        ("RANDH2", myopic)):
            tok = got.get((key, idx))
            if tok is None:
                check(False, "%s %d present" % (key, idx))
                continue
            flat = [int(float(x)) for x in tok[2:]]
            sched = [flat[i * T:(i + 1) * T]
                     for i in range(N)]
            want = fn(U, D, res)
            check(sched == want,
                  "%s %d schedule vs reimpl" % (key, idx))
            feas = schedule_feasible(U, D, res, sched)
            check(int(tok[1]) == (1 if feas else 0),
                  "%s %d feas flag" % (key, idx))
            if feas:
                priced = price_lp(U, D, res, sched)
                check(priced is not None
                      and close(float(tok[0]), priced[0]),
                      "%s %d price vs LP" % (key, idx))
            else:
                check(tok[0] == "Inf",
                      "%s %d infeasible price inf"
                      % (key, idx))
    print("random instances: %d (%d infeasible)"
          % (len(instances), n_infeasible))
    return checks


def main():
    t0 = time.time()
    checks = script_checks()
    print("ie1085 script checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in checks if ok), len(checks),
             time.time() - t0))
    t1 = time.time()
    rchecks = random_checks()
    print("ie1085 random witness checks %d/%d in %.1fs"
          % (sum(1 for ok, _ in rchecks), len(rchecks),
             time.time() - t1))
    total = checks + rchecks
    passed = sum(1 for ok, _ in total if ok)
    print("PASS %d/%d" % (passed, len(total)))
    return 0 if passed == len(total) else 1


if __name__ == "__main__":
    sys.exit(main())
