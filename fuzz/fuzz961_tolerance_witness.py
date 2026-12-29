#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for tol961.m
(statistical tolerance stack-up and
allocation, step 961).

The quality/manufacturing thread
already held SPC, acceptance
sampling, gauge R&R and capability
material, and layout held QAP/CRAFT;
none stacks component tolerances
into an assembly, allocates grades
against machining and defect cost, or
prices the worst-case guarantee
against RSS tolerancing.  This step
builds that mechanism on a synthetic
7-component gearbox axial stack:
4 grades per component, centred
normal processes with sigma = t/3,
spec |Y| <= 0.21 mm, defect cost
3000, volume 40000/year, plus a
priced 100%-inspection alternative.

The .m script enumerates all 16384
grade combinations vectorised.  This
witness does NOT trust that code: it
rebuilds the grade tables from the
component data, enumerates the menu
with itertools (in the script's
tie-break order), recomputes every
printed number with scipy, re-runs
every design search, ladder, rival,
marginal move and robustness redesign
from first principles, and then
measures the labelled approximations
against seeded Monte Carlo simulation
of the actual stack: normal chosen
design, sigma inflation, mean shift,
common-cause correlation (Gaussian
factor model), uniform deviations
(where the script's yield is a normal
approximation), and the inspection
alternative's realised cost.
Ordering assertions are read off the
recomputed numbers: the price of the
worst-case guarantee and of 99.9%
service, inspection losing at the
stated price but winning when cheap,
the precision-fee threshold flipping
one grade, local optimality of every
single-step move, and correlation /
non-normality erosion.

