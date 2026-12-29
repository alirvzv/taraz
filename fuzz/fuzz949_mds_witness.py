#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for chain949.m
(multiple deferred state sampling,
step 949).

The acceptance thread already held
single sampling (acceptsamp.m), Wald
SPRT (sprt.m), variables
(varsamp889.m), double
(doublesamp893.m), multiple at SPRT
group boundaries (multisamp897.m),
skip-lot (skiplot901.m), Dodge chain
ChSP-1 (chain905.m), the continuous
chain 909-941 and repetitive group
sampling (chain945.m); curtailed
inspection already sits inside the
double and multiple plans.  MDS
(Wortham and Baker 1976) is the
mechanism none of them has: accept
outright at d <= c1, reject outright
at d > c2, and in the deferred zone
accept only if the previous m lots
were all accepted.

The .m script uses the closed-form
stationary probabilities
pi_j = pi_0 A^j, pi_m = pi_0 A^m/R
with a pmf-recurrence binomial tail.
This witness does NOT: A and B come
from scipy.stats.binom, the
stationary distribution is the
solution of the Markov transition
matrix by linear solve, every design
search is repeated on a wider domain
(n to 400, c1 to 10, c2 to 12, m to
8) with the optimum asserted
unchanged, transients by explicit
distribution iteration from the
matrix, beta-binomial samples from
scipy.stats.betabinom, the finite
lot from scipy.stats.hypergeom,
peaks and AOQL by scipy bounded
optimisation.

Independent cross-checks beyond
recomputation: (1) seeded Monte
Carlo of whole lot streams (designed
plan, p = 0.01 and p = 0.03, after
burn-in) against exact Pa and the
armed fraction pi_m, within 4 SE by
batch means; (2) Monte Carlo of the
cold start and of the p1-to-p2 shift,
many streams lot by lot, against
the transient Pa(t); (3) the m = 1
identity Pa_MDS = Pa_RGS asserted
from recomputed numbers, with
ASN_MDS < ASN_RGS; (4) ordering
assertions read off the recomputed
numbers, not assumed: MDS n below
double ASN(p1) and single n, cold
start Pa(1) at p1 far below the
steady Pa, first shifted lot at p2
far above beta, clustering and
persistent heterogeneity moving Pa
toward 1/2 at the design points;
(5) Pa -> 1 as p -> 0, Pa -> 0 as
p -> 1, stationary probabilities
summing to 1.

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


def stationary(A, B, m):
    """Stationary state distribution by
    linear solve on the transition
    matrix; state s = preceding
    consecutive accepted lots capped
    at m."""
    P = np.zeros((m + 1, m + 1))
    for s in range(m + 1):
        acc = A + B if s == m else A
        P[s, min(s + 1, m)] += acc
        P[s, 0] += 1 - acc
    M = P.T - np.eye(m + 1)
    M[-1, :] = 1.0
    rhs = np.zeros(m + 1)
    rhs[-1] = 1.0
    return np.linalg.solve(M, rhs), P


def mds_ab(A, B, m):
    pi, _ = stationary(A, B, m)
    return A + B * pi[m], pi[m], pi


def mds(n, c1, c2, m, p):
    A = binom.cdf(c1, n, p)
    B = binom.cdf(c2, n, p) - A
    pa, pim, _ = mds_ab(A, B, m)
    return pa, pim, A, B, 1 - A - B


def pa_s(p):
    return binom.cdf(3, 110, p)


def pa_d(p):
    return (binom.cdf(1, 67, p)
            + binom.pmf(2, 67, p)
            * binom.cdf(1, 67, p))


def asn_d(p):
    return 67 + 67 * binom.pmf(2, 67, p)


def pa_r(p):
    A = binom.cdf(0, 46, p)
    R = 1 - binom.cdf(2, 46, p)
    return A / (A + R)


def asn_r(p):
    A = binom.cdf(0, 46, p)
    R = 1 - binom.cdf(2, 46, p)
    return 46 / (A + R)


def pa_k(kind, n, c1, c2, m, p):
    if kind == 1:
        return pa_s(p)
    if kind == 2:
        return pa_d(p)
    if kind == 3:
        return pa_r(p)
    return mds(n, c1, c2, m, p)[0]


