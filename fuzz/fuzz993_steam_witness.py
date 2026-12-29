#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for
steam993.m (industrial steam-
system design, step 993).

The facilities thread already held
slotting, ASRS, picking,
cross-docking, hoist scheduling,
AGV, belt conveyor, elevator
traffic, industrial lighting,
compressed-air and pumping-system
design, NIOSH lifting, noise dose
and WBGT, but no steam-system
design.  This step builds the DOE
Improving Steam System Performance
model (steam-table properties at
four pressures, latent-heat steam
condensation, insulated-main heat
loss condensing extra steam,
failed-trap leakage inflating
generation, boiler staging with a
part-load efficiency curve,
feedwater mixing of returned
condensate and makeup, blowdown
at the programme cycles of
concentration, blowdown and
flash-steam heat recovery, main
velocity from specific volume and
Darcy pressure drop at peak,
normal unmet-steam loss function)
on a synthetic process-heat duty
of 6 MW in the mean state over
five demand states, and enumerates
2880 designs exactly (boiler type
x unit count x steam pressure x
main diameter x management
programme x heat recovery).

The .m script precomputes a metric
matrix and answers every scenario
by vectorised coefficient
arithmetic.  This witness does NOT
trust that code: it rebuilds each
design from first principles per
scenario (state-by-state steam
generation, staging, efficiency,
feedwater enthalpy and fuel power,
capacity, velocity, pressure drop,
specific fuel use, unmet-steam
loss function, water, failure,
downtime and carbon charges,
overhaul NPV), re-runs every
design search, ladder, rival,
toggle, robustness redesign,
top-ten and budget point in
enumeration order, and then
measures the labelled approximations
by seeded minute-by-minute
simulation of stochastic AR(1)
heat demand, boiler staging and
capacity-limited delivery: the
chosen design, the rule-of-thumb
rival, the no-programme rival, the
no-recovery rival, and the chosen
design under demand growth and
insulation degradation.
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

Q0 = 6.0
HOURS0 = 6000.0
ANN = (1 - 1.07 ** -15) / 0.07
NC = [1, 2, 3, 4]
PD = [0.15, 0.20, 0.25, 0.30]
PDC = [260, 340, 430, 540]
MULT = [0.45, 0.70, 1.00, 1.20, 1.40]
WSH = [0.15, 0.25, 0.32, 0.18, 0.10]
# capUnit t/h, etaFull, cpart, cost,
# life h, maintFrac, install,
# overhaul, fuelIdx (0 gas 1 elec)
TYP = [
    (6, 0.80, 0.10, 180000, 80000,
     0.030, 30000, 25000, 0),
    (8, 0.86, 0.08, 260000, 90000,
     0.028, 35000, 30000, 0),
    (12, 0.88, 0.06, 420000, 100000,
     0.026, 50000, 45000, 0),
    (4, 0.98, 0.01, 120000, 60000,
     0.015, 15000, 8000, 1),
    (5, 0.72, 0.14, 90000, 50000,
     0.050, 20000, 18000, 0),
]
# bar abs, Tsat C, hf, hg, vg
# (labelled steam-table values)
PRT = [
    (3, 133.5, 561.5, 2725.3, 0.6058),
    (5, 151.8, 640.3, 2748.7, 0.3749),
    (10, 179.9, 762.8, 2778.1, 0.1944),
    (15, 198.3, 844.9, 2796.4, 0.1312),
]
# leak, return, COC, capex, annual,
# failRate, lifefac
POL = [(0.12, 0.45, 8, 0, 0, 0.30, 0.85),
       (0.05, 0.70, 12, 25000, 9000,
        0.16, 1.0),
       (0.02, 0.85, 16, 55000, 18000,
        0.09, 1.1)]
# bdrec, flash, capex, annual
REC = [(0, 0, 0, 0),
       (0.70, 0, 18000, 1200),
       (0.70, 0.06, 42000, 2500)]
PAR0 = dict(dscale=1.0, gas=0.045,
            hours=6000.0, kscale=1.0,
            pen=1.0, life=1.0, loss=1.0,
            carbon=0.0)

DESIGNS = [(ti, nc, pri, pd, pi, ri)
           for ti in range(1, 6)
           for nc in range(1, 5)
           for pri in range(1, 5)
           for pd in range(1, 5)
           for pi in range(1, 4)
           for ri in range(1, 4)]
