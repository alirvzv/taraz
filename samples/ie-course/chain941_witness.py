#!/usr/bin/env python3
"""Independent witness for chain941.m
(continuous sampling with a screening
suspension limit S: the discontinuation
rule of MIL-STD-1235C, the mechanism
steps 909-937 had not closed -- CSP-M
is the multiple-fraction family of
step 925 (MLP) and CSP-A the
fixed-interval family of step 933
(CSP-F), so neither is new.  No table
for S was in hand: S = ceil(r*i) with
main ratio r = 2 is the labelled
operational formulation of the step,
at the design points of steps
909-937.  A screening episode that
inspects S units without i consecutive
conforming units is suspended,
corrective action is taken, and
screening restarts with streak zero;
the steady formulas credit corrective
action with no improvement in p).

The .m script evaluates steady AFI from
the no-run probability recurrence
s_t = s_{t-1} - p*q^i*s_{t-i-1} and
episode renewal.  This witness does
NOT use that recurrence: clearance
probability and mean episode length
come from the streak-distribution
dynamic program (distribution over the
current conforming streak, stepped unit
by unit), steady AFI/AOQ and
suspensions per 1000 for the designed
plan from the stationary distribution
of the full unit-level Markov chain
(episode elapsed time and streak, plus
sampling), AOQL by scipy bounded
optimisation, every design search
repeated by upward scan from i = 1
with the check that i - 1 fails the
cap.  CSP-1, CSP-R and MLP comparison
rows use stationary linear systems
(steps 909, 937 and 925), not the
script's closed forms.

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo
of whole streams (designed plan,
p = 0.01) against exact AFI, AOQ and
suspensions per 1000, each within
4 SE; (2) unit-chain AFI and
suspension rate against the
streak-DP values at design points, and
AOQ = p(1-AFI) identically on curves;
(3) the r-ladder tradeoff and the
S-sweep ordering asserted from the
recomputed designs, not assumed;
(4) AOQ unimodal on a grid at the
designed plan, AFI -> f as p -> 0 and
-> 1 at bad p, and the S = i closed
forms a = q^i and E[T] = i;
(5) ablation: suspension without
streak reset has exactly CSP-1's AFI
and AOQ but a positive suspension
rate, and full suspension at r = 2
designs a smaller i than CSP-1;
(6) downtime leaves AOQ per produced
unit unchanged and throughput falls
in D.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative
(the script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy import sparse
from scipy.optimize import minimize_scalar
from scipy.sparse.linalg import spsolve

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, AFIMAX, CAP = 0.005, 0.20, 0.01
FSTD = (0.5, 1 / 3, 0.25, 0.2, 0.1, 0.05, 0.02)
DES = (98, 0.1, 196)       # designed i, f, S

_cache = {}


def dp_episode(cl, sl, p):
    """Clearance probability and mean
    episode length from the streak
    distribution stepped unit by unit.
    Not the script's s_t recurrence."""
    key = ("dp", cl, sl, p)
    if key in _cache:
        return _cache[key]
    q = 1 - p
    dist = np.zeros(cl)
    dist[0] = 1.0
    cleared = 0.0
    et = 0.0
    total = 1.0
    for _ in range(sl):
        et += total
        inc = dist[cl - 1] * q
        cleared += inc
        nd = np.empty(cl)
        nd[0] = p * total
        nd[1:] = q * dist[:-1]
        dist = nd
        total -= inc
    out = (cleared, et)
    _cache[key] = out
    return out


def stats_sl(cl, f, p, sl):
    """Steady statistics by episode
    renewal over the DP quantities:
    (afi, clearprob, E[T], mean
    screening, cycle, susp/cycle,
    susp/1000)."""
    a, et = dp_episode(cl, sl, p)
    scr = et / a
    cyc = scr + 1 / (p * f)
    susp = (1 - a) / a
    return ((scr + 1 / p) / cyc, a, et, scr,
            cyc, susp, susp / cyc * 1000)


def stats_s(cl, f, p, r):
    return stats_sl(cl, f, p, max(cl, math.ceil(r * cl)))


def afi_s(cl, f, p, r):
    return stats_s(cl, f, p, r)[0]


def aoq_s(cl, f, p, r):
    return p * (1 - afi_s(cl, f, p, r))


