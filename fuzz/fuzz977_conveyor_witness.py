#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for
conveyor977.m (belt conveyor system
design, step 977).

The materials-handling thread
already held slotting, ASRS,
picking, cross-docking, hoist
scheduling and AGV design; a
conveyor appeared only in passing.
This step builds the CEMA / DIN
22101 belt conveyor design model
(three-roll troughing cross-section
geometry, capacity 3600*A*v*rho,
DIN main/slope/secondary resistance,
Euler capstan maximum tension
against belt-class breaking
strength over its safety factor,
2% sag check, idler load rating,
standard motor sizes, normal
feed-rate loss function for
expected spillage with a labelled
0.05 buffer fraction) on a
synthetic 850 t/h limestone
conveyor, 260 m long, 14 m lift,
and enumerates 1728 designs exactly
(width x speed x idler spacing x
drive arrangement x belt class).

The .m script precomputes a metric
matrix and answers every scenario
by vectorised coefficient
arithmetic.  This witness does NOT
trust that code: it rebuilds each
design from first principles per
scenario (cross-section geometry,
resistance components, capstan
tension, sag, idler load, motor
step, spillage loss function, belt
life and replacement NPV), re-runs
every design search, ladder, rival,
toggle, robustness redesign,
top-ten and budget point in
enumeration order, and then
measures the labelled approximations
by seeded simulation of stochastic
lognormal AR(1) feed into a finite
surge bin discharging onto the
belt: base demand with a 20 t bin,
a 5 t bin, 20% more demand, and
the narrow-fast rival.  The analytic
spillage model prices a buffer
fraction; the simulation is where
the actual bin size is priced.
Ordering assertions are read off
the recomputed numbers.

