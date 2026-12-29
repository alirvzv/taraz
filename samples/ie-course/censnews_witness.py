#!/usr/bin/env python3
"""Independent witness for censnews.m (newsvendor
demand estimation from stockout-censored sales:
naive and uncensored-only bias, censored-normal EM
unconstraining, Kaplan-Meier, fixed-cap and
fractile sweeps, spiral-down, extreme-censoring /
lognormal / trend failures, break-even caps).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script:

  * The EM endpoint (main dataset, every fixed cap,
    lognormal and trend datasets) is verified
    WITHOUT the EM recursion, by direct scipy
    maximisation of the censored-normal likelihood
    (logpdf on uncensored days, logsf on censored
    days); the EM trace itself is recomputed with a
    vectorised numpy implementation and its
    log-likelihood is asserted non-decreasing.
  * Expected profits are verified by numerical
    quadrature of the demand density (piecewise
    payoff integrated against the normal / lognormal
    pdf), not by the loss-function closed form the
    script uses; the true optimum is additionally
    verified by minimize_scalar over Q.
  * Kaplan-Meier is rebuilt from explicit risk sets
    and its restricted mean from the step-function
    integral; spiral-down censored moments are
    verified by quadrature of min(D, Q) and
    min(D, Q)^2; break-even caps by brentq on the
    population naive loss.
  * Identities asserted, not assumed: EM recovers
    mu/sigma to <0.5 percent while naive and
    uncensored-only order below it, the 0.95
    Kaplan-Meier quantile is inestimable, the
    spiral stock and censored share move the wrong
    way, extreme censoring collapses EM, and the
    trend failure costs more than the lognormal
    family failure.

Integers, tabulated inputs and booleans are
compared exactly, other values to 1e-6 relative
(the script prints %.10g).  EM endpoints printed
after a fixed iteration count are compared with
the direct MLE, which they approach to well inside
that tolerance except in the cap-30 collapse,
where the 50-iteration EM state itself is the
printed object and is recomputed by iteration.
"""
import math
import os
import sys

import numpy as np
from scipy import integrate, optimize, stats

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

MU, SIG, N = 100.0, 30.0, 80
CAPS = np.array([85.0, 100.0, 115.0, 130.0])
R, C, S, G = 60.0, 25.0, 10.0, 5.0
CU, CO = R - C + G, C - S
FRACT = CU / (CU + CO)
Z = stats.norm.ppf(FRACT)
U = (np.arange(1, N + 1) - 0.5) / N
PERM = (np.arange(N) * 37) % N
CAP_DAY = CAPS[np.arange(N) % 4]


def profit_quad(q, mu=MU, sig=SIG, c=C):
    """Expected profit by quadrature of the payoff."""
    lo, _ = integrate.quad(
        lambda d: (R * d + S * (q - d) - c * q)
        * stats.norm.pdf(d, mu, sig),
        mu - 12 * sig, q)
    hi, _ = integrate.quad(
        lambda d: (R * q - c * q - G * (d - q))
        * stats.norm.pdf(d, mu, sig),
        q, mu + 12 * sig)
    return lo + hi


def profit_ln_quad(q, mu_l, sig_l):
    lo, _ = integrate.quad(
        lambda d: (R * d + S * (q - d) - C * q)
        * stats.lognorm.pdf(d, sig_l, scale=math.exp(mu_l)),
        0.0, q)
    hi, _ = integrate.quad(
        lambda d: (R * q - C * q - G * (d - q))
        * stats.lognorm.pdf(d, sig_l, scale=math.exp(mu_l)),
        q, np.inf)
    return lo + hi


def censored_mle(sales, cens, cap_day):
    """Direct maximisation of the censored likelihood."""
    def nll(p):
        m, sg = p
        if sg <= 0:
            return 1e18
        return -(stats.norm.logpdf(
            sales[~cens], m, sg).sum()
            + stats.norm.logsf(cap_day[cens], m, sg).sum())
    res = optimize.minimize(
        nll, [sales.mean(), max(sales.std(), 1.0)],
        method="Nelder-Mead",
        options={"xatol": 1e-10, "fatol": 1e-10,
                 "maxiter": 10000})
    return res.x[0], res.x[1], -res.fun


def em_trace(sales, cens, cap_day, iters, trace_it):
    """Vectorised EM, started at the naive moments."""
    m, sg = sales.mean(), sales.std()
    trace = {}
    for it in range(iters + 1):
        if it in trace_it:
            ll = (stats.norm.logpdf(sales[~cens], m, sg).sum()
                  + stats.norm.logsf(cap_day[cens], m, sg).sum())
            trace[it] = (m, sg, ll)
        if it == iters:
            break
        e = sales.copy()
        e2 = sales ** 2
        a = (cap_day[cens] - m) / sg
        lam = stats.norm.pdf(a) / stats.norm.sf(a)
        ec = m + sg * lam
        e[cens] = ec
        e2[cens] = sg ** 2 * (1 + a * lam - lam ** 2) + ec ** 2
        m = e.mean()
        sg = math.sqrt(max(e2.mean() - m ** 2, 1e-12))
    return m, sg, trace


