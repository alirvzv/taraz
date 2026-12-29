#!/usr/bin/env python3
"""Independent witness for nelson.m (Nelson's
eight run rules on a standardised Shewhart
chart: exact per-point false-alarm
probabilities, zero-state ARL by Markov chain
or integral-equation collocation, a
96-subgroup synthetic series with one segment
per rule family, a shift sweep, and exact
single-rule and run-length cost choices).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script (scipy.stats.norm and itertools-product
state tuples here, normcdf and base-3 digit
decoding there; the series flags are rebuilt
from the z list with plain Python windows).

Independent cross-checks beyond recomputation:
the Euler zigzag number E14 behind rule N4's
alpha is counted here by Entringer numbers
(the script uses the convolution recurrence);
the trend (N3) and alternating (N4) ARL0
values, which have no finite sign/zone Markov
state, are solved here by Gauss-Legendre
collocation of the integral equation (the
script uses a midpoint grid) and both are
asserted against seeded Monte Carlo waiting
times; the combined per-point false-alarm
probability of all eight rules is estimated
on a 1.5M-point simulated stream with
vectorised flag construction and asserted
below the printed union bound and within
20 percent of it; each closed-form alpha is
asserted against its simulated flag rate on
the same stream; N3/N4 alpha and ARL are
asserted exactly invariant across the shift
sweep, and N7's ARL at delta = 1 above 1e5.

Integers, indices, flags and booleans are
compared exactly, other values to 1e-6
relative (the script prints %.10g), except
quantities derived from the two collocation
ARLs, compared to 2e-3 relative because the
two grids discretise the same integral
equation differently.
"""
import itertools
import math
import os
import sys

import numpy as np
from numpy.polynomial.legendre import leggauss
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

Phi = norm.cdf

Z = [0.4, 0.9, -0.6, -0.2, 1.2, 0.5, -1.1, -0.4,
     0.7, 1.3, -0.8, -0.3, 0.6, 0.1, -1.4, -0.9,
     0.8, 0.3, -0.5, 0.2,
     0.6, 1.1, 0.3, 0.9, -0.2, 1.4, 0.7, 0.5,
     1.2, 0.8, 0.4, 1.6, 0.9, 0.6, -0.3, 1.0,
     0.7, 1.3, 0.5, 0.9,
     -1.2, -0.8, -0.4, 0.1, 0.5, 0.9, 1.3, 1.7,
     -1.4, 1.5, -1.2, 1.4, -1.5, 1.3, -1.4, 1.6,
     -1.3, 1.5, -1.2, 1.4, -1.5, 1.3, -1.4, 1.5,
     0.3, 0.6, -0.2, -0.5, 0.4, 0.7, -0.3, -0.6,
     0.2, 0.5, -0.4, -0.7, 0.3, 0.6, -0.2, -0.5,
     0.4, 0.1,
     1.8, 2.4, 1.2, 2.7, 1.5, 3.6, 2.2, 1.4,
     2.5, 1.9, 2.3, 1.1, 2.6, 0.8]
SEG = [(1, 20), (21, 40), (41, 48), (49, 64),
       (65, 82), (83, 96)]


def euler_zigzag_entringer(n):
    """E_n by Entringer numbers: A[i][k] counts
    alternating permutations of {1..i+1} with
    first element k+1 and pattern down-up-...;
    E_n = sum_k A[n-1][k]."""
    A = [[0] * n for _ in range(n)]
    A[0][0] = 1
    for i in range(1, n):
        for k in range(i + 1):
            A[i][k] = sum(A[i - 1][j]
                          for j in range(i - k, i))
    return sum(A[n - 1])


def point_alpha(k, d):
    if k == 1:
        return (1 - Phi(3 - d)) + Phi(-3 - d)
    if k == 2:
        q = Phi(d)
        return q**9 + (1 - q)**9
    if k == 3:
        return 2 / math.factorial(6)
    if k == 4:
        return (2 * euler_zigzag_entringer(14)
                / math.factorial(14))
    if k == 5:
        pp, pn = 1 - Phi(2 - d), Phi(-2 - d)
        return (3 * pp**2 * (1 - pp) + pp**3
                + 3 * pn**2 * (1 - pn) + pn**3)
    if k == 6:
        pp, pn = 1 - Phi(1 - d), Phi(-1 - d)
        return (5 * pp**4 * (1 - pp) + pp**5
                + 5 * pn**4 * (1 - pn) + pn**5)
    pc = Phi(1 - d) - Phi(-1 - d)
    if k == 7:
        return pc**15
    return (1 - pc)**8


