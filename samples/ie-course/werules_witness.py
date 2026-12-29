#!/usr/bin/env python3
"""Independent witness for werules.m (Western
Electric run rules R1-R4 on a standardised
Shewhart chart: closed-form per-point
false-alarm probabilities, zero-state ARL by
Markov chain, an 80-subgroup synthetic series
with a small then a large shift, shift /
limit-width / subgroup-size sweeps, and a
single-rule false-alarm versus delay cost
choice).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script (scipy.stats.norm and itertools-product
state tuples here, normcdf and base-3 digit
decoding there; the series flags are rebuilt
from the z list with plain Python windows).

Beyond recomputation, the combined per-point
false-alarm probability of all four rules is
computed EXACTLY by enumerating all 8**8
zone-category histories of the last eight
points with their normal probabilities: the
four closed-form alphas and the union bound
printed by the script are asserted against
that enumeration (each alpha reproduced, the
bound above the exact combined value and
within 5 percent of it).  ARL is asserted
strictly decreasing in the shift for every
rule, R2's alpha-above-R1 yet ARL0-above-R1
clustering inversion is asserted, and the
headline series claims (R4 first at t = 37
and alone in the small-shift segment, R2/R3
at 48, R1 at 52, the t = 78 spike firing R1
only) are asserted independently.

Integers, indices, zones, flags and booleans
are compared exactly, other values to 1e-6
relative (the script prints %.10g).
"""
import itertools
import os
import sys

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

Phi = norm.cdf

Z = [0.4, -0.7, 1.2, -0.3, 0.9, -1.4, 0.2, 0.6,
     -0.9, 1.5, -0.5, 0.1, -1.1, 0.8, -0.2, 1.0,
     -0.6, 0.3, -1.6, 0.7, -0.4, 1.3, -0.8, 0.5,
     0.6, 1.1, 0.3, 0.9, -0.2, 1.4, 0.7, 0.5,
     1.2, 0.8, 0.4, 1.6, 0.9, 0.6, -0.3, 1.0,
     0.7, 1.3, 0.5, 0.9,
     1.8, 2.3, 1.2, 2.6, 1.5, 0.9, 2.1, 3.4,
     1.7, 2.4, 1.1, 2.8, 1.9, 1.3, 2.2, 0.8,
     -0.4, -1.2, 0.3, -0.8, -1.5, -0.6, 0.2, -1.0,
     -0.3, -1.8, -0.7, 0.4,
     0.9, 1.4, -2.9, 0.6, -0.5, 3.8, 0.2, -0.9]
SEG = [(1, 24), (25, 44), (45, 60), (61, 72), (73, 80)]


def point_alpha(k, d):
    if k == 1:
        return (1 - Phi(3 - d)) + Phi(-3 - d)
    if k == 2:
        pp, pn = 1 - Phi(2 - d), Phi(-2 - d)
        return (3 * pp**2 * (1 - pp) + pp**3
                + 3 * pn**2 * (1 - pn) + pn**3)
    if k == 3:
        pp, pn = 1 - Phi(1 - d), Phi(-1 - d)
        return (5 * pp**4 * (1 - pp) + pp**5
                + 5 * pn**4 * (1 - pn) + pn**5)
    q = Phi(d)
    return q**8 + (1 - q)**8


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


def rule_arl(k, d):
    if k == 1:
        return 1 / point_alpha(1, d)
    if k == 2:
        return arl_window(3, 2, 1 - Phi(2 - d),
                          Phi(-2 - d))
    if k == 3:
        return arl_window(5, 4, 1 - Phi(1 - d),
                          Phi(-1 - d))
    return arl_run(8, Phi(d))


def flags_of(z):
    out = []
    for t in range(len(z)):
        r1 = abs(z[t]) > 3
        r2 = t >= 2 and (
            sum(1 for x in z[t-2:t+1] if x > 2) >= 2
            or sum(1 for x in z[t-2:t+1] if x < -2) >= 2)
        r3 = t >= 4 and (
            sum(1 for x in z[t-4:t+1] if x > 1) >= 4
            or sum(1 for x in z[t-4:t+1] if x < -1) >= 4)
        r4 = t >= 7 and (all(x > 0 for x in z[t-7:t+1])
                         or all(x < 0
                                for x in z[t-7:t+1]))
        out.append((r1, r2, r3, r4))
    return out


