#!/usr/bin/env python3
"""Independent witness for chain937.m
(continuous sampling plan CSP-R: the
normal / tightened / reduced severity
switching of MIL-STD-105D carried into
continuous sampling, the remaining named
scheme of Stephens (1979) after steps
909-933 closed CSP-1/2/3/T, MLP, CSP-V
and CSP-F.  No CSP-R table was in hand:
the switching rule and severity ratios
are the labelled operational formulation
of the step -- each severity a CSP-1
plan, normal (i, f), tightened
(ceil(3i/2), min(1, 2f)), reduced
fraction f/2, promotion one step after
m = ceil(c*i) consecutive conforming
sampled units inside sampling, demotion
one step with return to screening on a
defective found in sampling, reduced
never screening; main design c = 1 at
the design points of steps 909-933).

The .m script evaluates steady AFI from
segment flow-balance rates and the shift
rows from a unit-level transition matrix.
This witness does NOT use the flow rates:
steady AFI/AOQ come from the stationary
distribution of the full unit-level Markov
chain (screening streaks tightened and
normal, sampling counters at the three
severities) wherever the state count is
the designed plan's, and from a generic
segment-chain linear system (five segment
states, stationary distribution solved,
not the script's closed visit rates) for
the design searches; AOQL by scipy bounded
optimisation, every design search repeated
by upward scan from i = 1 with the check
that i - 1 fails the cap.  Shift rows use
the unit chain by vector recursion from
its stationary distribution.  CSP-1 and
MLP comparison rows use stationary linear
systems (steps 909 and 925), not the
script's closed forms.

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo of
whole streams (designed plan, p = 0.01)
against exact AFI and AOQ, both within
4 SE; (2) unit-chain AFI against the
segment-chain AFI at design points, and
AOQ = p(1-AFI) identically on curves;
(3) severity time shares sum to 1, the
reduced share falls and the tightened
screening share rises with p, promotion
probability b = q^m falls with p;
(4) AOQ unimodal on a grid at the
designed plan, AFI -> fR as p -> 0
(reduced sampling forever) and -> 1 at
bad p; (5) the shift response is slow:
after a jump to bad quality the first-100
AOQ exceeds the AOQL cap by a wide margin
(asserted from recomputed values), and
both shift directions converge toward the
new steady state in H; (6) ablation
ordering and the c-ladder tradeoff are
asserted from the recomputed designs, not
assumed.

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

P1, AFIMAX, CAP = 0.005, 0.20, 0.01
FSTD = (0.5, 1 / 3, 0.25, 0.2, 0.1, 0.05, 0.02)
DES = (41, 0.25)           # designed CSP-R i, f

_cache = {}


def sev_params(cl, f, var=1):
    i_t = int(math.ceil(1.5 * cl))
    f_t, f_r = min(1.0, 2 * f), f / 2
    if var == 2:
        i_t = cl
    if var == 3:
        f_t = f_r = f
    return i_t, f_t, f_r


def seg_afi(cl, f, p, c=1.0, var=1):
    """Steady AFI from the five-segment chain
    (scrT, scrN, sampT, sampN, sampR):
    stationary distribution by linear solve,
    segment mean lengths from first-step
    equations.  Not the script's visit rates."""
    key = ("seg", cl, f, p, c, var)
    if key in _cache:
        return _cache[key]
    q = 1 - p
    m = int(math.ceil(c * cl))
    b = q ** m
    i_t, f_t, f_r = sev_params(cl, f, var)
    # transitions between segments
    trans = np.zeros((5, 5))
    trans[0, 2] = 1.0            # scrT -> sampT
    trans[1, 3] = 1.0            # scrN -> sampN
    trans[2, 3] += b             # sampT promote
    trans[2, 0] += 1 - b         # sampT demote
    trans[3, 4] += b             # sampN promote
    trans[3, 0] += 1 - b         # sampN demote
    trans[4, 4] += b             # sampR stays
    trans[4, 1] += 1 - b         # sampR demote
    pi = stationary(trans)
    u_t = (1 - q ** i_t) / (p * q ** i_t)
    u_n = (1 - q ** cl) / (p * q ** cl)
    leng = np.array([u_t, u_n, (1 - b) / (p * f_t),
                     (1 - b) / (p * f),
                     (1 - b) / (p * f_r)])
    insp = np.array([u_t, u_n] + [(1 - b) / p] * 3)
    out = float((pi @ insp) / (pi @ leng))
    _cache[key] = out
    return out