def arl_window(win, need, pp, pn):
    """State = tuple of last win-1 categories in
    {+1, -1, 0}; pre-start points are 0."""
    states = list(itertools.product((1, -1, 0),
                                    repeat=win - 1))
    idx = {s: i for i, s in enumerate(states)}
    P = np.zeros((len(states), len(states)))
    for s in states:
        for c, p in ((1, pp), (-1, pn),
                     (0, 1 - pp - pn)):
            w = s + (c,)
            if (sum(1 for x in w if x == 1) >= need
                    or sum(1 for x in w if x == -1)
                    >= need):
                continue
            P[idx[s], idx[w[1:]]] += p
    E = np.linalg.solve(np.eye(len(states)) - P,
                        np.ones(len(states)))
    return E[idx[tuple([0] * (win - 1))]]


def arl_run(r, q):
    states = [(s, ln) for s in (1, -1)
              for ln in range(1, r)]
    idx = {s: i for i, s in enumerate(states)}
    P = np.zeros((len(states), len(states)))
    for s, ln in states:
        for c, p in ((1, q), (-1, 1 - q)):
            if c == s:
                if ln + 1 >= r:
                    continue
                P[idx[(s, ln)], idx[(s, ln + 1)]] += p
            else:
                P[idx[(s, ln)], idx[(c, 1)]] += p
    E = np.linalg.solve(np.eye(len(states)) - P,
                        np.ones(len(states)))
    return 1 + q * E[idx[(1, 1)]] \
        + (1 - q) * E[idx[(-1, 1)]]


def arl_zone_run(r, p):
    return (1 - p**r) / ((1 - p) * p**r)


def arl_order_gl(kind, need, n_nodes=120):
    """Zero-state ARL of the trend (kind 3) or
    alternating (kind 4) rule by Gauss-Legendre
    collocation of the integral equation for
    G_k(u), the expected remaining points given
    a run of k points, last step up, and
    u = F(last point).  The next point's u' is
    uniform on (0, 1) independent of the past.
    Trend continues for u' > u into G_{k+1} and
    breaks for u' < u into the mirror of G_2;
    alternating continues for u' < u into the
    mirror of G_{k+1} and breaks for u' > u
    into G_2.  Continuing at k = need-1 is the
    signal."""
    x, w = leggauss(n_nodes)
    u = (x + 1) / 2
    w = w / 2
    n = n_nodes
    A = np.where(u[None, :] > u[:, None],
                 w[None, :], 0.0) + np.diag(0.5 * w)
    B = np.where(u[None, :] < u[:, None],
                 w[None, :], 0.0) + np.diag(0.5 * w)
    R = np.eye(n)[::-1]
    BR = B @ R
    K = need - 2
    P = np.zeros((K * n, K * n))
    for ki in range(K):
        rows = slice(ki * n, (ki + 1) * n)
        if kind == 3:
            P[rows, :n] += BR
            if ki < K - 1:
                P[rows, (ki + 1) * n:(ki + 2) * n] += A
        else:
            P[rows, :n] += A
            if ki < K - 1:
                P[rows, (ki + 1) * n:(ki + 2) * n] += BR
    G = np.linalg.solve(np.eye(K * n) - P,
                        np.ones(K * n))
    G2 = G[:n]
    return 2 + float(w @ (u * G2
                          + (1 - u) * (R @ G2)))


def mc_wait(kind, need, reps=40000, seed=7):
    """Seeded Monte Carlo waiting time for the
    trend / alternating rule, vectorised over
    independent streams."""
    rng = np.random.default_rng(seed)
    last = rng.standard_normal(reps)
    run = np.ones(reps, int)
    lastdir = np.zeros(reps, int)
    wait = np.zeros(reps, int)
    active = np.ones(reps, bool)
    t = 1
    while active.any():
        t += 1
        x = rng.standard_normal(reps)
        d = np.sign(x - last).astype(int)
        if kind == 3:
            cont = (d == lastdir) & (lastdir != 0)
        else:
            cont = (d == -lastdir) & (lastdir != 0)
        run = np.where(cont, run + 1, 2)
        hit = active & (run >= need)
        wait = np.where(hit, t, wait)
        active &= ~hit
        lastdir = np.where(active, d, lastdir)
        last = np.where(active, x, last)
    return wait.mean(), wait.std(ddof=1) / np.sqrt(reps)


