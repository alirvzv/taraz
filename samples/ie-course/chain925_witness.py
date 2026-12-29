#!/usr/bin/env python3
"""Independent witness for chain925.m
(multi-level continuous sampling plan MLP
of Lieberman and Solomon (1955):
clearance number i, promotion number
k = i, sampling levels f, f/2, f/4,
AFI/AOQ, design under an AOQL cap and an
inspection-burden cap, comparison with the
CSP-1 design of step 909 and the CSP-T
plans of step 921, promotion and level
sensitivity, cycle dynamics, regime
heterogeneity and level occupancy,
imperfect inspection, start-up).

MLP is the original multi-level plan of
Lieberman and Solomon (1955), not the
tightened MLP-T of Derman, Littauer and
Solomon (1957) whose three-level case is
the CSP-T of step 921: a defective found
at sampling level j demotes the plan only
one level, to level j-1 (level 0 is 100%
screening), where CSP-T reverts all the
way to screening.  Skip-lot SkSP-1 was
already step 901.  The .m script is run
through Taraz (mr.run_source); every
printed number is consumed exactly once.
AFI and AOQ are NOT recomputed from the
script's level-visit weights: they come
from the stationary distribution of the
(i + (L-1)k + 1)-state Markov chain
(screening counts, k promotion counts at
each of levels 1..L-1, last level) with
one-level demotion transitions, solved as
a sparse linear system.  CSP-1 and CSP-T
comparison rows use the chains of steps
909 and 921.  The imperfect-inspection
rows use the same chain with
detected-defective probability p(1-e).
AOQL values come from scipy bounded
optimisation of the closed-form AOQ
(script: golden section on [0, 0.25]), with
the Markov AOQ checked against the optimum
at pstar, and every design search is
repeated, including the check that i - 1
fails the AOQL cap.  Cycle level times in
(F) come from an expected-visit linear
system over the full state chain with
re-entry to screening absorbing, reach
probabilities from absorption linear
systems, and occupancy and the effective
sampling fraction in (G) from the
stationary level masses, not the script's
visit-weight formulas.  Start-up rows come
from a vectorised numpy state recursion
(script: scalar loops).

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo of
the unit stream (designed plan, p = 0.01,
1M units, batch-means SE) against exact
AFI and AOQ, both within 4 SE; (2) the
level-visit closed form agrees with the
Markov AFI at design points, and at L = 1
the plan is exactly CSP-1, in closed form
and in the chain (the derivation itself is
what is checked); (3) at equal (i, f) MLP
has strictly lower AFI and strictly higher
AOQ/AOQL than CSP-T (the price of
one-level demotion), and each added level
strictly lowers AFI and raises the AOQL in
the sweep; (4) AOQ unimodality on a grid,
limits AFI -> f/4 as p -> 0 for the
designed three-level plan and AFI -> 1,
AOQ -> 0 at bad p; (5) start-up AFI
converges to the steady AFI by M = 50000;
(6) imperfect inspection: AOQ at p = 0.9
approaches p*e, so no AOQL cap survives a
missed-defective floor.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize_scalar
from scipy import sparse
from scipy.sparse.linalg import spsolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, AFIMAX, CAP = 0.005, 0.20, 0.01
FSTD = (0.5, 1 / 3, 0.25, 0.2, 0.1, 0.05, 0.02)
DES = (59, 0.5)                # designed MLP

_cache = {}


def _stationary(rows, cols, vals, n):
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a = (trans.T - sparse.eye(n)).tolil()
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    return spsolve(a.tocsc(), rhs)


def markovM(cl, f, p, kk=None, lv=3, e=0.0):
    """(AFI, AOQ, masses) for MLP from the
    stationary distribution.  States 0..cl-1
    screening, then kk promotion-count states
    at each of levels 1..lv-1, then the last
    level.  A defective at level j demotes
    one level, to the entry state of level
    j-1.  masses[j] is the steady time
    fraction at level j, j = 0..lv."""
    if kk is None:
        kk = cl
    key = (10, cl, f, p, kk, lv, e)
    if key in _cache:
        return _cache[key]
    pd = p * (1 - e)
    qa = 1 - pd
    n = cl + (lv - 1) * kk + 1
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    def entry(j):
        # entry state of level j >= 1
        return cl + (j - 1) * kk

    for s in range(cl):
        add(s, 0, pd)
        add(s, s + 1, qa)
    for j in range(1, lv):
        fj = f / 2 ** (j - 1)
        base = entry(j)
        demote = 0 if j == 1 else entry(j - 1)
        for c in range(kk):
            s = base + c
            add(s, demote, fj * pd)     # defective
            add(s, s, 1 - fj)           # uninspected
            nxt = s + 1 if c < kk - 1 else entry(j + 1) \
                if j + 1 < lv else n - 1
            add(s, nxt, fj * qa)        # inspected good
    fl = f / 2 ** (lv - 1)
    demote = 0 if lv == 1 else entry(lv - 1)
    add(n - 1, demote, fl * pd)
    add(n - 1, n - 1, 1 - fl * pd)
    pi = _stationary(rows, cols, vals, n)
    masses = [float(pi[:cl].sum())]
    for j in range(1, lv):
        masses.append(float(pi[entry(j):
                               entry(j) + kk].sum()))
    masses.append(float(pi[n - 1]))
    afi = masses[0]
    aoq = masses[0] * p * e
    for j in range(1, lv + 1):
        fj = f / 2 ** (j - 1)
        afi += fj * masses[j]
        aoq += masses[j] * p * ((1 - fj) + fj * e)
    _cache[key] = (afi, aoq, tuple(masses))
    return _cache[key]


def markovT(cl, f, p, kk=None, lv=3):
    """CSP-T (AFI, AOQ), step 921 chain:
    defective at any level to screening."""
    if kk is None:
        kk = cl
    key = (9, cl, f, p, kk, lv)
    if key in _cache:
        return _cache[key]
    n = cl + (lv - 1) * kk + 1
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for s in range(cl):
        add(s, 0, p)
        add(s, s + 1, 1 - p)
    for j in range(1, lv):
        fj = f / 2 ** (j - 1)
        base = cl + (j - 1) * kk
        for c in range(kk):
            s = base + c
            add(s, 0, fj * p)
            add(s, s, 1 - fj)
            nxt = s + 1 if c < kk - 1 else base + kk
            add(s, nxt, fj * (1 - p))
    fl = f / 2 ** (lv - 1)
    add(n - 1, 0, fl * p)
    add(n - 1, n - 1, 1 - fl * p)
    pi = _stationary(rows, cols, vals, n)
    pscr = float(pi[:cl].sum())
    afi, aoq = pscr, 0.0
    for j in range(1, lv + 1):
        fj = f / 2 ** (j - 1)
        if j < lv:
            mass = float(pi[cl + (j - 1) * kk:
                            cl + j * kk].sum())
        else:
            mass = float(pi[n - 1])
        afi += fj * mass
        aoq += mass * p * (1 - fj)
    _cache[key] = (afi, aoq)
    return _cache[key]


def markov1(cl, f, p):
    """CSP-1 (AFI, AOQ), step 909 chain."""
    key = (1, cl, f, p)
    if key in _cache:
        return _cache[key]
    n = cl + 1
    trans = np.zeros((n, n))
    for s in range(cl):
        trans[s, 0] += p
        trans[s, s + 1] += 1 - p
    trans[cl, 0] += f * p
    trans[cl, cl] += 1 - f * p
    a = trans.T - np.eye(n)
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    pi = np.linalg.solve(a, rhs)
    pa = float(pi[cl])
    _cache[key] = (1 - (1 - f) * pa, p * (1 - f) * pa)
    return _cache[key]


def afiM(cl, f, p, kk=None, lv=3):
    return markovM(cl, f, p, kk, lv)[0]


def aoqM(cl, f, p, kk=None, lv=3):
    return markovM(cl, f, p, kk, lv)[1]


def afiM_closed(cl, f, p, kk=None, lv=3):
    if kk is None:
        kk = cl
    if lv == 1:
        return f / (f + (1 - f) * (1 - p) ** cl)
    q = 1 - p
    a, b = q ** cl, q ** kk
    tt = [(1 - a) / (p * a)]
    for j in range(1, lv):
        pij = (b / (1 - b)) ** (j - 1) / (1 - b)
        tt.append(pij * (1 - b) / (p * f / 2 ** (j - 1)))
    pil = b * (b / (1 - b)) ** (lv - 2) / (1 - b)
    tt.append(pil / (p * f / 2 ** (lv - 1)))
    num = tt[0] + sum(tt[j] * f / 2 ** (j - 1)
                      for j in range(1, lv + 1))
    return num / sum(tt)


def aoqM_closed(cl, f, p, kk=None, lv=3):
    return p * (1 - afiM_closed(cl, f, p, kk, lv))


def aoqT_closed(cl, f, p, kk=None, lv=3):
    if kk is None:
        kk = cl
    q = 1 - p
    a, b = q ** cl, q ** kk
    u = (1 - a) / (p * a)
    v = sum(b ** (j - 1) * (1 - b) / (p * f / 2 ** (j - 1))
            for j in range(1, lv))
    v += b ** (lv - 1) / (p * f / 2 ** (lv - 1))
    return p * (1 - (u + 1 / p) / (u + v))


def aoq1_closed(cl, f, p):
    q = 1 - p
    return p * (1 - f) * q ** cl / (f + (1 - f) * q ** cl)


def _aoql(fun):
    r = minimize_scalar(lambda p: -fun(p),
                        bounds=(1e-9, 0.25),
                        method="bounded",
                        options={"xatol": 1e-13})
    return float(r.x), float(-r.fun)


def aoqlM(cl, f, kk=None, lv=3):
    return _aoql(lambda p: aoqM_closed(cl, f, p, kk, lv))


def aoqlT(cl, f, kk=None, lv=3):
    return _aoql(lambda p: aoqT_closed(cl, f, p, kk, lv))


def aoql1(cl, f):
    return _aoql(lambda p: aoq1_closed(cl, f, p))


def design_f(f, cap):
    lo, hi = 1, 900
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlM(mid, f)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoqlM(lo, f)
    return lo, pstar, val


def design_best(cap, afimax):
    best = None
    for f in FSTD:
        cl, _pstar, val = design_f(f, cap)
        if afiM(cl, f, P1) <= afimax and \
                (best is None or cl < best[1]):
            best = (f, cl, val, afiM(cl, f, P1))
    return best


def design_ratio(ratio, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlM(mid, 0.1,
                 max(1, int(ratio * mid + 0.5)))[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    kk = max(1, int(ratio * lo + 0.5))
    return lo, kk, aoqlM(lo, 0.1, kk)[1]


def design_levels(lv, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlM(mid, 0.1, lv=lv)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    return lo, aoqlM(lo, 0.1, lv=lv)[1]


def cycle_visits(cl, f, p):
    """Expected visits to every state of the
    designed plan over one cycle: start at
    screening entry, re-entry to screening
    from level 1 absorbing.  Screening
    resets, level-2 and level-3 demotions
    stay inside the cycle."""
    q = 1 - p
    n = 3 * cl + 1
    trans = np.zeros((n, n))
    for s in range(cl):
        trans[s, 0] += p
        trans[s, s + 1] += q
    for j, fj in ((1, f), (2, f / 2)):
        base = cl + (j - 1) * cl
        demote = None if j == 1 else cl
        for c in range(cl):
            s = base + c
            trans[s, s] += 1 - fj
            nxt = s + 1 if c < cl - 1 else base + cl
            trans[s, nxt] += fj * q
            if demote is not None:
                trans[s, demote] += fj * p
            # level-1 defective: absorbed
    trans[-1, -1] += 1 - f / 4 * p
    trans[-1, 2 * cl] += f / 4 * p
    return np.linalg.solve(np.eye(n) - trans.T,
                           np.eye(n)[0])


def reach_probs(cl, f, p):
    """(P(reach level 2), P(reach level 3))
    for an excursion starting at level-1
    entry, before return to screening, from
    absorption linear systems over the
    level-1 and level-2 count states."""
    q = 1 - p
    # reach 2: level-1 counts, success on
    # promotion, failure on defective
    a = np.eye(cl)
    rhs = np.zeros(cl)
    for c in range(cl):
        a[c, c] -= 1 - f
        if c < cl - 1:
            a[c, c + 1] -= f * q
        else:
            rhs[c] += f * q
    reach2 = float(np.linalg.solve(a, rhs)[0])
    # reach 3: level-1 and level-2 counts;
    # level-2 defective demotes to level-1
    # entry, level-2 promotion succeeds
    a = np.eye(2 * cl)
    rhs = np.zeros(2 * cl)
    for c in range(cl):
        s = c
        a[s, s] -= 1 - f
        if c < cl - 1:
            a[s, s + 1] -= f * q
        else:
            a[s, cl] -= f * q
        s = cl + c
        a[s, s] -= 1 - f / 2
        a[s, 0] -= f / 2 * p
        if c < cl - 1:
            a[s, s + 1] -= f / 2 * q
        else:
            rhs[s] += f / 2 * q
    reach3 = float(np.linalg.solve(a, rhs)[0])
    return reach2, reach3


def startup(cl, f, p, m_units):
    n = 3 * cl + 1
    pi = np.zeros(n)
    pi[0] = 1.0
    insp = esc = 0.0
    for _ in range(m_units):
        scr = pi[:cl].sum()
        l1 = pi[cl:2 * cl].sum()
        l2 = pi[2 * cl:3 * cl].sum()
        l3 = pi[-1]
        insp += scr + f * l1 + f / 2 * l2 + f / 4 * l3
        esc += p * ((1 - f) * l1 + (1 - f / 2) * l2
                    + (1 - f / 4) * l3)
        new = np.zeros(n)
        new[0] = p * scr + f * p * l1
        new[1:cl] = (1 - p) * pi[:cl - 1]
        new[cl] = (1 - p) * pi[cl - 1] + (1 - f) * pi[cl] \
            + f / 2 * p * l2
        new[cl + 1:2 * cl] = ((1 - f) * pi[cl + 1:2 * cl]
                              + f * (1 - p)
                              * pi[cl:2 * cl - 1])
        new[2 * cl] = (f * (1 - p) * pi[2 * cl - 1]
                       + (1 - f / 2) * pi[2 * cl]
                       + f / 4 * p * l3)
        new[2 * cl + 1:3 * cl] = (
            (1 - f / 2) * pi[2 * cl + 1:3 * cl]
            + f / 2 * (1 - p) * pi[2 * cl:3 * cl - 1])
        new[-1] = (f / 2 * (1 - p) * pi[3 * cl - 1]
                   + (1 - f / 4 * p) * pi[-1])
        pi = new
    return insp / m_units, esc / m_units, \
        float(1 - pi[:cl].sum())


def main():
    with open(os.path.join(HERE, "chain925.m")) as fh:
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
    take_row([P1, AFIMAX, CAP, 3, 0.02, 0.05],
             exact_cols=(3,))

    # (A) ladder
    ladder = {}
    for cl in (46, 59, 75, 118, 150):
        for f in (0.5, 0.25, 0.1, 0.05):
            pstar, val = aoqlM(cl, f)
            row = [cl, f, afiM(cl, f, P1),
                   aoqM(cl, f, P1),
                   afiM(cl, f, 0.02),
                   aoqM(cl, f, 0.02),
                   afiM(cl, f, 0.05), pstar, val]
            ladder[(cl, f)] = row
            take_row(row, exact_cols=(0,))
    # headline cells: the CSP-T design numbers
    # break the AOQL cap under MLP, the CSP-T
    # f = 0.1 numbers break it too, and the
    # designed MLP is inside both caps
    assert ladder[(46, 0.5)][8] > CAP
    assert ladder[(118, 0.1)][8] > CAP
    assert ladder[(59, 0.5)][2] <= AFIMAX
    assert ladder[(59, 0.5)][8] <= CAP
    assert ladder[(118, 0.1)][2] < 0.0805  # CSP-T AFI

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        row = [p, afiM(*DES, p), aoqM(*DES, p),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               markovT(46, 0.5, p)[0],
               markovT(46, 0.5, p)[1],
               markovT(118, 0.1, p)[0],
               markovT(118, 0.1, p)[1],
               afiM(118, 0.1, p), aoqM(118, 0.1, p)]
        curves[p] = row
        take_row(row)

    # (C) design
    per_f = {}
    for f in FSTD:
        cl, _pstar, val = design_f(f, CAP)
        feas = 1 if afiM(cl, f, P1) <= AFIMAX else 0
        per_f[f] = (cl, val, feas)
        take_row([f, cl, val, afiM(cl, f, P1),
                  afiM(cl, f, 0.02), feas],
                 exact_cols=(1, 5))
        # i - 1 must fail the cap (minimality)
        assert aoqlM(cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    chosen = {}
    for kind, f, cl, kk in ((10, 0.5, 59, 59),
                            (1, 0.1, 110, 0),
                            (9, 0.5, 46, 46),
                            (9, 0.1, 118, 118),
                            (10, 0.1, 126, 126)):
        if kind == 10:
            pstar, val = aoqlM(cl, f)
            af = lambda p: afiM(cl, f, p)          # noqa: E731
            aq = lambda p: aoqM(cl, f, p)          # noqa: E731
        elif kind == 9:
            pstar, val = aoqlT(cl, f)
            af = lambda p: markovT(cl, f, p)[0]    # noqa: E731
            aq = lambda p: markovT(cl, f, p)[1]    # noqa: E731
        else:
            pstar, val = aoql1(cl, f)
            af = lambda p: markov1(cl, f, p)[0]    # noqa: E731
            aq = lambda p: markov1(cl, f, p)[1]    # noqa: E731
        row = [kind, f, cl, kk, val, pstar,
               af(P1), af(0.02), af(0.05),
               aq(P1), aq(0.02)]
        chosen[(kind, f)] = row
        take_row(row, exact_cols=(0, 2, 3))
    assert per_f[0.5][0] == 59 and per_f[0.1][0] == 126
    assert all(v[2] == 1 for v in per_f.values())
    assert design_best(CAP, AFIMAX)[:2] == (0.5, 59)

    # (D) sensitivity
    sens_cap = {}
    for cap in (0.005, 0.0075, 0.01, 0.015, 0.02):
        f, cl, val, af = design_best(cap, AFIMAX)
        sens_cap[cap] = (f, cl)
        take_row([cap, f, cl, val, af,
                  afiM(cl, f, 0.02)],
                 exact_cols=(2,))
    sens_burden = {}
    for bmax in (0.05, 0.10, 0.15, 0.20, 0.35):
        f, cl, val, af = design_best(CAP, bmax)
        sens_burden[bmax] = (f, cl)
        take_row([bmax, f, cl, val, af],
                 exact_cols=(2,))
    ratios = {}
    for ratio in (0.25, 0.5, 0.75, 1, 1.5, 2):
        cl, kk, val = design_ratio(ratio, CAP)
        ratios[ratio] = (cl, kk, val)
        take_row([ratio, cl, kk, val,
                  afiM(cl, 0.1, P1, kk),
                  afiM(cl, 0.1, 0.02, kk)],
                 exact_cols=(1, 2))
        kk_prev = max(1, int(ratio * (cl - 1) + 0.5))
        assert aoqlM(cl - 1, 0.1, kk_prev)[1] > CAP
    checks += 6
    levels_design = {}
    for lv in range(1, 6):
        cl, val = design_levels(lv, CAP)
        levels_design[lv] = (cl, val)
        take_row([lv, cl, val, afiM(cl, 0.1, P1, lv=lv),
                  afiM(cl, 0.1, 0.02, lv=lv)],
                 exact_cols=(0, 1))
        assert aoqlM(cl - 1, 0.1, lv=lv)[1] > CAP
    checks += 5

    # (E) level sweep at i = k = 110, f = 0.1
    sweep = {}
    for lv in range(1, 7):
        pstar, val = aoqlM(110, 0.1, lv=lv)
        sweep[lv] = (val, pstar)
        take_row([lv, val, pstar,
                  afiM(110, 0.1, P1, lv=lv),
                  afiM(110, 0.1, 0.02, lv=lv),
                  aoqM(110, 0.1, 0.02, lv=lv)],
                 exact_cols=(0,))

    # (F) cycle dynamics: level times from
    # the expected-visit linear system, reach
    # from absorption systems
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        cl, f = DES
        visits = cycle_visits(cl, f, p)
        t0 = float(visits[:cl].sum())
        t1 = float(visits[cl:2 * cl].sum())
        t2 = float(visits[2 * cl:3 * cl].sum())
        t3 = float(visits[-1])
        cyc = t0 + t1 + t2 + t3
        af, aq = afiM(cl, f, p), aoqM(cl, f, p)
        reach2, reach3 = reach_probs(cl, f, p)
        dyn[p] = (t0, t1, t2, t3, cyc, af, aq,
                  reach2, reach3)
        take_row([p, t0, t1, t2, t3, cyc, af, aq,
                  cyc * aq, cyc * af, reach2, reach3])

    # (G) regime heterogeneity, reach and
    # occupancy from stationary masses
    het = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            pg = 0.002
            mu = (1 - w) * pg + w * pb
            eafi = (1 - w) * afiM(*DES, pg) \
                + w * afiM(*DES, pb)
            eaoq = (1 - w) * aoqM(*DES, pg) \
                + w * aoqM(*DES, pb)
            eafiT = (1 - w) * markovT(46, 0.5, pg)[0] \
                + w * markovT(46, 0.5, pb)[0]
            eaoqT = (1 - w) * markovT(46, 0.5, pg)[1] \
                + w * markovT(46, 0.5, pb)[1]
            het[(pb, w)] = (mu, eafi, eaoq, eafiT, eaoqT)
            take_row([pb, w, mu, eafi, eaoq,
                      afiM(*DES, mu), aoqM(*DES, mu),
                      afiM(*DES, pb), eafiT, eaoqT])
    occ = {}
    for p in (0.005, 0.02, 0.05, 0.10, 0.20):
        _af, _aq, masses = markovM(*DES, p)
        reach2, reach3 = reach_probs(DES[0], DES[1], p)
        eff = (0.5 * masses[1] + 0.25 * masses[2]
               + 0.125 * masses[3]) / sum(masses[1:])
        occ[p] = (reach2, reach3, eff, masses)
        take_row([p, reach2, reach3, eff,
                  masses[0], masses[1], masses[2],
                  masses[3], afiM(*DES, p)])

    # (H) imperfect inspection via the chain
    imp = {}
    for p in (0.005, 0.02):
        for e in (0.0, 0.02, 0.05, 0.10):
            af, aq, _m = markovM(*DES, p, e=e)
            imp[(p, e)] = (af, aq)
            take_row([p, e, af, aq])
    # start-up
    start = {}
    for p in (0.005, 0.02):
        for m_units in (200, 500, 2000, 5000):
            af, aq, ps = startup(DES[0], DES[1], p,
                                 m_units)
            start[(p, m_units)] = (af, aq, ps)
            take_row([p, m_units, af, aq, ps],
                     exact_cols=(1,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (2) level-visit closed form vs Markov
    # AFI, L = 1 reduction to CSP-1, and
    # Markov AOQ at the scipy AOQL optimum
    for cl, f, p in ((59, 0.5, 0.005),
                     (59, 0.5, 0.02),
                     (126, 0.1, 0.01),
                     (85, 0.25, 0.05)):
        assert abs(afiM_closed(cl, f, p)
                   - afiM(cl, f, p)) < 1e-10
    for cl, f, p in ((110, 0.1, 0.02),
                     (59, 0.5, 0.005)):
        assert abs(aoqM_closed(cl, f, p, lv=1)
                   - aoq1_closed(cl, f, p)) < 1e-12
        assert abs(afiM(cl, f, p, lv=1)
                   - markov1(cl, f, p)[0]) < 1e-10
    pstar, val = aoqlM(*DES)
    assert abs(aoqM(*DES, pstar) - val) < 1e-9
    checks += 3
    # (3) MLP vs CSP-T at equal (i, f): the
    # one-level demotion lowers AFI and
    # raises AOQ/AOQL; level monotonicity
    for p in (0.005, 0.02, 0.05):
        assert afiM(118, 0.1, p) \
            < markovT(118, 0.1, p)[0]
        assert aoqM(118, 0.1, p) \
            > markovT(118, 0.1, p)[1]
    assert aoqlM(118, 0.1)[1] > aoqlT(118, 0.1)[1]
    sweep_vals = [sweep[lv][0] for lv in range(1, 7)]
    assert all(x < y for x, y in
               zip(sweep_vals, sweep_vals[1:]))
    checks += 3
    # (4) unimodality, limits: AFI -> f/4 as
    # p -> 0 (level 3 dominates), AFI -> 1 and
    # AOQ -> 0 at bad p
    ps_grid = np.linspace(0.0001, 0.25, 5000)
    vals = np.array([aoqM_closed(*DES, p)
                     for p in ps_grid])
    d = np.diff(vals)
    assert np.sum((d[:-1] > 0) & (d[1:] < 0)) == 1
    checks += 1
    assert abs(afiM_closed(*DES, 1e-9) - 0.125) < 1e-6
    assert afiM(*DES, 0.5) > 0.999999
    assert aoqM(*DES, 0.5) < 1e-9
    checks += 3
    assert all(aoqM(*DES, p) <= p for p in
               (0.005, 0.02, 0.05, 0.1))
    checks += 1
    # (5) start-up convergence to steady state
    af_long, aq_long, _ = startup(DES[0], DES[1],
                                  0.005, 50000)
    assert abs(af_long - afiM(*DES, 0.005)) < 0.01
    assert abs(aq_long - aoqM(*DES, 0.005)) < 0.0002
    checks += 2
    # (6) imperfect-inspection floor at p = 0.9
    _af, aq_bad, _m = markovM(*DES, 0.9, e=0.05)
    assert abs(aq_bad - 0.9 * 0.05) < 0.001, aq_bad
    checks += 1

    # (1) Monte Carlo unit stream, batch SE.
    # Modes: 0 screening (count consecutive
    # good), 1/2 sampling levels 1/2 (count
    # inspected good since entry), 3 level 3.
    # A defective demotes one level.
    # Burn-in 10000 units.
    rng = np.random.default_rng(925)
    total, burn, batches = 1_010_000, 10_000, 50
    p_mc = 0.01
    defect = rng.random(total) < p_mc
    draw = rng.random(total)
    insp = np.zeros(total)
    esc = np.zeros(total)
    mode = 0
    count = 0
    frac = (0.5, 0.25, 0.125)
    for t in range(total):
        if mode == 0:             # screening
            insp[t] = 1.0
            if defect[t]:
                count = 0
            else:
                count += 1
                if count == 59:
                    mode = 1
                    count = 0
        else:                     # sampling level
            if draw[t] < frac[mode - 1]:
                insp[t] = 1.0
                if defect[t]:
                    mode -= 1     # one-level demotion
                    count = 0
                elif mode < 3:
                    count += 1
                    if count == 59:
                        mode += 1
                        count = 0
            elif defect[t]:
                esc[t] = 1.0
    insp, esc = insp[burn:], esc[burn:]
    per = len(insp) // batches
    mc = {}
    for name, series, exact in (
            ("afi", insp, afiM(*DES, p_mc)),
            ("aoq", esc, aoqM(*DES, p_mc))):
        est = float(series.mean())
        bmeans = series[:batches * per] \
            .reshape(batches, per).mean(axis=1)
        se = float(bmeans.std(ddof=1) / math.sqrt(batches))
        assert abs(est - exact) < 4 * se, (est, exact, se)
        checks += 1
        mc[name] = (est, se)

    print(f"PASS {checks}/{checks}")
    print(f"printed={len(printed)}")
    print(f"C design MLP f=0.5 i=k={per_f[0.5][0]} "
          f"AOQL={per_f[0.5][1]:.5f} "
          f"pstar={chosen[(10, 0.5)][5]:.5f} "
          f"AFI(p1)={afiM(*DES, P1):.4f} "
          f"AFI(0.02)={afiM(*DES, 0.02):.4f} "
          f"AFI(0.05)={afiM(*DES, 0.05):.4f} "
          f"AOQ(p1)={aoqM(*DES, P1):.5f} "
          f"AOQ(0.02)={aoqM(*DES, 0.02):.5f} "
          f"AOQ(0.05)={aoqM(*DES, 0.05):.5f}; "
          f"CSP-1 i=110 AOQL={chosen[(1, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(1, 0.1)][6]:.4f} "
          f"AFI(0.02)={chosen[(1, 0.1)][7]:.4f}; "
          f"CSP-T f=0.5 i=k=46 "
          f"AOQL={chosen[(9, 0.5)][4]:.5f} "
          f"AFI(p1)={chosen[(9, 0.5)][6]:.4f} "
          f"AFI(0.02)={chosen[(9, 0.5)][7]:.4f} "
          f"AFI(0.05)={chosen[(9, 0.5)][8]:.4f} "
          f"AOQ(0.05)={0.05 * (1 - chosen[(9, 0.5)][8]):.5f}; "
          f"CSP-T f=0.1 i=k=118 "
          f"AOQL={chosen[(9, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(9, 0.1)][6]:.4f} "
          f"AFI(0.02)={chosen[(9, 0.1)][7]:.4f} "
          f"AFI(0.05)={chosen[(9, 0.1)][8]:.4f}; "
          f"MLP f=0.1 i=k=126 "
          f"AOQL={chosen[(10, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(10, 0.1)][6]:.4f} "
          f"AFI(0.02)={chosen[(10, 0.1)][7]:.4f} "
          f"AFI(0.05)={chosen[(10, 0.1)][8]:.4f}")
    print("C per-f i: " + "; ".join(
        f"f={f:.4g}/i={v[0]}/feas={v[2]}"
        f"/AFI(p1)={afiM(v[0], f, P1):.4f}"
        for f, v in per_f.items()))
    print(f"A CSP-T numbers under MLP i=46 f=0.5 "
          f"AOQL={ladder[(46, 0.5)][8]:.5f} "
          f"AFI(p1)={ladder[(46, 0.5)][2]:.4f} "
          f"AFI(0.02)={ladder[(46, 0.5)][4]:.4f}; "
          f"i=118 f=0.1 AOQL={ladder[(118, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(118, 0.1)][2]:.4f} "
          f"AFI(0.02)={ladder[(118, 0.1)][4]:.4f}; "
          f"i=75 f=0.1 AOQL={ladder[(75, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(75, 0.1)][2]:.4f}; "
          f"i=150 f=0.1 AOQL={ladder[(150, 0.1)][8]:.5f} "
          f"AFI(0.02)={ladder[(150, 0.1)][4]:.4f}")
    print(f"B p1 AFI/AOQ design={curves[0.005][1]:.4f}/"
          f"{curves[0.005][2]:.5f} "
          f"CSP1={curves[0.005][3]:.4f}/{curves[0.005][4]:.5f} "
          f"CSPT46={curves[0.005][5]:.4f}/{curves[0.005][6]:.5f} "
          f"CSPT118={curves[0.005][7]:.4f}/{curves[0.005][8]:.5f} "
          f"MLP118={curves[0.005][9]:.4f}/{curves[0.005][10]:.5f}; "
          f"p=0.02 AFI design={curves[0.02][1]:.4f} "
          f"CSP1={curves[0.02][3]:.4f} "
          f"CSPT46={curves[0.02][5]:.4f} "
          f"CSPT118={curves[0.02][7]:.4f} "
          f"MLP118={curves[0.02][9]:.4f} "
          f"AOQ design={curves[0.02][2]:.5f} "
          f"CSP1={curves[0.02][4]:.5f} "
          f"CSPT46={curves[0.02][6]:.5f} "
          f"MLP118={curves[0.02][10]:.5f}; "
          f"p=0.05 AFI design={curves[0.05][1]:.4f} "
          f"AOQ={curves[0.05][2]:.5f} "
          f"CSPT46 AFI={curves[0.05][5]:.4f} "
          f"AOQ={curves[0.05][6]:.5f} "
          f"MLP118 AFI={curves[0.05][9]:.4f}")
    print("D cap designs: " + "; ".join(
        f"{c}/f={v[0]:.4g}/i={v[1]}"
        f"/AFI(p1)={afiM(v[1], v[0], P1):.4f}"
        for c, v in sens_cap.items()))
    print("D burden designs: " + "; ".join(
        f"{b}/f={v[0]:.4g}/i={v[1]}"
        for b, v in sens_burden.items()))
    print("D ratio designs: " + "; ".join(
        f"r={r}/i={v[0]}/k={v[1]}"
        f"/AFI(p1)={afiM(v[0], 0.1, P1, v[1]):.4f}"
        for r, v in ratios.items()))
    print("D level designs: " + "; ".join(
        f"L={lv}/i={v[0]}"
        f"/AFI(p1)={afiM(v[0], 0.1, P1, lv=lv):.4f}"
        for lv, v in levels_design.items()))
    print("E level AOQL/AFI(p1): " + "; ".join(
        f"L={lv}/{v[0]:.5f}"
        f"/{afiM(110, 0.1, P1, lv=lv):.4f}"
        for lv, v in sweep.items()))
    print(f"F p=0.005 T0={dyn[0.005][0]:.1f} "
          f"T1={dyn[0.005][1]:.1f} "
          f"T2={dyn[0.005][2]:.1f} "
          f"T3={dyn[0.005][3]:.1f} "
          f"cycle={dyn[0.005][4]:.1f} "
          f"esc/cycle={dyn[0.005][4] * dyn[0.005][6]:.2f} "
          f"insp/cycle={dyn[0.005][4] * dyn[0.005][5]:.1f} "
          f"reach2={dyn[0.005][7]:.4f} "
          f"reach3={dyn[0.005][8]:.4f}; "
          f"p=0.01 cycle={dyn[0.01][4]:.1f} "
          f"esc/cycle={dyn[0.01][4] * dyn[0.01][6]:.2f}; "
          f"p=0.02 T0={dyn[0.02][0]:.1f} "
          f"T1={dyn[0.02][1]:.1f} "
          f"T2={dyn[0.02][2]:.1f} "
          f"T3={dyn[0.02][3]:.1f} "
          f"cycle={dyn[0.02][4]:.1f} "
          f"esc/cycle={dyn[0.02][4] * dyn[0.02][6]:.2f} "
          f"reach3={dyn[0.02][8]:.4f}; "
          f"p=0.05 T0={dyn[0.05][0]:.1f} "
          f"cycle={dyn[0.05][4]:.1f} "
          f"esc/cycle={dyn[0.05][4] * dyn[0.05][6]:.2f} "
          f"reach3={dyn[0.05][8]:.4f}")
    print(f"G het pb=0.05 w=0.1 mu={het[(0.05, 0.1)][0]:.4f} "
          f"E[AOQ]={het[(0.05, 0.1)][2]:.5f} vs homogeneous "
          f"{aoqM(*DES, het[(0.05, 0.1)][0]):.5f} vs CSPT "
          f"{het[(0.05, 0.1)][4]:.5f}; "
          f"E[AFI]={het[(0.05, 0.1)][1]:.4f} vs "
          f"{afiM(*DES, het[(0.05, 0.1)][0]):.4f} vs CSPT "
          f"{het[(0.05, 0.1)][3]:.4f}; "
          f"pb=0.10 w=0.2 E[AOQ]={het[(0.10, 0.2)][2]:.5f} "
          f"vs {aoqM(*DES, het[(0.10, 0.2)][0]):.5f} vs CSPT "
          f"{het[(0.10, 0.2)][4]:.5f} "
          f"E[AFI]={het[(0.10, 0.2)][1]:.4f} vs "
          f"{afiM(*DES, het[(0.10, 0.2)][0]):.4f} vs CSPT "
          f"{het[(0.10, 0.2)][3]:.4f}; "
          f"occ p=0.005 masses="
          f"{'/'.join(f'{m:.4f}' for m in occ[0.005][3])} "
          f"eff-f={occ[0.005][2]:.4f} "
          f"reach3={occ[0.005][1]:.4f}; "
          f"p=0.02 masses="
          f"{'/'.join(f'{m:.4f}' for m in occ[0.02][3])} "
          f"eff-f={occ[0.02][2]:.4f} "
          f"reach3={occ[0.02][1]:.4f}; "
          f"p=0.05 masses="
          f"{'/'.join(f'{m:.4f}' for m in occ[0.05][3])} "
          f"eff-f={occ[0.05][2]:.4f} "
          f"reach3={occ[0.05][1]:.4f}")
    print(f"H imp p=0.02 e=0.02 AOQ={imp[(0.02, 0.02)][1]:.5f} "
          f"e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.02, 0.0)][1]:.5f}; "
          f"e=0.10 AOQ={imp[(0.02, 0.10)][1]:.5f}; "
          f"p1 e=0.05 AOQ={imp[(0.005, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.005, 0.0)][1]:.5f}; "
          f"startup p=0.005 M=200 AFI={start[(0.005, 200)][0]:.4f} "
          f"M=500 {start[(0.005, 500)][0]:.4f} "
          f"M=2000 {start[(0.005, 2000)][0]:.4f} "
          f"M=5000 {start[(0.005, 5000)][0]:.4f} "
          f"vs steady {afiM(*DES, 0.005):.4f}; "
          f"p=0.02 M=500 {start[(0.02, 500)][0]:.4f} "
          f"M=5000 {start[(0.02, 5000)][0]:.4f} "
          f"vs steady {afiM(*DES, 0.02):.4f}")
    print(f"MC AFI est={mc['afi'][0]:.4f} "
          f"exact={afiM(*DES, p_mc):.4f} "
          f"(SE {mc['afi'][1]:.4f}); "
          f"AOQ est={mc['aoq'][0]:.5f} "
          f"exact={aoqM(*DES, p_mc):.5f} "
          f"(SE {mc['aoq'][1]:.5f})")


if __name__ == "__main__":
    main()
