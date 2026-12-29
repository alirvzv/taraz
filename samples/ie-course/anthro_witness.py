#!/usr/bin/env python3
"""Independent witness for anthro.m (anthropometric
workstation design: percentile rules, joint
multivariate accommodation under a one-factor size
model, economic optimum design percentile,
dimension-count and correlation sweeps, fit-count
distribution, and population-mixture / correlation
/ non-adjustment / clothing / lognormal failures).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script:

  * Joint accommodation A(k) is recomputed by
    adaptive quadrature (scipy.integrate.quad) of
    the conditional product over the size factor,
    where the script uses a fixed Simpson grid;
    A at k95, for the shifted mixture group and
    for weak loadings is additionally cross-checked
    against scipy's multivariate-normal rectangle
    CDF (Genz algorithm, full covariance matrix,
    no factor conditioning) and against a seeded
    Monte Carlo of 400000 workers.
  * The economic optimum is found by
    minimize_scalar on the quadrature cost, the
    required-k targets and the clothing restore-k
    by brentq, and the marginal accommodation
    derivative A'(k*) by quadrature of its analytic
    integrand (the script uses a central
    difference), so the first-order condition
    320 k* = 1500 A'(k*) is verified, not assumed.
  * The fit-count distribution is rebuilt by
    Poisson-binomial dynamic programming inside
    adaptive quadrature; its mean is asserted
    equal to the sum of univariate accommodations
    and P(all 8) equal to A(k95).
  * Identities asserted, not assumed: the 95th
    percentile design accommodates only about
    0.647 jointly, joint 90 percent needs about
    the 98.8th percentile per dimension, the
    optimum k exceeds k95, the mixture and
    clothing failures each cost more than eight
    points, non-adjustment collapses accommodation
    below 0.05, and the lognormal family error is
    two orders smaller.

Integers and booleans are compared exactly, other
values to 1e-6 relative (the script prints %.10g),
except the optimum location k*, compared to 2e-5
absolute because the cost objective is flat there
(its cost values are compared to 1e-6 relative).
"""
import math
import os
import sys

import numpy as np
from scipy import integrate, optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

MU = np.array([440., 240., 480., 150., 540., 700.,
               790., 360.])
SD = np.array([30., 28., 35., 20., 35., 50., 40., 35.])
LAM = np.array([0.8, 0.6, 0.75, 0.55, 0.85, 0.7,
                0.75, 0.5])
TYP = np.array([0, 0, 2, 1, 1, 2, 0, 1])
NWORK, CBASE, CADJ, PEXCL = 200.0, 350.0, 160.0, 1500.0
K95 = stats.norm.ppf(0.95)
ZERO = np.zeros(8)


def bounds(k, shift=ZERO, adj_tol=None, hip_bound=None):
    lo = np.full(8, -np.inf)
    hi = np.full(8, np.inf)
    for i in range(8):
        if TYP[i] == 0:
            kk = k if adj_tol is None else adj_tol
            lo[i], hi[i] = -kk, kk
        elif TYP[i] == 1:
            hi[i] = k
        else:
            lo[i] = -k
    if hip_bound is not None:
        hi[7] = hip_bound
    return lo - shift, hi - shift


def cond_probs(f, k, lam, shift=ZERO, adj_tol=None,
               d=8, hip_bound=None):
    lo, hi = bounds(k, shift, adj_tol, hip_bound)
    lo, hi, la = lo[:d], hi[:d], lam[:d]
    s = np.sqrt(1.0 - la ** 2)
    return (stats.norm.cdf((hi - la * f) / s)
            - stats.norm.cdf((lo - la * f) / s))


def joint_a(k, lam=LAM, shift=ZERO, adj_tol=None, d=8,
            hip_bound=None):
    """A(k) by adaptive quadrature over the factor."""
    val, _ = integrate.quad(
        lambda f: stats.norm.pdf(f) * np.prod(
            cond_probs(f, k, lam, shift, adj_tol, d,
                       hip_bound)),
        -8.0, 8.0, epsabs=1e-12, epsrel=1e-11,
        limit=200)
    return val


def joint_a_mvn(k, lam=LAM, shift=ZERO):
    """A(k) from the full covariance rectangle CDF."""
    lo, hi = bounds(k, shift)
    cov = np.outer(lam, lam) + np.diag(1.0 - lam ** 2)
    return stats.multivariate_normal(
        mean=np.zeros(8), cov=cov).cdf(hi, lower_limit=lo)


def indep_prod(k, d=8):
    out = 1.0
    for i in range(d):
        out *= (2 * stats.norm.cdf(k) - 1 if TYP[i] == 0
                else stats.norm.cdf(k))
    return out


def total_cost(k):
    return CBASE + CADJ * k ** 2 \
        + PEXCL * (1.0 - joint_a(k))