def exact_combined_alpha():
    """Enumerate all 8**8 histories of the last
    eight points.  Category = (sign, zone) with
    zone 0 = C, 1 = B or beyond, 2 = A or
    beyond, 3 = beyond 3 sigma."""
    cats = [(1, 3), (1, 2), (1, 1), (1, 0),
            (-1, 0), (-1, 1), (-1, 2), (-1, 3)]
    probs = np.array([1 - Phi(3), Phi(3) - Phi(2),
                      Phi(2) - Phi(1), Phi(1) - 0.5,
                      0.5 - Phi(-1), Phi(-1) - Phi(-2),
                      Phi(-2) - Phi(-3), Phi(-3)])
    sign_of = np.array([c[0] for c in cats])
    zone_of = np.array([c[1] for c in cats])
    totals = np.zeros(5)
    chunk = 1 << 20
    for lo in range(0, 8**8, chunk):
        idx = np.arange(lo, min(lo + chunk, 8**8))
        dig = np.empty((len(idx), 8), dtype=np.int8)
        x = idx.copy()
        for j in range(8):
            dig[:, j] = x % 8
            x //= 8
        sign = sign_of[dig]
        zone = zone_of[dig]
        w = np.prod(probs[dig], axis=1)
        r1 = zone[:, 7] >= 3
        s3, z3 = sign[:, 5:], zone[:, 5:]
        r2 = ((((z3 >= 2) & (s3 == 1)).sum(1) >= 2)
              | (((z3 >= 2) & (s3 == -1)).sum(1) >= 2))
        s5, z5 = sign[:, 3:], zone[:, 3:]
        r3 = ((((z5 >= 1) & (s5 == 1)).sum(1) >= 4)
              | (((z5 >= 1) & (s5 == -1)).sum(1) >= 4))
        r4 = (sign == 1).all(1) | (sign == -1).all(1)
        for i, r in enumerate((r1, r2, r3, r4,
                               r1 | r2 | r3 | r4)):
            totals[i] += w[r].sum()
    return totals