IDX = {d: i for i, d in enumerate(DESIGNS)}


def base_arrays():
    """Per-design constants, rebuilt
    design by design."""
    n = len(DESIGNS)
    a = {k: np.zeros(n) for k in
         ("n", "capUnit", "etaFull",
          "cpart", "fuelIdx", "maintFrac",
          "lifeH", "overhaulTot",
          "capexBase", "leak", "ret",
          "coc", "polAnnual", "failRate",
          "lifefac", "bdrec", "flash",
          "recAnnual", "P", "Tsat", "hf",
          "hg", "vg", "pdiam")}
    for i, (ti, nc, pri, pd, pi, ri) \
            in enumerate(DESIGNS):
        t = TYP[ti - 1]
        cnt = NC[nc - 1]
        a["n"][i] = cnt
        a["capUnit"][i] = t[0]
        a["etaFull"][i] = t[1]
        a["cpart"][i] = t[2]
        a["fuelIdx"][i] = t[8]
        a["maintFrac"][i] = t[5]
        a["lifeH"][i] = t[4]
        a["overhaulTot"][i] = cnt * t[7]
        a["capexBase"][i] = (
            cnt * (t[3] + t[6])
            + 600 * PDC[pd - 1]
            + POL[pi - 1][3]
            + REC[ri - 1][2] + 25000)
        a["leak"][i] = POL[pi - 1][0]
        a["ret"][i] = POL[pi - 1][1]
        a["coc"][i] = POL[pi - 1][2]
        a["polAnnual"][i] = POL[pi - 1][4]
        a["failRate"][i] = POL[pi - 1][5]
        a["lifefac"][i] = POL[pi - 1][6]
        a["bdrec"][i] = REC[ri - 1][0]
        a["flash"][i] = REC[ri - 1][1]
        a["recAnnual"][i] = REC[ri - 1][3]
        a["P"][i] = PRT[pri - 1][0]
        a["Tsat"][i] = PRT[pri - 1][1]
        a["hf"][i] = PRT[pri - 1][2]
        a["hg"][i] = PRT[pri - 1][3]
        a["vg"][i] = PRT[pri - 1][4]
        a["pdiam"][i] = PD[pd - 1]
    return a


BASE = base_arrays()


