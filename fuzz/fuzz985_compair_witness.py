#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for
compair985.m (compressed-air
system design, step 985).

The facilities thread already held
slotting, ASRS, picking,
cross-docking, hoist scheduling,
AGV and belt conveyor design,
elevator traffic, industrial
lighting design, NIOSH lifting,
noise dose and WBGT, but no
compressed-air design.  This step
builds the DOE Compressed Air
Sourcebook / CAGI model (artificial
demand and choked-orifice leaks
growing with absolute pressure,
adiabatic specific-power pressure
law with exponent 0.286, quadratic
part-load curves whose constant
term is the unload share, empirical
pipe drop dp = K*L*Q^1.85/d^5,
receiver ride-through from free-air
storage, normal unmet-flow loss
function, heat-recovery credit) on
a synthetic plant of 34 m3/min mean
regulated demand over five demand
states, and enumerates 5760 designs
exactly (compressor type x unit
count x header setpoint x receiver
volume x main diameter x leak
programme).

The .m script precomputes a metric
matrix and answers every scenario
by vectorised coefficient
arithmetic.  This witness does NOT
trust that code: it rebuilds each
design from first principles per
scenario (artificial-demand and
leak factors, state-by-state
generation and part-load power,
pipe drop, use pressure, ride-
through, specific energy, unmet-
flow loss function, energy net of
heat recovery, overhaul NPV),
re-runs every design search,
ladder, rival, toggle, robustness
redesign, top-ten and budget point
in enumeration order, and then
measures the labelled approximations
by seeded minute-by-minute
simulation of stochastic AR(1)
demand, receiver pressure dynamics
and capacity-limited generation:
the chosen design, the rule-of-thumb
rival, the no-leak-programme rival,
the high-setpoint rival, and the
chosen design under leak growth and
demand growth.  Ordering assertions
are read off the recomputed numbers.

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

Q0 = 34.0
HOURS0 = 6000.0
ANN = (1 - 1.07 ** -15) / 0.07
NC = [2, 3, 4, 5]
PR = [6.5, 7, 7.5, 8, 8.5, 9]
RV = [2, 4, 8, 16]
PD = [80, 100, 125, 150]
PDC = [95, 120, 155, 195]
MULT = [0.55, 0.80, 1.00, 1.18, 1.35]
WSH = [0.18, 0.27, 0.30, 0.17, 0.08]
KPIPE = 0.35 * 100 ** 5 / (220 * 40 ** 1.85)
# capUnit, sp, cost, life, a, b, c,
# maintFrac, install, overhaul
TYP = [
    (15, 6.1, 42000, 60000, 0.08, 0.86,
     0.06, 0.03, 6000, 9000),
    (15, 6.3, 34000, 60000, 0.28, 0.72,
     0.0, 0.03, 5500, 8000),
    (18, 5.7, 58000, 80000, 0.06, 0.88,
     0.06, 0.028, 7000, 12000),
    (12, 7.0, 52000, 50000, 0.10, 0.84,
     0.06, 0.04, 6500, 11000),
    (11, 7.8, 26000, 40000, 0.35, 0.65,
     0.0, 0.05, 4500, 6000),
]
# leakL0, capex, annual
POL = [(6.0, 0, 0), (3.5, 6000, 4500),
       (2.0, 14000, 9000)]
PAR0 = dict(dscale=1.0, elec=0.18,
            hours=6000.0, kscale=1.0,
            leak=1.0, pen=1.0, life=1.0,
            pmin=6.0)

DESIGNS = [(ti, nc, pr, rv, pd, pi)
           for ti in range(1, 6)
           for nc in range(1, 5)
           for pr in range(1, 7)
           for rv in range(1, 5)
           for pd in range(1, 5)
           for pi in range(1, 4)]
IDX = {d: i for i, d in enumerate(DESIGNS)}