def main():
    alpha = [point_alpha(k, 0) for k in range(1, 5)]
    arl0 = [rule_arl(k, 0) for k in range(1, 5)]
    union = sum(alpha)

    # Exact enumeration cross-checks (not printed
    # by the script; asserted here).
    exact = exact_combined_alpha()
    for k in range(4):
        assert abs(exact[k] - alpha[k]) < 1e-12, \
            (k, exact[k], alpha[k])
    assert exact[4] < union < 1.05 * exact[4], \
        (exact[4], union)
    assert alpha[1] > alpha[0] and arl0[1] > arl0[0]
    assert abs(arl0[3] - 255) < 1e-9
    for k in range(1, 5):
        grid = [rule_arl(k, d / 4) for d in range(13)]
        assert all(grid[i] > grid[i + 1]
                   for i in range(12)), (k, grid)

    F = flags_of(Z)
    first = [next(t + 1 for t in range(80) if F[t][k])
             for k in range(4)]
    counts = [sum(1 for t in range(80) if F[t][k])
              for k in range(4)]
    any_f = [any(F[t]) for t in range(80)]
    first.append(next(t + 1 for t in range(80)
                      if any_f[t]))
    counts.append(sum(any_f))
    assert first == [52, 48, 48, 37, 37], first
    assert not any(any_f[:24])
    assert counts[3] >= 2 and not any(
        F[t][k] for t in range(24, 44) for k in range(3))
    assert F[77] == (True, False, False, False)

    with open(os.path.join(HERE, "werules.m")) as fh:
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

    def take_row(row, exact_cols=()):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols))

    take_row([80, 24, 44, 60, 72,
              Phi(1) - Phi(0), Phi(2) - Phi(1),
              Phi(3) - Phi(2), 1 - Phi(3),
              1 - Phi(1), 1 - Phi(2), 1 - Phi(3)],
             exact_cols=(0, 1, 2, 3, 4))
    for k in range(4):
        take_row([k + 1, alpha[k], arl0[k],
                  1000 / arl0[k], 1000 * alpha[k],
                  alpha[k] * arl0[k]],
                 exact_cols=(0,))
    take_row([union, union / alpha[0], 1 / union])

    for t in range(80):
        az = abs(Z[t])
        zone = (1 if Z[t] > 0 else -1) * (
            1 + (az > 1) + (az > 2) + (az > 3))
        take_row([t + 1, Z[t], zone]
                 + [1 if f else 0 for f in F[t]]
                 + [1 if any_f[t] else 0],
                 exact_cols=(0, 2, 3, 4, 5, 6, 7))
    for v in first:
        take(v, exact=True)
    for v in counts:
        take(v, exact=True)
    for a, b in SEG:
        take_row([a, b, sum(Z[a-1:b]) / (b - a + 1)]
                 + [sum(1 for t in range(a - 1, b)
                        if F[t][k]) for k in range(4)]
                 + [sum(any_f[a-1:b])],
                 exact_cols=(0, 1, 3, 4, 5, 6, 7))

    for di in range(13):
        d = di / 4
        take(d, exact=True)
        for k in range(1, 5):
            take(point_alpha(k, d))
        take(sum(point_alpha(k, d) for k in range(1, 5)))
        for k in range(1, 5):
            take(rule_arl(k, d))

    for ki in range(7):
        kk = 2 + ki / 4
        a = 2 * (1 - Phi(kk))
        p1 = (1 - Phi(kk - 1)) + Phi(-kk - 1)
        p05 = (1 - Phi(kk - 0.5)) + Phi(-kk - 0.5)
        take_row([kk, a, 1 / a, p1, 1 / p1, p05])

    for n in (1, 2, 4, 5, 9, 16, 25):
        eff = 0.5 * np.sqrt(n)
        take_row([n, eff, point_alpha(1, eff),
                  rule_arl(1, eff), point_alpha(4, eff),
                  rule_arl(4, eff)],
                 exact_cols=(0,))

    arl1 = [rule_arl(k, 1) for k in range(1, 5)]
    tot = [400 * 10000 / arl0[k] + 2 * 60 * arl1[k]
           for k in range(4)]
    for k in range(4):
        rank = 1 + sum(1 for j in range(4)
                       if tot[j] < tot[k])
        take_row([k + 1, 400 * 10000 / arl0[k],
                  2 * 60 * arl1[k], tot[k], rank],
                 exact_cols=(0, 4))
    best_k = int(np.argmin(tot)) + 1
    take(best_k, exact=True)
    take(min(tot))
    for cf in (100, 400, 1600):
        row = [cf * 10000 / arl0[k] + 2 * 60 * arl1[k]
               for k in range(4)]
        for v in row:
            take(v)
        take(cf, exact=True)
        take(int(np.argmin(row)) + 1, exact=True)
        take(min(row))

    expected_bools = [
        first[3] == 37 and first[0] == 52,
        first[1] == 48 and first[2] == 48,
        not any(any_f[:24]),
        sum(1 for t in range(24, 44) if F[t][3]) == 2
        and not any(F[t][k] for t in range(24, 44)
                    for k in range(3)),
        alpha[1] > alpha[0] and arl0[1] > arl0[0],
        abs(arl0[3] - 255) < 1e-9,
        rule_arl(4, 3) > 8 and rule_arl(1, 3) < 2.01,
        rule_arl(3, 1) < rule_arl(4, 1)
        < rule_arl(2, 1) < rule_arl(1, 1),
        best_k == 2,
        F[77] == (True, False, False, False),
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (combined "
          f"per-point alpha exact by 8**8 zone-history "
          f"enumeration {exact[4]:.6f} against union "
          f"bound {union:.6f}, {exact[4] / alpha[0]:.2f}x "
          f"R1 alone; ARL0 R1 {arl0[0]:.1f} R2 "
          f"{arl0[1]:.1f} R3 {arl0[2]:.1f} R4 "
          f"{arl0[3]:.1f} with R2 alpha above R1 yet "
          f"ARL0 above R1; first signals R4 t=37 alone "
          f"in the small shift, R2/R3 t=48, R1 t=52; "
          f"ARL at delta=0.5 R1 {rule_arl(1, 0.5):.1f} "
          f"against R4 {rule_arl(4, 0.5):.1f}, at "
          f"delta=3 R1 {rule_arl(1, 3):.2f} against R4 "
          f"{rule_arl(4, 3):.2f}; single-rule cost "
          f"winner R{best_k} at {min(tot):.0f} per "
          f"10000 subgroups; integers, zones, flags "
          f"and booleans exact, other values rel. tol. "
          f"1e-6).")


if __name__ == "__main__":
    main()