def asn_k(kind, n, c1, c2, m, p):
    if kind == 1:
        return 110.0
    if kind == 2:
        return asn_d(p)
    if kind == 3:
        return asn_r(p)
    return float(n)


def peak_asn(kind, n, c1, c2, m):
    if kind == 1:
        return 110.0, 0.0
    if kind == 4:
        return float(n), 0.0
    r = minimize_scalar(
        lambda p: -asn_k(kind, n, c1, c2, m, p),
        bounds=(0.001, 0.2), method="bounded",
        options={"xatol": 1e-12})
    return -r.fun, r.x


def aoq_k(kind, n, c1, c2, m, p, NN=N):
    return (p * pa_k(kind, n, c1, c2, m, p)
            * (NN - asn_k(kind, n, c1, c2, m, p))
            / NN)


def ati_k(kind, n, c1, c2, m, p, NN=N):
    asn = asn_k(kind, n, c1, c2, m, p)
    return asn + (1 - pa_k(kind, n, c1, c2, m, p)) \
        * (NN - asn)


def aoql_k(kind, n, c1, c2, m, NN=N):
    r = minimize_scalar(
        lambda p: -aoq_k(kind, n, c1, c2, m, p, NN),
        bounds=(0.0001, 0.25), method="bounded",
        options={"xatol": 1e-12})
    return r.x, -r.fun


def design(alpha, beta, mode):
    """Wider-domain lexicographic design
    (n = 5..400, m = 1..8, c2 = 1..12,
    c1 = 0..10); first feasible plan in
    tie-break order is the optimum.
    A/B from scipy cdf tables; Pa from
    the Markov stationary solve."""
    mmax = 2 if mode == 3 else 1 if mode == 4 else 8
    for n in range(5, 401):
        cdf1 = binom.cdf(np.arange(13), n, P1)
        cdf2 = binom.cdf(np.arange(13), n, P2)
        for m in range(1, mmax + 1):
            for c2 in range(1, 13):
                for c1 in range(0, min(c2, 11)):
                    if mode == 2 and c1 < 1:
                        continue
                    if mds_ab(cdf1[c1],
                              cdf1[c2] - cdf1[c1],
                              m)[0] < 1 - alpha:
                        continue
                    if mds_ab(cdf2[c1],
                              cdf2[c2] - cdf2[c1],
                              m)[0] > beta:
                        continue
                    return n, c1, c2, m
    raise AssertionError("no design")


def transient(n, c1, c2, m, p, dist0, T=12):
    """Lot-by-lot Pa(t) by explicit
    distribution iteration."""
    A = binom.cdf(c1, n, p)
    B = binom.cdf(c2, n, p) - A
    _, P = stationary(A, B, m)
    dist = np.array(dist0, dtype=float)
    out = []
    for _ in range(T):
        acc = np.array([A] * m + [A + B])
        out.append(float(dist @ acc))
        dist = dist @ P
    return out


def mds_bb(n, c1, c2, m, mu, rho):
    if rho == 0:
        s = mds(n, c1, c2, m, mu)
        return s[0], s[1]
    ab = 1 / rho - 1
    aa, bb = mu * ab, (1 - mu) * ab
    A = betabinom.cdf(c1, n, aa, bb)
    B = betabinom.cdf(c2, n, aa, bb) - A
    pa, pim, _ = mds_ab(A, B, m)
    return pa, pim


