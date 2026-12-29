#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for lift969.m
(elevator traffic analysis and group
design, step 969).

The facilities thread already held
layout QAP/CRAFT, warehouse slotting
/ ASRS / picking and DFA redesign;
none asks the vertical-transportation
question -- how many cars, of what
capacity and speed, under what
control, meet the up-peak interval
and handling-capacity targets at
least whole-life cost.  This step
builds Barney's round-trip-time model
(S = N(1-(1-1/N)^P) probable stops,
H = N - sum (i/N)^P probable highest
reversal floor, RTT = 2H tv + (S+1) ts
+ 2P tp, INT = RTT/L,
HC = 300 P L / RTT) on a synthetic
20-floor, 1000-person office and
enumerates 1520 designs exactly
(cars x capacity x speed x door x
control x zoning).

The .m script precomputes a metric
matrix and answers every scenario by
vectorised coefficient arithmetic.
This witness does NOT trust that
code: it rebuilds each design from
first principles per scenario (zone
geometry, stops, reversal floor,
energy from car-kilometres, waiting
cost, one-car-out outage), re-runs
every design search, ladder, rival,
toggle, robustness redesign, top-ten
and budget point in enumeration
order, and then measures the labelled
approximations by seeded simulation:
probable stops and reversal floor by
destination sampling, round-trip time
by acceleration-profile travel with
lognormal transfer and door times
against the Barney decomposition, and
mean lobby waiting time by a
batch-service queue under a headway
dispatch rule against the script's
0.575*INT approximation -- at 10% and
12% of population demand, where the
chosen design's handling capacity
barely clears the 12% target.
Ordering assertions are read off the
recomputed numbers: the handling-
capacity constraint binding while the
interval is slack, the rule-of-thumb
and zoned rivals failing or costing
far more, the non-monotone price of
raising the capacity target, cheaper
but infeasible single toggles, and
hybrid-working regret dwarfing every
other robustness regret.