def seg_dyn(cl, f, p):
    """Time shares and event rates of the
    designed plan from the segment chain."""
    q = 1 - p
    b = q ** cl
    i_t, f_t, f_r = sev_params(cl, f)
    trans = np.zeros((5, 5))
    trans[0, 2] = 1.0
    trans[1, 3] = 1.0
    trans[2, 3] += b
    trans[2, 0] += 1 - b
    trans[3, 4] += b
    trans[3, 0] += 1 - b
    trans[4, 4] += b
    trans[4, 1] += 1 - b
    pi = stationary(trans)
    u_t = (1 - q ** i_t) / (p * q ** i_t)
    u_n = (1 - q ** cl) / (p * q ** cl)
    leng = np.array([u_t, u_n, (1 - b) / (p * f_t),
                     (1 - b) / (p * f),
                     (1 - b) / (p * f_r)])
    insp = np.array([u_t, u_n] + [(1 - b) / p] * 3)
    total = pi @ leng
    shares = pi * leng / total
    # segment endings per unit: pi_j / total
    endings = pi / total
    returns = (1 - b) * endings[2:].sum() * 1000
    prom = b * (endings[2] + endings[3]) * 1000
    return float((pi @ insp) / total), shares, \
        float(returns), float(prom)


def unit_chain(cl, f, p, c=1.0):
    """Full unit-level transition matrix and
    inspection-probability vector."""
    key = ("unit", cl, f, p, c)
    if key in _cache:
        return _cache[key]
    q = 1 - p
    m = int(math.ceil(c * cl))
    i_t, f_t, f_r = sev_params(cl, f)
    # states: scrT i_t, scrN cl, sampT m,
    # sampN m, sampR m
    off = [0, i_t, i_t + cl, i_t + cl + m,
           i_t + cl + 2 * m]
    n = i_t + cl + 3 * m
    trans = np.zeros((n, n))
    insp = np.zeros(n)
    for s, ii in ((0, i_t), (1, cl)):
        for cnt in range(ii):
            st = off[s] + cnt
            insp[st] = 1.0
            trans[st, off[s]] += p
            if cnt + 1 < ii:
                trans[st, off[s] + cnt + 1] += q
            else:
                trans[st, off[2 + s]] += q
    fs = (f_t, f, f_r)
    dem = (0, 0, 1)
    prom = (1, 2, 2)
    for s in range(3):
        for cnt in range(m):
            st = off[2 + s] + cnt
            insp[st] = fs[s]
            trans[st, st] += 1 - fs[s]
            trans[st, off[dem[s]]] += fs[s] * p
            if cnt + 1 < m:
                trans[st, off[2 + s] + cnt + 1] += fs[s] * q
            else:
                trans[st, off[2 + prom[s]]] += fs[s] * q
    out = (trans, insp, off)
    _cache[key] = out
    return out


def unit_afi(cl, f, p, c=1.0):
    trans, insp, _ = unit_chain(cl, f, p, c)
    return float(stationary(trans) @ insp)


def shift(pa, pb, horizon):
    """Stationary at pa, then horizon units at
    pb by vector recursion."""
    trans_a, _, _ = unit_chain(DES[0], DES[1], pa)
    trans_b, insp, _ = unit_chain(DES[0], DES[1], pb)
    v = stationary(trans_a)
    ti = te = 0.0
    for _ in range(horizon):
        a = float(v @ insp)
        ti += a
        te += pb * (1 - a)
        v = v @ trans_b
    return ti / horizon, te / horizon