def mc_combined_alpha(n=1500000, seed=3):
    """Simulated flag rates for all eight rules
    and their union on one long in-control
    stream, flags built vectorially."""
    rng = np.random.default_rng(seed)
    z = rng.standard_normal(n)
    idx = np.arange(n)
    d = np.sign(np.diff(z))

    def run_points(cont):
        last = np.maximum.accumulate(
            np.where(~cont, idx, 0))
        return idx - last + 1

    def order_run(breaks):
        # breaks[i] True at a turning point i:
        # the run ending at i is complete, and
        # the next run restarts at i (length 2
        # at i+1).  Run length in points ending
        # at t counts from the last break
        # strictly before t.
        acc = np.maximum.accumulate(
            np.where(breaks, idx, 0))
        last_before = np.concatenate(([0], acc[:-1]))
        return idx - last_before + 1

    def winsum(b, win):
        c = np.concatenate(([0], np.cumsum(b)))
        out = np.zeros(n, int)
        out[win - 1:] = c[win:] - c[:-win]
        return out

    pos = z > 0
    cont = np.zeros(n, bool)
    cont[1:] = pos[1:] == pos[:-1]
    f2 = run_points(cont) >= 9
    turn = np.zeros(n, bool)
    turn[1:-1] = d[1:] != d[:-1]
    f3 = order_run(turn) >= 6
    flat = np.zeros(n, bool)
    flat[1:-1] = d[1:] == d[:-1]
    f4 = order_run(flat) >= 14
    f1 = np.abs(z) > 3
    f5 = (winsum(z > 2, 3) >= 2) \
        | (winsum(z < -2, 3) >= 2)
    f6 = (winsum(z > 1, 5) >= 4) \
        | (winsum(z < -1, 5) >= 4)
    cont = np.zeros(n, bool)
    cont[1:] = (np.abs(z[1:]) <= 1) \
        & (np.abs(z[:-1]) <= 1)
    f7 = (run_points(cont) >= 15) & (np.abs(z) <= 1)
    cont = np.zeros(n, bool)
    cont[1:] = (np.abs(z[1:]) > 1) \
        & (np.abs(z[:-1]) > 1)
    f8 = (run_points(cont) >= 8) & (np.abs(z) > 1)
    flags = [f1, f2, f3, f4, f5, f6, f7, f8]
    rates = [f[100:].mean() for f in flags]
    combined = np.logical_or.reduce(flags)[100:].mean()
    return rates, combined


def flags_of(z):
    out = []
    for t in range(len(z)):
        f = [False] * 8
        f[0] = abs(z[t]) > 3
        if t >= 8:
            f[1] = all(x > 0 for x in z[t-8:t+1]) \
                or all(x < 0 for x in z[t-8:t+1])
        if t >= 5:
            w = z[t-5:t+1]
            dd = [w[i + 1] - w[i] for i in range(5)]
            f[2] = all(x > 0 for x in dd) \
                or all(x < 0 for x in dd)
        if t >= 13:
            w = z[t-13:t+1]
            dd = [w[i + 1] - w[i] for i in range(13)]
            f[3] = (all(dd[i] > 0
                        for i in range(0, 13, 2))
                    and all(dd[i] < 0
                            for i in range(1, 13, 2))) \
                or (all(dd[i] < 0
                        for i in range(0, 13, 2))
                    and all(dd[i] > 0
                            for i in range(1, 13, 2)))
        if t >= 2:
            w = z[t-2:t+1]
            f[4] = sum(x > 2 for x in w) >= 2 \
                or sum(x < -2 for x in w) >= 2
        if t >= 4:
            w = z[t-4:t+1]
            f[5] = sum(x > 1 for x in w) >= 4 \
                or sum(x < -1 for x in w) >= 4
        if t >= 14:
            f[6] = all(abs(x) <= 1
                       for x in z[t-14:t+1])
        if t >= 7:
            f[7] = all(abs(x) > 1
                       for x in z[t-7:t+1])
        out.append(f)
    return out