def base_arrays():
    """Per-design constants, rebuilt
    design by design."""
    n = len(DESIGNS)
    a = {k: np.zeros(n) for k in
         ("n", "press", "V", "d",
          "capUnit", "capTot", "sp",
          "ca", "cb", "cc", "capexBase",
          "maintFrac", "lifeH",
          "overhaulTot", "leakL0",
          "polAnnual")}
    for i, (ti, nc, pr, rv, pd, pi) \
            in enumerate(DESIGNS):
        t = TYP[ti - 1]
        cnt = NC[nc - 1]
        a["n"][i] = cnt
        a["press"][i] = PR[pr - 1]
        a["V"][i] = RV[rv - 1]
        a["d"][i] = PD[pd - 1]
        a["capUnit"][i] = t[0]
        a["capTot"][i] = cnt * t[0]
        a["sp"][i] = t[1]
        a["ca"][i] = t[4]
        a["cb"][i] = t[5]
        a["cc"][i] = t[6]
        a["capexBase"][i] = (
            cnt * (t[2] + t[8])
            + RV[rv - 1] * 1400
            + 220 * PDC[pd - 1]
            + POL[pi - 1][1] + 9000)
        a["maintFrac"][i] = t[7]
        a["lifeH"][i] = t[3]
        a["overhaulTot"][i] = cnt * t[9]
        a["leakL0"][i] = POL[pi - 1][0]
        a["polAnnual"][i] = POL[pi - 1][2]
    return a


BASE = base_arrays()


def scenario(par):
    """All-design metrics under par,
    from the published formulas."""
    p = dict(PAR0)
    p.update(par)
    press = BASE["press"]
    artf = 0.65 + 0.35 * (press + 1.013) / 7.013
    qleak = (BASE["leakL0"] * p["leak"]
             * (press + 1.013) / 8.013)
    prated = (BASE["capUnit"] * BASE["sp"]
              * ((press + 1.013) / 8.513)
              ** 0.286)
    Pavg = np.zeros(len(DESIGNS))
    qmean = np.zeros(len(DESIGNS))
    qpeak = np.zeros(len(DESIGNS))
    for s in range(5):
        q = (Q0 * MULT[s] * p["dscale"]
             * artf + qleak)
        f = q / BASE["capTot"]
        P = (BASE["n"] * prated
             * (BASE["ca"] + BASE["cb"] * f
                + BASE["cc"] * f ** 2)
             + 0.035 * q)
        Pavg += WSH[s] * P
        qmean += WSH[s] * q
        if s == 4:
            qpeak = q
    spec = Pavg / qmean
    dp = (KPIPE * 220 * qpeak ** 1.85
          / BASE["d"] ** 5)
    puse = press - dp - 0.15
    ride = (BASE["V"] * (press - 6.15)
            / (1.013 * qpeak))
    sig = 0.06 * qpeak
    z = (BASE["capTot"] - qpeak) / sig
    phi = np.exp(-z ** 2 / 2) / math.sqrt(
        2 * math.pi)
    Phi = 0.5 * (1 + np.vectorize(
        math.erf)(z / math.sqrt(2)))
    deficit = sig * (phi - z * (1 - Phi))
    capex = p["kscale"] * BASE["capexBase"]
    heat = (0.55 * 0.45
            * (Pavg - 0.035 * qmean)
            * p["hours"] * 0.04 / 0.92)
    energy = Pavg * p["hours"] * p["elec"] - heat
    maint = (BASE["maintFrac"] * capex
             + BASE["polAnnual"])
    downtime = (deficit * p["hours"] * 2.2
                * p["pen"])
    annual = energy + maint + downtime
    oy = BASE["lifeH"] * p["life"] / p["hours"]
    rr = 1.07 ** (-oy)
    nrep = np.floor(14.999 / oy)
    rep = np.where(
        nrep > 0,
        BASE["overhaulTot"] * rr
        * (1 - rr ** nrep) / (1 - rr), 0.0)
    npv = capex + ANN * annual + rep
    feas = ((BASE["capTot"] >= qpeak)
            & (puse >= p["pmin"])
            & (ride >= 0.20)
            & (spec <= 7.5)).astype(float)
    return dict(qpeak=qpeak, qmean=qmean,
                Pavg=Pavg, spec=spec,
                puse=puse, ride=ride,
                deficit=deficit, capex=capex,
                npv=npv, annual=annual,
                energy=energy, maint=maint,
                downtime=downtime,
                margin=BASE["capTot"] - qpeak,
                dp=dp, qleak=qleak, artf=artf,
                oy=oy, feas=feas, heat=heat,
                capTot=BASE["capTot"])


def evaluate(des, par=None):
    sc = scenario(par or {})
    i = IDX[des]
    return {k: float(v[i])
            for k, v in sc.items()}