def aoql_sl(cl, f, sl):
    key = ("aoqlSl", cl, f, sl)
    if key not in _cache:
        r = minimize_scalar(
            lambda p: -p * (1 - stats_sl(cl, f, p, sl)[0]),
            bounds=(1e-9, 0.25), method="bounded",
            options={"xatol": 1e-11})
        _cache[key] = (r.x, -r.fun)
    return _cache[key]


def aoql_s(cl, f, r):
    return aoql_sl(cl, f, max(cl, math.ceil(r * cl)))


def design_s(f, cap, r):
    cl = 1
    while aoql_s(cl, f, r)[1] > cap:
        cl += 1
    pstar, val = aoql_s(cl, f, r)
    return cl, pstar, val


def unit_chain(cl, f, p, sl):
    """Full unit-level chain: screening
    states (episode elapsed, streak)
    plus one sampling state.  Returns
    (AFI, suspensions per 1000 units)
    from the stationary distribution."""
    key = ("unit", cl, f, p, sl)
    if key in _cache:
        return _cache[key]
    q = 1 - p
    idx = {}
    n = 0
    for e in range(sl):
        for c in range(min(e + 1, cl)):
            idx[(e, c)] = n
            n += 1
    samp = n
    n += 1
    rows, cols, vals = [], [], []
    insp = np.zeros(n)
    susp = np.zeros(n)

    def add(r_, c_, v):
        rows.append(r_)
        cols.append(c_)
        vals.append(v)

    for (e, c), s in idx.items():
        insp[s] = 1.0
        if c + 1 == cl:
            add(s, samp, q)
        elif e + 1 == sl:
            add(s, idx[(0, 0)], q)
            susp[s] += q
        else:
            add(s, idx[(e + 1, c + 1)], q)
        if e + 1 == sl:
            add(s, idx[(0, 0)], p)
            susp[s] += p
        else:
            add(s, idx[(e + 1, 0)], p)
    insp[samp] = f
    add(samp, idx[(0, 0)], f * p)
    add(samp, samp, 1 - f * p)
    trans = sparse.csr_matrix((vals, (rows, cols)),
                              shape=(n, n))
    a_mat = (trans.T - sparse.eye(n)).tolil()
    a_mat[-1, :] = 1.0
    rhs = np.zeros(n)
    rhs[-1] = 1.0
    pi = spsolve(a_mat.tocsc(), rhs)
    out = (float(pi @ insp), float(pi @ susp) * 1000)
    _cache[key] = out
    return out


def susp_no_reset(cl, f, p, sl):
    """Suspensions per 1000 units when
    suspension does not reset the
    streak, from the streak DP run to
    clearance: a suspension falls at
    screening unit k*sl with the
    probability the episode has not
    cleared within k*sl units."""
    q = 1 - p
    dist = np.zeros(cl)
    dist[0] = 1.0
    total = 1.0
    tot = 0.0
    t = 0
    while total > 1e-15 and t < 200 * sl:
        inc = dist[cl - 1] * q
        nd = np.empty(cl)
        nd[0] = p * total
        nd[1:] = q * dist[:-1]
        dist = nd
        total -= inc
        t += 1
        if t % sl == 0:
            tot += total
    u = (1 - q ** cl) / (p * q ** cl)
    return tot / (u + 1 / (p * f)) * 1000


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