Integers, counts, ids and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g).
"""
import itertools
import math
import os

import numpy as np
from scipy.stats import norm

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

NOM = [42, 18, 26.5, 6, 35, 2.5, 12]
SENS = [1, 1, 0.8, 1, 0.6, 1, 0.5]
T0 = [0.16, 0.10, 0.14, 0.08, 0.18, 0.06, 0.20]
BASE = [38, 24, 31, 9, 44, 5, 27]
PSCALE = [2.4, 0.6, 1.1, 0.25, 2.2, 0.2, 1.6]
FAC = [1, 0.65, 0.4, 0.22]
PREM = [0, 4, 10, 22]
T, CS, NVOL = 0.21, 3000.0, 40000.0
CI, DET, CR = 10.0, 0.98, 1000.0
EFF_INSP = DET * CR + (1 - DET) * CS
BASE_SUM = float(sum(BASE))
TOL = [[T0[i] * FAC[g] for g in range(4)]
       for i in range(7)]
COST = [[BASE[i] + PSCALE[i] * PREM[g]
         for g in range(4)] for i in range(7)]

# exact enumeration, script tie-break
# order (component 1 grade fastest)
ALL = sorted(
    itertools.product(range(1, 5), repeat=7),
    key=lambda gr: sum((gr[j] - 1) * 4 ** j
                       for j in range(7)))
GRADES = np.array(ALL)
COMP = np.full(len(ALL), BASE_SUM)
PREMV = np.zeros(len(ALL))
VARV = np.zeros(len(ALL))
SDSUMV = np.zeros(len(ALL))
WCV = np.zeros(len(ALL))
ANY3 = np.zeros(len(ALL))
for j in range(7):
    for g in range(1, 5):
        mask = GRADES[:, j] == g
        COMP = COMP + mask * (COST[j][g - 1]
                              - BASE[j])
        PREMV = PREMV + mask * PSCALE[j] * PREM[g - 1]
        sg = SENS[j] * TOL[j][g - 1] / 3
        VARV = VARV + mask * sg ** 2
        SDSUMV = SDSUMV + mask * sg
        WCV = WCV + mask * SENS[j] * TOL[j][g - 1]
        if g >= 3:
            ANY3 = np.maximum(ANY3, mask * 1.0)
SD_ALL = np.sqrt(VARV)
Y_ALL = norm.cdf(T / SD_ALL) - norm.cdf(-T / SD_ALL)
TOT_ALL = COMP + CS * (1 - Y_ALL)


def design(eff=CS, tv=T, vf=1.0, rho=0.0, mu=0.0,
           cmode=0, bound=0.0, prem_scale=1.0,
           ci_v=0.0, fee_unit=0.0):
    comp = BASE_SUM + prem_scale * PREMV
    var_s = vf * ((1 - rho) * VARV
                  + rho * SDSUMV ** 2)
    sd = np.sqrt(var_s)
    y = norm.cdf((tv - mu) / sd) \
        - norm.cdf((-tv - mu) / sd)
    total = comp + ci_v + eff * (1 - y) \
        + fee_unit * ANY3
    pen = total.copy()
    if cmode == 1:
        pen = np.where(y >= bound, pen, np.inf)
    elif cmode == 2:
        pen = np.where(WCV <= bound, pen, np.inf)
    elif cmode == 3:
        pen = np.where(comp <= bound, pen, np.inf)
    ix = int(np.argmin(pen))
    return (list(ALL[ix])
            + [comp[ix], sd[ix], y[ix],
               (1 - y[ix]) * 1e6, WCV[ix],
               3 * sd[ix], total[ix]])


def eval_row(grades, eff=CS, tv=T, ci_v=0.0):
    comp = var = wc = 0.0
    for i, g in enumerate(grades):
        comp += COST[i][g - 1]
        sg = SENS[i] * TOL[i][g - 1] / 3
        var += sg ** 2
        wc += SENS[i] * TOL[i][g - 1]
    sd = math.sqrt(var)
    y = norm.cdf(tv / sd) - norm.cdf(-tv / sd)
    return [comp, sd, y, (1 - y) * 1e6, wc, 3 * sd,
            comp + ci_v + eff * (1 - y)]


def eval_scen(grades, eff=CS, tv=T, vf=1.0, rho=0.0,
              mu=0.0, comp_add=0.0):
    comp = comp_add
    var = sdsum = 0.0
    for i, g in enumerate(grades):
        comp += COST[i][g - 1]
        sg = SENS[i] * TOL[i][g - 1] / 3
        var += sg ** 2
        sdsum += sg
    sd = math.sqrt(vf * ((1 - rho) * var
                         + rho * sdsum ** 2))
    y = norm.cdf((tv - mu) / sd) \
        - norm.cdf((-tv - mu) / sd)
    return [comp, sd, y, comp + eff * (1 - y)]


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "tol961.m")) as fh:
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

    take_row([7, 4, T, CS, NVOL, CI, DET, CR,
              BASE_SUM, 16384],
             exact_cols=(0, 1, 3, 4, 5, 7, 8, 9))

    # (A) designs
    des = {}
    for mode in range(1, 9):
        eff, tv, cmode, bound = CS, T, 0, 0.0
        ci_v, insp = 0.0, 0
        if mode == 2:
            cmode, bound = 1, 0.999
        if mode == 3:
            cmode, bound = 1, 0.9999
        if mode == 4:
            cmode, bound = 2, T
        if mode == 5:
            cmode, bound = 2, 1.5 * T
        if mode == 6:
            cmode, bound = 3, 195.0
        if mode == 7:
            eff, ci_v, insp = EFF_INSP, CI, 1
        if mode == 8:
            tv = 0.17
        d = design(eff=eff, tv=tv, cmode=cmode,
                   bound=bound, ci_v=ci_v)
        row = [mode] + d[:7] + d[7:] \
            + [d[13] * NVOL, insp]
        des[mode] = row
        take_row(row, exact_cols=(0, 1, 2, 3, 4, 5,
                                  6, 7, 16))
    grades_ch = [int(v) for v in des[1][1:8]]
    comp_ch, sd_ch = des[1][8], des[1][9]
    y_ch, wc_ch, tot_ch = des[1][10], des[1][12], des[1][14]
    prem_ch = comp_ch - BASE_SUM
    grades_wc = [int(v) for v in des[4][1:8]]
    grades_insp = [int(v) for v in des[7][1:8]]

    pairs = {}
    for cs_v, tv in ((800, 0.21), (6000, 0.21),
                     (1500, 0.17), (6000, 0.25)):
        d = design(eff=cs_v, tv=tv)
        pairs[(cs_v, tv)] = d
        take_row([cs_v, tv] + d[:7]
                 + [d[7], d[9], d[13]],
                 exact_cols=(0, 2, 3, 4, 5, 6, 7, 8))

    # (B) ladders
    cs_rows = {}
    for cs_v in (200, 400, 800, 1600, 3000, 6000):
        d = design(eff=cs_v)
        cs_rows[cs_v] = d
        take_row([cs_v] + d[:7]
                 + [d[7], d[9], d[10], d[13]],
                 exact_cols=(0, 1, 2, 3, 4, 5, 6, 7))
    t_rows = {}
    for tv in (0.15, 0.18, 0.21, 0.24, 0.27, 0.30):
        d = design(tv=tv)
        t_rows[tv] = d
        take_row([tv] + d[:7]
                 + [d[7], d[9], d[10], d[13]],
                 exact_cols=(1, 2, 3, 4, 5, 6, 7))
    scale_rows = {}
    for scale in (0.5, 0.75, 1.0, 1.5, 2.0):
        d = design(prem_scale=scale)
        scale_rows[scale] = d
        take_row([scale] + d[:7] + [d[7], d[9], d[13]],
                 exact_cols=(1, 2, 3, 4, 5, 6, 7))
    uni_rows = {}
    for g in range(1, 5):
        e = eval_row([g] * 7)
        uni_rows[g] = e
        take_row([g] + e, exact_cols=(0,))
    fee_rows = {}
    for fee in (0, 4000, 20000, 200000):
        d = design(fee_unit=fee / NVOL)
        fee_rows[fee] = d
        take_row([fee, fee / NVOL] + d[:7]
                 + [d[9], d[13]],
                 exact_cols=(0, 2, 3, 4, 5, 6, 7, 8))
    ci_rows = {}
    for ci_v in (0, 3, 6, 10, 20):
        d = design(eff=EFF_INSP, ci_v=ci_v)
        ci_rows[ci_v] = d
        take_row([ci_v] + d[:7] + [d[7], d[9], d[13]],
                 exact_cols=(0, 1, 2, 3, 4, 5, 6, 7))

    # (C) rivals
    def nearest(target):
        gr = []
        for i in range(7):
            gr.append(min(
                range(1, 5),
                key=lambda g: abs(math.log(
                    SENS[i] * TOL[i][g - 1] / target))))
        return gr

    riv_grades = [[1] * 7, [4] * 7, [2] * 7,
                  nearest(T / 7),
                  nearest(T / math.sqrt(7)),
                  grades_wc, grades_insp, grades_ch]
    rivals = {}
    for kind in range(1, 9):
        eff, ci_v, insp = CS, 0.0, 0
        if kind == 7:
            eff, ci_v, insp = EFF_INSP, CI, 1
        e = eval_row(riv_grades[kind - 1], eff=eff,
                     ci_v=ci_v)
        row = [kind] + riv_grades[kind - 1] \
            + e[:5] + [e[6], insp]
        rivals[kind] = row
        take_row(row, exact_cols=(0, 1, 2, 3, 4, 5,
                                  6, 7, 14))

    # (D) component tables
    for i in range(7):
        for g in range(1, 5):
            sg = SENS[i] * TOL[i][g - 1] / 3
            take_row([i + 1, g, TOL[i][g - 1],
                      COST[i][g - 1],
                      PSCALE[i] * PREM[g - 1], sg,
                      SENS[i] * TOL[i][g - 1],
                      sg ** 2],
                     exact_cols=(0, 1))
    var_ch = sd_ch ** 2
    comp_rows = {}
    for i in range(7):
        g = grades_ch[i]
        sg = SENS[i] * TOL[i][g - 1] / 3
        row = [i + 1, NOM[i], SENS[i], g,
               TOL[i][g - 1], COST[i][g - 1], sg,
               sg ** 2, 100 * sg ** 2 / var_ch,
               100 * SENS[i] * TOL[i][g - 1] / wc_ch]
        comp_rows[i + 1] = row
        take_row(row, exact_cols=(0, 3))

    # (E) distribution
    for p in (0.001, 0.01, 0.05, 0.25, 0.5, 0.75,
              0.95, 0.99, 0.999):
        take_row([p, sd_ch * norm.ppf(p)])
    for mult in (0.5, 0.75, 1.0, 1.25, 1.5, 2.0):
        spec = mult * T
        y = norm.cdf(spec / sd_ch) \
            - norm.cdf(-spec / sd_ch)
        take_row([mult, spec, y, (1 - y) * 1e6,
                  CS * (1 - y)])
    take_row([sd_ch, T / sd_ch, T / (3 * sd_ch),
              (1 - y_ch) * 1e6, NVOL * (1 - y_ch),
              NVOL * CS * (1 - y_ch), NVOL * comp_ch,
              NVOL * tot_ch, wc_ch, 3 * sd_ch,
              wc_ch / T])

    # (F) single-step moves
    moves = {}
    for i in range(7):
        for dirn in (-1, 1):
            g_new = grades_ch[i] + dirn
            if g_new < 1 or g_new > 4:
                row = [i + 1, dirn, g_new, 0, 0, 0,
                       0, 0, 0, tot_ch]
            else:
                gr = list(grades_ch)
                gr[i] = g_new
                e = eval_row(gr)
                row = [i + 1, dirn, g_new, 1,
                       e[0] - comp_ch, e[1] - sd_ch,
                       e[2] - y_ch,
                       CS * ((1 - e[2]) - (1 - y_ch)),
                       e[6] - tot_ch, e[6]]
            moves[(i + 1, dirn)] = row
            take_row(row, exact_cols=(0, 1, 2, 3))

    # (G) robustness
    robust = {}
    for cs in range(1, 8):
        eff, vf, rho, mu = CS, 1.0, 0.0, 0.0
        prem_scale, comp_add = 1.0, 0.0
        if cs == 2:
            vf = 1.5625
        if cs == 3:
            mu = 0.05
        if cs == 4:
            rho = 0.3
        if cs == 5:
            vf = 3.0
        if cs == 6:
            eff = 6000.0
        if cs == 7:
            prem_scale, comp_add = 1.5, 0.5 * prem_ch
        e = eval_scen(grades_ch, eff=eff, vf=vf,
                      rho=rho, mu=mu,
                      comp_add=comp_add)
        d = design(eff=eff, vf=vf, rho=rho, mu=mu,
                   prem_scale=prem_scale)
        row = [cs, e[2], (1 - e[2]) * 1e6, e[3],
               d[13], e[3] - d[13]] + d[:7]
        robust[cs] = row
        take_row(row, exact_cols=(0, 6, 7, 8, 9, 10,
                                  11, 12))

    # (H) ten cheapest
    order = np.argsort(TOT_ALL, kind="stable")
    best_tot = float(TOT_ALL[order[0]])
    second_gap = float(TOT_ALL[order[1]] - best_tot)
    top = []
    for r in range(10):
        ix = int(order[r])
        row = [r + 1] + list(ALL[ix]) \
            + [COMP[ix], SD_ALL[ix], Y_ALL[ix],
               (1 - Y_ALL[ix]) * 1e6, WCV[ix],
               TOT_ALL[ix], TOT_ALL[ix] - best_tot]
        top.append(row)
        take_row(row, exact_cols=(0, 1, 2, 3, 4, 5,
                                  6, 7))

    # (I) identities
    ident = [16384,
             int(np.sum(Y_ALL >= 0.999)),
             int(np.sum(Y_ALL >= 0.9999)),
             int(np.sum(WCV <= T)),
             int(np.sum(WCV <= 1.5 * T)),
             int(np.sum(TOT_ALL <= 1.01 * best_tot)),
             int(np.sum(TOT_ALL <= 1.001 * best_tot)),
             second_gap, BASE_SUM, comp_ch,
             CS * (1 - y_ch), tot_ch, tot_ch * NVOL,
             wc_ch, 3 * sd_ch, sd_ch, y_ch,
             (1 - y_ch) * 1e6]
    take_row(ident, exact_cols=(0, 1, 2, 3, 4, 5, 6, 8))
    take_row([float(np.min(COMP)),
              float(np.max(Y_ALL)),
              float(np.min(WCV)), float(np.max(WCV)),
              float(np.min(SD_ALL)),
              float(np.max(SD_ALL)),
              float(np.min(TOT_ALL)),
              float(np.max(TOT_ALL))])

    # (J) yield curve
    for a in range(9):
        spec = 0.10 + 0.02 * a
        y = norm.cdf(spec / sd_ch) \
            - norm.cdf(-spec / sd_ch)
        take_row([spec, y, (1 - y) * 1e6,
                  comp_ch + CS * (1 - y)])

    assert cursor == len(printed), (cursor, len(printed))

    # ---- ordering assertions ----
    assert_check(grades_ch == [2, 2, 2, 3, 1, 2, 1],
                 grades_ch)
    assert_check(tot_ch < rivals[3][13]
                 < rivals[5][13] < rivals[4][13],
                 "rival ordering")
    assert_check(rivals[6][13] > 1.4 * tot_ch,
                 "worst-case guarantee price")
    assert_check(des[2][10] >= 0.999
                 and des[2][14] > tot_ch,
                 "99.9% service costs extra")
    assert_check(des[6][8] <= 195
                 and des[6][14] > tot_ch,
                 "budget binds")
    assert_check(des[7][14] > tot_ch
                 and ci_rows[0][13] < tot_ch
                 < ci_rows[10][13],
                 "inspection threshold")
    assert_check(fee_rows[4000][:7] == grades_ch
                 and fee_rows[20000][:7] != grades_ch,
                 "precision-fee threshold")
    feas_moves = [r for r in moves.values() if r[3] == 1]
    assert_check(all(r[8] > 0 for r in feas_moves),
                 "local optimality")
    assert_check(min(r[8] for r in feas_moves) < 0.2,
                 "thinnest margin")
    assert_check(robust[4][5] > 50
                 and robust[5][5] > 50,
                 "correlation/uniform regret")
    assert_check(robust[2][5] > 10
                 and robust[7][5] < 2,
                 "sigma vs premium regret")
    assert_check(wc_ch > 2.4 * T
                 and abs(3 * sd_ch - T) < 0.01,
                 "WC vs RSS stack")
    assert_check(ident[5] >= 5 and second_gap > 0,
                 "near-optimal crowd")
    assert_check(cs_rows[200][:7] == [1] * 7
                 and cs_rows[6000][9] > y_ch,
                 "defect-cost ladder direction")

    # ---- Monte Carlo of the actual stack ----
    rng = np.random.default_rng(961)
    n_mc = 600000
    sig_ch = np.array([SENS[i] * TOL[i][grades_ch[i] - 1] / 3
                       for i in range(7)])
    dev = rng.normal(0.0, 1.0, (n_mc, 7)) * sig_ch
    y_stack = dev.sum(axis=1)

    def mc_yield(vals):
        return float(np.mean(np.abs(vals) <= T))

    def se_yield(p):
        return math.sqrt(p * (1 - p) / n_mc)

    mc = {}
    mc["normal"] = mc_yield(y_stack)
    assert_check(abs(mc["normal"] - y_ch)
                 <= 4 * se_yield(y_ch),
                 ("MC normal", mc["normal"], y_ch))
    assert_check(abs(float(np.std(y_stack)) - sd_ch)
                 <= 0.005 * sd_ch, "MC sd")
    mc["sigma125"] = mc_yield(1.25 * y_stack)
    assert_check(abs(mc["sigma125"] - robust[2][1])
                 <= 4 * se_yield(robust[2][1]),
                 "MC sigma inflation")
    mc["mushift"] = mc_yield(y_stack + 0.05)
    assert_check(abs(mc["mushift"] - robust[3][1])
                 <= 4 * se_yield(robust[3][1]),
                 "MC mean shift")
    z0 = rng.normal(0.0, 1.0, (n_mc, 1))
    dev_corr = sig_ch * (math.sqrt(0.3) * z0
                         + math.sqrt(0.7)
                         * rng.normal(0.0, 1.0,
                                      (n_mc, 7)))
    mc["corr03"] = mc_yield(dev_corr.sum(axis=1))
    assert_check(abs(mc["corr03"] - robust[4][1])
                 <= 4 * se_yield(robust[4][1]),
                 ("MC correlation", mc["corr03"],
                  robust[4][1]))
    half = np.array([SENS[i] * TOL[i][grades_ch[i] - 1]
                     for i in range(7)])
    dev_uni = rng.uniform(-1.0, 1.0, (n_mc, 7)) * half
    mc["uniform"] = mc_yield(dev_uni.sum(axis=1))
    assert_check(mc["uniform"] < y_ch - 0.04,
                 "uniform erosion is real")
    assert_check(abs(mc["uniform"] - robust[5][1]) < 0.03,
                 ("uniform normal-approx error",
                  mc["uniform"], robust[5][1]))
    # inspection realised cost
    sd_insp = des[7][9]
    y_insp = rng.normal(0.0, sd_insp, n_mc)
    defect = np.abs(y_insp) > T
    detected = rng.uniform(size=n_mc) < DET
    cost_insp = des[7][8] + CI + defect * np.where(
        detected, CR, CS)
    mc["insp_cost"] = float(np.mean(cost_insp))
    se_cost = float(np.std(cost_insp)) / math.sqrt(n_mc)
    assert_check(abs(mc["insp_cost"] - des[7][14])
                 <= 4 * se_cost,
                 ("MC inspection cost", mc["insp_cost"],
                  des[7][14]))
    # component out-of-tolerance rate ~0.27%
    tol_ch = np.array([TOL[i][grades_ch[i] - 1]
                       for i in range(7)])
    raw_dev = dev / np.array(SENS)
    mc["oot"] = float(np.mean(np.abs(raw_dev) > tol_ch))
    assert_check(abs(mc["oot"] - 0.0027) < 0.0004,
                 ("component OOT", mc["oot"]))

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} grades={[int(v) for v in des[m][1:8]]} "
        f"comp={des[m][8]:.2f} sd={des[m][9]:.4f} "
        f"yield={des[m][10]:.6f} ppm={des[m][11]:.0f} "
        f"WC={des[m][12]:.3f} total={des[m][14]:.3f}"
        for m in range(1, 9)))
    print("B cS ladder: " + "; ".join(
        f"cS={c} grades={cs_rows[c][:7]} "
        f"yield={cs_rows[c][9]:.6f} "
        f"total={cs_rows[c][13]:.2f}"
        for c in cs_rows))
    print("B T ladder: " + "; ".join(
        f"T={tv} grades={t_rows[tv][:7]} "
        f"yield={t_rows[tv][9]:.6f} "
        f"total={t_rows[tv][13]:.2f}"
        for tv in t_rows))
    print("B fee ladder: " + "; ".join(
        f"F={f} grades={fee_rows[f][:7]} "
        f"total={fee_rows[f][13]:.3f}"
        for f in fee_rows))
    print("B ci ladder: " + "; ".join(
        f"ci={c} grades={ci_rows[c][:7]} "
        f"yield={ci_rows[c][9]:.6f} "
        f"total={ci_rows[c][13]:.3f}"
        for c in ci_rows))
    print("C rivals: " + "; ".join(
        f"kind{kind} grades={[int(v) for v in rivals[kind][1:8]]} "
        f"comp={rivals[kind][8]:.2f} "
        f"yield={rivals[kind][10]:.6f} "
        f"WC={rivals[kind][12]:.3f} "
        f"total={rivals[kind][13]:.3f}"
        for kind in range(1, 9)))
    print("D var shares %: " + " ".join(
        f"c{i}={comp_rows[i][8]:.1f}"
        for i in range(1, 8))
        + "; WC shares %: " + " ".join(
        f"c{i}={comp_rows[i][9]:.1f}"
        for i in range(1, 8)))
    print("F moves dTotal: " + "; ".join(
        f"c{i}{'+' if d > 0 else '-'}={moves[(i, d)][8]:.3f}"
        for i in range(1, 8) for d in (-1, 1)
        if moves[(i, d)][3] == 1))
    print("G robust: " + "; ".join(
        f"case{cs} yieldAct={robust[cs][1]:.6f} "
        f"totalAct={robust[cs][3]:.3f} "
        f"redesign={robust[cs][4]:.3f} "
        f"grades={[int(v) for v in robust[cs][6:13]]} "
        f"regret={robust[cs][5]:.3f}"
        for cs in range(1, 8)))
    print(f"H top10 gaps: "
          f"{['%.3f' % r[14] for r in top]}; "
          f"ident feas999={ident[1]} "
          f"feas9999={ident[2]} feasWC={ident[3]} "
          f"feasWC15={ident[4]} within1pct={ident[5]} "
          f"within0.1pct={ident[6]}")
    print(f"MC normal yield={mc['normal']:.6f} "
          f"(formula {y_ch:.6f}); "
          f"sigma125={mc['sigma125']:.6f} "
          f"(formula {robust[2][1]:.6f}); "
          f"mushift={mc['mushift']:.6f} "
          f"(formula {robust[3][1]:.6f}); "
          f"corr03={mc['corr03']:.6f} "
          f"(formula {robust[4][1]:.6f}); "
          f"uniform={mc['uniform']:.6f} "
          f"(normal approx {robust[5][1]:.6f}); "
          f"insp cost={mc['insp_cost']:.3f} "
          f"(formula {des[7][14]:.3f}); "
          f"component OOT={mc['oot']:.5f}")


if __name__ == "__main__":
    main()
