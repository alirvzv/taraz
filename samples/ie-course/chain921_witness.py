#!/usr/bin/env python3
"""Independent witness for chain921.m
(tightened three-level continuous sampling
plan CSP-T: clearance number i, promotion
number k = i, sampling levels f, f/2, f/4,
AFI/AOQ, design under an AOQL cap and an
inspection-burden cap, comparison with the
CSP-1 design of step 909, the CSP-2 design
of step 913 and the CSP-3 design of step
917, promotion and level sensitivity, cycle
dynamics, regime heterogeneity and level
reach, imperfect inspection, start-up).

CSP-T is the tightened three-level plan of
Fordice (1972), in MIL-STD-1235C (1988),
not a Dodge and Torrey plan: 100% screening
until i consecutive conforming units, then
sampling at fraction f, dropping to f/2
after i consecutively sampled conforming
units and to f/4 after i more; a defective
at any level returns the plan to screening.
The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once.  AFI and AOQ are NOT
recomputed from the script's renewal means:
they come from the stationary distribution
of the (i + (L-1)k + 1)-state Markov chain
(screening counts, k promotion counts at
each of levels 1..L-1, last level), solved
as a sparse linear system.  CSP-1, CSP-2
and CSP-3 comparison rows use the chains
of steps 909, 913 and 917.  The imperfect-
inspection rows use the same chain with
detected-defective probability p(1-e).
AOQL values come from scipy bounded
optimisation of the closed-form AOQ
(script: golden section on [0, 0.25]), with
the Markov AOQ checked against the optimum
at pstar, and every design search is
repeated, including the check that i - 1
fails the AOQL cap.  Phase means in (F)
come from hitting-time / expected-visit
linear systems, not the script's level
formulas, and the effective sampling
fraction in (G) from the expected-visit
sampling time.  Start-up rows come from a
vectorised numpy state recursion (script:
scalar loops).

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo of
the unit stream (designed plan, p = 0.01,
1M units, batch-means SE) against exact
AFI and AOQ, both within 4 SE; (2) the
renewal Pa closed form agrees with the
Markov sampling-basis fraction at design
points, and at L = 1 the plan is exactly
CSP-1, in closed form and in the chain
(the derivation itself is what is checked);
(3) at equal (i, f) CSP-T has strictly
lower AFI and strictly higher AOQ/AOQL
than CSP-1, and each added level strictly
lowers AFI and raises the AOQL in the
sweep; (4) AOQ unimodality on a grid,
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
DES = (46, 0.5)                # designed CSP-T

_cache = {}


def _stationary(rows, cols, vals, n):
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a = (trans.T - sparse.eye(n)).tolil()
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    return spsolve(a.tocsc(), rhs)


def markovT(cl, f, p, kk=None, lv=3, e=0.0):
    """(AFI, AOQ, Pa) for CSP-T from the
    stationary distribution.  States 0..cl-1
    screening, then kk promotion-count states
    at each of levels 1..lv-1, then the last
    level.  Pa is the sampling-basis
    fraction."""
    if kk is None:
        kk = cl
    key = (9, cl, f, p, kk, lv, e)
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

    for s in range(cl):
        add(s, 0, pd)
        add(s, s + 1, qa)
    for j in range(1, lv):
        fj = f / 2 ** (j - 1)
        base = cl + (j - 1) * kk
        for c in range(kk):
            s = base + c
            add(s, 0, fj * pd)          # defective
            add(s, s, 1 - fj)           # uninspected
            nxt = s + 1 if c < kk - 1 else base + kk
            add(s, nxt, fj * qa)        # inspected good
    fl = f / 2 ** (lv - 1)
    add(n - 1, 0, fl * pd)
    add(n - 1, n - 1, 1 - fl * pd)
    pi = _stationary(rows, cols, vals, n)
    pscr = float(pi[:cl].sum())
    afi = pscr
    aoq = pscr * p * e
    for j in range(1, lv + 1):
        fj = f / 2 ** (j - 1)
        if j < lv:
            mass = float(pi[cl + (j - 1) * kk:
                            cl + j * kk].sum())
        else:
            mass = float(pi[n - 1])
        afi += fj * mass
        aoq += mass * p * ((1 - fj) + fj * e)
    _cache[key] = (afi, aoq, 1 - pscr)
    return _cache[key]


def markov1(cl, f, p):
    """CSP-1 (AFI, AOQ, Pa), step 909 chain."""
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
    _cache[key] = (1 - (1 - f) * pa, p * (1 - f) * pa, pa)
    return _cache[key]


def markov2(i1, i2, f, p):
    """CSP-2 (AFI, AOQ, Pa), step 913 chain."""
    key = (2, i1, i2, f, p)
    if key in _cache:
        return _cache[key]
    n = i1 + 1 + i2
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for s in range(i1):
        add(s, 0, p)
        add(s, s + 1, 1 - p)
    add(i1, i1, 1 - f * p)
    add(i1, i1 + 1, f * p)
    for j in range(i2):
        s = i1 + 1 + j
        add(s, 0, f * p)
        add(s, s, 1 - f)
        nxt = i1 if j == i2 - 1 else s + 1
        add(s, nxt, f * (1 - p))
    pi = _stationary(rows, cols, vals, n)
    pa = float(pi[i1:].sum())
    _cache[key] = (1 - (1 - f) * pa, p * (1 - f) * pa, pa)
    return _cache[key]


def markov3(cl, kk, f, p, m=4):
    """CSP-3 (AFI, AOQ, Pa), step 917 chain."""
    key = (3, cl, kk, f, p, m)
    if key in _cache:
        return _cache[key]
    q = 1 - p
    n = cl + 1 + 2 * m + kk
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for s in range(cl):
        add(s, 0, p)
        add(s, s + 1, q)
    add(cl, cl, 1 - f * p)
    add(cl, cl + 1, f * p)
    for j in range(m):
        s = cl + 1 + j
        t = cl + 1 + m + j
        if j < m - 1:
            add(s, s + 1, q)
            add(s, t + 1, p)
            add(t, t + 1, 1.0)
        else:
            add(s, cl + 1 + 2 * m, q)
            add(s, 0, p)
            add(t, 0, 1.0)
    for j in range(kk):
        s = cl + 1 + 2 * m + j
        add(s, 0, f * p)
        add(s, s, 1 - f)
        nxt = cl if j == kk - 1 else s + 1
        add(s, nxt, f * q)
    pi = _stationary(rows, cols, vals, n)
    pscr = float(pi[:cl].sum())
    pburst = float(pi[cl + 1:cl + 1 + 2 * m].sum())
    pa = float(pi[cl] + pi[cl + 1 + 2 * m:].sum())
    _cache[key] = (pscr + pburst + f * pa,
                   p * (1 - f) * pa, pa)
    return _cache[key]


def afiT(cl, f, p, kk=None, lv=3):
    return markovT(cl, f, p, kk, lv)[0]


def aoqT(cl, f, p, kk=None, lv=3):
    return markovT(cl, f, p, kk, lv)[1]


def uv_closed(cl, f, p, kk=None, lv=3):
    if kk is None:
        kk = cl
    q = 1 - p
    a, b = q ** cl, q ** kk
    u = (1 - a) / (p * a)
    v = sum(b ** (j - 1) * (1 - b) / (p * f / 2 ** (j - 1))
            for j in range(1, lv))
    v += b ** (lv - 1) / (p * f / 2 ** (lv - 1))
    return u, v


def pa_closed(cl, f, p, kk=None, lv=3):
    u, v = uv_closed(cl, f, p, kk, lv)
    return v / (u + v)


def aoqT_closed(cl, f, p, kk=None, lv=3):
    u, v = uv_closed(cl, f, p, kk, lv)
    return p * (1 - (u + 1 / p) / (u + v))


def aoq1_closed(cl, f, p):
    q = 1 - p
    return p * (1 - f) * q ** cl / (f + (1 - f) * q ** cl)


def aoq2_closed(i1, i2, f, p):
    q = 1 - p
    pa = q ** i1 * (2 - q ** i2) / (
        f * (1 - q ** i1) * (1 - q ** i2)
        + q ** i1 * (2 - q ** i2))
    return p * (1 - f) * pa


def aoq3_closed(cl, kk, f, p, m=4):
    q = 1 - p
    num = q ** cl * (1 + q ** m - q ** (kk + m))
    pa = num / (f * (1 - q ** cl) * (1 - q ** (kk + m))
                + num + m * f * p * q ** cl)
    return p * (1 - f) * pa


def _aoql(fun):
    r = minimize_scalar(lambda p: -fun(p),
                        bounds=(1e-9, 0.25),
                        method="bounded",
                        options={"xatol": 1e-13})
    return float(r.x), float(-r.fun)


def aoqlT(cl, f, kk=None, lv=3):
    return _aoql(lambda p: aoqT_closed(cl, f, p, kk, lv))


def aoql1(cl, f):
    return _aoql(lambda p: aoq1_closed(cl, f, p))


def aoql2(i1, i2, f):
    return _aoql(lambda p: aoq2_closed(i1, i2, f, p))


def aoql3(cl, kk, f):
    return _aoql(lambda p: aoq3_closed(cl, kk, f, p))


def design_f(f, cap):
    lo, hi = 1, 900
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlT(mid, f)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoqlT(lo, f)
    return lo, pstar, val


def design_best(cap, afimax):
    best = None
    for f in FSTD:
        cl, _pstar, val = design_f(f, cap)
        if afiT(cl, f, P1) <= afimax and \
                (best is None or cl < best[1]):
            best = (f, cl, val, afiT(cl, f, P1))
    return best


def design_ratio(ratio, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlT(mid, 0.1,
                 max(1, int(ratio * mid + 0.5)))[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    kk = max(1, int(ratio * lo + 0.5))
    return lo, kk, aoqlT(lo, 0.1, kk)[1]


def design_levels(lv, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlT(mid, 0.1, lv=lv)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    return lo, aoqlT(lo, 0.1, lv=lv)[1]


def sampling_visits(cl, f, p):
    """Expected visits to the sampling-phase
    states (level-1 counts, level-2 counts,
    level 3) of the designed plan, return to
    screening absorbing, starting at level 1
    with count 0."""
    kk = cl
    q = 1 - p
    m_states = 2 * kk + 1
    trans = np.zeros((m_states, m_states))
    for j, fj in ((0, f), (1, f / 2)):
        base = j * kk
        for c in range(kk):
            s = base + c
            trans[s, s] += 1 - fj
            nxt = s + 1 if c < kk - 1 else base + kk
            trans[s, nxt] += fj * q
            # fj*p mass: screening, absorbed
    trans[-1, -1] += 1 - f / 4 * p
    return np.linalg.solve(np.eye(m_states) - trans.T,
                           np.eye(m_states)[0])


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
        new[0] = p * scr + f * p * l1 \
            + f / 2 * p * l2 + f / 4 * p * l3
        new[1:cl] = (1 - p) * pi[:cl - 1]
        new[cl] = (1 - p) * pi[cl - 1] + (1 - f) * pi[cl]
        new[cl + 1:2 * cl] = ((1 - f) * pi[cl + 1:2 * cl]
                              + f * (1 - p)
                              * pi[cl:2 * cl - 1])
        new[2 * cl] = (f * (1 - p) * pi[2 * cl - 1]
                       + (1 - f / 2) * pi[2 * cl])
        new[2 * cl + 1:3 * cl] = (
            (1 - f / 2) * pi[2 * cl + 1:3 * cl]
            + f / 2 * (1 - p) * pi[2 * cl:3 * cl - 1])
        new[-1] = (f / 2 * (1 - p) * pi[3 * cl - 1]
                   + (1 - f / 4 * p) * pi[-1])
        pi = new
    return insp / m_units, esc / m_units, \
        float(1 - pi[:cl].sum())


def main():
    with open(os.path.join(HERE, "chain921.m")) as fh:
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
    for cl in (40, 46, 75, 110, 150):
        for f in (0.5, 0.25, 0.1, 0.05):
            pstar, val = aoqlT(cl, f)
            row = [cl, f, afiT(cl, f, P1),
                   aoqT(cl, f, P1),
                   afiT(cl, f, 0.02),
                   aoqT(cl, f, 0.02),
                   afiT(cl, f, 0.05), pstar, val]
            ladder[(cl, f)] = row
            take_row(row, exact_cols=(0,))
    # headline cells: the CSP-1 numbers break
    # the AOQL cap under CSP-T too, while the
    # designed CSP-T is inside both caps even
    # at the largest ladder fraction f = 0.5
    assert ladder[(110, 0.1)][8] > CAP
    assert ladder[(46, 0.5)][2] <= AFIMAX
    assert ladder[(46, 0.5)][8] <= CAP
    assert ladder[(110, 0.1)][2] < 0.1617  # CSP-1 AFI

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        row = [p, afiT(*DES, p), aoqT(*DES, p),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               markov2(146, 146, 0.1, p)[0],
               markov2(146, 146, 0.1, p)[1],
               markov3(143, 143, 0.1, p)[0],
               markov3(143, 143, 0.1, p)[1],
               afiT(110, 0.1, p), aoqT(110, 0.1, p)]
        curves[p] = row
        take_row(row)

    # (C) design
    per_f = {}
    for f in FSTD:
        cl, _pstar, val = design_f(f, CAP)
        feas = 1 if afiT(cl, f, P1) <= AFIMAX else 0
        per_f[f] = (cl, val, feas)
        take_row([f, cl, val, afiT(cl, f, P1),
                  afiT(cl, f, 0.02), feas],
                 exact_cols=(1, 5))
        # i - 1 must fail the cap (minimality)
        assert aoqlT(cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    chosen = {}
    for kind, f, cl, kk in ((9, 0.5, 46, 46),
                            (1, 0.1, 110, 0),
                            (2, 0.1, 146, 146),
                            (3, 0.1, 143, 143),
                            (9, 0.1, 118, 118)):
        if kind == 9:
            pstar, val = aoqlT(cl, f)
            af = lambda p: afiT(cl, f, p)          # noqa: E731
            aq = lambda p: aoqT(cl, f, p)          # noqa: E731
        elif kind == 3:
            pstar, val = aoql3(cl, kk, f)
            af = lambda p: markov3(cl, kk, f, p)[0]  # noqa: E731
            aq = lambda p: markov3(cl, kk, f, p)[1]  # noqa: E731
        elif kind == 2:
            pstar, val = aoql2(cl, kk, f)
            af = lambda p: markov2(cl, kk, f, p)[0]  # noqa: E731
            aq = lambda p: markov2(cl, kk, f, p)[1]  # noqa: E731
        else:
            pstar, val = aoql1(cl, f)
            af = lambda p: markov1(cl, f, p)[0]    # noqa: E731
            aq = lambda p: markov1(cl, f, p)[1]    # noqa: E731
        row = [kind, f, cl, kk, val, pstar,
               af(P1), af(0.02), af(0.05),
               aq(P1), aq(0.02)]
        chosen[(kind, f)] = row
        take_row(row, exact_cols=(0, 2, 3))
    assert per_f[0.5][0] == 46 and per_f[0.1][0] == 118
    assert all(v[2] == 1 for v in per_f.values())
    assert design_best(CAP, AFIMAX)[:2] == (0.5, 46)

    # (D) sensitivity
    sens_cap = {}
    for cap in (0.005, 0.0075, 0.01, 0.015, 0.02):
        f, cl, val, af = design_best(cap, AFIMAX)
        sens_cap[cap] = (f, cl)
        take_row([cap, f, cl, val, af,
                  afiT(cl, f, 0.02)],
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
                  afiT(cl, 0.1, P1, kk),
                  afiT(cl, 0.1, 0.02, kk)],
                 exact_cols=(1, 2))
        kk_prev = max(1, int(ratio * (cl - 1) + 0.5))
        assert aoqlT(cl - 1, 0.1, kk_prev)[1] > CAP
    checks += 6
    levels_design = {}
    for lv in range(1, 6):
        cl, val = design_levels(lv, CAP)
        levels_design[lv] = (cl, val)
        take_row([lv, cl, val, afiT(cl, 0.1, P1, lv=lv),
                  afiT(cl, 0.1, 0.02, lv=lv)],
                 exact_cols=(0, 1))
        assert aoqlT(cl - 1, 0.1, lv=lv)[1] > CAP
    checks += 5

    # (E) level sweep at i = k = 110, f = 0.1
    sweep = {}
    for lv in range(1, 7):
        pstar, val = aoqlT(110, 0.1, lv=lv)
        sweep[lv] = (val, pstar)
        take_row([lv, val, pstar,
                  afiT(110, 0.1, P1, lv=lv),
                  afiT(110, 0.1, 0.02, lv=lv),
                  aoqT(110, 0.1, 0.02, lv=lv)],
                 exact_cols=(0,))

    # (F) cycle dynamics: phase means from
    # linear systems, not the script's level
    # formulas.  E[T100] by the recursion
    # E_j = 1 + p E_0 + (1-p) E_{j+1}; level
    # means as expected visit counts over the
    # sampling-phase states with return to
    # screening absorbing.
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        cl, f = DES
        q = 1 - p
        a = np.eye(cl)
        rhs = np.ones(cl)
        for s in range(cl):
            a[s, 0] -= p
            if s + 1 < cl:
                a[s, s + 1] -= q
        t100 = float(np.linalg.solve(a, rhs)[0])
        visits = sampling_visits(cl, f, p)
        t1 = float(visits[:cl].sum())
        t2 = float(visits[cl:2 * cl].sum())
        t3 = float(visits[-1])
        cyc = t100 + t1 + t2 + t3
        af, aq, _pa = markovT(cl, f, p)
        dyn[p] = (t100, t1, t2, t3, cyc, af, aq)
        take_row([p, t100, t1, t2, t3, cyc, af, aq,
                  cyc * aq, t100 + 1 / p,
                  q ** cl, q ** cl, q ** (2 * cl)])

    # (G) regime heterogeneity and level reach
    het = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            pg = 0.002
            mu = (1 - w) * pg + w * pb
            eafi = (1 - w) * afiT(*DES, pg) \
                + w * afiT(*DES, pb)
            eaoq = (1 - w) * aoqT(*DES, pg) \
                + w * aoqT(*DES, pb)
            eafi3 = (1 - w) * markov3(143, 143, 0.1, pg)[0] \
                + w * markov3(143, 143, 0.1, pb)[0]
            eaoq3 = (1 - w) * markov3(143, 143, 0.1, pg)[1] \
                + w * markov3(143, 143, 0.1, pb)[1]
            het[(pb, w)] = (mu, eafi, eaoq, eafi3, eaoq3)
            take_row([pb, w, mu, eafi, eaoq,
                      afiT(*DES, mu), aoqT(*DES, mu),
                      afiT(*DES, pb), eafi3, eaoq3])
    reach = {}
    for p in (0.005, 0.02, 0.05, 0.10, 0.20):
        q = 1 - p
        aa = q ** DES[0]
        v = float(sampling_visits(*DES, p).sum())
        reach[p] = (aa, aa ** 2, (1 / p) / v)
        take_row([p, aa, aa ** 2, (1 / p) / v,
                  afiT(*DES, p)])

    # (H) imperfect inspection via the chain
    imp = {}
    for p in (0.005, 0.02):
        for e in (0.0, 0.02, 0.05, 0.10):
            af, aq, _pa = markovT(*DES, p, e=e)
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
    # (2) renewal Pa vs Markov sampling-basis
    # fraction, L = 1 reduction to CSP-1, and
    # Markov AOQ at the scipy AOQL optimum
    for cl, f, p in ((46, 0.5, 0.005),
                     (46, 0.5, 0.02),
                     (118, 0.1, 0.01),
                     (73, 0.25, 0.05)):
        assert abs(pa_closed(cl, f, p)
                   - markovT(cl, f, p)[2]) < 1e-10
    for cl, f, p in ((110, 0.1, 0.02),
                     (46, 0.5, 0.005)):
        assert abs(aoqT_closed(cl, f, p, lv=1)
                   - aoq1_closed(cl, f, p)) < 1e-12
        assert abs(markovT(cl, f, p, lv=1)[0]
                   - markov1(cl, f, p)[0]) < 1e-10
    pstar, val = aoqlT(*DES)
    assert abs(aoqT(*DES, pstar) - val) < 1e-9
    checks += 3
    # (3) CSP-T vs CSP-1 at equal (i, f), and
    # level monotonicity from the sweep
    for p in (0.005, 0.02, 0.05):
        assert afiT(110, 0.1, p) \
            < markov1(110, 0.1, p)[0]
        assert aoqT(110, 0.1, p) \
            > markov1(110, 0.1, p)[1]
    assert aoqlT(110, 0.1)[1] > aoql1(110, 0.1)[1]
    sweep_vals = [sweep[lv][0] for lv in range(1, 7)]
    assert all(x < y for x, y in
               zip(sweep_vals, sweep_vals[1:]))
    checks += 3
    # (4) unimodality, limits: AFI -> f/4 as
    # p -> 0 (level 3 dominates), AFI -> 1 and
    # AOQ -> 0 at bad p
    # grid on the AOQL bracket [0, 0.25]; beyond
    # it AOQ is at the 1e-14 numerical floor
    ps_grid = np.linspace(0.0001, 0.25, 5000)
    vals = np.array([aoqT_closed(*DES, p)
                     for p in ps_grid])
    d = np.diff(vals)
    assert np.sum((d[:-1] > 0) & (d[1:] < 0)) == 1
    checks += 1
    assert abs(afiT(*DES, 1e-9) - 0.125) < 1e-6
    assert afiT(*DES, 0.5) > 0.999999
    assert aoqT(*DES, 0.5) < 1e-9
    checks += 3
    assert all(aoqT(*DES, p) <= p for p in
               (0.005, 0.02, 0.05, 0.1))
    checks += 1
    # (5) start-up convergence to steady state
    af_long, aq_long, _ = startup(DES[0], DES[1],
                                  0.005, 50000)
    assert abs(af_long - afiT(*DES, 0.005)) < 0.01
    assert abs(aq_long - aoqT(*DES, 0.005)) < 0.0002
    checks += 2
    # (6) imperfect-inspection floor at p = 0.9
    _af, aq_bad, _pa = markovT(*DES, 0.9, e=0.05)
    assert abs(aq_bad - 0.9 * 0.05) < 0.001, aq_bad
    checks += 1

    # (1) Monte Carlo unit stream, batch SE.
    # Modes: 0 screening (count consecutive
    # good), 1/2 sampling levels 1/2 (count
    # inspected good since entry), 3 level 3.
    # Burn-in 10000 units.
    rng = np.random.default_rng(921)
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
                if count == 46:
                    mode = 1
                    count = 0
        else:                     # sampling level
            if draw[t] < frac[mode - 1]:
                insp[t] = 1.0
                if defect[t]:
                    mode = 0
                    count = 0
                elif mode < 3:
                    count += 1
                    if count == 46:
                        mode += 1
                        count = 0
            elif defect[t]:
                esc[t] = 1.0
    insp, esc = insp[burn:], esc[burn:]
    per = len(insp) // batches
    mc = {}
    for name, series, exact in (
            ("afi", insp, afiT(*DES, p_mc)),
            ("aoq", esc, aoqT(*DES, p_mc))):
        est = float(series.mean())
        bmeans = series[:batches * per] \
            .reshape(batches, per).mean(axis=1)
        se = float(bmeans.std(ddof=1) / math.sqrt(batches))
        assert abs(est - exact) < 4 * se, (est, exact, se)
        checks += 1
        mc[name] = (est, se)

    print(f"PASS {checks}/{checks}")
    print(f"printed={len(printed)}")
    print(f"C design CSP-T f=0.5 i=k={per_f[0.5][0]} "
          f"AOQL={per_f[0.5][1]:.5f} "
          f"AFI(p1)={afiT(*DES, P1):.4f} "
          f"AFI(0.02)={afiT(*DES, 0.02):.4f} "
          f"AFI(0.05)={afiT(*DES, 0.05):.4f} "
          f"AOQ(p1)={aoqT(*DES, P1):.5f} "
          f"AOQ(0.02)={aoqT(*DES, 0.02):.5f}; "
          f"CSP-1 i=110 AOQL={chosen[(1, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(1, 0.1)][6]:.4f} "
          f"AFI(0.02)={chosen[(1, 0.1)][7]:.4f}; "
          f"CSP-2 i=k=146 AOQL={chosen[(2, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(2, 0.1)][6]:.4f}; "
          f"CSP-3 i=k=143 AOQL={chosen[(3, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(3, 0.1)][6]:.4f}; "
          f"CSP-T f=0.1 i=k=118 "
          f"AOQL={chosen[(9, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(9, 0.1)][6]:.4f} "
          f"AFI(0.02)={chosen[(9, 0.1)][7]:.4f} "
          f"AFI(0.05)={chosen[(9, 0.1)][8]:.4f}")
    print("C per-f i: " + "; ".join(
        f"f={f:.4g}/i={v[0]}/feas={v[2]}"
        f"/AFI(p1)={afiT(v[0], f, P1):.4f}"
        for f, v in per_f.items()))
    print(f"A same-numbers CSP-T i=110 f=0.1 "
          f"AOQL={ladder[(110, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(110, 0.1)][2]:.4f} "
          f"AFI(0.02)={ladder[(110, 0.1)][4]:.4f}; "
          f"i=40 f=0.5 AOQL={ladder[(40, 0.5)][8]:.5f}; "
          f"i=75 f=0.1 AOQL={ladder[(75, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(75, 0.1)][2]:.4f}; "
          f"i=150 f=0.1 AOQL={ladder[(150, 0.1)][8]:.5f} "
          f"AFI(0.02)={ladder[(150, 0.1)][4]:.4f}")
    print(f"B p1 AFI/AOQ design={curves[0.005][1]:.4f}/"
          f"{curves[0.005][2]:.5f} "
          f"CSP1={curves[0.005][3]:.4f}/{curves[0.005][4]:.5f} "
          f"CSP2={curves[0.005][5]:.4f}/{curves[0.005][6]:.5f} "
          f"CSP3={curves[0.005][7]:.4f}/{curves[0.005][8]:.5f} "
          f"same={curves[0.005][9]:.4f}/{curves[0.005][10]:.5f}; "
          f"p=0.02 AFI design={curves[0.02][1]:.4f} "
          f"CSP1={curves[0.02][3]:.4f} "
          f"CSP2={curves[0.02][5]:.4f} "
          f"CSP3={curves[0.02][7]:.4f} "
          f"same={curves[0.02][9]:.4f} "
          f"AOQ design={curves[0.02][2]:.5f} "
          f"CSP1={curves[0.02][4]:.5f} "
          f"CSP2={curves[0.02][6]:.5f} "
          f"CSP3={curves[0.02][8]:.5f} "
          f"same={curves[0.02][10]:.5f}; "
          f"p=0.05 AFI design={curves[0.05][1]:.4f} "
          f"AOQ={curves[0.05][2]:.5f} "
          f"CSP3 AFI={curves[0.05][7]:.4f} "
          f"AOQ={curves[0.05][8]:.5f}")
    print("D cap designs: " + "; ".join(
        f"{c}/f={v[0]:.4g}/i={v[1]}"
        for c, v in sens_cap.items()))
    print("D burden designs: " + "; ".join(
        f"{b}/f={v[0]:.4g}/i={v[1]}"
        for b, v in sens_burden.items()))
    print("D ratio designs: " + "; ".join(
        f"r={r}/i={v[0]}/k={v[1]}"
        f"/AFI(p1)={afiT(v[0], 0.1, P1, v[1]):.4f}"
        for r, v in ratios.items()))
    print("D level designs: " + "; ".join(
        f"L={lv}/i={v[0]}"
        f"/AFI(p1)={afiT(v[0], 0.1, P1, lv=lv):.4f}"
        for lv, v in levels_design.items()))
    print("E level AOQL/AFI(p1): " + "; ".join(
        f"L={lv}/{v[0]:.5f}"
        f"/{afiT(110, 0.1, P1, lv=lv):.4f}"
        for lv, v in sweep.items()))
    print(f"F p=0.005 T100={dyn[0.005][0]:.1f} "
          f"T1={dyn[0.005][1]:.1f} "
          f"T2={dyn[0.005][2]:.1f} "
          f"T3={dyn[0.005][3]:.1f} "
          f"cycle={dyn[0.005][4]:.1f} "
          f"esc/cycle={dyn[0.005][4] * dyn[0.005][6]:.2f}; "
          f"p=0.02 T100={dyn[0.02][0]:.1f} "
          f"T1={dyn[0.02][1]:.1f} "
          f"T2={dyn[0.02][2]:.1f} "
          f"T3={dyn[0.02][3]:.1f} "
          f"cycle={dyn[0.02][4]:.1f} "
          f"esc/cycle={dyn[0.02][4] * dyn[0.02][6]:.2f}; "
          f"p=0.05 T100={dyn[0.05][0]:.1f} "
          f"cycle={dyn[0.05][4]:.1f} "
          f"esc/cycle={dyn[0.05][4] * dyn[0.05][6]:.2f}")
    print(f"G het pb=0.05 w=0.1 mu={het[(0.05, 0.1)][0]:.4f} "
          f"E[AOQ]={het[(0.05, 0.1)][2]:.5f} vs homogeneous "
          f"{aoqT(*DES, het[(0.05, 0.1)][0]):.5f} vs CSP3 "
          f"{het[(0.05, 0.1)][4]:.5f}; "
          f"E[AFI]={het[(0.05, 0.1)][1]:.4f} vs "
          f"{afiT(*DES, het[(0.05, 0.1)][0]):.4f} vs CSP3 "
          f"{het[(0.05, 0.1)][3]:.4f}; "
          f"pb=0.10 w=0.2 E[AOQ]={het[(0.10, 0.2)][2]:.5f} "
          f"vs {aoqT(*DES, het[(0.10, 0.2)][0]):.5f} vs CSP3 "
          f"{het[(0.10, 0.2)][4]:.5f} "
          f"E[AFI]={het[(0.10, 0.2)][1]:.4f} vs "
          f"{afiT(*DES, het[(0.10, 0.2)][0]):.4f} vs CSP3 "
          f"{het[(0.10, 0.2)][3]:.4f}; "
          f"reach p=0.005 L2={reach[0.005][0]:.4f} "
          f"L3={reach[0.005][1]:.4f} "
          f"eff-f={reach[0.005][2]:.4f} "
          f"p=0.02 L2={reach[0.02][0]:.4f} "
          f"L3={reach[0.02][1]:.4f} "
          f"eff-f={reach[0.02][2]:.4f} "
          f"p=0.05 L3={reach[0.05][1]:.4f} "
          f"eff-f={reach[0.05][2]:.4f}")
    print(f"H imp p=0.02 e=0.02 AOQ={imp[(0.02, 0.02)][1]:.5f} "
          f"e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.02, 0.0)][1]:.5f}; "
          f"e=0.10 AOQ={imp[(0.02, 0.10)][1]:.5f}; "
          f"p1 e=0.05 AOQ={imp[(0.005, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.005, 0.0)][1]:.5f}; "
          f"startup p=0.005 M=200 AFI={start[(0.005, 200)][0]:.4f} "
          f"M=500 {start[(0.005, 500)][0]:.4f} "
          f"M=5000 {start[(0.005, 5000)][0]:.4f} "
          f"vs steady {afiT(*DES, 0.005):.4f}; "
          f"p=0.02 M=500 {start[(0.02, 500)][0]:.4f} "
          f"vs steady {afiT(*DES, 0.02):.4f}")
    print(f"MC AFI est={mc['afi'][0]:.4f} "
          f"exact={afiT(*DES, p_mc):.4f} "
          f"(SE {mc['afi'][1]:.4f}); "
          f"AOQ est={mc['aoq'][0]:.5f} "
          f"exact={aoqT(*DES, p_mc):.5f} "
          f"(SE {mc['aoq'][1]:.5f})")


if __name__ == "__main__":
    main()
