#!/usr/bin/env python3
"""Independent witness for holtwinters.m (Holt-Winters
triple exponential smoothing: 48 months of synthetic
demand, 36 fitted and 12 held out, additive and
multiplicative seasonal forms grid-searched over
alpha/beta/gamma, against naive, seasonal naive,
simple exponential smoothing and Holt linear trend;
parameter sensitivity, textbook fixed parameters,
promotion-spike contamination, level shift, trend
stop, damped trend, 24-month short series, 48-month
refit forecasting months 49-60, sqrt(h) intervals).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script (dict-keyed seasonal state and
itertools grid here, indexed vectors and nested
loops there).  Beyond recomputation, grid winners
are asserted unique where they should be (the
24-month gamma is asserted exactly tied, since no
month is forecast twice), and the headline claims
are asserted from recomputed values: additive
boundary optimum, multiplicative penalty, Holt
trend inversion, beta flatness, spike inflation of
July's seasonal index, level-shift bias, damped
trend penalty, interval coverage.

Integers, indices, counts and booleans are compared
exactly, other values to 1e-6 relative (the script
prints %.10g).
"""
import itertools
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

Y = [164, 170, 206, 219, 237, 269, 270, 275, 258, 230,
     222, 205, 188, 214, 224, 257, 272, 288, 314, 299,
     288, 271, 239, 246, 219, 237, 268, 276, 306, 326,
     333, 342, 314, 297, 282, 265, 257, 270, 289, 321,
     329, 357, 373, 359, 355, 327, 306, 309]
GRID = [0.05, 0.15, 0.25, 0.45, 0.65, 0.75, 0.95]
VALS = [0.05, 0.1, 0.2, 0.3, 0.5, 0.8]
FIXED = [(0.2, 0.1, 0.1), (0.3, 0.1, 0.3),
         (0.5, 0.3, 0.5), (0.1, 0.1, 0.1)]
SCEN = [(31, 150), (31, -100), (36, 150)]
TEST = Y[36:]


def initialise(series, mult):
    m1 = sum(series[:12]) / 12.0
    b0 = (sum(series[12:24]) / 12.0 - m1) / 12.0
    seasonal = {}
    for i in range(12):
        centre = m1 + b0 * (i + 1 - 6.5)
        seasonal[i] = (series[i] / centre if mult
                       else series[i] - centre)
    return m1 + 5.5 * b0, b0, seasonal


def fit(n, a, b, g, mult=False, series=Y):
    level, trend, seasonal = initialise(series, mult)
    sse = 0.0
    rows = []
    for t in range(12, n):
        mo = t % 12
        sm = seasonal[mo]
        fc = (level + trend) * sm if mult else level + trend + sm
        sse += (series[t] - fc) ** 2
        new_level = (a * (series[t] / sm if mult
                          else series[t] - sm)
                     + (1 - a) * (level + trend))
        new_trend = b * (new_level - level) + (1 - b) * trend
        seasonal[mo] = (g * (series[t] / (level + trend)
                             if mult
                             else series[t] - level - trend)
                        + (1 - g) * sm)
        level, trend = new_level, new_trend
        rows.append((t + 1, fc, level, trend, seasonal[mo]))
    return {"sse": sse, "level": level, "trend": trend,
            "seasonal": [seasonal[i] for i in range(12)],
            "rows": rows}


def grid_best(n, mult=False, series=Y):
    results = []
    for a, b, g in itertools.product(GRID, repeat=3):
        results.append((fit(n, a, b, g, mult, series)["sse"],
                        a, b, g))
    results.sort()
    return results


def forecast(state, mult=False, phi=1.0):
    out, cum = [], 0.0
    for h in range(1, 13):
        cum += phi ** h
        base = state["level"] + cum * state["trend"]
        out.append(base * state["seasonal"][h - 1] if mult
                   else base + state["seasonal"][h - 1])
    return out


def metrics(errs, acts):
    n = len(errs)
    return (math.sqrt(sum(e * e for e in errs) / n),
            sum(abs(e) for e in errs) / n,
            sum(errs) / n,
            100.0 * sum(abs(e) / act
                        for e, act in zip(errs, acts)) / n)