def deriv_a(k):
    """A'(k) by quadrature of the analytic integrand."""
    def integrand(f):
        p = cond_probs(f, k, LAM)
        dp = np.empty(8)
        for i in range(8):
            s = math.sqrt(1.0 - LAM[i] ** 2)
            if TYP[i] == 0:
                dp[i] = (stats.norm.pdf((k - LAM[i] * f) / s)
                         + stats.norm.pdf(
                             (-k - LAM[i] * f) / s)) / s
            elif TYP[i] == 1:
                dp[i] = stats.norm.pdf(
                    (k - LAM[i] * f) / s) / s
            else:
                dp[i] = stats.norm.pdf(
                    (-k - LAM[i] * f) / s) / s
        return stats.norm.pdf(f) * sum(
            dp[i] * np.prod(np.delete(p, i))
            for i in range(8))
    val, _ = integrate.quad(integrand, -8.0, 8.0,
                            epsabs=1e-12, epsrel=1e-11,
                            limit=200)
    return val


def fit_dist(k):
    """P(exactly j fit), Poisson-binomial inside quad."""
    def dp_at(f):
        dp = np.zeros(9)
        dp[0] = 1.0
        for p in cond_probs(f, k, LAM):
            dp = dp * (1.0 - p) \
                + np.concatenate([[0.0], dp[:-1]]) * p
        return dp
    return np.array([
        integrate.quad(
            lambda f, j=j: stats.norm.pdf(f) * dp_at(f)[j],
            -8.0, 8.0, epsabs=1e-12, epsrel=1e-11,
            limit=200)[0]
        for j in range(9)])


