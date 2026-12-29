#!/usr/bin/env python3
"""Independent witness for chain905.m (Dodge
chain sampling, ChSP-1: sample size n, chain
length i, OC/AOQ/ATI, design at two
characteristic points, comparison with the
equivalent single plan, stream dynamics,
lot-to-lot heterogeneity, finite lots).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script: P0 and P1 come from scipy binom pmf
(script: closed powers), the finite-lot
probabilities from scipy hypergeom pmf
(script: product formula and ratio), the
heterogeneity moments from scipy quad over
the Beta density (script: betaln closed
form), and every design search is repeated
over the same grids.  An optimum or an
infeasibility found by the script must be
reproduced here.

Independent cross-checks beyond recomputation:
(1) seeded Monte Carlo of the lot stream
(n=15, i=2, p=0.03, 2M lots, batch-means SE)
against exact Pa, and the empirical rejection
rate of the lot after a d=1 lot against the
exact 1-P0, both within 4 SE; (2) the chain
OC lies strictly between the c=0 and c=1
single plans at the same n on a p grid, and
tends to c=0 as i grows; (3) the c=0 plan is
infeasible at the two points by monotonicity
(n >= 15 for beta forces Pa(p1) < 0.95), so
the chain rescue is what makes a 15-unit
sample feasible at all; (4) p2 = 0.10 stays
infeasible on a wider search (n to 500,
i to 30) than the script's grid.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy.integrate import quad
from scipy.stats import beta as beta_dist, binom, hypergeom

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, ALPHA, P2, BETA, NLOT = 0.01, 0.05, 0.15, 0.10, 1000


def pachain(n, i, p):
    p0 = float(binom.pmf(0, n, p))
    p1_ = float(binom.pmf(1, n, p))
    return p0 + p1_ * p0 ** i


def design_chain(p1, alpha, p2, beta, nmax=200, imax=8):
    for n in range(2, nmax + 1):
        for i in range(1, imax + 1):
            if pachain(n, i, p1) >= 1 - alpha and \
                    pachain(n, i, p2) <= beta:
                return [n, i, pachain(n, i, p1),
                        pachain(n, i, p2)]
    return [0, 0, 0, 0]


def design_i(i, p1, alpha, p2, beta):
    for n in range(2, 201):
        if pachain(n, i, p1) >= 1 - alpha and \
                pachain(n, i, p2) <= beta:
            return [n, pachain(n, i, p1), pachain(n, i, p2)]
    return [0, 0, 0]


def design_single(c, p1, alpha, p2, beta):
    for n in range(2, 301):
        if binom.cdf(c, n, p1) >= 1 - alpha and \
                binom.cdf(c, n, p2) <= beta:
            return [n, float(binom.cdf(c, n, p1)),
                    float(binom.cdf(c, n, p2))]
    return [0, 0, 0]


def main():
    with open(os.path.join(HERE, "chain905.m")) as fh:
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
    take_row([P1, ALPHA, P2, BETA, NLOT], exact_cols=(4,))

    # (A) ladder
    ladder = {}
    for n in (10, 15, 20, 25, 30):
        for i in (1, 2, 3, 5):
            row = [n, i, pachain(n, i, P1),
                   pachain(n, i, 0.03),
                   pachain(n, i, 0.06),
                   pachain(n, i, P2),
                   float(binom.pmf(0, n, 0.03)) ** i,
                   float(binom.cdf(1, n, P2))]
            ladder[(n, i)] = row
            take_row(row, exact_cols=(0, 1))
    # headline cells: designed plan meets both
    # risks; i=3 at n=15 already fails producer
    assert ladder[(15, 2)][2] >= 1 - ALPHA
    assert ladder[(15, 2)][5] <= BETA
    assert ladder[(15, 3)][2] < 1 - ALPHA
    assert ladder[(15, 1)][5] > BETA

    # (B) OC of designed plans
    oc = {}
    for p in (0.001, 0.005, 0.01, 0.02, 0.03, 0.05,
              0.06, 0.08, 0.10, 0.12, 0.15, 0.20):
        pac = pachain(15, 2, p)
        pas = float(binom.cdf(1, 25, p))
        oc[p] = (pac, pas)
        take_row([p, pac, pas, float(binom.pmf(0, 15, p)),
                  p * pac * (NLOT - 15) / NLOT,
                  15 + (1 - pac) * (NLOT - 15),
                  p * pas * (NLOT - 25) / NLOT,
                  25 + (1 - pas) * (NLOT - 25)])

    # (C) design
    per_i = {}
    for i in range(1, 9):
        r = design_i(i, P1, ALPHA, P2, BETA)
        per_i[i] = r
        take_row([i] + r, exact_cols=(0, 1))
    per_c = {}
    for c in range(0, 5):
        r = design_single(c, P1, ALPHA, P2, BETA)
        per_c[c] = r
        take_row([c] + r, exact_cols=(0, 1))
    dc = design_chain(P1, ALPHA, P2, BETA)
    ds = design_single(1, P1, ALPHA, P2, BETA)
    pac1 = pachain(dc[0], dc[1], P1)
    pas1 = float(binom.cdf(1, ds[0], P1))
    take_row([dc[0], dc[1], dc[2], dc[3], ds[0], 1,
              ds[1], ds[2], dc[0] / ds[0],
              dc[0] + (1 - pac1) * (NLOT - dc[0]),
              ds[0] + (1 - pas1) * (NLOT - ds[0])],
             exact_cols=(0, 1, 4, 5))
    assert dc[0] == 15 and dc[1] == 2 and ds[0] == 25
    assert per_c[0][0] == 0  # c=0 infeasible

    # (D) sensitivity
    sens_p2 = {}
    for pp2 in (0.08, 0.10, 0.12, 0.15, 0.20):
        r = design_chain(P1, ALPHA, pp2, BETA)
        sens_p2[pp2] = r
        take_row([pp2] + r, exact_cols=(1, 2))
    sens_beta = {}
    for bb in (0.02, 0.05, 0.10, 0.20):
        r = design_chain(P1, ALPHA, P2, bb)
        sens_beta[bb] = r
        take_row([bb] + r, exact_cols=(1, 2))
    assert sens_p2[0.08][0] == 0 and sens_p2[0.10][0] == 0
    assert sens_beta[0.02][0] == 0

    # (E) AOQL
    aoql = {}
    for typ, n, par in ((1, 15, 2), (1, 16, 1), (2, 25, 1),
                        (3, 15, 0), (1, 15, 5)):
        best, pstar = -1.0, 0.0
        for t in range(1, 3001):
            p = t * 0.0001
            if typ == 1:
                pa = pachain(n, par, p)
            elif typ == 2:
                pa = float(binom.cdf(par, n, p))
            else:
                pa = float(binom.pmf(0, n, p))
            v = p * pa * (NLOT - n) / NLOT
            if v > best:
                best, pstar = v, p
        aoql[(typ, n, par)] = (pstar, best)
        take_row([typ, n, par, pstar, best],
                 exact_cols=(0, 1, 2))
    assert aoql[(1, 15, 2)][1] < aoql[(2, 25, 1)][1]

    # (F) stream dynamics
    dyn = {}
    for p in (0.01, 0.03, 0.06, 0.15):
        n, i = 15, 2
        p0 = float(binom.pmf(0, n, p))
        p1_ = float(binom.pmf(1, n, p))
        pa = p0 + p1_ * p0 ** i
        dyn[p] = (p0, p1_, pa)
        take_row([p, p0, p1_, pa, p0 ** i,
                  p1_ * p0 ** i / pa, 1.0 / (1.0 - pa),
                  1.0 - p0,
                  1.0 - p0 - p1_ + p1_ * (1.0 - p0)])

    # (G) heterogeneity via quad
    het = {}
    for mu in (0.01, 0.03, 0.06):
        for rho in (0.02, 0.05, 0.10):
            ss = (1.0 - rho) / rho
            a, b = mu * ss, (1.0 - mu) * ss
            e0 = quad(lambda p: (1 - p) ** 15
                      * beta_dist.pdf(p, a, b), 0, 1)[0]
            e1 = quad(lambda p: 15 * p * (1 - p) ** 14
                      * beta_dist.pdf(p, a, b), 0, 1)[0]
            het[(mu, rho)] = (e0, e1, e0 + e1 * e0 ** 2)
            take_row([mu, rho, e0, e1, e0 + e1 * e0 ** 2,
                      pachain(15, 2, mu)], tol=2e-6)

    # (H) finite lots via hypergeom
    fin = {}
    for nn in (1000, 100):
        for p in (0.01, 0.03, 0.06, 0.15):
            d = round(p * nn)
            p0h = float(hypergeom.pmf(0, nn, d, 15))
            p1h = float(hypergeom.pmf(1, nn, d, 15))
            pah = p0h + p1h * p0h ** 2
            pab = pachain(15, 2, p)
            fin[(nn, p)] = pah - pab
            take_row([nn, p, d, p0h, p1h, pah, pab,
                      pah - pab], exact_cols=(0, 2))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- cross-checks beyond recomputation ----
    # (2) chain OC between c=0 and c=1; i -> inf
    for t in range(1, 201):
        p = t * 0.001
        lo = float(binom.pmf(0, 15, p))
        hi = float(binom.cdf(1, 15, p))
        assert lo < pachain(15, 2, p) < hi
    checks += 1
    assert abs(pachain(15, 200, 0.03)
               - float(binom.pmf(0, 15, 0.03))) < 1e-12
    checks += 1
    # (3) c=0 infeasible by monotonicity: beta
    # needs (1-p2)^n <= 0.10, i.e. n >= 15, and
    # then Pa(p1) = 0.99^n <= 0.99^15 < 0.95
    assert (1 - P2) ** 14 > BETA >= (1 - P2) ** 15
    assert (1 - P1) ** 15 < 1 - ALPHA
    checks += 2
    # (4) p2 = 0.10 infeasible on a wider grid
    assert design_chain(P1, ALPHA, 0.10, BETA,
                        nmax=500, imax=30)[0] == 0
    checks += 1

    # (1) Monte Carlo lot stream, batch-means SE
    rng = np.random.default_rng(905)
    lots, batches = 2_000_000, 100
    per = (lots - 2) // batches
    d = rng.binomial(15, 0.03, lots)
    clean = (d == 0)
    prev1 = np.zeros(lots, dtype=bool)
    prev2 = np.zeros(lots, dtype=bool)
    prev1[1:] = clean[:-1]
    prev2[2:] = clean[:-2]
    accepted = clean | ((d == 1) & prev1 & prev2)
    accepted[:2] = clean[:2]  # no history yet
    exact_pa = dyn[0.03][2]
    est = float(accepted[2:].mean())
    bmeans = accepted[2:2 + batches * per] \
        .reshape(batches, per).mean(axis=1)
    se = float(bmeans.std(ddof=1) / math.sqrt(batches))
    assert abs(est - exact_pa) < 4 * se, (est, exact_pa, se)
    checks += 1
    # rejection of the lot after a d=1 lot: the
    # chain is broken, so only d=0 accepts
    idx = np.where(d[:-1] == 1)[0]
    rej_next = ~accepted[idx + 1]
    est_r = float(rej_next.mean())
    se_r = math.sqrt(est_r * (1 - est_r) / len(idx))
    exact_r = 1.0 - dyn[0.03][0]
    assert abs(est_r - exact_r) < 4 * se_r, \
        (est_r, exact_r, se_r)
    checks += 1

    print(f"PASS {checks}/{checks}")
    print(f"C chain n={dc[0]} i={dc[1]} Pa(p1)={dc[2]:.4f} "
          f"Pa(p2)={dc[3]:.4f}; single n={ds[0]} c=1 "
          f"Pa(p1)={ds[1]:.4f} Pa(p2)={ds[2]:.4f}; "
          f"ASN ratio={dc[0] / ds[0]:.2f}")
    print(f"B Pa(0.03) chain={oc[0.03][0]:.4f} "
          f"single={oc[0.03][1]:.4f}; Pa(0.06) "
          f"chain={oc[0.06][0]:.4f} single={oc[0.06][1]:.4f}")
    print("D p2 designs: " + "; ".join(
        f"{pp2}/n={r[0]}/i={r[1]}"
        for pp2, r in sens_p2.items()))
    print("D beta designs: " + "; ".join(
        f"{bb}/n={r[0]}/i={r[1]}"
        for bb, r in sens_beta.items()))
    print(f"E AOQL chain={aoql[(1, 15, 2)][1]:.5f} at "
          f"p={aoql[(1, 15, 2)][0]:.4f}; single="
          f"{aoql[(2, 25, 1)][1]:.5f} at "
          f"p={aoql[(2, 25, 1)][0]:.4f}")
    print(f"F p=0.03 rescue share="
          f"{dyn[0.03][1] * dyn[0.03][0] ** 2 / dyn[0.03][2]:.4f} "
          f"mean gap={1.0 / (1.0 - dyn[0.03][2]):.2f} lots")
    print(f"G het mu=0.06 rho=0.05 Pa={het[(0.06, 0.05)][2]:.4f} "
          f"vs homogeneous {pachain(15, 2, 0.06):.4f}; "
          f"mu=0.01 rho=0.05 Pa={het[(0.01, 0.05)][2]:.4f} "
          f"vs {pachain(15, 2, 0.01):.4f}")
    print(f"H finite-lot Pa diff N=100 p=0.06: "
          f"{fin[(100, 0.06)]:.4f}; N=1000 p=0.06: "
          f"{fin[(1000, 0.06)]:.4f}")
    print(f"MC Pa est={est:.4f} exact={exact_pa:.4f} "
          f"(SE {se:.4f}); rej-after-d1 est={est_r:.4f} "
          f"exact={exact_r:.4f}")


if __name__ == "__main__":
    main()