def kaplan(sales, event):
    """Product-limit estimator from explicit risk sets."""
    times, surv = [], []
    s = 1.0
    for t in sorted(set(sales[event])):
        at_risk = np.sum(sales >= t)
        d = np.sum((sales == t) & event)
        s *= 1.0 - d / at_risk
        times.append(t)
        surv.append(s)
    times, surv = np.array(times), np.array(surv)
    # Restricted mean: integral of the step function.
    edges = np.concatenate([[0.0], times, [sales.max()]])
    heights = np.concatenate([[1.0], surv])
    rmean = float(np.sum(heights * np.diff(edges)))
    return times, surv, rmean


def km_quant(times, surv, p):
    idx = np.where(surv <= 1.0 - p)[0]
    return times[idx[0]] if len(idx) else -1.0


def cens_moments_quad(q, mu=MU, sig=SIG):
    e1, _ = integrate.quad(
        lambda d: min(d, q) * stats.norm.pdf(d, mu, sig),
        mu - 12 * sig, mu + 12 * sig,
        points=[q], epsabs=1e-11, limit=200)
    e2, _ = integrate.quad(
        lambda d: min(d, q) ** 2
        * stats.norm.pdf(d, mu, sig),
        mu - 12 * sig, mu + 12 * sig,
        points=[q], epsabs=1e-9, limit=200)
    return e1, math.sqrt(max(e2 - e1 ** 2, 0.0)), \
        stats.norm.sf(q, mu, sig)


