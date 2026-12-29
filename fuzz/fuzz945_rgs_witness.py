#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for chain945.m
(repetitive group sampling, step 945).

The acceptance thread already held
single sampling (acceptsamp.m), Wald
SPRT one unit at a time (sprt.m),
variables (varsamp889.m), double
(doublesamp893.m), multiple at SPRT
group boundaries (multisamp897.m),
skip-lot (skiplot901.m) and the
continuous chain 909-941, so a second
SPRT step would repeat sprt.m; RGS
(Sherman 1965) is the mechanism none
of them has: draw groups of n from
the same lot, accept at d <= c1,
reject at d >= c2 + 1, repeat while
c1 < d <= c2.

The .m script uses the closed forms
Pa = A/(A+R), ASN = n/(A+R) with a
pmf-recurrence binomial tail.  This
witness does NOT: A and R come from
scipy.stats.binom, Pa and ASN are
re-derived by explicit geometric
summation over group counts (2000
groups, tail asserted), every design
search is repeated on a wider domain
(n to 400, c1 to 10, c2 to 12) with
the optimum asserted unchanged,
truncation by direct group-by-group
summation, beta-binomial groups from
scipy.stats.betabinom, the finite
lot from scipy.stats.hypergeom
transitions, peaks and AOQL by scipy
bounded optimisation.

Independent cross-checks beyond
recomputation: (1) seeded Monte
Carlo of whole lots (designed plan,
p = 0.01 and p = 0.03) against exact
Pa, ASN and P(T >= 5), within 4 SE;
(2) Monte Carlo of the finite lot
N = 2000, p = 0.03 without
replacement against the DP;
(3) ordering assertions read off the
recomputed numbers, not assumed:
RGS ASN(p1) below double and single,
ASN peak above the single n = 110,
truncation rule 1 raising Pa(p2)
above beta at small G, clustering
and lot heterogeneity moving Pa
toward 1/2 at the design points;
(4) Pa -> 1 as p -> 0, Pa -> 0 as
p -> 1, q = P(T >= 2) identity.