def main():
    a95 = joint_a(K95)
    ind95 = indep_prod(K95)
    # Cross-checks by unrelated methods.
    assert abs(joint_a_mvn(K95) - a95) < 2e-5
    assert abs(joint_a_mvn(K95, shift=0.6 * np.ones(8))
               - joint_a(K95, shift=0.6 * np.ones(8))) < 2e-5
    assert abs(joint_a_mvn(K95, lam=0.3 * LAM)
               - joint_a(K95, lam=0.3 * LAM)) < 2e-5
    rng = np.random.default_rng(832)
    n_mc = 400000
    fac = rng.standard_normal(n_mc)
    z = LAM * fac[:, None] + np.sqrt(1 - LAM ** 2) \
        * rng.standard_normal((n_mc, 8))
    lo, hi = bounds(K95)
    mc = float(np.mean(np.all((z >= lo) & (z <= hi),
                              axis=1)))
    assert abs(mc - a95) < 0.004, (mc, a95)
    assert 0.6 < a95 < 0.7 and ind95 < a95 - 0.05

    opt = optimize.minimize_scalar(
        total_cost, bounds=(0.1, 3.5), method="bounded",
        options={"xatol": 1e-11})
    k_star = opt.x
    a_star = joint_a(k_star)
    cost_star = total_cost(k_star)
    cost95 = total_cost(K95)
    assert k_star > K95 and cost_star < cost95
    assert abs(2 * CADJ * k_star
               - PEXCL * deriv_a(k_star)) < 0.5

    with open(os.path.join(HERE, "anthro.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False, tol=None):
        nonlocal cursor, checks
        value = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert value == expected, (cursor, value, expected)
        else:
            t = tol if tol is not None else \
                1e-6 * max(1.0, abs(expected))
            assert abs(value - expected) <= t, \
                (cursor, value, expected)

    def take_row(row, exact_cols=()):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols))

    take_row([8, NWORK, CBASE, CADJ, PEXCL, K95, -7, 7,
              0.005, 2801],
             exact_cols=(0, 1, 2, 3, 4, 6, 7, 9))
    for i in range(8):
        if TYP[i] == 0:
            d_lo, d_hi = MU[i] - K95 * SD[i], \
                MU[i] + K95 * SD[i]
            uni = 2 * stats.norm.cdf(K95) - 1
        elif TYP[i] == 1:
            d_lo, d_hi = -1.0, MU[i] + K95 * SD[i]
            uni = stats.norm.cdf(K95)
        else:
            d_lo, d_hi = MU[i] - K95 * SD[i], -1.0
            uni = stats.norm.cdf(K95)
        take_row([i + 1, MU[i], SD[i], LAM[i], TYP[i],
                  d_lo, d_hi, uni, NWORK * (1 - uni)],
                 exact_cols=(0, 4))

    k_pol = [0.25, stats.norm.ppf(0.8),
             stats.norm.ppf(0.9), K95, k_star,
             stats.norm.ppf(0.99)]
    pol_rows = []
    for i, k in enumerate(k_pol):
        a = joint_a(k)
        d_cost = CBASE + CADJ * k ** 2
        marg = 0.0 if i == 0 else \
            (d_cost - pol_rows[i - 1][7]) \
            / (a - pol_rows[i - 1][4])
        row = [k, stats.norm.cdf(k),
               2 * stats.norm.cdf(k) - 1,
               stats.norm.cdf(k), a, indep_prod(k),
               NWORK * (1 - a), d_cost, PEXCL * (1 - a),
               d_cost + PEXCL * (1 - a), marg]
        pol_rows.append(row)
        if i == 4:      # optimum row: flat objective
            take(k, tol=2e-5)
            for v in row[1:]:
                take(v)
        else:
            take_row(row)
    assert pol_rows[3][4] < 0.7     # 95th pct, 65% joint
    assert pol_rows[2][10] < pol_rows[3][10] \
        < pol_rows[4][10] < pol_rows[5][10]

    take(k_star, tol=2e-5)
    take_row([stats.norm.cdf(k_star), a_star, cost_star,
              cost95, cost95 - cost_star,
              NWORK * (cost95 - cost_star),
              2 * CADJ * k_star, PEXCL * deriv_a(k_star)])

    tgt_rows = []
    for target in [0.8, 0.9, 0.95, 0.99]:
        k_req = optimize.brentq(
            lambda k: joint_a(k) - target, 0.0, 4.0,
            xtol=1e-11)
        d_cost = CBASE + CADJ * k_req ** 2
        row = [target, k_req, stats.norm.cdf(k_req),
               joint_a(k_req), d_cost,
               d_cost + PEXCL * (1 - target)]
        tgt_rows.append(row)
        take_row(row)
    assert tgt_rows[1][1] > 2.2 and tgt_rows[1][2] > 0.98

    cnt_rows = []
    for d in range(1, 9):
        a = joint_a(K95, d=d)
        ind = indep_prod(K95, d)
        row = [d, a, ind, a / ind, NWORK * (1 - a)]
        cnt_rows.append(row)
        take_row(row, exact_cols=(0,))
    assert all(x[1] > y[1]
               for x, y in zip(cnt_rows, cnt_rows[1:]))

    pairs = [LAM[i] * LAM[j] for i in range(8)
             for j in range(i + 1, 8)]
    mean_pair = float(np.mean(pairs))
    corr_rows = []
    for t in [0.0, 0.25, 0.5, 0.75, 1.0]:
        a = joint_a(K95, lam=t * LAM)
        row = [t, t ** 2 * mean_pair, a, ind95, a - ind95]
        corr_rows.append(row)
        take_row(row)
    assert abs(corr_rows[0][2] - ind95) < 1e-9
    assert corr_rows[4][2] > corr_rows[0][2] + 0.05

    dist = fit_dist(K95)
    mean_fit = float(np.sum(np.arange(9) * dist))
    var_fit = float(np.sum((np.arange(9) - mean_fit) ** 2
                           * dist))
    uni_sum = sum(2 * stats.norm.cdf(K95) - 1
                  if t == 0 else stats.norm.cdf(K95)
                  for t in TYP)
    assert abs(mean_fit - uni_sum) < 1e-9
    assert abs(dist.sum() - 1.0) < 1e-9
    assert abs(dist[8] - a95) < 1e-9
    take_row([*dist, mean_fit, var_fit, dist[6:].sum(),
              dist[7:].sum(), dist[8], 8 - mean_fit])

    dist_avg = fit_dist(0.5)
    a_avg = joint_a(0.5)
    take_row([0.5, a_avg,
              float(np.sum(np.arange(9) * dist_avg)),
              dist_avg[6:].sum(), dist_avg[7:].sum(),
              dist_avg[8]])
    assert a_avg < 0.05      # Daniels average man

    delta = 0.6
    a_small = joint_a(K95, shift=-delta * np.ones(8))
    a_large = joint_a(K95, shift=delta * np.ones(8))
    pool_factor = math.sqrt(1 + delta ** 2)
    k_eff = K95 * pool_factor
    a_small_p = joint_a(k_eff, shift=-delta * np.ones(8))
    a_large_p = joint_a(k_eff, shift=delta * np.ones(8))
    mix = [delta, a_small, a_large,
           (a_small + a_large) / 2, a95, pool_factor,
           k_eff, a_small_p, a_large_p,
           (a_small_p + a_large_p) / 2,
           CBASE + CADJ * k_eff ** 2,
           CBASE + CADJ * k_eff ** 2
           + PEXCL * (1 - (a_small_p + a_large_p) / 2),
           cost95]
    take_row(mix)
    assert mix[3] < a95 - 0.08 and a_large < a_small
    assert mix[9] > a95      # pooled-sd design repairs

    a_weak = joint_a(K95, lam=0.3 * LAM)
    take_row([1, 0.3, a95, a_weak, a95 - a_weak,
              (a95 - a_weak) / a_weak, NWORK * (1 - a95),
              NWORK * (1 - a_weak)], exact_cols=(0,))
    take_row([0, 1, ind95, a95, ind95 - a95,
              (ind95 - a95) / a95, NWORK * (1 - ind95),
              NWORK * (1 - a95)], exact_cols=(0, 1))
    assert a95 - a_weak > 0.08

    a_noadj = joint_a(K95, adj_tol=0.35)
    take_row([0.35, a95, a_noadj, (a95 + a_noadj) / 2,
              NWORK * (1 - a_noadj), NWORK * (1 - a95),
              NWORK * (a95 - a_noadj),
              CBASE + CADJ * K95 ** 2
              + PEXCL * (1 - a_noadj)])
    assert a_noadj < 0.05
    for tol in [0.15, 0.35, 0.6, 1.0]:
        take_row([tol, joint_a(K95, adj_tol=tol)])

    cloth = np.array([0.8, 0, 0, 1.0, 0.7, 0, 0, 0.5])
    a_cloth = joint_a(K95, shift=cloth)
    k_restore = optimize.brentq(
        lambda k: joint_a(k, shift=cloth) - a95,
        0.0, 4.0, xtol=1e-11)
    take_row([*cloth, a_cloth, a95, a95 - a_cloth,
              NWORK * (1 - a_cloth), k_restore,
              stats.norm.cdf(k_restore),
              CADJ * (k_restore ** 2 - K95 ** 2)])
    assert a_cloth < a95 - 0.2 and k_restore > 2.0

    sig_l = math.sqrt(math.log(1 + (SD[7] / MU[7]) ** 2))
    mu_l = math.log(MU[7]) - sig_l ** 2 / 2
    lim_n = MU[7] + K95 * SD[7]
    hip_bound = (math.log(lim_n) - mu_l) / sig_l
    a_logn = joint_a(K95, hip_bound=hip_bound)
    take_row([mu_l, sig_l, lim_n,
              math.exp(mu_l + sig_l * K95),
              stats.norm.cdf(hip_bound),
              stats.norm.cdf(K95), a_logn, a95,
              a95 - a_logn])
    assert 0 < a95 - a_logn < 0.01   # family: 2nd order

    save_95_90 = pol_rows[2][9] - pol_rows[3][9]
    take_row([50000, save_95_90, 50000 / save_95_90,
              50000 / (NWORK * save_95_90),
              cost95 - cost_star,
              NWORK * (cost95 - cost_star)],
             exact_cols=(0,))

    expected_bools = [
        0.6 < a95 < 0.7 and ind95 < a95 - 0.05,
        tgt_rows[1][1] > 2.2 and tgt_rows[1][2] > 0.98,
        all(x[1] > y[1]
            for x, y in zip(cnt_rows, cnt_rows[1:]))
        and cnt_rows[0][1] > 0.89,
        corr_rows[4][2] > corr_rows[0][2] + 0.05
        and abs(corr_rows[0][2] - ind95) < 1e-9,
        cost_star < cost95 and k_star > K95
        and abs(2 * CADJ * k_star
                - PEXCL * deriv_a(k_star)) < 1,
        mix[3] < a95 - 0.08 and a_large < a_small
        and mix[9] > a95,
        a_noadj < 0.05 and (a95 + a_noadj) / 2 < a95 * 0.6,
        a_cloth < a95 - 0.2 and k_restore > 2
        and (a95 - a_logn) < 0.01 and a_logn < a95,
        abs(dist.sum() - 1) < 1e-9
        and abs(dist[8] - a95) < 1e-9 and mean_fit > 7,
        a_avg < 0.05
        and float(np.sum(np.arange(9) * dist_avg)) < 5,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (joint "
          f"accommodation by adaptive quadrature, "
          f"cross-checked against the multivariate "
          f"normal rectangle CDF and a seeded Monte "
          f"Carlo ({mc:.4f} vs {a95:.4f}), optimum by "
          f"minimize_scalar with analytic-derivative "
          f"first-order condition, required-k by "
          f"brentq, fit-count distribution by "
          f"Poisson-binomial quadrature); 95th-"
          f"percentile design joint A {a95:.4f} vs "
          f"independence {ind95:.4f}, joint-90% needs "
          f"k {tgt_rows[1][1]:.4f} "
          f"({100 * tgt_rows[1][2]:.2f}th pct), optimum "
          f"k* {k_star:.4f} A {a_star:.4f} cost "
          f"{cost_star:.2f} vs k95 cost {cost95:.2f}, "
          f"mixture pooled {mix[3]:.4f}, no-adjust "
          f"{a_noadj:.4f}, clothing {a_cloth:.4f} "
          f"(restore k {k_restore:.4f}), lognormal "
          f"joint {a_logn:.4f}; integers and booleans "
          f"exact, other values rel. tol. 1e-6, k* "
          f"abs. tol. 2e-5).")


if __name__ == "__main__":
    main()