def mds_hyp(NN, D, n, c1, c2, m):
    A = hypergeom.cdf(c1, NN, D, n)
    B = hypergeom.cdf(c2, NN, D, n) - A
    pa, pim, _ = mds_ab(A, B, m)
    return pa, pim, A


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "chain949.m")) as fh:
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
        n, c1, c2, m = design(ALPHA, BETA, mode)
        s1 = mds(n, c1, c2, m, P1)
        s2 = mds(n, c1, c2, m, P2)
        row = [mode, n, c1, c2, m, s1[0], s2[0],
               s1[1], s2[1], s1[3] * s1[1] / s1[0], n]
        des[mode] = row
        take_row(row, exact_cols=(0, 1, 2, 3, 4, 10))
    n, c1, c2, m = (int(des[1][1]), int(des[1][2]),
                    int(des[1][3]), int(des[1][4]))
    checks += 1  # wider domain, same optimum

    sens = {}
    for alpha, beta in ((0.01, 0.10), (0.05, 0.05),
                        (0.10, 0.10), (0.05, 0.20)):
        dn, dc1, dc2, dm = design(alpha, beta, 1)
        s1 = mds(dn, dc1, dc2, dm, P1)
        s2 = mds(dn, dc1, dc2, dm, P2)
        row = [alpha, beta, dn, dc1, dc2, dm,
               s1[0], s2[0], s1[1], s2[1], dn]
        sens[(alpha, beta)] = row
        take_row(row, exact_cols=(2, 3, 4, 5, 10))

    # (B) curves
    curves = {}
    for p in (0.001, 0.002, 0.005, 0.01, 0.015,
              0.02, 0.03, 0.04, 0.06, 0.08,
              0.10, 0.15):
        s = mds(n, c1, c2, m, p)
        pa = s[0]
        both = pa - (1 - pa) * s[2]
        corr = (both - pa * pa) / (pa * (1 - pa))
        row = [p, pa, s[1], s[2], s[2] + s[3],
               s[3] * s[1] / pa, pa_s(p), pa_d(p),
               pa_r(p), asn_d(p), corr]
        curves[p] = row
        take_row(row)

    # (C) chosen plans
    chosen = {}
    for kind in (1, 2, 3, 4):
        pk = peak_asn(kind, n, c1, c2, m)
        aq = aoql_k(kind, n, c1, c2, m)
        row = [kind, pa_k(kind, n, c1, c2, m, P1),
               pa_k(kind, n, c1, c2, m, P2),
               asn_k(kind, n, c1, c2, m, P1),
               asn_k(kind, n, c1, c2, m, P2),
               pk[0], pk[1],
               pa_k(kind, n, c1, c2, m, 0.02),
               pa_k(kind, n, c1, c2, m, 0.03),
               asn_k(kind, n, c1, c2, m, 0.03), aq[1]]
        chosen[kind] = row
        take_row(row, exact_cols=(0,))

    # (D) transient
    pi1, _ = stationary(binom.cdf(c1, n, P1),
                        binom.cdf(c2, n, P1)
                        - binom.cdf(c1, n, P1), m)
    trans = {}
    for sc, p in ((1, P1), (2, P2), (3, P2),
                  (4, 0.03)):
        dist0 = ([1.0] + [0.0] * m if sc <= 2
                 else list(pi1))
        pats = transient(n, c1, c2, m, p, dist0)
        steady = mds(n, c1, c2, m, p)[0]
        cum = 0.0
        for t, pat in enumerate(pats, start=1):
            cum += pat
            row = [sc, t, pat, cum / t, steady]
            trans[(sc, t)] = row
            take_row(row, exact_cols=(0, 1))

    # (E) rectifying
    rect = {}
    for p in (0.005, 0.01, 0.015, 0.02, 0.03,
              0.04, 0.06, 0.10):
        row = [p] + [v for kind in (4, 1, 2, 3)
                     for v in (aoq_k(kind, n, c1, c2,
                                     m, p),
                               ati_k(kind, n, c1, c2,
                                     m, p))]
        rect[p] = row
        take_row(row)
    aoqls = {}
    for kind in (1, 2, 3, 4):
        aq = aoql_k(kind, n, c1, c2, m)
        row = [kind, aq[1], aq[0],
               ati_k(kind, n, c1, c2, m, aq[0])]
        aoqls[kind] = row
        take_row(row, exact_cols=(0,))

    # (F) economics
    econ = {}
    for p in (0.005, 0.01, 0.02, 0.03, 0.06):
        for cdv in (10, 50, 200):
            row = [p, cdv] + [
                CI * ati_k(kind, n, c1, c2, m, p)
                + cdv * N * aoq_k(kind, n, c1, c2,
                                  m, p)
                for kind in (4, 1, 2, 3)]
            econ[(p, cdv)] = row
            take_row(row, exact_cols=(1,))

    # (G) clustered samples
    clus = {}
    for mu in (0.01, 0.03, 0.06):
        for rho in (0, 0.02, 0.05, 0.10, 0.20):
            s = mds_bb(n, c1, c2, m, mu, rho)
            sb = mds(n, c1, c2, m, mu)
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
            sl = mds(n, c1, c2, m, mu - d)
            sh = mds(n, c1, c2, m, mu + d)
            sm = mds(n, c1, c2, m, mu)
            ab = mds_ab((sl[2] + sh[2]) / 2,
                        (sl[3] + sh[3]) / 2, m)
            row = [mu, d, ab[0], ab[1],
                   (sl[0] + sh[0]) / 2, sm[0], sm[1]]
            het[(mu, d0)] = row
            take_row(row)

    # (I) imperfect inspection
    imp = {}
    for p in (0.01, 0.06):
        for e in (0, 0.02, 0.05, 0.10):
            s = mds(n, c1, c2, m, p * (1 - e))
            aoq = s[0] * (p * (N - n) + e * p * n) / N
            row = [p, e, s[0], s[1], aoq]
            imp[(p, e)] = row
            take_row(row)

    # (J) finite lot
    fin = {}
    for NN in (2000, 500):
        for p in (0.01, 0.03, 0.06):
            D = round(p * NN)
            s = mds_hyp(NN, D, n, c1, c2, m)
            sb = mds(n, c1, c2, m, p)
            row = [NN, p, D, s[0], s[1], sb[0],
                   sb[1], s[2]]
            fin[(NN, p)] = row
            take_row(row, exact_cols=(0, 2))

    # (K) ablations
    mlad = {}
    for mm in range(1, 7):
        s1 = mds(n, c1, c2, mm, P1)
        s2 = mds(n, c1, c2, mm, P2)
        row = [mm, s1[0], s2[0], s1[1], s2[1]]
        mlad[mm] = row
        take_row(row, exact_cols=(0,))
    nlad = {}
    for nn in (30, 34, 38, 42, 46, 55):
        s1 = mds(nn, c1, c2, m, P1)
        s2 = mds(nn, c1, c2, m, P2)
        row = [nn, s1[0], s2[0], s1[1]]
        nlad[nn] = row
        take_row(row, exact_cols=(0,))
    clad = {}
    for cc in range(1, 6):
        s1 = mds(n, c1, cc, m, P1)
        s2 = mds(n, c1, cc, m, P2)
        row = [cc, s1[0], s2[0], s1[1], s2[1]]
        clad[cc] = row
        take_row(row, exact_cols=(0,))

    # (L) m = 1 identity against RGS
    ident = {}
    for p in (0.005, 0.01, 0.02, 0.03, 0.06, 0.10):
        s = mds(46, 0, 2, 1, p)
        row = [p, s[0], pa_r(p), s[0] - pa_r(p),
               46, asn_r(p)]
        ident[p] = row
        take_row(row, exact_cols=(4,))

    assert cursor == len(printed), (cursor, len(printed))
    checks += 1

    # ---- independent cross-checks ----
    rng = np.random.default_rng(949949)
    mc = {}
    for p in (0.01, 0.03):
        # one long stream, batch means for
        # the standard error under serial
        # dependence; 1000-lot burn-in
        lots = 2000000
        d = rng.binomial(n, p, lots)
        acc = np.zeros(lots, dtype=bool)
        armed = np.zeros(lots, dtype=bool)
        s = 0
        for t in range(lots):
            armed[t] = s >= m
            a = d[t] <= c1 or (d[t] <= c2 and s >= m)
            acc[t] = a
            s = min(s + 1, m) if a else 0
        acc = acc[1000:]
        armed = armed[1000:]
        batches = acc.reshape(100, -1).mean(axis=1)
        pa_est = acc.mean()
        pa_se = batches.std(ddof=1) / math.sqrt(100)
        ab = armed.reshape(100, -1).mean(axis=1)
        pim_est = armed.mean()
        pim_se = ab.std(ddof=1) / math.sqrt(100)
        exact = mds(n, c1, c2, m, p)
        assert abs(pa_est - exact[0]) <= 4 * pa_se
        assert abs(pim_est - exact[1]) <= 4 * pim_se
        mc[p] = (pa_est, pa_se, pim_est, pim_se)
        checks += 2

    # cold-start and shift Monte Carlo:
    # many streams, lot by lot
    streams = 200000
    mc_tr = {}
    for sc, p, armed0 in ((1, P1, False),
                          (3, P2, None)):
        if armed0 is None:
            # initial state drawn from the
            # p1 stationary distribution
            state = rng.choice(
                m + 1, size=streams, p=pi1)
        else:
            state = np.zeros(streams, dtype=int)
        est = []
        for t in range(1, 13):
            d = rng.binomial(n, p, streams)
            a = (d <= c1) | ((d <= c2)
                             & (state >= m))
            est.append(a.mean())
            state = np.where(a, np.minimum(state + 1, m), 0)
        for t in (1, 4, 12):
            exact = trans[(sc, t)][2]
            se = math.sqrt(est[t - 1]
                           * (1 - est[t - 1]) / streams)
            assert abs(est[t - 1] - exact) <= 4 * se
            checks += 1
        mc_tr[sc] = est

    # ordering and identity assertions
    # from the recomputed numbers
    assert n < chosen[2][3] < 110
    assert n < chosen[3][3]  # below RGS ASN(p1)
    assert all(abs(ident[p][3]) < 1e-12
               for p in ident)
    assert all(ident[p][4] < ident[p][5]
               for p in ident)
    assert trans[(1, 1)][2] < 0.75  # cold start
    assert trans[(1, 12)][2] < des[1][5]
    assert trans[(3, 1)][2] > 5 * BETA  # shift lag
    assert trans[(3, 6)][2] > BETA
    assert trans[(3, 12)][2] > trans[(3, 12)][4]
    assert clus[(0.06, 0.20)][2] > clus[(0.06, 0)][2]
    assert het[(0.01, 0.02)][4] < het[(0.01, 0.02)][5]
    assert mds(n, c1, c2, m, 1e-9)[0] > 0.999999
    assert mds(n, c1, c2, m, 0.999)[0] < 1e-9
    pi, _ = stationary(binom.cdf(c1, n, 0.03),
                       binom.cdf(c2, n, 0.03)
                       - binom.cdf(c1, n, 0.03), m)
    assert abs(pi.sum() - 1) < 1e-12
    checks += 14

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print(f"A designs: " + "; ".join(
        f"mode{mode} n={int(des[mode][1])} "
        f"c1={int(des[mode][2])} c2={int(des[mode][3])} "
        f"m={int(des[mode][4])} Pa1={des[mode][5]:.4f} "
        f"Pa2={des[mode][6]:.4f} pim1={des[mode][7]:.4f} "
        f"pim2={des[mode][8]:.4f} "
        f"rescue1={des[mode][9]:.4f}"
        for mode in (1, 2, 3, 4)))
    print("A sens: " + "; ".join(
        f"a={a} b={b} n={int(sens[(a, b)][2])} "
        f"c1={int(sens[(a, b)][3])} "
        f"c2={int(sens[(a, b)][4])} "
        f"m={int(sens[(a, b)][5])} "
        f"Pa1={sens[(a, b)][6]:.4f} "
        f"Pa2={sens[(a, b)][7]:.4f}"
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
        for kind in (1, 2, 3, 4)))
    print("B curves: " + "; ".join(
        f"p={p} Pa={curves[p][1]:.4f} "
        f"pim={curves[p][2]:.4f} A={curves[p][3]:.4f} "
        f"A+B={curves[p][4]:.4f} "
        f"rescue={curves[p][5]:.4f} "
        f"corr={curves[p][10]:.4f}"
        for p in (0.01, 0.02, 0.03, 0.06)))
    print("D transient: " + "; ".join(
        f"sc{sc} Pa1={trans[(sc, 1)][2]:.4f} "
        f"Pa4={trans[(sc, 4)][2]:.4f} "
        f"Pa12={trans[(sc, 12)][2]:.4f} "
        f"cum12={trans[(sc, 12)][3]:.4f} "
        f"steady={trans[(sc, 12)][4]:.4f}"
        for sc in (1, 2, 3, 4)))
    print("E AOQL: " + "; ".join(
        f"kind{kind} AOQL={aoqls[kind][1]:.5f} "
        f"pstar={aoqls[kind][2]:.4f} "
        f"ATI={aoqls[kind][3]:.1f}"
        for kind in (1, 2, 3, 4)))
    print("F econ p=0.01 cd=50: "
          f"MDS={econ[(0.01, 50)][2]:.1f} "
          f"single={econ[(0.01, 50)][3]:.1f} "
          f"double={econ[(0.01, 50)][4]:.1f} "
          f"RGS={econ[(0.01, 50)][5]:.1f}; "
          "p=0.03 cd=50: "
          f"MDS={econ[(0.03, 50)][2]:.1f} "
          f"single={econ[(0.03, 50)][3]:.1f} "
          f"double={econ[(0.03, 50)][4]:.1f} "
          f"RGS={econ[(0.03, 50)][5]:.1f}; "
          "p=0.06 cd=50: "
          f"MDS={econ[(0.06, 50)][2]:.1f} "
          f"single={econ[(0.06, 50)][3]:.1f}")
    print("G cluster mu=0.06: " + "; ".join(
        f"rho={rho} Pa={clus[(0.06, rho)][2]:.4f} "
        f"pim={clus[(0.06, rho)][3]:.4f}"
        for rho in (0, 0.05, 0.10, 0.20)))
    print("G cluster mu=0.01: " + "; ".join(
        f"rho={rho} Pa={clus[(0.01, rho)][2]:.4f}"
        for rho in (0, 0.05, 0.10, 0.20)))
    print("H het mu=0.01 d=0.009: "
          f"PaIid={het[(0.01, 0.02)][2]:.4f} "
          f"PaPersist={het[(0.01, 0.02)][4]:.4f} "
          f"PaHom={het[(0.01, 0.02)][5]:.4f}; "
          "mu=0.03 d=0.02: "
          f"PaIid={het[(0.03, 0.02)][2]:.4f} "
          f"PaPersist={het[(0.03, 0.02)][4]:.4f} "
          f"PaHom={het[(0.03, 0.02)][5]:.4f}")
    print("I imp p=0.06: " + "; ".join(
        f"e={e} Pa={imp[(0.06, e)][2]:.4f} "
        f"AOQ={imp[(0.06, e)][4]:.5f}"
        for e in (0, 0.05, 0.10)))
    print("J finite: " + "; ".join(
        f"N={NN} p={p} Pa={fin[(NN, p)][3]:.4f} "
        f"pim={fin[(NN, p)][4]:.4f} "
        f"PaBin={fin[(NN, p)][5]:.4f}"
        for NN, p in fin))
    print("K m ladder: " + "; ".join(
        f"m={mm} Pa1={mlad[mm][1]:.4f} "
        f"Pa2={mlad[mm][2]:.4f}"
        for mm in range(1, 7)))
    print("L identity: " + "; ".join(
        f"p={p} Pa={ident[p][1]:.4f} "
        f"diff={ident[p][3]:.2e} "
        f"ASNrgs={ident[p][5]:.2f}"
        for p in ident))
    print(f"MC p=0.01 Pa={mc[0.01][0]:.4f} "
          f"(SE {mc[0.01][1]:.4f}) "
          f"pim={mc[0.01][2]:.4f} "
          f"(SE {mc[0.01][3]:.4f}); "
          f"p=0.03 Pa={mc[0.03][0]:.4f} "
          f"(SE {mc[0.03][1]:.4f}) "
          f"pim={mc[0.03][2]:.4f}; "
          f"cold MC Pa1={mc_tr[1][0]:.4f} "
          f"Pa12={mc_tr[1][11]:.4f}; "
          f"shift MC Pa1={mc_tr[3][0]:.4f} "
          f"Pa12={mc_tr[3][11]:.4f}")


if __name__ == "__main__":
    main()
