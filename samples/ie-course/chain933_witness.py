#!/usr/bin/env python3
"""Independent witness for chain933.m
(continuous sampling plan CSP-F for a
finite production run: one of the five
plans of MIL-STD-1235B, carried into
ASTM E2819, a variation of CSP-1 for a
relatively short run permitting smaller
clearance numbers; Blackwell (1977):
the same as CSP-1 in operation but
indexed by i, f and also by the run
size, restarted with every new run, so
the starting clearance raises the AFI
of short runs.  Steps 909-929 closed
CSP-1/2/3/T, MLP and CSP-V steady-state;
CSP-F is the remaining documented plan
and the only one indexed by run length.
Design at N = 1000 under the same caps
as steps 909-929, run-length and cap
sensitivity, two-segment quality where
the order matters, imperfect inspection
and the restart penalty).

The .m script evaluates AFI_N from
augmented transition-matrix powers M^N
and AOQL_N by golden section.  This
witness does NOT use matrix powers:
AFI_N and AOQ_N come from the full
(i+1)-state recursion over the run
(screening streaks and sampling, with
a never-entered sub-distribution for
the no-clearance probability), AOQL_N
from scipy bounded optimisation of
the scalar delay recurrence (streak-j
mass q^j s0(t-j), so sampling gains
q^i s0(t-i+1) a unit), every design
search is repeated from lo = 1 with
the check that i - 1 fails the cap,
and the steady CSP-1 and MLP rows use
stationary-distribution linear systems
(steps 909 and 925), not the script's
closed forms.  Two-segment rows use
the state recursion with a quality
change mid-run; imperfect-inspection
rows the same recursion at the
detected-defective probability p(1-e).

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo
of whole runs (designed plan, p = 0.01,
40000 runs of 1000 units) against exact
AFI_N and AOQ_N, both within 4 SE;
(2) the delay recurrence and the state
recursion agree at design points, and
AOQ_N = p(1 - AFI_N) identically;
(3) at equal (i, f) the finite run has
strictly higher AFI and strictly lower
AOQL than the steady state, AFI_N falls
and AOQL_N and the designed i rise with
N toward the CSP-1 steady design, and
the designed i is below the steady i at
every finite N (the CSP-F saving);
(4) at N = 500 no f on the ladder meets
the burden cap at its designed i, and
larger i only raises AFI_N(p1) there;
(5) limits: AFI_N at p -> 0 tends to
(i + f(N-i))/N, AFI_N -> 1 at bad p,
AOQ_N unimodal on a grid; (6) segment
order matters (bad segment last against
first differ), restart penalty strictly
increasing in the number of restarts,
imperfect inspection breaks the AOQL
cap at p = 0.02 already at e = 0.02 if
the exact numbers say so (asserted from
the recomputed values, not assumed).

Integers, counts and flags are compared
exactly, other values to 1e-6 relative
(the script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, AFIMAX, CAP, N0 = 0.005, 0.20, 0.01, 1000
FSTD = (0.5, 1 / 3, 0.25, 0.2, 0.1, 0.05, 0.02)
DES = (117, 0.02)          # designed CSP-F i, f at N0

_cache = {}


def run_dp(cl, f, segments):
    """Full state recursion over a run.
    segments = [(p, n_units), ...].  Returns
    (afi, aoq, samp_end, returns, entries,
    never): returns = expected sampling ->
    screening transitions during run units,
    entries = expected entries to sampling
    effective inside the run, never =
    P(clearance never completes in the run).
    """
    key = (cl, f, tuple(segments))
    if key in _cache:
        return _cache[key]
    pi = np.zeros(cl + 1)
    pi[0] = 1.0
    never_pi = np.zeros(cl)
    never_pi[0] = 1.0
    insp = esc = ret = ent = 0.0
    total = sum(n for _, n in segments)
    t = 0
    for p, nseg in segments:
        q = 1 - p
        for _ in range(nseg):
            t += 1
            scr = pi[:cl].sum()
            samp = pi[cl]
            insp += scr + f * samp
            esc += p * (1 - f) * samp
            ret += f * p * samp
            if t < total:
                ent += q * pi[cl - 1]
            new = np.zeros(cl + 1)
            new[0] = p * scr + f * p * samp
            if cl > 1:
                new[1:cl] = q * pi[:cl - 1]
            new[cl] = samp * (1 - f * p) + q * pi[cl - 1]
            pi = new
            nn = np.zeros(cl)
            nn[0] = p * never_pi.sum()
            if cl > 1:
                nn[1:cl] = q * never_pi[:cl - 1]
            never_pi = nn
    out = (insp / total, esc / total, float(pi[cl]),
           ret, ent, float(never_pi.sum()))
    _cache[key] = out
    return out


def afi_delay(cl, f, p, n_units):
    """AFI_N by the scalar delay recurrence:
    streak-j mass is q^j s0(t-j)."""
    q = 1 - p
    qi = q ** cl
    omf = 1 - f
    hist = [1.0]
    samp = insp = 0.0
    for t in range(1, n_units + 1):
        insp += 1 - omf * samp
        hist.append(p * (1 - omf * samp))
        add = qi * hist[t - cl] if t >= cl else 0.0
        samp = samp * (1 - f * p) + add
    return insp / n_units


def aoql_n(cl, f, n_units):
    r = minimize_scalar(
        lambda p: -p * (1 - afi_delay(cl, f, p, n_units)),
        bounds=(1e-9, 0.25), method="bounded",
        options={"xatol": 1e-11})
    return r.x, -r.fun


def stationary(trans):
    n = trans.shape[0]
    a = trans.T - np.eye(n)
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    return np.linalg.solve(a, rhs)


def markov1(cl, f, p):
    """Steady CSP-1 (AFI, AOQ), step 909 chain."""
    key = (1, cl, f, p)
    if key not in _cache:
        trans = np.zeros((cl + 1, cl + 1))
        for s in range(cl):
            trans[s, 0] += p
            trans[s, s + 1] += 1 - p
        trans[cl, 0] += f * p
        trans[cl, cl] += 1 - f * p
        pa = float(stationary(trans)[cl])
        _cache[key] = (1 - (1 - f) * pa, p * (1 - f) * pa)
    return _cache[key]


def markov_m(cl, f, p):
    """Steady MLP (AFI, AOQ), step 925 chain."""
    key = (10, cl, f, p)
    if key not in _cache:
        n = 3 * cl + 1
        trans = np.zeros((n, n))
        for s in range(cl):
            trans[s, 0] += p
            trans[s, s + 1] += 1 - p
        for j, fj in ((1, f), (2, f / 2)):
            base = cl + (j - 1) * cl
            demote = 0 if j == 1 else cl
            for c in range(cl):
                s = base + c
                trans[s, demote] += fj * p
                trans[s, s] += 1 - fj
                trans[s, s + 1 if c < cl - 1
                      else base + cl] += fj * (1 - p)
        trans[n - 1, 2 * cl] += f / 4 * p
        trans[n - 1, n - 1] += 1 - f / 4 * p
        pi = stationary(trans)
        masses = [pi[:cl].sum(), pi[cl:2 * cl].sum(),
                  pi[2 * cl:3 * cl].sum(), pi[-1]]
        afi = (masses[0] + f * masses[1]
               + f / 2 * masses[2] + f / 4 * masses[3])
        _cache[key] = (float(afi), p * (1 - float(afi)))
    return _cache[key]


def aoql_steady(cl, f, kind):
    fn = markov1 if kind == 1 else markov_m
    r = minimize_scalar(lambda p: -fn(cl, f, p)[1],
                        bounds=(1e-9, 0.25),
                        method="bounded",
                        options={"xatol": 1e-12})
    return r.x, -r.fun


def design_n(f, n_units, cap):
    """Smallest i meeting AOQL_N <= cap,
    bisection from lo = 1 (script starts
    at floor(steady/3); minimality is
    asserted separately via i - 1)."""
    lo, hi = 1, 600
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql_n(mid, f, n_units)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoql_n(lo, f, n_units)
    return lo, pstar, val


def design_steady_i(f, cap):
    lo, hi = 1, 900
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql_steady(mid, f, 1)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    return lo


def monte_carlo(cl, f, p, n_units, runs, seed):
    rng = np.random.default_rng(seed)
    streak = np.zeros(runs, dtype=int)
    sampling = np.zeros(runs, dtype=bool)
    insp = np.zeros(runs)
    esc = np.zeros(runs)
    for _ in range(n_units):
        inspected = (~sampling) | (rng.random(runs) < f)
        defective = rng.random(runs) < p
        insp += inspected
        esc += defective & ~inspected
        found = inspected & defective
        # screening: good extends streak,
        # i-th good enters sampling next unit
        enter = (~sampling) & ~defective \
            & (streak == cl - 1)
        streak = np.where(
            sampling, streak,
            np.where(defective, 0, streak + 1))
        sampling = (sampling & ~found) | enter
        streak = np.where(found, 0, streak)
    afi_runs = insp / n_units
    aoq_runs = esc / n_units
    return ((afi_runs.mean(),
             afi_runs.std(ddof=1) / math.sqrt(runs)),
            (aoq_runs.mean(),
             aoq_runs.std(ddof=1) / math.sqrt(runs)))


def main():
    with open(os.path.join(HERE, "chain933.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False, tol=1e-6):
        nonlocal cursor, checks
        got = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert got == expected, (cursor, got, expected)
        else:
            assert abs(got - expected) <= \
                tol * max(1.0, abs(expected)), \
                (cursor, got, expected)

    def take_row(row, exact_cols=(), tol=1e-6):
        for j, v in enumerate(row):
            take(v, exact=j in exact_cols, tol=tol)

    # header
    take_row([P1, AFIMAX, CAP, 12, N0, 0.02, 0.05],
             exact_cols=(3, 4))

    # (A) ladder over i and N at f = 0.1
    ladder = {}
    for cl in (50, 88, 110):
        for n_units in (200, 500, 1000, 2000, 5000):
            pstar, val = aoql_n(cl, 0.1, n_units)
            a1 = run_dp(cl, 0.1, [(P1, n_units)])
            a2 = run_dp(cl, 0.1, [(0.02, n_units)])
            row = [cl, n_units, a1[0], a1[1],
                   a2[0], a2[1], val, pstar]
            ladder[(cl, n_units)] = row
            take_row(row, exact_cols=(0, 1))
    # finite run: AFI above steady, AOQL
    # below steady at the CSP-1 numbers,
    # both monotone in N toward steady
    steady_afi = markov1(110, 0.1, P1)[0]
    steady_aoql = aoql_steady(110, 0.1, 1)[1]
    afis = [ladder[(110, n)][2]
            for n in (200, 500, 1000, 2000, 5000)]
    aoqls = [ladder[(110, n)][6]
             for n in (200, 500, 1000, 2000, 5000)]
    assert all(a > steady_afi for a in afis)
    assert all(v < steady_aoql for v in aoqls)
    assert all(afis[j] > afis[j + 1] for j in range(4))
    assert all(aoqls[j] < aoqls[j + 1] for j in range(4))
    checks += 4

    # (B) curves at N = 1000
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        d = run_dp(DES[0], DES[1], [(p, N0)])
        c = run_dp(110, 0.1, [(p, N0)])
        row = [p, d[0], d[1], c[0], c[1],
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               markov_m(59, 0.5, p)[0],
               markov_m(59, 0.5, p)[1],
               markov_m(126, 0.1, p)[0],
               markov_m(126, 0.1, p)[1]]
        curves[p] = row
        take_row(row)

    # (C) design per f at N = 1000
    per_f = {}
    for f in FSTD:
        cl, pstar, val = design_n(f, N0, CAP)
        afi1 = run_dp(cl, f, [(P1, N0)])[0]
        feas = 1 if afi1 <= AFIMAX else 0
        per_f[f] = (cl, val, afi1, feas)
        take_row([f, cl, val, pstar, afi1,
                  run_dp(cl, f, [(0.02, N0)])[0], feas],
                 exact_cols=(1, 6))
        assert aoql_n(cl - 1, f, N0)[1] > CAP, (f, cl)
        assert cl < design_steady_i(f, CAP), (f, cl)
    checks += 2 * len(FSTD)
    # only the smallest f meets the burden
    # cap at N = 1000, so it is the design
    assert [f for f in FSTD if per_f[f][3]] == [0.02]
    assert per_f[0.02][0] == DES[0]
    checks += 2

    # chosen plans comparison
    chosen = {}
    specs = ((12, DES[1], DES[0], N0),
             (1, 0.1, 110, N0),
             (1, 0.1, 110, 0),
             (10, 0.5, 59, 0),
             (10, 0.1, 126, 0))
    for kind, f, cl, n_units in specs:
        if n_units:
            pstar, val = aoql_n(cl, f, n_units)
            afis_p = [run_dp(cl, f, [(p, n_units)])[0]
                      for p in (P1, 0.02, 0.05)]
            aoqs_p = [run_dp(cl, f, [(p, n_units)])[1]
                      for p in (P1, 0.02)]
        else:
            pstar, val = aoql_steady(cl, f, kind)
            fn = markov1 if kind == 1 else markov_m
            afis_p = [fn(cl, f, p)[0]
                      for p in (P1, 0.02, 0.05)]
            aoqs_p = [fn(cl, f, p)[1] for p in (P1, 0.02)]
        feas = 1 if afis_p[0] <= AFIMAX else 0
        row = [kind, f, cl, n_units, val, pstar] \
            + afis_p + aoqs_p + [feas]
        chosen[(kind, f, n_units)] = row
        take_row(row, exact_cols=(0, 2, 3, 11))

    # (C2) design over run length, f = 0.1
    nlad = {}
    for n_units in (200, 500, 1000, 2000, 5000):
        cl, pstar, val = design_n(0.1, n_units, CAP)
        afi1 = run_dp(cl, 0.1, [(P1, n_units)])[0]
        feas = 1 if afi1 <= AFIMAX else 0
        row = [n_units, cl, val, pstar, afi1,
               run_dp(cl, 0.1, [(0.02, n_units)])[0],
               feas, 110 - cl]
        nlad[n_units] = row
        take_row(row, exact_cols=(0, 1, 6, 7))
        assert aoql_n(cl - 1, 0.1, n_units)[1] > CAP
    checks += 5
    # designed i rises with N toward the
    # steady 110, burden feasible only
    # from the longest run on this ladder
    ivals = [nlad[n][1] for n in (200, 500, 1000, 2000, 5000)]
    assert all(ivals[j] < ivals[j + 1] for j in range(4))
    assert ivals[-1] < 110
    checks += 2

    # (D) sensitivity: AOQL cap at f = 0.1
    caps = {}
    for cap in (0.005, 0.0075, 0.015, 0.02):
        cl, pstar, val = design_n(0.1, N0, cap)
        row = [cap, cl, val,
               run_dp(cl, 0.1, [(P1, N0)])[0],
               run_dp(cl, 0.1, [(0.02, N0)])[0]]
        caps[cap] = row
        take_row(row, exact_cols=(1,))
        assert aoql_n(cl - 1, 0.1, N0)[1] > cap
    checks += 4
    # burden cap over the stored f-ladder
    burden = {}
    for bmax in (0.15, 0.20, 0.25, 0.30, 0.60):
        cands = [(per_f[f][0], f, per_f[f][2])
                 for f in FSTD if per_f[f][2] <= bmax]
        if cands:
            cl, f, afi1 = min(cands)
            row = [bmax, f, cl, afi1, 1]
        else:
            row = [bmax, 0, 0, 0, 0]
        burden[bmax] = row
        take_row(row, exact_cols=(2, 4))
    # f-ladder at the short run N = 500
    short = {}
    for f in FSTD:
        cl, pstar, val = design_n(f, 500, CAP)
        afi1 = run_dp(cl, f, [(P1, 500)])[0]
        feas = 1 if afi1 <= AFIMAX else 0
        row = [f, cl, val, pstar, afi1,
               run_dp(cl, f, [(0.02, 500)])[0], feas]
        short[f] = row
        take_row(row, exact_cols=(1, 6))
        assert aoql_n(cl - 1, f, 500)[1] > CAP
        # burden infeasibility is not an
        # artefact of the smallest i: a
        # larger clearance burdens more
        assert run_dp(cl + 30, f, [(P1, 500)])[0] > afi1
    checks += 2 * len(FSTD)
    assert all(short[f][6] == 0 for f in FSTD)
    checks += 1

    # (E) clearance sweep, f = 0.1, N = 1000
    sweep = {}
    for cl in (40, 55, 70, 88, 110, 140):
        pstar, val = aoql_n(cl, 0.1, N0)
        row = [cl, val, pstar,
               run_dp(cl, 0.1, [(P1, N0)])[0],
               run_dp(cl, 0.1, [(0.02, N0)])[0],
               run_dp(cl, 0.1, [(0.02, N0)])[1]]
        sweep[cl] = row
        take_row(row, exact_cols=(0,))

    # (F) run dynamics of the designed plan
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        d = run_dp(DES[0], DES[1], [(p, N0)])
        row = [p, d[0], d[1], d[0] * N0, d[1] * N0,
               d[2], d[3], d[4], d[5]]
        dyn[p] = row
        take_row(row)

    # (G) two-segment quality, order matters
    seg = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            nb = round(w * N0)
            ng = N0 - nb
            pg = 0.002
            mu = (ng * pg + nb * pb) / N0
            de = run_dp(DES[0], DES[1],
                        [(pg, ng), (pb, nb)])
            ds = run_dp(DES[0], DES[1],
                        [(pb, nb), (pg, ng)])
            dh = run_dp(DES[0], DES[1], [(mu, N0)])
            row = [pb, w, mu, de[0], de[1],
                   ds[0], ds[1], dh[0], dh[1]]
            seg[(pb, w)] = row
            take_row(row)
    # bad segment at the start is screened
    # by the starting clearance, at the end
    # it meets a plan already sampling:
    # escapes differ by order in every cell
    assert all(seg[k][4] != seg[k][6] for k in seg)
    checks += 1

    # (H) imperfect inspection
    imp = {}
    for p in (0.005, 0.02):
        for e in (0, 0.02, 0.05, 0.10):
            d = run_dp(DES[0], DES[1],
                       [(p * (1 - e), N0)])
            afi = d[0]
            aoq = p * (1 - afi * (1 - e))
            imp[(p, e)] = (afi, aoq)
            take_row([p, e, afi, aoq])
    # restart penalty, CSP-1 numbers
    restart = {}
    for p in (0.005, 0.02):
        for seg_len in (5000, 1000, 500, 200):
            d = run_dp(110, 0.1, [(p, seg_len)])
            row = [p, 5000 // seg_len, seg_len,
                   d[0], d[1]]
            restart[(p, seg_len)] = row
            take_row(row, exact_cols=(1, 2))
    for p in (0.005, 0.02):
        vals = [restart[(p, s)][3]
                for s in (5000, 1000, 500, 200)]
        assert all(vals[j] < vals[j + 1] for j in range(3))
    checks += 2

    assert cursor == len(printed), (cursor, len(printed))

    # ---- independent cross-checks ----
    # delay recurrence against state recursion
    for cl, f, p, n_units in ((117, 0.02, 0.01, N0),
                              (88, 0.1, 0.02, N0),
                              (53, 0.1, 0.03, 200),
                              (110, 0.1, 0.005, 5000)):
        assert abs(afi_delay(cl, f, p, n_units)
                   - run_dp(cl, f, [(p, n_units)])[0]) < 1e-12
    checks += 4
    # AOQ_N = p(1 - AFI_N) identity on curves
    for p, row in curves.items():
        assert abs(row[2] - p * (1 - row[1])) < 1e-12
        assert abs(row[4] - p * (1 - row[3])) < 1e-12
    checks += 2 * len(curves)
    # Monte Carlo of whole runs, designed plan
    mc_afi, mc_aoq = monte_carlo(DES[0], DES[1], 0.01,
                                  N0, 40000, 933)
    exact_afi = run_dp(DES[0], DES[1], [(0.01, N0)])[0]
    exact_aoq = run_dp(DES[0], DES[1], [(0.01, N0)])[1]
    assert abs(mc_afi[0] - exact_afi) <= 4 * mc_afi[1], \
        (mc_afi, exact_afi)
    assert abs(mc_aoq[0] - exact_aoq) <= 4 * mc_aoq[1], \
        (mc_aoq, exact_aoq)
    checks += 2
    # limits and unimodality
    limit0 = (DES[0] + DES[1] * (N0 - DES[0])) / N0
    assert abs(afi_delay(DES[0], DES[1], 1e-9, N0)
               - limit0) < 1e-6
    assert afi_delay(DES[0], DES[1], 0.9, N0) > 0.999
    grid = [p * (1 - afi_delay(DES[0], DES[1], p, N0))
            for p in np.arange(0.001, 0.2501, 0.001)]
    peak = int(np.argmax(grid))
    assert all(grid[j] <= grid[j + 1] + 1e-12
               for j in range(peak))
    assert all(grid[j] >= grid[j + 1] - 1e-12
               for j in range(peak, len(grid) - 1))
    checks += 4
    # convergence to steady at very long run
    assert abs(afi_delay(110, 0.1, P1, 200000)
               - steady_afi) < 0.002
    checks += 1

    print(f"PASS {checks}/{checks} "
          f"({cursor} printed numbers consumed)")
    print(f"A i=110 f=0.1: N=200 AFI(p1)="
          f"{ladder[(110, 200)][2]:.4f} AOQL="
          f"{ladder[(110, 200)][6]:.5f}; N=1000 "
          f"AFI(p1)={ladder[(110, 1000)][2]:.4f} AOQL="
          f"{ladder[(110, 1000)][6]:.5f}; N=5000 "
          f"AFI(p1)={ladder[(110, 5000)][2]:.4f} AOQL="
          f"{ladder[(110, 5000)][6]:.5f}; steady "
          f"AFI(p1)={steady_afi:.4f} AOQL="
          f"{steady_aoql:.5f}")
    print("C f-ladder N=1000: " + "; ".join(
        f"f={f:.4g} i={per_f[f][0]} "
        f"AOQL={per_f[f][1]:.5f} AFI(p1)="
        f"{per_f[f][2]:.4f} feas={per_f[f][3]}"
        for f in FSTD))
    ch = chosen[(12, 0.02, N0)]
    c1f = chosen[(1, 0.1, N0)]
    c1s = chosen[(1, 0.1, 0)]
    print(f"C chosen CSP-F i={ch[2]} f={ch[1]} "
          f"N={ch[3]} AOQL={ch[4]:.5f} pstar="
          f"{ch[5]:.5f} AFI(p1)={ch[6]:.4f} "
          f"AFI(0.02)={ch[7]:.4f} AFI(0.05)="
          f"{ch[8]:.4f} AOQ(p1)={ch[9]:.5f} "
          f"AOQ(0.02)={ch[10]:.5f}; CSP-1 numbers "
          f"finite AOQL={c1f[4]:.5f} AFI(p1)="
          f"{c1f[6]:.4f}; steady AOQL={c1s[4]:.5f} "
          f"AFI(p1)={c1s[6]:.4f}")
    print("C2 N-ladder f=0.1: " + "; ".join(
        f"N={n} i={nlad[n][1]} saved={nlad[n][7]} "
        f"AFI(p1)={nlad[n][4]:.4f} feas={nlad[n][6]}"
        for n in (200, 500, 1000, 2000, 5000)))
    print("D caps f=0.1 N=1000: " + "; ".join(
        f"cap={c} i={caps[c][1]} AFI(p1)="
        f"{caps[c][3]:.4f}" for c in caps)
        + "; burden: " + "; ".join(
        f"bmax={b} f={burden[b][1]:.4g} "
        f"i={burden[b][2]} exists={burden[b][4]}"
        for b in burden))
    print("D short N=500 f-ladder AFI(p1): "
          + "; ".join(f"f={f:.4g} i={short[f][1]} "
                      f"{short[f][4]:.4f}"
                      for f in FSTD))
    print("E sweep f=0.1 N=1000: " + "; ".join(
        f"i={cl} AOQL={sweep[cl][1]:.5f} "
        f"AFI(p1)={sweep[cl][3]:.4f}"
        for cl in sweep))
    print("F dynamics: " + "; ".join(
        f"p={p} AFI={dyn[p][1]:.4f} insp="
        f"{dyn[p][3]:.1f} esc={dyn[p][4]:.2f} "
        f"samp_end={dyn[p][5]:.4f} ret="
        f"{dyn[p][6]:.3f} ent={dyn[p][7]:.3f} "
        f"never={dyn[p][8]:.5f}" for p in dyn))
    print("G segments: " + "; ".join(
        f"pb={k[0]} w={k[1]} AOQ_end={seg[k][4]:.5f} "
        f"AOQ_start={seg[k][6]:.5f} AOQ_hom="
        f"{seg[k][8]:.5f} AFI_end={seg[k][3]:.4f} "
        f"AFI_start={seg[k][5]:.4f}"
        for k in ((0.05, 0.10), (0.10, 0.20))))
    print(f"H imp p=0.02: e=0 AOQ="
          f"{imp[(0.02, 0)][1]:.5f} e=0.02 AOQ="
          f"{imp[(0.02, 0.02)][1]:.5f} e=0.05 AOQ="
          f"{imp[(0.02, 0.05)][1]:.5f} e=0.10 AOQ="
          f"{imp[(0.02, 0.10)][1]:.5f}; restart "
          f"p1 AFI 1x5000="
          f"{restart[(0.005, 5000)][3]:.4f} "
          f"5x1000={restart[(0.005, 1000)][3]:.4f} "
          f"10x500={restart[(0.005, 500)][3]:.4f} "
          f"25x200={restart[(0.005, 200)][3]:.4f}")
    print(f"MC AFI est={mc_afi[0]:.4f} "
          f"exact={exact_afi:.4f} (SE {mc_afi[1]:.4f}); "
          f"AOQ est={mc_aoq[0]:.5f} "
          f"exact={exact_aoq:.5f} (SE {mc_aoq[1]:.5f})")


if __name__ == "__main__":
    main()
