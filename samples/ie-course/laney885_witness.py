#!/usr/bin/env python3
"""Independent witness for laney885.m (Laney
p' and u' charts: overdispersed p and u
series, an underdispersed series with an
injected shift, an exact beta-binomial
false-alarm/power sweep, an exact cost choice
of the limit multiplier, and Phase-I sigma_z
estimation uncertainty).

The .m script is run through Taraz
(mr.run_source); every printed number is
consumed exactly once and compared with a
recomputation that shares no code with the
script: scipy betabinom/binom pmfs here vs the
beta-binomial recurrence there, scipy
norm/chi2 here vs norminv/chi2inv there.

The synthetic series are verified against
their stated generating models: part A counts
are regenerated from numpy seed 2 (rates
N(0.02, 0.01^2), then binomial) and part B
from seed 1002 (rates N(2.4, 1.1^2), then
Poisson), and must equal the embedded counts
exactly.  Part C is rebuilt from its
deterministic quantile construction.

Independent cross-check beyond recomputation:
the exact beta-binomial alpha of one sweep
cell (p0=0.02 is not in the sweep, so the
cost section's plain-chart alpha at rho=0.005,
n=1000) is also estimated by seeded Monte
Carlo (400k beta-binomial draws) and asserted
within 4 standard errors.

Integers, counts and flags are compared
exactly, other values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os
import sys

import numpy as np
from scipy.stats import betabinom, binom, chi2, norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

NA = [900, 1200, 800, 1100, 700, 1000, 600, 900, 1200,
      800, 1100, 700, 1000, 600, 900, 1200, 800, 1100,
      700, 1000, 600, 900, 1200, 800, 1100, 700, 1000,
      600, 900, 1200, 800, 1100, 700, 1000, 600, 900,
      1200, 800, 1100, 700]
XA = [25, 19, 16, 1, 29, 34, 8, 19, 19, 13, 39, 9, 13,
      5, 23, 17, 12, 19, 10, 11, 17, 21, 28, 26, 13,
      20, 38, 4, 4, 1, 20, 13, 26, 21, 8, 30, 21, 21,
      5, 10]
AB = [9, 8, 7, 6, 5, 4] * 6
CB = [21, 6, 30, 16, 3, 10, 28, 5, 30, 8, 13, 14, 12,
      8, 9, 12, 11, 5, 26, 13, 20, 10, 1, 8, 9, 3, 19,
      0, 10, 17, 41, 17, 9, 9, 4, 14]


def regen():
    rng = np.random.default_rng(2)
    rates = np.clip(rng.normal(0.02, 0.01, 40), 0.001, None)
    xa = rng.binomial(np.array(NA), rates)
    assert list(xa) == XA, "part A data != seed-2 model"
    rng = np.random.default_rng(1002)
    rates = np.clip(rng.normal(2.4, 1.1, 36), 0.2, None)
    cb = rng.poisson(np.array(AB) * rates)
    assert list(cb) == CB, "part B data != seed-1002 model"


def chart(sizes, counts, kind):
    sizes = np.array(sizes, float)
    counts = np.array(counts, float)
    centre = counts.sum() / sizes.sum()
    obs = counts / sizes
    if kind == "p":
        se = np.sqrt(centre * (1 - centre) / sizes)
    else:
        se = np.sqrt(centre / sizes)
    z = (obs - centre) / se
    mrbar = np.abs(np.diff(z)).mean()
    sz = mrbar / 1.128
    return centre, obs, se, z, mrbar, sz


def tail_prob(p0, n, rho, half, p=None):
    """P(|X/n - p0| > half), X beta-binomial with
    mean p (default p0) and intraclass rho."""
    p = p0 if p is None else p
    xs = np.arange(n + 1)
    if rho == 0:
        pmf = binom.pmf(xs, n, p)
    else:
        s = (1 - rho) / rho
        pmf = betabinom.pmf(xs, n, p * s, (1 - p) * s)
    ph = xs / n
    return pmf[(ph < p0 - half) | (ph > p0 + half)].sum()


def main():
    regen()

    with open(os.path.join(HERE, "laney885.m")) as fh:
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

    # ---- (A) p chart ----
    pbar, obs, se, z, mrbar, sz = chart(NA, XA, "p")
    ns = int(np.sum(np.abs(z) > 3))
    nl = int(np.sum(np.abs(z) > 3 * sz))
    first = int(np.argmax(np.abs(z) > 3)) + 1
    theory = math.sqrt(1 + np.mean(NA) * 0.01**2 / (0.02 * 0.98))
    take_row([40, pbar, sz, z.std(ddof=1), mrbar, ns, nl,
              first, theory], exact_cols=(0, 5, 6, 7))
    assert ns == 10 and nl == 0, (ns, nl)
    for i in range(40):
        take_row([i + 1, NA[i], XA[i], obs[i], z[i],
                  pbar + 3 * se[i], max(0.0, pbar - 3 * se[i]),
                  pbar + 3 * sz * se[i],
                  max(0.0, pbar - 3 * sz * se[i]),
                  1 if abs(z[i]) > 3 else 0,
                  1 if abs(z[i]) > 3 * sz else 0],
                 exact_cols=(0, 1, 2, 9, 10))

    # ---- (B) u chart ----
    ubar, obs, se, z, mrbar, szb = chart(AB, CB, "u")
    ns = int(np.sum(np.abs(z) > 3))
    nl = int(np.sum(np.abs(z) > 3 * szb))
    first = int(np.argmax(np.abs(z) > 3)) + 1
    take_row([36, ubar, szb, z.std(ddof=1), mrbar, ns, nl,
              first], exact_cols=(0, 5, 6, 7))
    assert ns == 6 and nl == 0, (ns, nl)
    for i in range(36):
        take_row([i + 1, AB[i], CB[i], obs[i], z[i],
                  ubar + 3 * se[i], max(0.0, ubar - 3 * se[i]),
                  ubar + 3 * szb * se[i],
                  max(0.0, ubar - 3 * szb * se[i]),
                  1 if abs(z[i]) > 3 else 0,
                  1 if abs(z[i]) > 3 * szb else 0],
                 exact_cols=(0, 1, 2, 9, 10))

    # ---- (C) underdispersion ----
    sec = math.sqrt(0.05 * 0.95 / 400)
    xc = []
    for i in range(1, 31):
        w = norm.ppf(((i * 7) % 30 + 1 - 0.5) / 30)
        pc = (0.075 if i > 24 else 0.05) + 0.35 * sec * w
        assert abs(400 * pc - round(400 * pc)) > 1e-6
        xc.append(round(400 * pc))
    pbarc, obsc, _, zc, _, szc = chart([400] * 30, xc, "p")
    nsc = int(np.sum(np.abs(zc) > 3))
    nlc = int(np.sum(np.abs(zc) > 3 * szc))
    nsc6 = int(np.sum(np.abs(zc[24:]) > 3))
    nlc6 = int(np.sum(np.abs(zc[24:]) > 3 * szc))
    take_row([30, 400, pbarc, szc, zc.std(ddof=1), nsc, nlc,
              nsc6, nlc6], exact_cols=(0, 1, 5, 6, 7, 8))
    assert nsc == 0 and nlc6 == 5, (nsc, nlc6)
    for i in range(30):
        take_row([i + 1, xc[i], obsc[i], zc[i],
                  1 if abs(zc[i]) > 3 else 0,
                  1 if abs(zc[i]) > 3 * szc else 0],
                 exact_cols=(0, 1, 4, 5))

    # ---- (D) exact sweep ----
    alpha0 = 2 * (1 - norm.cdf(3))
    sweep = {}
    for p0 in (0.01, 0.05):
        for n in (100, 500, 2000):
            for rho in (0, 0.001, 0.005, 0.02):
                szd = math.sqrt(1 + (n - 1) * rho)
                sed = math.sqrt(p0 * (1 - p0) / n)
                a_std = tail_prob(p0, n, rho, 3 * sed)
                a_lan = tail_prob(p0, n, rho, 3 * szd * sed)
                pw_std = tail_prob(p0, n, rho, 3 * sed, p=2 * p0)
                pw_lan = tail_prob(p0, n, rho, 3 * szd * sed,
                                   p=2 * p0)
                sweep[(p0, n, rho)] = (a_std, a_lan)
                take_row([p0, n, rho, szd, a_std, a_lan,
                          1 / a_std, 1 / a_lan, a_std / alpha0,
                          pw_std, pw_lan],
                         exact_cols=(1,))
    # Laney fixes the variance, not the tail shape:
    # at rho=0.02 its alpha is still far above nominal.
    assert sweep[(0.01, 2000, 0.02)][1] > 5 * alpha0
    assert sweep[(0.05, 2000, 0.02)][0] > 100 * alpha0

    # ---- (E) cost choice of L ----
    p0, n, rho = 0.02, 1000, 0.005
    sze = math.sqrt(1 + (n - 1) * rho)
    see = math.sqrt(p0 * (1 - p0) / n)
    alphas, powers, Ls = [], [], []
    for li in range(13):
        L = 2 + 0.25 * li
        a_ = tail_prob(p0, n, rho, L * sze * see)
        pw = tail_prob(p0, n, rho, L * sze * see, p=0.03)
        Ls.append(L)
        alphas.append(a_)
        powers.append(pw)
        take_row([L, a_, pw, 1 / pw, 10000 * a_ * 300 + 160 / pw])
    a_std = tail_prob(p0, n, rho, 3 * see)
    pw_std = tail_prob(p0, n, rho, 3 * see, p=0.03)
    take_row([3, a_std, pw_std, 10000 * a_std * 300 + 160 / pw_std])
    winners = {}
    for cfa in (75, 300, 1200):
        costs = [10000 * a * cfa + 160 / pw
                 for a, pw in zip(alphas, powers)]
        j = int(np.argmin(costs))
        winners[cfa] = Ls[j]
        take_row([cfa, Ls[j], costs[j]], exact_cols=(0,))
    assert winners == {75: 3.5, 300: 4.0, 1200: 4.5}, winners

    # Monte Carlo cross-check of the plain-chart alpha
    rng = np.random.default_rng(885)
    s = (1 - rho) / rho
    draws = rng.binomial(n, rng.beta(p0 * s, (1 - p0) * s,
                                      400_000))
    ph = draws / n
    est = np.mean((ph < p0 - 3 * see) | (ph > p0 + 3 * see))
    se_mc = math.sqrt(a_std * (1 - a_std) / 400_000)
    assert abs(est - a_std) < 4 * se_mc, (est, a_std)

    # ---- (F) estimation uncertainty ----
    for m in (20, 25, 30, 40, 50, 100):
        flo = math.sqrt(chi2.ppf(0.05, m - 1) / (m - 1))
        fhi = math.sqrt(chi2.ppf(0.95, m - 1) / (m - 1))
        take_row([m, flo, fhi, 2 * (1 - norm.cdf(3 * fhi)),
                  2 * (1 - norm.cdf(3 * flo))],
                 exact_cols=(0,))

    assert cursor == len(printed), (cursor, len(printed))
    print(f"PASS {checks}/{checks}")
    print(f"A pbar={pbar:.6f} sigma_z={sz:.4f} "
          f"signals std/laney=10/0")
    print(f"B ubar={ubar:.4f} sigma_z={szb:.4f} "
          f"signals std/laney=6/0")
    print(f"C pbar={pbarc:.4f} sigma_z={szc:.4f} "
          f"shift caught std/laney=0/5 of 6")
    a_std_d, a_lan_d = sweep[(0.05, 2000, 0.02)]
    print(f"D p0=0.05 n=2000 rho=0.02 alpha "
          f"std={a_std_d:.4f} laney={a_lan_d:.4f} "
          f"nominal={alpha0:.5f}")
    print(f"E winners L by Cfa: {winners}; "
          f"plain-chart alpha={a_std:.4f} "
          f"MC={est:.4f}")


if __name__ == "__main__":
    main()
