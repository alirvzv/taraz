#!/usr/bin/env python3
"""Independent witness for chain909.m (Dodge
continuous sampling plan CSP-1: clearance
number i, sampling fraction f, AFI/AOQ,
design under an AOQL cap and an inspection
burden cap, cycle dynamics, regime
heterogeneity, imperfect inspection,
start-up).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once.  AFI and AOQ are NOT
recomputed from the script's closed forms
f/(f+(1-f)q^i) and p(1-AFI): they come from
the stationary distribution of the (i+1)-
state Markov chain (screening states
0..i-1 consecutive good, plus the sampling
state), solved as a linear system.  The
imperfect-inspection rows use the same chain
with detected-defective probability p(1-e)
and escape probabilities per phase.  AOQL
values come from scipy bounded optimisation
of AOQ (script: golden section), and every
design search is repeated, including the
check that i-1 fails the AOQL cap.  Start-up
rows come from a vectorised numpy state
recursion (script: scalar loops).

Independent cross-checks beyond recomputation:
(1) seeded Monte Carlo of the unit stream
(i=110, f=0.1, p=0.01, 1M units, batch-means
SE) against exact AFI and AOQ, both within
4 SE; (2) AOQ unimodality on a grid and the
limits AFI -> f as p -> 0, AFI -> 1 and
AOQ -> 0 at bad p, AFI monotone in p and i;
(3) the closed form agrees with the Markov
stationary AFI at the design point (the
renewal derivation itself is what is being
checked); (4) start-up AFI converges to the
steady AFI by M = 50000; (5) imperfect
inspection: AOQ at p = 0.9 approaches p*e,
so no AOQL cap survives a missed-defective
floor.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, AFIMAX, CAP = 0.005, 0.20, 0.01
FSTD = (0.5, 1 / 3, 0.25, 0.2, 0.1, 0.05, 0.02)

_cache = {}


def markov(cl, f, p, e=0.0):
    """(AFI, AOQ, P(sampling)) from the
    stationary distribution of the state
    chain.  States 0..cl-1: at 100% with that
    many consecutive good units; state cl:
    under sampling."""
    key = (cl, f, p, e)
    if key in _cache:
        return _cache[key]
    pd = p * (1 - e)          # detected defective
    n = cl + 1
    trans = np.zeros((n, n))
    for s in range(cl):
        trans[s, 0] += pd
        trans[s, s + 1] += 1 - pd
    trans[cl, 0] += f * pd
    trans[cl, cl] += 1 - f * pd
    a = trans.T - np.eye(n)
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    pi = np.linalg.solve(a, rhs)
    ps = float(pi[cl])
    afi = (1 - ps) + f * ps
    aoq = (1 - ps) * p * e + ps * p * ((1 - f) + f * e)
    _cache[key] = (afi, aoq, ps)
    return _cache[key]


def afi(cl, f, p):
    return markov(cl, f, p)[0]


def aoq(cl, f, p):
    return markov(cl, f, p)[1]


def aoq_closed(cl, f, p):
    q = (1 - p) ** cl
    return p * (1 - f) * q / (f + (1 - f) * q)


def aoql(cl, f):
    r = minimize_scalar(lambda p: -aoq_closed(cl, f, p),
                        bounds=(1e-9, 0.5), method="bounded",
                        options={"xatol": 1e-12})
    return float(r.x), float(-r.fun)


def design_f(f, cap):
    lo, hi = 1, 600
    while lo < hi:
        mid = (lo + hi) // 2
        if aoql(mid, f)[1] <= cap:
            hi = mid
        else:
            lo = mid + 1
    pstar, val = aoql(lo, f)
    return lo, pstar, val


def design_best(cap, afimax):
    best = None
    for f in FSTD:
        cl, _pstar, val = design_f(f, cap)
        if afi(cl, f, P1) <= afimax and \
                (best is None or cl < best[1]):
            best = (f, cl, val, afi(cl, f, P1))
    return best


def startup(cl, f, p, m):
    pi = np.zeros(cl + 1)
    pi[0] = 1.0
    insp = esc = 0.0
    for _ in range(m):
        insp += pi[:cl].sum() + f * pi[cl]
        esc += pi[cl] * (1 - f) * p
        new = np.zeros(cl + 1)
        new[0] = p * pi[:cl].sum() + f * p * pi[cl]
        new[1:cl] = (1 - p) * pi[:cl - 1]
        new[cl] = (1 - p) * pi[cl - 1] + (1 - f * p) * pi[cl]
        pi = new
    return insp / m, esc / m, float(pi[cl])


def main():
    with open(os.path.join(HERE, "chain909.m")) as fh:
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
    for cl in (25, 50, 75, 110, 150):
        for f in (0.5, 0.25, 0.1, 0.05):
            pstar, val = aoql(cl, f)
            row = [cl, f, afi(cl, f, P1), aoq(cl, f, P1),
                   afi(cl, f, 0.02), aoq(cl, f, 0.02),
                   afi(cl, f, 0.05), pstar, val]
            ladder[(cl, f)] = row
            take_row(row, exact_cols=(0,))
    # headline cells: designed plan inside both
    # caps; i=75 at f=0.1 breaks the AOQL cap
    assert ladder[(110, 0.1)][2] <= AFIMAX
    assert ladder[(110, 0.1)][8] <= CAP
    assert ladder[(75, 0.1)][8] > CAP
    assert ladder[(110, 0.25)][2] > AFIMAX

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        row = [p, afi(110, 0.1, p), aoq(110, 0.1, p),
               afi(60, 0.25, p), aoq(60, 0.25, p),
               p * 0.9, 0.1]
        curves[p] = row
        take_row(row)

    # (C) design
    per_f = {}
    for f in FSTD:
        cl, _pstar, val = design_f(f, CAP)
        feas = 1 if afi(cl, f, P1) <= AFIMAX else 0
        per_f[f] = (cl, val, feas)
        take_row([f, cl, val, afi(cl, f, P1),
                  afi(cl, f, 0.02), feas],
                 exact_cols=(1, 5))
        # i-1 must fail the cap (minimality)
        assert aoql(cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    chosen = {}
    for cl, f in ((110, 0.1), (60, 0.25)):
        pstar, val = aoql(cl, f)
        chosen[f] = (cl, val, pstar)
        take_row([f, cl, val, pstar, afi(cl, f, P1),
                  afi(cl, f, 0.02), afi(cl, f, 0.05),
                  aoq(cl, f, P1), aoq(cl, f, 0.02)],
                 exact_cols=(1,))
    assert per_f[0.1][0] == 110 and per_f[0.25][0] == 60
    assert design_best(CAP, AFIMAX)[:2] == (0.1, 110)

    # (D) sensitivity
    sens_cap = {}
    for cap in (0.005, 0.0075, 0.01, 0.015, 0.02):
        f, cl, val, af = design_best(cap, AFIMAX)
        sens_cap[cap] = (f, cl)
        take_row([cap, f, cl, val, af, afi(cl, f, 0.02)],
                 exact_cols=(2,))
    sens_burden = {}
    for bmax in (0.10, 0.15, 0.20, 0.35):
        f, cl, val, af = design_best(CAP, bmax)
        sens_burden[bmax] = (f, cl)
        take_row([bmax, f, cl, val, af], exact_cols=(2,))

    # (E) AOQL of five plans
    aoqls = {}
    for cl, f in ((110, 0.1), (60, 0.25), (152, 0.05),
                  (50, 0.1), (110, 0.05)):
        pstar, val = aoql(cl, f)
        aoqls[(cl, f)] = (pstar, val)
        take_row([cl, f, pstar, val, afi(cl, f, P1)],
                 exact_cols=(0,))

    # (F) cycle dynamics: phase means from
    # geometric / run-waiting sums, not the
    # script's closed forms.  E[Ts] by summing
    # the geometric survival function; E[T100]
    # by the recursion E_j = 1 + p E_0 +
    # (1-p) E_{j+1} solved as a linear system.
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        cl, f = 110, 0.1
        # E[T100]: states 0..cl-1, E_cl = 0
        a = np.eye(cl)
        rhs = np.ones(cl)
        for s in range(cl):
            a[s, 0] -= p
            if s + 1 < cl:
                a[s, s + 1] -= (1 - p)
        t100 = float(np.linalg.solve(a, rhs)[0])
        # E[Ts] = sum_{t>=0} (1-fp)^t, truncated
        # where the tail is below 1e-15
        ts = float(np.sum((1 - f * p) **
                          np.arange(0, 200000)))
        cyc = t100 + ts
        af, aq, ps = markov(cl, f, p)
        dyn[p] = (t100, ts, cyc, af, aq)
        take_row([p, t100, ts, cyc, ts / cyc, af, aq,
                  cyc * aq, t100 + f * ts, (1 - p) ** cl])

    # (G) regime heterogeneity
    het = {}
    for pb in (0.03, 0.05, 0.10):
        for w in (0.05, 0.10, 0.20):
            pg = 0.002
            mu = (1 - w) * pg + w * pb
            eafi = (1 - w) * afi(110, 0.1, pg) \
                + w * afi(110, 0.1, pb)
            eaoq = (1 - w) * aoq(110, 0.1, pg) \
                + w * aoq(110, 0.1, pb)
            het[(pb, w)] = (mu, eafi, eaoq)
            take_row([pb, w, mu, eafi, eaoq,
                      afi(110, 0.1, mu), aoq(110, 0.1, mu),
                      afi(110, 0.1, pb)])

    # (H) imperfect inspection via the chain
    imp = {}
    for p in (0.005, 0.02):
        for e in (0.0, 0.02, 0.05, 0.10):
            af, aq, _ps = markov(110, 0.1, p, e)
            imp[(p, e)] = (af, aq)
            take_row([p, e, af, aq])
    # start-up
    start = {}
    for p in (0.005, 0.02):
        for m in (200, 500, 2000, 5000):
            af, aq, ps = startup(110, 0.1, p, m)
            start[(p, m)] = (af, aq, ps)
            take_row([p, m, af, aq, ps], exact_cols=(1,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (3) renewal closed form vs Markov AFI
    for cl, f, p in ((110, 0.1, 0.005), (110, 0.1, 0.02),
                     (60, 0.25, 0.01), (25, 0.5, 0.05)):
        closed = f / (f + (1 - f) * (1 - p) ** cl)
        assert abs(closed - afi(cl, f, p)) < 1e-10
    checks += 1
    # (2) unimodality, limits, monotonicity
    ps_grid = np.linspace(0.0001, 0.5, 5000)
    vals = np.array([aoq_closed(110, 0.1, p)
                     for p in ps_grid])
    d = np.diff(vals)
    assert np.sum((d[:-1] > 0) & (d[1:] < 0)) == 1
    checks += 1
    assert abs(afi(110, 0.1, 1e-9) - 0.1) < 1e-6
    assert afi(110, 0.1, 0.5) > 0.999999
    assert aoq(110, 0.1, 0.5) < 1e-9
    checks += 3
    afis = [afi(110, 0.1, p) for p in
            (0.001, 0.005, 0.01, 0.02, 0.05, 0.1)]
    assert all(x < y for x, y in zip(afis, afis[1:]))
    assert afi(150, 0.1, 0.01) > afi(110, 0.1, 0.01) \
        > afi(50, 0.1, 0.01)
    checks += 2
    # AOQ never exceeds p; fixed 10% sampling
    # has no such protection at bad p
    assert all(aoq(110, 0.1, p) <= p for p in
               (0.005, 0.02, 0.05, 0.1))
    assert curves[0.05][5] > 20 * curves[0.05][2]
    checks += 2
    # (4) start-up convergence to steady state
    af_long, aq_long, _ = startup(110, 0.1, 0.005, 50000)
    assert abs(af_long - afi(110, 0.1, 0.005)) < 0.01
    assert abs(aq_long - aoq(110, 0.1, 0.005)) < 0.0002
    checks += 2
    # (5) imperfect-inspection floor: at p=0.9
    # AOQ approaches p*e (the miss rate times
    # the defective fraction), not 0
    _af, aq_bad, _ps = markov(110, 0.1, 0.9, 0.05)
    assert abs(aq_bad - 0.9 * 0.05) < 0.001, aq_bad
    checks += 1

    # (1) Monte Carlo unit stream, batch SE.
    # State: consecutive good count, or -1 for
    # under sampling.  Start at 100% (state 0);
    # the first 10000 units are burn-in.
    rng = np.random.default_rng(909)
    total, burn, batches = 1_010_000, 10_000, 50
    p_mc = 0.01
    defect = rng.random(total) < p_mc
    sampled = rng.random(total) < 0.1
    insp = np.zeros(total)
    esc = np.zeros(total)
    state = 0
    for t in range(total):
        if state >= 0:            # 100% phase
            insp[t] = 1.0
            if defect[t]:
                state = 0
            else:
                state += 1
                if state == 110:
                    state = -1
        else:                     # sampling phase
            if sampled[t]:
                insp[t] = 1.0
                if defect[t]:
                    state = 0
            elif defect[t]:
                esc[t] = 1.0
    insp, esc = insp[burn:], esc[burn:]
    per = len(insp) // batches
    for series, exact in ((insp, afi(110, 0.1, p_mc)),
                          (esc, aoq(110, 0.1, p_mc))):
        est = float(series.mean())
        bmeans = series[:batches * per] \
            .reshape(batches, per).mean(axis=1)
        se = float(bmeans.std(ddof=1) / math.sqrt(batches))
        assert abs(est - exact) < 4 * se, (est, exact, se)
        checks += 1
        if series is insp:
            mc_afi, mc_afi_se = est, se
        else:
            mc_aoq, mc_aoq_se = est, se

    print(f"PASS {checks}/{checks}")
    print(f"C design f=0.1 i={per_f[0.1][0]} "
          f"AOQL={per_f[0.1][1]:.5f} "
          f"AFI(p1)={afi(110, 0.1, P1):.4f} "
          f"AFI(0.02)={afi(110, 0.1, 0.02):.4f}; "
          f"f=0.25 i={per_f[0.25][0]} "
          f"AFI(p1)={afi(60, 0.25, P1):.4f}")
    print("C per-f i: " + "; ".join(
        f"f={f:.4g}/i={v[0]}/feas={v[2]}"
        for f, v in per_f.items()))
    print(f"B AOQ(0.02) CSP={curves[0.02][2]:.5f} "
          f"fixed10%={curves[0.02][5]:.5f}; "
          f"AOQ(0.05) CSP={curves[0.05][2]:.5f} "
          f"fixed10%={curves[0.05][5]:.5f}; "
          f"AFI(0.05)={curves[0.05][1]:.4f}")
    print("D cap designs: " + "; ".join(
        f"{c}/f={v[0]:.4g}/i={v[1]}"
        for c, v in sens_cap.items()))
    print("D burden designs: " + "; ".join(
        f"{b}/f={v[0]:.4g}/i={v[1]}"
        for b, v in sens_burden.items()))
    print(f"E AOQL designed={aoqls[(110, 0.1)][1]:.5f} "
          f"at p={aoqls[(110, 0.1)][0]:.4f}; "
          f"i=50 f=0.1 AOQL={aoqls[(50, 0.1)][1]:.5f}")
    print(f"F p=0.005 T100={dyn[0.005][0]:.1f} "
          f"Ts={dyn[0.005][1]:.1f} cycle={dyn[0.005][2]:.1f}; "
          f"p=0.02 T100={dyn[0.02][0]:.1f} "
          f"Ts={dyn[0.02][1]:.1f}")
    print(f"G het pb=0.05 w=0.1 mu={het[(0.05, 0.1)][0]:.4f} "
          f"E[AOQ]={het[(0.05, 0.1)][2]:.5f} vs homogeneous "
          f"{aoq(110, 0.1, het[(0.05, 0.1)][0]):.5f}; "
          f"E[AFI]={het[(0.05, 0.1)][1]:.4f} vs "
          f"{afi(110, 0.1, het[(0.05, 0.1)][0]):.4f}")
    print(f"H imp p=0.02 e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"vs e=0 {imp[(0.02, 0)][1]:.5f}; "
          f"startup p=0.005 M=500 AFI={start[(0.005, 500)][0]:.4f} "
          f"vs steady {afi(110, 0.1, 0.005):.4f}")
    print(f"MC AFI est={mc_afi:.4f} exact={afi(110, 0.1, p_mc):.4f} "
          f"(SE {mc_afi_se:.4f}); AOQ est={mc_aoq:.5f} "
          f"exact={aoq(110, 0.1, p_mc):.5f} (SE {mc_aoq_se:.5f})")


if __name__ == "__main__":
    main()
