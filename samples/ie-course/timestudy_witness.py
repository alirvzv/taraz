#!/usr/bin/env python3
"""Independent witness for timestudy.m (stopwatch
elemental time study: 6 elements, 15 cycles,
Westinghouse rating, 17 percent allowances,
standard time, required observations, confidence
interval under pace correlation, analyst
disagreement, rating and allowance sensitivity,
foreign-element handling scenarios, learning
drift, incentive plans piecework / Halsey /
Rowan / Gantt / Bedaux, loose and tight
standards, staffing with overtime, method
improvement payback).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script (NumPy vector statistics, median,
polyfit and corrcoef here; hand loops, a bubble
sort and sum-of-squares formulas there).  The
synthetic data matrix is regenerated from its
stated seed and asserted equal to the literal
embedded here and printed by the script.  Beyond
recomputation, the headline claims are asserted
from recomputed values: deburr and inspect need
roughly twice the cycles taken, analyst
disagreement exceeds the independent sampling
half-width, allowance conventions span more than
sampling error, robust estimators agree with the
retained mean while fastest-10 handling does not,
the cycle trend slopes down, Rowan beats Halsey
at e = 1.8 and loses at e = 3 with an exact
crossover at e = 2, the Gantt jump is 32, a 15
percent loose standard pays 184 at true standard
pace, and demand 1050 is cheapest with overtime
rather than an eleventh operator.

Integers, indices, counts and booleans are compared
exactly, other values to 1e-6 relative (the script
prints %.10g).
"""
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

X = np.array([
    [0.39, 0.46, 0.49, 0.37, 0.43, 0.45, 0.40, 0.42,
     0.47, 0.44, 0.36, 0.45, 0.42, 0.38, 0.40],
    [0.27, 0.30, 0.29, 0.28, 0.28, 0.24, 0.32, 0.26,
     0.29, 0.31, 0.27, 0.26, 0.27, 0.30, 0.30],
    [1.84, 1.85, 1.91, 1.85, 1.88, 1.83, 1.84, 1.83,
     1.84, 1.81, 1.85, 1.89, 1.87, 1.92, 1.89],
    [0.49, 0.74, 0.56, 0.61, 0.55, 0.58, 0.43, 0.61,
     1.65, 0.59, 0.53, 0.48, 0.63, 0.56, 0.53],
    [0.43, 0.35, 0.39, 0.32, 0.39, 0.39, 0.37, 0.25,
     0.31, 0.33, 0.36, 0.28, 0.37, 0.40, 0.31],
    [0.51, 0.51, 0.49, 0.50, 0.44, 0.47, 0.49, 0.44,
     0.44, 0.54, 0.45, 0.41, 0.48, 0.40, 0.41]])
COMP = np.array([
    [0.06, 0.05, 0.02, 0.01],
    [0.03, 0.05, 0.00, 0.01],
    [0.00, 0.00, 0.00, 0.00],
    [0.03, 0.02, -0.03, -0.02],
    [0.06, 0.02, 0.02, 0.03],
    [0.03, 0.02, 0.00, 0.00]])
RATING_B = np.array([1.06, 1.03, 1.00, 0.96, 1.05, 1.01])
ALLOW = np.array([0.05, 0.04, 0.02, 0.03, 0.03])
SHIFT_MIN, WAGE, SHIFT_H = 480.0, 20.0, 8.0


def regenerate():
    rng = np.random.default_rng(923)
    base = [0.42, 0.28, 1.85, 0.55, 0.34, 0.47]
    cvs = [0.07, 0.09, 0.012, 0.11, 0.13, 0.08]
    drift = [-0.005, -0.003, 0.0, -0.007, -0.004, -0.005]
    out = np.zeros((6, 15))
    for i in range(6):
        for j in range(15):
            out[i, j] = round(
                base[i] + drift[i] * (j - 7)
                + rng.normal(0, base[i] * cvs[i]), 2)
    out[3, 8] = 1.65
    return out


def retained(i):
    return np.delete(X[i], 8) if i == 3 else X[i]


def earn(e):
    saved_h = max(8.0 * e - 8.0, 0.0)
    return {
        "time": 160.0,
        "piece": 160.0 * e,
        "halsey": 160.0 + 10.0 * saved_h,
        "rowan": 160.0 + (160.0 * (e - 1.0) / e
                          if e > 1 else 0.0),
        "gantt": 192.0 * e if e >= 1 else 160.0,
        "bedaux": 160.0 + 15.0 * saved_h,
    }


