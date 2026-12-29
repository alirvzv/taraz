#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for dfa965.m
(design-for-assembly redesign
portfolio, step 965).

The quality/manufacturing thread
already held SPC, acceptance
sampling, gauge R&R, capability and
tolerance stack-up, and layout held
QAP/CRAFT; none asks the Boothroyd-
Dewhurst question -- theoretical
minimum part count, DFA efficiency
3*Nmin/T, and which redesign actions
are worth their tooling once part
cost, labour, defect and service
consequences are priced.  This step
builds that mechanism on a synthetic
24-part benchtop air compressor:
14 redesign actions with tooling,
time / part-cost / defect / service
/ part-count effects, prerequisite
and conflict rules, and five pair
interactions that break additivity.

The .m script enumerates all 16384
subsets vectorised.  This witness
does NOT trust that code: it rebuilds
the subset totals with numpy bit
operations (the script uses mod/floor
extraction), recomputes every printed
number, re-runs every design search,
ladder, greedy rival, toggle and
robustness redesign from first
principles, solves the IRR with
scipy brentq (the script bisects),
and then measures the labelled
approximations: assembly-time spread
and percentiles by seeded lognormal
per-part simulation, defect rate by
seeded Bernoulli simulation, NPV
under lognormal volume by seeded
simulation against the script's
normal-approximation P(NPV < 0), and
the Wright learning-curve average
against the exact finite sum.
Ordering assertions are read off the
recomputed numbers: the budget-90000
portfolio keeping most of the NPV on
half the tooling, the 28% efficiency
target costing almost no NPV but
42000 more tooling, greedy-by-time
collapsing under the budget while
greedy-by-ratio matches the exact
budget optimum, the sealed module's
razor-thin rejection margin, and
service-cost regret dwarfing every
other robustness regret.