def search(par=None, obj=1, ride_min=0.20,
           spec_max=7.5, capex_max=1e18,
           npv_max=1e18, ti=0, pi=0,
           def_max=1e9, n1=False, pr_min=0):
    par = par or {}
    sc = scenario(par)
    pmin = par.get("pmin", PAR0["pmin"])
    viol = ((BASE["capTot"] < sc["qpeak"])
            | (sc["puse"] < pmin)
            | (sc["ride"] < ride_min)
            | (sc["spec"] > spec_max)
            | (sc["capex"] > capex_max)
            | (sc["npv"] > npv_max)
            | (sc["deficit"] > def_max))
    if ti:
        viol = viol | np.array(
            [d[0] != ti for d in DESIGNS])
    if pi:
        viol = viol | np.array(
            [d[5] != pi for d in DESIGNS])
    if n1:
        viol = viol | (
            BASE["capTot"] - BASE["capUnit"]
            < sc["qpeak"])
    if pr_min:
        viol = viol | np.array(
            [d[2] < pr_min for d in DESIGNS])
    if obj == 1:
        score = -sc["npv"]
    elif obj == 2:
        score = -sc["capex"]
    else:
        score = sc["margin"]
    ix = int(np.argmax(score - 1e15 * viol))
    return DESIGNS[ix], {
        k: float(v[ix])
        for k, v in sc.items()}


def design_row(des, ev):
    return [float(x) for x in des] + [
        ev["qpeak"], ev["Pavg"],
        ev["capex"], ev["npv"],
        ev["deficit"], ev["spec"]]