def main():
    assert np.array_equal(regenerate(), X)

    rating = 1.0 + COMP.sum(axis=1)
    ret = [retained(i) for i in range(6)]
    n_ret = np.array([len(r) for r in ret], dtype=float)
    mean_all = X.mean(axis=1)
    sd_all = X.std(axis=1, ddof=1)
    mean_ret = np.array([r.mean() for r in ret])
    sd_ret = np.array([r.std(ddof=1) for r in ret])
    nt = mean_ret * rating
    nt_man = nt.sum() - nt[2]
    nt_tot = nt.sum()
    a_tot = ALLOW.sum()
    st = nt_tot * (1 + a_tot)
    st_shift = nt_tot / (1 - a_tot)
    st_man = nt[2] + nt_man * (1 + a_tot)
    q_std = SHIFT_MIN / st
    obs_mean = np.delete(X.sum(axis=0), 8).mean()
    n_req = {eps: np.ceil((1.96 * sd_ret
                           / (eps * mean_ret)) ** 2)
             for eps in (0.10, 0.05, 0.03)}
    assert list(n_req[0.05].astype(int)) == \
        [13, 9, 1, 28, 31, 13]
    assert 4.79 < st < 4.80 and q_std > 100
    # Allowance conventions span more than sampling.
    assert st_shift / st > 1.025 and st_man / st < 0.94

    var_mean = (rating * sd_ret) ** 2 / n_ret
    ci_rows = []
    for rho in (0.0, 0.3, 0.6):
        cov = np.zeros((6, 6))
        for i in range(6):
            for j in range(6):
                if i == j:
                    cov[i, j] = var_mean[i]
                elif i != 2 and j != 2:
                    cov[i, j] = (rho * rating[i] * sd_ret[i]
                                 * rating[j] * sd_ret[j]
                                 / math.sqrt(n_ret[i]
                                             * n_ret[j]))
        se = math.sqrt(cov.sum())
        half = 1.96 * se
        ci_rows.append((rho, se, half, nt_tot - half,
                        nt_tot + half,
                        (nt_tot - half) * (1 + a_tot),
                        (nt_tot + half) * (1 + a_tot),
                        100 * half / nt_tot))
    half_rel0 = ci_rows[0][7]
    assert ci_rows[2][7] > 1.6 * half_rel0

    nt_b = mean_ret * RATING_B
    nt_b_tot = nt_b.sum()
    analyst_diff = 100 * (nt_b_tot - nt_tot) / nt_tot
    assert abs(analyst_diff) > half_rel0

    rating_sens = []
    manual = [0, 1, 3, 4, 5]
    for di in range(9):
        delta = (-100 + 25 * di) / 1000
        r2 = rating.copy()
        r2[manual] += delta
        nt_d = float(mean_ret @ r2)
        st_d = nt_d * (1 + a_tot)
        rating_sens.append((delta, nt_d, st_d,
                            SHIFT_MIN / st_d,
                            100 * WAGE * st_d / 60))
    assert rating_sens[0][3] > 105 and rating_sens[8][3] < 96

    allow_sweep = []
    for ai in range(11):
        a = 3 * ai / 100
        st_a = nt_tot * (1 + a)
        allow_sweep.append((a, st_a, 60 / st_a,
                            SHIFT_MIN / st_a))

    scen_means = [
        mean_ret,
        mean_all,
        np.array([np.sort(X[i])[:10].mean()
                  for i in range(6)]),
        np.array([np.sort(X[i])[5:].mean()
                  for i in range(6)]),
        np.array([np.median(r) for r in ret]),
        np.array([np.sort(r)[1:-1].mean() for r in ret]),
    ]
    scen_rows = []
    for sid, m in enumerate(scen_means, start=1):
        nt_s = float(m @ rating)
        st_s = nt_s * (1 + a_tot)
        scen_rows.append((sid, nt_s, st_s,
                          SHIFT_MIN / st_s,
                          100 * (st_s - st) / st))
    assert scen_rows[1][4] > 1.5      # foreign included
    assert scen_rows[2][4] < -3.0      # fastest 10
    assert scen_rows[3][4] > 6.0       # slowest 10
    assert abs(scen_rows[4][4]) < 0.2  # median agrees
    assert abs(scen_rows[5][4]) < 0.2  # trimmed agrees

    trend_rows = []
    for i in range(6):
        cyc = (np.delete(np.arange(1, 16), 8)
               if i == 3 else np.arange(1, 16))
        slope, inter = np.polyfit(cyc, ret[i], 1)
        f5, l5 = ret[i][:5].mean(), ret[i][-5:].mean()
        trend_rows.append((i + 1, f5, l5,
                           100 * (l5 - f5) / f5,
                           slope, inter))
    tot = np.delete(X.sum(axis=0), 8)
    tot_cyc = np.delete(np.arange(1, 16), 8)
    t_slope, t_inter = np.polyfit(tot_cyc, tot, 1)
    t_r = np.corrcoef(tot_cyc, tot)[0, 1]
    assert t_slope < -0.01 and t_r < -0.4

    incentive = []
    for ei in range(13):
        e = (60 + 10 * ei) / 100
        q = e * q_std
        w = earn(e)
        incentive.append(
            (e, q, w["time"], w["piece"], w["halsey"],
             w["rowan"], w["gantt"], w["bedaux"],
             w["piece"] / q, w["halsey"] / q,
             w["rowan"] / q, w["gantt"] / q,
             w["bedaux"] / q))
    assert earn(1.8)["rowan"] > earn(1.8)["halsey"]
    assert earn(3.0)["rowan"] < earn(3.0)["halsey"]
    assert abs(earn(2.0)["rowan"]
               - earn(2.0)["halsey"]) < 1e-12
    assert earn(1.0)["gantt"] - 160.0 == 32.0
    assert earn(0.6)["piece"] == 96.0

    loose_rows = []
    for f in (0.85, 0.925, 1.0, 1.075, 1.15):
        for e_true in (1.0, 1.2):
            w = earn(f * e_true)
            loose_rows.append(
                (f, e_true, f * e_true, w["piece"],
                 w["halsey"], w["rowan"], w["gantt"],
                 w["bedaux"]))
    assert abs(earn(1.15)["piece"] - 184.0) < 1e-12

    def crew_option(demand, c):
        reg = c * q_std
        ot = max(0.0, (demand - reg) / (c * q_std / SHIFT_H))
        cost = c * WAGE * SHIFT_H + c * ot * 1.5 * WAGE
        return reg, ot, ot <= 2, cost

    staff_table = []
    for c in range(8, 13):
        reg, ot, feas, cost = crew_option(1000, c)
        staff_table.append((c, reg, ot, 1.0 if feas else 0.0,
                            cost, cost / 1000))
    best_rows = []
    for demand in (900, 1000, 1050, 1200):
        options = [(crew_option(demand, c)[3], c,
                    crew_option(demand, c)[1],
                    crew_option(demand, c)[0])
                   for c in range(6, 15)
                   if crew_option(demand, c)[2]]
        cost, c, ot, reg = min(options)
        best_rows.append((demand, c, ot, cost,
                          cost / demand, reg))
    assert best_rows[2][1] == 10 and best_rows[2][2] > 0
    assert best_rows[2][3] < 1760.0

    improve_rows = []
    for red in (0.04, 0.08, 0.12):
        st_new = (nt[2] + nt_man * (1 - red)) * (1 + a_tot)
        save = WAGE * (st - st_new) / 60
        annual = save * 25000
        improve_rows.append(
            (red, st_new, SHIFT_MIN / st_new, save,
             annual, 6000 / (annual / 12), 6000 / save))
    assert improve_rows[1][5] > 36

    with open(os.path.join(HERE, "timestudy.m")) as fh:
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

    take_row([6, 15, 4, 9, 1.65, SHIFT_MIN, WAGE, SHIFT_H],
             exact_cols=(0, 1, 2, 3, 5, 6, 7))
    for i in range(6):
        for j in range(15):
            take_row([i + 1, j + 1, X[i, j],
                      1 if (i == 3 and j == 8) else 0],
                     exact_cols=(0, 1, 3))
    for i in range(6):
        take_row([i + 1, *COMP[i], rating[i]],
                 exact_cols=(0,))
    for i in range(6):
        prec = (100 * 1.96 * sd_ret[i]
                / (math.sqrt(n_ret[i]) * mean_ret[i]))
        take_row([i + 1, n_ret[i], mean_all[i], sd_all[i],
                  mean_ret[i], sd_ret[i], ret[i].min(),
                  ret[i].max(), sd_ret[i] / mean_ret[i],
                  n_req[0.10][i], n_req[0.05][i],
                  n_req[0.03][i], prec, rating[i], nt[i],
                  1 if n_req[0.05][i] <= n_ret[i] else 0],
                 exact_cols=(0, 1, 9, 10, 11, 15))
    take_row([*ALLOW, a_tot])
    take_row([nt_man, nt[2], nt_tot, a_tot, st, st_shift,
              st_man, 60 / st, q_std, SHIFT_MIN / st_shift,
              SHIFT_MIN / st_man, obs_mean,
              100 * st / obs_mean, WAGE * st / 60])
    for row in ci_rows:
        take_row(row)
    for i in range(6):
        take_row([i + 1, rating[i], RATING_B[i], nt[i],
                  nt_b[i], nt_b[i] - nt[i]],
                 exact_cols=(0,))
    take_row([nt_b_tot, nt_b_tot * (1 + a_tot),
              SHIFT_MIN / (nt_b_tot * (1 + a_tot)),
              analyst_diff])
    for row in rating_sens:
        take_row(row)
    for row in allow_sweep:
        take_row(row)
    for row in scen_rows:
        take_row(row, exact_cols=(0,))
    for row in trend_rows:
        take_row(row, exact_cols=(0,))
    take_row([0, tot[:5].mean(), tot[-5:].mean(),
              100 * (tot[-5:].mean() - tot[:5].mean())
              / tot[:5].mean(), t_slope, t_inter, t_r],
             exact_cols=(0,))
    for row in incentive:
        take_row(row)
    for e in (2.0, 2.5, 3.0):
        w = earn(e)
        take_row([e, w["piece"], w["halsey"], w["rowan"],
                  w["gantt"], w["bedaux"]])
    take_row([16.0, 8.0, 160 / 1.2 ** 2 * 0.1, 19.2, 12.0])
    take_row([160.0, earn(1.0)["gantt"],
              earn(1.0)["gantt"] - 160.0, 320.0])
    for row in loose_rows:
        take_row(row)
    for row in staff_table:
        take_row(row, exact_cols=(0, 3))
    for row in best_rows:
        take_row(row, exact_cols=(0, 1))
    for row in improve_rows:
        take_row(row)

    expected_bools = [
        n_req[0.05][3] > 15 and n_req[0.05][4] > 15,
        4.79 < st < 4.80 and q_std > 100,
        abs(analyst_diff) > half_rel0,
        scen_rows[1][4] > 1.5,
        scen_rows[2][4] < -3.0,
        abs(scen_rows[4][4]) < 0.2,
        t_slope < -0.01 and t_r < -0.4,
        earn(1.8)["rowan"] > earn(1.8)["halsey"]
        and earn(3.0)["rowan"] < earn(3.0)["halsey"],
        abs(earn(1.0)["gantt"] - 192.0) < 1e-9,
        abs(earn(1.15)["piece"] - 184.0) < 1e-9,
        best_rows[2][1] == 10 and best_rows[2][2] > 0,
        improve_rows[1][5] > 36,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (data matrix "
          f"regenerated from seed 923 and asserted "
          f"equal, required-n and analyst-disagreement "
          f"claims asserted from recomputed values); "
          f"standard time {st:.3f} min, standard output "
          f"{q_std:.2f}/shift, required n at 5 percent "
          f"{list(n_req[0.05].astype(int))}, sampling "
          f"half-width {half_rel0:.2f} percent vs analyst "
          f"B {analyst_diff:.2f} percent, foreign-element "
          f"inflation {scen_rows[1][4]:.2f} percent, "
          f"fastest-10 deflation {scen_rows[2][4]:.2f} "
          f"percent, cycle slope {t_slope:.4f} min/cycle "
          f"(r {t_r:.2f}), Rowan/Halsey crossover e = 2, "
          f"Gantt jump 32, demand-1050 best crew "
          f"{best_rows[2][1]} + {best_rows[2][2]:.3f} "
          f"overtime hours at cost {best_rows[2][3]:.2f}; "
          f"integers, indices, counts and booleans exact, "
          f"other values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