def main():
    arl3 = arl_order_gl(3, 6)
    arl4 = arl_order_gl(4, 14)

    def rule_arl(k, d):
        if k == 1:
            return 1 / point_alpha(1, d)
        if k == 2:
            return arl_run(9, Phi(d))
        if k == 3:
            return arl3
        if k == 4:
            return arl4
        if k == 5:
            return arl_window(3, 2, 1 - Phi(2 - d),
                              Phi(-2 - d))
        if k == 6:
            return arl_window(5, 4, 1 - Phi(1 - d),
                              Phi(-1 - d))
        pc = Phi(1 - d) - Phi(-1 - d)
        if k == 7:
            return arl_zone_run(15, pc)
        return arl_zone_run(8, 1 - pc)

    alpha = [point_alpha(k, 0) for k in range(1, 9)]
    arl0 = [rule_arl(k, 0) for k in range(1, 9)]
    union = sum(alpha)

    # Independent cross-checks (not printed by
    # the script; asserted here).
    assert euler_zigzag_entringer(14) == 199360981
    for kind, need, val in ((3, 6, arl3), (4, 14, arl4)):
        mean, se = mc_wait(kind, need)
        assert abs(mean - val) < 4 * se + 2, \
            (kind, mean, se, val)
    rates, combined = mc_combined_alpha()
    for k in range(8):
        assert abs(rates[k] - alpha[k]) \
            < 0.12 * alpha[k] + 2e-4, \
            (k + 1, rates[k], alpha[k])
    assert combined < union < 1.2 * combined, \
        (combined, union)
    for k in (3, 4):
        assert point_alpha(k, 2) == point_alpha(k, 0)
        assert rule_arl(k, 2) == rule_arl(k, 0)
    assert rule_arl(7, 1) > 1e5
    assert abs(arl0[1] - 511) < 1e-9

    F = flags_of(Z)
    first = [next(t + 1 for t in range(96) if F[t][k])
             for k in range(8)]
    counts = [sum(1 for t in range(96) if F[t][k])
              for k in range(8)]
    any_f = [any(F[t]) for t in range(96)]
    first.append(next(t + 1 for t in range(96)
                      if any_f[t]))
    counts.append(sum(any_f))
    assert first == [88, 34, 46, 60, 86, 86, 79,
                     54, 34], first
    assert not any(any_f[:20])
    assert sum(1 for t in range(20, 40)
               if any_f[t]) == 1 and F[33][1]

    with open(os.path.join(HERE, "nelson.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False, rel=1e-6):
        nonlocal cursor, checks
        value = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert value == expected, \
                (cursor, value, expected)
        else:
            tol = rel * max(1.0, abs(expected))
            assert abs(value - expected) <= tol, \
                (cursor, value, expected)

    def take_row(row, exact_cols=(), rel=1e-6):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols), rel=rel)

    pc = Phi(1) - Phi(-1)
    take_row([96, 20, 40, 48, 64, 82, pc, 1 - pc,
              1 - Phi(2), 1 - Phi(3), 199360981,
              math.factorial(14)],
             exact_cols=(0, 1, 2, 3, 4, 5, 10, 11))
    for k in range(8):
        rel = 2e-3 if k in (2, 3) else 1e-6
        take(k + 1, exact=True)
        take(alpha[k])
        take(1 / alpha[k])
        take(arl0[k], rel=rel)
        take(alpha[k] * arl0[k], rel=rel)
        take(1000 / arl0[k], rel=rel)
    take_row([union, union / alpha[0], 1 / union])

    for t in range(96):
        take_row([t + 1, Z[t]]
                 + [1 if f else 0 for f in F[t]]
                 + [1 if any_f[t] else 0],
                 exact_cols=(0, 2, 3, 4, 5, 6, 7, 8, 9,
                             10))
    for v in first:
        take(v, exact=True)
    for v in counts:
        take(v, exact=True)
    for a, b in SEG:
        take_row([a, b, sum(Z[a-1:b]) / (b - a + 1)]
                 + [sum(1 for t in range(a - 1, b)
                        if F[t][k]) for k in range(8)]
                 + [sum(any_f[a-1:b])],
                 exact_cols=(0, 1, 3, 4, 5, 6, 7, 8,
                             9, 10, 11))

    for di in range(9):
        d = di / 4
        take(d, exact=True)
        for k in range(1, 9):
            take(point_alpha(k, d))
        for k in range(1, 9):
            take(rule_arl(k, d),
                 rel=2e-3 if k in (3, 4) else 1e-6)

    arl1 = [rule_arl(k, 1) for k in range(1, 9)]
    tot = [400 * 10000 / arl0[k] + 120 * arl1[k]
           for k in range(8)]
    for k in range(8):
        rank = 1 + sum(1 for j in range(8)
                       if tot[j] < tot[k])
        rel = 2e-3 if k in (2, 3) else 1e-6
        take(k + 1, exact=True)
        take(400 * 10000 / arl0[k], rel=rel)
        take(120 * arl1[k], rel=rel)
        take(tot[k], rel=rel)
        take(rank, exact=True)
    best_k = int(np.argmin(tot)) + 1
    take(best_k, exact=True)
    take(min(tot))
    for cf in (100, 400, 1600):
        row = [cf * 10000 / arl0[k] + 120 * arl1[k]
               for k in range(8)]
        for k, v in enumerate(row):
            take(v, rel=2e-3 if k in (2, 3) else 1e-6)
        take(cf, exact=True)
        take(int(np.argmin(row)) + 1, exact=True)
        take(min(row))

    q1 = Phi(1)
    rcost = []
    for r in range(5, 15):
        a0 = arl_run(r, 0.5)
        a1 = arl_run(r, q1)
        rcost.append(400 * 10000 / a0 + 120 * a1)
        take_row([r, a0, a1, rcost[-1]],
                 exact_cols=(0,))
    best_r = int(np.argmin(rcost)) + 5
    take(best_r, exact=True)
    take(min(rcost))
    for cf in (100, 1600):
        row = [cf * 10000 / arl_run(r, 0.5)
               + 120 * arl_run(r, q1)
               for r in range(5, 15)]
        for v in row:
            take(v)
        take(cf, exact=True)
        take(int(np.argmin(row)) + 5, exact=True)
        take(min(row))

    expected_bools = [
        first[1] == 34 and first[2] == 46,
        first[7] == 54 and first[3] == 60,
        first[6] == 79 and first[4] == 86
        and first[5] == 86 and first[0] == 88,
        not any(any_f[:20]),
        sum(1 for t in range(20, 40) if F[t][1]) == 1
        and sum(1 for t in range(20, 40)
                if any_f[t]) == 1,
        point_alpha(3, 2) == point_alpha(3, 0)
        and point_alpha(4, 2) == point_alpha(4, 0),
        rule_arl(7, 1) > 1e5,
        union / alpha[0] > 9.5,
        alpha[7] == min(alpha) and arl0[7] == max(arl0),
        alpha[5] == max(alpha) and arl0[5] == min(arl0),
        best_k == 2 and best_r == 12,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (union bound "
          f"{union:.6f} = {union / alpha[0]:.2f}x N1 "
          f"alone against simulated combined alpha "
          f"{combined:.6f}; ARL0 N1 {arl0[0]:.1f} N2 "
          f"{arl0[1]:.1f} N3 {arl3:.1f} N4 {arl4:.1f} "
          f"N5 {arl0[4]:.1f} N6 {arl0[5]:.1f} N7 "
          f"{arl0[6]:.1f} N8 {arl0[7]:.1f}, N3/N4 by "
          f"Gauss-Legendre collocation and Monte "
          f"Carlo, exactly shift-blind, N7 ARL at "
          f"delta=1 {rule_arl(7, 1):.0f}; first "
          f"signals N2 t=34 alone in the small "
          f"shift, N3 t=46, N8 t=54 before N4 t=60, "
          f"N7 t=79, N5/N6 t=86, N1 t=88; single-rule "
          f"cost winner N{best_k} at {min(tot):.0f} "
          f"per 10000 subgroups, exact same-side "
          f"run-length optimum r={best_r} at "
          f"{min(rcost):.0f} against Nelson r=9 at "
          f"{rcost[4]:.0f}; integers, flags and "
          f"booleans exact, other values rel. tol. "
          f"1e-6, collocation-derived 2e-3).")


if __name__ == "__main__":
    main()