def simulate(des, leak=1.0, dscale=1.0,
             seed=985, minutes=43200):
    """Minute-by-minute operation:
    AR(1) log demand about the mean
    state, artificial demand and leaks
    at the actual header pressure,
    proportional generation control
    limited by installed capacity,
    receiver pressure dynamics."""
    rng = np.random.default_rng(seed)
    ti, nc, pr, rv, pd, pi = des
    t = TYP[ti - 1]
    cnt = NC[nc - 1]
    pset = PR[pr - 1]
    V = RV[rv - 1]
    d = PD[pd - 1]
    cap = cnt * t[0]
    prated = (t[0] * t[1]
              * ((pset + 1.013) / 8.513)
              ** 0.286)
    mean_mult = sum(m * w for m, w
                    in zip(MULT, WSH))
    rho = 0.92
    sig_log = 0.22
    x = 0.0
    press = pset
    powers = np.empty(minutes)
    presses = np.empty(minutes)
    puses = np.empty(minutes)
    qgens = np.empty(minutes)
    qdems = np.empty(minutes)
    for m in range(minutes):
        x = (rho * x + sig_log
             * math.sqrt(1 - rho ** 2)
             * rng.standard_normal())
        mult = mean_mult * math.exp(
            x - sig_log ** 2 / 2)
        artf = (0.65 + 0.35
                * (press + 1.013) / 7.013)
        qleak = (POL[pi - 1][0] * leak
                 * (press + 1.013) / 8.013)
        qdem = Q0 * mult * dscale * artf + qleak
        # proportional control, 2-minute
        # pressure-correction time
        qgen = qdem + (pset - press) * V \
            / 1.013 / 2.0
        qgen = min(cap, max(0.0, qgen))
        press = press + (qgen - qdem) \
            * 1.013 / V
        press = min(press, pset + 0.35)
        f = qgen / cap
        power = (cnt * prated
                 * (t[4] + t[5] * f
                    + t[6] * f * f)
                 + 0.035 * qgen)
        dp = (KPIPE * 220 * qdem ** 1.85
              / d ** 5)
        powers[m] = power
        presses[m] = press
        puses[m] = press - dp - 0.15
        qgens[m] = qgen
        qdems[m] = qdem
    return dict(
        mean_P=float(powers.mean()),
        energy_day=float(powers.mean() * 24),
        mean_press=float(presses.mean()),
        frac_below=float((puses < 6.0).mean()),
        p1_press=float(np.percentile(
            presses, 1)),
        mean_qgen=float(qgens.mean()),
        mean_qdem=float(qdems.mean()),
        frac_cap=float(
            (qgens >= cap - 1e-9).mean()))


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "compair985.m")) as fh:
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
    check_row([5, 4, 6, 4, 4, 3,
               len(DESIGNS),
               int(feas0.sum()), Q0,
               HOURS0, ANN, 15, 0.07, 6.0,
               7.5, 0.20, 0.35, 220],
              exact_pos=set(range(18))
              - {10, 12, 13, 15, 16})

    # ---- (A) designs ----
    modes = {}
    for mode in range(1, 8):
        par, kw = {}, {}
        if mode == 2:
            kw["obj"] = 2
        if mode == 3:
            kw = dict(obj=3,
                      capex_max=300000)
        if mode == 4:
            kw = dict(ride_min=0.40, n1=True)
        if mode == 5:
            par = dict(pen=0.0)
        if mode == 6:
            par = dict(leak=1.6)
        if mode == 7:
            par = dict(dscale=1.25)
        des, ev = search(par, **kw)
        modes[mode] = (des, ev)
        check_row([mode]
                  + design_row(des, ev),
                  exact_pos=set(range(7)))
    des_ch, ch = modes[1]
    pairs = [(0.9, 0.27), (1.1, 0.09),
             (1.25, 0.27), (0.8, 0.09)]
    for ds, el in pairs:
        des, ev = search(
            dict(dscale=ds, elec=el))
        check_row([ds, el]
                  + [float(x) for x in des]
                  + [ev["qpeak"], ev["capex"],
                     ev["npv"],
                     ev["deficit"]],
                  exact_pos=set(range(2, 8)))

    # ---- (B) ladders ----
    lad_defs = [
        ("dscale", [0.8, 0.9, 1, 1.1, 1.25]),
        ("elec", [0, 0.09, 0.18, 0.27,
                  0.36]),
        ("hours", [3000, 4500, 6000,
                   7500, 9000]),
        ("leak", [0.5, 0.75, 1, 1.5, 2]),
        ("pmin", [5.5, 5.75, 6, 6.25, 6.5]),
        ("pen", [0, 0.5, 1, 2, 3]),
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
                + [ev["qpeak"], ev["capex"],
                   ev["npv"],
                   ev["deficit"]],
                exact_pos=set(range(1, 7)))

    # ---- (C) rivals ----
    rule_des = (2, 3, 3, 2, 2, 1)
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
                kw["ti"] = 1
            if kind == 4:
                kw["ti"] = 2
            if kind == 5:
                kw["ti"] = 4
            if kind == 6:
                kw = dict(ti=5, spec_max=1e9)
            if kind == 7:
                kw["pi"] = 1
            if kind == 8:
                kw["pr_min"] = 4
            des, ev = search(**kw)
        rivals[kind] = (des, ev)
        check_row([kind]
                  + design_row(des, ev),
                  exact_pos=set(range(7)))

    # ---- (D) tables ----
    for ti in range(1, 6):
        t = TYP[ti - 1]
        check_row([ti, t[0], t[1],
                   t[0] * t[1], t[2], t[3],
                   t[4], t[5], t[6], t[7]],
                  exact_pos={0, 1, 4, 5})
    for pr in range(1, 7):
        p = PR[pr - 1]
        check_row([pr, p,
                   0.65 + 0.35 * (p + 1.013)
                   / 7.013,
                   (p + 1.013) / 8.013,
                   ((p + 1.013) / 8.513)
                   ** 0.286],
                  exact_pos={0})
    for rv in range(1, 5):
        check_row([rv, RV[rv - 1],
                   RV[rv - 1] * 1400,
                   RV[rv - 1] / 1.013],
                  exact_pos={0, 1, 2})
    for pd in range(1, 5):
        check_row([pd, PD[pd - 1],
                   PDC[pd - 1],
                   KPIPE * 220 * 40 ** 1.85
                   / PD[pd - 1] ** 5],
                  exact_pos={0, 1, 2})
    press_ch = PR[des_ch[2] - 1]
    for pi in range(1, 4):
        check_row([pi, POL[pi - 1][0],
                   POL[pi - 1][1],
                   POL[pi - 1][2],
                   POL[pi - 1][0]
                   * (press_ch + 1.013)
                   / 8.013],
                  exact_pos={0, 2, 3})
    for s in range(5):
        check_row([s + 1, MULT[s], WSH[s],
                   Q0 * MULT[s]],
                  exact_pos={0})
    check_row([Q0, HOURS0, ANN, 6.0, 7.5,
               0.20, 0.35, 220,
               sum(m * w for m, w
                   in zip(MULT, WSH)),
               KPIPE],
              exact_pos={0, 1, 7})

    # ---- (E) chosen summary ----
    check_row([ch["qpeak"], ch["qmean"],
               ch["Pavg"], ch["spec"],
               ch["puse"], ch["ride"],
               ch["deficit"], ch["capex"],
               ch["npv"], ch["annual"],
               ch["Pavg"] * HOURS0,
               ch["capTot"], ch["margin"],
               ch["dp"], ch["qleak"]])
    ti_ch, pi_ch = des_ch[0], des_ch[5]
    n_ch = NC[des_ch[1] - 1]
    check_row([n_ch * (TYP[ti_ch - 1][2]
                       + TYP[ti_ch - 1][8]),
               RV[des_ch[3] - 1] * 1400,
               220 * PDC[des_ch[4] - 1],
               POL[pi_ch - 1][1], 9000],
              exact_pos=set(range(5)))
    check_row([ch["energy"], ch["heat"],
               ch["maint"], ch["downtime"]])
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
            cost += n_ch * TYP[ti_ch - 1][9]
        dsc = cost * 1.07 ** (-yr)
        cum += dsc
        check_row([yr, cost, dsc, cum],
                  exact_pos={0})
    sens_cases = [dict(elec=0.36),
                  dict(hours=8000.0),
                  dict(leak=1.8),
                  dict(dscale=1.15),
                  dict(kscale=1.4),
                  dict(pen=3.0),
                  dict(life=0.6),
                  dict(pmin=6.5)]
    for cs, par in enumerate(sens_cases, 1):
        ev = evaluate(des_ch, par)
        check_row([cs, ev["qpeak"],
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
            d[4] -= 1
        elif id_ == 11:
            d[4] += 1
        elif id_ == 12:
            d[5] -= 1
        tog_defs.append(tuple(d))
    lims = [(1, 5), (1, 4), (1, 6),
            (1, 4), (1, 4), (1, 3)]
    toggles = {}
    for id_, d in enumerate(tog_defs, 1):
        valid = all(lo <= v <= hi for v,
                    (lo, hi) in zip(d, lims))
        if valid:
            ev = evaluate(d)
            toggles[id_] = (d, ev)
            check_row([id_, ev["feas"]]
                      + [float(x) for x in d]
                      + [ev["qpeak"], ev["npv"],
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
        check_row([cs, ev_ch["qpeak"],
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
                     ev["qpeak"],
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
               ch["npv"], ch["qpeak"],
               ch["deficit"]],
              exact_pos={0, 1, 2, 3})
    check_row([float(feas_npv.min()),
               float(feas_npv.max()),
               float(sc0["qpeak"][feas0].min()),
               float(sc0["qpeak"][feas0].max()),
               float(sc0["capex"][feas0].min()),
               float(BASE["capTot"].max()),
               float(sc0["spec"][feas0].min())],
              exact_pos={5})

    # ---- (J) budget curve ----
    budgets = {}
    for bud in (200000, 240000, 280000,
                320000, 380000, 450000):
        des, ev = search(obj=3,
                         capex_max=bud)
        budgets[bud] = (des, ev)
        check_row([bud]
                  + [float(x) for x in des]
                  + [ev["capex"], ev["npv"],
                     ev["qpeak"],
                     ev["deficit"]],
                  exact_pos=set(range(7)))

    assert cursor == len(printed), (
        cursor, len(printed))

    # ---- ordering assertions, read
    # off the recomputed numbers ----
    assert_check(ch["feas"] == 1,
                 "chosen feasible")
    assert_check(ch["puse"] >= 6.0,
                 "chosen use pressure")
    assert_check(ch["ride"] >= 0.20,
                 "chosen ride-through")
    assert_check(ch["spec"] <= 7.5,
                 "chosen specific energy")
    assert_check(ch["capTot"] >= ch["qpeak"],
                 "chosen capacity")
    for kind in (1, 2, 3, 4, 5, 6, 7, 8):
        assert_check(
            rivals[kind][1]["npv"]
            > ch["npv"],
            f"rival {kind} dearer")
    assert_check(
        rivals[1][1]["feas"] == 0,
        "rule of thumb infeasible")
    assert_check(
        rivals[6][1]["spec"] > 7.5,
        "legacy breaks spec cap")
    assert_check(
        modes[2][1]["capex"] < ch["capex"],
        "min capital cheaper")
    assert_check(
        modes[3][1]["margin"] > ch["margin"],
        "budget buys margin")
    assert_check(
        modes[4][1]["npv"] > ch["npv"],
        "strict costs more")
    assert_check(
        modes[7][1]["qpeak"] > ch["qpeak"],
        "growth raises peak")
    # ladders monotone in NPV where the
    # physics forces it
    for name in ("dscale", "elec",
                 "hours", "leak", "pmin",
                 "pen"):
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
            # chosen breaks a hard
            # constraint under this case;
            # the redesign must restore it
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
    margs = [budgets[b][1]["margin"]
             for b in sorted(budgets)]
    assert_check(
        all(b >= a - 1e-9 for a, b
            in zip(margs, margs[1:])),
        "budget margin monotone")

    # ---- simulation of the labelled
    # approximations ----
    sim_ch = simulate(des_ch)
    sim_rot = simulate(rule_des)
    sim_noleak = simulate(rivals[7][0])
    sim_highp = simulate(rivals[8][0])
    sim_leak = simulate(des_ch, leak=1.8)
    sim_grow = simulate(des_ch, dscale=1.15)
    sims = dict(chosen=sim_ch, rot=sim_rot,
                noleak=sim_noleak,
                highp=sim_highp,
                leak18=sim_leak,
                grow15=sim_grow)
    for name, s in sims.items():
        assert_check(s["mean_P"] > 0,
                     f"sim {name} power")
        assert_check(
            abs(s["mean_qgen"]
                - s["mean_qdem"])
            < 0.05 * s["mean_qdem"],
            f"sim {name} air balance")
        assert_check(
            0 <= s["frac_below"] <= 1,
            f"sim {name} frac range")
    assert_check(
        sim_rot["mean_P"] > sim_ch["mean_P"],
        "sim ROT uses more power")
    assert_check(
        sim_noleak["mean_P"]
        > sim_ch["mean_P"],
        "sim no leak programme dearer")
    assert_check(
        sim_highp["mean_P"]
        > sim_ch["mean_P"],
        "sim high setpoint dearer")
    assert_check(
        sim_leak["mean_P"] > sim_ch["mean_P"],
        "sim leak growth dearer")
    assert_check(
        sim_grow["mean_P"] > sim_ch["mean_P"],
        "sim demand growth dearer")
    # the rule of thumb buys slightly
    # fewer below-6-bar minutes with a
    # higher setpoint and more capacity,
    # at far higher power
    assert_check(
        sim_rot["frac_below"]
        < sim_ch["frac_below"],
        "sim ROT sags below 6 bar less")
    assert_check(
        sim_rot["mean_P"]
        > 1.3 * sim_ch["mean_P"],
        "sim ROT power premium over 30%")
    assert_check(
        sim_highp["frac_below"]
        > sim_ch["frac_below"],
        "sim high setpoint sags more")
    assert_check(
        sim_grow["frac_below"]
        >= sim_ch["frac_below"],
        "sim growth sags no less")
    assert_check(
        sim_leak["frac_below"]
        >= sim_ch["frac_below"],
        "sim leak growth sags no less")
    assert_check(
        abs(sim_ch["mean_press"]
            - press_ch) < 0.5,
        "sim chosen holds setpoint")
    # analytic mean power vs simulated:
    # same order, labelled tolerance
    assert_check(
        abs(sim_ch["mean_P"] - ch["Pavg"])
        < 0.25 * ch["Pavg"],
        "sim mean power near analytic")

    print(f"PASS {checks}/{checks}")
    print("chosen", des_ch,
          "capex", round(ch["capex"]),
          "npv", round(ch["npv"]),
          "qpeak", round(ch["qpeak"], 2),
          "Pavg", round(ch["Pavg"], 1),
          "spec", round(ch["spec"], 3),
          "puse", round(ch["puse"], 3),
          "ride", round(ch["ride"], 3),
          "deficit", round(ch["deficit"], 4))
    for name, s in sims.items():
        print("sim", name,
              "meanP", round(s["mean_P"], 1),
              "fracBelow6",
              round(s["frac_below"], 4),
              "meanPress",
              round(s["mean_press"], 3),
              "p1", round(s["p1_press"], 3),
              "fracCap",
              round(s["frac_cap"], 4))


if __name__ == "__main__":
    main()