def stationary(trans):
    n = trans.shape[0]
    a = trans.T - np.eye(n)
    a[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    return np.linalg.solve(a, rhs)


def aoq_r(cl, f, p, c=1.0, var=1):
    return p * (1 - seg_afi(cl, f, p, c, var))


def aoql_r(cl, f, c=1.0, var=1):
    key = ("aoqlR", cl, f, c, var)
    if key not in _cache:
        r = minimize_scalar(
            lambda p: -aoq_r(cl, f, p, c, var),
            bounds=(1e-9, 0.25), method="bounded",
            options={"xatol": 1e-11})
        _cache[key] = (r.x, -r.fun)
    return _cache[key]


def design_r(f, cap, c=1.0, var=1):
    cl = 1
    while aoql_r(cl, f, c, var)[1] > cap:
        cl += 1
    pstar, val = aoql_r(cl, f, c, var)
    return cl, pstar, val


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
            for cnt in range(cl):
                s = base + cnt
                trans[s, demote] += fj * p
                trans[s, s] += 1 - fj
                trans[s, s + 1 if cnt < cl - 1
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


def design_1(f, cap):
    cl = 1
    while aoql_steady(cl, f, 1)[1] > cap:
        cl += 1
    pstar, val = aoql_steady(cl, f, 1)
    return cl, pstar, val


def monte_carlo(cl, f, p, streams, units, burn, seed):
    """Whole-stream simulation of the designed
    plan: severity 0/1/2 = T/N/R, screening
    streak or sampling counter per stream."""
    rng = np.random.default_rng(seed)
    i_t, f_t, f_r = sev_params(cl, f)
    m = cl
    fs = np.array([f_t, f, f_r])
    clears = np.array([i_t, cl, cl])
    sev = np.ones(streams, dtype=int)      # normal
    sampling = np.zeros(streams, dtype=bool)
    count = np.zeros(streams, dtype=int)
    insp = np.zeros(streams)
    esc = np.zeros(streams)
    for t in range(units):
        frac = np.where(sampling, fs[sev], 1.0)
        inspected = rng.random(streams) < frac
        defective = rng.random(streams) < p
        if t >= burn:
            insp += inspected
            esc += defective & ~inspected
        found = inspected & defective
        good_insp = inspected & ~defective
        # screening: good extends streak
        enter = (~sampling) & good_insp \
            & (count == clears[sev] - 1)
        # sampling: good sampled extends counter
        promote = sampling & good_insp & (count == m - 1)
        new_sev = sev.copy()
        new_sev = np.where(promote,
                           np.minimum(sev + 1, 2), new_sev)
        new_sev = np.where(found & sampling,
                           np.maximum(sev - 1, 0), new_sev)
        new_sampling = sampling.copy()
        new_sampling = np.where(found & sampling,
                                False, new_sampling)
        new_sampling = np.where(enter, True, new_sampling)
        new_count = count.copy()
        new_count = np.where(good_insp, count + 1, count)
        new_count = np.where(found, 0, new_count)
        new_count = np.where(enter | promote, 0, new_count)
        sev, sampling, count = new_sev, new_sampling, new_count
    kept = units - burn
    afi_runs = insp / kept
    aoq_runs = esc / kept
    return ((afi_runs.mean(),
             afi_runs.std(ddof=1) / math.sqrt(streams)),
            (aoq_runs.mean(),
             aoq_runs.std(ddof=1) / math.sqrt(streams)))


def main():
    with open(os.path.join(HERE, "chain937.m")) as fh:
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
    take_row([P1, AFIMAX, CAP, 13, 1, 0.02, 0.05],
             exact_cols=(3, 4))

    # (A) c ladder, design at f = 0.25, 0.1
    clad = {}
    for c in (0.25, 0.5, 1.0, 2.0, 4.0):
        for f in (0.25, 0.1):
            cl, pstar, val = design_r(f, CAP, c)
            afi1 = seg_afi(cl, f, P1, c)
            feas = 1 if afi1 <= AFIMAX else 0
            row = [c, f, cl, int(math.ceil(c * cl)),
                   val, pstar, afi1,
                   seg_afi(cl, f, 0.02, c),
                   aoq_r(cl, f, 0.05, c), feas]
            clad[(c, f)] = row
            take_row(row, exact_cols=(2, 3, 9))
            assert aoql_r(cl - 1, f, c)[1] > CAP, (c, f, cl)
    checks += 10
    # c tradeoff at f = 0.25 from the designs:
    # larger c, smaller i, worse bad-quality AOQ
    ivals = [clad[(c, 0.25)][2]
             for c in (0.25, 0.5, 1.0, 2.0, 4.0)]
    aq05 = [clad[(c, 0.25)][8]
            for c in (0.25, 0.5, 1.0, 2.0, 4.0)]
    assert all(ivals[j] > ivals[j + 1] for j in range(4))
    assert all(aq05[j] < aq05[j + 1] for j in range(4))
    checks += 2

    # (B) curves, unit chain for CSP-R
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        afi_r = unit_afi(DES[0], DES[1], p)
        row = [p, afi_r, p * (1 - afi_r),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               markov1(60, 0.25, p)[0],
               markov1(60, 0.25, p)[1],
               markov_m(59, 0.5, p)[0],
               markov_m(59, 0.5, p)[1],
               markov_m(126, 0.1, p)[0],
               markov_m(126, 0.1, p)[1]]
        curves[p] = row
        take_row(row)

    # (C) design per f
    per_f = {}
    for f in FSTD:
        cl, pstar, val = design_r(f, CAP)
        afi1 = seg_afi(cl, f, P1)
        feas = 1 if afi1 <= AFIMAX else 0
        i_t, f_t, f_r = sev_params(cl, f)
        row = [f, cl, cl, i_t, f_t, f_r, val, pstar,
               afi1, seg_afi(cl, f, 0.02), feas]
        per_f[f] = row
        take_row(row, exact_cols=(1, 2, 3, 10))
        assert aoql_r(cl - 1, f)[1] > CAP, (f, cl)
    checks += len(FSTD)
    # chosen: smallest i among feasible f
    feas_f = [f for f in FSTD if per_f[f][10]]
    chosen_f = min(feas_f, key=lambda f: per_f[f][1])
    assert (per_f[chosen_f][1], chosen_f) == DES, \
        (chosen_f, per_f[chosen_f][1])
    checks += 1

    # chosen plans comparison
    chosen = {}
    specs = ((13, DES[1], DES[0]),
             (1, 0.1, 110), (1, 0.25, 60),
             (10, 0.5, 59), (10, 0.1, 126))
    for kind, f, cl in specs:
        if kind == 13:
            pstar, val = aoql_r(cl, f)
            afis = [unit_afi(cl, f, p)
                    for p in (P1, 0.02, 0.05)]
        else:
            pstar, val = aoql_steady(cl, f, kind)
            fn = markov1 if kind == 1 else markov_m
            afis = [fn(cl, f, p)[0] for p in (P1, 0.02, 0.05)]
        aoqs = [p * (1 - a)
                for p, a in zip((P1, 0.02, 0.05), afis)]
        feas = 1 if afis[0] <= AFIMAX else 0
        row = [kind, f, cl, val, pstar] + afis + aoqs + [feas]
        chosen[(kind, f)] = row
        take_row(row, exact_cols=(0, 2, 11))

    # (D) sensitivity: AOQL cap at f = 0.25
    caps = {}
    for cap in (0.005, 0.0075, 0.015, 0.02):
        cl, pstar, val = design_r(0.25, cap)
        row = [cap, cl, val, seg_afi(cl, 0.25, P1),
               seg_afi(cl, 0.25, 0.02)]
        caps[cap] = row
        take_row(row, exact_cols=(1,))
        assert aoql_r(cl - 1, 0.25)[1] > cap
    checks += 4
    # burden cap over the stored f-ladder
    burden = {}
    for bmax in (0.10, 0.15, 0.20, 0.25, 0.30):
        cands = [(per_f[f][1], f, per_f[f][8])
                 for f in FSTD if per_f[f][8] <= bmax]
        if cands:
            cl, f, afi1 = min(cands)
            row = [bmax, f, cl, afi1, 1]
        else:
            row = [bmax, 0, 0, 0, 0]
        burden[bmax] = row
        take_row(row, exact_cols=(2, 4))
    # ablation designs at f = 0.25
    abl = {}
    for var in (1, 2, 3, 4):
        if var == 4:
            cl, pstar, val = design_1(0.25, CAP)
            row = [var, cl, val,
                   markov1(cl, 0.25, P1)[0],
                   markov1(cl, 0.25, 0.05)[1]]
        else:
            cl, pstar, val = design_r(0.25, CAP, 1.0, var)
            row = [var, cl, val, seg_afi(cl, 0.25, P1, 1.0, var),
                   aoq_r(cl, 0.25, 0.05, 1.0, var)]
            assert aoql_r(cl - 1, 0.25, 1.0, var)[1] > CAP
        abl[var] = row
        take_row(row, exact_cols=(0, 1))
    checks += 3
    # full switching has the smallest clearance
    # of the four ablations at the same cap
    assert abl[1][1] == min(abl[v][1] for v in abl)
    checks += 1

    # (E) clearance sweep at f = 0.25
    sweep = {}
    for cl in (15, 25, 34, 41, 55, 75):
        pstar, val = aoql_r(cl, 0.25)
        row = [cl, val, pstar, seg_afi(cl, 0.25, P1),
               seg_afi(cl, 0.25, 0.02),
               aoq_r(cl, 0.25, 0.05)]
        sweep[cl] = row
        take_row(row, exact_cols=(0,))

    # (F) severity dynamics, segment chain
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        afi, shares, ret, prom = seg_dyn(DES[0], DES[1], p)
        row = [p, (1 - p) ** DES[0], afi, p * (1 - afi)] \
            + list(shares) + [ret, prom]
        dyn[p] = row
        take_row(row)
        assert abs(sum(shares) - 1) < 1e-12
    checks += 4
    # reduced share falls, tightened screening
    # share rises with p
    red = [dyn[p][8] for p in (0.005, 0.01, 0.02, 0.05)]
    scr_t = [dyn[p][4] for p in (0.005, 0.01, 0.02, 0.05)]
    assert all(red[j] > red[j + 1] for j in range(3))
    assert all(scr_t[j] < scr_t[j + 1] for j in range(3))
    checks += 2

    # (G) quality shift, unit-chain recursion
    shifts = {}
    for pa, pb in ((0.005, 0.05), (0.05, 0.005),
                   (0.005, 0.02), (0.02, 0.005)):
        for horizon in (100, 500, 2000):
            afi_h, aoq_h = shift(pa, pb, horizon)
            afi_s = unit_afi(DES[0], DES[1], pb)
            row = [pa, pb, horizon, afi_h, aoq_h,
                   afi_s, pb * (1 - afi_s)]
            shifts[(pa, pb, horizon)] = row
            take_row(row, exact_cols=(2,))
    # slow response: first-100 escapes after a
    # jump to p = 0.05 far exceed the AOQL cap,
    # and both directions move toward steady
    assert shifts[(0.005, 0.05, 100)][4] > 2 * CAP
    for pa, pb in ((0.005, 0.05), (0.05, 0.005)):
        gaps = [abs(shifts[(pa, pb, h)][4]
                    - shifts[(pa, pb, h)][6])
                for h in (100, 500, 2000)]
        assert gaps[0] > gaps[1] > gaps[2]
    checks += 3

    # (H) imperfect inspection, unit chain at
    # the detected-defective probability
    imp = {}
    for p in (0.005, 0.02):
        for e in (0, 0.02, 0.05, 0.10):
            afi = unit_afi(DES[0], DES[1], p * (1 - e))
            aoq = p * (1 - afi * (1 - e))
            imp[(p, e)] = (afi, aoq)
            take_row([p, e, afi, aoq])
    # quasi-static heterogeneity
    het = {}
    for mu in (0.01, 0.02):
        for d0 in (0, 0.005, 0.01, 0.015):
            d = d0 if mu - d0 >= 0.0005 else mu - 0.0005
            a_lo = unit_afi(DES[0], DES[1], mu - d)
            a_hi = unit_afi(DES[0], DES[1], mu + d)
            afm = (a_lo + a_hi) / 2
            aqm = ((mu - d) * (1 - a_lo)
                   + (mu + d) * (1 - a_hi)) / 2
            a_hom = unit_afi(DES[0], DES[1], mu)
            row = [mu, d, afm, aqm, a_hom, mu * (1 - a_hom)]
            het[(mu, d0)] = row
            take_row(row)

    assert cursor == len(printed), (cursor, len(printed))

    # ---- independent cross-checks ----
    # unit chain against segment chain
    for cl, f, p in ((41, 0.25, 0.005), (41, 0.25, 0.02),
                     (41, 0.25, 0.05), (67, 0.1, 0.01)):
        assert abs(unit_afi(cl, f, p)
                   - seg_afi(cl, f, p)) < 1e-10
    checks += 4
    # AOQ = p(1-AFI) identity on curves
    for p, row in curves.items():
        assert abs(row[2] - p * (1 - row[1])) < 1e-12
    checks += len(curves)
    # Monte Carlo of whole streams
    mc_afi, mc_aoq = monte_carlo(DES[0], DES[1], 0.01,
                                  4000, 22000, 2000, 937)
    exact_afi = unit_afi(DES[0], DES[1], 0.01)
    exact_aoq = 0.01 * (1 - exact_afi)
    assert abs(mc_afi[0] - exact_afi) <= 4 * mc_afi[1], \
        (mc_afi, exact_afi)
    assert abs(mc_aoq[0] - exact_aoq) <= 4 * mc_aoq[1], \
        (mc_aoq, exact_aoq)
    checks += 2
    # limits and unimodality
    assert abs(seg_afi(DES[0], DES[1], 1e-7)
               - DES[1] / 2) < 0.01
    assert seg_afi(DES[0], DES[1], 0.9) > 0.999
    grid = [aoq_r(DES[0], DES[1], p)
            for p in np.arange(0.001, 0.2501, 0.001)]
    peak = int(np.argmax(grid))
    assert all(grid[j] <= grid[j + 1] + 1e-12
               for j in range(peak))
    assert all(grid[j] >= grid[j + 1] - 1e-12
               for j in range(peak, len(grid) - 1))
    checks += 4

    print(f"PASS {checks}/{checks} "
          f"({cursor} printed numbers consumed)")
    print("A c-ladder f=0.25: " + "; ".join(
        f"c={c} i={clad[(c, 0.25)][2]} "
        f"m={clad[(c, 0.25)][3]} "
        f"AFI(p1)={clad[(c, 0.25)][6]:.4f} "
        f"AOQ(0.05)={clad[(c, 0.25)][8]:.5f} "
        f"feas={clad[(c, 0.25)][9]}"
        for c in (0.25, 0.5, 1.0, 2.0, 4.0)))
    print("A c-ladder f=0.1: " + "; ".join(
        f"c={c} i={clad[(c, 0.1)][2]} "
        f"AFI(p1)={clad[(c, 0.1)][6]:.4f} "
        f"AOQ(0.05)={clad[(c, 0.1)][8]:.5f}"
        for c in (0.25, 0.5, 1.0, 2.0, 4.0)))
    print("C f-ladder: " + "; ".join(
        f"f={f:.4g} i={per_f[f][1]} "
        f"AOQL={per_f[f][6]:.5f} "
        f"AFI(p1)={per_f[f][8]:.4f} feas={per_f[f][10]}"
        for f in FSTD))
    ch = chosen[(13, 0.25)]
    c1 = chosen[(1, 0.1)]
    c1s = chosen[(1, 0.25)]
    mlp = chosen[(10, 0.5)]
    mlp1 = chosen[(10, 0.1)]
    print(f"C chosen CSP-R i={ch[2]} f={ch[1]} "
          f"AOQL={ch[3]:.5f} pstar={ch[4]:.5f} "
          f"AFI(p1)={ch[5]:.4f} AFI(0.02)={ch[6]:.4f} "
          f"AFI(0.05)={ch[7]:.4f} AOQ(p1)={ch[8]:.5f} "
          f"AOQ(0.05)={ch[10]:.5f}; CSP-1 909 "
          f"AFI(p1)={c1[5]:.4f} AOQ(0.05)={c1[10]:.5f}; "
          f"CSP-1 f=0.25 i={c1s[2]} AFI(p1)={c1s[5]:.4f} "
          f"feas={c1s[11]} AOQ(0.05)={c1s[10]:.5f}; "
          f"MLP 59 AFI(p1)={mlp[5]:.4f} "
          f"AOQ(0.05)={mlp[10]:.5f}; MLP 126 "
          f"AFI(p1)={mlp1[5]:.4f} AOQ(0.05)={mlp1[10]:.5f}")
    print("D caps f=0.25: " + "; ".join(
        f"cap={c} i={caps[c][1]} AFI(p1)={caps[c][3]:.4f}"
        for c in caps)
        + "; burden: " + "; ".join(
        f"bmax={b} f={burden[b][1]:.4g} "
        f"i={burden[b][2]} exists={burden[b][4]}"
        for b in burden))
    print("D ablation f=0.25: " + "; ".join(
        f"var={v} i={abl[v][1]} AFI(p1)={abl[v][3]:.4f} "
        f"AOQ(0.05)={abl[v][4]:.5f}" for v in abl))
    print("E sweep f=0.25: " + "; ".join(
        f"i={cl} AOQL={sweep[cl][1]:.5f} "
        f"AFI(p1)={sweep[cl][3]:.4f}" for cl in sweep))
    print("F dynamics: " + "; ".join(
        f"p={p} b={dyn[p][1]:.4f} AFI={dyn[p][2]:.4f} "
        f"scrT={dyn[p][4]:.3f} sampR={dyn[p][8]:.3f} "
        f"ret/1000={dyn[p][9]:.2f} prom/1000={dyn[p][10]:.2f}"
        for p in dyn))
    print("G shifts: " + "; ".join(
        f"{pa}->{pb} H={h} AFI={shifts[(pa, pb, h)][3]:.4f} "
        f"AOQ={shifts[(pa, pb, h)][4]:.5f} "
        f"steadyAOQ={shifts[(pa, pb, h)][6]:.5f}"
        for pa, pb, h in ((0.005, 0.05, 100),
                          (0.005, 0.05, 500),
                          (0.005, 0.05, 2000),
                          (0.05, 0.005, 100),
                          (0.05, 0.005, 2000),
                          (0.005, 0.02, 100))))
    print(f"H imp p=0.02: e=0 AOQ={imp[(0.02, 0)][1]:.5f} "
          f"e=0.02 AOQ={imp[(0.02, 0.02)][1]:.5f} "
          f"e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"e=0.10 AOQ={imp[(0.02, 0.10)][1]:.5f}; "
          f"het mu=0.02 d=0.015 AOQmix="
          f"{het[(0.02, 0.015)][3]:.5f} AOQhom="
          f"{het[(0.02, 0.015)][5]:.5f}")
    print(f"MC AFI est={mc_afi[0]:.4f} "
          f"exact={exact_afi:.4f} (SE {mc_afi[1]:.4f}); "
          f"AOQ est={mc_aoq[0]:.5f} "
          f"exact={exact_aoq:.5f} (SE {mc_aoq[1]:.5f})")


if __name__ == "__main__":
    main()
