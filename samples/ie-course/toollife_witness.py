#!/usr/bin/env python3
"""Independent witness for toollife.m (machining
economics: Taylor tool life V*T^n = C, minimum-cost
vs maximum-production-rate cutting speed, feed under
a surface-finish cap, profit-rate optima by price,
scenario and exponent-error sensitivity, annual
demand against capacity).

The .m script is run through Taraz (mr.run_source);
every printed number is consumed exactly once and
compared with a recomputation that shares no code
with the script.  Beyond closed-form recomputation
of each block, the two optima are cross-checked by
brute-force grid search and by a zero numerical
derivative, the profit-rate optima by an independent
ternary search plus a dominance check against both
classic optima, the 1-percent cost band by its
defining equation, and the feed table by the
invariance of optimal tool life.  Identities
asserted, not assumed: optimal life (1/n-1)*(tc+Ct/M)
at minimum cost and (1/n-1)*tc at maximum rate,
optimising with free edges lands exactly on the
maximum-rate speed, doubling the machine rate equals
halving the edge cost, the machine maximum is
dominated on cost and rate together.

Integers and booleans are compared exactly, other
values to 1e-6 relative (the script prints %.10g);
golden/ternary-search speeds to 1e-4 relative.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(HERE)))
from mr import run_source  # noqa: E402

D, L, F, DEPTH = 80.0, 240.0, 0.25, 2.0
N_EXP, C_TAY = 0.25, 300.0
M_RATE, C_EDGE, T_CHANGE, T_HANDLE = 1.20, 8.0, 1.5, 0.8
A0 = math.pi * D * L / 1000.0


def life(v, n=N_EXP, c=C_TAY):
    return (c / v) ** (1.0 / n)


def mach(v, f=F):
    return A0 / (f * v)


def cost(v, f=F, c_eff=C_TAY, m=M_RATE, ct=C_EDGE,
         tc=T_CHANGE, n=N_EXP):
    tm = mach(v, f)
    return m * T_HANDLE + m * tm \
        + (m * tc + ct) * tm / life(v, n, c_eff)


def ptime(v, f=F, c_eff=C_TAY, tc=T_CHANGE, n=N_EXP):
    tm = mach(v, f)
    return T_HANDLE + tm + tc * tm / life(v, n, c_eff)


def v_cost(m=M_RATE, ct=C_EDGE, tc=T_CHANGE,
           n=N_EXP, c=C_TAY):
    return c * (m / ((m * tc + ct) * (1.0 / n - 1.0))) ** n


def v_rate(tc=T_CHANGE, n=N_EXP, c=C_TAY):
    return c * (1.0 / (tc * (1.0 / n - 1.0))) ** n


def profit_rate(v, p):
    return (p - cost(v)) * 60.0 / ptime(v)


def ternary_max(fn, lo=50.0, hi=300.0):
    for _ in range(300):
        x1 = lo + (hi - lo) / 3.0
        x2 = hi - (hi - lo) / 3.0
        if fn(x1) < fn(x2):
            lo = x1
        else:
            hi = x2
    return (lo + hi) / 2.0


def main():
    vc, vp = v_cost(), v_rate()
    cp_vc, tp_vc = cost(vc), ptime(vc)
    cp_vp, tp_vp = cost(vp), ptime(vp)
    # Cross-checks by unrelated methods.
    assert abs(life(vc) - (1 / N_EXP - 1)
               * (T_CHANGE + C_EDGE / M_RATE)) < 1e-9
    assert abs(life(vp) - (1 / N_EXP - 1) * T_CHANGE) < 1e-9
    grid = [60.0 + 0.25 * i for i in range(881)]
    assert abs(min(grid, key=cost) - vc) < 0.3
    assert abs(min(grid, key=ptime) - vp) < 0.3
    for v0, fn in ((vc, cost), (vp, ptime)):
        slope = (fn(v0 + 1e-4) - fn(v0 - 1e-4)) / 2e-4
        assert abs(slope) < 1e-6, (v0, slope)
    assert 134 < vc < 136 and 205 < vp < 207
    assert cp_vp > 1.28 * cp_vc          # +28.6% cost
    assert tp_vc / tp_vp > 1.14          # +14.3% rate
    assert cost(250.0) > cp_vp and ptime(250.0) > tp_vp
    # Free edges -> exactly the maximum-rate speed.
    assert abs(v_cost(ct=0.0) - vp) < 1e-9

    with open(os.path.join(HERE, "toollife.m")) as fh:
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

    def take_row(row, exact_cols=(), rel=1e-6):
        for k, v in enumerate(row):
            take(v, exact=(k in exact_cols), rel=rel)

    take_row([D, L, F, DEPTH, N_EXP, C_TAY, M_RATE,
              C_EDGE, T_CHANGE, T_HANDLE, A0, vc,
              life(vc), cp_vc, tp_vc, 60.0 / tp_vc, vp,
              life(vp), cp_vp, tp_vp, 60.0 / tp_vp],
             exact_cols=(0, 1, 3, 5, 7))

    for v in range(60, 261, 10):
        tm, t_life, tp = mach(v), life(v), ptime(v)
        take_row([v, 1000.0 * v / (math.pi * D), tm,
                  t_life, t_life / tm, 1000.0 * tm / t_life,
                  cost(v), tp, 60.0 / tp,
                  2000.0 * v * F * DEPTH / 60000.0],
                 exact_cols=(0,))

    for v in (90.0, 110.0, vc, 150.0, 180.0, vp, 250.0):
        tm, t_life = mach(v), life(v)
        cp, tp = cost(v), ptime(v)
        take_row([v, tm, t_life, cp, tp, 60.0 / tp,
                  100.0 * (cp / cp_vc - 1.0),
                  100.0 * (tp_vc / tp - 1.0),
                  40000.0 * tm / t_life])
    assert cost(180.0) / cp_vc - 1.0 > 0.11   # catalogue
    assert cost(90.0) / cp_vc - 1.0 > 0.14    # conservative
    assert cost(250.0) / cp_vc - 1.0 > 0.74   # machine max

    k_tool = M_RATE * T_CHANGE + C_EDGE
    for v in (vc, vp):
        tm, t_life, cp = mach(v), life(v), cost(v)
        take_row([v, M_RATE * T_HANDLE, M_RATE * tm,
                  k_tool * tm / t_life, cp,
                  100.0 * k_tool * tm / t_life / cp,
                  100.0 * M_RATE * tm / cp])
    assert k_tool * mach(vp) / life(vp) / cp_vp > 0.51

    for mult in (0.7, 0.8, 0.9, 0.95, 1.0, 1.05, 1.1,
                 1.2, 1.3):
        v = mult * vc
        cp = cost(v)
        take_row([mult, v, cp, 100.0 * (cp / cp_vc - 1.0),
                  ptime(v)])

    def band_root(lo, hi, falling):
        # falling: cost decreases toward vc on [lo, vc];
        # otherwise cost increases away from vc on [vc, hi].
        for _ in range(200):
            mid = (lo + hi) / 2.0
            inside = cost(mid) <= 1.01 * cp_vc
            if inside == falling:
                hi = mid
            else:
                lo = mid
        return (lo + hi) / 2.0

    band_lo = band_root(60.0, vc, falling=True)
    band_hi = band_root(vc, 300.0, falling=False)
    take_row([band_lo, band_hi, band_hi - band_lo,
              band_hi / band_lo])
    assert abs(cost(band_lo) / cp_vc - 1.01) < 1e-9
    assert abs(cost(band_hi) / cp_vc - 1.01) < 1e-9
    assert band_hi - band_lo > 20.0

    f_max = math.sqrt(32.0 * 0.8 * 0.0032)
    feed_lives = []
    feed_cap_cp = None
    for i, ff in enumerate((0.10, 0.15, 0.20, 0.25,
                            f_max, 0.35, 0.40, 0.50)):
        c_eff = 150.0 / math.sqrt(ff)   # extended Taylor
        vf = v_cost(c=c_eff)
        tm = mach(vf, ff)
        t_life = life(vf, c=c_eff)
        feed_lives.append(t_life)
        cp = cost(vf, f=ff, c_eff=c_eff)
        tp = ptime(vf, f=ff, c_eff=c_eff)
        ra = 1000.0 * ff ** 2 / (32.0 * 0.8)
        if i == 4:
            feed_cap_cp = cp
            assert abs(ra - 3.2) < 1e-9
        take_row([ff, ra, vf, tm, t_life, cp, tp,
                  60.0 / tp, 1.0 if ra <= 3.2 else 0.0],
                 exact_cols=(8,))
    # Optimal life is feed-invariant; cost falls in feed.
    assert max(feed_lives) - min(feed_lives) < 1e-9
    assert feed_cap_cp < cp_vc

    prof_speeds = []
    for p in (4.5, 6.0, 8.0, 12.0, 20.0, 40.0):
        v_star = ternary_max(lambda v: profit_rate(v, p))
        prof_speeds.append(v_star)
        cp, tp = cost(v_star), ptime(v_star)
        # Dominance over both classic optima, independently.
        assert profit_rate(v_star, p) >= profit_rate(vc, p)
        assert profit_rate(v_star, p) >= profit_rate(vp, p)
        take(p, exact=False)
        take(v_star, rel=1e-4)
        take_row([cp, tp, 60.0 / tp, p - cp,
                  (p - cp) * 60.0 / tp], rel=1e-4)
    assert prof_speeds == sorted(prof_speeds)
    assert vc < prof_speeds[0] < prof_speeds[-1] < vp

    scenarios = [
        (1.2, 8, 1.5, 0.25, 300), (0.6, 8, 1.5, 0.25, 300),
        (2.4, 8, 1.5, 0.25, 300), (1.2, 4, 1.5, 0.25, 300),
        (1.2, 16, 1.5, 0.25, 300), (1.2, 8, 0.3, 0.25, 300),
        (1.2, 8, 4, 0.25, 300), (1.2, 8, 1.5, 0.125, 60),
        (1.2, 8, 1.5, 0.4, 650),
    ]
    scen_speeds = []
    for m_s, ct_s, tc_s, n_s, c_s in scenarios:
        v_s = v_cost(m=m_s, ct=ct_s, tc=tc_s, n=n_s, c=c_s)
        scen_speeds.append(v_s)
        cp = cost(v_s, c_eff=c_s, m=m_s, ct=ct_s,
                  tc=tc_s, n=n_s)
        tp = ptime(v_s, c_eff=c_s, tc=tc_s, n=n_s)
        take_row([m_s, ct_s, tc_s, n_s, c_s, v_s,
                  life(v_s, n_s, c_s), cp, tp, 60.0 / tp])
        assert abs(life(v_s, n_s, c_s)
                   - (1 / n_s - 1) * (tc_s + ct_s / m_s)) < 1e-9
    # Only Ct/M enters: doubled rate == halved edge cost.
    assert abs(scen_speeds[2] - scen_speeds[3]) < 1e-9
    assert scen_speeds[7] < 40.0        # HSS optimum
    assert scen_speeds[8] > 230.0       # ceramic optimum

    t_anchor = life(120.0)
    assert abs(t_anchor - 39.0625) < 1e-12
    exp_pen = {}
    for n_true in (0.15, 0.20, 0.25, 0.30, 0.35):
        c_true = 120.0 * t_anchor ** n_true
        v_true = v_cost(n=n_true, c=c_true)
        cp_plan = cost(vc, c_eff=c_true, n=n_true)
        cp_true = cost(v_true, c_eff=c_true, n=n_true)
        pen = 100.0 * (cp_plan / cp_true - 1.0)
        exp_pen[n_true] = pen
        take_row([n_true, c_true, life(vc, n_true, c_true),
                  cp_plan, v_true, cp_true, pen,
                  life(180.0, n_true, c_true)])
    assert exp_pen[0.15] > 5.0 and abs(exp_pen[0.25]) < 1e-9
    # Extrapolation to 180 under true n=0.15 errs 2.9x.
    c15 = 120.0 * t_anchor ** 0.15
    assert life(180.0) / life(180.0, 0.15, c15) > 2.9

    ignore_speeds = [vc, v_cost(ct=0.0),
                     v_cost(tc=0.0), 250.0]
    for code, v in enumerate(ignore_speeds):
        cp = cost(v)
        take_row([code, v, cp, 100.0 * (cp / cp_vc - 1.0),
                  ptime(v)], exact_cols=(0,))
    assert abs(ignore_speeds[1] - vp) < 1e-9
    assert cost(ignore_speeds[2]) / cp_vc - 1.0 < 0.01

    annual = {}
    for dem in (30000, 40000, 45000, 50000):
        h_c = dem * tp_vc / 60.0
        h_p = dem * tp_vp / 60.0
        annual[dem] = (h_c, h_p)
        take_row([dem, h_c, h_p, dem * cp_vc, dem * cp_vp,
                  dem * (cp_vp - cp_vc),
                  dem * mach(vc) / life(vc),
                  dem * mach(vp) / life(vp),
                  1.0 if h_c <= 2000 else 0.0,
                  1.0 if h_p <= 2000 else 0.0],
                 exact_cols=(0, 8, 9))
    assert annual[40000][0] < 2000 < annual[45000][0]
    assert annual[45000][1] < 2000
    assert 40000 * (cp_vp - cp_vc) > 43000

    grid2 = [60.0 + 0.5 * i for i in range(441)]
    best_v = min(grid2, key=cost)
    fast_v = max(grid2, key=lambda v: 60.0 / ptime(v))
    take_row([best_v, cost(best_v), fast_v,
              60.0 / ptime(fast_v)])
    assert abs(best_v - vc) <= 0.5 and abs(fast_v - vp) <= 0.5

    expected_bools = [
        vc < vp and cp_vc < cp_vp,
        cp_vp > 1.25 * cp_vc and tp_vp < tp_vc,
        cost(250.0) > cp_vp and ptime(250.0) > tp_vp,
        band_lo < vc < band_hi and band_hi - band_lo > 20,
        feed_cap_cp < cp_vc,
        prof_speeds[-1] > prof_speeds[0]
        and prof_speeds[-1] < vp and prof_speeds[0] > vc,
        abs(ignore_speeds[1] - vp) < 1e-9,
        exp_pen[0.15] > 5.0,
        annual[45000][0] > 2000 > annual[45000][1],
        abs(scen_speeds[2] - scen_speeds[3]) < 1e-9,
    ]
    for expected in expected_bools:
        take(1.0 if expected else 0.0, exact=True)

    assert cursor == len(printed), (cursor, len(printed))
    assert checks == len(printed), (checks, len(printed))
    print(f"PASS {checks}/{len(printed)}: every printed "
          f"value checked independently (optima cross-"
          f"checked by grid search and zero derivative, "
          f"profit optima by ternary search); minimum "
          f"cost V {vc:.2f} Cp {cp_vc:.4f} rate "
          f"{60/tp_vc:.2f}/h vs maximum rate V {vp:.2f} "
          f"Cp {cp_vp:.4f} (+{100*(cp_vp/cp_vc-1):.2f}%) "
          f"rate {60/tp_vp:.2f}/h, catalogue 180 "
          f"+{100*(cost(180.0)/cp_vc-1):.2f}%, 1% band "
          f"{band_lo:.2f}-{band_hi:.2f}, feed cap "
          f"{f_max:.4f} Cp {feed_cap_cp:.4f}, profit "
          f"speed {prof_speeds[0]:.2f} (p=4.5) to "
          f"{prof_speeds[-1]:.2f} (p=40); integers and "
          f"booleans exact, other values rel. tol. 1e-6).")


if __name__ == "__main__":
    main()
