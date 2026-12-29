#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for
lighting981.m (industrial lighting
system design, step 981).

The facilities thread already held
slotting, ASRS, picking,
cross-docking, hoist scheduling,
AGV and belt conveyor design,
NIOSH lifting, noise dose and
WBGT, but no lighting design.
This step builds the IES lumen
(zonal cavity) method model
(room cavity ratio, CU table
interpolation in RCR, maintained
illuminance N*Phi*CU*LLF/A with
LLF = LLD*LDD, IES spacing
criterion, EN 12464-1 500 lux and
UGR 22 limits, LPD cap, normal
shortfall loss function, HVAC
heat interaction, group relamp
NPV) on a synthetic 60x36 m
machining hall and enumerates
6480 designs exactly (luminaire
type x columns x rows x mounting
height x controls x maintenance
policy).

The .m script precomputes a metric
matrix and answers every scenario
by vectorised coefficient
arithmetic.  This witness does NOT
trust that code: it rebuilds each
design from first principles per
scenario (RCR, CU interpolation,
spacing ratio, UGR height law,
LLD/LDD, shortfall loss function,
energy with HVAC interaction,
cleaning, spot failures, relamp
NPV), re-runs every design
search, ladder, rival, toggle,
robustness redesign, top-ten and
budget point in enumeration
order, and then measures the
labelled approximations by seeded
monthly simulation of stochastic
failures, dirt accumulation
between cleanings, lumen
depreciation between relamps and
seasonal control factors: the
chosen design, the rule-of-thumb
rival, the lazy-maintenance
rival, the no-controls rival and
the chosen design in a dirtier
hall with lower realized CU.
Ordering assertions are read off
the recomputed numbers.

