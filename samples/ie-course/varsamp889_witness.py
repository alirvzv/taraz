#!/usr/bin/env python3
"""Independent witness for varsamp889.m
(acceptance sampling by variables, k-method,
one-sided USL, exact noncentral-t design).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script: scipy nct/binom here vs nctcdf/nctinv
and binomial recurrences there, scipy quad
over the chi density here vs Simpson over the
chi-square density there, brentq here vs
bisection there.

Independent cross-checks beyond recomputation:
(1) seeded Monte Carlo of the acceptance rule
itself under normality at p2 (400k lots of
n=42) against the exact Pa(p2), within 4 SE;
(2) seeded Monte Carlo under a lognormal lot
(shape tau=0.5, USL at the same 1-p quantile,
so p is unchanged) showing the consumer risk
the normality assumption hides -- asserted
only as a magnitude (Pa(p2) > 0.35), since it
is a simulation, not a printed number.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys
import warnings

# scipy nct.ppf warns at the tiny n the design
# search starts from; the values are not used
# until the feasible interval is found.
warnings.filterwarnings("ignore", category=RuntimeWarning)

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.stats import binom, chi, nct, norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

P1, ALPHA, P2, BETA = 0.01, 0.05, 0.06, 0.10
Z1, Z2 = norm.ppf(1 - P1), norm.ppf(1 - P2)


def pa(n, k, p):
    return 1 - nct.cdf(k * math.sqrt(n), n - 1,
                       math.sqrt(n) * norm.ppf(1 - p))


def design(p1, alpha, p2, beta):
    z1, z2 = norm.ppf(1 - p1), norm.ppf(1 - p2)
    for n in range(3, 2000):
        kmin = nct.ppf(1 - beta, n - 1,
                       math.sqrt(n) * z2) / math.sqrt(n)
        kmax = nct.ppf(alpha, n - 1,
                       math.sqrt(n) * z1) / math.sqrt(n)
        if kmin <= kmax:
            return n, kmin, kmax, (kmin + kmax) / 2
    raise AssertionError("no design")


def pa_two_sided(n, k, h, delta):
    def integrand(sh):
        term = (norm.cdf(math.sqrt(n) * (h - k * sh - delta))
                - norm.cdf(math.sqrt(n) * (-h + k * sh - delta)))
        return max(0.0, term) * chi.pdf(
            sh * math.sqrt(n - 1), n - 1) * math.sqrt(n - 1)
    return quad(integrand, 0, h / k, limit=200)[0]


def main():
    with open(os.path.join(HERE, "varsamp889.m")) as fh:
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

    take_row([P1, ALPHA, P2, BETA, Z1, Z2])

    # ---- (A) exact design ----
    n, kmin, kmax, k = design(P1, ALPHA, P2, BETA)
    assert n == 42, n
    take_row([n, kmin, kmax, k, pa(n, k, P1), pa(n, k, P2)],
             exact_cols=(0,))
    assert pa(n, k, P1) >= 0.95 and pa(n, k, P2) <= 0.10
    np_ = n - 1
    lo = nct.ppf(1 - BETA, np_ - 1,
                 math.sqrt(np_) * Z2) / math.sqrt(np_)
    hi = nct.ppf(ALPHA, np_ - 1,
                 math.sqrt(np_) * Z1) / math.sqrt(np_)
    assert lo > hi  # n-1 infeasible: 42 is minimal
    take_row([np_, lo, hi], exact_cols=(0,))
    for p in (0.001, 0.005, 0.01, 0.02, 0.03, 0.04,
              0.06, 0.08, 0.10, 0.15):
        take_row([p, pa(n, k, p)])

    # ---- (B) known sigma + misspecification ----
    nreal = ((norm.ppf(1 - ALPHA) + norm.ppf(1 - BETA))
             / (Z1 - Z2)) ** 2
    nk = math.ceil(nreal)
    while True:
        kkmin = Z2 + norm.ppf(1 - BETA) / math.sqrt(nk)
        kkmax = Z1 - norm.ppf(1 - ALPHA) / math.sqrt(nk)
        if kkmin <= kkmax:
            break
        nk += 1
    kk = (kkmin + kkmax) / 2
    assert nk == 15, nk
    take_row([nreal, nk, kkmin, kkmax, kk,
              norm.cdf(math.sqrt(nk) * (Z1 - kk)),
              norm.cdf(math.sqrt(nk) * (Z2 - kk))],
             exact_cols=(1,))
    for r in (0.75, 1, 1.25, 1.5, 2):
        take_row([r, norm.cdf(math.sqrt(nk) * (Z1 - kk / r)),
                  norm.cdf(math.sqrt(nk) * (Z2 - kk / r))])
    # sigma 1.5x assumed: consumer risk 0.10 -> ~0.87
    assert norm.cdf(math.sqrt(nk) * (Z2 - kk / 1.5)) > 0.85

    # ---- (C) naive z design run with s ----
    take_row([nk, kk, norm.cdf(math.sqrt(nk) * (Z1 - kk)),
              norm.cdf(math.sqrt(nk) * (Z2 - kk)),
              pa(nk, kk, P1), pa(nk, kk, P2)],
             exact_cols=(0,))
    assert pa(nk, kk, P1) < 0.87 and pa(nk, kk, P2) > 0.24

    # ---- (D) attributes plan, same risks ----
    nattr = cattr = None
    for nn in range(1, 600):
        for c in range(0, 40):
            if (binom.cdf(c, nn, P1) >= 1 - ALPHA
                    and binom.cdf(c, nn, P2) <= BETA):
                nattr, cattr = nn, c
                break
        if nattr:
            break
    assert (nattr, cattr) == (110, 3), (nattr, cattr)
    take_row([nattr, cattr, binom.cdf(cattr, nattr, P1),
              binom.cdf(cattr, nattr, P2), n / nattr,
              100 * (1 - n / nattr)],
             exact_cols=(0, 1))

    # ---- (E) bimodal two-point failure ----
    for a, b in [(1, 1), (3, 0.5), (0.5, 3), (2, 1), (1, 2)]:
        dmax = -1
        for d in range(n + 1):
            vals = np.array([-a] * (n - d) + [b] * d, float)
            s = vals.std(ddof=1) if 0 < d < n else 0.0
            q = -vals.mean() / s if s > 0 else (
                1e9 if vals.mean() < 0 else -1e9)
            if q >= k:
                dmax = d
        take_row([a, b, dmax, binom.cdf(dmax, n, P1),
                  binom.cdf(dmax, n, P2)],
                 exact_cols=(2,))
    # geometry (3, 0.5): Pa(p2) ~ 0.988, plan is blind
    assert binom.cdf(6, n, P2) > 0.98
    # geometry (0.5, 3): Pa(p1) ~ 0.656, producer ruined
    assert binom.cdf(0, n, P1) < 0.66

    # ---- (F) double-k two-sided ----
    for ptot in (0.01, 0.02, 0.06, 0.12):
        h = norm.ppf(1 - ptot / 2)
        take_row([ptot, h, pa_two_sided(n, k, h, 0.0)])
    # centred total p=0.02: Pa 0.911, not the 0.95
    # the one-sided design promises at p=0.01/side
    assert pa_two_sided(n, k, norm.ppf(0.99), 0.0) < 0.92
    h = norm.ppf(0.995)
    for p in (P1, P2):
        delta = h - norm.ppf(1 - p)
        take_row([p, delta, pa_two_sided(n, k, h, delta),
                  pa(n, k, p)])

    # ---- (G) three worked lots ----
    usl, sig = 25.10, 0.03
    for mu in (25.02, 25.04, 25.055):
        x = mu + sig * norm.ppf((np.arange(1, n + 1) - 0.5) / n)
        xbar, s = x.mean(), x.std(ddof=1)
        q = (usl - xbar) / s
        phat = 1 - norm.cdf(q)
        z = brentq(lambda zz: 1 - nct.cdf(
            q * math.sqrt(n), n - 1, math.sqrt(n) * zz) - 0.05,
            -2, 6)
        pucl = 1 - norm.cdf(z)
        take_row([mu, xbar, s, q, 1 if q >= k else 0, phat,
                  pucl, 1 - norm.cdf((usl - mu) / sig)],
                 exact_cols=(4,))
        assert pucl > 1.9 * phat  # p-hat understates risk

    # ---- (H) sensitivity ----
    for p2 in (0.03, 0.04, 0.06, 0.08, 0.10):
        nn, _, _, kk2 = design(P1, ALPHA, p2, BETA)
        take_row([p2, nn, kk2, pa(nn, kk2, P1),
                  pa(nn, kk2, p2)], exact_cols=(1,))
    for alpha in (0.01, 0.025, 0.05, 0.10):
        nn, _, _, kk2 = design(P1, alpha, P2, BETA)
        take_row([alpha, nn, kk2, pa(nn, kk2, P1),
                  pa(nn, kk2, P2)], exact_cols=(1,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- Monte Carlo cross-checks ----
    rng = np.random.default_rng(889)
    # normal lot at p2: mu=0, sigma=1, USL=z2
    x = rng.normal(0, 1, size=(400_000, n))
    q = (Z2 - x.mean(1)) / x.std(1, ddof=1)
    est = float(np.mean(q >= k))
    exact = pa(n, k, P2)
    se_mc = math.sqrt(exact * (1 - exact) / 400_000)
    assert abs(est - exact) < 4 * se_mc, (est, exact)
    # lognormal lot, same p: USL at the 1-p quantile
    tau = 0.5
    usl_ln = math.exp(tau * norm.ppf(1 - P2))
    x = rng.lognormal(0, tau, size=(200_000, n))
    q = (usl_ln - x.mean(1)) / x.std(1, ddof=1)
    est_ln = float(np.mean(q >= k))
    assert est_ln > 0.35, est_ln

    print(f"PASS {checks}/{checks}")
    print(f"A design n={n} k={k:.4f} "
          f"Pa(p1)={pa(n, k, P1):.4f} Pa(p2)={pa(n, k, P2):.4f}")
    print(f"B known-sigma n={nk} k={kk:.4f}; "
          f"sigma x1.5 Pa(p2)="
          f"{norm.cdf(math.sqrt(nk) * (Z2 - kk / 1.5)):.4f}")
    print(f"C naive n={nk} exact Pa(p1)={pa(nk, kk, P1):.4f} "
          f"Pa(p2)={pa(nk, kk, P2):.4f}")
    print(f"D attributes n={nattr} c={cattr}; "
          f"variables saving {100 * (1 - n / nattr):.1f}%")
    print(f"E two-point (3,0.5) Pa(p2)={binom.cdf(6, n, P2):.4f}; "
          f"(0.5,3) Pa(p1)={binom.cdf(0, n, P1):.4f}")
    print(f"F double-k centred ptot=0.02 Pa="
          f"{pa_two_sided(n, k, norm.ppf(0.99), 0.0):.4f}")
    print(f"MC normal Pa(p2) est={est:.4f} exact={exact:.4f}; "
          f"lognormal tau=0.5 Pa(p2) est={est_ln:.4f}")


if __name__ == "__main__":
    main()