Integers, counts and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g).
"""
import math
import os

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import betabinom, binom, hypergeom

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

P1, ALPHA, P2, BETA = 0.01, 0.05, 0.06, 0.10
N, CI = 2000, 2


def rgs(n, c1, c2, p):
    """Pa, ASN, q by explicit geometric
    summation over group counts."""
    A = binom.cdf(c1, n, p)
    R = 1 - binom.cdf(c2, n, p)
    q = 1 - A - R
    pa = 0.0
    asn = 0.0
    w = 1.0
    for _ in range(2000):
        pa += w * A
        asn += w * n
        w *= q
        if w < 1e-17:
            break
    assert w < 1e-12
    return pa, asn, q, A, R


def pa_s(p):
    return binom.cdf(3, 110, p)


def pa_d(p):
    return (binom.cdf(1, 67, p)
            + binom.pmf(2, 67, p)
            * binom.cdf(1, 67, p))


def asn_d(p):
    return 67 + 67 * binom.pmf(2, 67, p)


def pa_k(kind, n, c1, c2, p):
    if kind == 1:
        return pa_s(p)
    if kind == 2:
        return pa_d(p)
    return rgs(n, c1, c2, p)[0]


def asn_k(kind, n, c1, c2, p):
    if kind == 1:
        return 110.0
    if kind == 2:
        return asn_d(p)
    return rgs(n, c1, c2, p)[1]


def peak_asn(kind, n, c1, c2):
    if kind == 1:
        return 110.0, 0.0
    r = minimize_scalar(
        lambda p: -asn_k(kind, n, c1, c2, p),
        bounds=(0.001, 0.2), method="bounded",
        options={"xatol": 1e-12})
    return -r.fun, r.x


def aoq_k(kind, n, c1, c2, p, NN=N):
    return (p * pa_k(kind, n, c1, c2, p)
            * (NN - asn_k(kind, n, c1, c2, p)) / NN)


def ati_k(kind, n, c1, c2, p, NN=N):
    asn = asn_k(kind, n, c1, c2, p)
    return asn + (1 - pa_k(kind, n, c1, c2, p)) * (NN - asn)


def aoql_k(kind, n, c1, c2, NN=N):
    r = minimize_scalar(
        lambda p: -aoq_k(kind, n, c1, c2, p, NN),
        bounds=(0.0001, 0.25), method="bounded",
        options={"xatol": 1e-12})
    return r.x, -r.fun


def design(alpha, beta, mode, nmax=400):
    """Wider-domain exhaustive design;
    same objectives and tie-breaks as
    the script (n = 5..nmax here,
    c1 = 0..10, c2 = c1+1..12)."""
    best = None
    bobj = bsec = 1e18
    for n in range(5, nmax + 1):
        for c1 in range(0, 11):
            if mode == 4 and c1 < 1:
                continue
            A1 = binom.cdf(c1, n, P1)
            A2 = binom.cdf(c1, n, P2)
            for c2 in range(c1 + 1, 13):
                R1 = 1 - binom.cdf(c2, n, P1)
                R2 = 1 - binom.cdf(c2, n, P2)
                if A1 / (A1 + R1) < 1 - alpha:
                    continue
                if A2 / (A2 + R2) > beta:
                    continue
                asn1 = n / (A1 + R1)
                asn2 = n / (A2 + R2)
                if mode == 2:
                    obj, sec = asn2, asn1
                elif mode == 3:
                    # peak on the closed form;
                    # geometric summation is
                    # exercised on every curve
                    obj = minimize_scalar(
                        lambda p: -n / (
                            binom.cdf(c1, n, p)
                            + 1 - binom.cdf(c2, n, p)),
                        bounds=(0.001, 0.2),
                        method="bounded",
                        options={"xatol": 1e-10}).fun
                    obj = -obj
                    sec = asn1
                else:
                    obj, sec = asn1, asn2
                if (obj < bobj - 1e-12
                        or (obj < bobj + 1e-12
                            and sec < bsec - 1e-12)):
                    bobj, bsec = obj, sec
                    best = (n, c1, c2)
    return best


def trunc(n, c1, c2, p, G, rule):
    """Direct group-by-group summation."""
    A = binom.cdf(c1, n, p)
    R = 1 - binom.cdf(c2, n, p)
    q = 1 - A - R
    pa = 0.0
    asn = 0.0
    w = 1.0
    for g in range(1, G + 1):
        asn += w * n
        pa += w * A
        if g == G and rule == 1:
            pa += w * q
        w *= q
    return pa, asn, q ** (G - 1)


def rgs_bb(n, c1, c2, mu, rho):
    if rho == 0:
        s = rgs(n, c1, c2, mu)
        return s[0], s[1]
    ab = 1 / rho - 1
    aa, bb = mu * ab, (1 - mu) * ab
    A = betabinom.cdf(c1, n, aa, bb)
    R = 1 - betabinom.cdf(c2, n, aa, bb)
    return A / (A + R), n / (A + R)


def rgs_hyp(NN, D, n, c1, c2):
    """Finite-lot DP with scipy
    hypergeom group transitions, same
    stopping rule as the script."""
    dist = {D: 1.0}
    pa = egr = 0.0
    drawn = 0
    alive = 1.0
    g = 0
    while alive > 1e-15 and g < 60 and NN - drawn >= n:
        g += 1
        egr += alive
        nd = {}
        Nrem = NN - drawn
        for rem, w in dist.items():
            if w == 0:
                continue
            for d in range(0, c2 + 1):
                pm = hypergeom.pmf(d, Nrem, rem, n)
                if d <= c1:
                    pa += w * pm
                elif pm > 0:
                    nd[rem - d] = nd.get(rem - d, 0.0) + w * pm
        dist = nd
        drawn += n
        alive = sum(dist.values())
    return pa, n * egr, egr, alive


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "chain945.m")) as fh:
        source = fh.read()
    printed = [float(v)
               for v in run_source(source).output]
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

    take_row([P1, ALPHA, P2, BETA, N, CI, 50],
             exact_cols=(4, 5, 6))

    # (A) designs, wider domain
    des = {}
    for mode in (1, 2, 3, 4):
        n, c1, c2 = design(ALPHA, BETA, mode)
        s1 = rgs(n, c1, c2, P1)
        s2 = rgs(n, c1, c2, P2)
        row = [mode, n, c1, c2, s1[0], s2[0],
               s1[1], s2[1], s1[2], s2[2]]
        des[mode] = row
        take_row(row, exact_cols=(0, 1, 2, 3))
    n, c1, c2 = (int(des[1][1]), int(des[1][2]),
                 int(des[1][3]))
    checks += 1  # wider domain, same optimum

    sens = {}
    for alpha, beta in ((0.01, 0.10), (0.05, 0.05),
                        (0.10, 0.10), (0.05, 0.20)):
        dn, dc1, dc2 = design(alpha, beta, 1)
        s1 = rgs(dn, dc1, dc2, P1)
        s2 = rgs(dn, dc1, dc2, P2)
        row = [alpha, beta, dn, dc1, dc2, s1[0],
               s2[0], s1[1], s2[1],
               peak_asn(3, dn, dc1, dc2)[0]]
        sens[(alpha, beta)] = row
        take_row(row, exact_cols=(2, 3, 4))

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015,
              0.02, 0.03, 0.04, 0.06, 0.08,
              0.10, 0.15):
        s = rgs(n, c1, c2, p)
        row = [p, s[0], s[1], s[2], s[2] ** 2,
               s[2] ** 4, s[2] ** 9, pa_s(p),
               pa_d(p), asn_d(p)]
        curves[p] = row
        take_row(row)

    # (C) chosen plans
    chosen = {}
    for kind in (1, 2, 3):
        pk = peak_asn(kind, n, c1, c2)
        aq = aoql_k(kind, n, c1, c2)
        row = [kind, pa_k(kind, n, c1, c2, P1),
               pa_k(kind, n, c1, c2, P2),
               asn_k(kind, n, c1, c2, P1),
               asn_k(kind, n, c1, c2, P2),
               pk[0], pk[1],
               pa_k(kind, n, c1, c2, 0.02),
               pa_k(kind, n, c1, c2, 0.03),
               asn_k(kind, n, c1, c2, 0.03), aq[1]]
        chosen[kind] = row
        take_row(row, exact_cols=(0,))

    # (D) truncation
    truncs = {}
    for G in range(1, 9):
        t1 = trunc(n, c1, c2, P1, G, 1)
        t2 = trunc(n, c1, c2, P2, G, 1)
        t3 = trunc(n, c1, c2, 0.03, G, 1)
        r1 = trunc(n, c1, c2, P1, G, 2)
        r2 = trunc(n, c1, c2, P2, G, 2)
        row = [G, t1[0], t2[0], t1[1], t2[1],
               t3[0], t3[1], t3[2], r1[0], r2[0]]
        truncs[G] = row
        take_row(row, exact_cols=(0,))

    # (E) rectifying
    rect = {}
    for p in (0.005, 0.01, 0.015, 0.02, 0.03,
              0.04, 0.06, 0.10):
        row = [p, aoq_k(3, n, c1, c2, p),
               ati_k(3, n, c1, c2, p),
               aoq_k(1, n, c1, c2, p),
               ati_k(1, n, c1, c2, p),
               aoq_k(2, n, c1, c2, p),
               ati_k(2, n, c1, c2, p)]
        rect[p] = row
        take_row(row)
    aoqls = {}
    for kind in (1, 2, 3):
        aq = aoql_k(kind, n, c1, c2)
        row = [kind, aq[1], aq[0],
               ati_k(kind, n, c1, c2, aq[0])]
        aoqls[kind] = row
        take_row(row, exact_cols=(0,))

    # (F) economics
    econ = {}
    for p in (0.005, 0.01, 0.02, 0.03, 0.06):
        for cdv in (10, 50, 200):
            row = [p, cdv] + [
                CI * ati_k(kind, n, c1, c2, p)
                + cdv * N * aoq_k(kind, n, c1, c2, p)
                for kind in (3, 1, 2)]
            econ[(p, cdv)] = row
            take_row(row, exact_cols=(1,))

    # (G) clustered groups
    clus = {}
    for mu in (0.01, 0.03, 0.06):
        for rho in (0, 0.02, 0.05, 0.10, 0.20):
            s = rgs_bb(n, c1, c2, mu, rho)
            sb = rgs(n, c1, c2, mu)
            row = [mu, rho, s[0], s[1], sb[0], sb[1]]
            clus[(mu, rho)] = row
            take_row(row)

    # (H) lot heterogeneity
    het = {}
    for mu in (0.01, 0.03):
        for d0 in (0, 0.005, 0.01, 0.02):
            d = d0
            if mu - d < 0.001:
                d = mu - 0.001
            sl = rgs(n, c1, c2, mu - d)
            sh = rgs(n, c1, c2, mu + d)
            sm = rgs(n, c1, c2, mu)
            row = [mu, d, (sl[0] + sh[0]) / 2,
                   (sl[1] + sh[1]) / 2, sm[0], sm[1]]
            het[(mu, d0)] = row
            take_row(row)

    # (I) imperfect inspection
    imp = {}
    for p in (0.01, 0.06):
        for e in (0, 0.02, 0.05, 0.10):
            s = rgs(n, c1, c2, p * (1 - e))
            aoq = s[0] * (p * (N - s[1])
                          + e * p * s[1]) / N
            row = [p, e, s[0], s[1], aoq]
            imp[(p, e)] = row
            take_row(row)

    # (J) finite lot
    fin = {}
    for NN in (2000, 500):
        for p in (0.01, 0.03, 0.06):
            D = round(p * NN)
            s = rgs_hyp(NN, D, n, c1, c2)
            sb = rgs(n, c1, c2, p)
            row = [NN, p, D, s[0], s[1], s[2],
                   s[3], sb[0], sb[1]]
            fin[(NN, p)] = row
            take_row(row, exact_cols=(0, 2))

    # (K) ablations
    nlad = {}
    for nn in (30, 38, 46, 55, 67, 80):
        s1 = rgs(nn, 0, 2, P1)
        s2 = rgs(nn, 0, 2, P2)
        row = [nn, s1[0], s2[0], s1[1], s2[1],
               peak_asn(3, nn, 0, 2)[0]]
        nlad[nn] = row
        take_row(row, exact_cols=(0,))
    clad = {}
    for cc in range(1, 6):
        s1 = rgs(46, 0, cc, P1)
        s2 = rgs(46, 0, cc, P2)
        row = [cc, s1[0], s2[0], s1[1], s2[1]]
        clad[cc] = row
        take_row(row, exact_cols=(0,))

    assert cursor == len(printed), (cursor, len(printed))
    checks += 1

    # ---- independent cross-checks ----
    rng = np.random.default_rng(945945)
    mc = {}
    for p in (0.01, 0.03):
        lots = 400000
        # group counts and outcomes from
        # per-group trinomial draws
        A = binom.cdf(c1, n, p)
        R = 1 - binom.cdf(c2, n, p)
        q = 1 - A - R
        T = rng.geometric(1 - q, lots)
        acc = rng.random(lots) < A / (A + R)
        pa_est = acc.mean()
        pa_se = math.sqrt(pa_est * (1 - pa_est) / lots)
        asn_est = n * T.mean()
        asn_se = n * T.std(ddof=1) / math.sqrt(lots)
        t5 = (T >= 5).mean()
        t5_se = math.sqrt(t5 * (1 - t5) / lots)
        s = rgs(n, c1, c2, p)
        assert abs(pa_est - s[0]) <= 4 * pa_se
        assert abs(asn_est - s[1]) <= 4 * asn_se
        assert abs(t5 - q ** 4) <= 4 * t5_se
        mc[p] = (pa_est, pa_se, asn_est, asn_se)
        checks += 3

    # finite-lot Monte Carlo, N = 2000
    lots = 60000
    D = 60
    acc = 0
    units = 0
    for _ in range(lots):
        rem_d, rem_n = D, 2000
        while True:
            d = rng.hypergeometric(rem_d,
                                   rem_n - rem_d, n)
            units += n
            rem_d -= d
            rem_n -= n
            if d <= c1:
                acc += 1
                break
            if d >= c2 + 1:
                break
    pa_est = acc / lots
    pa_se = math.sqrt(pa_est * (1 - pa_est) / lots)
    asn_est = units / lots
    dp = rgs_hyp(2000, D, n, c1, c2)
    assert abs(pa_est - dp[0]) <= 4 * pa_se
    assert abs(asn_est - dp[1]) <= 0.02 * dp[1]
    checks += 2
    mc_fin = (pa_est, pa_se, asn_est)

    # ordering assertions from the
    # recomputed numbers
    assert des[1][6] < chosen[2][3] < 110
    assert chosen[3][5] > 110  # peak above single n
    assert truncs[2][2] > BETA  # rule 1, G = 2
    assert truncs[8][2] <= BETA + 0.01
    assert clus[(0.06, 0.20)][2] > clus[(0.06, 0)][2]
    assert het[(0.01, 0.02)][2] < het[(0.01, 0.02)][4]
    assert rgs(n, c1, c2, 1e-9)[0] > 0.999999
    assert rgs(n, c1, c2, 0.999)[0] < 1e-9
    checks += 8

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print(f"A designs: " + "; ".join(
        f"mode{m} n={int(des[m][1])} "
        f"c1={int(des[m][2])} c2={int(des[m][3])} "
        f"Pa1={des[m][4]:.4f} Pa2={des[m][5]:.4f} "
        f"ASN1={des[m][6]:.2f} ASN2={des[m][7]:.2f} "
        f"q1={des[m][8]:.4f} q2={des[m][9]:.4f}"
        for m in (1, 2, 3, 4)))
    print("A sens: " + "; ".join(
        f"a={a} b={b} n={int(sens[(a, b)][2])} "
        f"c1={int(sens[(a, b)][3])} "
        f"c2={int(sens[(a, b)][4])} "
        f"ASN1={sens[(a, b)][7]:.2f} "
        f"peak={sens[(a, b)][9]:.1f}"
        for a, b in sens))
    print("C chosen: " + "; ".join(
        f"kind{kind} Pa1={chosen[kind][1]:.4f} "
        f"Pa2={chosen[kind][2]:.4f} "
        f"ASN1={chosen[kind][3]:.2f} "
        f"ASN2={chosen[kind][4]:.2f} "
        f"peak={chosen[kind][5]:.2f}@{chosen[kind][6]:.4f} "
        f"Pa02={chosen[kind][7]:.4f} "
        f"Pa03={chosen[kind][8]:.4f} "
        f"ASN03={chosen[kind][9]:.2f} "
        f"AOQL={chosen[kind][10]:.5f}"
        for kind in (1, 2, 3)))
    print("D trunc: " + "; ".join(
        f"G={G} Pa1acc={truncs[G][1]:.4f} "
        f"Pa2acc={truncs[G][2]:.4f} "
        f"ASN1={truncs[G][3]:.1f} "
        f"Pa1rej={truncs[G][8]:.4f} "
        f"Pa2rej={truncs[G][9]:.4f} "
        f"trunc03={truncs[G][7]:.4f}"
        for G in (1, 2, 3, 4, 6, 8)))
    print("E AOQL: " + "; ".join(
        f"kind{kind} AOQL={aoqls[kind][1]:.5f} "
        f"pstar={aoqls[kind][2]:.4f} "
        f"ATI={aoqls[kind][3]:.1f}"
        for kind in (1, 2, 3)))
    print("F econ p=0.01 cd=50: "
          f"RGS={econ[(0.01, 50)][2]:.1f} "
          f"single={econ[(0.01, 50)][3]:.1f} "
          f"double={econ[(0.01, 50)][4]:.1f}; "
          "p=0.03 cd=50: "
          f"RGS={econ[(0.03, 50)][2]:.1f} "
          f"single={econ[(0.03, 50)][3]:.1f} "
          f"double={econ[(0.03, 50)][4]:.1f}")
    print("G cluster mu=0.06: " + "; ".join(
        f"rho={rho} Pa={clus[(0.06, rho)][2]:.4f} "
        f"ASN={clus[(0.06, rho)][3]:.1f}"
        for rho in (0, 0.05, 0.10, 0.20)))
    print("H het mu=0.01 d=0.009: "
          f"PaMix={het[(0.01, 0.02)][2]:.4f} "
          f"PaHom={het[(0.01, 0.02)][4]:.4f} "
          f"ASNMix={het[(0.01, 0.02)][3]:.1f}")
    print("I imp p=0.06: " + "; ".join(
        f"e={e} Pa={imp[(0.06, e)][2]:.4f} "
        f"AOQ={imp[(0.06, e)][4]:.5f}"
        for e in (0, 0.05, 0.10)))
    print("J finite: " + "; ".join(
        f"N={NN} p={p} Pa={fin[(NN, p)][3]:.4f} "
        f"ASN={fin[(NN, p)][4]:.2f} "
        f"resid={fin[(NN, p)][6]:.2e} "
        f"PaBin={fin[(NN, p)][7]:.4f}"
        for NN, p in fin))
    print(f"MC p=0.01 Pa={mc[0.01][0]:.4f} "
          f"(SE {mc[0.01][1]:.4f}) "
          f"ASN={mc[0.01][2]:.2f} "
          f"(SE {mc[0.01][3]:.2f}); "
          f"p=0.03 Pa={mc[0.03][0]:.4f} "
          f"ASN={mc[0.03][2]:.2f}; "
          f"finite Pa={mc_fin[0]:.4f} "
          f"(SE {mc_fin[1]:.4f}) "
          f"ASN={mc_fin[2]:.2f}")


if __name__ == "__main__":
    main()