def main():
    res_a = grid_best(36)
    res_m = grid_best(36, mult=True)
    for res in (res_a, res_m):
        assert res[1][0] > res[0][0] + 1e-9  # unique winner
    sse_a, a_a, b_a, g_a = res_a[0]
    sse_m, a_m, b_m, g_m = res_m[0]
    assert (a_a, b_a, g_a) == (0.05, 0.05, 0.15)
    assert (a_m, b_m, g_m) == (0.05, 0.05, 0.45)
    assert res_a[1][0] < 1.01 * sse_a        # flat optimum
    state_a = fit(36, a_a, b_a, g_a)
    state_m = fit(36, a_m, b_m, g_m, mult=True)
    fc_a = forecast(state_a)
    fc_m = forecast(state_m, mult=True)
    fc_sn = Y[24:36]
    err_a_te = [TEST[i] - fc_a[i] for i in range(12)]
    err_m_te = [TEST[i] - fc_m[i] for i in range(12)]
    err_sn_te = [TEST[i] - fc_sn[i] for i in range(12)]
    met_a = metrics(err_a_te, TEST)
    met_m = metrics(err_m_te, TEST)
    met_sn = metrics(err_sn_te, TEST)
    assert 6.4 < met_a[0] < 6.55 and met_m[0] > 1.6 * met_a[0]
    assert met_sn[0] > 4 * met_a[0]

    # Non-seasonal baselines, grid-searched the same way.
    ses_runs = []
    for a in GRID:
        level, errs = Y[0], []
        for t in range(1, 36):
            errs.append(Y[t] - level)
            level = a * Y[t] + (1 - a) * level
        ses_runs.append((sum(e * e for e in errs), a, level,
                         errs))
    ses_runs.sort(key=lambda r: r[0])
    _, ses_a, ses_level, err_ses_tr = ses_runs[0]
    assert ses_a == 0.95
    holt_runs = []
    for a, b in itertools.product(GRID, repeat=2):
        level, trend, errs = Y[0], Y[1] - Y[0], []
        for t in range(1, 36):
            errs.append(Y[t] - (level + trend))
            new_level = a * Y[t] + (1 - a) * (level + trend)
            trend = b * (new_level - level) + (1 - b) * trend
            level = new_level
        holt_runs.append((sum(e * e for e in errs), a, b,
                          level, trend, errs))
    holt_runs.sort(key=lambda r: r[0])
    _, holt_a, holt_b, holt_level, holt_trend, \
        err_holt_tr = holt_runs[0]
    assert (holt_a, holt_b) == (0.75, 0.95)
    assert holt_trend < -15
    err_holt_te = [TEST[i] - (holt_level + (i + 1) * holt_trend)
                   for i in range(12)]
    met_holt = metrics(err_holt_te, TEST)
    assert met_holt[0] > 150

    err_naive_tr = [Y[t] - Y[t - 1] for t in range(1, 36)]
    err_sn_tr = [Y[t] - Y[t - 12] for t in range(12, 36)]
    err_a_tr = [Y[t] - state_a["rows"][t - 12][1]
                for t in range(12, 36)]
    err_m_tr = [Y[t] - state_m["rows"][t - 12][1]
                for t in range(12, 36)]
    err_naive_te = [v - Y[35] for v in TEST]
    err_ses_te = [v - ses_level for v in TEST]
    models = [
        (err_naive_tr, Y[1:36], err_naive_te),
        (err_sn_tr, Y[12:36], err_sn_te),
        (err_ses_tr, Y[1:36], err_ses_te),
        (err_holt_tr, Y[1:36], err_holt_te),
        (err_a_tr, Y[12:36], err_a_te),
        (err_m_tr, Y[12:36], err_m_te),
    ]

    res_f = grid_best(48)
    assert res_f[1][0] > res_f[0][0] + 1e-9
    sse_f, a_f, b_f, g_f = res_f[0]
    assert g_f == 0.25
    state_f = fit(48, a_f, b_f, g_f)
    sigma_f = math.sqrt(sse_f / 36)
    fc_f = forecast(state_f)
    assert fc_f[6] > fc_f[0] + 100

    sensitivity = []
    for pid in range(3):
        for v in VALS:
            p = [a_a, b_a, g_a]
            p[pid] = v
            st = fit(36, *p)
            mm = metrics([TEST[i] - forecast(st)[i]
                          for i in range(12)], TEST)
            sensitivity.append((pid + 1, v, st["sse"], mm[0]))
    beta_first = sensitivity[6][2]
    beta_last = sensitivity[11][2]
    assert beta_last < 1.03 * beta_first     # beta unidentified

    fixed_rows = []
    for p in FIXED:
        st = fit(36, *p)
        mm = metrics([TEST[i] - forecast(st)[i]
                      for i in range(12)], TEST)
        fixed_rows.append((p, st["sse"], mm))
    assert fixed_rows[0][2][0] < 7 and fixed_rows[2][2][0] > 12

    spike_rows = []
    for t_spike, delta in SCEN:
        yy = list(Y)
        yy[t_spike - 1] += delta
        st = fit(36, a_a, b_a, g_a, series=yy)
        fc = forecast(st)
        mm = metrics([TEST[i] - fc[i] for i in range(12)], TEST)
        re = grid_best(36, series=yy)
        assert re[1][0] > re[0][0] + 1e-9
        mo = (t_spike - 1) % 12
        spike_rows.append((t_spike, delta, st, fc, mm, re[0],
                           mo))
    assert spike_rows[0][3][6] > fc_a[6] + 25
    assert spike_rows[0][2]["seasonal"][6] > \
        state_a["seasonal"][6] + 20
    assert spike_rows[0][5][3] == 0.95       # optimiser chases it
    assert spike_rows[0][4][0] > 1.8 * met_a[0]

    shift_y = [0.85 * v for v in TEST]
    met_shift = metrics([shift_y[i] - fc_a[i]
                         for i in range(12)], shift_y)
    assert met_shift[2] < -40
    stop_y = [fc_a[i] - (i + 1) * state_a["trend"]
              for i in range(12)]
    met_stop = metrics([stop_y[i] - fc_a[i]
                        for i in range(12)], stop_y)
    damped = []
    for phi in (0.9, 0.8):
        fc_d = forecast(state_a, phi=phi)
        damped.append((metrics([TEST[i] - fc_d[i]
                                for i in range(12)], TEST),
                       fc_d))
    assert damped[0][0][0] > met_a[0] + 3

    res_24 = grid_best(24)
    sse_24, a_24, b_24, g_24 = res_24[0]
    # Gamma exactly unidentified at 24 months: the tied
    # winners differ only in gamma.
    tied = [r for r in res_24 if abs(r[0] - sse_24) < 1e-9]
    assert len(tied) > 1
    assert all(r[1] == a_24 and r[2] == b_24 for r in tied)
    state_24 = fit(24, a_24, b_24, g_24)
    fc_24 = forecast(state_24)
    met_24 = metrics([Y[24 + i] - fc_24[i]
                      for i in range(12)], Y[24:36])

    sigma_a = math.sqrt(sse_a / 24)
    coverage = sum(1 for h in range(12)
                   if abs(err_a_te[h])
                   <= 1.96 * sigma_a * math.sqrt(h + 1))
    assert coverage == 12
    assert 1.96 * sigma_a * math.sqrt(12) > 50

    init_level, init_trend, init_s_a = initialise(Y, False)
    _, _, init_s_m = initialise(Y, True)

    with open(os.path.join(HERE, "holtwinters.m")) as fh:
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
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols))

    take_row([48, 36, 12, 12, sum(Y[:36]) / 36,
              sum(TEST) / 12, min(Y), max(Y), init_level,
              init_trend, a_a, b_a, g_a, sse_a,
              a_m, b_m, g_m, sse_m],
             exact_cols=(0, 1, 2, 3, 6, 7))
    for t in range(48):
        take_row([t + 1, Y[t], t % 12 + 1, 1 if t >= 36 else 0],
                 exact_cols=(0, 1, 2, 3))
    for t, fc, level, trend, s_upd in state_a["rows"]:
        take_row([t, Y[t - 1], fc, Y[t - 1] - fc, level,
                  trend, s_upd], exact_cols=(0, 1))
    for m in range(12):
        take_row([m + 1, state_a["seasonal"][m],
                  state_m["seasonal"][m], init_s_a[m],
                  init_s_m[m]], exact_cols=(0,))
    for idx, (tr_err, tr_act, te_err) in enumerate(models):
        a = metrics(tr_err, tr_act)
        b = metrics(te_err, TEST)
        take_row([idx + 1, len(tr_err), a[0], a[1], a[2],
                  b[0], b[1], b[3], b[2]],
                 exact_cols=(0, 1))
    for i in range(12):
        take_row([37 + i, TEST[i], fc_a[i], fc_m[i], fc_sn[i],
                  err_a_te[i], err_m_te[i], err_sn_te[i]],
                 exact_cols=(0, 1, 4, 7))
    take_row([a_f, b_f, g_f, sse_f, state_f["level"],
              state_f["trend"], sigma_f])
    for h in range(12):
        hw = 1.96 * sigma_f * math.sqrt(h + 1)
        take_row([h + 1, 49 + h, fc_f[h], fc_f[h] - hw,
                  fc_f[h] + hw, hw], exact_cols=(0, 1))
    for pid, v, sse, rmse in sensitivity:
        take_row([pid, v, sse, rmse], exact_cols=(0,))
    for idx, (p, sse, mm) in enumerate(fixed_rows):
        take_row([idx + 1, p[0], p[1], p[2], sse, mm[0],
                  mm[2]], exact_cols=(0,))
    for idx, (t_spike, delta, st, fc, mm, re, mo) in \
            enumerate(spike_rows):
        take_row([idx + 1, t_spike, delta, st["sse"],
                  st["seasonal"][mo], fc[mo], mm[0], re[3],
                  re[0]], exact_cols=(0, 1, 2))
    take_row([1, met_shift[0], met_shift[1], met_shift[2],
              fc_a[11]], exact_cols=(0,))
    take_row([2, met_stop[0], met_stop[1], met_stop[2],
              fc_a[11]], exact_cols=(0,))
    for idx, (mm, fc_d) in enumerate(damped):
        take_row([3 + idx, mm[0], mm[1], mm[2], fc_d[11]],
                 exact_cols=(0,))
    take_row([24, a_24, b_24, g_24, sse_24, met_24[0],
              met_24[2]], exact_cols=(0,))
    take_row([sigma_a, coverage, 1.96 * sigma_a,
              1.96 * sigma_a * math.sqrt(6),
              1.96 * sigma_a * math.sqrt(12)],
             exact_cols=(1,))

    expected_bools = [
        abs(a_a - 0.05) < 1e-9 and sse_a < sse_m,
        met_a[0] < met_m[0] and met_a[0] < met_sn[0] / 4,
        met_holt[0] > 150 and holt_trend < -15,
        beta_last < 1.03 * beta_first and beta_first > 1500,
        spike_rows[0][3][6] > fc_a[6] + 25
        and spike_rows[0][4][0] > 1.8 * met_a[0],
        met_shift[2] < -40,
        damped[0][0][0] > met_a[0] + 3,
        coverage == 12 and 1.96 * sigma_a * math.sqrt(12) > 50,
        fixed_rows[0][2][0] < 7 and fixed_rows[2][2][0] > 12,
        abs(g_f - 0.25) < 1e-9 and fc_f[6] > fc_f[0] + 100,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (grid winners "
          f"asserted unique by enumeration, 24-month "
          f"gamma asserted exactly tied, Holt trend "
          f"inversion and spike inflation asserted from "
          f"recomputed values); additive optimum "
          f"({a_a}, {b_a}, {g_a}) SSE {sse_a:.2f}, "
          f"held-out RMSE {met_a[0]:.2f} vs "
          f"multiplicative {met_m[0]:.2f}, seasonal "
          f"naive {met_sn[0]:.2f}, Holt {met_holt[0]:.2f} "
          f"at trend {holt_trend:.2f}/month, spike July "
          f"forecast {spike_rows[0][3][6]:.1f} vs clean "
          f"{fc_a[6]:.1f}, level-shift bias "
          f"{met_shift[2]:.2f}, interval coverage "
          f"{coverage}/12; integers, indices, counts "
          f"and booleans exact, other values rel. tol. "
          f"1e-6).")


if __name__ == "__main__":
    main()