def scenario(par):
    """All-design metrics under par,
    from the published formulas."""
    p = dict(PAR0)
    p.update(par)
    n = BASE["n"]
    cap_unit = BASE["capUnit"]
    hfg = BASE["hg"] - BASE["hf"]
    qloss = (math.pi * BASE["pdiam"] * 0.9
             * (BASE["Tsat"] - 25) * 600
             / 1000 * p["loss"])
    mloss = qloss * 3.6 / hfg
    fuel_mw = np.zeros(len(DESIGNS))
    makeup_rate = np.zeros(len(DESIGNS))
    qmean = 0.0
    mpeak = np.zeros(len(DESIGNS))
    vel = np.zeros(len(DESIGNS))
    dp = np.zeros(len(DESIGNS))
    for s in range(5):
        q = Q0 * MULT[s] * p["dscale"]
        muse = q * 3600 / hfg
        mgen = (muse + mloss) \
            / (1 - BASE["leak"])
        rrun = np.minimum(
            n, np.maximum(
                1, np.ceil(mgen / cap_unit
                           - 1e-12)))
        lf = mgen / (rrun * cap_unit)
        eta = BASE["etaFull"] * (
            1 - BASE["cpart"] * (1 - lf) ** 2)
        beta = 1 / BASE["coc"]
        mfeed = mgen / (1 - beta)
        mbd = mfeed - mgen
        hfw = (BASE["ret"] * muse * 356
               + (mfeed - BASE["ret"]
                  * muse) * 63) / mfeed
        hfw2 = hfw + (
            BASE["bdrec"] * mbd
            * (BASE["hf"] - hfw)
            + BASE["flash"] * BASE["ret"]
            * muse * hfg * 0.5) / mfeed
        fuel_kw = (mgen * 1000 / 3600
                   * (BASE["hg"] - hfw2) / eta)
        fuel_mw += WSH[s] * fuel_kw / 1000
        makeup_rate += WSH[s] * np.maximum(
            mfeed - BASE["ret"] * muse, 0)
        qmean += WSH[s] * q
        if s == 4:
            mpeak = mgen
            vel = ((mgen * 1000 / 3600)
                   * BASE["vg"]
                   / (math.pi
                      * BASE["pdiam"] ** 2 / 4))
            dp = (0.02 * (600 / BASE["pdiam"])
                  * (1 / BASE["vg"])
                  * vel ** 2 / 2 / 1e5)
    qmean_v = np.full(len(DESIGNS), qmean)
    spec = fuel_mw / qmean_v
    cap = n * cap_unit
    sig = 0.05 * mpeak
    z = (cap - mpeak) / sig
    phi = np.exp(-z ** 2 / 2) / math.sqrt(
        2 * math.pi)
    big_phi = 0.5 * (1 + np.vectorize(
        math.erf)(z / math.sqrt(2)))
    deficit = sig * (phi
                     - z * (1 - big_phi))
    loadpk = mpeak / cap
    capex = p["kscale"] * BASE["capexBase"]
    price = np.where(BASE["fuelIdx"] == 1,
                     0.18, p["gas"])
    energy = fuel_mw * 1000 * p["hours"] \
        * price
    co2fac = np.where(BASE["fuelIdx"] == 1,
                      0.45, 0.202)
    co2t = (fuel_mw * 1000 * p["hours"]
            * co2fac / 1000)
    carbon_cost = co2t * p["carbon"]
    makeup = makeup_rate * p["hours"]
    water = makeup * 2.2
    maint = (BASE["maintFrac"] * capex
             + BASE["polAnnual"]
             + BASE["recAnnual"])
    failure = n * BASE["failRate"] * 15000 \
        * p["pen"]
    downtime = deficit * p["hours"] * 220 \
        * p["pen"]
    annual = (energy + maint + water
              + failure + downtime
              + carbon_cost)
    oy = (BASE["lifeH"] * BASE["lifefac"]
          * p["life"] / p["hours"])
    rr = 1.07 ** (-oy)
    nrep = np.floor(14.999 / oy)
    rep = np.where(
        nrep > 0,
        BASE["overhaulTot"] * rr
        * (1 - rr ** nrep) / (1 - rr), 0.0)
    npv = capex + ANN * annual + rep
    feas = ((BASE["Tsat"] >= 150)
            & (spec <= 1.50)
            & (cap >= mpeak)
            & (vel <= 40)
            & (dp <= 0.10 * BASE["P"])
            ).astype(float)
    return dict(mpeak=mpeak, Qmean=qmean_v,
                fuelMW=fuel_mw, spec=spec,
                vel=vel, dp=dp,
                deficit=deficit,
                capex=capex, npv=npv,
                annual=annual, energy=energy,
                maint=maint, water=water,
                failure=failure,
                downtime=downtime,
                carbon=carbon_cost, co2t=co2t,
                makeup=makeup, cap=cap,
                loadpk=loadpk, oy=oy,
                feas=feas)


def evaluate(des, par=None):
    sc = scenario(par or {})
    i = IDX[des]
    return {k: float(v[i])
            for k, v in sc.items()}


def search(par=None, obj=1, spec_max=1.50,
           capex_max=1e18, npv_max=1e18,
           ti=0, pi=0, ri=0, strict=False,
           pd_max=0, dp_frac=0.10,
           vel_max=40.0, tsat_min=150.0):
    par = par or {}
    sc = scenario(par)
    viol = ((sc["cap"] < sc["mpeak"])
            | (sc["spec"] > spec_max)
            | (sc["vel"] > vel_max)
            | (sc["dp"] > dp_frac * BASE["P"])
            | (BASE["Tsat"] < tsat_min)
            | (sc["capex"] > capex_max)
            | (sc["npv"] > npv_max))
    if ti:
        viol = viol | np.array(
            [d[0] != ti for d in DESIGNS])
    if pi:
        viol = viol | np.array(
            [d[4] != pi for d in DESIGNS])
    if ri:
        viol = viol | np.array(
            [d[5] != ri for d in DESIGNS])
    if pd_max:
        viol = viol | np.array(
            [d[3] > pd_max for d in DESIGNS])
    if strict:
        viol = (viol | (BASE["n"] < 2)
                | ((BASE["n"] - 1)
                   * BASE["capUnit"]
                   < sc["mpeak"]))
    if obj == 1:
        score = -sc["npv"]
    elif obj == 2:
        score = -sc["capex"]
    else:
        score = sc["cap"] - sc["mpeak"]
    ix = int(np.argmax(score - 1e15 * viol))
    return DESIGNS[ix], {
        k: float(v[ix])
        for k, v in sc.items()}