Integers, counts, ids and flags
are compared exactly, other
values to 1e-6 relative (the
script prints %.10g).
"""
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

LL, WW, WP = 60.0, 36.0, 0.85
AREA = LL * WW
WORKERS = 90
HOURS0 = 5000.0
ANN = (1 - 1.07 ** -15) / 0.07
NX = [6, 8, 9, 10, 11, 12, 14, 18]
NY = [4, 5, 6, 7, 9, 12]
MH = [5.5, 6.5, 7.5]
# lumens, watts, cost, life, SC,
# dep frac, relamp cost, UGR base,
# fail/yr, install, cleaning cost
TYP = [
    (22500, 150, 260, 60000, 1.2, 0.30,
     140, 21, 0.01, 120, 28),
    (15000, 100, 190, 60000, 1.2, 0.30,
     110, 21, 0.01, 100, 24),
    (10500, 70, 150, 50000, 1.5, 0.30,
     90, 18, 0.012, 60, 16),
    (20400, 120, 340, 80000, 1.0, 0.30,
     170, 23, 0.008, 130, 30),
    (36000, 455, 180, 15000, 1.0, 0.45,
     55, 22.5, 0.08, 110, 34),
]
CUT = [
    [0.92, 0.84, 0.74, 0.64, 0.55, 0.47],
    [0.90, 0.82, 0.72, 0.62, 0.53, 0.45],
    [0.90, 0.85, 0.78, 0.70, 0.61, 0.53],
    [0.88, 0.84, 0.78, 0.71, 0.64, 0.57],
    [0.85, 0.76, 0.66, 0.56, 0.47, 0.39],
]
CTL = [(1.0, 0, 0), (0.82, 35, 2000),
       (0.68, 65, 6000)]
POL = [(1, 0.6), (2, 0.8), (4, 1.0)]
PAR0 = dict(tscale=1.0, elec=0.18,
            hours=5000.0, kscale=1.0,
            dirt=1.0, cuscale=1.0,
            pen=1.0, life=1.0)

DESIGNS = [(ti, xi, yi, mi, ci, pi)
           for ti in range(1, 6)
           for xi in range(1, 9)
           for yi in range(1, 7)
           for mi in range(1, 4)
           for ci in range(1, 4)
           for pi in range(1, 4)]
IDX = {d: i for i, d in enumerate(DESIGNS)}


def cu_at(ti, rcr):
    seg = min(int(rcr // 2), 4)
    frac = (rcr - 2 * seg) / 2
    return (CUT[ti - 1][seg] * (1 - frac)
            + CUT[ti - 1][seg + 1] * frac)


def base_arrays():
    """Per-design constants, rebuilt
    design by design."""
    n = len(DESIGNS)
    a = {k: np.zeros(n) for k in
         ("N", "lm", "cu", "rcr", "sr",
          "ugr", "lld", "clean", "P",
          "lpd", "capex", "ctrl",
          "clean_cost", "spot",
          "rel_hours", "rel_cost",
          "phys")}
    for i, (ti, xi, yi, mi, ci, pi) \
            in enumerate(DESIGNS):
        t = TYP[ti - 1]
        nx, ny = NX[xi - 1], NY[yi - 1]
        N = nx * ny
        h = MH[mi - 1] - WP
        rcr = 5 * h * (LL + WW) / AREA
        sr = max(LL / nx, WW / ny) / h
        ugr = t[7] - 3 * math.log2(h / 4.65)
        a["N"][i] = N
        a["lm"][i] = t[0]
        a["cu"][i] = cu_at(ti, rcr)
        a["rcr"][i] = rcr
        a["sr"][i] = sr
        a["ugr"][i] = ugr
        a["lld"][i] = 1 - t[5] * POL[pi - 1][1]
        a["clean"][i] = POL[pi - 1][0]
        a["P"][i] = N * t[1] / 1000
        a["lpd"][i] = N * t[1] / AREA
        a["capex"][i] = (
            N * (t[2] + CTL[ci - 1][1]
                 + t[9])
            + CTL[ci - 1][2] + 8000)
        a["ctrl"][i] = CTL[ci - 1][0]
        a["clean_cost"][i] = (
            N * t[10] / POL[pi - 1][0])
        a["spot"][i] = N * t[8] * 95
        a["rel_hours"][i] = (
            t[3] * POL[pi - 1][1])
        a["rel_cost"][i] = N * t[6]
        a["phys"][i] = float(
            sr <= t[4] and ugr <= 22)
    return a


BASE = base_arrays()


def scenario(par):
    """All-design metrics under par,
    from the published formulas."""
    p = dict(PAR0)
    p.update(par)
    cu = BASE["cu"] * p["cuscale"]
    ldd = 1 - 0.28 * p["dirt"] * (
        1 - np.exp(-BASE["clean"] / 1.8))
    llf = BASE["lld"] * ldd
    E0 = BASE["N"] * BASE["lm"] * cu / AREA
    E = E0 * llf
    tgt = 500 * p["tscale"]
    sig = 0.07 * E
    z = (E - tgt) / sig
    phi = np.exp(-z ** 2 / 2) / math.sqrt(
        2 * math.pi)
    Phi = 0.5 * (1 + np.vectorize(
        math.erf)(z / math.sqrt(2)))
    deficit = sig * (phi - z * (1 - Phi))
    capex = p["kscale"] * BASE["capex"]
    hvac = 1 + 0.55 / 3.2 - 0.30 / 0.92 * 0.35
    energy = (BASE["P"] * p["hours"]
              * BASE["ctrl"] * p["elec"]
              * hvac)
    cleaning = BASE["clean_cost"]
    spot = BASE["spot"]
    maint = 0.015 * capex
    shortfall = (deficit * WORKERS
                 * p["hours"] * 0.0004
                 * p["pen"])
    annual = (energy + cleaning + spot
              + maint + shortfall)
    rel_years = (BASE["rel_hours"]
                 * p["life"] / p["hours"])
    rr = 1.07 ** (-rel_years)
    nrep = np.floor(14.999 / rel_years)
    rep = np.where(
        nrep > 0,
        BASE["rel_cost"] * rr
        * (1 - rr ** nrep) / (1 - rr), 0.0)
    npv = capex + ANN * annual + rep
    return dict(E=E, E0=E0, P=BASE["P"],
                lpd=BASE["lpd"],
                sr=BASE["sr"],
                ugr=BASE["ugr"], cu=cu,
                llf=llf, deficit=deficit,
                capex=capex, npv=npv,
                annual=annual,
                energy=energy,
                cleaning=cleaning,
                spot=spot, maint=maint,
                shortfall=shortfall,
                rep=rep,
                rel_years=rel_years,
                phys=BASE["phys"])


def evaluate(des, par=None):
    sc = scenario(par or {})
    i = IDX[des]
    return {k: float(v[i])
            for k, v in sc.items()}


def search(par=None, obj=1, elo=500.0,
           ehi=800.0, capex_max=1e18,
           npv_max=1e18, ti=0, ci=0,
           pi=0, mi=0, def_max=1e9,
           lpd_max=8.0):
    sc = scenario(par or {})
    viol = ((sc["phys"] == 0)
            | (sc["E"] < elo)
            | (sc["E"] > ehi)
            | (sc["capex"] > capex_max)
            | (sc["npv"] > npv_max)
            | (sc["deficit"] > def_max)
            | (sc["lpd"] > lpd_max))
    for pos, req in ((0, ti), (4, ci),
                     (5, pi), (3, mi)):
        if req:
            viol = viol | np.array(
                [d[pos] != req
                 for d in DESIGNS])
    if obj == 1:
        score = -sc["npv"]
    elif obj == 2:
        score = -sc["capex"]
    else:
        score = sc["E"]
    ix = int(np.argmax(
        score - 1e15 * viol))
    return DESIGNS[ix], {
        k: float(v[ix])
        for k, v in sc.items()}


def design_row(des, ev):
    return [float(x) for x in des] + [
        ev["E"], ev["P"], ev["capex"],
        ev["npv"], ev["deficit"],
        ev["lpd"]]


def simulate(des, dirt=1.0, cuscale=1.0,
             seed=981, months=180):
    """Monthly stochastic operation:
    failures repaired next month,
    dirt between cleanings, lumen
    depreciation between relamps,
    seasonal control factor."""
    rng = np.random.default_rng(seed)
    ti, xi, yi, mi, ci, pi = des
    t = TYP[ti - 1]
    N = NX[xi - 1] * NY[yi - 1]
    h = MH[mi - 1] - WP
    rcr = 5 * h * (LL + WW) / AREA
    E0 = (N * t[0] * cu_at(ti, rcr)
          * cuscale / AREA)
    clean_m = POL[pi - 1][0] * 12
    relamp_m = (t[3] * POL[pi - 1][1]
                / HOURS0 * 12)
    failed = 0
    Es = []
    energy_kwh = 0.0
    for m in range(months):
        age_clean = (m % clean_m) / 12
        age_rel = (m % relamp_m) / 12
        ldd = 1 - 0.28 * dirt * (
            1 - math.exp(-age_clean / 1.8))
        lld = 1 - t[5] * min(
            age_rel * HOURS0 / t[3], 1.0)
        Es.append(E0 * lld * ldd
                  * (N - failed) / N)
        season = 1 + 0.08 * math.sin(
            2 * math.pi * (m % 12) / 12)
        if ci == 3:
            factor = CTL[ci - 1][0] * season
        elif ci == 2:
            factor = CTL[ci - 1][0] * (
                1 + 0.03 * math.sin(
                    2 * math.pi
                    * (m % 12) / 12))
        else:
            factor = 1.0
        energy_kwh += (N * t[1] / 1000
                       * HOURS0 / 12
                       * factor)
        failed = int(rng.binomial(
            N, t[8] / 12))
    Es = np.array(Es)
    return dict(
        mean_E=float(Es.mean()),
        frac_below=float((Es < 500).mean()),
        min_E=float(Es.min()),
        mean_deficit=float(
            np.maximum(0, 500 - Es).mean()),
        energy_yr=energy_kwh / (months / 12))


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "lighting981.m")) as fh:
        source = fh.read()
    printed = [float(v) for v in
               run_source(source).output]
    cursor = 0
    checks = 0

    def check(expected, exact=False):
        nonlocal cursor, checks
        got = printed[cursor]
        cursor += 1
        checks += 1
        if exact:
            assert got == expected, (
                cursor, got, expected)
        else:
            assert abs(got - expected) <= \
                1e-6 * max(1.0,
                           abs(expected)), (
                    cursor, got, expected)

    def check_row(row, exact_pos=()):
        for j, v in enumerate(row):
            check(v, exact=j in exact_pos)

    def assert_check(cond, msg):
        nonlocal checks
        checks += 1
        assert cond, msg

    sc0 = scenario({})
    feas0 = ((sc0["phys"] == 1)
             & (sc0["lpd"] <= 8)
             & (sc0["E"] >= 500)
             & (sc0["E"] <= 800))
    check_row([5, 8, 6, 3, 3, 3,
               len(DESIGNS),
               int(feas0.sum()), LL, WW,
               AREA, HOURS0, ANN, 15,
               0.07, 500, 800, WORKERS],
              exact_pos=set(range(18))
              - {12, 14})

    # ---- (A) designs ----
    modes = {}
    for mode in range(1, 8):
        par, kw = {}, {}
        if mode == 2:
            kw["obj"] = 2
        if mode == 3:
            kw = dict(obj=3, elo=0,
                      ehi=1200,
                      capex_max=55000)
        if mode == 4:
            kw = dict(elo=575, def_max=2)
        if mode == 5:
            par = dict(pen=0.0)
        if mode == 6:
            par = dict(dirt=1.6)
        if mode == 7:
            par = dict(tscale=1.25)
            kw = dict(elo=625, ehi=1000)
        des, ev = search(par, **kw)
        modes[mode] = (des, ev)
        check_row([mode]
                  + design_row(des, ev),
                  exact_pos=set(range(7)))
    des_ch, ch = modes[1]
    pairs = [(0.85, 0.27), (1.15, 0.09),
             (1.3, 0.27), (0.7, 0.09)]
    for ts, el in pairs:
        des, ev = search(
            dict(tscale=ts, elec=el),
            elo=500 * ts, ehi=800 * ts)
        check_row([ts, el]
                  + [float(x) for x in des]
                  + [ev["E"], ev["capex"],
                     ev["npv"],
                     ev["deficit"]],
                  exact_pos=set(range(2, 8)))

    # ---- (B) ladders ----
    lad_defs = [
        ("tscale",
         [0.7, 0.85, 1, 1.15, 1.3]),
        ("elec", [0, 0.09, 0.18, 0.27,
                  0.36]),
        ("hours", [2000, 3500, 5000,
                   6500, 8000]),
        ("dirt", [0.5, 0.75, 1, 1.5, 2]),
        ("cuscale",
         [0.85, 0.92, 1, 1.05, 1.1]),
        ("pen", [0, 0.5, 1, 2, 3]),
    ]
    ladders = {}
    for name, vals in lad_defs:
        ladders[name] = {}
        for val in vals:
            par = {name: float(val)}
            ts = par.get("tscale", 1.0)
            des, ev = search(
                par, elo=500 * ts,
                ehi=800 * ts)
            ladders[name][val] = (des, ev)
            check_row(
                [val]
                + [float(x) for x in des]
                + [ev["E"], ev["capex"],
                   ev["npv"],
                   ev["deficit"]],
                exact_pos=set(range(1, 7)))

    # ---- (C) rivals ----
    rcr2 = 5 * (MH[1] - WP) * (LL + WW) \
        / AREA
    n_req = math.ceil(
        500 * AREA
        / (TYP[0][0] * cu_at(1, rcr2)
           * 0.72))
    rule_des = min(
        ((1, xi, yi, 2, 1, 2)
         for xi in range(1, 9)
         for yi in range(1, 7)
         if NX[xi - 1] * NY[yi - 1]
         >= n_req),
        key=lambda d: NX[d[1] - 1]
        * NY[d[2] - 1])
    rivals = {}
    for kind in range(1, 10):
        if kind == 1:
            des = rule_des
            ev = evaluate(des)
        elif kind == 9:
            des, ev = des_ch, ch
        else:
            kw = {}
            if kind == 2:
                kw["obj"] = 2
            if kind == 3:
                kw["ti"] = 2
            if kind == 4:
                kw["ti"] = 3
            if kind == 5:
                kw["ti"] = 4
            if kind == 6:
                kw = dict(ti=5, lpd_max=1e9)
            if kind == 7:
                kw["ci"] = 1
            if kind == 8:
                kw["pi"] = 3
            des, ev = search(**kw)
        rivals[kind] = (des, ev)
        check_row([kind]
                  + design_row(des, ev),
                  exact_pos=set(range(7)))

    # ---- (D) tables ----
    for ti in range(1, 6):
        t = TYP[ti - 1]
        check_row([ti, t[0], t[1],
                   t[0] / t[1], t[2],
                   t[3], t[4], t[7], t[8]],
                  exact_pos={0, 1, 2, 4, 5,
                             7})
    for ti in range(1, 6):
        check_row(CUT[ti - 1])
    for mi in range(1, 4):
        h = MH[mi - 1] - WP
        rcr = 5 * h * (LL + WW) / AREA
        check_row([mi, MH[mi - 1], h, rcr]
                  + [cu_at(ti, rcr)
                     for ti in range(1, 6)],
                  exact_pos={0})
    for ci in range(1, 4):
        check_row([ci, CTL[ci - 1][0],
                   CTL[ci - 1][1],
                   CTL[ci - 1][2]],
                  exact_pos={0, 2, 3})
    for pi in range(1, 4):
        clean, rf = POL[pi - 1]
        ldd = 1 - 0.28 * (
            1 - math.exp(-clean / 1.8))
        check_row([pi, clean, rf, ldd,
                   (1 - 0.30 * rf) * ldd],
                  exact_pos={0, 1})
    check_row([LL, WW, AREA, WP, WORKERS,
               HOURS0, 500, 800, n_req,
               ANN],
              exact_pos={0, 1, 2, 4, 5, 6,
                         7, 8})

    # ---- (E) chosen summary ----
    n_ch = NX[des_ch[1] - 1] \
        * NY[des_ch[2] - 1]
    check_row([ch["E"], ch["E0"], ch["P"],
               ch["lpd"], ch["sr"],
               ch["ugr"], ch["cu"],
               ch["llf"], ch["deficit"],
               ch["capex"], ch["npv"],
               ch["annual"], ch["energy"],
               ch["rel_years"], n_ch],
              exact_pos={14})
    t_ch = TYP[des_ch[0] - 1]
    check_row([n_ch * t_ch[2],
               n_ch * CTL[des_ch[4] - 1][1]
               + CTL[des_ch[4] - 1][2],
               n_ch * t_ch[9], 8000],
              exact_pos={0, 1, 2, 3})
    check_row([ch["energy"],
               ch["cleaning"], ch["spot"],
               ch["maint"],
               ch["shortfall"]])
    cum = 0.0
    for yr in range(16):
        cost = 0.0
        if yr == 0:
            cost = ch["capex"]
        if yr >= 1:
            cost = ch["annual"]
        if (yr >= 1 and yr < 15
                and abs(yr / ch["rel_years"]
                        - round(
                            yr
                            / ch["rel_years"]))
                < 1e-9):
            cost += n_ch * t_ch[6]
        dsc = cost * 1.07 ** (-yr)
        cum += dsc
        check_row([yr, cost, dsc, cum],
                  exact_pos={0})
    case_pars = [dict(elec=0.36),
                 dict(hours=6500.0),
                 dict(dirt=1.8),
                 dict(cuscale=0.88),
                 dict(kscale=1.4),
                 dict(pen=3.0),
                 dict(life=0.6),
                 dict(tscale=1.15)]
    sens = {}
    for cs, par in enumerate(case_pars, 1):
        ev = evaluate(des_ch, par)
        ts = par.get("tscale", 1.0)
        feas = float(
            ev["phys"] == 1
            and ev["lpd"] <= 8
            and 500 * ts <= ev["E"]
            <= 800 * ts)
        sens[cs] = (ev, feas)
        check_row([cs, ev["E"], ev["npv"],
                   ev["deficit"], feas],
                  exact_pos={0, 4})

    # ---- (F) toggles ----
    toggles = {}
    for tid in range(1, 13):
        d = list(des_ch)
        if tid <= 4:
            d[0] = tid + 1
        elif tid == 5:
            d[1] -= 1
        elif tid == 6:
            d[1] += 1
        elif tid == 7:
            d[2] -= 1
        elif tid == 8:
            d[2] += 1
        elif tid == 9:
            d[3] -= 1
        elif tid == 10:
            d[3] += 1
        elif tid == 11:
            d[4] -= 1
        else:
            d[5] += 1
        d = tuple(d)
        bounds = [(1, 5), (1, 8), (1, 6),
                  (1, 3), (1, 3), (1, 3)]
        valid = all(lo <= v <= hi for v,
                    (lo, hi)
                    in zip(d, bounds))
        if valid:
            ev = evaluate(d)
            feas = float(
                ev["phys"] == 1
                and ev["lpd"] <= 8
                and 500 <= ev["E"] <= 800)
            toggles[tid] = (feas, ev)
            check_row(
                [tid, feas]
                + [float(x) for x in d]
                + [ev["E"], ev["npv"],
                   ev["npv"] - ch["npv"],
                   ev["deficit"]],
                exact_pos=set(range(8)))
        else:
            toggles[tid] = None
            check_row([tid, -1]
                      + [float(x) for x in d]
                      + [0, 0, 0, 0],
                      exact_pos=set(range(12)))

    # ---- (G) robustness ----
    robust = {}
    for cs, par in enumerate(case_pars, 1):
        ev = evaluate(des_ch, par)
        ts = par.get("tscale", 1.0)
        feas = float(
            ev["phys"] == 1
            and ev["lpd"] <= 8
            and 500 * ts <= ev["E"]
            <= 800 * ts)
        des, rev = search(
            par, elo=500 * ts,
            ehi=800 * ts)
        robust[cs] = (ev, feas, des, rev)
        check_row(
            [cs, ev["E"], ev["npv"], feas]
            + [float(x) for x in des]
            + [rev["npv"],
               ev["npv"] - rev["npv"],
               ev["deficit"]],
            exact_pos={0, 3, 4, 5, 6, 7,
                       8, 9})

    # ---- (H) top ten ----
    work = np.where(feas0, sc0["npv"],
                    sc0["npv"] + 1e15)
    top = []
    second_gap = 0.0
    for rk in range(1, 11):
        ix = int(np.argmin(work))
        if rk == 2:
            second_gap = float(
                work[ix] - ch["npv"])
        des = DESIGNS[ix]
        ev = {k: float(v[ix])
              for k, v in sc0.items()}
        top.append((des, ev))
        check_row(
            [rk] + [float(x) for x in des]
            + [ev["capex"], ev["npv"],
               ev["npv"] - ch["npv"],
               ev["E"], ev["deficit"]],
            exact_pos=set(range(7)))
        work[ix] = 1e18

    # ---- (I) identities ----
    feas_npv = sc0["npv"][feas0]
    check_row([len(DESIGNS),
               int(feas0.sum()),
               int((feas_npv
                    <= 1.01 * ch["npv"]).sum()),
               int((feas_npv
                    <= 1.05 * ch["npv"]).sum()),
               second_gap, ch["capex"],
               ch["npv"], ch["E"],
               ch["deficit"]],
              exact_pos={0, 1, 2, 3})
    check_row([float(feas_npv.min()),
               float(feas_npv.max()),
               float(sc0["E"][feas0].min()),
               float(sc0["E"][feas0].max()),
               float(sc0["capex"][feas0]
                     .min()),
               float(sc0["E"].max()),
               float(sc0["lpd"][feas0]
                     .min())])

    # ---- (J) budget curve ----
    bud_rows = {}
    for bud in (30000, 40000, 50000,
                60000, 75000, 90000):
        des, ev = search(
            obj=3, elo=0, ehi=1200,
            capex_max=bud)
        bud_rows[bud] = (des, ev)
        check_row(
            [bud] + [float(x) for x in des]
            + [ev["capex"], ev["npv"],
               ev["E"], ev["deficit"]],
            exact_pos=set(range(7)))

    assert cursor == len(printed), (
        cursor, len(printed))

    # ---- simulation of the labelled
    # approximations ----
    sims = {
        "chosen": simulate(des_ch),
        "rule": simulate(rivals[1][0]),
        "lazy": simulate(rivals[8][0]),
        "noctrl": simulate(rivals[7][0]),
        "dirty": simulate(des_ch,
                          dirt=1.8,
                          cuscale=0.88,
                          seed=982),
        "mh": simulate(rivals[6][0],
                       seed=983),
    }

    # ---- ordering assertions ----
    assert_check(des_ch[0] == 1,
                 ("chosen is type 1 LED",
                  des_ch))
    assert_check(500 <= ch["E"] <= 575,
                 ("chosen E near target",
                  ch["E"]))
    assert_check(ch["lpd"] < 8
                 and ch["ugr"] <= 22
                 and ch["sr"] <= 1.2,
                 ("chosen physical margins",
                  ch["lpd"], ch["ugr"],
                  ch["sr"]))
    assert_check(rivals[1][1]["npv"]
                 > ch["npv"],
                 ("rule of thumb dearer",
                  rivals[1][1]["npv"],
                  ch["npv"]))
    assert_check(rivals[2][1]["capex"]
                 < ch["capex"]
                 and rivals[2][1]["npv"]
                 > ch["npv"],
                 ("least capital loses NPV",
                  rivals[2][1]["capex"],
                  rivals[2][1]["npv"]))
    assert_check(rivals[6][1]["lpd"] > 8,
                 ("metal halide breaks LPD",
                  rivals[6][1]["lpd"]))
    assert_check(all(
        rivals[k][1]["npv"] > ch["npv"]
        for k in (3, 4, 5, 7, 8)),
        "every rival dearer than chosen")
    assert_check(modes[4][1]["E"] >= 575
                 and modes[4][1]["npv"]
                 > ch["npv"],
                 ("strict design costs more",
                  modes[4][1]["E"],
                  modes[4][1]["npv"]))
    assert_check(modes[5][0] != des_ch
                 or modes[5][1]["npv"]
                 <= ch["npv"],
                 "zero shortfall price "
                 "redesign consistent")
    assert_check(ladders["elec"][0][0][4]
                 == 1,
                 ("free electricity kills "
                  "controls",
                  ladders["elec"][0][0]))
    assert_check(ladders["tscale"][0.7][1]
                 ["npv"] < ch["npv"]
                 < ladders["tscale"][1.3][1]
                 ["npv"],
                 "target ladder monotone")
    assert_check(ladders["dirt"][2][1]
                 ["npv"] > ch["npv"],
                 ("dirtier hall dearer",
                  ladders["dirt"][2][1]
                  ["npv"]))
    assert_check(all(
        t is None or t[0] == 0
        or t[1]["npv"] > ch["npv"]
        for t in toggles.values()),
        "every feasible toggle dearer")
    assert_check(all(
        robust[cs][0]["npv"]
        >= robust[cs][3]["npv"] - 1e-6
        for cs in robust),
        "regret nonnegative")
    assert_check(robust[3][1] == 0
                 or robust[3][0]["E"] >= 500,
                 ("dirty hall chosen state",
                  robust[3][0]["E"]))
    assert_check(robust[4][0]["E"] < 500,
                 ("low realized CU drops "
                  "chosen below target",
                  robust[4][0]["E"]))
    assert_check(top[0][0] == des_ch
                 and second_gap > 0,
                 ("top ten head is chosen",
                  top[0][0], second_gap))
    assert_check(
        bud_rows[30000][1]["E"]
        < bud_rows[90000][1]["E"],
        "budget curve rising")
    assert_check(sims["chosen"]["mean_E"]
                 > ch["E"],
                 ("simulated mean above "
                  "maintained minimum",
                  sims["chosen"]["mean_E"],
                  ch["E"]))
    assert_check(sims["chosen"]
                 ["frac_below"] < 0.25,
                 ("chosen rarely below "
                  "target in simulation",
                  sims["chosen"]
                  ["frac_below"]))
    assert_check(sims["lazy"]["mean_E"]
                 > sims["chosen"]["mean_E"]
                 and sims["lazy"]["min_E"]
                 < sims["chosen"]["min_E"],
                 ("lazy maintenance swings "
                  "wider: higher mean, "
                  "lower floor",
                  sims["lazy"]["mean_E"],
                  sims["lazy"]["min_E"],
                  sims["chosen"]["min_E"]))
    assert_check(sims["dirty"]
                 ["frac_below"] > 0.2
                 and sims["dirty"]
                 ["mean_deficit"]
                 > ch["deficit"],
                 ("dirty low-CU hall below "
                  "target a third of the "
                  "time, deficit above the "
                  "analytic value",
                  sims["dirty"]
                  ["frac_below"],
                  sims["dirty"]
                  ["mean_deficit"],
                  ch["deficit"]))
    assert_check(sims["noctrl"]
                 ["energy_yr"]
                 > sims["chosen"]
                 ["energy_yr"],
                 ("controls save simulated "
                  "energy",
                  sims["noctrl"]
                  ["energy_yr"],
                  sims["chosen"]
                  ["energy_yr"]))
    assert_check(sims["rule"]["mean_E"]
                 > 0
                 and sims["mh"]["mean_E"]
                 > 0,
                 "rival simulations ran")

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} des={modes[m][0]} "
        f"E={modes[m][1]['E']:.0f} "
        f"P={modes[m][1]['P']:.2f} "
        f"capex={modes[m][1]['capex']:.0f} "
        f"NPV={modes[m][1]['npv']:.0f} "
        f"def={modes[m][1]['deficit']:.2f}"
        for m in range(1, 8)))
    print("B ladders: " + "; ".join(
        f"{name}={val} "
        f"des={ladders[name][val][0]} "
        f"NPV={ladders[name][val][1]['npv']:.0f}"
        for name in ladders
        for val in ladders[name]))
    print("C rivals: " + "; ".join(
        f"kind{kind} des={rivals[kind][0]} "
        f"E={rivals[kind][1]['E']:.0f} "
        f"lpd={rivals[kind][1]['lpd']:.2f} "
        f"NPV={rivals[kind][1]['npv']:.0f}"
        for kind in range(1, 10)))
    print(f"E chosen E={ch['E']:.1f} "
          f"E0={ch['E0']:.1f} "
          f"P={ch['P']:.2f} "
          f"lpd={ch['lpd']:.3f} "
          f"sr={ch['sr']:.3f} "
          f"ugr={ch['ugr']:.2f} "
          f"cu={ch['cu']:.4f} "
          f"llf={ch['llf']:.4f} "
          f"def={ch['deficit']:.2f} "
          f"annual={ch['annual']:.0f} "
          f"(energy {ch['energy']:.0f} "
          f"clean {ch['cleaning']:.0f} "
          f"spot {ch['spot']:.0f} "
          f"maint {ch['maint']:.0f} "
          f"short {ch['shortfall']:.0f}) "
          f"capex={ch['capex']:.0f} "
          f"repNPV={ch['rep']:.0f} "
          f"relYears={ch['rel_years']:.2f} "
          f"N={n_ch}")
    print("F toggles dNPV: " + "; ".join(
        f"t{tid}=invalid"
        if toggles[tid] is None else
        f"t{tid}="
        f"{'infeas' if toggles[tid][0] == 0 else 'feas'}"
        f" {toggles[tid][1]['npv'] - ch['npv']:.0f}"
        for tid in range(1, 13)))
    print("G robust: " + "; ".join(
        f"case{cs} chosenE="
        f"{robust[cs][0]['E']:.0f} "
        f"feas={robust[cs][1]:.0f} "
        f"chosenNPV="
        f"{robust[cs][0]['npv']:.0f} "
        f"redesignNPV="
        f"{robust[cs][3]['npv']:.0f} "
        f"regret="
        f"{robust[cs][0]['npv'] - robust[cs][3]['npv']:.0f} "
        f"des={robust[cs][2]}"
        for cs in range(1, 9)))
    print("H top10 gaps: "
          f"{['%.0f' % (r[1]['npv'] - ch['npv']) for r in top]}; "
          f"ident feas={int(feas0.sum())}")
    print("J budget curve: " + "; ".join(
        f"B={b} E={bud_rows[b][1]['E']:.0f} "
        f"des={bud_rows[b][0]}"
        for b in bud_rows))
    print("SIM " + "; ".join(
        f"{tag} meanE={sims[tag]['mean_E']:.0f} "
        f"fracBelow={sims[tag]['frac_below']:.3f} "
        f"minE={sims[tag]['min_E']:.0f} "
        f"meanDef={sims[tag]['mean_deficit']:.1f} "
        f"kWhYr={sims[tag]['energy_yr']:.0f}"
        for tag in sims)
        + f" (analytic E {ch['E']:.0f} "
          f"deficit {ch['deficit']:.2f})")


if __name__ == "__main__":
    main()