Integers, counts, ids and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g).
"""
import heapq
import math
import os

import numpy as np
from scipy.stats import norm

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

N, FH, JOUR, DAYS = 20, 3.6, 3.5, 250
CC = [10, 13, 16, 21, 26]
CAPCOST = [150000, 165000, 182000, 212000,
           248000]
SHAFT = [5.5, 6.5, 7.8, 9.8, 12.0]
MAINT = [9500, 10200, 11000, 12800, 15000]
SPD = [1.0, 1.6, 2.5, 3.5]
SPDCOST = [0, 18000, 42000, 78000]
SPDMAINT = [0, 800, 1800, 3400]
DOORCYCLE = [4.8, 5.0]
TP = [1.25, 0.95]
DOORCOST = [0, 7000]
SF = [1.0, 0.72]
FILL = [0.80, 0.90]
CTRLCOST = [0, 28000]
STANDBY = [650, 420]
CTRLMAINT = [0, 1200]
PAR0 = dict(popf=50.0, vot=22.0, rent=650.0,
            kscale=1.0, elec=0.22, disc=0.06,
            sf_dcs=0.72, tp_scale=1.0)
ANN = (1 - 1.06 ** -20) / 0.06

# enumeration order: L outermost,
# zoning innermost; zoned needs L >= 4
DESIGNS = []
for L in range(3, 10):
    for ci in range(1, 6):
        for si in range(1, 5):
            for di in range(1, 3):
                for ki in range(1, 3):
                    for zi in range(0, 3):
                        if zi == 0 or L >= 4:
                            DESIGNS.append(
                                (L, ci, si, di,
                                 ki, zi))


def zones_of(des):
    L, ci, si, di, ki, zi = des
    if zi == 0:
        return [(N, 0, L)]
    split = 10 if zi == 1 else 14
    ll = int(math.floor(L * split / N + 0.5))
    ll = max(1, min(L - 1, ll))
    return [(split, 0, ll),
            (N - split, split, L - ll)]


def evaluate(des, par=None):
    """Direct first-principles design
    evaluation under a scenario."""
    p = dict(PAR0)
    if par:
        p.update(par)
    L, ci, si, di, ki, zi = des
    cap = CC[ci - 1]
    P = FILL[ki - 1] * cap
    tv = FH / SPD[si - 1]
    door = DOORCYCLE[di - 1]
    tp = TP[di - 1] * p["tp_scale"]
    ts = door + SPD[si - 1] / 0.9
    sf = SF[ki - 1] if ki == 1 else p["sf_dcs"]
    zs = zones_of(des)
    sconv, sz, hz, rttz = [], [], [], []
    for nz, base, lz in zs:
        sc = nz * (1 - (1 - 1 / nz) ** P)
        h = nz - sum((i / nz) ** P
                     for i in range(1, nz))
        sconv.append(sc)
        sz.append(sf * sc)
        hz.append(h)
        rttz.append(2 * (base + h) * tv
                    + (sf * sc + 1) * ts
                    + 2 * P * tp)
    INT = max(rttz[z] / zs[z][2]
              for z in range(len(zs)))
    HC = sum(300 * P * zs[z][2] / rttz[z]
             for z in range(len(zs)))
    pop = N * p["popf"]
    hcpct = 100 * HC / pop
    # one car out: worst single outage
    int_n1, hc_n1 = 0.0, math.inf
    for z in range(len(zs)):
        int_a, hc_a = 0.0, 0.0
        for zz in range(len(zs)):
            lzz = zs[zz][2] - (1 if zz == z
                               else 0)
            if lzz > 0:
                int_a = max(int_a,
                            rttz[zz] / lzz)
                hc_a += 300 * P * lzz / rttz[zz]
            else:
                int_a = 999.0
        int_n1 = max(int_n1, int_a)
        hc_n1 = min(hc_n1, hc_a)
    capex = L * (CAPCOST[ci - 1]
                 + SPDCOST[si - 1]
                 + DOORCOST[di - 1]
                 + CTRLCOST[ki - 1]) \
        + (60000 if zi > 0 else 0)
    capex_s = p["kscale"] * capex
    core = L * (SHAFT[ci - 1] + 5)
    maint = L * (MAINT[ci - 1]
                 + SPDMAINT[si - 1]
                 + CTRLMAINT[ki - 1])
    journeys = pop * JOUR * DAYS
    h_travel = sum((zs[z][1] + hz[z])
                   * zs[z][0] / N
                   for z in range(len(zs)))
    trips = journeys / (P * 0.55)
    carkm = trips * 2 * h_travel * FH / 1000
    kwh_var = carkm * (0.55 + 0.012 * cap)
    kwh_standby = L * STANDBY[ki - 1] \
        * 8760 / 1000 * 0.55
    awt = 0.575 * INT
    rent_c = core * p["rent"]
    energy_c = (kwh_var + kwh_standby) \
        * p["elec"]
    wait_c = journeys * awt / 3600 * p["vot"]
    annual = rent_c + maint + energy_c \
        + wait_c
    ann = (1 - (1 + p["disc"]) ** -20) \
        / p["disc"]
    npv = capex_s + ann * annual
    return dict(des=des, P=P, sconv=sconv[0],
                S=sz[0], H=hz[0], tv=tv, ts=ts,
                tp=tp, door=door, sf=sf,
                RTT=rttz[0], INT=INT, HC=HC,
                hcpct=hcpct, capex=capex_s,
                core=core, maint=maint,
                kwh_var=kwh_var,
                kwh_standby=kwh_standby,
                awt=awt, annual=annual,
                npv=npv, int_n1=int_n1,
                hc_n1=hc_n1,
                hc_n1_pct=100 * hc_n1 / pop,
                rent_c=rent_c,
                energy_c=energy_c,
                wait_c=wait_c,
                journeys=journeys)


def design_row(e):
    return list(e["des"]) + [
        e["P"], e["S"], e["H"], e["RTT"],
        e["INT"], e["HC"], e["hcpct"],
        e["capex"], e["npv"], e["awt"],
        e["int_n1"], e["hc_n1_pct"]]


def search(par=None, obj=1, int_max=35.0,
           hc_min=12.0, capex_max=math.inf,
           npv_max=math.inf,
           int_n1_max=math.inf, hc_n1_min=0.0,
           zone_req=-1, ctrl_req=0):
    best, best_key = None, None
    for des in DESIGNS:
        e = evaluate(des, par)
        if e["INT"] > int_max \
                or e["hcpct"] < hc_min \
                or e["capex"] > capex_max \
                or e["npv"] > npv_max \
                or e["int_n1"] > int_n1_max \
                or e["hc_n1_pct"] < hc_n1_min:
            continue
        if zone_req == 0 and des[5] > 0:
            continue
        if zone_req == 1 and des[5] == 0:
            continue
        if ctrl_req and des[4] != ctrl_req:
            continue
        key = {1: -e["npv"], 2: -e["capex"],
               3: -e["INT"], 4: e["hcpct"]}[obj]
        if best is None or key > best_key:
            best, best_key = e, key
    return best


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "lift969.m")) as fh:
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

    base = {des: evaluate(des)
            for des in DESIGNS}
    feas = [des for des in DESIGNS
            if base[des]["INT"] <= 35
            and base[des]["hcpct"] >= 12]
    take_row([N, FH, 50, 1000, len(DESIGNS),
              len(feas), ANN, 20, 0.06, 12,
              35, 875000, 22, 650],
             exact_cols=(0, 2, 3, 4, 5, 7, 9,
                         10, 11, 12, 13))

    # (A) designs
    modes = {}
    mode_kw = {
        1: dict(),
        2: dict(obj=2),
        3: dict(obj=3, capex_max=1400000),
        4: dict(obj=4, hc_min=0,
                npv_max=3600000),
        5: dict(int_max=999, hc_min=0),
        6: dict(int_max=30, hc_min=14),
        7: dict(int_n1_max=38,
                hc_n1_min=10.5),
        8: dict(par=dict(popf=62.5)),
    }
    for mode in range(1, 9):
        e = search(**mode_kw[mode])
        modes[mode] = e
        take_row([mode] + design_row(e),
                 exact_cols=tuple(range(7)))
    ch = modes[1]
    des_ch = ch["des"]

    pairs = {}
    for popf, vot in ((42, 12), (58, 22),
                      (50, 50), (68, 12)):
        e = search(par=dict(popf=popf,
                            vot=vot))
        pairs[(popf, vot)] = e
        take_row([popf, vot] + list(e["des"])
                 + [e["capex"], e["npv"],
                    e["INT"], e["hcpct"]],
                 exact_cols=(0, 1)
                 + tuple(range(2, 8)))

    # (B) ladders
    ladders = {}
    for name, vals, kw in (
            ("popf", (35, 42, 50, 58, 68),
             lambda v: dict(par=dict(popf=v))),
            ("vot", (0, 12, 22, 50, 90),
             lambda v: dict(par=dict(vot=v))),
            ("kscale", (0.6, 0.8, 1, 1.4, 2),
             lambda v: dict(
                 par=dict(kscale=v))),
            ("hc", (11, 12, 13, 14, 15),
             lambda v: dict(hc_min=v)),
            ("int", (40, 35, 30, 25, 20),
             lambda v: dict(int_max=v))):
        ladders[name] = {}
        for val in vals:
            e = search(**kw(val))
            ladders[name][val] = e
            take_row([val] + list(e["des"])
                     + [e["capex"], e["npv"],
                        e["INT"], e["hcpct"]],
                     exact_cols=tuple(
                         range(1, 7)))

    # (C) rivals
    riv_des = {1: (5, 3, 3, 1, 1, 0),
               2: modes[2]["des"],
               5: modes[4]["des"],
               6: modes[3]["des"],
               7: modes[5]["des"],
               8: des_ch}
    riv_des[3] = search(ctrl_req=1)["des"]
    riv_des[4] = search(zone_req=1)["des"]
    rivals = {}
    for kind in range(1, 9):
        e = base[riv_des[kind]]
        rivals[kind] = e
        take_row([kind] + design_row(e),
                 exact_cols=tuple(range(7)))

    # (D) tables
    for ci in range(1, 6):
        take_row([ci, CC[ci - 1],
                  0.8 * CC[ci - 1],
                  0.9 * CC[ci - 1],
                  SHAFT[ci - 1],
                  CAPCOST[ci - 1],
                  MAINT[ci - 1]],
                 exact_cols=(0, 1, 5, 6))
    for si in range(1, 5):
        take_row([si, SPD[si - 1],
                  FH / SPD[si - 1],
                  DOORCYCLE[0]
                  + SPD[si - 1] / 0.9,
                  DOORCYCLE[1]
                  + SPD[si - 1] / 0.9,
                  SPDCOST[si - 1],
                  SPDMAINT[si - 1]],
                 exact_cols=(0, 5, 6))
    for di in range(1, 3):
        take_row([1, di, DOORCYCLE[di - 1],
                  TP[di - 1],
                  DOORCOST[di - 1]],
                 exact_cols=(0, 1, 4))
    for ki in range(1, 3):
        take_row([2, ki, SF[ki - 1],
                  FILL[ki - 1],
                  CTRLCOST[ki - 1]],
                 exact_cols=(0, 1, 4))
    for zi, split in ((0, 0), (1, 10),
                      (2, 14)):
        if zi == 0:
            row = [0, 0, 5, 0, 1000, 0]
        else:
            ll = max(1, min(4, int(math.floor(
                5 * split / N + 0.5))))
            row = [zi, split, ll, 5 - ll,
                   split * 50,
                   (N - split) * 50]
        take_row(row, exact_cols=tuple(
            range(6)))

    # (E) chosen summary
    take_row([ch["P"], ch["sconv"], ch["S"],
              ch["H"], ch["tv"], ch["ts"],
              ch["tp"], ch["RTT"], ch["INT"],
              ch["HC"], ch["hcpct"],
              ch["awt"], ch["capex"],
              ch["core"], ch["annual"],
              ch["npv"]],
             exact_cols=(12,))
    take_row([ch["rent_c"], ch["maint"],
              ch["energy_c"], ch["wait_c"],
              ch["annual"]],
             exact_cols=(0, 1))
    take_row([ch["capex"], ANN * ch["rent_c"],
              ANN * ch["maint"],
              ANN * ch["energy_c"],
              ANN * ch["wait_c"], ch["npv"]],
             exact_cols=(0,))
    P = ch["P"]
    p1 = 1 - (1 - 1 / N) ** P
    p2 = 1 - 2 * (1 - 1 / N) ** P \
        + (1 - 2 / N) ** P
    var_s = N * p1 * (1 - p1) \
        + N * (N - 1) * (p2 - p1 ** 2)
    eh2 = sum((2 * i - 1)
              * (1 - ((i - 1) / N) ** P)
              for i in range(1, N + 1))
    var_h = eh2 - ch["H"] ** 2
    sd_rtt = math.sqrt(
        (ch["sf"] * ch["ts"]) ** 2 * var_s
        + (2 * ch["tv"]) ** 2 * var_h
        + 2 * P * (0.35 * ch["tp"]) ** 2
        + (ch["S"] + 1)
        * (0.1 * ch["door"]) ** 2)
    take_row([var_s, var_h, sd_rtt])
    pct_rows = {}
    for pr in (0.01, 0.05, 0.25, 0.5, 0.75,
               0.95, 0.99):
        pct_rows[pr] = ch["RTT"] \
            + sd_rtt * norm.ppf(pr)
        take_row([pr, pct_rows[pr]])
    cum = 0.0
    for yr in range(21):
        cf = ch["capex"] if yr == 0 \
            else ch["annual"]
        disc = cf / 1.06 ** yr
        cum += disc
        take_row([yr, cf, disc, cum],
                 exact_cols=(0,))
    dem_pax = 0.12 * 1000
    take_row([12, dem_pax, ch["HC"],
              ch["HC"] - dem_pax,
              100 * (ch["HC"] - dem_pax)
              / dem_pax, dem_pax / ch["HC"]],
             exact_cols=(0, 1))
    take_row([ch["int_n1"], ch["hc_n1"],
              ch["hc_n1_pct"], ch["INT"],
              ch["hcpct"]])
    take_row([ch["kwh_var"],
              ch["kwh_standby"],
              ch["kwh_var"] + ch["kwh_standby"],
              ch["energy_c"], ch["journeys"],
              ch["journeys"] * ch["awt"]
              / 3600],
             exact_cols=(4,))

    # (F) single-dimension toggles
    L, ci, si, di, ki, zi = des_ch
    toggle_des = [
        (L - 1, ci, si, di, ki, zi),
        (L + 1, ci, si, di, ki, zi),
        (L + 2, ci, si, di, ki, zi),
        (L, ci + 1, si, di, ki, zi),
        (L, ci + 2, si, di, ki, zi),
        (L, ci, si - 1, di, ki, zi),
        (L, ci, si - 2, di, ki, zi),
        (L, ci, si, 3 - di, ki, zi),
        (L, ci, si, di, 3 - ki, zi),
        (L, ci, si, di, ki, 1),
        (L, ci, si, di, ki, 2),
        (L - 1, ci + 1, si, di, ki, zi),
    ]
    toggles = {}
    for tid, des in enumerate(toggle_des, 1):
        valid = (3 <= des[0] <= 9
                 and 1 <= des[1] <= 5
                 and 1 <= des[2] <= 4
                 and not (des[5] > 0
                          and des[0] < 4))
        if not valid:
            row = [tid, 0, 0, 0, 0, 0, 0,
                   ch["npv"]]
            toggles[tid] = None
        else:
            e = base[des]
            svc = 1 if (e["INT"] <= 35
                        and e["hcpct"] >= 12) \
                else 0
            row = [tid, 1, svc,
                   e["capex"] - ch["capex"],
                   e["npv"] - ch["npv"],
                   e["INT"] - ch["INT"],
                   e["hcpct"] - ch["hcpct"],
                   e["npv"]]
            toggles[tid] = (svc, e)
        take_row(row, exact_cols=(0, 1, 2))

    # (G) robustness
    robust = {}
    scen = [dict(), dict(popf=60),
            dict(popf=35), dict(vot=44),
            dict(kscale=1.4),
            dict(sf_dcs=0.85),
            dict(tp_scale=1.3),
            dict(rent=1300, elec=0.44)]
    for cs in range(1, 9):
        e_ch = evaluate(des_ch, scen[cs - 1])
        e_re = search(par=scen[cs - 1])
        row = [cs, e_ch["npv"], e_ch["INT"],
               e_ch["hcpct"], e_re["npv"],
               e_ch["npv"] - e_re["npv"]] \
            + list(e_re["des"]) \
            + [e_re["INT"], e_re["hcpct"]]
        robust[cs] = (e_ch, e_re)
        take_row(row, exact_cols=(0,)
                 + tuple(range(6, 12)))

    # (H) ten best feasible
    feas_sorted = sorted(
        feas, key=lambda d: base[d]["npv"])
    top = []
    for rk in range(10):
        e = base[feas_sorted[rk]]
        row = [rk + 1] + list(e["des"]) \
            + [e["capex"], e["npv"],
               e["npv"] - ch["npv"],
               e["INT"], e["hcpct"]]
        top.append(row)
        take_row(row, exact_cols=tuple(
            range(7)) + (7,))
    second_gap = top[1][8] - ch["npv"]

    # (I) identities
    feas_npv = [base[d]["npv"] for d in feas]
    ident = [len(DESIGNS), len(feas),
             sum(1 for v in feas_npv
                 if v <= 1.01 * ch["npv"]),
             sum(1 for v in feas_npv
                 if v <= 1.05 * ch["npv"]),
             second_gap, ch["capex"],
             ch["npv"], ch["INT"],
             ch["hcpct"]]
    take_row(ident, exact_cols=(0, 1, 2, 3,
                                5))
    take_row([min(feas_npv), max(feas_npv),
              min(base[d]["INT"] for d in feas),
              max(base[d]["hcpct"]
                  for d in feas),
              min(base[d]["capex"]
                  for d in feas),
              max(base[d]["hcpct"]
                  for d in DESIGNS),
              min(base[d]["INT"]
                  for d in DESIGNS)])

    # (J) budget curve
    bud_rows = {}
    for bud in (900000, 1050000, 1200000,
                1350000, 1500000, 1800000):
        e = search(obj=4, hc_min=0,
                   capex_max=bud)
        bud_rows[bud] = e
        take_row([bud] + list(e["des"])
                 + [e["capex"], e["npv"],
                    e["INT"], e["hcpct"]],
                 exact_cols=(0,)
                 + tuple(range(1, 7)))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- ordering assertions ----
    assert_check(des_ch == (5, 1, 4, 2, 2, 0),
                 des_ch)
    assert_check(12 <= ch["hcpct"] < 12.2
                 and ch["INT"] < 25
                 and dem_pax / ch["HC"] > 0.98,
                 "HC binding, interval slack")
    assert_check(rivals[1]["hcpct"] < 12
                 and rivals[1]["npv"]
                 > ch["npv"] + 150000,
                 "rule of thumb fails dearer")
    assert_check(rivals[3]["npv"]
                 > ch["npv"] + 150000
                 and rivals[4]["npv"]
                 > ch["npv"] + 900000,
                 "conventional and zoned price")
    assert_check(modes[2]["capex"]
                 < ch["capex"]
                 and modes[2]["npv"]
                 > ch["npv"],
                 "least capital is not least NPV")
    assert_check(modes[5]["npv"]
                 < ch["npv"] - 500000
                 and modes[5]["hcpct"] < 6,
                 "unconstrained service collapse")
    assert_check(250000 < modes[6]["npv"]
                 - ch["npv"] < 350000
                 and modes[6]["hcpct"] >= 14.5,
                 "strict target price")
    assert_check(modes[7]["des"][0] == 6
                 and modes[7]["hc_n1_pct"]
                 >= 10.5
                 and modes[7]["npv"] - ch["npv"]
                 < 100000,
                 "resilience premium")
    assert_check(ladders["hc"][12]["npv"]
                 - ladders["hc"][11]["npv"]
                 > 180000
                 and ladders["hc"][13]["npv"]
                 - ladders["hc"][12]["npv"]
                 < 60000
                 and ladders["hc"][14]["npv"]
                 - ladders["hc"][13]["npv"]
                 > 200000,
                 "non-monotone HC target price")
    assert_check(all(
        ladders["int"][v]["des"] == des_ch
        for v in (40, 35, 30, 25))
        and ladders["int"][20]["des"]
        != des_ch,
        "interval target slack until 20")
    assert_check(ladders["vot"][0]["des"]
                 == modes[2]["des"]
                 and ladders["vot"][90]["des"][0]
                 == 7,
                 "value-of-time ladder ends")
    feas_toggles = [t for t in toggles.values()
                    if t and t[0] == 1]
    assert_check(all(t[1]["npv"] > ch["npv"]
                     for t in feas_toggles),
                 "local optimality among feasible")
    assert_check(toggles[8][0] == 0
                 and toggles[8][1]["npv"]
                 < ch["npv"]
                 and toggles[9][0] == 0
                 and toggles[9][1]["npv"]
                 < ch["npv"],
                 "cheaper toggles are infeasible")
    assert_check(robust[3][0]["npv"]
                 - robust[3][1]["npv"] > 400000
                 and robust[3][0]["npv"]
                 - robust[3][1]["npv"]
                 == max(robust[cs][0]["npv"]
                        - robust[cs][1]["npv"]
                        for cs in range(1, 9)),
                 "hybrid regret dwarfs others")
    assert_check(robust[2][0]["hcpct"] < 12
                 and robust[2][1]["hcpct"] >= 12
                 and robust[6][0]["hcpct"] < 12
                 and robust[6][1]["hcpct"] >= 12,
                 "chosen breaks HC under growth "
                 "and DCS degradation")
    assert_check(0 < robust[5][0]["npv"]
                 - robust[5][1]["npv"] < 30000
                 and abs(robust[4][0]["npv"]
                         - robust[4][1]["npv"])
                 < 1,
                 "capital regret small, VoT nil")
    assert_check(ident[2] == 1
                 and 30000 < second_gap < 60000,
                 "near-optimal crowd is thin")
    assert_check(bud_rows[900000]["hcpct"] < 9
                 and bud_rows[1350000]["hcpct"]
                 >= 14.5
                 and all(bud_rows[b]["hcpct"]
                         <= bud_rows[b2]["hcpct"]
                         for b, b2 in zip(
                             (900000, 1050000,
                              1200000, 1350000,
                              1500000),
                             (1050000, 1200000,
                              1350000, 1500000,
                              1800000))),
                 "budget curve buys capacity")
    assert_check(ch["energy_c"]
                 < 0.05 * ch["annual"]
                 and ch["wait_c"] + ch["maint"]
                 > 0.7 * ch["annual"],
                 "energy small, wait+maint dominate")

    # ---- simulation of labelled approximations ----
    rng = np.random.default_rng(969)
    p_int = int(round(P))

    # probable stops / reversal floor
    m_mc = 200000
    dest = rng.integers(1, N + 1,
                        size=(m_mc, p_int))
    oh = np.zeros((m_mc, N), dtype=bool)
    np.put_along_axis(oh, dest - 1, True,
                      axis=1)
    s_sim = oh.sum(axis=1)
    h_sim = dest.max(axis=1)
    mc = {}
    mc["s_mean"] = float(s_sim.mean())
    mc["h_mean"] = float(h_sim.mean())
    se_s = float(s_sim.std()) / math.sqrt(m_mc)
    se_h = float(h_sim.std()) / math.sqrt(m_mc)
    assert_check(abs(mc["s_mean"]
                     - ch["sconv"]) <= 4 * se_s,
                 ("MC stops", mc["s_mean"],
                  ch["sconv"]))
    assert_check(abs(mc["h_mean"] - ch["H"])
                 <= 4 * se_h,
                 ("MC reversal floor",
                  mc["h_mean"], ch["H"]))
    mc["s_sd"] = float(s_sim.std())
    mc["h_sd"] = float(h_sim.std())
    assert_check(abs(mc["s_sd"]
                     - math.sqrt(var_s))
                 <= 0.05 * math.sqrt(var_s)
                 and abs(mc["h_sd"]
                         - math.sqrt(var_h))
                 <= 0.05 * math.sqrt(var_h),
                 ("MC sd S/H", mc["s_sd"],
                  math.sqrt(var_s), mc["h_sd"],
                  math.sqrt(var_h)))

    # round-trip time, conventional stops,
    # acceleration-profile travel
    v_rated = SPD[des_ch[2] - 1]
    acc = 0.9

    def seg_time(d):
        if d >= v_rated ** 2 / acc:
            return d / v_rated + v_rated / acc
        return 2 * math.sqrt(d / acc)

    sig_tp = math.sqrt(math.log(1 + 0.35 ** 2))
    sig_door = math.sqrt(math.log(1 + 0.1 ** 2))
    m_trip = 60000
    rtt_sim = np.empty(m_trip)
    for m in range(m_trip):
        stops = np.unique(dest[m])
        prev, travel = 0, 0.0
        for s in stops:
            travel += seg_time((s - prev) * FH)
            prev = s
        travel += seg_time(prev * FH)
        transfer = rng.lognormal(
            math.log(ch["tp"]) - sig_tp ** 2 / 2,
            sig_tp, 2 * p_int).sum()
        doors = rng.lognormal(
            math.log(ch["door"])
            - sig_door ** 2 / 2,
            sig_door, len(stops) + 1).sum()
        rtt_sim[m] = travel + transfer + doors
    rtt_barney_conv = ch["RTT"] \
        + (1 - ch["sf"]) * ch["sconv"] \
        * ch["ts"]
    mc["rtt_mean"] = float(rtt_sim.mean())
    mc["rtt_sd"] = float(rtt_sim.std())
    mc["rtt_p05"] = float(
        np.percentile(rtt_sim, 5))
    mc["rtt_p95"] = float(
        np.percentile(rtt_sim, 95))
    sd_conv = math.sqrt(
        ch["ts"] ** 2 * var_s
        + (2 * ch["tv"]) ** 2 * var_h
        + 2 * P * (0.35 * ch["tp"]) ** 2
        + (ch["sconv"] + 1)
        * (0.1 * ch["door"]) ** 2)
    assert_check(1.0 < rtt_barney_conv
                 - mc["rtt_mean"] < 6.0,
                 ("Barney RTT conservative",
                  rtt_barney_conv,
                  mc["rtt_mean"]))
    assert_check(abs(mc["rtt_sd"] - sd_conv)
                 <= 0.15 * sd_conv,
                 ("MC RTT sd", mc["rtt_sd"],
                  sd_conv))
    assert_check(abs((mc["rtt_p95"]
                      - mc["rtt_p05"])
                     - 2 * 1.644854 * sd_conv)
                 <= 0.2 * 2 * 1.644854 * sd_conv,
                 ("MC RTT percentile width",
                  mc["rtt_p95"] - mc["rtt_p05"],
                  2 * 1.644854 * sd_conv))

    # lobby queue: batch service, headway
    # dispatch (depart when full or when
    # the headway timer expires)
    def queue_wait(lam, cap, cars, rtt, sd,
                   seed, horizon=3600.0):
        r = np.random.default_rng(seed)
        arr = np.cumsum(r.exponential(
            1 / lam, int(lam * horizon * 1.4)))
        arr = arr[arr < horizon]
        headway = rtt / cars
        events, seq = [], 0
        for t in arr:
            heapq.heappush(events, (t, seq, 0))
            seq += 1
        queue, avail = [], cars
        last_dep, waits = -headway, []
        timer_at = None
        while events:
            t, _, kind = heapq.heappop(events)
            if kind == 0:
                queue.append(t)
            elif kind == 1:
                avail += 1
            else:
                timer_at = None
            while queue and avail > 0 and (
                    len(queue) >= cap
                    or t - last_dep
                    >= headway - 1e-9):
                load = queue[:cap]
                queue = queue[cap:]
                avail -= 1
                last_dep = t
                waits.extend(t - x for x in load)
                heapq.heappush(events, (
                    t + max(60.0, r.normal(
                        rtt, sd)), seq, 1))
                seq += 1
            if queue and avail > 0 \
                    and timer_at is None:
                timer_at = last_dep + headway
                heapq.heappush(
                    events, (timer_at, seq, 2))
                seq += 1
        return float(np.mean(waits))

    def sd_of(e):
        pp = e["P"]
        q1 = 1 - (1 - 1 / N) ** pp
        q2 = 1 - 2 * (1 - 1 / N) ** pp \
            + (1 - 2 / N) ** pp
        vs = N * q1 * (1 - q1) \
            + N * (N - 1) * (q2 - q1 ** 2)
        eh2_ = sum((2 * i - 1)
                   * (1 - ((i - 1) / N) ** pp)
                   for i in range(1, N + 1))
        vh = eh2_ - e["H"] ** 2
        return math.sqrt(
            (e["sf"] * e["ts"]) ** 2 * vs
            + (2 * e["tv"]) ** 2 * vh
            + 2 * pp * (0.35 * e["tp"]) ** 2
            + (e["S"] + 1)
            * (0.1 * e["door"]) ** 2)

    strict = modes[6]
    waits = {}
    for tag, pct, e in (
            ("chosen10", 10, ch),
            ("chosen12", 12, ch),
            ("strict12", 12, strict)):
        lam = pct / 100 * 1000 / 300
        waits[tag] = float(np.mean([
            queue_wait(lam, int(round(e["P"])),
                       e["des"][0], e["RTT"],
                       sd_of(e), seed)
            for seed in (969, 970, 971, 972)]))
    assert_check(waits["chosen12"]
                 > 2.5 * ch["awt"],
                 ("queue wait at design demand",
                  waits["chosen12"], ch["awt"]))
    assert_check(waits["chosen10"]
                 < 0.6 * waits["chosen12"]
                 and waits["chosen10"]
                 > ch["awt"],
                 ("wait nonlinearity",
                  waits["chosen10"],
                  waits["chosen12"], ch["awt"]))
    assert_check(waits["strict12"]
                 < 0.55 * waits["chosen12"],
                 ("strict design queue relief",
                  waits["strict12"],
                  waits["chosen12"]))

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} des={modes[m]['des']} "
        f"INT={modes[m]['INT']:.1f} "
        f"HC={modes[m]['hcpct']:.2f}% "
        f"capex={modes[m]['capex']:.0f} "
        f"NPV={modes[m]['npv']:.0f}"
        for m in range(1, 9)))
    print("B ladders: " + "; ".join(
        f"{name}={val} des={ladders[name][val]['des']} "
        f"NPV={ladders[name][val]['npv']:.0f}"
        for name in ladders
        for val in ladders[name]))
    print("C rivals: " + "; ".join(
        f"kind{kind} des={rivals[kind]['des']} "
        f"INT={rivals[kind]['INT']:.1f} "
        f"HC={rivals[kind]['hcpct']:.2f}% "
        f"NPV={rivals[kind]['npv']:.0f}"
        for kind in range(1, 9)))
    print(f"E chosen P={P:.1f} Sconv="
          f"{ch['sconv']:.3f} S={ch['S']:.3f} "
          f"H={ch['H']:.3f} RTT={ch['RTT']:.2f} "
          f"INT={ch['INT']:.2f} HC="
          f"{ch['HC']:.2f} ({ch['hcpct']:.3f}%) "
          f"awt={ch['awt']:.2f} sdRTT="
          f"{sd_rtt:.3f} annual="
          f"{ch['annual']:.0f} "
          f"(rent {ch['rent_c']:.0f} maint "
          f"{ch['maint']:.0f} energy "
          f"{ch['energy_c']:.0f} wait "
          f"{ch['wait_c']:.0f})")
    print("F toggles dNPV: " + "; ".join(
        f"t{tid}={'infeas' if toggles[tid][0] == 0 else 'feas'}"
        f" {toggles[tid][1]['npv'] - ch['npv']:.0f}"
        for tid in range(1, 13)))
    print("G robust: " + "; ".join(
        f"case{cs} chosenNPV="
        f"{robust[cs][0]['npv']:.0f} "
        f"chosenHC={robust[cs][0]['hcpct']:.2f}% "
        f"redesignNPV={robust[cs][1]['npv']:.0f} "
        f"regret={robust[cs][0]['npv'] - robust[cs][1]['npv']:.0f} "
        f"des={robust[cs][1]['des']}"
        for cs in range(1, 9)))
    print("H top10 gaps: "
          f"{['%.0f' % r[9] for r in top]}; "
          f"ident feas={ident[1]} "
          f"within1pct={ident[2]} "
          f"within5pct={ident[3]}")
    print("J budget curve: " + "; ".join(
        f"B={b} HC={bud_rows[b]['hcpct']:.2f}% "
        f"des={bud_rows[b]['des']}"
        for b in bud_rows))
    print(f"MC stops mean={mc['s_mean']:.3f} "
          f"(formula {ch['sconv']:.3f}) "
          f"sd={mc['s_sd']:.3f} "
          f"(formula {math.sqrt(var_s):.3f}); "
          f"reversal mean={mc['h_mean']:.3f} "
          f"(formula {ch['H']:.3f}) "
          f"sd={mc['h_sd']:.3f} "
          f"(formula {math.sqrt(var_h):.3f}); "
          f"RTT conv sim mean="
          f"{mc['rtt_mean']:.2f} sd="
          f"{mc['rtt_sd']:.2f} p05="
          f"{mc['rtt_p05']:.1f} p95="
          f"{mc['rtt_p95']:.1f} "
          f"(Barney conv {rtt_barney_conv:.2f}, "
          f"analytic sd {sd_conv:.2f}); "
          f"queue wait chosen@10%="
          f"{waits['chosen10']:.1f}s "
          f"chosen@12%={waits['chosen12']:.1f}s "
          f"strict@12%={waits['strict12']:.1f}s "
          f"(formula awt {ch['awt']:.1f}s)")


if __name__ == "__main__":
    main()