def seg_afi_r(cl, f, p):
    """Steady CSP-R AFI, step 937 segment
    chain (five segments, stationary
    distribution solved)."""
    key = (13, cl, f, p)
    if key in _cache:
        return _cache[key]
    q = 1 - p
    b = q ** cl
    i_t = int(math.ceil(1.5 * cl))
    f_t, f_r = min(1.0, 2 * f), f / 2
    trans = np.zeros((5, 5))
    trans[0, 2] = 1.0
    trans[1, 3] = 1.0
    trans[2, 3] += b
    trans[2, 0] += 1 - b
    trans[3, 0] += 1 - b
    trans[3, 4] += b
    trans[4, 4] += b
    trans[4, 1] += 1 - b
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
    if kind == 1:
        fn = lambda p: markov1(cl, f, p)[1]
    elif kind == 13:
        fn = lambda p: p * (1 - seg_afi_r(cl, f, p))
    else:
        fn = lambda p: markov_m(cl, f, p)[1]
    r = minimize_scalar(lambda p: -fn(p),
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


def monte_carlo(cl, f, p, sl, streams, units, burn, seed):
    """Whole-stream simulation of the
    designed plan: screening streak and
    episode elapsed time, or sampling."""
    rng = np.random.default_rng(seed)
    sampling = np.zeros(streams, dtype=bool)
    streak = np.zeros(streams, dtype=int)
    elapsed = np.zeros(streams, dtype=int)
    insp = np.zeros(streams)
    esc = np.zeros(streams)
    susp = np.zeros(streams)
    for t in range(units):
        inspected = sampling & (rng.random(streams) < f) \
            | ~sampling
        defective = rng.random(streams) < p
        if t >= burn:
            insp += inspected
            esc += defective & ~inspected
        found = inspected & defective
        good_insp = inspected & ~defective
        # screening outcomes
        clear = (~sampling) & good_insp \
            & (streak == cl - 1)
        suspend = (~sampling) & ~clear \
            & (elapsed == sl - 1)
        if t >= burn:
            susp += suspend
        new_sampling = sampling.copy()
        new_sampling = np.where(clear, True, new_sampling)
        new_sampling = np.where(found & sampling,
                                False, new_sampling)
        new_streak = streak.copy()
        new_streak = np.where(good_insp & ~sampling,
                              streak + 1, new_streak)
        new_streak = np.where(found & ~sampling,
                              0, new_streak)
        new_streak = np.where(clear | suspend
                              | (found & sampling),
                              0, new_streak)
        new_elapsed = elapsed.copy()
        new_elapsed = np.where(~sampling, elapsed + 1,
                               new_elapsed)
        new_elapsed = np.where(clear | suspend
                               | (found & sampling),
                               0, new_elapsed)
        sampling, streak, elapsed = \
            new_sampling, new_streak, new_elapsed
    kept = units - burn
    out = []
    for arr, scale in ((insp, 1), (esc, 1), (susp, 1000)):
        runs = arr / kept * scale
        out.append((runs.mean(),
                    runs.std(ddof=1) / math.sqrt(streams)))
    return out


def main():
    with open(os.path.join(HERE, "chain941.m")) as fh:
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
    take_row([P1, AFIMAX, CAP, 14, 2, 0.02, 0.05],
             exact_cols=(3, 4))

    # (A) r ladder, design at f = 0.25, 0.1
    rlad = {}
    for r in (1, 1.5, 2, 3, 5, 10):
        for f in (0.25, 0.1):
            cl, pstar, val = design_s(f, CAP, r)
            st = stats_s(cl, f, P1, r)
            feas = 1 if st[0] <= AFIMAX else 0
            row = [r, f, cl, math.ceil(r * cl), val, pstar,
                   st[0], afi_s(cl, f, 0.02, r),
                   aoq_s(cl, f, 0.05, r), st[6], feas]
            rlad[(r, f)] = row
            take_row(row, exact_cols=(2, 3, 10))
            assert aoql_s(cl - 1, f, r)[1] > CAP, (r, f, cl)
    checks += 12
    # r tradeoff at f = 0.1 from the designs:
    # tighter limit, smaller i, more
    # suspensions at good quality
    ivals = [rlad[(r, 0.1)][2]
             for r in (1, 1.5, 2, 3, 5, 10)]
    svals = [rlad[(r, 0.1)][9]
             for r in (1, 1.5, 2, 3, 5, 10)]
    assert all(ivals[j] < ivals[j + 1] for j in range(5))
    assert all(svals[j] > svals[j + 1] for j in range(5))
    checks += 2

    # (B) curves, unit chain for the
    # designed plan
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015, 0.02,
              0.03, 0.05, 0.08, 0.10, 0.15, 0.20):
        afi_d = unit_chain(DES[0], DES[1], p, DES[2])[0]
        afi_r = seg_afi_r(41, 0.25, p)
        row = [p, afi_d, p * (1 - afi_d),
               markov1(110, 0.1, p)[0],
               markov1(110, 0.1, p)[1],
               afi_r, p * (1 - afi_r),
               markov_m(59, 0.5, p)[0],
               markov_m(59, 0.5, p)[1],
               markov_m(126, 0.1, p)[0],
               markov_m(126, 0.1, p)[1]]
        curves[p] = row
        take_row(row)

    # (C) design per f at r = 2
    per_f = {}
    for f in FSTD:
        cl, pstar, val = design_s(f, CAP, 2)
        st = stats_s(cl, f, P1, 2)
        feas = 1 if st[0] <= AFIMAX else 0
        row = [f, cl, 2 * cl, val, pstar, st[0],
               afi_s(cl, f, 0.02, 2), st[6], st[1], feas]
        per_f[f] = row
        take_row(row, exact_cols=(1, 2, 9))
        assert aoql_s(cl - 1, f, 2)[1] > CAP, (f, cl)
    checks += len(FSTD)
    # chosen: smallest i among feasible f
    feas_f = [f for f in FSTD if per_f[f][9]]
    chosen_f = min(feas_f, key=lambda f: per_f[f][1])
    assert (per_f[chosen_f][1], chosen_f,
            per_f[chosen_f][2]) == DES, \
        (chosen_f, per_f[chosen_f][1])
    checks += 1

    # chosen plans comparison
    chosen = {}
    specs = ((14, DES[1], DES[0], DES[2]),
             (1, 0.1, 110, 0), (13, 0.25, 41, 0),
             (10, 0.5, 59, 0), (10, 0.1, 126, 0))
    for kind, f, cl, sl in specs:
        if kind == 14:
            pstar, val = aoql_sl(cl, f, sl)
            afis = [unit_chain(cl, f, p, sl)[0]
                    for p in (P1, 0.02, 0.05)]
        else:
            pstar, val = aoql_steady(cl, f, kind)
            if kind == 1:
                afis = [markov1(cl, f, p)[0]
                        for p in (P1, 0.02, 0.05)]
            elif kind == 13:
                afis = [seg_afi_r(cl, f, p)
                        for p in (P1, 0.02, 0.05)]
            else:
                afis = [markov_m(cl, f, p)[0]
                        for p in (P1, 0.02, 0.05)]
        aoqs = [p * (1 - a)
                for p, a in zip((P1, 0.02, 0.05), afis)]
        feas = 1 if afis[0] <= AFIMAX else 0
        row = [kind, f, cl, sl, val, pstar] + afis + aoqs \
            + [feas]
        chosen[(kind, f)] = row
        take_row(row, exact_cols=(0, 2, 3, 12))

    # (D) sensitivity: AOQL cap at f = 0.1
    caps = {}
    for cap in (0.005, 0.0075, 0.015, 0.02):
        cl, pstar, val = design_s(0.1, cap, 2)
        row = [cap, cl, val, afi_s(cl, 0.1, P1, 2),
               afi_s(cl, 0.1, 0.02, 2)]
        caps[cap] = row
        take_row(row, exact_cols=(1,))
        assert aoql_s(cl - 1, 0.1, 2)[1] > cap
    checks += 4
    # burden cap over the stored f-ladder
    burden = {}
    for bmax in (0.10, 0.15, 0.20, 0.25, 0.30):
        cands = [(per_f[f][1], f, per_f[f][5])
                 for f in FSTD if per_f[f][5] <= bmax]
        if cands:
            cl, f, afi1 = min(cands)
            row = [bmax, f, cl, afi1, 1]
        else:
            row = [bmax, 0, 0, 0, 0]
        burden[bmax] = row
        take_row(row, exact_cols=(2, 4))
    # ablation designs at f = 0.1
    abl = {}
    for var in (1, 2, 3, 4):
        if var == 1:
            cl, pstar, val = design_s(0.1, CAP, 2)
            st = stats_s(cl, 0.1, P1, 2)
            row = [var, cl, 2 * cl, val, st[0],
                   aoq_s(cl, 0.1, 0.05, 2), st[6]]
            assert aoql_s(cl - 1, 0.1, 2)[1] > CAP
        elif var == 2:
            cl, pstar, val = design_s(0.1, CAP, 1)
            st = stats_s(cl, 0.1, P1, 1)
            row = [var, cl, cl, val, st[0],
                   aoq_s(cl, 0.1, 0.05, 1), st[6]]
            assert aoql_s(cl - 1, 0.1, 1)[1] > CAP
        elif var == 3:
            cl, pstar, val = design_1(0.1, CAP)
            row = [var, cl, 0, val,
                   markov1(cl, 0.1, P1)[0],
                   markov1(cl, 0.1, 0.05)[1], 0]
        else:
            cl, pstar, val = design_1(0.1, CAP)
            row = [var, cl, 2 * cl, val,
                   markov1(cl, 0.1, P1)[0],
                   markov1(cl, 0.1, 0.05)[1],
                   susp_no_reset(cl, 0.1, P1, 2 * cl)]
        abl[var] = row
        take_row(row, exact_cols=(0, 1, 2))
    checks += 2
    # full suspension designs a smaller i
    # than CSP-1; no-reset keeps CSP-1's
    # numbers exactly but suspends
    assert abl[1][1] < abl[3][1]
    assert abl[4][4] == abl[3][4] and abl[4][5] == abl[3][5]
    assert abl[4][6] > 0
    checks += 3

    # (E) limit sweep at designed i, f
    sweep = {}
    for sl in (98, 120, 150, 196, 250, 350, 600):
        pstar, val = aoql_sl(DES[0], DES[1], sl)
        st = stats_sl(DES[0], DES[1], P1, sl)
        st2 = stats_sl(DES[0], DES[1], 0.02, sl)
        row = [sl, val, pstar, st[0], st2[0],
               0.05 * (1 - stats_sl(DES[0], DES[1],
                                    0.05, sl)[0]),
               st[6], st[1], st2[6]]
        sweep[sl] = row
        take_row(row, exact_cols=(0,))
    # tighter limit: lower AOQL and AFI
    # at p1 is not claimed; suspensions
    # rise and clearance falls
    sls = (98, 120, 150, 196, 250, 350, 600)
    assert all(sweep[sls[j]][1] < sweep[sls[j + 1]][1]
               for j in range(6))
    assert all(sweep[sls[j]][6] > sweep[sls[j + 1]][6]
               for j in range(6))
    assert all(sweep[sls[j]][7] < sweep[sls[j + 1]][7]
               for j in range(6))
    checks += 3

    # (F) episode dynamics, unit chain
    # for AFI and suspension rate
    dyn = {}
    for p in (0.005, 0.01, 0.02, 0.05):
        st = stats_s(DES[0], DES[1], p, 2)
        afi_u, susp_u = unit_chain(DES[0], DES[1], p, DES[2])
        row = [p, afi_u, p * (1 - afi_u), st[1], st[2],
               st[3] / st[4], 1 - st[3] / st[4],
               st[5], susp_u, st[4]]
        dyn[p] = row
        take_row(row)
        assert abs(row[5] + row[6] - 1) < 1e-12
    checks += 4
    # clearance falls, suspensions rise
    # with p
    clr = [dyn[p][3] for p in (0.005, 0.01, 0.02, 0.05)]
    sus = [dyn[p][8] for p in (0.005, 0.01, 0.02, 0.05)]
    assert all(clr[j] > clr[j + 1] for j in range(3))
    assert all(sus[j] < sus[j + 1] for j in range(3))
    checks += 2

    # (G) downtime
    down = {}
    for p in (0.005, 0.02, 0.05):
        st = stats_s(DES[0], DES[1], p, 2)
        for dd in (0, 50, 200, 1000):
            cal = st[4] + st[5] * dd
            insp = st[3] + 1 / p
            row = [p, dd, insp / cal, p * (1 - st[0]),
                   st[4] / cal, st[6]]
            down[(p, dd)] = row
            take_row(row, exact_cols=(1,))
    # AOQ unchanged in D, throughput
    # falls in D at every p
    for p in (0.005, 0.02, 0.05):
        aoqs = [down[(p, dd)][3] for dd in (0, 50, 200, 1000)]
        thr = [down[(p, dd)][4] for dd in (0, 50, 200, 1000)]
        assert max(aoqs) - min(aoqs) < 1e-15
        assert all(thr[j] > thr[j + 1] for j in range(3))
    checks += 6

    # (H) imperfect inspection, unit
    # chain at the detected-defective
    # probability
    imp = {}
    for p in (0.005, 0.02):
        for e in (0, 0.02, 0.05, 0.10):
            afi = unit_chain(DES[0], DES[1],
                             p * (1 - e), DES[2])[0]
            aoq = p * (1 - afi * (1 - e))
            imp[(p, e)] = (afi, aoq)
            take_row([p, e, afi, aoq])
    # quasi-static heterogeneity
    het = {}
    for mu in (0.01, 0.02):
        for d0 in (0, 0.005, 0.01, 0.015):
            d = d0 if mu - d0 >= 0.0005 else mu - 0.0005
            a_lo = unit_chain(DES[0], DES[1], mu - d,
                              DES[2])[0]
            a_hi = unit_chain(DES[0], DES[1], mu + d,
                              DES[2])[0]
            afm = (a_lo + a_hi) / 2
            aqm = ((mu - d) * (1 - a_lo)
                   + (mu + d) * (1 - a_hi)) / 2
            a_hom = unit_chain(DES[0], DES[1], mu,
                               DES[2])[0]
            row = [mu, d, afm, aqm, a_hom, mu * (1 - a_hom)]
            het[(mu, d0)] = row
            take_row(row)

    assert cursor == len(printed), (cursor, len(printed))

    # ---- independent cross-checks ----
    # unit chain against streak DP
    for cl, f, p, sl in ((98, 0.1, 0.005, 196),
                         (98, 0.1, 0.02, 196),
                         (98, 0.1, 0.05, 196),
                         (54, 0.25, 0.01, 108)):
        afi_u, susp_u = unit_chain(cl, f, p, sl)
        st = stats_sl(cl, f, p, sl)
        assert abs(afi_u - st[0]) < 1e-10
        assert abs(susp_u - st[6]) < 1e-8
    checks += 8
    # AOQ = p(1-AFI) identity on curves
    for p, row in curves.items():
        assert abs(row[2] - p * (1 - row[1])) < 1e-12
    checks += len(curves)
    # S = i closed forms
    a_dp, et_dp = dp_episode(98, 98, 0.02)
    assert abs(a_dp - 0.98 ** 98) < 1e-12
    assert abs(et_dp - 98) < 1e-9
    checks += 2
    # Monte Carlo of whole streams
    mc = monte_carlo(DES[0], DES[1], 0.01, DES[2],
                     4000, 22000, 2000, 941)
    exact = stats_s(DES[0], DES[1], 0.01, 2)
    exact_vals = (exact[0], 0.01 * (1 - exact[0]), exact[6])
    for (est, se), ex in zip(mc, exact_vals):
        assert abs(est - ex) <= 4 * se, (est, se, ex)
    checks += 3
    # limits and unimodality
    assert abs(afi_s(DES[0], DES[1], 1e-7, 2)
               - DES[1]) < 0.01
    assert afi_s(DES[0], DES[1], 0.9, 2) > 0.999
    grid = [aoq_s(DES[0], DES[1], p, 2)
            for p in np.arange(0.001, 0.2501, 0.001)]
    peak = int(np.argmax(grid))
    assert all(grid[j] <= grid[j + 1] + 1e-12
               for j in range(peak))
    assert all(grid[j] >= grid[j + 1] - 1e-12
               for j in range(peak, len(grid) - 1))
    checks += 4

    print(f"PASS {checks}/{checks} "
          f"({cursor} printed numbers consumed)")
    print("A r-ladder f=0.1: " + "; ".join(
        f"r={r} i={rlad[(r, 0.1)][2]} "
        f"S={rlad[(r, 0.1)][3]} "
        f"AFI(p1)={rlad[(r, 0.1)][6]:.4f} "
        f"AOQ(0.05)={rlad[(r, 0.1)][8]:.5f} "
        f"susp1000(p1)={rlad[(r, 0.1)][9]:.4f}"
        for r in (1, 1.5, 2, 3, 5, 10)))
    print("A r-ladder f=0.25: " + "; ".join(
        f"r={r} i={rlad[(r, 0.25)][2]} "
        f"AFI(p1)={rlad[(r, 0.25)][6]:.4f} "
        f"AOQ(0.05)={rlad[(r, 0.25)][8]:.5f} "
        f"susp1000(p1)={rlad[(r, 0.25)][9]:.4f} "
        f"feas={rlad[(r, 0.25)][10]}"
        for r in (1, 1.5, 2, 3, 5, 10)))
    print("C f-ladder: " + "; ".join(
        f"f={f:.4g} i={per_f[f][1]} S={per_f[f][2]} "
        f"AOQL={per_f[f][3]:.5f} "
        f"AFI(p1)={per_f[f][5]:.4f} "
        f"susp1000(p1)={per_f[f][7]:.4f} "
        f"clear={per_f[f][8]:.4f} feas={per_f[f][9]}"
        for f in FSTD))
    ch = chosen[(14, 0.1)]
    c1 = chosen[(1, 0.1)]
    cr = chosen[(13, 0.25)]
    mlp = chosen[(10, 0.5)]
    mlp1 = chosen[(10, 0.1)]
    print(f"C chosen i={ch[2]} f={ch[1]} S={ch[3]} "
          f"AOQL={ch[4]:.5f} pstar={ch[5]:.5f} "
          f"AFI(p1)={ch[6]:.4f} AFI(0.02)={ch[7]:.4f} "
          f"AFI(0.05)={ch[8]:.4f} AOQ(p1)={ch[9]:.5f} "
          f"AOQ(0.02)={ch[10]:.5f} AOQ(0.05)={ch[11]:.5f}; "
          f"CSP-1 909 i={c1[2]} AFI(p1)={c1[6]:.4f} "
          f"AOQ(0.05)={c1[11]:.5f}; CSP-R 937 "
          f"AFI(p1)={cr[6]:.4f} AOQ(0.05)={cr[11]:.5f}; "
          f"MLP 59 AFI(p1)={mlp[6]:.4f} "
          f"AOQ(0.05)={mlp[11]:.5f}; MLP 126 "
          f"AFI(p1)={mlp1[6]:.4f} AOQ(0.05)={mlp1[11]:.5f}")
    print("D caps f=0.1: " + "; ".join(
        f"cap={c} i={caps[c][1]} AFI(p1)={caps[c][3]:.4f}"
        for c in caps)
        + "; burden: " + "; ".join(
        f"bmax={b} f={burden[b][1]:.4g} "
        f"i={burden[b][2]} exists={burden[b][4]}"
        for b in burden))
    print("D ablation f=0.1: " + "; ".join(
        f"var={v} i={abl[v][1]} S={abl[v][2]} "
        f"AFI(p1)={abl[v][4]:.4f} "
        f"AOQ(0.05)={abl[v][5]:.5f} "
        f"susp1000(p1)={abl[v][6]:.4f}" for v in abl))
    print("E sweep: " + "; ".join(
        f"S={sl} AOQL={sweep[sl][1]:.5f} "
        f"AFI(p1)={sweep[sl][3]:.4f} "
        f"AOQ(0.05)={sweep[sl][5]:.5f} "
        f"susp1000(p1)={sweep[sl][6]:.4f} "
        f"clear(p1)={sweep[sl][7]:.4f} "
        f"susp1000(0.02)={sweep[sl][8]:.3f}"
        for sl in sweep))
    print("F dynamics: " + "; ".join(
        f"p={p} AFI={dyn[p][1]:.4f} "
        f"clear={dyn[p][3]:.4f} ET={dyn[p][4]:.1f} "
        f"scrshare={dyn[p][5]:.3f} "
        f"susp/cycle={dyn[p][7]:.4f} "
        f"susp1000={dyn[p][8]:.3f} cycle={dyn[p][9]:.0f}"
        for p in dyn))
    print("G downtime: " + "; ".join(
        f"p={p} D={dd} calAFI={down[(p, dd)][2]:.4f} "
        f"thr={down[(p, dd)][4]:.4f}"
        for p, dd in ((0.005, 200), (0.005, 1000),
                      (0.02, 200), (0.02, 1000),
                      (0.05, 50), (0.05, 200),
                      (0.05, 1000))))
    print(f"H imp p=0.02: e=0 AOQ={imp[(0.02, 0)][1]:.5f} "
          f"e=0.02 AOQ={imp[(0.02, 0.02)][1]:.5f} "
          f"e=0.05 AOQ={imp[(0.02, 0.05)][1]:.5f} "
          f"e=0.10 AOQ={imp[(0.02, 0.10)][1]:.5f}; "
          f"het mu=0.02 d=0.015 AOQmix="
          f"{het[(0.02, 0.015)][3]:.5f} AOQhom="
          f"{het[(0.02, 0.015)][5]:.5f}")
    print(f"MC AFI est={mc[0][0]:.4f} "
          f"exact={exact_vals[0]:.4f} (SE {mc[0][1]:.4f}); "
          f"AOQ est={mc[1][0]:.5f} "
          f"exact={exact_vals[1]:.5f} (SE {mc[1][1]:.5f}); "
          f"susp1000 est={mc[2][0]:.3f} "
          f"exact={exact_vals[2]:.3f} (SE {mc[2][1]:.3f})")


if __name__ == "__main__":
    main()