def main():
    # Dataset rebuilt from the stated recipe.
    demand = (MU + SIG * stats.norm.ppf(U))[PERM]
    sales = np.minimum(demand, CAP_DAY)
    cens = demand >= CAP_DAY

    # True optimum without the critical fractile.
    opt = optimize.minimize_scalar(
        lambda q: -profit_quad(q), bounds=(40, 220),
        method="bounded", options={"xatol": 1e-10})
    q_true = MU + SIG * Z
    prof_true = profit_quad(q_true)
    assert abs(opt.x - q_true) < 1e-4, (opt.x, q_true)
    assert abs(-opt.fun - prof_true) < 1e-4

    with open(os.path.join(HERE, "censnews.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in run_source(source).output]
    cursor = 0
    checks = 0

    def take(expected, exact=False):
        nonlocal cursor, checks
        value = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert value == expected, (cursor, value, expected)
        else:
            tol = 1e-6 * max(1.0, abs(expected))
            assert abs(value - expected) <= tol, \
                (cursor, value, expected)

    def take_row(row, exact_cols=()):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols))

    take_row([MU, SIG, N, *CAPS, R, C, S, G, CU, CO,
              FRACT, Z, q_true, prof_true, (R - C) * MU],
             exact_cols=(0, 1, 2, 3, 4, 5, 6, 7, 8, 9,
                         10, 11, 12, 18))
    take_row([cens.sum(), cens.mean(), sales.mean(),
              sales.std(ddof=1), sales.std(),
              (~cens).sum(), sales[~cens].mean(),
              sales[~cens].std(ddof=1), demand.mean(),
              demand.std(), sales.min(), sales.max(),
              demand.max()],
             exact_cols=(0, 5))
    assert sales.mean() < MU - 9
    assert sales[~cens].mean() < sales.mean()

    # EM trace; endpoint against direct MLE.
    trace_it = [0, 1, 2, 3, 5, 10, 20, 50]
    mu_em, sig_em, trace = em_trace(
        sales, cens, CAP_DAY, 50, trace_it)
    mle_m, mle_s, mle_ll = censored_mle(sales, cens, CAP_DAY)
    assert abs(mu_em - mle_m) < 1e-4
    assert abs(sig_em - mle_s) < 1e-4
    assert abs(trace[50][2] - mle_ll) < 1e-6
    lls = [trace[it][2] for it in trace_it]
    assert all(b >= a - 1e-9 for a, b in zip(lls, lls[1:]))
    for it in trace_it:
        take_row([it, *trace[it]], exact_cols=(0,))
    assert abs(mu_em - MU) < 0.005 * MU
    assert abs(sig_em - SIG) < 0.005 * SIG

    # Estimator rows; profits by quadrature.
    km_t, km_s, km_mean = kaplan(sales, ~cens)
    km_q = km_quant(km_t, km_s, FRACT)
    km_iqr = km_quant(km_t, km_s, 0.75) \
        - km_quant(km_t, km_s, 0.25)
    est_mu = [sales.mean(), sales[~cens].mean(),
              mu_em, km_mean, MU]
    est_sig = [sales.std(ddof=1),
               sales[~cens].std(ddof=1), sig_em,
               km_iqr / 1.349, SIG]
    est_q = [m + Z * sg for m, sg in zip(est_mu, est_sig)]
    est_q[3] = km_q
    est_rows = []
    for i in range(5):
        p = profit_quad(est_q[i])
        row = [est_mu[i], est_sig[i], est_q[i], p,
               prof_true - p, 1 - p / prof_true,
               stats.norm.cdf(est_q[i], MU, SIG)]
        est_rows.append(row)
        take_row(row)
    assert est_rows[1][5] > est_rows[0][5] > 0.02
    assert est_rows[2][5] < 0.0001
    assert est_rows[3][5] < 0.001

    # Kaplan-Meier quantile rows.
    km_rows = []
    for q in [0.25, 0.5, FRACT, 0.8, 0.95]:
        est = km_quant(km_t, km_s, q)
        tru = MU + SIG * stats.norm.ppf(q)
        row = [q, est, tru, 0.0 if est < 0 else est - tru]
        km_rows.append(row)
        take_row(row)
    assert km_rows[4][1] == -1.0       # tail inestimable
    assert km_s[-1] > 0.1               # survival at cap 130
    assert abs(km_rows[2][1] - q_true) < 2.0

    # Fixed-cap sweep; EM endpoints against direct MLE.
    cap_rows = []
    for cap in [70.0, 85.0, 100.0, 115.0, 130.0, 160.0]:
        cp = np.full(N, cap)
        sl = np.minimum(demand, cp)
        cn = demand >= cp
        m_e, s_e, _ = censored_mle(sl, cn, cp)
        q_n = sl.mean() + Z * sl.std(ddof=1)
        q_e = m_e + Z * s_e
        p_n, p_e = profit_quad(q_n), profit_quad(q_e)
        row = [cap, cn.mean(), sl.mean(),
               sl.std(ddof=1), m_e, s_e, q_n, q_e,
               1 - p_n / prof_true, 1 - p_e / prof_true,
               p_e - p_n]
        cap_rows.append(row)
        take_row(row, exact_cols=(0,))
    assert cap_rows[0][8] > 0.2 and cap_rows[5][8] < 0.001
    assert all(r_[9] < 0.001 for r_ in cap_rows)
    assert all(a[8] > b[8]
               for a, b in zip(cap_rows, cap_rows[1:]))

    # Fractile sweep through the unit cost c = 65 - 55f.
    f_rows = []
    for f in [0.5, 0.7, 0.8, 0.9, 0.95]:
        zf = stats.norm.ppf(f)
        cf = 65.0 - 55.0 * f
        q_t = MU + SIG * zf
        q_n = est_mu[0] + zf * est_sig[0]
        q_e = mu_em + zf * sig_em
        p_t = profit_quad(q_t, c=cf)
        p_n = profit_quad(q_n, c=cf)
        p_e = profit_quad(q_e, c=cf)
        row = [f, zf, q_t, q_n, q_e, 1 - p_n / p_t,
               1 - p_e / p_t, p_e - p_n]
        f_rows.append(row)
        take_row(row)
    assert all(0.015 < r_[5] < 0.03 for r_ in f_rows)
    assert all(r_[6] < 0.0001 for r_ in f_rows)
    assert f_rows[3][7] > f_rows[0][7]  # gain grows with f

    # Spiral-down; moments by quadrature.
    sp_rows = []
    q = q_true
    for t in range(11):
        m_min, sd_min, p_cens = cens_moments_quad(q)
        row = [t, q, m_min, sd_min, p_cens]
        sp_rows.append(row)
        take_row(row, exact_cols=(0,))
        q = m_min + Z * sd_min
    assert sp_rows[10][1] < sp_rows[0][1] - 20
    assert sp_rows[10][4] > 0.55 > sp_rows[0][4]
    assert all(a[1] > b[1]
               for a, b in zip(sp_rows, sp_rows[1:]))

    # Failure 1: extreme censoring, cap 30, 50 EM steps.
    cp30 = np.full(N, 30.0)
    sl30 = np.minimum(demand, cp30)
    cn30 = demand >= cp30
    m30, s30, _ = em_trace(sl30, cn30, cp30, 50, [])
    q30 = m30 + Z * s30
    p30 = profit_quad(q30)
    take_row([cn30.mean(), sl30.mean(), sl30.std(),
              m30, s30, q30, p30, 1 - p30 / prof_true])
    assert cn30.mean() > 0.98 and m30 < 40 and s30 < 5
    assert 1 - p30 / prof_true > 0.5

    # Failure 2: lognormal truth, normal EM (MLE check).
    sig_l = math.sqrt(math.log(1 + (SIG / MU) ** 2))
    mu_l = math.log(MU) - sig_l ** 2 / 2
    d_ln = np.exp(mu_l + sig_l * stats.norm.ppf(U))[PERM]
    sl_ln = np.minimum(d_ln, CAP_DAY)
    cn_ln = d_ln >= CAP_DAY
    m_ln, s_ln, _ = censored_mle(sl_ln, cn_ln, CAP_DAY)
    q_t_ln = math.exp(mu_l + sig_l * Z)
    q_e_ln = m_ln + Z * s_ln
    p_t_ln = profit_ln_quad(q_t_ln, mu_l, sig_l)
    p_e_ln = profit_ln_quad(q_e_ln, mu_l, sig_l)
    take_row([mu_l, sig_l, m_ln, s_ln, q_t_ln, q_e_ln,
              p_t_ln, p_e_ln, 1 - p_e_ln / p_t_ln])
    assert 1 - p_e_ln / p_t_ln < 0.001   # family error small

    # Failure 3: trending mu, pooled EM (MLE check).
    mu_trend = 80.0 + 40.0 * np.arange(N) / (N - 1)
    shock = stats.norm.ppf(U)[PERM]
    d_tr = mu_trend + SIG * shock
    sl_tr = np.minimum(d_tr, CAP_DAY)
    cn_tr = d_tr >= CAP_DAY
    m_tr, s_tr, _ = censored_mle(sl_tr, cn_tr, CAP_DAY)
    q_tr = m_tr + Z * s_tr
    q_curr = 120.0 + SIG * Z
    p_tr = profit_quad(q_tr, mu=120.0)
    p_curr = profit_quad(q_curr, mu=120.0)
    take_row([m_tr, s_tr, q_tr, q_curr, p_tr, p_curr,
              1 - p_tr / p_curr])
    assert s_tr > SIG + 3                # trend inflates sd
    assert 1 - p_tr / p_curr > 0.01      # drift costs >1%

    # Break-even caps by brentq on population loss.
    def pop_loss(cap):
        m_min, sd_min, _ = cens_moments_quad(cap)
        return 1 - profit_quad(m_min + Z * sd_min) / prof_true
    cap_be1 = optimize.brentq(
        lambda cp: pop_loss(cp) - 0.01, 50, 300, xtol=1e-10)
    cap_be01 = optimize.brentq(
        lambda cp: pop_loss(cp) - 0.001, 50, 300, xtol=1e-10)
    gain = est_rows[2][3] - est_rows[0][3]
    take_row([cap_be1, stats.norm.sf(cap_be1, MU, SIG),
              cap_be01, stats.norm.sf(cap_be01, MU, SIG),
              gain, gain / prof_true, 10000.0 / gain])
    assert cap_be1 < cap_be01 and gain > 50

    # Boolean checks.
    expected_bools = [
        est_mu[0] < MU and est_mu[1] < est_mu[0]
        and abs(mu_em - MU) < 1,
        est_rows[0][5] > 0.02 and est_rows[2][5] < 0.0001
        and est_rows[1][5] > est_rows[0][5],
        km_rows[4][1] == -1.0 and km_rows[3][1] > 0,
        cap_rows[0][8] > 0.2 and cap_rows[5][8] < 0.001
        and cap_rows[0][9] < 0.001,
        sp_rows[10][1] < sp_rows[0][1] - 20
        and sp_rows[10][4] > 0.55,
        m30 < 40 and s30 < 5 and 1 - p30 / prof_true > 0.5,
        1 - p_e_ln / p_t_ln < 0.001
        and 1 - p_tr / p_curr > 0.01,
        cap_be1 < cap_be01 and gain > 50,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (EM endpoints "
          f"against direct scipy maximisation of the "
          f"censored likelihood, profits against "
          f"quadrature of the payoff density, "
          f"Kaplan-Meier from explicit risk sets, "
          f"spiral moments against quadrature, "
          f"break-even caps against brentq); censored "
          f"share {cens.mean():.4f}, naive mu/sd "
          f"{est_mu[0]:.3f}/{est_sig[0]:.3f} vs EM "
          f"{mu_em:.3f}/{sig_em:.3f} (true {MU:.0f}/"
          f"{SIG:.0f}), naive loss "
          f"{100 * est_rows[0][5]:.3f}% vs EM loss "
          f"{100 * est_rows[2][5]:.6f}%, KM fractile "
          f"quantile {km_q:.3f}, spiral stock "
          f"{sp_rows[0][1]:.3f} -> {sp_rows[10][1]:.3f}, "
          f"cap-30 EM collapse {m30:.2f}/{s30:.2f}, "
          f"break-even caps {cap_be1:.2f}/"
          f"{cap_be01:.2f}, EM gain {gain:.2f}/period; "
          f"inputs and booleans exact, other values "
          f"rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
