#!/usr/bin/env python3
"""Independent witness for chain929.m
(continuous sampling plan CSP-V of
Aasheim (1972), MIL-STD-1235C sampling
plan 105: clearance number i, sampling
fraction f never reduced, reduced
clearance number x < i earned when at
least k sampled units in a row are
conforming immediately before a
defective found in sampling, forfeited
by a defective during the reduced
clearance; AFI/AOQ, design under an
AOQL cap and an inspection-burden cap,
comparison with the CSP-1 design of
step 909 and the MLP designs of step
925, reduced-clearance and earning
sensitivity, cycle dynamics, regime
heterogeneity, imperfect inspection,
start-up).

CSP-V spends demonstrated good quality
on a smaller clearance number where
CSP-T (step 921) and MLP (step 925)
spend it on a smaller sampling
fraction; f is never reduced, so AFI
tends to f as p -> 0.  The exact
standard tables of x against i and AQL
were not in hand: k = i and
x = ceil(i/3) are the explicit
operational formulation of this step,
both ratios swept in part (D), and no
standard table value is claimed.  The
.m script is run through Taraz
(mr.run_source); every printed number
is consumed exactly once.  AFI and AOQ
are NOT recomputed from the script's
renewal Pa formula: they come from the
stationary distribution of the
(i + x + k + 1)-state Markov chain
(full-clearance counts,
reduced-clearance counts, sampled
conforming streak capped at k, the
capped state being privilege earned),
solved as a sparse linear system.
CSP-1 and MLP comparison rows use the
chains of steps 909 and 925.  The
imperfect-inspection rows use the same
chain with detected-defective
probability p(1-e).  AOQL values come
from scipy bounded optimisation of the
closed-form AOQ (script: golden
section on [0, 0.25]), with the Markov
AOQ checked against the optimum at
pstar, and every design search is
repeated, including the check that
i - 1 fails the AOQL cap.  Cycle phase
times in (F) come from an expected-
visit linear system over the full state
chain with re-entry to sampling
absorbing, earning and reduced-success
probabilities from absorption linear
systems, and occupancy in (G) from the
stationary phase masses, not the
script's renewal formulas.  Start-up
rows come from a vectorised numpy state
recursion (script: scalar loops).

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo
of the unit stream (designed plan,
p = 0.01, 1M units, batch-means SE)
against exact AFI and AOQ, both within
4 SE; (2) the published Pa closed form
agrees with the Markov sampling mass
at design points, and x = i reduces the
plan exactly to CSP-1, in closed form
and in the chain (the derivation itself
is what is checked); (3) at equal
(i, f) CSP-V has strictly lower AFI and
strictly higher AOQ/AOQL than CSP-1
(the price of the reduced clearance),
each step of reduction in the sweep
strictly lowers AFI and raises the
AOQL, and escapes per cycle are
(1-f)/f = 9 identically; (4) AOQ
unimodality on a grid, limits AFI -> f
as p -> 0 (f never reduced, against
MLP's f/4) and AFI -> 1, AOQ -> 0 at
bad p; (5) start-up AFI converges to
the steady AFI by M = 50000; (6)
imperfect inspection: AOQ at p = 0.9
approaches p*e, so no AOQL cap survives
a missed-defective floor.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative
(the script prints %.10g).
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
DES = (112, 0.1, 112, 38)      # designed CSP-V i f k x

_cache = {}


def _stationary(rows, cols, vals, n):
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a = (trans.T - sparse.eye(n)).tolil()
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    return spsolve(a.tocsc(), rhs)


def markovV(cl, f, p, kk=None, x=None, e=0.0):
    """(AFI, AOQ, masses) for CSP-V from the
    stationary distribution.  States
    0..cl-1 full clearance, cl..cl+x-1
    reduced clearance, then sampled
    conforming streak 0..kk (kk = earned).
    A defective in sampling returns to full
    clearance from streak < kk and to
    reduced clearance from the earned
    state; a defective in reduced clearance
    forfeits to full clearance.
    masses = (full, reduced, sampling)."""
    if kk is None:
        kk = cl
    if x is None:
        x = math.ceil(cl / 3)
    key = (11, cl, f, p, kk, x, e)
    if key in _cache:
        return _cache[key]
    pd = p * (1 - e)
    qa = 1 - pd
    n = cl + x + kk + 1
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    samp0 = cl + x
    for s in range(cl):                 # full clearance
        add(s, 0, pd)
        add(s, s + 1 if s < cl - 1 else samp0, qa)
    for c in range(x):                  # reduced clearance
        s = cl + c
        add(s, 0, pd)
        add(s, s + 1 if c < x - 1 else samp0, qa)
    for c in range(kk + 1):             # sampling streak
        s = samp0 + c
        add(s, s, 1 - f)                # uninspected
        add(s, cl if c == kk else 0, f * pd)
        add(s, samp0 + min(c + 1, kk), f * qa)
    pi = _stationary(rows, cols, vals, n)
    masses = (float(pi[:cl].sum()),
              float(pi[cl:cl + x].sum()),
              float(pi[samp0:].sum()))
    afi = masses[0] + masses[1] + f * masses[2]
    aoq = (masses[0] + masses[1]) * p * e \
        + masses[2] * p * ((1 - f) + f * e)
    _cache[key] = (afi, aoq, masses)
    return _cache[key]


def markovM(cl, f, p):
    """MLP (AFI, AOQ), step 925 chain with
    k = cl, L = 3, one-level demotion."""
    key = (10, cl, f, p)
    if key in _cache:
        return _cache[key]
    n = 3 * cl + 1
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for s in range(cl):
        add(s, 0, p)
        add(s, s + 1, 1 - p)
    for j, fj in ((1, f), (2, f / 2)):
        base = cl + (j - 1) * cl
        demote = 0 if j == 1 else cl
        for c in range(cl):
            s = base + c
            add(s, demote, fj * p)
            add(s, s, 1 - fj)
            add(s, s + 1 if c < cl - 1 else base + cl,
                fj * (1 - p))
    add(n - 1, 2 * cl, f / 4 * p)
    add(n - 1, n - 1, 1 - f / 4 * p)
    pi = _stationary(rows, cols, vals, n)
    masses = [float(pi[:cl].sum()),
              float(pi[cl:2 * cl].sum()),
              float(pi[2 * cl:3 * cl].sum()),
              float(pi[-1])]
    afi = masses[0] + f * masses[1] \
        + f / 2 * masses[2] + f / 4 * masses[3]
    _cache[key] = (afi, p * (1 - afi))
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


def afiV(cl, f, p, kk=None, x=None):
    return markovV(cl, f, p, kk, x)[0]


def aoqV(cl, f, p, kk=None, x=None):
    return markovV(cl, f, p, kk, x)[1]


def paV_closed(cl, f, p, kk=None, x=None):
    if kk is None:
        kk = cl
    if x is None:
        x = math.ceil(cl / 3)
    q = 1 - p
    return q ** cl / (q ** cl + f * (1 - q ** cl
                      + q ** kk * (q ** cl - q ** x)))


def aoqV_closed(cl, f, p, kk=None, x=None):
    return p * (1 - f) * paV_closed(cl, f, p, kk, x)


def aoqM_closed(cl, f, p):
    q = 1 - p
    a = b = q ** cl
    tt = [(1 - a) / (p * a), 1 / (p * f),
          b / ((1 - b) * p * f / 2),
          b ** 2 / (1 - b) ** 2 / (p * f / 4)]
    afi = (tt[0] + tt[1] * f + tt[2] * f / 2
           + tt[3] * f / 4) / sum(tt)
    return p * (1 - afi)


def aoq1_closed(cl, f, p):
    q = 1 - p
    return p * (1 - f) * q ** cl / (f + (1 - f) * q ** cl)


def _aoql(fun):
    r = minimize_scalar(lambda p: -fun(p),
                        bounds=(1e-9, 0.25),
                        method="bounded",
                        options={"xatol": 1e-13})
    return float(r.x), float(-r.fun)


def aoqlV(cl, f, kk=None, x=None):
    return _aoql(lambda p: aoqV_closed(cl, f, p, kk, x))


def aoqlM(cl, f):
    return _aoql(lambda p: aoqM_closed(cl, f, p))


def aoql1(cl, f):
    return _aoql(lambda p: aoq1_closed(cl, f, p))


def design_f(f, cap):
    lo, hi = 1, 900
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlV(mid, f)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoqlV(lo, f)
    return lo, math.ceil(lo / 3), pstar, val


def design_best(cap, afimax):
    best = None
    for f in FSTD:
        cl, x, _pstar, val = design_f(f, cap)
        if afiV(cl, f, P1) <= afimax and \
                (best is None or cl < best[1]):
            best = (f, cl, x, val, afiV(cl, f, P1))
    return best


def design_xratio(ratio, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlV(mid, 0.1, x=max(1, int(ratio * mid + 0.5))
                 )[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    x = max(1, int(ratio * lo + 0.5))
    return lo, x, aoqlV(lo, 0.1, x=x)[1]


def design_kratio(ratio, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoqlV(mid, 0.1,
                 kk=max(1, int(ratio * mid + 0.5)))[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    kk = max(1, int(ratio * lo + 0.5))
    return lo, kk, aoqlV(lo, 0.1, kk=kk)[1]


def cycle_visits(p):
    """Expected visits to every state of the
    designed plan over one cycle: start at
    sampling entry (streak 0), re-entry to
    sampling from either clearance absorbing.
    Screening resets and forfeits stay inside
    the cycle."""
    cl, f, kk, x = DES
    q = 1 - p
    n = cl + x + kk + 1
    samp0 = cl + x
    trans = np.zeros((n, n))
    for s in range(cl):
        trans[s, 0] += p
        if s < cl - 1:
            trans[s, s + 1] += q
        # cl-th good: absorbed (re-entry)
    for c in range(x):
        s = cl + c
        trans[s, 0] += p
        if c < x - 1:
            trans[s, s + 1] += q
    for c in range(kk + 1):
        s = samp0 + c
        trans[s, s] += 1 - f
        trans[s, cl if c == kk else 0] += f * p
        trans[s, samp0 + min(c + 1, kk)] += f * q
    return np.linalg.solve(np.eye(n) - trans.T,
                           np.eye(n)[samp0])


def earn_probs(p):
    """(P(earn), P(reduced success)) from
    absorption linear systems: earning is
    the sampled streak reaching k before a
    defective; reduced success is x
    consecutive good before a defective."""
    cl, f, kk, x = DES
    q = 1 - p
    a = np.eye(kk)
    rhs = np.zeros(kk)
    for c in range(kk):
        a[c, c] -= 1 - f
        if c < kk - 1:
            a[c, c + 1] -= f * q
        else:
            rhs[c] += f * q
    earn = float(np.linalg.solve(a, rhs)[0])
    a = np.eye(x)
    rhs = np.zeros(x)
    for c in range(x):
        if c < x - 1:
            a[c, c + 1] -= q
        else:
            rhs[c] += q
    red = float(np.linalg.solve(a, rhs)[0])
    return earn, red


def startup(p, m_units):
    cl, f, kk, x = DES
    n = cl + x + kk + 1
    samp0 = cl + x
    pi = np.zeros(n)
    pi[0] = 1.0
    insp = esc = 0.0
    for _ in range(m_units):
        full = pi[:cl].sum()
        red = pi[cl:cl + x].sum()
        samp = pi[samp0:].sum()
        insp += full + red + f * samp
        esc += p * (1 - f) * samp
        new = np.zeros(n)
        new[0] = p * full + p * red \
            + f * p * pi[samp0:-1].sum()
        new[1:cl] = (1 - p) * pi[:cl - 1]
        new[cl] = f * p * pi[-1]
        new[cl + 1:cl + x] = (1 - p) * pi[cl:cl + x - 1]
        new[samp0] = (1 - p) * pi[cl - 1] \
            + (1 - p) * pi[cl + x - 1] \
            + (1 - f) * pi[samp0]
        new[samp0 + 1:-1] = (
            (1 - f) * pi[samp0 + 1:-1]
            + f * (1 - p) * pi[samp0:-2])
        new[-1] = (1 - f * p) * pi[-1] \
            + f * (1 - p) * pi[-2]
        pi = new
    return insp / m_units, esc / m_units, \
        float(pi[samp0:].sum())


def main():
    with open(os.path.join(HERE, "chain929.m")) as fh:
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
    take_row([P1, AFIMAX, CAP, 11, 0.02, 0.05],
             exact_cols=(3,))

    # (A) ladder
    ladder = {}
    for cl in (46, 59, 75, 110, 150):
        for f in (0.5, 0.25, 0.1, 0.05):
            pstar, val = aoqlV(cl, f)
            row = [cl, f, afiV(cl, f, P1),
                   aoqV(cl, f, P1),
                   afiV(cl, f, 0.02),
                   aoqV(cl, f, 0.02),
                   afiV(cl, f, 0.05), pstar, val]
            ladder[(cl, f)] = row
            take_row(row, exact_cols=(0,))
    # headline cells: the CSP-1 numbers break
    # the AOQL cap under CSP-V, and at f = 0.5
    # the burden cap is unreachable in the
    # whole ladder (AFI floor is f itself)
    assert ladder[(110, 0.1)][8] > CAP
    assert ladder[(110, 0.1)][2] < 0.1617  # CSP-1 AFI
    assert all(ladder[(cl, 0.5)][2] > AFIMAX
               for cl in (46, 59, 75, 110, 150))

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        row = [p, afiV(*DES[:2], p, DES[2], DES[3]),
               aoqV(*DES[:2], p, DES[2], DES[3]),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               afiV(110, 0.1, p, 110, 37),
               aoqV(110, 0.1, p, 110, 37),
               markovM(59, 0.5, p)[0],
               markovM(59, 0.5, p)[1],
               markovM(126, 0.1, p)[0],
               markovM(126, 0.1, p)[1]]
        curves[p] = row
        take_row(row)

    # (C) design
    per_f = {}
    for f in FSTD:
        cl, x, _pstar, val = design_f(f, CAP)
        feas = 1 if afiV(cl, f, P1) <= AFIMAX else 0
        per_f[f] = (cl, x, val, feas)
        take_row([f, cl, x, val, afiV(cl, f, P1),
                  afiV(cl, f, 0.02), feas],
                 exact_cols=(1, 2, 6))
        # i - 1 must fail the cap (minimality)
        assert aoqlV(cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    chosen = {}
    for kind, f, cl, kk, x in ((11, 0.1, 112, 112, 38),
                               (1, 0.1, 110, 0, 0),
                               (10, 0.5, 59, 59, 0),
                               (10, 0.1, 126, 126, 0),
                               (11, 0.5, 30, 30, 10)):
        if kind == 11:
            pstar, val = aoqlV(cl, f, kk, x)
            af = lambda p: afiV(cl, f, p, kk, x)  # noqa: E731
            aq = lambda p: aoqV(cl, f, p, kk, x)  # noqa: E731
        elif kind == 10:
            pstar, val = aoqlM(cl, f)
            af = lambda p: markovM(cl, f, p)[0]   # noqa: E731
            aq = lambda p: markovM(cl, f, p)[1]   # noqa: E731
        else:
            pstar, val = aoql1(cl, f)
            af = lambda p: markov1(cl, f, p)[0]   # noqa: E731
            aq = lambda p: markov1(cl, f, p)[1]   # noqa: E731
        row = [kind, f, cl, kk, x, val, pstar,
               af(P1), af(0.02), af(0.05),
               aq(P1), aq(0.02)]
        chosen[(kind, f)] = row
        take_row(row, exact_cols=(0, 2, 3, 4))
    assert per_f[0.1][0] == 112 and per_f[0.5][0] == 30
    assert [per_f[f][3] for f in FSTD] == \
        [0, 0, 0, 0, 1, 1, 1]
    assert design_best(CAP, AFIMAX)[:3] == (0.1, 112, 38)

    # (D) sensitivity
    sens_cap = {}
    for cap in (0.005, 0.0075, 0.01, 0.015, 0.02):
        f, cl, x, val, af = design_best(cap, AFIMAX)
        sens_cap[cap] = (f, cl, x)
        take_row([cap, f, cl, x, val,
                  afiV(cl, f, 0.02)],
                 exact_cols=(2, 3))
    sens_burden = {}
    for bmax in (0.05, 0.10, 0.15, 0.20, 0.35):
        f, cl, x, val, af = design_best(CAP, bmax)
        sens_burden[bmax] = (f, cl, x)
        take_row([bmax, f, cl, x, af],
                 exact_cols=(2, 3))
    xratios = {}
    for ratio in (1, 0.75, 0.5, 1 / 3, 0.25, 0.1):
        cl, x, val = design_xratio(ratio, CAP)
        xratios[ratio] = (cl, x, val)
        take_row([ratio, cl, x, val,
                  afiV(cl, 0.1, P1, cl, x),
                  afiV(cl, 0.1, 0.02, cl, x)],
                 exact_cols=(1, 2))
        x_prev = max(1, int(ratio * (cl - 1) + 0.5))
        assert aoqlV(cl - 1, 0.1, x=x_prev)[1] > CAP
    checks += 6
    kratios = {}
    for ratio in (0.25, 0.5, 0.75, 1, 1.5, 2):
        cl, kk, val = design_kratio(ratio, CAP)
        kratios[ratio] = (cl, kk, val)
        take_row([ratio, cl, kk, val,
                  afiV(cl, 0.1, P1, kk),
                  afiV(cl, 0.1, 0.02, kk)],
                 exact_cols=(1, 2))
        kk_prev = max(1, int(ratio * (cl - 1) + 0.5))
        assert aoqlV(cl - 1, 0.1, kk=kk_prev)[1] > CAP
    checks += 6

    # (E) reduced-clearance sweep at
    # i = k = 110, f = 0.1
    sweep = {}
    for x in (110, 82, 55, 37, 28, 11):
        pstar, val = aoqlV(110, 0.1, 110, x)
        sweep[x] = (val, pstar)
        take_row([x, val, pstar,
                  afiV(110, 0.1, P1, 110, x),
                  afiV(110, 0.1, 0.02, 110, x),
                  aoqV(110, 0.1, 0.02, 110, x)],
                 exact_cols=(0,))

    # (F) cycle dynamics: phase times from
    # the expected-visit linear system,
    # earning probabilities from absorption
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        cl, f, kk, x = DES
        visits = cycle_visits(p)
        full = float(visits[:cl].sum())
        red = float(visits[cl:cl + x].sum())
        v = float(visits[cl + x:].sum())
        cyc = v + red + full
        af = afiV(cl, f, p, kk, x)
        aq = aoqV(cl, f, p, kk, x)
        earn, redsucc = earn_probs(p)
        dyn[p] = (v, red, full, cyc, af, aq,
                  earn, redsucc)
        take_row([p, v, red, full, cyc, af, aq,
                  cyc * aq, cyc * af, earn, redsucc,
                  earn * redsucc])
        # escapes per cycle are (1-f)/f = 9
        assert abs(cyc * aq - 9.0) < 1e-9
    checks += 4

    # (G) regime heterogeneity, occupancy
    # from stationary phase masses
    het = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            pg = 0.002
            mu = (1 - w) * pg + w * pb
            eafi = (1 - w) * afiV(112, 0.1, pg, 112, 38) \
                + w * afiV(112, 0.1, pb, 112, 38)
            eaoq = (1 - w) * aoqV(112, 0.1, pg, 112, 38) \
                + w * aoqV(112, 0.1, pb, 112, 38)
            eafiM = (1 - w) * markovM(59, 0.5, pg)[0] \
                + w * markovM(59, 0.5, pb)[0]
            eaoqM = (1 - w) * markovM(59, 0.5, pg)[1] \
                + w * markovM(59, 0.5, pb)[1]
            het[(pb, w)] = (mu, eafi, eaoq, eafiM, eaoqM)
            take_row([pb, w, mu, eafi, eaoq,
                      afiV(112, 0.1, mu, 112, 38),
                      aoqV(112, 0.1, mu, 112, 38),
                      afiV(112, 0.1, pb, 112, 38),
                      eafiM, eaoqM])
    occ = {}
    for p in (0.005, 0.02, 0.05, 0.10, 0.20):
        _af, _aq, masses = markovV(112, 0.1, p, 112, 38)
        earn, redsucc = earn_probs(p)
        occ[p] = (masses, earn, redsucc)
        take_row([p, masses[2], masses[0] + masses[1],
                  afiV(112, 0.1, p, 112, 38),
                  earn, redsucc, earn * redsucc, 0.1])

    # (H) imperfect inspection via the chain
    imp = {}
    for p in (0.005, 0.02):
        for e in (0.0, 0.02, 0.05, 0.10):
            af, aq, _m = markovV(112, 0.1, p, 112, 38, e=e)
            imp[(p, e)] = (af, aq)
            take_row([p, e, af, aq])
    # start-up
    start = {}
    for p in (0.005, 0.02):
        for m_units in (200, 500, 2000, 5000):
            af, aq, ps = startup(p, m_units)
            start[(p, m_units)] = (af, aq, ps)
            take_row([p, m_units, af, aq, ps],
                     exact_cols=(1,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (2) published Pa closed form vs Markov
    # sampling mass, x = i reduction to CSP-1,
    # and Markov AOQ at the scipy AOQL optimum
    for cl, f, p in ((112, 0.1, 0.005),
                     (112, 0.1, 0.02),
                     (30, 0.5, 0.01),
                     (63, 0.25, 0.05)):
        assert abs(paV_closed(cl, f, p)
                   - markovV(cl, f, p)[2][2]) < 1e-10
    for cl, f, p in ((110, 0.1, 0.02),
                     (112, 0.1, 0.005)):
        assert abs(aoqV_closed(cl, f, p, x=cl)
                   - aoq1_closed(cl, f, p)) < 1e-12
        assert abs(afiV(cl, f, p, x=cl)
                   - markov1(cl, f, p)[0]) < 1e-10
    pstar, val = aoqlV(112, 0.1, 112, 38)
    assert abs(aoqV(112, 0.1, pstar, 112, 38) - val) < 1e-9
    checks += 3
    # (3) CSP-V vs CSP-1 at equal (i, f): the
    # reduced clearance lowers AFI and raises
    # AOQ/AOQL; sweep monotonicity
    for p in (0.005, 0.02, 0.05):
        assert afiV(110, 0.1, p, 110, 37) \
            < markov1(110, 0.1, p)[0]
        assert aoqV(110, 0.1, p, 110, 37) \
            > markov1(110, 0.1, p)[1]
    assert aoqlV(110, 0.1, 110, 37)[1] > aoql1(110, 0.1)[1]
    sweep_vals = [sweep[x][0]
                  for x in (110, 82, 55, 37, 28, 11)]
    assert all(a < b for a, b in
               zip(sweep_vals, sweep_vals[1:]))
    checks += 3
    # (4) unimodality, limits: AFI -> f as
    # p -> 0 (f never reduced), AFI -> 1 and
    # AOQ -> 0 at bad p
    ps_grid = np.linspace(0.0001, 0.25, 5000)
    vals = np.array([aoqV_closed(112, 0.1, p, 112, 38)
                     for p in ps_grid])
    d = np.diff(vals)
    assert np.sum((d[:-1] > 0) & (d[1:] < 0)) == 1
    checks += 1
    assert abs(1 - 0.9 * paV_closed(112, 0.1, 1e-9,
                                    112, 38) - 0.1) < 1e-6
    assert afiV(112, 0.1, 0.5, 112, 38) > 0.999999
    assert aoqV(112, 0.1, 0.5, 112, 38) < 1e-9
    checks += 3
    assert all(aoqV(112, 0.1, p, 112, 38) <= p
               for p in (0.005, 0.02, 0.05, 0.1))
    checks += 1
    # (5) start-up convergence to steady state
    af_long, aq_long, _ = startup(0.005, 50000)
    assert abs(af_long - afiV(112, 0.1, 0.005,
                              112, 38)) < 0.01
    assert abs(aq_long - aoqV(112, 0.1, 0.005,
                              112, 38)) < 0.0002
    checks += 2
    # (6) imperfect-inspection floor at p = 0.9
    _af, aq_bad, _m = markovV(112, 0.1, 0.9, 112, 38,
                              e=0.05)
    assert abs(aq_bad - 0.9 * 0.05) < 0.001, aq_bad
    checks += 1

    # (1) Monte Carlo unit stream, batch SE.
    # Modes: 0 full clearance (count
    # consecutive good), 1 reduced clearance,
    # 2 sampling (count sampled conforming
    # streak, capped at k = earned).  A
    # defective in sampling returns to
    # reduced clearance only from the earned
    # streak, else to full; a defective in
    # reduced clearance forfeits to full.
    # Burn-in 10000 units.
    rng = np.random.default_rng(929)
    total, burn, batches = 1_010_000, 10_000, 50
    p_mc = 0.01
    defect = rng.random(total) < p_mc
    draw = rng.random(total)
    insp = np.zeros(total)
    esc = np.zeros(total)
    mode = 0
    count = 0
    for t in range(total):
        if mode < 2:              # clearance
            insp[t] = 1.0
            if defect[t]:
                mode = 0
                count = 0
            else:
                count += 1
                if count == (112 if mode == 0 else 38):
                    mode = 2
                    count = 0
        else:                     # sampling
            if draw[t] < 0.1:
                insp[t] = 1.0
                if defect[t]:
                    mode = 1 if count >= 112 else 0
                    count = 0
                elif count < 112:
                    count += 1
            elif defect[t]:
                esc[t] = 1.0
    insp, esc = insp[burn:], esc[burn:]
    per = len(insp) // batches
    mc = {}
    for name, series, exact in (
            ("afi", insp, afiV(112, 0.1, p_mc, 112, 38)),
            ("aoq", esc, aoqV(112, 0.1, p_mc, 112, 38))):
        est = float(series.mean())
        bmeans = series[:batches * per] \
            .reshape(batches, per).mean(axis=1)
        se = float(bmeans.std(ddof=1) / math.sqrt(batches))
        assert abs(est - exact) < 4 * se, (est, exact, se)
        checks += 1
        mc[name] = (est, se)

    print(f"PASS {checks}/{checks}")
    print(f"printed={len(printed)}")
    print(f"C design CSP-V f=0.1 i=k=112 x=38 "
          f"AOQL={chosen[(11, 0.1)][5]:.5f} "
          f"pstar={chosen[(11, 0.1)][6]:.5f} "
          f"AFI(p1)={chosen[(11, 0.1)][7]:.4f} "
          f"AFI(0.02)={chosen[(11, 0.1)][8]:.4f} "
          f"AFI(0.05)={chosen[(11, 0.1)][9]:.4f} "
          f"AOQ(p1)={chosen[(11, 0.1)][10]:.5f} "
          f"AOQ(0.02)={chosen[(11, 0.1)][11]:.5f}; "
          f"CSP-1 i=110 AOQL={chosen[(1, 0.1)][5]:.5f} "
          f"AFI(p1)={chosen[(1, 0.1)][7]:.4f} "
          f"AFI(0.02)={chosen[(1, 0.1)][8]:.4f} "
          f"AFI(0.05)={chosen[(1, 0.1)][9]:.4f}; "
          f"MLP f=0.5 i=k=59 "
          f"AOQL={chosen[(10, 0.5)][5]:.5f} "
          f"AFI(p1)={chosen[(10, 0.5)][7]:.4f} "
          f"AFI(0.02)={chosen[(10, 0.5)][8]:.4f} "
          f"AFI(0.05)={chosen[(10, 0.5)][9]:.4f}; "
          f"MLP f=0.1 i=k=126 "
          f"AOQL={chosen[(10, 0.1)][5]:.5f} "
          f"AFI(p1)={chosen[(10, 0.1)][7]:.4f} "
          f"AFI(0.02)={chosen[(10, 0.1)][8]:.4f}; "
          f"CSP-V f=0.5 i=k=30 x=10 "
          f"AOQL={chosen[(11, 0.5)][5]:.5f} "
          f"AFI(p1)={chosen[(11, 0.5)][7]:.4f} "
          f"AFI(0.02)={chosen[(11, 0.5)][8]:.4f}")
    print("C per-f i/x/feas: " + "; ".join(
        f"f={f:.4g}/i={v[0]}/x={v[1]}/feas={v[3]}"
        f"/AFI(p1)={afiV(v[0], f, P1):.4f}"
        for f, v in per_f.items()))
    print(f"A CSP-1 numbers under CSP-V i=110 f=0.1 "
          f"AOQL={ladder[(110, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(110, 0.1)][2]:.4f} "
          f"AFI(0.02)={ladder[(110, 0.1)][4]:.4f}; "
          f"i=59 f=0.5 AOQL={ladder[(59, 0.5)][8]:.5f} "
          f"AFI(p1)={ladder[(59, 0.5)][2]:.4f}; "
          f"i=75 f=0.1 AOQL={ladder[(75, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(75, 0.1)][2]:.4f}; "
          f"i=150 f=0.1 AOQL={ladder[(150, 0.1)][8]:.5f} "
          f"AFI(0.02)={ladder[(150, 0.1)][4]:.4f}")
    print(f"B p1 AFI/AOQ design={curves[0.005][1]:.4f}/"
          f"{curves[0.005][2]:.5f} "
          f"CSP1={curves[0.005][3]:.4f}/{curves[0.005][4]:.5f} "
          f"CSPV110={curves[0.005][5]:.4f}/"
          f"{curves[0.005][6]:.5f} "
          f"MLP59={curves[0.005][7]:.4f}/{curves[0.005][8]:.5f} "
          f"MLP126={curves[0.005][9]:.4f}/"
          f"{curves[0.005][10]:.5f}; "
          f"p=0.02 AFI design={curves[0.02][1]:.4f} "
          f"CSP1={curves[0.02][3]:.4f} "
          f"CSPV110={curves[0.02][5]:.4f} "
          f"MLP59={curves[0.02][7]:.4f} "
          f"MLP126={curves[0.02][9]:.4f} "
          f"AOQ design={curves[0.02][2]:.5f} "
          f"CSP1={curves[0.02][4]:.5f} "
          f"CSPV110={curves[0.02][6]:.5f}; "
          f"p=0.05 AFI design={curves[0.05][1]:.4f} "
          f"AOQ={curves[0.05][2]:.5f} "
          f"CSP1 AFI={curves[0.05][3]:.4f} "
          f"MLP59 AFI={curves[0.05][7]:.4f} "
          f"AOQ={curves[0.05][8]:.5f}")
    print("D cap designs: " + "; ".join(
        f"{c}/f={v[0]:.4g}/i={v[1]}/x={v[2]}"
        f"/AFI(p1)={afiV(v[1], v[0], P1):.4f}"
        for c, v in sens_cap.items()))
    print("D burden designs: " + "; ".join(
        f"{b}/f={v[0]:.4g}/i={v[1]}/x={v[2]}"
        for b, v in sens_burden.items()))
    print("D x-ratio designs: " + "; ".join(
        f"r={r:.4g}/i={v[0]}/x={v[1]}"
        f"/AFI(p1)={afiV(v[0], 0.1, P1, v[0], v[1]):.4f}"
        for r, v in xratios.items()))
    print("D k-ratio designs: " + "; ".join(
        f"r={r}/i={v[0]}/k={v[1]}"
        f"/AFI(p1)={afiV(v[0], 0.1, P1, v[1]):.4f}"
        for r, v in kratios.items()))
    print("E x-sweep AOQL/AFI(p1): " + "; ".join(
        f"x={x}/{v[0]:.5f}"
        f"/{afiV(110, 0.1, P1, 110, x):.4f}"
        for x, v in sweep.items()))
    print(f"F p=0.005 v={dyn[0.005][0]:.1f} "
          f"red={dyn[0.005][1]:.1f} "
          f"full={dyn[0.005][2]:.1f} "
          f"cycle={dyn[0.005][3]:.1f} "
          f"esc/cycle={dyn[0.005][3] * dyn[0.005][5]:.2f} "
          f"insp/cycle={dyn[0.005][3] * dyn[0.005][4]:.1f} "
          f"earn={dyn[0.005][6]:.4f} "
          f"redsucc={dyn[0.005][7]:.4f}; "
          f"p=0.01 cycle={dyn[0.01][3]:.1f} "
          f"earn={dyn[0.01][6]:.4f}; "
          f"p=0.02 v={dyn[0.02][0]:.1f} "
          f"red={dyn[0.02][1]:.1f} "
          f"full={dyn[0.02][2]:.1f} "
          f"cycle={dyn[0.02][3]:.1f} "
          f"earn={dyn[0.02][6]:.4f} "
          f"redsucc={dyn[0.02][7]:.4f}; "
          f"p=0.05 full={dyn[0.05][2]:.1f} "
          f"cycle={dyn[0.05][3]:.1f} "
          f"earn={dyn[0.05][6]:.4f}")
    print(f"G het pb=0.05 w=0.1 mu={het[(0.05, 0.1)][0]:.4f} "
          f"E[AOQ]={het[(0.05, 0.1)][2]:.5f} vs homogeneous "
          f"{aoqV(112, 0.1, het[(0.05, 0.1)][0], 112, 38):.5f} "
          f"vs MLP {het[(0.05, 0.1)][4]:.5f}; "
          f"E[AFI]={het[(0.05, 0.1)][1]:.4f} vs "
          f"{afiV(112, 0.1, het[(0.05, 0.1)][0], 112, 38):.4f} "
          f"vs MLP {het[(0.05, 0.1)][3]:.4f}; "
          f"pb=0.10 w=0.2 E[AOQ]={het[(0.10, 0.2)][2]:.5f} "
          f"vs {aoqV(112, 0.1, het[(0.10, 0.2)][0], 112, 38):.5f} "
          f"vs MLP {het[(0.10, 0.2)][4]:.5f} "
          f"E[AFI]={het[(0.10, 0.2)][1]:.4f} vs "
          f"{afiV(112, 0.1, het[(0.10, 0.2)][0], 112, 38):.4f} "
          f"vs MLP {het[(0.10, 0.2)][3]:.4f}; "
          f"occ p=0.005 masses full/red/samp="
          f"{'/'.join(f'{m:.4f}' for m in occ[0.005][0])} "
          f"earn={occ[0.005][1]:.4f}; "
          f"p=0.02 masses="
          f"{'/'.join(f'{m:.4f}' for m in occ[0.02][0])} "
          f"earn={occ[0.02][1]:.4f}; "
          f"p=0.05 masses="
          f"{'/'.join(f'{m:.4f}' for m in occ[0.05][0])} "
          f"earn={occ[0.05][1]:.4f}")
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
          f"vs steady {afiV(112, 0.1, 0.005, 112, 38):.4f}; "
          f"p=0.02 M=500 {start[(0.02, 500)][0]:.4f} "
          f"M=5000 {start[(0.02, 5000)][0]:.4f} "
          f"vs steady {afiV(112, 0.1, 0.02, 112, 38):.4f}")
    print(f"MC AFI est={mc['afi'][0]:.4f} "
          f"exact={afiV(112, 0.1, p_mc, 112, 38):.4f} "
          f"(SE {mc['afi'][1]:.4f}); "
          f"AOQ est={mc['aoq'][0]:.5f} "
          f"exact={aoqV(112, 0.1, p_mc, 112, 38):.5f} "
          f"(SE {mc['aoq'][1]:.5f})")


if __name__ == "__main__":
    main()
