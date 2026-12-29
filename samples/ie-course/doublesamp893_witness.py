#!/usr/bin/env python3
"""Independent witness for doublesamp893.m
(double-sampling acceptance plan, equal
samples, exact binomial design minimising
ASN at the producer point).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script: scipy binom/hypergeom/betabinom here
vs gammaln/betaln sums and recurrence tables
there, a wider exhaustive design search here
(n=10..700, c1=0..12, r1=c1+2..c1+13,
c2=r1-1..r1+10; unequal n1=10..120,
n2=10..180) vs the script's narrower ranges,
and a state-distribution DP for curtailed
inspection here vs the tail sum there.

Independent cross-checks beyond
recomputation: (1) seeded Monte Carlo of the
plan itself at p2 (400k lots) against exact
Pa and ASN, within 4 SE; (2) seeded Monte
Carlo under clustered defectives (lot quality
Beta, rho=0.05, mean p2) against the exact
beta-binomial Pa, within 4 SE.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy.stats import betabinom, binom, hypergeom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, ALPHA, P2, BETA, N = 0.01, 0.05, 0.06, 0.10, 2000


def pa(n1, c1, r1, n2, c2, p):
    return binom.cdf(c1, n1, p) + sum(
        binom.pmf(d, n1, p) * binom.cdf(c2 - d, n2, p)
        for d in range(c1 + 1, r1))


def asn(n1, c1, r1, n2, p):
    return n1 + n2 * (binom.cdf(r1 - 1, n1, p)
                      - binom.cdf(c1, n1, p))


def pcont(n1, c1, r1, p):
    return binom.cdf(r1 - 1, n1, p) - binom.cdf(c1, n1, p)


def tables(p1, p2, nmax):
    d = np.arange(45)
    cdf = {(nn, pi): binom.cdf(d, nn, p)
           for nn in range(10, nmax + 1)
           for pi, p in enumerate((p1, p2))}
    pmf = {(nn, pi): binom.pmf(d, nn, p)
           for nn in range(10, nmax + 1)
           for pi, p in enumerate((p1, p2))}
    return pmf, cdf


def design_equal(p1, alpha, p2, beta):
    pmf, cdf = tables(p1, p2, 700)
    best = None
    for nn in range(10, 701):
        if best and nn >= best[0][0]:
            break
        for cc1 in range(0, 13):
            if cdf[nn, 1][cc1] > beta:
                continue
            for rr1 in range(cc1 + 2, cc1 + 14):
                if cdf[nn, 0][rr1 - 1] < 1 - alpha:
                    continue
                a1 = nn + nn * (cdf[nn, 0][rr1 - 1]
                                - cdf[nn, 0][cc1])
                if best and a1 > best[0][0] + 1e-12:
                    continue
                a2 = nn + nn * (cdf[nn, 1][rr1 - 1]
                                - cdf[nn, 1][cc1])
                for cc2 in range(rr1 - 1, rr1 + 11):
                    q1 = cdf[nn, 0][cc1] + sum(
                        pmf[nn, 0][d] * cdf[nn, 0][cc2 - d]
                        for d in range(cc1 + 1, rr1))
                    if q1 < 1 - alpha:
                        continue
                    q2 = cdf[nn, 1][cc1] + sum(
                        pmf[nn, 1][d] * cdf[nn, 1][cc2 - d]
                        for d in range(cc1 + 1, rr1))
                    if q2 <= beta:
                        key = (float(a1), float(a2), nn,
                               cc1, rr1, cc2)
                        if best is None or key < best[0]:
                            best = (key, (nn, cc1, rr1, cc2,
                                          float(q1),
                                          float(q2)))
    (a1, a2, nn, cc1, rr1, cc2), plan = best
    return plan + (a1, a2)


def design_unequal(p1, alpha, p2, beta):
    pmf, cdf = tables(p1, p2, 180)
    best = None
    for n1 in range(10, 121):
        if best and n1 >= best[0][0]:
            break
        for cc1 in range(0, 9):
            if cdf[n1, 1][cc1] > beta:
                continue
            for rr1 in range(cc1 + 2, cc1 + 10):
                if cdf[n1, 0][rr1 - 1] < 1 - alpha:
                    continue
                pc1 = cdf[n1, 0][rr1 - 1] - cdf[n1, 0][cc1]
                pc2 = cdf[n1, 1][rr1 - 1] - cdf[n1, 1][cc1]
                for n2 in range(10, 181):
                    a1 = n1 + n2 * pc1
                    if best and a1 > best[0][0] + 1e-12:
                        break
                    a2 = n1 + n2 * pc2
                    for cc2 in range(rr1 - 1, rr1 + 8):
                        q1 = cdf[n1, 0][cc1] + sum(
                            pmf[n1, 0][d]
                            * cdf[n2, 0][cc2 - d]
                            for d in range(cc1 + 1, rr1))
                        if q1 < 1 - alpha:
                            continue
                        q2 = cdf[n1, 1][cc1] + sum(
                            pmf[n1, 1][d]
                            * cdf[n2, 1][cc2 - d]
                            for d in range(cc1 + 1, rr1))
                        if q2 <= beta:
                            key = (float(a1), float(a2),
                                   n1, n2, cc1, rr1, cc2)
                            if best is None or key < best[0]:
                                best = (key, (n1, cc1, rr1,
                                              n2, cc2,
                                              float(q1),
                                              float(q2)))
    (a1, a2, *_), plan = best
    return plan + (a1, a2)


def exp_curtailed_stage(n, lo_accept, hi_reject, p):
    """DP over alive defective counts.

    Inspect one by one; stop when d reaches
    hi_reject (reject side) or when
    d + remaining <= lo_accept (accept side
    forced) or the sample is exhausted.
    Stage 1: lo_accept=c1, hi_reject=r1.
    Stage 2: lo_accept=c2-d1, hi_reject=c2-d1+1.
    """
    alive = {0: 1.0}
    expect = 0.0
    for t in range(1, n + 1):
        nxt = {}
        for d, prob in alive.items():
            for dd, pp in ((d, prob * (1 - p)),
                           (d + 1, prob * p)):
                if (dd >= hi_reject or t == n
                        or dd + (n - t) <= lo_accept):
                    expect += t * pp
                else:
                    nxt[dd] = nxt.get(dd, 0.0) + pp
        alive = nxt
        if not alive:
            break
    return expect


def rect_double(n, c1, r1, c2, p):
    pa1 = binom.cdf(c1, n, p)
    pr1 = 1 - binom.cdf(r1 - 1, n, p)
    pc = pcont(n, c1, r1, p)
    pca = sum(binom.pmf(d, n, p)
              * binom.cdf(c2 - d, n, p)
              for d in range(c1 + 1, r1))
    ati = pa1 * n + pr1 * N + pca * 2 * n + (pc - pca) * N
    aoq = p * (pa1 * (N - n) + pca * (N - 2 * n)) / N
    return ati, aoq


def plan_bb(n, c1, r1, c2, p, rho):
    s = (1 - rho) / rho
    a, b = p * s, (1 - p) * s
    q = betabinom.cdf(c1, n, a, b) + sum(
        betabinom.pmf(d, n, a, b)
        * betabinom.cdf(c2 - d, n, a + d, b + n - d)
        for d in range(c1 + 1, r1))
    a_ = n + n * (betabinom.cdf(r1 - 1, n, a, b)
                  - betabinom.cdf(c1, n, a, b))
    return q, a_


def main():
    with open(os.path.join(HERE, "doublesamp893.m")) as fh:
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

    take_row([P1, ALPHA, P2, BETA, N], exact_cols=(4,))

    # ---- (A) exact equal-n design ----
    n, c1, r1, c2, pa1, pa2, asn1, asn2 = \
        design_equal(P1, ALPHA, P2, BETA)
    assert (n, c1, r1, c2) == (67, 1, 3, 3), (n, c1, r1, c2)
    assert pa1 >= 0.95 and pa2 <= 0.10
    take_row([n, c1, r1, c2, pa1, pa2, asn1, asn2,
              pcont(n, c1, r1, P1), pcont(n, c1, r1, P2)],
             exact_cols=(0, 1, 2, 3))

    # ---- (B) OC / ASN table, ASN peak ----
    for p in (0.001, 0.005, 0.01, 0.02, 0.03, 0.04,
              0.06, 0.08, 0.10, 0.15):
        take_row([p, pa(n, c1, r1, n, c2, p),
                  asn(n, c1, r1, n, p), pcont(n, c1, r1, p)])
    grid = [(asn(n, c1, r1, n, i * 0.0001), i * 0.0001)
            for i in range(1, 3001)]
    asnmax, pasnmax = max(grid)
    take_row([pasnmax, asnmax])
    assert asnmax < 110  # peak still beats single n

    # ---- (C) single plan, same risks ----
    take_row([110, 3, binom.cdf(3, 110, P1),
              binom.cdf(3, 110, P2),
              100 * (1 - asn1 / 110),
              100 * (1 - asn2 / 110),
              100 * (1 - asnmax / 110)],
             exact_cols=(0, 1))

    # ---- (D) unequal-n optimum ----
    n1u, c1u, r1u, n2u, c2u, pa1u, pa2u, asn1u, asn2u = \
        design_unequal(P1, ALPHA, P2, BETA)
    assert (n1u, c1u, r1u, n2u, c2u) == (42, 0, 3, 89, 3)
    grid = [(asn(n1u, c1u, r1u, n2u, i * 0.0001),
             i * 0.0001) for i in range(1, 3001)]
    asnmaxu, pasnmaxu = max(grid)
    take_row([n1u, c1u, r1u, n2u, c2u, pa1u, pa2u,
              asn1u, asn2u, pasnmaxu, asnmaxu],
             exact_cols=(0, 1, 2, 3, 4))
    # small ASN(p1) gain, real ASN(p2)/peak cost
    assert asn1 - asn1u < 3 and asn2u - asn2 > 6
    assert asnmaxu - asnmax > 9

    # ---- (E) curtailed inspection (DP) ----
    for p in (0.001, 0.01, 0.03, 0.06, 0.10):
        e1 = exp_curtailed_stage(n, c1, r1, p)
        ec = e1 + sum(
            binom.pmf(d, n, p)
            * exp_curtailed_stage(n, c2 - d, c2 - d + 1, p)
            for d in range(c1 + 1, r1))
        a = asn(n, c1, r1, n, p)
        take_row([p, a, ec, 100 * (1 - ec / a), e1])
    e_curt_p2 = exp_curtailed_stage(n, c1, r1, P2) + sum(
        binom.pmf(d, n, P2)
        * exp_curtailed_stage(n, c2 - d, c2 - d + 1, P2)
        for d in range(c1 + 1, r1))
    assert e_curt_p2 < 50  # 76.6 -> 49.1 at p2

    # ---- (F) rectifying inspection ----
    for p in (0.01, 0.02, 0.03, 0.06):
        ati, aoq = rect_double(n, c1, r1, c2, p)
        pas = binom.cdf(3, 110, p)
        take_row([p, ati, aoq,
                  110 + (1 - pas) * (N - 110),
                  p * pas * (N - 110) / N])
    # ASN-optimal is not ATI-optimal: double ATI
    # exceeds single at p1 despite ASN saving
    assert rect_double(n, c1, r1, c2, P1)[0] > \
        110 + (1 - binom.cdf(3, 110, P1)) * (N - 110)
    aoqld = paoqld = aoqls = paoqls = 0.0
    for i in range(1, 2001):
        p = i * 0.0001
        aoq = rect_double(n, c1, r1, c2, p)[1]
        if aoq > aoqld:
            aoqld, paoqld = aoq, p
        aoqs = p * binom.cdf(3, 110, p) * (N - 110) / N
        if aoqs > aoqls:
            aoqls, paoqls = aoqs, p
    take_row([aoqld, paoqld, aoqls, paoqls])
    assert aoqld < aoqls

    # ---- (G) finite lot, hypergeometric ----
    for p in (P1, P2):
        D = round(p * N)
        pah = hypergeom.cdf(c1, N, D, n) + sum(
            hypergeom.pmf(d, N, D, n)
            * hypergeom.cdf(c2 - d, N - n, D - d, n)
            for d in range(c1 + 1, r1))
        asnh = n + n * (hypergeom.cdf(r1 - 1, N, D, n)
                        - hypergeom.cdf(c1, N, D, n))
        take_row([p, D, pah, asnh, pa(n, c1, r1, n, c2, p),
                  asn(n, c1, r1, n, p)], exact_cols=(1,))

    # ---- (H) clustered defectives ----
    for rho in (0.01, 0.02, 0.05, 0.10):
        q1, a1 = plan_bb(n, c1, r1, c2, P1, rho)
        q2, a2 = plan_bb(n, c1, r1, c2, P2, rho)
        take_row([rho, q1, a1, q2, a2])
    # rho=0.02: consumer risk 0.095 -> 0.248,
    # ASN gives almost no warning
    assert plan_bb(n, c1, r1, c2, P2, 0.02)[0] > 0.24
    assert abs(plan_bb(n, c1, r1, c2, P2, 0.02)[1]
               - asn2) < 1.0

    # ---- (I) design sensitivity ----
    for p2 in (0.03, 0.04, 0.06, 0.08, 0.10):
        nn, cc1, rr1, cc2, pp1, pp2, aa1, _ = \
            design_equal(P1, ALPHA, p2, BETA)
        take_row([p2, nn, cc1, rr1, cc2, aa1, pp1, pp2],
                 exact_cols=(1, 2, 3, 4))
    for alpha in (0.01, 0.025, 0.05, 0.10):
        nn, cc1, rr1, cc2, pp1, pp2, aa1, _ = \
            design_equal(P1, alpha, P2, BETA)
        take_row([alpha, nn, cc1, rr1, cc2, aa1, pp1, pp2],
                 exact_cols=(1, 2, 3, 4))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- Monte Carlo cross-checks ----
    rng = np.random.default_rng(893)
    m = 400_000
    d1 = rng.binomial(n, P2, m)
    cont = (d1 > c1) & (d1 < r1)
    d2 = rng.binomial(n, P2, m)
    acc = (d1 <= c1) | (cont & (d1 + d2 <= c2))
    est_pa = float(acc.mean())
    se = math.sqrt(pa2 * (1 - pa2) / m)
    assert abs(est_pa - pa2) < 4 * se, (est_pa, pa2)
    inspected = n + n * cont
    est_asn = float(inspected.mean())
    se_asn = float(inspected.std(ddof=1)) / math.sqrt(m)
    assert abs(est_asn - asn2) < 4 * se_asn, (est_asn, asn2)
    # clustered lots, rho=0.05, mean p2
    rho = 0.05
    s = (1 - rho) / rho
    lot_p = rng.beta(P2 * s, (1 - P2) * s, m)
    d1 = rng.binomial(n, lot_p)
    cont = (d1 > c1) & (d1 < r1)
    d2 = rng.binomial(n, lot_p)
    acc = (d1 <= c1) | (cont & (d1 + d2 <= c2))
    est_bb = float(acc.mean())
    exact_bb = plan_bb(n, c1, r1, c2, P2, rho)[0]
    se_bb = math.sqrt(exact_bb * (1 - exact_bb) / m)
    assert abs(est_bb - exact_bb) < 4 * se_bb, \
        (est_bb, exact_bb)
    assert est_bb > 0.30

    print(f"PASS {checks}/{checks}")
    print(f"A design n={n} c1={c1} r1={r1} c2={c2} "
          f"Pa(p1)={pa1:.4f} Pa(p2)={pa2:.4f} "
          f"ASN(p1)={asn1:.2f} ASN(p2)={asn2:.2f}")
    print(f"B ASNmax={asnmax:.2f} at p={pasnmax:.4f}; "
          f"single saving p1 {100 * (1 - asn1 / 110):.1f}%")
    print(f"D unequal n1={n1u} n2={n2u} ASN(p1)={asn1u:.2f} "
          f"ASN(p2)={asn2u:.2f} ASNmax={asnmaxu:.2f}")
    print(f"E curtailed ASN(p2)={e_curt_p2:.2f} "
          f"vs full {asn2:.2f}")
    print(f"F AOQL double={aoqld:.5f} single={aoqls:.5f}; "
          f"ATI(p1) double="
          f"{rect_double(n, c1, r1, c2, P1)[0]:.1f}")
    print(f"H cluster rho=0.02 Pa(p2)="
          f"{plan_bb(n, c1, r1, c2, P2, 0.02)[0]:.4f} "
          f"rho=0.05 Pa(p2)={exact_bb:.4f}")
    print(f"MC Pa(p2) est={est_pa:.4f} exact={pa2:.4f}; "
          f"ASN est={est_asn:.2f} exact={asn2:.2f}; "
          f"cluster est={est_bb:.4f}")


if __name__ == "__main__":
    main()
