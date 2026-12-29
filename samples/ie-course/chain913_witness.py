#!/usr/bin/env python3
"""Independent witness for chain913.m (Dodge
continuous sampling plan CSP-2: clearance
number i1, defect window i2 after a first
tolerated defective, sampling fraction f,
AFI/AOQ, design under an AOQL cap and an
inspection-burden cap, comparison with the
CSP-1 design of step 909, window
sensitivity, cycle dynamics, regime
heterogeneity, imperfect inspection,
start-up).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once.  AFI and AOQ are NOT
recomputed from the script's Dodge-Torrey
Pa expression: they come from the stationary
distribution of the (i1 + 1 + i2)-state
Markov chain (screening states 0..i1-1
consecutive good, clean sampling, and i2
alert states counting inspected good units
since the tolerated defective; a second
detected defective in alert returns to
screening), solved as a sparse linear
system.  CSP-1 comparison rows use the
(i + 1)-state chain of step 909.  The
imperfect-inspection rows use the same chain
with detected-defective probability p(1-e).
AOQL values come from scipy bounded
optimisation of the closed-form AOQ (script:
golden section on [0, 0.25]), with the
Markov AOQ checked against the optimum at
pstar, and every design search is repeated,
including the check that i1 - 1 fails the
AOQL cap.  Phase means in (F) come from
hitting-time linear systems, not the
script's run-waiting / Pa formulas.
Start-up rows come from a vectorised numpy
state recursion (script: scalar loops).

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo of
the unit stream (designed plan, p = 0.01,
1M units, batch-means SE) against exact AFI
and AOQ, both within 4 SE; (2) the
Dodge-Torrey Pa closed form agrees with the
Markov sampled fraction at design points
(the derivation itself is what is checked);
(3) at equal (i, f) CSP-2 has strictly
lower AFI and strictly higher AOQ/AOQL than
CSP-1, and a wider window i2 strictly
raises AFI and lowers AOQL; (4) AOQ
unimodality on a grid, limits AFI -> f as
p -> 0 and AFI -> 1, AOQ -> 0 at bad p;
(5) start-up AFI converges to the steady
AFI by M = 50000; (6) imperfect inspection:
AOQ at p = 0.9 approaches p*e, so no AOQL
cap survives a missed-defective floor.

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
DES = (146, 146, 0.1)          # designed CSP-2

_cache = {}


def markov2(i1, i2, f, p, e=0.0):
    """(AFI, AOQ, P(sampling)) for CSP-2 from
    the stationary distribution.  States
    0..i1-1 screening, i1 clean sampling,
    i1+1+j alert with j inspected good units
    since the tolerated defective."""
    key = (2, i1, i2, f, p, e)
    if key in _cache:
        return _cache[key]
    pd = p * (1 - e)           # detected defective
    qa = 1 - pd                # apparent good
    n = i1 + 1 + i2
    rows, cols, vals = [], [], []

    def add(r, c, v):
        rows.append(r)
        cols.append(c)
        vals.append(v)

    for s in range(i1):
        add(s, 0, pd)
        add(s, s + 1, qa)
    add(i1, i1, 1 - f * pd)            # clean stays
    add(i1, i1 + 1, f * pd)            # -> alert j=0
    for j in range(i2):
        s = i1 + 1 + j
        add(s, 0, f * pd)              # 2nd defective
        add(s, s, 1 - f)               # uninspected
        nxt = i1 if j == i2 - 1 else s + 1
        add(s, nxt, f * qa)            # inspected good
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a = (trans.T - sparse.eye(n)).tolil()
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    pi = spsolve(a.tocsc(), rhs)
    ps = float(pi[i1:].sum())
    afi = (1 - ps) + f * ps
    aoq = (1 - ps) * p * e + ps * p * ((1 - f) + f * e)
    _cache[key] = (afi, aoq, ps)
    return _cache[key]


def markov1(cl, f, p):
    """CSP-1 (AFI, AOQ, P(sampling)), step 909
    chain: states 0..cl-1 screening, cl
    sampling."""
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
    ps = float(pi[cl])
    _cache[key] = ((1 - ps) + f * ps,
                   ps * (1 - f) * p, ps)
    return _cache[key]


def afi2(i1, i2, f, p):
    return markov2(i1, i2, f, p)[0]


def aoq2(i1, i2, f, p):
    return markov2(i1, i2, f, p)[1]


def pa_closed(i1, i2, f, p):
    q = 1 - p
    return q ** i1 * (2 - q ** i2) / (
        f * (1 - q ** i1) * (1 - q ** i2)
        + q ** i1 * (2 - q ** i2))


def aoq2_closed(i1, i2, f, p):
    return p * (1 - f) * pa_closed(i1, i2, f, p)


def aoq1_closed(cl, f, p):
    q = 1 - p
    return p * (1 - f) * q ** cl / (f + (1 - f) * q ** cl)


def aoql2(i1, i2, f):
    r = minimize_scalar(
        lambda p: -aoq2_closed(i1, i2, f, p),
        bounds=(1e-9, 0.25), method="bounded",
        options={"xatol": 1e-13})
    return float(r.x), float(-r.fun)


def aoql1(cl, f):
    r = minimize_scalar(
        lambda p: -aoq1_closed(cl, f, p),
        bounds=(1e-9, 0.25), method="bounded",
        options={"xatol": 1e-13})
    return float(r.x), float(-r.fun)


def design_f(f, cap):
    lo, hi = 1, 900
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql2(mid, mid, f)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoql2(lo, lo, f)
    return lo, pstar, val


def design_best(cap, afimax):
    best = None
    for f in FSTD:
        cl, _pstar, val = design_f(f, cap)
        if afi2(cl, cl, f, P1) <= afimax and \
                (best is None or cl < best[1]):
            best = (f, cl, val, afi2(cl, cl, f, P1))
    return best


def design_ratio(ratio, cap):
    lo, hi = 1, 400
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql2(mid, max(1, int(ratio * mid + 0.5)),
                 0.1)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    w = max(1, int(ratio * lo + 0.5))
    return lo, w, aoql2(lo, w, 0.1)[1]


def startup(i1, i2, f, p, m):
    n = i1 + 1 + i2
    pi = np.zeros(n)
    pi[0] = 1.0
    insp = esc = 0.0
    for _ in range(m):
        scr = pi[:i1].sum()
        samp = 1 - scr
        insp += scr + f * samp
        esc += samp * (1 - f) * p
        new = np.zeros(n)
        new[0] = p * scr + f * p * pi[i1 + 1:].sum()
        new[1:i1] = (1 - p) * pi[:i1 - 1]
        new[i1] = ((1 - p) * pi[i1 - 1]
                   + (1 - f * p) * pi[i1]
                   + f * (1 - p) * pi[-1])
        new[i1 + 1] = f * p * pi[i1] + (1 - f) * pi[i1 + 1]
        new[i1 + 2:] = ((1 - f) * pi[i1 + 2:]
                        + f * (1 - p) * pi[i1 + 1:-1])
        pi = new
    return insp / m, esc / m, float(1 - pi[:i1].sum())


def main():
    with open(os.path.join(HERE, "chain913.m")) as fh:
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
    take_row([P1, AFIMAX, CAP, 0.02, 0.05])

    # (A) ladder
    ladder = {}
    for cl in (50, 75, 110, 146, 180):
        for f in (0.5, 0.25, 0.1, 0.05):
            pstar, val = aoql2(cl, cl, f)
            row = [cl, f, afi2(cl, cl, f, P1),
                   aoq2(cl, cl, f, P1),
                   afi2(cl, cl, f, 0.02),
                   aoq2(cl, cl, f, 0.02),
                   afi2(cl, cl, f, 0.05), pstar, val]
            ladder[(cl, f)] = row
            take_row(row, exact_cols=(0,))
    # headline cells: same numbers as the CSP-1
    # design break the AOQL cap under CSP-2;
    # the CSP-2 design is inside both caps
    assert ladder[(110, 0.1)][8] > CAP
    assert ladder[(146, 0.1)][2] <= AFIMAX
    assert ladder[(146, 0.1)][8] <= CAP
    assert ladder[(110, 0.1)][2] < 0.1617  # CSP-1 AFI

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        row = [p, afi2(*DES, p), aoq2(*DES, p),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               afi2(110, 110, 0.1, p),
               aoq2(110, 110, 0.1, p)]
        curves[p] = row
        take_row(row)

    # (C) design
    per_f = {}
    for f in FSTD:
        cl, _pstar, val = design_f(f, CAP)
        feas = 1 if afi2(cl, cl, f, P1) <= AFIMAX else 0
        per_f[f] = (cl, val, feas)
        take_row([f, cl, val, afi2(cl, cl, f, P1),
                  afi2(cl, cl, f, 0.02), feas],
                 exact_cols=(1, 5))
        # i1 - 1 must fail the cap (minimality)
        assert aoql2(cl - 1, cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    chosen = {}
    for kind, f, i1, i2 in ((2, 0.1, 146, 146),
                            (1, 0.1, 110, 0),
                            (2, 0.25, 86, 86)):
        if kind == 2:
            pstar, val = aoql2(i1, i2, f)
            row = [kind, f, i1, i2, val, pstar,
                   afi2(i1, i2, f, P1),
                   afi2(i1, i2, f, 0.02),
                   afi2(i1, i2, f, 0.05),
                   aoq2(i1, i2, f, P1),
                   aoq2(i1, i2, f, 0.02)]
        else:
            pstar, val = aoql1(i1, f)
            row = [kind, f, i1, i2, val, pstar,
                   markov1(i1, f, P1)[0],
                   markov1(i1, f, 0.02)[0],
                   markov1(i1, f, 0.05)[0],
                   markov1(i1, f, P1)[1],
                   markov1(i1, f, 0.02)[1]]
        chosen[(kind, f)] = row
        take_row(row, exact_cols=(0, 2, 3))
    assert per_f[0.1][0] == 146 and per_f[0.25][0] == 86
    assert design_best(CAP, AFIMAX)[:2] == (0.1, 146)

    # (D) sensitivity
    sens_cap = {}
    for cap in (0.005, 0.0075, 0.01, 0.015, 0.02):
        f, cl, val, af = design_best(cap, AFIMAX)
        sens_cap[cap] = (f, cl)
        take_row([cap, f, cl, val, af,
                  afi2(cl, cl, f, 0.02)],
                 exact_cols=(2,))
    sens_burden = {}
    for bmax in (0.10, 0.15, 0.20, 0.35):
        f, cl, val, af = design_best(CAP, bmax)
        sens_burden[bmax] = (f, cl)
        take_row([bmax, f, cl, val, af],
                 exact_cols=(2,))
    ratios = {}
    for ratio in (0.25, 0.5, 0.75, 1, 1.5, 2):
        i1, i2, val = design_ratio(ratio, CAP)
        ratios[ratio] = (i1, i2, val)
        take_row([ratio, i1, i2, val,
                  afi2(i1, i2, 0.1, P1),
                  afi2(i1, i2, 0.1, 0.02)],
                 exact_cols=(1, 2))
        # one unit less clearance (with its own
        # window) must fail the cap
        w_prev = max(1, int(ratio * (i1 - 1) + 0.5))
        assert aoql2(i1 - 1, w_prev, 0.1)[1] > CAP
    checks += 6

    # (E) window sweep at i1 = 110, f = 0.1
    sweep = {}
    for w in (1, 5, 10, 25, 50, 75, 110, 150, 220, 400):
        pstar, val = aoql2(110, w, 0.1)
        sweep[w] = (val, pstar)
        take_row([w, val, pstar,
                  afi2(110, w, 0.1, P1),
                  afi2(110, w, 0.1, 0.02),
                  aoq2(110, w, 0.1, 0.02)],
                 exact_cols=(0,))

    # (F) cycle dynamics: phase means from
    # hitting-time linear systems, not the
    # script's formulas.  E[T100] by the
    # recursion E_j = 1 + p E_0 + (1-p) E_{j+1};
    # E[Ts] over clean + alert states with
    # return to screening absorbing.
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        i1, i2, f = DES
        q = 1 - p
        a = np.eye(i1)
        rhs = np.ones(i1)
        for s in range(i1):
            a[s, 0] -= p
            if s + 1 < i1:
                a[s, s + 1] -= q
        t100 = float(np.linalg.solve(a, rhs)[0])
        # states: 0 clean, 1+j alert j
        m = 1 + i2
        a = np.eye(m)
        rhs = np.ones(m)
        a[0, 0] -= 1 - f * p
        a[0, 1] -= f * p
        for j in range(i2):
            s = 1 + j
            a[s, s] -= 1 - f
            nxt = 0 if j == i2 - 1 else s + 1
            a[s, nxt] -= f * q
            # f*p mass goes to screening: absorbed
        ts = float(np.linalg.solve(a, rhs)[0])
        cyc = t100 + ts
        af, aq, ps = markov2(*DES, p)
        dyn[p] = (t100, ts, cyc, af, aq)
        take_row([p, t100, ts, cyc, ts / cyc, af, aq,
                  cyc * aq, t100 + f * ts, q ** i1])

    # (G) regime heterogeneity
    het = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            pg = 0.002
            mu = (1 - w) * pg + w * pb
            eafi = (1 - w) * afi2(*DES, pg) \
                + w * afi2(*DES, pb)
            eaoq = (1 - w) * aoq2(*DES, pg) \
                + w * aoq2(*DES, pb)
            het[(pb, w)] = (mu, eafi, eaoq)
            take_row([pb, w, mu, eafi, eaoq,
                      afi2(*DES, mu), aoq2(*DES, mu),
                      afi2(*DES, pb)])

    # (H) imperfect inspection via the chain
    imp = {}
    for p in (0.005, 0.02):
        for e in (0.0, 0.02, 0.05, 0.10):
            af, aq, _ps = markov2(*DES, p, e)
            imp[(p, e)] = (af, aq)
            take_row([p, e, af, aq])
    # start-up
    start = {}
    for p in (0.005, 0.02):
        for m in (200, 500, 2000, 5000):
            af, aq, ps = startup(*DES, p, m)
            start[(p, m)] = (af, aq, ps)
            take_row([p, m, af, aq, ps], exact_cols=(1,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (2) Dodge-Torrey Pa vs Markov sampled
    # fraction, and Markov AOQ at the scipy
    # AOQL optimum
    for i1, i2, f, p in ((146, 146, 0.1, 0.005),
                         (146, 146, 0.1, 0.02),
                         (86, 86, 0.25, 0.01),
                         (110, 25, 0.1, 0.05)):
        assert abs(pa_closed(i1, i2, f, p)
                   - markov2(i1, i2, f, p)[2]) < 1e-10
    pstar, val = aoql2(*DES)
    assert abs(aoq2(*DES, pstar) - val) < 1e-9
    checks += 2
    # (3) CSP-2 vs CSP-1 at equal (i, f), and
    # window monotonicity from the sweep
    for p in (0.005, 0.02, 0.05):
        assert afi2(110, 110, 0.1, p) \
            < markov1(110, 0.1, p)[0]
        assert aoq2(110, 110, 0.1, p) \
            > markov1(110, 0.1, p)[1]
    assert aoql2(110, 110, 0.1)[1] > aoql1(110, 0.1)[1]
    sweep_vals = [sweep[w][0] for w in
                  (1, 5, 10, 25, 50, 75, 110, 150, 220, 400)]
    assert all(x > y for x, y in
               zip(sweep_vals, sweep_vals[1:]))
    checks += 3
    # (4) unimodality, limits
    ps_grid = np.linspace(0.0001, 0.5, 5000)
    vals = np.array([aoq2_closed(*DES, p)
                     for p in ps_grid])
    d = np.diff(vals)
    assert np.sum((d[:-1] > 0) & (d[1:] < 0)) == 1
    checks += 1
    assert abs(afi2(*DES, 1e-9) - 0.1) < 1e-6
    assert afi2(*DES, 0.5) > 0.999999
    assert aoq2(*DES, 0.5) < 1e-9
    checks += 3
    assert all(aoq2(*DES, p) <= p for p in
               (0.005, 0.02, 0.05, 0.1))
    checks += 1
    # (5) start-up convergence to steady state
    af_long, aq_long, _ = startup(*DES, 0.005, 50000)
    assert abs(af_long - afi2(*DES, 0.005)) < 0.01
    assert abs(aq_long - aoq2(*DES, 0.005)) < 0.0002
    checks += 2
    # (6) imperfect-inspection floor at p = 0.9
    _af, aq_bad, _ps = markov2(*DES, 0.9, 0.05)
    assert abs(aq_bad - 0.9 * 0.05) < 0.001, aq_bad
    checks += 1

    # (1) Monte Carlo unit stream, batch SE.
    # State: >= 0 screening count of consecutive
    # good; -1 clean sampling; -2-j alert with
    # j inspected good since the tolerated
    # defective.  Burn-in 10000 units.
    rng = np.random.default_rng(913)
    total, burn, batches = 1_010_000, 10_000, 50
    p_mc = 0.01
    defect = rng.random(total) < p_mc
    sampled = rng.random(total) < 0.1
    insp = np.zeros(total)
    esc = np.zeros(total)
    state = 0
    for t in range(total):
        if state >= 0:            # screening
            insp[t] = 1.0
            if defect[t]:
                state = 0
            else:
                state += 1
                if state == 146:
                    state = -1
        elif state == -1:         # clean sampling
            if sampled[t]:
                insp[t] = 1.0
                if defect[t]:
                    state = -2
            elif defect[t]:
                esc[t] = 1.0
        else:                     # alert
            j = -state - 2
            if sampled[t]:
                insp[t] = 1.0
                if defect[t]:
                    state = 0
                elif j == 145:
                    state = -1
                else:
                    state -= 1
            elif defect[t]:
                esc[t] = 1.0
    insp, esc = insp[burn:], esc[burn:]
    per = len(insp) // batches
    mc = {}
    for name, series, exact in (
            ("afi", insp, afi2(*DES, p_mc)),
            ("aoq", esc, aoq2(*DES, p_mc))):
        est = float(series.mean())
        bmeans = series[:batches * per] \
            .reshape(batches, per).mean(axis=1)
        se = float(bmeans.std(ddof=1) / math.sqrt(batches))
        assert abs(est - exact) < 4 * se, (est, exact, se)
        checks += 1
        mc[name] = (est, se)

    print(f"PASS {checks}/{checks}")
    print(f"printed={len(printed)}")
    print(f"C design CSP-2 f=0.1 i1=i2={per_f[0.1][0]} "
          f"AOQL={per_f[0.1][1]:.5f} "
          f"AFI(p1)={afi2(*DES, P1):.4f} "
          f"AFI(0.02)={afi2(*DES, 0.02):.4f} "
          f"AFI(0.05)={afi2(*DES, 0.05):.4f}; "
          f"CSP-1 i=110 AOQL={chosen[(1, 0.1)][4]:.5f} "
          f"AFI(p1)={chosen[(1, 0.1)][6]:.4f}; "
          f"same-numbers CSP-2 AOQL="
          f"{ladder[(110, 0.1)][8]:.5f} "
          f"AFI(p1)={ladder[(110, 0.1)][2]:.4f} "
          f"AFI(0.02)={ladder[(110, 0.1)][4]:.4f}")
    print("C per-f i1: " + "; ".join(
        f"f={f:.4g}/i1={v[0]}/feas={v[2]}"
        for f, v in per_f.items()))
    print(f"B p1 AOQ design={curves[0.005][2]:.5f} "
          f"CSP1={curves[0.005][4]:.5f} "
          f"same={curves[0.005][6]:.5f}; "
          f"p=0.02 AFI design={curves[0.02][1]:.4f} "
          f"CSP1={curves[0.02][3]:.4f} "
          f"same={curves[0.02][5]:.4f} "
          f"AOQ design={curves[0.02][2]:.5f} "
          f"CSP1={curves[0.02][4]:.5f} "
          f"same={curves[0.02][6]:.5f}; "
          f"p=0.05 AFI design={curves[0.05][1]:.4f} "
          f"AOQ={curves[0.05][2]:.5f} "
          f"CSP1 AFI={curves[0.05][3]:.4f} "
          f"AOQ={curves[0.05][4]:.5f}")
    print("D cap designs: " + "; ".join(
        f"{c}/f={v[0]:.4g}/i1={v[1]}"
        for c, v in sens_cap.items()))
    print("D burden designs: " + "; ".join(
        f"{b}/f={v[0]:.4g}/i1={v[1]}"
        for b, v in sens_burden.items()))
    print("D ratio designs: " + "; ".join(
        f"r={r}/i1={v[0]}/i2={v[1]}"
        for r, v in ratios.items()))
    print("E window AOQL: " + "; ".join(
        f"i2={w}/{v[0]:.5f}"
        for w, v in sweep.items()))
    print(f"F p=0.005 T100={dyn[0.005][0]:.1f} "
          f"Ts={dyn[0.005][1]:.1f} "
          f"cycle={dyn[0.005][2]:.1f} "
          f"esc/cycle={dyn[0.005][2] * dyn[0.005][4]:.2f}; "
          f"p=0.02 T100={dyn[0.02][0]:.1f} "
          f"Ts={dyn[0.02][1]:.1f} "
          f"esc/cycle={dyn[0.02][2] * dyn[0.02][4]:.2f}; "
          f"p=0.05 T100={dyn[0.05][0]:.1f} "
          f"Ts={dyn[0.05][1]:.1f} "
          f"esc/cycle={dyn[0.05][2] * dyn[0.05][4]:.2f}")
    print(f"G het pb=0.05 w=0.1 mu={het[(0.05, 0.1)][0]:.4f} "
          f"E[AOQ]={het[(0.05, 0.1)][2]:.5f} vs homogeneous "
          f"{aoq2(*DES, het[(0.05, 0.1)][0]):.5f}; "
          f"E[AFI]={het[(0.05, 0.1)][1]:.4f} vs "
          f"{afi2(*DES, het[(0.05, 0.1)][0]):.4f}; "
          f"pb=0.10 w=0.2 E[AOQ]={het[(0.10, 0.2)][2]:.5f} "
          f"vs {aoq2(*DES, het[(0.10, 0.2)][0]):.5f} "
          f"E[AFI]={het[(0.10, 0.2)][1]:.4f} vs "
          f"{afi2(*DES, het[(0.10, 0.2)][0]):.4f}")
    print(f"H imp p=0.02 e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.02, 0)][1]:.5f}; "
          f"e=0.10 AOQ={imp[(0.02, 0.10)][1]:.5f}; "
          f"startup p=0.005 M=200 AFI={start[(0.005, 200)][0]:.4f} "
          f"M=500 {start[(0.005, 500)][0]:.4f} "
          f"M=5000 {start[(0.005, 5000)][0]:.4f} "
          f"vs steady {afi2(*DES, 0.005):.4f}; "
          f"p=0.02 M=500 {start[(0.02, 500)][0]:.4f} "
          f"vs steady {afi2(*DES, 0.02):.4f}")
    print(f"MC AFI est={mc['afi'][0]:.4f} "
          f"exact={afi2(*DES, p_mc):.4f} "
          f"(SE {mc['afi'][1]:.4f}); "
          f"AOQ est={mc['aoq'][0]:.5f} "
          f"exact={aoq2(*DES, p_mc):.5f} "
          f"(SE {mc['aoq'][1]:.5f})")


if __name__ == "__main__":
    main()
