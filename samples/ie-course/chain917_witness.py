#!/usr/bin/env python3
"""Independent witness for chain917.m (Dodge
continuous sampling plan CSP-3: clearance
number i, defect window k after a first
tolerated defective, burst of m = 4 fully
inspected units after that defective,
sampling fraction f, AFI/AOQ, design under
an AOQL cap and an inspection-burden cap,
comparison with the CSP-1 design of step 909
and the CSP-2 design of step 913, window and
burst sensitivity, cycle dynamics, regime
heterogeneity and surge catch, imperfect
inspection, start-up).

CSP-3 is CSP-2 plus the burst (Dodge and
Torrey 1951): a first defective found under
sampling sends the next four units to full
inspection as a completed batch; any
defective among them returns the plan to
100% screening, and if all four are good
sampling continues under the CSP-2 window
rule.  The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once.  AFI and AOQ are NOT
recomputed from the script's Dodge-Torrey
Pa expression: they come from the stationary
distribution of the (i + 1 + 2m + k)-state
Markov chain (screening states 0..i-1
consecutive good, clean sampling, burst
states with and without a defective already
seen, and k alert states counting inspected
good sample units since the tolerated
defective), solved as a sparse linear
system.  CSP-2 comparison rows use the
(i + 1 + k)-state chain of step 913 and
CSP-1 rows the (i + 1)-state chain of step
909.  The imperfect-inspection rows use the
same chain with detected-defective
probability p(1-e).  AOQL values come from
scipy bounded optimisation of the closed-
form AOQ (script: golden section on
[0, 0.25]), with the Markov AOQ checked
against the optimum at pstar, and every
design search is repeated, including the
check that i - 1 fails the AOQL cap.  Phase
means in (F) come from hitting-time /
expected-visit linear systems, not the
script's episode formulas.  Start-up rows
come from a vectorised numpy state recursion
(script: scalar loops).

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo of
the unit stream (designed plan, p = 0.01,
1M units, batch-means SE) against exact AFI
and AOQ, both within 4 SE; (2) the
Dodge-Torrey Pa closed form agrees with the
Markov sampling-basis fraction at design
points, and at burst length m = 0 it is
exactly the CSP-2 Pa of step 913 (the
derivation itself is what is checked);
(3) at equal (i, k, f) CSP-3 has strictly
higher AFI and strictly lower AOQ/AOQL than
CSP-2, and a longer burst strictly raises
AFI and lowers AOQL; (4) AOQ unimodality on
a grid, limits AFI -> f as p -> 0 and
AFI -> 1, AOQ -> 0 at bad p; (5) start-up
AFI converges to the steady AFI by
M = 50000; (6) imperfect inspection: AOQ at
p = 0.9 approaches p*e, so no AOQL cap
survives a missed-defective floor.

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

P1, AFIMAX, CAP, MB = 0.005, 0.20, 0.01, 4
FSTD = (0.5, 1 / 3, 0.25, 0.2, 0.1, 0.05, 0.02)
DES = (143, 143, 0.1)          # designed CSP-3

_cache = {}


def markov3(cl, kk, f, p, m=MB, e=0.0):
    """(AFI, AOQ, Pa) for CSP-3 from the
    stationary distribution.  States 0..cl-1
    screening, cl clean sampling, cl+1+j burst
    with j units done and none defective,
    cl+1+m+j burst with j units done and a
    defective already seen (batch completed,
    then screening), then kk alert states.
    Pa is the sampling-basis fraction (clean
    plus alert)."""
    key = (3, cl, kk, f, p, m, e)
    if key in _cache:
        return _cache[key]
    pd = p * (1 - e)           # detected defective
    qa = 1 - pd                # apparent good
    n = cl + 1 + 2 * m + kk
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for s in range(cl):
        add(s, 0, pd)
        add(s, s + 1, qa)
    add(cl, cl, 1 - f * pd)            # clean stays
    if m == 0:
        add(cl, cl + 1, f * pd)        # -> alert j=0
    else:
        add(cl, cl + 1, f * pd)        # -> burst j=0
        for j in range(m):
            s = cl + 1 + j             # burst, clean so far
            t = cl + 1 + m + j         # burst, defective seen
            if j < m - 1:
                add(s, s + 1, qa)
                add(s, t + 1, pd)
                add(t, t + 1, 1.0)
            else:
                add(s, cl + 1 + 2 * m, qa)   # -> alert j=0
                add(s, 0, pd)
                add(t, 0, 1.0)
    for j in range(kk):
        s = cl + 1 + 2 * m + j
        add(s, 0, f * pd)              # 2nd defective
        add(s, s, 1 - f)               # uninspected
        nxt = cl if j == kk - 1 else s + 1
        add(s, nxt, f * qa)            # inspected good
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a = (trans.T - sparse.eye(n)).tolil()
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    pi = spsolve(a.tocsc(), rhs)
    pscr = float(pi[:cl].sum())
    pburst = float(pi[cl + 1:cl + 1 + 2 * m].sum())
    pa = float(pi[cl] + pi[cl + 1 + 2 * m:].sum())
    afi = pscr + pburst + f * pa
    aoq = (pscr + pburst) * p * e \
        + pa * p * ((1 - f) + f * e)
    _cache[key] = (afi, aoq, pa)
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
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a = (trans.T - sparse.eye(n)).tolil()
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    pi = spsolve(a.tocsc(), rhs)
    pa = float(pi[i1:].sum())
    _cache[key] = (1 - (1 - f) * pa, p * (1 - f) * pa, pa)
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


def afi3(cl, kk, f, p, m=MB):
    return markov3(cl, kk, f, p, m)[0]


def aoq3(cl, kk, f, p, m=MB):
    return markov3(cl, kk, f, p, m)[1]


def pa_closed(cl, kk, f, p, m=MB):
    q = 1 - p
    num = q ** cl * (1 + q ** m - q ** (kk + m))
    return num / (f * (1 - q ** cl) * (1 - q ** (kk + m))
                  + num + m * f * p * q ** cl)


def aoq3_closed(cl, kk, f, p, m=MB):
    return p * (1 - f) * pa_closed(cl, kk, f, p, m)


def pa2_closed(i1, i2, f, p):
    q = 1 - p
    return q ** i1 * (2 - q ** i2) / (
        f * (1 - q ** i1) * (1 - q ** i2)
        + q ** i1 * (2 - q ** i2))


def aoq2_closed(i1, i2, f, p):
    return p * (1 - f) * pa2_closed(i1, i2, f, p)


def aoq1_closed(cl, f, p):
    q = 1 - p
    return p * (1 - f) * q ** cl / (f + (1 - f) * q ** cl)


def _aoql(fun):
    r = minimize_scalar(lambda p: -fun(p),
                        bounds=(1e-9, 0.25),
                        method="bounded",
                        options={"xatol": 1e-13})
    return float(r.x), float(-r.fun)


def aoql3(cl, kk, f, m=MB):
    return _aoql(lambda p: aoq3_closed(cl, kk, f, p, m))


def aoql2(i1, i2, f):
    return _aoql(lambda p: aoq2_closed(i1, i2, f, p))


def aoql1(cl, f):
    return _aoql(lambda p: aoq1_closed(cl, f, p))


def design_f(f, cap):
    lo, hi = 1, 900
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql3(mid, mid, f)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoql3(lo, lo, f)
    return lo, pstar, val


def design_best(cap, afimax):
    best = None
    for f in FSTD:
        cl, _pstar, val = design_f(f, cap)
        if afi3(cl, cl, f, P1) <= afimax and \
                (best is None or cl < best[1]):
            best = (f, cl, val, afi3(cl, cl, f, P1))
    return best


def design_ratio(ratio, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql3(mid, max(1, int(ratio * mid + 0.5)),
                 0.1)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    kk = max(1, int(ratio * lo + 0.5))
    return lo, kk, aoql3(lo, kk, 0.1)[1]


def design_m(m, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql3(mid, mid, 0.1, m)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    return lo, aoql3(lo, lo, 0.1, m)[1]


def startup(cl, kk, f, p, m_units):
    n = cl + 9 + kk
    pi = np.zeros(n)
    pi[0] = 1.0
    insp = esc = 0.0
    for _ in range(m_units):
        scr = pi[:cl].sum()
        burst = pi[cl + 1:cl + 9].sum()
        samp = 1 - scr - burst
        insp += scr + burst + f * samp
        esc += samp * (1 - f) * p
        new = np.zeros(n)
        new[0] = (p * scr + p * pi[cl + 4] + pi[cl + 8]
                  + f * p * pi[cl + 9:].sum())
        new[1:cl] = (1 - p) * pi[:cl - 1]
        new[cl] = ((1 - p) * pi[cl - 1]
                   + (1 - f * p) * pi[cl]
                   + f * (1 - p) * pi[-1])
        new[cl + 1] = f * p * pi[cl]
        new[cl + 2:cl + 5] = (1 - p) * pi[cl + 1:cl + 4]
        new[cl + 6:cl + 9] = (pi[cl + 5:cl + 8]
                              + p * pi[cl + 1:cl + 4])
        new[cl + 9] = (1 - p) * pi[cl + 4] \
            + (1 - f) * pi[cl + 9]
        new[cl + 10:] = ((1 - f) * pi[cl + 10:]
                         + f * (1 - p) * pi[cl + 9:-1])
        pi = new
    return insp / m_units, esc / m_units, \
        float(1 - pi[:cl].sum())


def main():
    with open(os.path.join(HERE, "chain917.m")) as fh:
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
    take_row([P1, AFIMAX, CAP, MB, 0.02, 0.05],
             exact_cols=(3,))

    # (A) ladder
    ladder = {}
    for cl in (50, 75, 110, 143, 180):
        for f in (0.5, 0.25, 0.1, 0.05):
            pstar, val = aoql3(cl, cl, f)
            row = [cl, f, afi3(cl, cl, f, P1),
                   aoq3(cl, cl, f, P1),
                   afi3(cl, cl, f, 0.02),
                   aoq3(cl, cl, f, 0.02),
                   afi3(cl, cl, f, 0.05), pstar, val]
            ladder[(cl, f)] = row
            take_row(row, exact_cols=(0,))
    # headline cells: the CSP-1 numbers break
    # the AOQL cap under CSP-3 too; the CSP-3
    # design is inside both caps; at the CSP-2
    # clearance the burst already meets the cap
    assert ladder[(110, 0.1)][8] > CAP
    assert ladder[(143, 0.1)][2] <= AFIMAX
    assert ladder[(143, 0.1)][8] <= CAP
    assert ladder[(110, 0.1)][2] < 0.1617  # CSP-1 AFI

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        row = [p, afi3(*DES, p), aoq3(*DES, p),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               markov2(146, 146, 0.1, p)[0],
               markov2(146, 146, 0.1, p)[1],
               afi3(146, 146, 0.1, p),
               aoq3(146, 146, 0.1, p)]
        curves[p] = row
        take_row(row)

    # (C) design
    per_f = {}
    for f in FSTD:
        cl, _pstar, val = design_f(f, CAP)
        feas = 1 if afi3(cl, cl, f, P1) <= AFIMAX else 0
        per_f[f] = (cl, val, feas)
        take_row([f, cl, val, afi3(cl, cl, f, P1),
                  afi3(cl, cl, f, 0.02), feas],
                 exact_cols=(1, 5))
        # i - 1 must fail the cap (minimality)
        assert aoql3(cl - 1, cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    chosen = {}
    for kind, f, cl, kk in ((3, 0.1, 143, 143),
                            (1, 0.1, 110, 0),
                            (2, 0.1, 146, 146),
                            (3, 0.25, 83, 83)):
        if kind == 3:
            pstar, val = aoql3(cl, kk, f)
            af = lambda p: afi3(cl, kk, f, p)      # noqa: E731
            aq = lambda p: aoq3(cl, kk, f, p)      # noqa: E731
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
    assert per_f[0.1][0] == 143 and per_f[0.25][0] == 83
    assert design_best(CAP, AFIMAX)[:2] == (0.1, 143)

    # (D) sensitivity
    sens_cap = {}
    for cap in (0.005, 0.0075, 0.01, 0.015, 0.02):
        f, cl, val, af = design_best(cap, AFIMAX)
        sens_cap[cap] = (f, cl)
        take_row([cap, f, cl, val, af,
                  afi3(cl, cl, f, 0.02)],
                 exact_cols=(2,))
    sens_burden = {}
    for bmax in (0.10, 0.15, 0.20, 0.35):
        f, cl, val, af = design_best(CAP, bmax)
        sens_burden[bmax] = (f, cl)
        take_row([bmax, f, cl, val, af],
                 exact_cols=(2,))
    ratios = {}
    for ratio in (0.25, 0.5, 0.75, 1, 1.5, 2):
        cl, kk, val = design_ratio(ratio, CAP)
        ratios[ratio] = (cl, kk, val)
        take_row([ratio, cl, kk, val,
                  afi3(cl, kk, 0.1, P1),
                  afi3(cl, kk, 0.1, 0.02)],
                 exact_cols=(1, 2))
        kk_prev = max(1, int(ratio * (cl - 1) + 0.5))
        assert aoql3(cl - 1, kk_prev, 0.1)[1] > CAP
    checks += 6
    burst_design = {}
    for m in (0, 1, 2, 4, 8, 12):
        cl, val = design_m(m, CAP)
        burst_design[m] = (cl, val)
        take_row([m, cl, val, afi3(cl, cl, 0.1, P1, m),
                  afi3(cl, cl, 0.1, 0.02, m)],
                 exact_cols=(0, 1))
        assert aoql3(cl - 1, cl - 1, 0.1, m)[1] > CAP
    checks += 6

    # (E) burst sweep at i = k = 146, f = 0.1
    sweep = {}
    for m in (0, 1, 2, 3, 4, 6, 8, 12, 20):
        pstar, val = aoql3(146, 146, 0.1, m)
        sweep[m] = (val, pstar)
        take_row([m, val, pstar,
                  afi3(146, 146, 0.1, P1, m),
                  afi3(146, 146, 0.1, 0.02, m),
                  aoq3(146, 146, 0.1, 0.02, m)],
                 exact_cols=(0,))

    # (F) cycle dynamics: phase means from
    # linear systems, not the script's episode
    # formulas.  E[T100] by the recursion
    # E_j = 1 + p E_0 + (1-p) E_{j+1}; clean /
    # burst / alert means as expected visit
    # counts over the sampling-phase states
    # (clean, burst clean/defective-seen,
    # alert) with return to screening absorbing,
    # starting in clean sampling.
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        cl, kk, f = DES
        q = 1 - p
        a = np.eye(cl)
        rhs = np.ones(cl)
        for s in range(cl):
            a[s, 0] -= p
            if s + 1 < cl:
                a[s, s + 1] -= q
        t100 = float(np.linalg.solve(a, rhs)[0])
        # states: 0 clean, 1..4 burst clean,
        # 5..8 burst defective-seen, 9.. alert
        m_states = 1 + 2 * MB + kk
        trans = np.zeros((m_states, m_states))
        trans[0, 0] += 1 - f * p
        trans[0, 1] += f * p
        for j in range(MB):
            s = 1 + j
            t = 1 + MB + j
            if j < MB - 1:
                trans[s, s + 1] += q
                trans[s, t + 1] += p
                trans[t, t + 1] += 1.0
            else:
                trans[s, 1 + 2 * MB] += q
                # p mass: screening, absorbed
                # t mass: screening, absorbed
        for j in range(kk):
            s = 1 + 2 * MB + j
            trans[s, s] += 1 - f
            nxt = 0 if j == kk - 1 else s + 1
            trans[s, nxt] += f * q
            # f*p mass: screening, absorbed
        visits = np.linalg.solve(
            np.eye(m_states) - trans.T,
            np.eye(m_states)[0])
        tc = float(visits[0])
        tb = float(visits[1:1 + 2 * MB].sum())
        ta = float(visits[1 + 2 * MB:].sum())
        cyc = t100 + tc + tb + ta
        af, aq, _pa = markov3(*DES, p)
        dyn[p] = (t100, tc, tb, ta, cyc, af, aq)
        take_row([p, t100, tc, tb, ta, cyc, af, aq,
                  cyc * aq, t100 + tb + f * (tc + ta),
                  q ** cl])

    # (G) regime heterogeneity and surge catch
    het = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            pg = 0.002
            mu = (1 - w) * pg + w * pb
            eafi = (1 - w) * afi3(*DES, pg) \
                + w * afi3(*DES, pb)
            eaoq = (1 - w) * aoq3(*DES, pg) \
                + w * aoq3(*DES, pb)
            eafi2 = (1 - w) * markov2(146, 146, 0.1, pg)[0] \
                + w * markov2(146, 146, 0.1, pb)[0]
            eaoq2 = (1 - w) * markov2(146, 146, 0.1, pg)[1] \
                + w * markov2(146, 146, 0.1, pb)[1]
            het[(pb, w)] = (mu, eafi, eaoq, eafi2, eaoq2)
            take_row([pb, w, mu, eafi, eaoq,
                      afi3(*DES, mu), aoq3(*DES, mu),
                      afi3(*DES, pb), eafi2, eaoq2])
    surge = {}
    for p in (0.005, 0.02, 0.05, 0.10, 0.20):
        q = 1 - p
        surge[p] = (1 - q ** 4, 1 - q ** 147,
                    1 - q ** 146)
        take_row([p, 1 - q ** 4, 1 - q ** 147,
                  1 - q ** 146])

    # (H) imperfect inspection via the chain
    imp = {}
    for p in (0.005, 0.02):
        for e in (0.0, 0.02, 0.05, 0.10):
            af, aq, _pa = markov3(*DES, p, MB, e)
            imp[(p, e)] = (af, aq)
            take_row([p, e, af, aq])
    # start-up
    start = {}
    for p in (0.005, 0.02):
        for m_units in (200, 500, 2000, 5000):
            af, aq, ps = startup(DES[0], DES[1], DES[2],
                                 p, m_units)
            start[(p, m_units)] = (af, aq, ps)
            take_row([p, m_units, af, aq, ps],
                     exact_cols=(1,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (2) Dodge-Torrey Pa vs Markov sampling-
    # basis fraction, m = 0 reduction to CSP-2,
    # and Markov AOQ at the scipy AOQL optimum
    for cl, kk, f, p in ((143, 143, 0.1, 0.005),
                         (143, 143, 0.1, 0.02),
                         (83, 83, 0.25, 0.01),
                         (110, 25, 0.1, 0.05)):
        assert abs(pa_closed(cl, kk, f, p)
                   - markov3(cl, kk, f, p)[2]) < 1e-10
    for cl, kk, f, p in ((146, 146, 0.1, 0.02),
                         (83, 83, 0.25, 0.01)):
        assert abs(pa_closed(cl, kk, f, p, 0)
                   - pa2_closed(cl, kk, f, p)) < 1e-12
        assert abs(markov3(cl, kk, f, p, 0)[0]
                   - markov2(cl, kk, f, p)[0]) < 1e-10
    pstar, val = aoql3(*DES)
    assert abs(aoq3(*DES, pstar) - val) < 1e-9
    checks += 3
    # (3) CSP-3 vs CSP-2 at equal (i, k, f), and
    # burst monotonicity from the sweep
    for p in (0.005, 0.02, 0.05):
        assert afi3(146, 146, 0.1, p) \
            > markov2(146, 146, 0.1, p)[0]
        assert aoq3(146, 146, 0.1, p) \
            < markov2(146, 146, 0.1, p)[1]
    assert aoql3(146, 146, 0.1)[1] < aoql2(146, 146, 0.1)[1]
    sweep_vals = [sweep[m][0] for m in
                  (0, 1, 2, 3, 4, 6, 8, 12, 20)]
    assert all(x > y for x, y in
               zip(sweep_vals, sweep_vals[1:]))
    checks += 3
    # (4) unimodality, limits
    ps_grid = np.linspace(0.0001, 0.5, 5000)
    vals = np.array([aoq3_closed(*DES, p)
                     for p in ps_grid])
    d = np.diff(vals)
    assert np.sum((d[:-1] > 0) & (d[1:] < 0)) == 1
    checks += 1
    assert abs(afi3(*DES, 1e-9) - 0.1) < 1e-6
    assert afi3(*DES, 0.5) > 0.999999
    assert aoq3(*DES, 0.5) < 1e-9
    checks += 3
    assert all(aoq3(*DES, p) <= p for p in
               (0.005, 0.02, 0.05, 0.1))
    checks += 1
    # (5) start-up convergence to steady state
    af_long, aq_long, _ = startup(DES[0], DES[1], DES[2],
                                  0.005, 50000)
    assert abs(af_long - afi3(*DES, 0.005)) < 0.01
    assert abs(aq_long - aoq3(*DES, 0.005)) < 0.0002
    checks += 2
    # (6) imperfect-inspection floor at p = 0.9
    _af, aq_bad, _pa = markov3(*DES, 0.9, MB, 0.05)
    assert abs(aq_bad - 0.9 * 0.05) < 0.001, aq_bad
    checks += 1

    # (1) Monte Carlo unit stream, batch SE.
    # Modes: 0 screening (count consecutive
    # good), 1 clean sampling, 2 burst (left
    # units to inspect, bad flag), 3 alert
    # (j inspected good since the tolerated
    # defective).  Burn-in 10000 units.
    rng = np.random.default_rng(917)
    total, burn, batches = 1_010_000, 10_000, 50
    p_mc = 0.01
    defect = rng.random(total) < p_mc
    sampled = rng.random(total) < 0.1
    insp = np.zeros(total)
    esc = np.zeros(total)
    mode = 0
    count = 0
    burst_left = 0
    burst_bad = False
    alert_j = 0
    for t in range(total):
        if mode == 0:             # screening
            insp[t] = 1.0
            if defect[t]:
                count = 0
            else:
                count += 1
                if count == 143:
                    mode = 1
        elif mode == 1:           # clean sampling
            if sampled[t]:
                insp[t] = 1.0
                if defect[t]:
                    mode = 2
                    burst_left = 4
                    burst_bad = False
            elif defect[t]:
                esc[t] = 1.0
        elif mode == 2:           # burst batch
            insp[t] = 1.0
            if defect[t]:
                burst_bad = True
            burst_left -= 1
            if burst_left == 0:
                if burst_bad:
                    mode = 0
                    count = 0
                else:
                    mode = 3
                    alert_j = 0
        else:                     # alert sampling
            if sampled[t]:
                insp[t] = 1.0
                if defect[t]:
                    mode = 0
                    count = 0
                elif alert_j == 142:
                    mode = 1
                else:
                    alert_j += 1
            elif defect[t]:
                esc[t] = 1.0
    insp, esc = insp[burn:], esc[burn:]
    per = len(insp) // batches
    mc = {}
    for name, series, exact in (
            ("afi", insp, afi3(*DES, p_mc)),
            ("aoq", esc, aoq3(*DES, p_mc))):
        est = float(series.mean())
        bmeans = series[:batches * per] \
            .reshape(batches, per).mean(axis=1)
        se = float(bmeans.std(ddof=1) / math.sqrt(batches))
        assert abs(est - exact) < 4 * se, (est, exact, se)
        checks += 1
        mc[name] = (est, se)

    print(f"PASS {checks}/{checks}")
    print(f"printed={len(printed)}")
    print(f"C design CSP-3 f=0.1 i=k={per_f[0.1][0]} "
          f"AOQL={per_f[0.1][1]:.5f} "
          f"AFI(p1)={afi3(*DES, P1):.4f} "
          f"AFI(0.02)={afi3(*DES, 0.02):.4f} "
          f"AFI(0.05)={afi3(*DES, 0.05):.4f}; "
          f"CSP-1 i=110 AOQL={chosen[(1, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(1, 0.1)][6]:.4f}; "
          f"CSP-2 i=k=146 AOQL={chosen[(2, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(2, 0.1)][6]:.4f} "
          f"AFI(0.02)={chosen[(2, 0.1)][7]:.4f}; "
          f"same-numbers CSP-3 AOQL="
          f"{aoql3(146, 146, 0.1)[1]:.5f} "
          f"AFI(p1)={afi3(146, 146, 0.1, P1):.4f} "
          f"AFI(0.02)={afi3(146, 146, 0.1, 0.02):.4f}")
    print("C per-f i: " + "; ".join(
        f"f={f:.4g}/i={v[0]}/feas={v[2]}"
        for f, v in per_f.items()))
    print(f"B p1 AFI/AOQ design={curves[0.005][1]:.4f}/"
          f"{curves[0.005][2]:.5f} "
          f"CSP1={curves[0.005][3]:.4f}/{curves[0.005][4]:.5f} "
          f"CSP2={curves[0.005][5]:.4f}/{curves[0.005][6]:.5f} "
          f"same={curves[0.005][7]:.4f}/{curves[0.005][8]:.5f}; "
          f"p=0.02 AFI design={curves[0.02][1]:.4f} "
          f"CSP1={curves[0.02][3]:.4f} "
          f"CSP2={curves[0.02][5]:.4f} "
          f"same={curves[0.02][7]:.4f} "
          f"AOQ design={curves[0.02][2]:.5f} "
          f"CSP1={curves[0.02][4]:.5f} "
          f"CSP2={curves[0.02][6]:.5f} "
          f"same={curves[0.02][8]:.5f}; "
          f"p=0.05 AFI design={curves[0.05][1]:.4f} "
          f"AOQ={curves[0.05][2]:.5f} "
          f"CSP2 AFI={curves[0.05][5]:.4f} "
          f"AOQ={curves[0.05][6]:.5f}")
    print("D cap designs: " + "; ".join(
        f"{c}/f={v[0]:.4g}/i={v[1]}"
        for c, v in sens_cap.items()))
    print("D burden designs: " + "; ".join(
        f"{b}/f={v[0]:.4g}/i={v[1]}"
        for b, v in sens_burden.items()))
    print("D ratio designs: " + "; ".join(
        f"r={r}/i={v[0]}/k={v[1]}"
        for r, v in ratios.items()))
    print("D burst designs: " + "; ".join(
        f"m={m}/i={v[0]}"
        for m, v in burst_design.items()))
    print("E burst AOQL: " + "; ".join(
        f"m={m}/{v[0]:.5f}"
        for m, v in sweep.items()))
    print(f"F p=0.005 T100={dyn[0.005][0]:.1f} "
          f"Tclean={dyn[0.005][1]:.1f} "
          f"Tburst={dyn[0.005][2]:.2f} "
          f"Talert={dyn[0.005][3]:.1f} "
          f"cycle={dyn[0.005][4]:.1f} "
          f"esc/cycle={dyn[0.005][4] * dyn[0.005][6]:.2f}; "
          f"p=0.02 T100={dyn[0.02][0]:.1f} "
          f"Tclean={dyn[0.02][1]:.1f} "
          f"Tburst={dyn[0.02][2]:.2f} "
          f"Talert={dyn[0.02][3]:.1f} "
          f"esc/cycle={dyn[0.02][4] * dyn[0.02][6]:.2f}; "
          f"p=0.05 T100={dyn[0.05][0]:.1f} "
          f"cycle={dyn[0.05][4]:.1f} "
          f"esc/cycle={dyn[0.05][4] * dyn[0.05][6]:.2f}")
    print(f"G het pb=0.05 w=0.1 mu={het[(0.05, 0.1)][0]:.4f} "
          f"E[AOQ]={het[(0.05, 0.1)][2]:.5f} vs homogeneous "
          f"{aoq3(*DES, het[(0.05, 0.1)][0]):.5f} vs CSP2 "
          f"{het[(0.05, 0.1)][4]:.5f}; "
          f"E[AFI]={het[(0.05, 0.1)][1]:.4f} vs "
          f"{afi3(*DES, het[(0.05, 0.1)][0]):.4f} vs CSP2 "
          f"{het[(0.05, 0.1)][3]:.4f}; "
          f"pb=0.10 w=0.2 E[AOQ]={het[(0.10, 0.2)][2]:.5f} "
          f"vs {aoq3(*DES, het[(0.10, 0.2)][0]):.5f} vs CSP2 "
          f"{het[(0.10, 0.2)][4]:.5f} "
          f"E[AFI]={het[(0.10, 0.2)][1]:.4f} vs "
          f"{afi3(*DES, het[(0.10, 0.2)][0]):.4f} vs CSP2 "
          f"{het[(0.10, 0.2)][3]:.4f}; "
          f"surge catch p=0.05 {surge[0.05][0]:.4f} "
          f"p=0.10 {surge[0.10][0]:.4f} "
          f"p=0.20 {surge[0.20][0]:.4f}")
    print(f"H imp p=0.02 e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.02, 0)][1]:.5f}; "
          f"e=0.10 AOQ={imp[(0.02, 0.10)][1]:.5f}; "
          f"startup p=0.005 M=200 AFI={start[(0.005, 200)][0]:.4f} "
          f"M=500 {start[(0.005, 500)][0]:.4f} "
          f"M=5000 {start[(0.005, 5000)][0]:.4f} "
          f"vs steady {afi3(*DES, 0.005):.4f}; "
          f"p=0.02 M=500 {start[(0.02, 500)][0]:.4f} "
          f"vs steady {afi3(*DES, 0.02):.4f}")
    print(f"MC AFI est={mc['afi'][0]:.4f} "
          f"exact={afi3(*DES, p_mc):.4f} "
          f"(SE {mc['afi'][1]:.4f}); "
          f"AOQ est={mc['aoq'][0]:.5f} "
          f"exact={aoq3(*DES, p_mc):.5f} "
          f"(SE {mc['aoq'][1]:.5f})")


if __name__ == "__main__":
    main()