Integers, counts, ids and flags are
compared exactly, other values to
1e-6 relative (the script prints
%.10g).
"""
import math
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))
from mr import run_source  # noqa: E402

BW = [0.65, 0.8, 1.0, 1.2, 1.4, 1.6]
VS = [1.6, 2.0, 2.5, 3.15, 4.0, 5.0]
SPC = [0.9, 1.2, 1.5, 1.8]
VMAX = [2.5, 3.15, 4.0, 4.0, 5.0, 5.0]
Q0, RHO, L, H = 850.0, 1.6, 260.0, 14.0
DEL = math.atan2(H, L)
G, HOURS = 9.81, 4800.0
ANN = (1 - 1.07 ** -15) / 0.07
# class: breaking, safety, mass,
# cost, base life
CLS = [(400, 6.7, 14, 300, 8),
       (630, 6.7, 18, 440, 9),
       (1000, 5.0, 26, 780, 12),
       (1600, 5.0, 34, 1120, 14)]
# drive: mu*alpha, eta, fixed, per kW
DRV = [(0.28 * math.radians(190), 0.92,
        38000, 160),
       (0.28 * math.radians(380), 0.90,
        68000, 190),
       (0.28 * math.radians(340), 0.91,
        62000, 185)]
MOTOR = [30, 37, 45, 55, 75, 90, 110,
         132, 160, 200, 250, 315, 400]
PAR0 = dict(dscale=1.0, spillcost=20.0,
            kscale=1.0, elec=0.14,
            f=0.022, cv=0.16,
            life_scale=1.0)

DESIGNS = [(bi, vi, si, di, ci)
           for bi in range(1, 7)
           for vi in range(1, 7)
           for si in range(1, 5)
           for di in range(1, 4)
           for ci in range(1, 5)]


def area(b):
    bw = 0.9 * b - 0.05
    lr = bw / 3
    top = lr * (1 + 2 * math.cos(
        math.radians(35)))
    dep = lr * math.sin(math.radians(35))
    return ((lr + top) / 2 * dep
            + top * top
            * math.tan(math.radians(20)) / 4) \
        * (1 - 0.9 * math.tan(DEL))


AREA = [area(b) for b in BW]


def evaluate(des, par=None):
    """Direct first-principles design
    evaluation under a scenario."""
    p = dict(PAR0)
    if par:
        p.update(par)
    bi, vi, si, di, ci = des
    b, v, a = BW[bi - 1], VS[vi - 1], \
        SPC[si - 1]
    q = Q0 * p["dscale"]
    cap = 3600 * AREA[bi - 1] * v * RHO
    fill = q / cap
    mL = q / (3.6 * v)
    mB = CLS[ci - 1][2] * b
    mR = (9 + 14 * b) / a + (7 + 10 * b) / 3
    FH = p["f"] * L * G * (
        mR + (2 * mB + mL) * math.cos(DEL))
    FS = mL * G * H
    FN = 1200 * b + q / 3.6 * v
    Te = FH + FS + FN
    P = Te * v / 1000
    mua, eta, drv_fixed, drv_per = \
        DRV[di - 1]
    motor = next((m for m in MOTOR
                  if m >= P / eta * 1.15), 999)
    e1 = math.exp(mua)
    sag_min0 = (mB + mL) * a * G / (8 * 0.02)
    T2 = max(Te / (e1 - 1), sag_min0)
    T1 = Te + T2
    allow = CLS[ci - 1][0] / CLS[ci - 1][1] \
        * b * 1000
    util = T1 / allow
    sag_min = (mB + mL) * a * G / (8 * 0.02)
    idl_load = (mB + mL) * a * G \
        / (1800 + 1400 * b)
    phys = (util <= 1 and T2 >= sag_min
            and idl_load <= 1
            and v <= VMAX[bi - 1]
            and motor <= 400)
    sig = p["cv"] * q
    z = (cap - q) / sig
    phi = math.exp(-z * z / 2) \
        / math.sqrt(2 * math.pi)
    Phi = 0.5 * (1 + math.erf(z / math.sqrt(2)))
    excess = sig * (phi - z * (1 - Phi))
    spill_t = 0.05 * excess * HOURS
    belt_c = CLS[ci - 1][3] * b * 2 * L * 1.02
    ncarry = math.ceil(L / a)
    nret = math.ceil(L / 3)
    idler_c = ncarry * (110 + 200 * b) \
        + nret * (85 + 150 * b)
    struct_c = (380 + 520 * b) * L
    drive_c = drv_fixed + drv_per * motor
    capex = p["kscale"] * (belt_c + idler_c
                           + struct_c + drive_c
                           + 60000)
    energy = P / eta * HOURS * p["elec"]
    maint = 0.02 * capex
    downtime = (ncarry + nret) * 0.012 \
        * 2.5 * 900
    spill_cost = spill_t * p["spillcost"]
    wear = Q0 * HOURS / 1e6 * 5200 \
        * (v / 2.5) ** 1.8 * (1 / b) ** 0.8 \
        * (a / 1.2) ** 1.2 * p["dscale"]
    annual = energy + maint + downtime \
        + spill_cost + 30000 + wear
    life = CLS[ci - 1][4] * (2.5 / v) ** 0.5 \
        * math.exp(-2.4 * max(0.0, util - 0.55)) \
        * p["life_scale"]
    life = max(2.0, min(15.0, life))
    rr = 1.07 ** -life
    nrep = math.floor(14.999 / life)
    rep = belt_c * rr * (1 - rr ** nrep) \
        / (1 - rr) if nrep > 0 else 0.0
    npv = capex + ANN * annual + rep
    return dict(des=des, cap=cap, fill=fill,
                P=P, motor=motor, util=util,
                spill_t=spill_t, capex=capex,
                annual=annual, npv=npv,
                energy=energy, maint=maint,
                downtime=downtime,
                spill_cost=spill_cost,
                wear=wear, rep=rep, life=life,
                phys=phys, Te=Te, T1=T1, T2=T2,
                sag_min=sag_min,
                idl_load=idl_load, FH=FH,
                FS=FS, FN=FN, mL=mL, mB=mB,
                mR=mR, belt_c=belt_c,
                idler_c=idler_c,
                struct_c=struct_c,
                drive_c=drive_c, eta=eta,
                excess=excess, z=z)


def design_row(e):
    return list(e["des"]) + [
        e["cap"], e["fill"], e["P"],
        e["motor"], e["util"], e["capex"],
        e["npv"], e["spill_t"]]


def search(par=None, obj=1, fill_max=0.92,
           spill_max=9000.0,
           capex_max=math.inf,
           npv_max=math.inf, di_req=0,
           ci_min=0, bi_max=0, vi_min=0):
    best, best_key = None, None
    for des in DESIGNS:
        e = evaluate(des, par)
        if not e["phys"] \
                or e["fill"] > fill_max \
                or e["spill_t"] > spill_max \
                or e["capex"] > capex_max \
                or e["npv"] > npv_max:
            continue
        if di_req and des[3] != di_req:
            continue
        if ci_min and des[4] < ci_min:
            continue
        if bi_max and des[0] > bi_max:
            continue
        if vi_min and des[1] < vi_min:
            continue
        key = {1: -e["npv"], 2: -e["capex"],
               3: -e["spill_t"],
               4: e["cap"]}[obj]
        if best is None or key > best_key:
            best, best_key = e, key
    return best


# ---- stochastic feed / surge-bin
# simulation (witness only) ----
def simulate(cap, mean=Q0, cv=0.16,
             bin_cap=20.0, seed=977,
             hours=200.0, dt=5.0):
    """Lognormal AR(1) feed (correlation
    time 180 s) into a finite surge bin;
    the belt discharges at most cap.
    Overflow is spillage.  Returns
    annualised spillage, mean belt load,
    99th-percentile load and the
    fraction of time at full capacity."""
    rng = np.random.default_rng(seed)
    sig = math.sqrt(math.log(1 + cv * cv))
    mu = math.log(mean) - sig * sig / 2
    rho = math.exp(-dt / 180)
    x = mu
    bin_t = bin_cap / 2
    spill = 0.0
    loads = []
    steps = int(hours * 3600 / dt)
    warm = int(5 * 3600 / dt)
    for i in range(steps):
        x = mu + rho * (x - mu) \
            + sig * math.sqrt(1 - rho * rho) \
            * rng.standard_normal()
        bin_t += math.exp(x) * dt / 3600
        dis = min(cap * dt / 3600, bin_t)
        bin_t -= dis
        if bin_t > bin_cap:
            if i >= warm:
                spill += bin_t - bin_cap
            bin_t = bin_cap
        if i >= warm:
            loads.append(dis * 3600 / dt)
    loads = np.array(loads)
    return dict(
        spill_yr=spill / (hours - 5) * HOURS,
        mean_load=float(loads.mean()),
        p99=float(np.quantile(loads, 0.99)),
        frac_full=float(
            (loads > 0.999 * cap).mean()))


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "conveyor977.m")) as fh:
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
            if base[des]["phys"]
            and base[des]["fill"] <= 0.92
            and base[des]["spill_t"] <= 9000]
    take_row([6, 6, 4, 3, 4, len(DESIGNS),
              len(feas), Q0, L, H, RHO,
              HOURS, ANN, 15, 0.07, 0.92,
              9000, DEL],
             exact_cols=(0, 1, 2, 3, 4, 5, 6,
                         7, 8, 9, 11, 13,
                         16))

    # (A) designs
    modes = {}
    mode_kw = {
        1: dict(),
        2: dict(obj=2),
        3: dict(obj=3, capex_max=700000),
        4: dict(obj=4, fill_max=9,
                spill_max=1e12,
                npv_max=2200000),
        5: dict(par=dict(spillcost=0.0)),
        6: dict(fill_max=0.65, spill_max=20),
        7: dict(par=dict(f=0.032)),
        8: dict(par=dict(dscale=1.25)),
    }
    for mode in range(1, 9):
        e = search(**mode_kw[mode])
        modes[mode] = e
        take_row([mode] + design_row(e),
                 exact_cols=tuple(range(6))
                 + (9,))
    ch = modes[1]
    des_ch = ch["des"]

    pairs = {}
    for dscale, sc in ((0.85, 40), (1.15, 10),
                       (1.3, 40), (0.7, 10)):
        e = search(par=dict(dscale=dscale,
                            spillcost=sc))
        pairs[(dscale, sc)] = e
        take_row([dscale, sc] + list(e["des"])
                 + [e["capex"], e["npv"],
                    e["fill"], e["spill_t"]],
                 exact_cols=(1,)
                 + tuple(range(2, 7)))

    # (B) ladders
    ladders = {}
    for name, vals, kw in (
            ("dscale", (0.7, 0.85, 1, 1.15, 1.3),
             lambda v: dict(
                 par=dict(dscale=v))),
            ("spillcost", (0, 10, 20, 60, 150),
             lambda v: dict(
                 par=dict(spillcost=v))),
            ("kscale", (0.6, 0.8, 1, 1.4, 2),
             lambda v: dict(
                 par=dict(kscale=v))),
            ("fill", (0.60, 0.70, 0.80, 0.92,
                      1.0),
             lambda v: dict(fill_max=v)),
            ("f", (0.014, 0.018, 0.022, 0.028,
                   0.034),
             lambda v: dict(par=dict(f=v)))):
        ladders[name] = {}
        for val in vals:
            e = search(**kw(val))
            ladders[name][val] = e
            take_row([val] + list(e["des"])
                     + [e["capex"], e["npv"],
                        e["fill"],
                        e["spill_t"]],
                     exact_cols=tuple(
                         range(1, 6)))

    # (C) rivals
    bi_rule = next(
        bi for bi in range(1, 7)
        if 3600 * AREA[bi - 1] * 2.5 * RHO
        >= 1.25 * Q0)
    ci_rule = next(
        ci for ci in range(1, 5)
        if base[(bi_rule, 3, 2, 1, ci)]["phys"])
    riv_des = {1: (bi_rule, 3, 2, 1, ci_rule),
               2: modes[2]["des"],
               8: des_ch}
    riv_des[3] = search(di_req=2)["des"]
    riv_des[4] = search(di_req=3)["des"]
    riv_des[5] = search(ci_min=3)["des"]
    riv_des[6] = search(bi_max=2)["des"]
    riv_des[7] = search(vi_min=4)["des"]
    rivals = {}
    for kind in range(1, 9):
        e = base[riv_des[kind]]
        rivals[kind] = e
        take_row([kind] + design_row(e),
                 exact_cols=tuple(range(6))
                 + (9,))

    # (D) tables
    for bi in range(1, 7):
        take_row([bi, BW[bi - 1],
                  AREA[bi - 1],
                  3600 * AREA[bi - 1] * 2.5
                  * RHO, VMAX[bi - 1],
                  1800 + 1400 * BW[bi - 1],
                  380 + 520 * BW[bi - 1]],
                 exact_cols=(0,))
    for vi in range(1, 7):
        take_row([vi, VS[vi - 1],
                  Q0 / (3.6 * VS[vi - 1])],
                 exact_cols=(0,))
    for si in range(1, 5):
        take_row([si, SPC[si - 1],
                  math.ceil(L / SPC[si - 1]),
                  math.ceil(L / 3)],
                 exact_cols=(0, 2, 3))
    for di in range(1, 4):
        mua, eta, fixed, per = DRV[di - 1]
        e1 = math.exp(mua)
        take_row([di, mua, eta, fixed, per,
                  e1 / (e1 - 1)],
                 exact_cols=(0, 2, 3, 4))
    for ci in range(1, 5):
        brk, sf, mass, cost, life0 = \
            CLS[ci - 1]
        take_row([ci, brk, sf, mass, cost,
                  life0, brk / sf * 1000],
                 exact_cols=(0, 1, 3, 4, 5))
    take_row([Q0, RHO, L, H,
              math.degrees(DEL), HOURS, 180,
              35, 20, 0.28, 0.022],
             exact_cols=(0, 2, 3, 5, 6, 7, 8))

    # (E) chosen summary
    take_row(list(des_ch)
             + [ch["cap"], ch["fill"], ch["P"],
                ch["motor"], ch["util"],
                ch["capex"], ch["annual"],
                ch["npv"], ch["spill_t"],
                ch["life"]],
             exact_cols=tuple(range(5)) + (8,))
    take_row([ch["energy"], ch["maint"],
              ch["downtime"],
              ch["spill_cost"], 30000,
              ch["wear"], ch["annual"]],
             exact_cols=(4,))
    take_row([ch["capex"],
              ANN * ch["energy"],
              ANN * ch["maint"],
              ANN * ch["downtime"],
              ANN * ch["spill_cost"],
              ANN * (30000 + ch["wear"]),
              ch["rep"], ch["npv"]],
             exact_cols=(0,))
    take_row([ch["belt_c"], ch["idler_c"],
              ch["struct_c"], ch["drive_c"],
              60000, ch["capex"]],
             exact_cols=(4, 5))
    take_row([Q0, ch["cap"], ch["fill"],
              ch["cap"] / Q0 - 1,
              ch["spill_t"],
              ch["spill_t"] / (0.05 * HOURS),
              ch["z"]],
             exact_cols=(0,))
    take_row([ch["Te"], ch["T1"], ch["T2"],
              CLS[des_ch[4] - 1][0]
              / CLS[des_ch[4] - 1][1]
              * BW[des_ch[0] - 1] * 1000,
              ch["util"], ch["sag_min"],
              ch["idl_load"], ch["P"],
              ch["motor"]],
             exact_cols=(8,))
    take_row([ch["FH"], ch["FS"], ch["FN"],
              ch["Te"], ch["mL"], ch["mB"],
              ch["mR"]])
    take_row([ch["P"], ch["eta"],
              ch["P"] / ch["eta"],
              ch["P"] / ch["eta"] * HOURS,
              ch["energy"],
              ch["P"] / ch["eta"] / Q0])
    cum = 0.0
    for yr in range(16):
        cf = ch["capex"] if yr == 0 \
            else ch["annual"]
        disc = cf / 1.07 ** yr
        cum += disc
        take_row([yr, cf, disc, cum],
                 exact_cols=(0,))
    grid = {}
    for dscale in (0.8, 1, 1.1, 1.2, 1.3):
        e = evaluate(des_ch,
                     dict(dscale=dscale))
        grid[dscale] = e
        take_row([dscale, e["fill"],
                  e["spill_t"], e["util"],
                  e["npv"]])
    take_row([bi_rule, ci_rule,
              3600 * AREA[bi_rule - 1] * 2.5
              * RHO,
              3600 * AREA[des_ch[0] - 1] * 2.5
              * RHO],
             exact_cols=(0, 1))

    # (F) single-dimension toggles
    bi, vi, si, di, ci = des_ch
    toggle_des = [
        (bi - 1, vi, si, di, ci),
        (bi + 1, vi, si, di, ci),
        (bi, vi - 1, si, di, ci),
        (bi, vi + 1, si, di, ci),
        (bi, vi, si - 1, di, ci),
        (bi, vi, si + 1, di, ci),
        (bi, vi, si, 1, ci),
        (bi, vi, si, 2, ci),
        (bi, vi, si, di, ci + 1),
        (bi, vi, si, di, ci - 1),
        (bi - 1, vi + 1, si, di, ci),
        (bi + 1, vi - 1, si, di, ci),
    ]
    toggles = {}
    for tid, des in enumerate(toggle_des, 1):
        valid = (1 <= des[0] <= 6
                 and 1 <= des[1] <= 6
                 and 1 <= des[2] <= 4
                 and 1 <= des[4] <= 4)
        if not valid:
            row = [tid, 0, 0, 0, 0, 0, 0,
                   ch["npv"]]
            toggles[tid] = None
        else:
            e = base[des]
            svc = 1 if (e["phys"]
                        and e["fill"] <= 0.92
                        and e["spill_t"] <= 9000) \
                else 0
            row = [tid, 1, svc,
                   e["capex"] - ch["capex"],
                   e["npv"] - ch["npv"],
                   e["fill"] - ch["fill"],
                   e["spill_t"]
                   - ch["spill_t"],
                   e["npv"]]
            toggles[tid] = (svc, e)
        take_row(row, exact_cols=(0, 1, 2))

    # (G) robustness
    robust = {}
    scen = [dict(), dict(dscale=1.2),
            dict(dscale=0.7),
            dict(spillcost=60.0),
            dict(kscale=1.4),
            dict(f=0.034),
            dict(elec=0.28),
            dict(cv=0.24),
            dict(life_scale=0.6)]
    for cs in range(1, 10):
        e_ch = evaluate(des_ch, scen[cs - 1])
        e_re = search(par=scen[cs - 1])
        row = [cs, e_ch["npv"], e_ch["fill"],
               e_ch["spill_t"], e_ch["util"],
               e_re["npv"],
               e_ch["npv"] - e_re["npv"]] \
            + list(e_re["des"]) \
            + [e_re["fill"], e_re["spill_t"]]
        robust[cs] = (e_ch, e_re)
        take_row(row, exact_cols=(0,)
                 + tuple(range(7, 12)))

    # (H) ten best feasible
    feas_sorted = sorted(
        feas, key=lambda d: base[d]["npv"])
    top = []
    for rk in range(10):
        e = base[feas_sorted[rk]]
        row = [rk + 1] + list(e["des"]) \
            + [e["capex"], e["npv"],
               e["npv"] - ch["npv"],
               e["fill"], e["spill_t"]]
        top.append(row)
        take_row(row, exact_cols=tuple(
            range(6)) + (6,))
    second_gap = top[1][8]

    # (I) identities
    feas_npv = [base[d]["npv"] for d in feas]
    ident = [len(DESIGNS), len(feas),
             sum(1 for v in feas_npv
                 if v <= 1.01 * ch["npv"]),
             sum(1 for v in feas_npv
                 if v <= 1.05 * ch["npv"]),
             second_gap, ch["capex"],
             ch["npv"], ch["fill"],
             ch["spill_t"]]
    take_row(ident, exact_cols=(0, 1, 2, 3, 5))
    take_row([min(feas_npv), max(feas_npv),
              min(base[d]["fill"] for d in feas),
              min(base[d]["spill_t"]
                  for d in feas),
              min(base[d]["capex"]
                  for d in feas),
              max(base[d]["cap"]
                  for d in DESIGNS),
              min(base[d]["util"]
                  for d in feas)])

    # (J) budget curve
    bud_rows = {}
    for bud in (480000, 550000, 620000,
                700000, 800000, 950000):
        e = search(obj=4, fill_max=9,
                   spill_max=1e12,
                   capex_max=bud)
        bud_rows[bud] = e
        take_row([bud] + list(e["des"])
                 + [e["capex"], e["npv"],
                    e["fill"], e["spill_t"],
                    e["cap"]],
                 exact_cols=(0,)
                 + tuple(range(1, 6)))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- ordering assertions ----
    assert_check(des_ch == (3, 2, 2, 3, 1),
                 des_ch)
    assert_check(0.5 < ch["fill"] < 0.65
                 and ch["spill_t"] < 200
                 and 0.4 < ch["util"] < 0.75,
                 "chosen interior to targets")
    assert_check(rivals[1]["npv"]
                 > ch["npv"] + 100000
                 and rivals[3]["npv"]
                 - ch["npv"] < 20000
                 and rivals[6]["npv"]
                 > ch["npv"] + 50000
                 and rivals[5]["npv"]
                 > ch["npv"] + 100000,
                 "rule, dual, narrow, steel "
                 "rival prices")
    assert_check(modes[2]["capex"]
                 < ch["capex"] - 100000
                 and modes[2]["npv"]
                 > ch["npv"] + 200000,
                 "least capital not least NPV")
    assert_check(modes[6]["des"] == des_ch
                 and modes[5]["des"] == des_ch
                 and all(
                     ladders["spillcost"][v]
                     ["des"] == des_ch
                     for v in (0, 10, 20, 60,
                               150)),
                 "service targets and spill "
                 "cost slack: headroom is "
                 "bought by tension and life")
    assert_check(ladders["f"][0.034]["des"]
                 != des_ch
                 and ladders["f"][0.014]["des"]
                 != des_ch
                 and ladders["dscale"][0.7]
                 ["des"][0] == 2
                 and ladders["dscale"][1.3]
                 ["des"][0] == 4,
                 "friction and demand ladders "
                 "flip the design")
    assert_check(all(
        t[1]["npv"] > ch["npv"]
        for t in toggles.values()
        if t and t[0] == 1),
        "local optimality among feasible")
    assert_check(robust[2][0]["npv"]
                 - robust[2][1]["npv"] > 0
                 and robust[3][0]["npv"]
                 - robust[3][1]["npv"] > 0,
                 "demand regret positive")
    assert_check(all(
        bud_rows[b]["cap"]
        <= bud_rows[b2]["cap"]
        for b, b2 in zip(
            (480000, 550000, 620000,
             700000, 800000),
            (550000, 620000, 700000,
             800000, 950000))),
        "budget curve buys capacity")

    # ---- simulation of labelled
    # approximations ----
    sims = {}
    for tag, kw in (
            ("base20", dict(cap=ch["cap"])),
            ("cv24bin5", dict(cap=ch["cap"],
                              cv=0.24,
                              bin_cap=5.0)),
            ("grow40", dict(cap=ch["cap"],
                            mean=Q0 * 1.4)),
            ("narrow20", dict(
                cap=rivals[6]["cap"])),
            ("narrow5", dict(
                cap=rivals[6]["cap"],
                bin_cap=5.0))):
        rs = [simulate(seed=s, **kw)
              for s in (977, 978, 979, 980)]
        sims[tag] = {kk: float(np.mean(
            [r[kk] for r in rs])) for kk in rs[0]}

    assert_check(sims["base20"]["spill_yr"]
                 < 1.0
                 and sims["base20"]["p99"]
                 < 0.9 * ch["cap"],
                 ("chosen headroom absorbs "
                  "feed surges",
                  sims["base20"]["spill_yr"],
                  sims["base20"]["p99"]))
    assert_check(sims["cv24bin5"]["spill_yr"]
                 > 300,
                 ("rougher feed and small bin "
                  "spill despite headroom",
                  sims["cv24bin5"]["spill_yr"]))
    assert_check(sims["grow40"]["spill_yr"]
                 > 1000
                 and sims["grow40"]["frac_full"]
                 > 0.08,
                 ("40% demand growth saturates "
                  "the belt",
                  sims["grow40"]["spill_yr"],
                  sims["grow40"]["frac_full"]))
    assert_check(sims["narrow20"]["spill_yr"]
                 < 0.5 * rivals[6]["spill_t"]
                 and sims["narrow5"]["spill_yr"]
                 > 4 * rivals[6]["spill_t"],
                 ("narrow rival spillage is "
                  "bin-size, not formula",
                  sims["narrow20"]["spill_yr"],
                  sims["narrow5"]["spill_yr"],
                  rivals[6]["spill_t"]))
    # shaft power at full-capacity load
    e_full = evaluate(des_ch,
                      dict(dscale=ch["cap"] / Q0))
    assert_check(e_full["P"] / ch["eta"]
                 > 0.9 * ch["motor"],
                 ("full-load power near motor "
                  "rating", e_full["P"],
                  ch["motor"]))

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} des={modes[m]['des']} "
        f"fill={modes[m]['fill']:.3f} "
        f"spill={modes[m]['spill_t']:.0f} "
        f"P={modes[m]['P']:.1f} "
        f"util={modes[m]['util']:.3f} "
        f"capex={modes[m]['capex']:.0f} "
        f"NPV={modes[m]['npv']:.0f}"
        for m in range(1, 9)))
    print("B ladders: " + "; ".join(
        f"{name}={val} "
        f"des={ladders[name][val]['des']} "
        f"NPV={ladders[name][val]['npv']:.0f}"
        for name in ladders
        for val in ladders[name]))
    print("C rivals: " + "; ".join(
        f"kind{kind} des={rivals[kind]['des']} "
        f"fill={rivals[kind]['fill']:.3f} "
        f"spill={rivals[kind]['spill_t']:.0f} "
        f"NPV={rivals[kind]['npv']:.0f}"
        for kind in range(1, 9)))
    print(f"E chosen cap={ch['cap']:.1f} "
          f"fill={ch['fill']:.3f} "
          f"P={ch['P']:.2f} motor="
          f"{ch['motor']} util="
          f"{ch['util']:.3f} Te={ch['Te']:.0f} "
          f"T1={ch['T1']:.0f} T2={ch['T2']:.0f} "
          f"sagMin={ch['sag_min']:.0f} "
          f"idl={ch['idl_load']:.3f} "
          f"life={ch['life']:.2f} "
          f"annual={ch['annual']:.0f} "
          f"(energy {ch['energy']:.0f} "
          f"maint {ch['maint']:.0f} "
          f"down {ch['downtime']:.0f} "
          f"spill {ch['spill_cost']:.0f} "
          f"wear {ch['wear']:.0f}) "
          f"capex={ch['capex']:.0f} "
          f"(belt {ch['belt_c']:.0f} "
          f"idler {ch['idler_c']:.0f} "
          f"struct {ch['struct_c']:.0f} "
          f"drive {ch['drive_c']:.0f}) "
          f"repNPV={ch['rep']:.0f} "
          f"FH={ch['FH']:.0f} FS={ch['FS']:.0f} "
          f"FN={ch['FN']:.0f} "
          f"fullP={e_full['P']:.1f}")
    print("F toggles dNPV: " + "; ".join(
        f"t{tid}=invalid" if toggles[tid]
        is None else
        f"t{tid}="
        f"{'infeas' if toggles[tid][0] == 0 else 'feas'}"
        f" {toggles[tid][1]['npv'] - ch['npv']:.0f}"
        for tid in range(1, 13)))
    print("G robust: " + "; ".join(
        f"case{cs} chosenNPV="
        f"{robust[cs][0]['npv']:.0f} "
        f"fill={robust[cs][0]['fill']:.3f} "
        f"spill={robust[cs][0]['spill_t']:.0f} "
        f"util={robust[cs][0]['util']:.3f} "
        f"redesignNPV={robust[cs][1]['npv']:.0f} "
        f"regret="
        f"{robust[cs][0]['npv'] - robust[cs][1]['npv']:.0f} "
        f"des={robust[cs][1]['des']}"
        for cs in range(1, 10)))
    print("H top10 gaps: "
          f"{['%.0f' % r[8] for r in top]}; "
          f"ident feas={ident[1]} "
          f"within1pct={ident[2]} "
          f"within5pct={ident[3]}")
    print("J budget curve: " + "; ".join(
        f"B={b} cap={bud_rows[b]['cap']:.1f} "
        f"des={bud_rows[b]['des']}"
        for b in bud_rows))
    print("SIM " + "; ".join(
        f"{tag} spillYr="
        f"{sims[tag]['spill_yr']:.0f} "
        f"meanLoad={sims[tag]['mean_load']:.0f} "
        f"p99={sims[tag]['p99']:.0f} "
        f"fracFull={sims[tag]['frac_full']:.3f}"
        for tag in sims)
        + f" (analytic spill {ch['spill_t']:.0f} "
          f"t/yr, cap {ch['cap']:.0f})")


if __name__ == "__main__":
    main()