Integers, counts, ids and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g).
"""
import math
import os

import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

PART_H = [4.2, 3.6, 2.8, 5.1, 3.2, 2.4, 1.8, 1.8,
          1.8, 1.8, 2.1, 2.1, 2.6, 1.5, 1.5, 3.9,
          2.9, 2.2, 1.6, 1.6, 4.6, 3.4, 2.7, 1.9]
PART_I = [6.8, 5.4, 4.6, 7.9, 4.8, 3.6, 2.7, 2.7,
          2.7, 2.7, 3.1, 3.1, 3.9, 2.2, 2.2, 5.6,
          4.3, 3.3, 2.4, 2.4, 6.9, 5.1, 4.0, 2.8]
PART_MIN = [1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 0]
T0 = sum(h + i for h, i in zip(PART_H, PART_I))
N0, NMIN = 24, sum(PART_MIN)
EFF0 = 3 * NMIN / T0

KK = [22000, 9000, 38000, 14000, 16000, 7000,
      24000, 5000, 20000, 6000, 22000, 4000,
      11000, 42000]
DTA = [9, 6, 12, 7, 5, 4.5, 8, 3.5, 10, 5, 7,
       2.5, 6, 11]
DPA = [0.35, 0.10, 0.45, 0.05, 0.30, 0.02, 0.25,
       0.08, 0.30, 0.55, 0.20, 0.00, 0.12, 0.55]
DDA = [0.0010, 0.0006, 0.0012, 0.0005, 0.0003,
       0.0014, 0.0007, 0.0004, 0.0006, 0.0002,
       0.0009, 0.0003, 0.0018, 0.0005]
DSA = [0, 0, 0.28, 0, 0.06, 0, 0.12, 0, 0.18, 0,
       0.10, 0, 0.02, 0.30]
DNA = [2, 1, 3, 1, 1, 0, 1, 0, 2, 0, 1, 0, 1, 2]
# (a, b, ddt, ddp, ddd, dds, dK), 1-based
INTER = [(1, 2, -2.5, 0, 0, 0, 0),
         (3, 7, 0, 0.06, 0, 0, -4000),
         (5, 11, -2.0, 0, 0, 0, 0),
         (10, 12, 0, 0, 0.0004, 0, 0),
         (1, 4, -1.5, 0, 0, 0, 0)]
VOL, WAGE, CDEF = 30000.0, 26.0, 75.0
RATE, HORIZ, P0 = 0.10, 5, 0.018
AANN = (1 - (1 + RATE) ** -HORIZ) / RATE

# exact enumeration, script tie-break
# order (action 1 varying fastest)
idx = np.arange(16384)
X = ((idx[:, None] >> np.arange(14)[None, :])
     & 1).astype(float)
KT = X @ np.array(KK, dtype=float)
DTT = X @ np.array(DTA, dtype=float)
DPT = X @ np.array(DPA)
DDT = X @ np.array(DDA)
DST = X @ np.array(DSA)
DNT = X @ np.array(DNA, dtype=float)
for a, b, xdt, xdp, xdd, xds, xk in INTER:
    m = X[:, a - 1] * X[:, b - 1]
    KT = KT + m * xk
    DTT = DTT + m * xdt
    DPT = DPT + m * xdp
    DDT = DDT + m * xdd
    DST = DST + m * xds
FEAS = ((X[:, 6] * (1 - X[:, 2])
         + X[:, 10] * (1 - X[:, 4])
         + X[:, 3] * X[:, 8]
         + X[:, 5] * X[:, 12]) == 0)
U_ALL = DPT + WAGE * DTT / 3600 + CDEF * DDT - DST
NPV_ALL = -KT + AANN * VOL * U_ALL


def design(vol=VOL, wage=WAGE, cdef=CDEF,
           rate=RATE, horiz=HORIZ, kscale=1.0,
           real=1.0, serv=1.0, cmode=0,
           bound=0.0, obj=1):
    aann = (1 - (1 + rate) ** -horiz) / rate
    u = DPT + wage * real * DTT / 3600 \
        + cdef * real * DDT - serv * DST
    npv = -kscale * KT + aann * vol * u
    t = T0 - DTT
    eff = 3 * NMIN / t
    parts = N0 - DNT
    viol = ~FEAS
    if cmode == 1:
        viol = viol | (KT > bound)
    elif cmode == 2:
        viol = viol | (KT > bound * vol * u)
    elif cmode == 3:
        viol = viol | (eff < bound)
    elif cmode == 4:
        viol = viol | (parts > bound)
    elif cmode == 5:
        viol = viol | (DST > 0)
    elif cmode == 6:
        viol = viol | (npv < 0)
    score = npv if obj == 1 else DTT
    score = np.where(viol, -np.inf, score)
    ix = int(np.argmax(score))
    pb = KT[ix] / (vol * u[ix]) if u[ix] > 0 else -1
    return (list(X[ix]) + [KT[ix], t[ix], eff[ix],
            parts[ix], u[ix], vol * u[ix],
            npv[ix], pb, P0 - DDT[ix]])


def eval_set(x, vol=VOL, wage=WAGE, cdef=CDEF,
             rate=RATE, horiz=HORIZ, kscale=1.0,
             real=1.0, serv=1.0):
    s = {i + 1 for i, v in enumerate(x) if v}
    k = sum(KK[i - 1] for i in s)
    dt = sum(DTA[i - 1] for i in s)
    dp = sum(DPA[i - 1] for i in s)
    dd = sum(DDA[i - 1] for i in s)
    ds = sum(DSA[i - 1] for i in s)
    dn = sum(DNA[i - 1] for i in s)
    for a, b, xdt, xdp, xdd, xds, xk in INTER:
        if a in s and b in s:
            dt += xdt; dp += xdp; dd += xdd
            ds += xds; k += xk
    feas = not ((7 in s and 3 not in s)
                or (11 in s and 5 not in s)
                or (4 in s and 9 in s)
                or (6 in s and 13 in s))
    aann = (1 - (1 + rate) ** -horiz) / rate
    u = dp + wage * real * dt / 3600 \
        + cdef * real * dd - serv * ds
    npv = -kscale * k + aann * vol * u
    t = T0 - dt
    pb = k / (vol * u) if u > 0 else -1
    return [k, dt, dp, dd, ds, dn, u, npv, t,
            3 * NMIN / t, N0 - dn, pb, P0 - dd,
            1 if feas else 0]


def greedy(key_type, budget):
    keys = []
    for i in range(14):
        xi = [0] * 14; xi[i] = 1
        e = eval_set(xi)
        if key_type == 1:
            keys.append(e[7] / KK[i])
        elif key_type == 2:
            keys.append(DTA[i])
        else:
            keys.append(-KK[i])
    x = [0] * 14
    for _ in range(14):
        best_key, best_i = -np.inf, None
        for i in range(14):
            if x[i] == 0:
                cand = list(x); cand[i] = 1
                e = eval_set(cand)
                if e[13] == 1 and e[0] <= budget \
                        and keys[i] > best_key:
                    best_key, best_i = keys[i], i
        if best_i is None:
            break
        x[best_i] = 1
    return x


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "dfa965.m")) as fh:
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

    def assert_check(cond, msg):
        nonlocal checks
        checks += 1
        assert cond, msg

    take_row([N0, NMIN, T0, EFF0, 14, VOL, WAGE,
              CDEF, RATE, HORIZ, P0, 16384,
              int(np.sum(FEAS)), AANN],
             exact_cols=(0, 1, 4, 5, 6, 7, 9, 11, 12))

    # (A) designs
    des = {}
    for mode in range(1, 9):
        kw = {}
        if mode == 2:
            kw = dict(cmode=1, bound=90000)
        if mode == 3:
            kw = dict(cmode=2, bound=1.5)
        if mode == 4:
            kw = dict(cmode=3, bound=0.28)
        if mode == 5:
            kw = dict(cmode=4, bound=11)
        if mode == 6:
            kw = dict(cmode=5)
        if mode == 7:
            kw = dict(cmode=6, obj=2)
        if mode == 8:
            kw = dict(vol=12000)
        d = design(**kw)
        row = [mode] + d
        des[mode] = row
        take_row(row, exact_cols=tuple(range(16))
                 + (18,))
    x_ch = [int(v) for v in des[1][1:15]]
    k_ch, t_ch = des[1][15], des[1][16]
    eff_ch, parts_ch = des[1][17], des[1][18]
    u_ch, ann_ch = des[1][19], des[1][20]
    npv_ch, pb_ch, p_ch = des[1][21], des[1][22], \
        des[1][23]
    x_bud = [int(v) for v in des[2][1:15]]
    x_noserv = [int(v) for v in des[6][1:15]]

    pairs = {}
    for vol, wage in ((15000, 26), (50000, 18),
                      (30000, 40), (12000, 16)):
        d = design(vol=vol, wage=wage)
        pairs[(vol, wage)] = d
        take_row([vol, wage] + d[:14]
                 + [d[14], d[16], d[20]],
                 exact_cols=(0, 1)
                 + tuple(range(2, 16)))

    # (B) ladders
    ladders = {}
    for name, vals, kwname in (
            ("V", (8000, 15000, 30000, 50000,
                   80000), "vol"),
            ("w", (12, 18, 26, 36, 48), "wage"),
            ("kscale", (0.5, 0.75, 1, 1.5, 2),
             "kscale"),
            ("cDef", (0, 40, 75, 150, 300),
             "cdef"),
            ("r", (0.04, 0.08, 0.10, 0.16, 0.22),
             "rate")):
        ladders[name] = {}
        for val in vals:
            d = design(**{kwname: val})
            ladders[name][val] = d
            take_row([val] + d[:14] + [d[14], d[20]],
                     exact_cols=tuple(range(1, 15)))

    # (C) rivals
    riv_x = [[0] * 14,
             [1, 1, 1, 1, 1, 0, 1, 1, 0, 1, 1, 1,
              1, 1],
             greedy(1, 90000), greedy(2, 90000),
             greedy(3, 90000), x_bud, x_noserv,
             x_ch]
    rivals = {}
    for kind in range(1, 9):
        e = eval_set(riv_x[kind - 1])
        row = [kind] + riv_x[kind - 1] \
            + [e[0], e[8], e[9], e[10], e[6],
               e[7], e[11]]
        rivals[kind] = row
        take_row(row, exact_cols=tuple(range(15))
                 + (18,))

    # (D) tables
    for i in range(24):
        tot = PART_H[i] + PART_I[i]
        take_row([i + 1, PART_H[i], PART_I[i], tot,
                  PART_MIN[i], 100 * tot / T0],
                 exact_cols=(0, 4))
    act_rows = {}
    for i in range(14):
        xi = [0] * 14; xi[i] = 1
        e = eval_set(xi)
        row = [i + 1, KK[i], DTA[i], DPA[i],
               DDA[i], DSA[i], DNA[i], e[6],
               VOL * e[6], e[7], e[11]]
        act_rows[i + 1] = row
        take_row(row, exact_cols=(0, 1, 6))
    for a, b, xdt, xdp, xdd, xds, xk in INTER:
        take_row([a, b, xdt, xdp, xdd, xds, xk],
                 exact_cols=(0, 1, 6))

    # (E) chosen summary
    irr = brentq(
        lambda rr: -k_ch + ann_ch
        * (1 - (1 + rr) ** -HORIZ) / rr,
        1e-9, 3.0)
    scale_t = t_ch / T0
    sd_time = 0.22 * scale_t * math.sqrt(
        sum((h + i) ** 2
            for h, i in zip(PART_H, PART_I)))
    take_row([t_ch, eff_ch, parts_ch, k_ch, u_ch,
              ann_ch, npv_ch, pb_ch, irr, p_ch,
              VOL * p_ch, VOL * p_ch * CDEF,
              sd_time],
             exact_cols=(2, 3))
    cum = 0.0
    for yr in range(6):
        cf = -k_ch if yr == 0 else ann_ch
        disc = cf / (1 + RATE) ** yr
        cum += disc
        take_row([yr, cf, disc, cum],
                 exact_cols=(0,))
    pct_rows = {}
    for p in (0.01, 0.05, 0.25, 0.5, 0.75, 0.95,
              0.99):
        pct_rows[p] = t_ch + sd_time * norm.ppf(p)
        take_row([p, pct_rows[p]])
    b_l = math.log(0.9) / math.log(2)
    t1 = t_ch * 30000 ** (-b_l)
    learn_rows = {}
    for n in (1000, 5000, 15000, 30000, 60000,
              150000):
        avg = t1 * (n ** (b_l + 1) - 1) \
            / ((b_l + 1) * n)
        learn_rows[n] = avg
        take_row([n, avg, t1 * n ** b_l],
                 exact_cols=(0,))
    cv_v = 0.35
    npv_sd = AANN * u_ch * cv_v * VOL
    p_neg_norm = norm.cdf(-npv_ch / npv_sd)
    take_row([cv_v, npv_ch, npv_sd, p_neg_norm])

    # (F) single toggles
    moves = {}
    for i in range(14):
        cand = list(x_ch)
        cand[i] = 1 - cand[i]
        e = eval_set(cand)
        if e[13] == 0:
            row = [i + 1, x_ch[i], 0, 0, 0, 0, 0,
                   npv_ch]
        else:
            row = [i + 1, x_ch[i], 1, e[0] - k_ch,
                   e[8] - t_ch, e[9] - eff_ch,
                   e[7] - npv_ch, e[7]]
        moves[i + 1] = row
        take_row(row, exact_cols=(0, 1, 2))

    # (G) robustness
    robust = {}
    scen = [dict(), dict(vol=18000),
            dict(wage=18.2), dict(kscale=1.5),
            dict(real=0.7), dict(serv=3.0),
            dict(cdef=37.5), dict(rate=0.18)]
    for cs in range(1, 9):
        e = eval_set(x_ch, **scen[cs - 1])
        d = design(**scen[cs - 1])
        row = [cs, e[7], d[20], d[20] - e[7]] \
            + d[:14]
        robust[cs] = row
        take_row(row, exact_cols=(0,)
                 + tuple(range(4, 18)))

    # (H) ten best
    feas_npv = np.where(FEAS, NPV_ALL, -np.inf)
    order = np.argsort(-feas_npv, kind="stable")
    best_npv = float(feas_npv[order[0]])
    second_gap = float(best_npv
                       - feas_npv[order[1]])
    top = []
    for rk in range(10):
        ix = int(order[rk])
        row = [rk + 1] + list(X[ix]) \
            + [KT[ix], feas_npv[ix],
               best_npv - feas_npv[ix]]
        top.append(row)
        take_row(row, exact_cols=tuple(range(15))
                 + (15,))

    # (I) identities
    feas_vals = NPV_ALL[FEAS]
    ident = [16384, int(np.sum(FEAS)),
             int(np.sum(feas_vals > 0)),
             int(np.sum(feas_vals
                        >= 0.99 * best_npv)),
             int(np.sum(feas_vals
                        >= 0.95 * best_npv)),
             second_gap, k_ch, npv_ch, t_ch,
             eff_ch, parts_ch, p_ch, ann_ch, pb_ch]
    take_row(ident, exact_cols=(0, 1, 2, 3, 4, 6,
                                10))
    t_all = T0 - DTT
    eff_all = 3 * NMIN / t_all
    take_row([best_npv, float(np.min(feas_vals)),
              float(np.max(eff_all[FEAS])),
              float(np.min(t_all[FEAS])),
              float(np.max(DTT[FEAS])),
              float(np.max(U_ALL[FEAS])),
              int(np.sum((KT <= 90000) & FEAS)),
              int(np.sum((eff_all >= 0.28)
                         & FEAS))],
             exact_cols=(6, 7))

    # (J) budget curve
    bud_rows = {}
    for bud in (0, 30000, 60000, 90000, 120000,
                150000, 200000):
        d = design(cmode=1, bound=bud)
        bud_rows[bud] = d
        take_row([bud] + d[:14]
                 + [d[14], d[20], d[16]],
                 exact_cols=(0,)
                 + tuple(range(1, 15)) + (15,))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- ordering assertions ----
    chosen_set = [i + 1 for i, v in enumerate(x_ch)
                  if v]
    assert_check(chosen_set == [1, 2, 3, 5, 7, 8,
                                9, 10, 11, 12, 13],
                 chosen_set)
    assert_check(des[2][21] > 0.85 * npv_ch
                 and des[2][15] < 0.55 * k_ch,
                 "budget keeps NPV on half tooling")
    assert_check(des[4][17] >= 0.28
                 and npv_ch - des[4][21] < 1000
                 and des[4][15] - k_ch == 42000,
                 "efficiency target price")
    assert_check(des[6][17] < 0.20
                 and des[6][21] < 0.75 * npv_ch,
                 "no-service price")
    assert_check(rivals[3][1:15] == rivals[6][1:15],
                 "greedy ratio = budget optimum")
    assert_check(rivals[4][20] < 0.10 * npv_ch
                 < rivals[5][20] < rivals[6][20],
                 "greedy rival ordering")
    assert_check(abs(moves[14][6]) < 1000
                 and abs(second_gap
                         + moves[14][6]) < 1e-6,
                 "sealed module razor margin")
    feas_moves = [r for r in moves.values()
                  if r[2] == 1]
    assert_check(all(r[6] < 0 for r in feas_moves),
                 "local optimality")
    assert_check(robust[6][3] > 100000
                 and robust[6][3] > 4 * robust[2][3]
                 and robust[2][3] > 20000
                 and robust[4][3] > 20000,
                 "service regret dwarfs others")
    assert_check(robust[3][3] < 1000
                 and robust[5][3] < 5000,
                 "labour/realisation regret small")
    assert_check([i + 1 for i, v in
                  enumerate(des[8][1:15]) if v]
                 == [1, 8, 10, 13],
                 "low-volume redesign")
    assert_check(ladders["V"][8000][:14]
                 == [0] * 9 + [1] + [0] * 4,
                 "tiny volume keeps only bearing")
    assert_check(bud_rows[0][14] == 0
                 and bud_rows[200000][20] == npv_ch,
                 "budget curve endpoints")
    assert_check(ident[3] <= 6 and second_gap > 0,
                 "near-optimal crowd is thin")
    assert_check(act_rows[14][9] < 0
                 and act_rows[10][9]
                 == max(act_rows[i][9]
                        for i in act_rows),
                 "standalone action ordering")

    # ---- simulation of labelled approximations ----
    rng = np.random.default_rng(965)

    # assembly time: lognormal per part,
    # scaled means, CV 0.22
    n_mc = 300000
    means = np.array([h + i for h, i
                      in zip(PART_H, PART_I)]) \
        * scale_t
    sig_l = math.sqrt(math.log(1 + 0.22 ** 2))
    mu_l = np.log(means) - sig_l ** 2 / 2
    times = rng.lognormal(mu_l, sig_l,
                          (n_mc, 24)).sum(axis=1)
    mc = {}
    mc["t_mean"] = float(np.mean(times))
    mc["t_sd"] = float(np.std(times))
    se_mean = mc["t_sd"] / math.sqrt(n_mc)
    assert_check(abs(mc["t_mean"] - t_ch)
                 <= 4 * se_mean,
                 ("MC time mean", mc["t_mean"], t_ch))
    assert_check(abs(mc["t_sd"] - sd_time)
                 <= 0.01 * sd_time,
                 ("MC time sd", mc["t_sd"], sd_time))
    mc["t_p05"] = float(np.percentile(times, 5))
    mc["t_p95"] = float(np.percentile(times, 95))
    assert_check(abs(mc["t_p05"] - pct_rows[0.05])
                 < 0.75
                 and abs(mc["t_p95"]
                         - pct_rows[0.95]) < 0.75,
                 ("MC time percentiles", mc["t_p05"],
                  pct_rows[0.05], mc["t_p95"],
                  pct_rows[0.95]))

    # defect rate: Bernoulli per unit
    n_def = 600000
    defects = rng.random(n_def) < p_ch
    mc["p_def"] = float(np.mean(defects))
    se_p = math.sqrt(p_ch * (1 - p_ch) / n_def)
    assert_check(abs(mc["p_def"] - p_ch) <= 4 * se_p,
                 ("MC defect rate", mc["p_def"], p_ch))

    # NPV under lognormal volume, CV 0.35
    sig_v = math.sqrt(math.log(1 + cv_v ** 2))
    mu_v = math.log(VOL) - sig_v ** 2 / 2
    vol_sim = rng.lognormal(mu_v, sig_v, 400000)
    npv_sim = -k_ch + AANN * u_ch * vol_sim
    mc["npv_mean"] = float(np.mean(npv_sim))
    mc["npv_sd"] = float(np.std(npv_sim))
    mc["p_neg"] = float(np.mean(npv_sim < 0))
    se_npv = mc["npv_sd"] / math.sqrt(len(npv_sim))
    assert_check(abs(mc["npv_mean"] - npv_ch)
                 <= 4 * se_npv,
                 ("MC NPV mean", mc["npv_mean"], npv_ch))
    assert_check(abs(mc["npv_sd"] - npv_sd)
                 <= 0.02 * npv_sd,
                 ("MC NPV sd", mc["npv_sd"], npv_sd))
    # exact lognormal P(NPV<0): volume below
    # break-even K/(A*u)
    v_be = k_ch / (AANN * u_ch)
    p_neg_exact = norm.cdf(
        (math.log(v_be) - mu_v) / sig_v)
    se_neg = math.sqrt(p_neg_exact
                       * (1 - p_neg_exact) / 400000)
    assert_check(abs(mc["p_neg"] - p_neg_exact)
                 <= 4 * se_neg,
                 ("MC P(NPV<0)", mc["p_neg"],
                  p_neg_exact))
    assert_check(p_neg_norm > p_neg_exact + 0.02,
                 ("normal approx overstates downside",
                  p_neg_norm, p_neg_exact))
    mc["v_be"] = v_be
    mc["p_neg_exact"] = p_neg_exact

    # learning curve: exact finite sum vs
    # integral approximation
    learn_exact = {}
    for n in (1000, 30000, 150000):
        exact_avg = t1 * float(np.mean(
            np.arange(1, n + 1) ** b_l))
        learn_exact[n] = exact_avg
        assert_check(abs(learn_rows[n] - exact_avg)
                     <= 0.01 * exact_avg,
                     ("learning integral approx", n,
                      learn_rows[n], exact_avg))

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} set={[i + 1 for i, v in enumerate(des[m][1:15]) if v]} "
        f"K={des[m][15]:.0f} T={des[m][16]:.1f} "
        f"eff={des[m][17]:.4f} parts={des[m][18]:.0f} "
        f"u={des[m][19]:.4f} NPV={des[m][21]:.0f} "
        f"pb={des[m][22]:.3f} p={des[m][23]:.4f}"
        for m in range(1, 9)))
    print("B ladders: " + "; ".join(
        f"{name}={val} set={[i + 1 for i, v in enumerate(ladders[name][val][:14]) if v]} "
        f"NPV={ladders[name][val][20]:.0f}"
        for name in ladders for val in ladders[name]))
    print("C rivals: " + "; ".join(
        f"kind{kind} set={[i + 1 for i, v in enumerate(rivals[kind][1:15]) if v]} "
        f"K={rivals[kind][15]:.0f} T={rivals[kind][16]:.1f} "
        f"eff={rivals[kind][17]:.4f} NPV={rivals[kind][20]:.0f}"
        for kind in range(1, 9)))
    print("D actions standalone NPV: " + " ".join(
        f"a{i}={act_rows[i][9]:.0f}" for i in act_rows))
    print(f"E IRR={irr:.4f} sdTime={sd_time:.3f} "
          f"defects/yr={VOL * p_ch:.0f} "
          f"pNegNormal={p_neg_norm:.4f} "
          f"pNegExact={p_neg_exact:.4f} "
          f"breakEvenVol={v_be:.0f}")
    print("F toggles dNPV: " + "; ".join(
        f"a{i}={'infeas' if moves[i][2] == 0 else '%.0f' % moves[i][6]}"
        for i in range(1, 15)))
    print("G robust: " + "; ".join(
        f"case{cs} chosenNPV={robust[cs][1]:.0f} "
        f"redesignNPV={robust[cs][2]:.0f} "
        f"regret={robust[cs][3]:.0f} "
        f"set={[i + 1 for i, v in enumerate(robust[cs][4:18]) if v]}"
        for cs in range(1, 9)))
    print("H top10 gaps: "
          f"{['%.0f' % r[17] for r in top]}; "
          f"ident feas={ident[1]} npvPos={ident[2]} "
          f"within1pct={ident[3]} "
          f"within5pct={ident[4]}")
    print("J budget curve: " + "; ".join(
        f"B={b} Kused={bud_rows[b][14]:.0f} "
        f"NPV={bud_rows[b][20]:.0f} "
        f"eff={bud_rows[b][16]:.4f}"
        for b in bud_rows))
    print(f"MC time mean={mc['t_mean']:.3f} "
          f"(formula {t_ch:.3f}) sd={mc['t_sd']:.3f} "
          f"(formula {sd_time:.3f}) "
          f"p05={mc['t_p05']:.2f} "
          f"(normal approx {pct_rows[0.05]:.2f}) "
          f"p95={mc['t_p95']:.2f} "
          f"(normal approx {pct_rows[0.95]:.2f}); "
          f"defect rate={mc['p_def']:.5f} "
          f"(formula {p_ch:.5f}); "
          f"NPV mean={mc['npv_mean']:.0f} "
          f"(formula {npv_ch:.0f}) "
          f"sd={mc['npv_sd']:.0f} "
          f"(formula {npv_sd:.0f}) "
          f"P(NPV<0)={mc['p_neg']:.4f} "
          f"(exact lognormal {p_neg_exact:.4f}, "
          f"normal approx {p_neg_norm:.4f}); "
          f"learning avg exact vs integral: "
          + "; ".join(
              f"N={n} {learn_exact[n]:.3f} vs "
              f"{learn_rows[n]:.3f}"
              for n in learn_exact))


if __name__ == "__main__":
    main()