def design_row(des, ev):
    return [float(x) for x in des] + [
        ev["mpeak"], ev["fuelMW"],
        ev["capex"], ev["npv"],
        ev["deficit"], ev["spec"]]


def simulate(des, loss=1.0, dscale=1.0,
             seed=993, minutes=43200):
    """Minute-by-minute operation:
    AR(1) log heat demand about the
    mean delivered duty, boiler
    staging applied at the demanded
    generation, delivery limited by
    installed capacity, shortfall
    flagged when demanded generation
    exceeds capacity."""
    rng = np.random.default_rng(seed)
    ti, nc, pri, pd, pi, ri = des
    t = TYP[ti - 1]
    cnt = NC[nc - 1]
    cap = cnt * t[0]
    _p, tsat, hf, hg, _vg = PRT[pri - 1]
    hfg = hg - hf
    leak, ret, coc = POL[pi - 1][:3]
    bdrec, flash = REC[ri - 1][:2]
    qloss = (math.pi * PD[pd - 1] * 0.9
             * (tsat - 25) * 600 / 1000
             * loss)
    mloss = qloss * 3.6 / hfg
    mean_q = Q0 * sum(m * w for m, w
                      in zip(MULT, WSH))
    rho = 0.92
    sig_log = 0.22
    x = 0.0
    fuels = np.empty(minutes)
    qdels = np.empty(minutes)
    qdems = np.empty(minutes)
    loads = np.empty(minutes)
    short = np.zeros(minutes)
    for m in range(minutes):
        x = (rho * x + sig_log
             * math.sqrt(1 - rho ** 2)
             * rng.standard_normal())
        qdem = (mean_q * dscale
                * math.exp(x
                           - sig_log ** 2 / 2))
        muse_dem = qdem * 3600 / hfg
        mgen_dem = (muse_dem + mloss) \
            / (1 - leak)
        mgen = min(mgen_dem, cap)
        muse = mgen * (1 - leak) - mloss
        qdel = muse * hfg / 3600
        rrun = min(cnt, max(
            1, math.ceil(mgen / t[0]
                         - 1e-12)))
        lf = mgen / (rrun * t[0])
        eta = t[1] * (1 - t[2]
                      * (1 - lf) ** 2)
        beta = 1 / coc
        mfeed = mgen / (1 - beta)
        mbd = mfeed - mgen
        hfw = (ret * muse * 356
               + (mfeed - ret * muse)
               * 63) / mfeed
        hfw2 = hfw + (bdrec * mbd
                      * (hf - hfw)
                      + flash * ret * muse
                      * hfg * 0.5) / mfeed
        fuel_kw = (mgen * 1000 / 3600
                   * (hg - hfw2) / eta)
        fuels[m] = fuel_kw / 1000
        qdels[m] = qdel
        qdems[m] = qdem
        loads[m] = lf
        short[m] = 1.0 if mgen_dem > cap \
            else 0.0
    return dict(
        mean_fuel=float(fuels.mean()),
        mean_qdel=float(qdels.mean()),
        mean_qdem=float(qdems.mean()),
        mean_load=float(loads.mean()),
        frac_short=float(short.mean()),
        p99_qdem=float(np.percentile(
            qdems, 99)))


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "steam993.m")) as fh:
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
    feas0 = sc0["feas"] == 1
    check_row([5, 4, 4, 4, 3, 3,
               len(DESIGNS),
               int(feas0.sum()), Q0,
               HOURS0, ANN, 15, 0.07, 150,
               1.50, 600, 40, 0.10],
              exact_pos=set(range(18))
              - {10, 12, 17})

    # ---- (A) designs ----
    modes = {}
    for mode in range(1, 8):
        par, kw = {}, {}
        if mode == 2:
            kw["obj"] = 2
        if mode == 3:
            kw = dict(obj=3,
                      capex_max=1200000)
        if mode == 4:
            kw = dict(strict=True)
        if mode == 5:
            par = dict(pen=0.0)
        if mode == 6:
            par = dict(loss=1.8)
        if mode == 7:
            par = dict(dscale=1.25)
        des, ev = search(par, **kw)
        modes[mode] = (des, ev)
        check_row([mode]
                  + design_row(des, ev),
                  exact_pos=set(range(7)))
    des_ch, ch = modes[1]
    pairs = [(0.9, 0.09), (1.1, 0.0225),
             (1.25, 0.09), (0.8, 0.0225)]
    for ds, gp in pairs:
        des, ev = search(
            dict(dscale=ds, gas=gp))
        check_row([ds, gp]
                  + [float(x) for x in des]
                  + [ev["mpeak"], ev["capex"],
                     ev["npv"],
                     ev["deficit"]],
                  exact_pos=set(range(2, 8)))

    # ---- (B) ladders ----
    lad_defs = [
        ("dscale", [0.8, 0.9, 1, 1.1, 1.25]),
        ("gas", [0, 0.0225, 0.045, 0.09,
                 0.18]),
        ("hours", [3000, 4500, 6000,
                   7500, 9000]),
        ("loss", [0.5, 1, 1.5, 2, 3]),
        ("pen", [0, 0.5, 1, 2, 3]),
        ("carbon", [0, 25, 50, 80, 150]),
    ]
    ladders = {}
    for name, vals in lad_defs:
        ladders[name] = {}
        for val in vals:
            par = {name: float(val)}
            des, ev = search(par)
            ladders[name][val] = (des, ev)
            check_row(
                [val]
                + [float(x) for x in des]
                + [ev["mpeak"], ev["capex"],
                   ev["npv"],
                   ev["deficit"]],
                exact_pos=set(range(1, 7)))

    # ---- (C) rivals ----
    rule_des = (1, 3, 3, 3, 1, 1)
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
                kw = dict(ti=5, spec_max=1e9)
            if kind == 4:
                kw["ti"] = 1
            if kind == 5:
                kw["ti"] = 4
            if kind == 6:
                kw = dict(pi=1, spec_max=1e9)
            if kind == 7:
                kw["ri"] = 1
            if kind == 8:
                kw = dict(pd_max=3,
                          dp_frac=1e9,
                          vel_max=1e9)
            des, ev = search(**kw)
        rivals[kind] = (des, ev)
        check_row([kind]
                  + design_row(des, ev),
                  exact_pos=set(range(7)))

    # ---- (D) tables ----
    for ti in range(1, 6):
        t = TYP[ti - 1]
        check_row([ti, t[0], t[1], t[2],
                   t[3], t[4], t[5], t[8]],
                  exact_pos={0, 1, 4, 5, 7})
    for pri in range(1, 5):
        pr = PRT[pri - 1]
        check_row([pri, pr[0], pr[1],
                   pr[2], pr[3], pr[4],
                   pr[3] - pr[2]],
                  exact_pos={0, 1})
    for pd in range(1, 5):
        check_row([pd, PD[pd - 1],
                   PDC[pd - 1],
                   600 * PDC[pd - 1]],
                  exact_pos={0, 2, 3})
    for pi in range(1, 4):
        pp = POL[pi - 1]
        check_row([pi, pp[0], pp[1],
                   pp[2], pp[3], pp[4],
                   pp[5], pp[6]],
                  exact_pos={0, 3, 4, 5})
    for ri in range(1, 4):
        rc = REC[ri - 1]
        check_row([ri, rc[0], rc[1],
                   rc[2], rc[3]],
                  exact_pos={0, 2, 3})
    for s in range(5):
        check_row([s + 1, MULT[s], WSH[s],
                   Q0 * MULT[s]],
                  exact_pos={0})
    check_row([Q0, HOURS0, ANN, 150, 1.50,
               600, 40, 0.10,
               sum(m * w for m, w
                   in zip(MULT, WSH)),
               0.045],
              exact_pos={0, 1, 3, 5, 6})

    # ---- (E) chosen summary ----
    check_row([ch["mpeak"], ch["Qmean"],
               ch["fuelMW"], ch["spec"],
               ch["vel"], ch["dp"],
               ch["deficit"], ch["capex"],
               ch["npv"], ch["annual"],
               ch["co2t"], ch["makeup"],
               ch["cap"], ch["loadpk"],
               PRT[des_ch[2] - 1][1]])
    ti_ch, pi_ch, ri_ch = (des_ch[0],
                           des_ch[4],
                           des_ch[5])
    n_ch = NC[des_ch[1] - 1]
    check_row([n_ch * (TYP[ti_ch - 1][3]
                       + TYP[ti_ch - 1][6]),
               600 * PDC[des_ch[3] - 1],
               POL[pi_ch - 1][3],
               REC[ri_ch - 1][2], 25000],
              exact_pos=set(range(5)))
    check_row([ch["energy"], ch["maint"],
               ch["water"], ch["failure"],
               ch["downtime"],
               ch["carbon"]])
    cum = 0.0
    for yr in range(16):
        cost = 0.0
        if yr == 0:
            cost = ch["capex"]
        if yr >= 1:
            cost = ch["annual"]
        if (yr >= 1 and yr < 15
                and abs(yr / ch["oy"]
                        - round(yr / ch["oy"]))
                < 1e-9):
            cost += n_ch * TYP[ti_ch - 1][7]
        dsc = cost * 1.07 ** (-yr)
        cum += dsc
        check_row([yr, cost, dsc, cum],
                  exact_pos={0})
    sens_cases = [dict(gas=0.09),
                  dict(hours=8000.0),
                  dict(dscale=1.15),
                  dict(kscale=1.4),
                  dict(pen=3.0),
                  dict(life=0.6),
                  dict(loss=1.8),
                  dict(carbon=80.0)]
    for cs, par in enumerate(sens_cases, 1):
        ev = evaluate(des_ch, par)
        check_row([cs, ev["mpeak"],
                   ev["npv"], ev["deficit"],
                   ev["feas"]],
                  exact_pos={0, 4})

    # ---- (F) toggles ----
    tog_defs = []
    for id_ in range(1, 13):
        d = list(des_ch)
        if id_ == 1:
            d[0] = 1
        elif id_ == 2:
            d[0] = 2
        elif id_ == 3:
            d[0] = 4
        elif id_ == 4:
            d[0] = 5
        elif id_ == 5:
            d[1] -= 1
        elif id_ == 6:
            d[1] += 1
        elif id_ == 7:
            d[2] -= 1
        elif id_ == 8:
            d[2] += 1
        elif id_ == 9:
            d[3] -= 1
        elif id_ == 10:
            d[3] += 1
        elif id_ == 11:
            d[4] -= 1
        elif id_ == 12:
            d[5] -= 1
        tog_defs.append(tuple(d))
    lims = [(1, 5), (1, 4), (1, 4),
            (1, 4), (1, 3), (1, 3)]
    toggles = {}
    for id_, d in enumerate(tog_defs, 1):
        valid = all(lo <= v <= hi for v,
                    (lo, hi) in zip(d, lims))
        if valid:
            ev = evaluate(d)
            toggles[id_] = (d, ev)
            check_row([id_, ev["feas"]]
                      + [float(x) for x in d]
                      + [ev["mpeak"], ev["npv"],
                         ev["npv"] - ch["npv"],
                         ev["deficit"]],
                      exact_pos=set(range(8)))
        else:
            toggles[id_] = (d, None)
            check_row([id_, -1]
                      + [float(x) for x in d]
                      + [0, 0, 0, 0],
                      exact_pos=set(range(12)))

    # ---- (G) robustness ----
    robust = {}
    for cs, par in enumerate(sens_cases, 1):
        ev_ch = evaluate(des_ch, par)
        des, ev = search(par)
        robust[cs] = (par, ev_ch, des, ev)
        check_row([cs, ev_ch["mpeak"],
                   ev_ch["npv"], ev_ch["feas"]]
                  + [float(x) for x in des]
                  + [ev["npv"],
                     ev_ch["npv"] - ev["npv"],
                     ev_ch["deficit"]],
                  exact_pos={0, 3, 4, 5, 6,
                             7, 8, 9})

    # ---- (H) top ten ----
    npv_work = np.where(feas0, sc0["npv"],
                        sc0["npv"] + 1e15)
    order = np.argsort(npv_work,
                       kind="stable")[:10]
    top = []
    second_gap = 0.0
    for rk, ix in enumerate(order, 1):
        des = DESIGNS[int(ix)]
        ev = {k: float(v[ix])
              for k, v in sc0.items()}
        top.append((des, ev))
        if rk == 2:
            second_gap = ev["npv"] - ch["npv"]
        check_row([rk]
                  + [float(x) for x in des]
                  + [ev["capex"], ev["npv"],
                     ev["npv"] - ch["npv"],
                     ev["mpeak"],
                     ev["deficit"]],
                  exact_pos=set(range(7)))

    # ---- (I) identities ----
    feas_npv = sc0["npv"][feas0]
    check_row([len(DESIGNS), int(feas0.sum()),
               int((feas_npv
                    <= 1.01 * ch["npv"]).sum()),
               int((feas_npv
                    <= 1.05 * ch["npv"]).sum()),
               second_gap, ch["capex"],
               ch["npv"], ch["mpeak"],
               ch["deficit"]],
              exact_pos={0, 1, 2, 3})
    check_row([float(feas_npv.min()),
               float(feas_npv.max()),
               float(sc0["mpeak"][feas0].min()),
               float(sc0["mpeak"][feas0].max()),
               float(sc0["capex"][feas0].min()),
               float(sc0["cap"].max()),
               float(sc0["spec"][feas0].min())])

    # ---- (J) budget curve ----
    budgets = {}
    for bud in (900000, 1000000, 1200000,
                1400000, 1700000, 2000000):
        des, ev = search(obj=3,
                         capex_max=bud)
        budgets[bud] = (des, ev)
        check_row([bud]
                  + [float(x) for x in des]
                  + [ev["capex"], ev["npv"],
                     ev["mpeak"],
                     ev["deficit"]],
                  exact_pos=set(range(7)))

    assert cursor == len(printed), (
        cursor, len(printed))

    # ---- ordering assertions, read
    # off the recomputed numbers ----
    assert_check(ch["feas"] == 1,
                 "chosen feasible")
    assert_check(PRT[des_ch[2] - 1][1] >= 150,
                 "chosen steam temperature")
    assert_check(ch["spec"] <= 1.50,
                 "chosen specific fuel")
    assert_check(ch["cap"] >= ch["mpeak"],
                 "chosen capacity")
    assert_check(ch["vel"] <= 40,
                 "chosen velocity")
    assert_check(
        ch["dp"] <= 0.10 * PRT[des_ch[2] - 1][0],
        "chosen pressure drop")
    for kind in (1, 2, 3, 4, 5, 6, 7):
        assert_check(
            rivals[kind][1]["npv"]
            > ch["npv"],
            f"rival {kind} dearer")
    # the small-main rival is cheaper
    # only because it ignores the
    # velocity and pressure-drop caps
    assert_check(
        rivals[8][1]["npv"] < ch["npv"],
        "small main cheaper unconstrained")
    assert_check(
        rivals[8][1]["feas"] == 0,
        "small main infeasible")
    assert_check(
        rivals[1][1]["feas"] == 0,
        "rule of thumb infeasible")
    assert_check(
        rivals[1][1]["spec"] > 1.50,
        "rule of thumb breaks spec cap")
    assert_check(
        rivals[3][1]["spec"] > 1.50,
        "legacy breaks spec cap")
    assert_check(
        rivals[6][1]["spec"] > 1.50,
        "no programme breaks spec cap")
    assert_check(
        rivals[5][1]["spec"] < ch["spec"],
        "electric best specific fuel")
    assert_check(
        modes[2][1]["capex"] < ch["capex"],
        "min capital cheaper")
    assert_check(
        modes[3][1]["capex"] <= 1200000
        and modes[3][1]["cap"]
        > modes[3][1]["mpeak"],
        "budget design inside budget")
    assert_check(
        modes[4][1]["npv"] > ch["npv"],
        "strict costs more")
    assert_check(
        modes[7][1]["mpeak"] > ch["mpeak"],
        "growth raises peak")
    # ladders monotone in NPV where the
    # physics forces it
    for name in ("dscale", "gas",
                 "hours", "loss", "pen",
                 "carbon"):
        vals = [ladders[name][v][1]["npv"]
                for v in sorted(
                    ladders[name])]
        assert_check(
            all(b >= a - 1e-6 for a, b
                in zip(vals, vals[1:])),
            f"ladder {name} monotone")
    # toggles: no feasible toggle beats
    # the chosen design
    for id_, (d, ev) in toggles.items():
        if ev is not None and ev["feas"] == 1:
            assert_check(
                ev["npv"] >= ch["npv"] - 1e-6,
                f"toggle {id_} not better")
    # robustness regret non-negative
    for cs, (par, ev_ch, des, ev) \
            in robust.items():
        if ev_ch["feas"] == 1:
            assert_check(
                ev_ch["npv"] - ev["npv"]
                >= -1e-6,
                f"regret {cs} non-negative")
        else:
            assert_check(
                ev["feas"] == 1,
                f"redesign {cs} feasible")
    # top ten ascending, first is chosen
    assert_check(top[0][0] == des_ch,
                 "top1 is chosen")
    assert_check(
        all(top[i][1]["npv"]
            <= top[i + 1][1]["npv"] + 1e-6
            for i in range(9)),
        "top ten ascending")
    # budget curve margin non-decreasing
    margs = [budgets[b][1]["cap"]
             - budgets[b][1]["mpeak"]
             for b in sorted(budgets)]
    assert_check(
        all(b >= a - 1e-9 for a, b
            in zip(margs, margs[1:])),
        "budget margin monotone")

    # ---- simulation of the labelled
    # approximations ----
    sim_ch = simulate(des_ch)
    sim_rot = simulate(rule_des)
    sim_noprog = simulate(rivals[6][0])
    sim_norec = simulate(rivals[7][0])
    sim_grow = simulate(des_ch,
                        dscale=1.15)
    sim_loss = simulate(des_ch, loss=1.8)
    sims = dict(chosen=sim_ch, rot=sim_rot,
                noprog=sim_noprog,
                norec=sim_norec,
                grow15=sim_grow,
                loss18=sim_loss)
    for name, s in sims.items():
        assert_check(s["mean_fuel"] > 0,
                     f"sim {name} fuel")
        assert_check(
            s["mean_qdel"]
            <= s["mean_qdem"] + 1e-9,
            f"sim {name} delivery bounded")
        assert_check(
            0 <= s["frac_short"] <= 1,
            f"sim {name} shortfall range")
    assert_check(
        sim_rot["mean_fuel"]
        > sim_ch["mean_fuel"],
        "sim ROT uses more fuel")
    assert_check(
        sim_noprog["mean_fuel"]
        > sim_ch["mean_fuel"],
        "sim no programme dearer")
    assert_check(
        sim_norec["mean_fuel"]
        > sim_ch["mean_fuel"],
        "sim no recovery dearer")
    assert_check(
        sim_grow["mean_fuel"]
        > sim_ch["mean_fuel"],
        "sim demand growth dearer")
    assert_check(
        sim_loss["mean_fuel"]
        > sim_ch["mean_fuel"],
        "sim insulation loss dearer")
    assert_check(
        sim_rot["mean_fuel"]
        > 1.3 * sim_ch["mean_fuel"],
        "sim ROT fuel premium over 30%")
    assert_check(
        sim_grow["frac_short"]
        >= sim_ch["frac_short"],
        "sim growth shortfall no less")
    assert_check(
        sim_rot["frac_short"]
        >= sim_ch["frac_short"],
        "sim ROT shortfall no less")
    # analytic mean fuel vs simulated:
    # same order, labelled tolerance
    assert_check(
        abs(sim_ch["mean_fuel"]
            - ch["fuelMW"])
        < 0.25 * ch["fuelMW"],
        "sim mean fuel near analytic")

    print(f"PASS {checks}/{checks}")
    print("chosen", des_ch,
          "capex", round(ch["capex"]),
          "npv", round(ch["npv"]),
          "mpeak", round(ch["mpeak"], 2),
          "fuelMW", round(ch["fuelMW"], 3),
          "spec", round(ch["spec"], 4),
          "vel", round(ch["vel"], 1),
          "dp", round(ch["dp"], 3),
          "cap", round(ch["cap"], 1),
          "co2t", round(ch["co2t"]))
    for name, s in sims.items():
        print("sim", name,
              "meanFuel",
              round(s["mean_fuel"], 3),
              "fracShort",
              round(s["frac_short"], 4),
              "meanLoad",
              round(s["mean_load"], 3),
              "p99Q", round(s["p99_qdem"], 2))


if __name__ == "__main__":
    main()
