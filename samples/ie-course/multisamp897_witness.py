#!/usr/bin/env python3
"""Independent witness for multisamp897.m
(multiple-sampling / group-sequential acceptance
plan: Wald SPRT boundaries read only every m
units, exact DP, stage-cost optimisation,
truncation and recalibration, stopping-time
tail, curtailed inspection, clustered failure).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script: dict-state DP with scipy binom/betabinom
pmf arrays here vs array DP with CDF-aggregated
recurrence increments there, a wider stage-cost
search here (every m=1..200) vs the script's
1..20 and even m to 110, a wider recalibration
grid here (da=-1.2..0.6, db=-0.8..0.6 by 0.1)
vs the script's narrower one, and a unit-level
dict DP for curtailed inspection here vs the
script's array DP.

Independent cross-checks beyond recomputation:
(1) seeded Monte Carlo of the m=10 plan at p2
(400k lots) against exact Pa and ASN, within
4 SE; (2) seeded Monte Carlo under clustered
defectives (lot quality Beta, rho=0.05, mean
p2) against the exact beta-binomial Pa, within
4 SE; (3) curtailed Pa equals full-group Pa
exactly, since the decisions are identical.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys
from functools import lru_cache

import numpy as np
from scipy.stats import betabinom, binom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, ALPHA, P2, BETA, CAP = 0.01, 0.05, 0.06, 0.10, 300


def wald_lines(p1, alpha, p2, beta):
    l1 = math.log(p2 / p1)
    l0 = math.log((1 - p2) / (1 - p1))
    s = -l0 / (l1 - l0)
    ha = math.log((1 - beta) / alpha) / (l1 - l0)
    hb = math.log(beta / (1 - alpha)) / (l1 - l0)
    return s, ha, hb


S, HA, HB = wald_lines(P1, ALPHA, P2, BETA)


@lru_cache(maxsize=None)
def group_pmf(step, p):
    return tuple(float(v) for v in
                 binom.pmf(np.arange(step + 1), step, p))


def plan(p, m, cap=CAP, ha=HA, hb=HB, s=S):
    alive = {0: 1.0}
    n = stage = 0
    pa = asn = stages = trunc = en2 = 0.0
    stopdist = {}
    while n < cap and alive:
        step = min(m, cap - n)
        n += step
        stage += 1
        ac = math.floor(hb + s * n)
        re = math.ceil(ha + s * n)
        pmf = group_pmf(step, p)
        nxt = {}
        for d, prob in alive.items():
            for x, q0 in enumerate(pmf):
                q = prob * q0
                dd = d + x
                if n >= cap:
                    if dd <= ac:
                        pa += q
                    elif dd >= re:
                        pass
                    else:
                        trunc += q
                        if dd < s * n:
                            pa += q
                    asn += q * n
                    en2 += q * n * n
                    stages += q * stage
                    stopdist[n] = stopdist.get(n, 0.0) + q
                elif dd <= ac:
                    pa += q
                    asn += q * n
                    en2 += q * n * n
                    stages += q * stage
                    stopdist[n] = stopdist.get(n, 0.0) + q
                elif dd >= re:
                    asn += q * n
                    en2 += q * n * n
                    stages += q * stage
                    stopdist[n] = stopdist.get(n, 0.0) + q
                else:
                    nxt[dd] = nxt.get(dd, 0.0) + q
        alive = nxt
    sd = math.sqrt(max(en2 - asn * asn, 0.0))
    quantiles = []
    cum = 0.0
    targets = [0.5, 0.9, 0.95, 0.99]
    qi = 0
    for nn in sorted(stopdist):
        cum += stopdist[nn]
        while qi < 4 and cum >= targets[qi]:
            quantiles.append(nn)
            qi += 1
    p110 = sum(v for nn, v in stopdist.items() if nn > 110)
    p200 = sum(v for nn, v in stopdist.items() if nn > 200)
    return (pa, asn, stages, trunc, sd, *quantiles, p110, p200)


def curtailed(p, m, cap=CAP, ha=HA, hb=HB, s=S):
    ends = []
    n = 0
    while n < cap:
        n += min(m, cap - n)
        ends.append(n)
    alive = {0: 1.0}
    pa = asn = 0.0
    ei = 0
    for t in range(1, cap + 1):
        while ends[ei] < t:
            ei += 1
        end = ends[ei]
        ac = math.floor(hb + s * end)
        re = math.ceil(ha + s * end)
        nxt = {}
        for d, prob in alive.items():
            for dd, q in ((d, prob * (1 - p)),
                          (d + 1, prob * p)):
                if t >= cap:
                    if dd <= ac or (dd < re and dd < s * t):
                        pa += q
                    asn += q * t
                elif dd >= re:
                    asn += q * t
                elif dd + (end - t) <= ac:
                    pa += q
                    asn += q * t
                else:
                    nxt[dd] = nxt.get(dd, 0.0) + q
        alive = nxt
        if not alive:
            break
    return pa, asn


def plan_bb(p, m, rho, cap=CAP, ha=HA, hb=HB, s=S):
    ss = (1 - rho) / rho
    a, b = p * ss, (1 - p) * ss
    alive = {0: 1.0}
    n = 0
    pa = asn = 0.0
    while n < cap and alive:
        step = min(m, cap - n)
        n0 = n
        n += step
        ac = math.floor(hb + s * n)
        re = math.ceil(ha + s * n)
        nxt = {}
        for d, prob in alive.items():
            pmf = betabinom.pmf(np.arange(step + 1), step,
                                a + d, b + n0 - d)
            for x, q0 in enumerate(pmf):
                q = prob * float(q0)
                dd = d + x
                if n >= cap:
                    if dd <= ac or (dd < re and dd < s * n):
                        pa += q
                    asn += q * n
                elif dd <= ac:
                    pa += q
                    asn += q * n
                elif dd >= re:
                    asn += q * n
                else:
                    nxt[dd] = nxt.get(dd, 0.0) + q
        alive = nxt
    return pa, asn


def main():
    with open(os.path.join(HERE, "multisamp897.m")) as fh:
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
            assert value == expected, (cursor, value, expected)
        else:
            tol = rel * max(1.0, abs(expected))
            assert abs(value - expected) <= tol, \
                (cursor, value, expected)

    def take_row(row, exact_cols=()):
        for j, v in enumerate(row):
            take(v, exact=(j in exact_cols))

    take_row([P1, ALPHA, P2, BETA, CAP, S, HA, HB],
             exact_cols=(4,))

    # ---- (A) grouping ladder ----
    ladder = {}
    for m in (1, 2, 5, 10, 15, 20, 30, 55):
        r1 = plan(P1, m)
        r2 = plan(P2, m)
        r3 = plan(0.03, m)
        ladder[m] = (r1, r2, r3)
        take_row([m, r1[0], r1[1], r1[2], r2[0], r2[1],
                  r2[2], r3[1], r3[3]], exact_cols=(0,))
    # m=5 grouping is nearly free against the SPRT,
    # m=10 already costs real ASN and buys
    # conservative risks
    assert ladder[5][0][1] < 1.03 * ladder[1][0][1]
    assert ladder[5][0][2] < 13.5
    assert ladder[10][1][0] < 0.085
    assert ladder[15][0][1] < ladder[10][0][1]  # non-monotone

    # ---- (B) OC of m=10, ASN peak ----
    for p in (0.001, 0.005, 0.01, 0.02, 0.03, 0.04,
              0.06, 0.08, 0.10, 0.15):
        r = plan(p, 10)
        take_row([p, r[0], r[1], float(binom.cdf(3, 110, p))])
    grid = [(plan(i * 0.001, 10)[1], i * 0.001)
            for i in range(5, 61)]
    asnmax, pasnmax = max(grid)
    take_row([pasnmax, asnmax])
    assert asnmax > 99  # peak far above SPRT ASN(0.03)

    # ---- (C) stage-cost optimisation, wider search ----
    plans = {m: (plan(P1, m), plan(P2, m))
             for m in range(1, 201)}

    def cost(m, cs):
        r1, r2 = plans[m]
        return (2 * (0.7 * r1[1] + 0.3 * r2[1])
                + cs * (0.7 * r1[2] + 0.3 * r2[2]))

    best_ms = {}
    for cs in (0, 2, 5, 10, 25, 50, 100, 200):
        feasible = [m for m in range(1, 201)
                    if plans[m][0][0] >= 1 - ALPHA
                    and plans[m][1][0] <= BETA]
        bestm = min(feasible, key=lambda m: cost(m, cs))
        best_ms[cs] = bestm
        r1, r2 = plans[bestm]
        take_row([cs, bestm, cost(bestm, cs),
                  0.7 * r1[1] + 0.3 * r2[1],
                  0.7 * r1[2] + 0.3 * r2[2],
                  r1[0], r2[0], cost(10, cs), cost(1, cs)],
                 exact_cols=(0, 1))
    # the headline: any real stage cost collapses
    # the optimum toward double sampling
    assert best_ms[0] == 1 and best_ms[2] == 9
    assert best_ms[10] == 44 and best_ms[200] == 80
    assert 0.7 * plans[44][0][2] + 0.3 * plans[44][1][2] < 1.8

    # ---- (D) truncation caps, m=10 ----
    for cp in (60, 80, 110, 150, 200, 300):
        r1 = plan(P1, 10, cp)
        r3 = plan(0.03, 10, cp)
        r2 = plan(P2, 10, cp)
        take_row([cp, r1[0], r1[1], r1[3], r3[0], r3[1],
                  r3[3], r2[0], r2[1], r2[3]],
                 exact_cols=(0,))
    # cap=110 (the single plan's n) breaks beta
    assert plan(P2, 10, 110)[0] > 0.115

    # ---- (E) recalibration, wider grid ----
    for m, cp in ((10, 110), (10, 150), (20, 150)):
        b1 = plan(P1, m, cp)
        b2 = plan(P2, m, cp)
        best = None
        for ia in range(-12, 7):
            for ib in range(-8, 7):
                da, db = ia * 0.1, ib * 0.1
                r1 = plan(P1, m, cp, HA + da, HB + db)
                if r1[0] < 1 - ALPHA:
                    continue
                r2 = plan(P2, m, cp, HA + da, HB + db)
                if r2[0] > BETA:
                    continue
                key = (r1[1], r2[1], abs(da) + abs(db))
                if best is None or key < best[0]:
                    best = (key, da, db, r1, r2)
        # the optimum is a plateau of (da, db) giving
        # identical integer thresholds, so verify the
        # script's own shifts attain the wider-grid
        # optimum ASN rather than the same point
        da = printed[cursor + 6]
        db = printed[cursor + 7]
        r1 = plan(P1, m, cp, HA + da, HB + db)
        r2 = plan(P2, m, cp, HA + da, HB + db)
        assert r1[0] >= 1 - ALPHA and r2[0] <= BETA
        assert abs(r1[1] - best[3][1]) < 1e-9, (r1[1], best[3][1])
        assert abs(r2[1] - best[4][1]) < 1e-9, (r2[1], best[4][1])
        take_row([m, cp, b1[0], b1[1], b2[0], b2[1],
                  da, db, r1[0], r1[1], r2[0], r2[1]],
                 exact_cols=(0, 1))
    # restoring beta at cap=110 costs ASN(p1) dearly
    assert plan(P1, 10, 110)[1] < 66

    # ---- (F) stopping-time tail, m=10 ----
    for p in (0.01, 0.03, 0.06):
        r = plan(p, 10)
        take_row([p, r[1], r[4], r[5], r[6], r[7], r[8],
                  r[9], r[10]], exact_cols=(3, 4, 5, 6))
    assert plan(P1, 10)[9] > 0.14  # P(N>110) at p1

    # ---- (G) curtailed inspection ----
    for m in (10, 20, 30, 55):
        for p in (0.01, 0.03, 0.06):
            pac, asnc = curtailed(p, m)
            r = plan(p, m)
            assert abs(pac - r[0]) < 1e-9, (m, p, pac, r[0])
            take_row([m, p, pac, asnc, r[1],
                      100 * (1 - asnc / r[1])],
                     exact_cols=(0,))
    assert curtailed(P2, 55)[1] < 0.82 * plan(P2, 55)[1]
    assert curtailed(P1, 55)[1] > 0.99 * plan(P1, 55)[1]

    # ---- (H) clustered defectives ----
    for rho in (0.01, 0.02, 0.05):
        q1, a1 = plan_bb(P1, 10, rho)
        q2, a2 = plan_bb(P2, 10, rho)
        take_row([rho, q1, a1, q2, a2])
    assert plan_bb(P2, 10, 0.02)[0] > 0.24

    # ---- (I) sensitivity in p2 ----
    for q2 in (0.04, 0.06, 0.08):
        ss, hha, hhb = wald_lines(P1, ALPHA, q2, BETA)
        r1 = plan(P1, 10, CAP, hha, hhb, ss)
        r2 = plan(q2, 10, CAP, hha, hhb, ss)
        take_row([q2, ss, r1[0], r1[1], r2[0], r2[1]])

    assert cursor == len(printed), (cursor, len(printed))

    # ---- Monte Carlo cross-checks ----
    rng = np.random.default_rng(897)
    lots = 400_000
    m = 10
    d = np.zeros(lots, dtype=int)
    stop_n = np.full(lots, CAP)
    accepted = np.zeros(lots, dtype=bool)
    alive = np.ones(lots, dtype=bool)
    n = 0
    while n < CAP and alive.any():
        step = min(m, CAP - n)
        n += step
        ac = math.floor(HB + S * n)
        re = math.ceil(HA + S * n)
        d[alive] += rng.binomial(step, P2, alive.sum())
        acc = alive & (d <= ac)
        rej = alive & (d >= re)
        if n >= CAP:
            forced = alive & ~acc & ~rej
            acc = acc | (forced & (d < S * n))
            rej = alive & ~acc
        accepted[acc] = True
        stop_n[acc | rej] = n
        alive = alive & ~acc & ~rej
    exact_pa, exact_asn = plan(P2, 10)[:2]
    est_pa = float(accepted.mean())
    se = math.sqrt(exact_pa * (1 - exact_pa) / lots)
    assert abs(est_pa - exact_pa) < 4 * se, (est_pa, exact_pa)
    est_asn = float(stop_n.mean())
    se_asn = float(stop_n.std(ddof=1)) / math.sqrt(lots)
    assert abs(est_asn - exact_asn) < 4 * se_asn, \
        (est_asn, exact_asn)
    # clustered lots, rho=0.05, mean p2
    rho = 0.05
    ss = (1 - rho) / rho
    lot_p = rng.beta(P2 * ss, (1 - P2) * ss, lots)
    d = np.zeros(lots, dtype=int)
    accepted = np.zeros(lots, dtype=bool)
    alive = np.ones(lots, dtype=bool)
    n = 0
    while n < CAP and alive.any():
        step = min(m, CAP - n)
        n += step
        ac = math.floor(HB + S * n)
        re = math.ceil(HA + S * n)
        d[alive] += rng.binomial(step, lot_p[alive])
        acc = alive & (d <= ac)
        rej = alive & (d >= re)
        if n >= CAP:
            forced = alive & ~acc & ~rej
            acc = acc | (forced & (d < S * n))
            rej = alive & ~acc
        accepted[acc] = True
        alive = alive & ~acc & ~rej
    exact_bb = plan_bb(P2, 10, rho)[0]
    est_bb = float(accepted.mean())
    se_bb = math.sqrt(exact_bb * (1 - exact_bb) / lots)
    assert abs(est_bb - exact_bb) < 4 * se_bb, (est_bb, exact_bb)
    assert est_bb > 0.35

    print(f"PASS {checks}/{checks}")
    print(f"A m=1 ASN(p1)={ladder[1][0][1]:.2f} "
          f"m=5 {ladder[5][0][1]:.2f} "
          f"m=10 {ladder[10][0][1]:.2f} "
          f"Pa(p2) m=10 {ladder[10][1][0]:.4f}")
    print(f"B ASN peak m=10 {asnmax:.2f} at p={pasnmax:.3f}")
    print(f"C best m by cs: {best_ms}")
    print(f"D cap110 Pa(p2)={plan(P2, 10, 110)[0]:.4f} "
          f"cap150 {plan(P2, 10, 150)[0]:.4f}")
    print(f"F tail p1 P(N>110)={plan(P1, 10)[9]:.4f} "
          f"q95={plan(P1, 10)[7]}")
    print(f"G curtailed m=55 p2 {curtailed(P2, 55)[1]:.2f} "
          f"vs full {plan(P2, 55)[1]:.2f}")
    print(f"H cluster rho=0.02 Pa(p2)="
          f"{plan_bb(P2, 10, 0.02)[0]:.4f} "
          f"rho=0.05 {exact_bb:.4f}")
    print(f"MC Pa(p2) est={est_pa:.4f} exact={exact_pa:.4f}; "
          f"ASN est={est_asn:.2f} exact={exact_asn:.2f}; "
          f"cluster est={est_bb:.4f}")


if __name__ == "__main__":
    main()
