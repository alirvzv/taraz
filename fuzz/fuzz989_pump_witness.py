#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for
pump989.m (industrial pumping-
system design, step 989).

The facilities thread already held
slotting, ASRS, picking,
cross-docking, hoist scheduling,
AGV, belt conveyor, elevator
traffic, industrial lighting and
compressed-air design, NIOSH
lifting, noise dose and WBGT, but
no pumping-system design.  This
step builds the DOE Pumping System
Sourcebook / Hydraulic Institute
model (system curve static head
plus Darcy-Weisbach friction with
Haaland friction factor, parabolic
pump curve through the BEP with
shutoff ratio 1.25, affinity-law
VFD speed, efficiency parabola in
homologous flow ratio, NPSHa from
atmospheric and 55 C vapour-
pressure heads plus tank elevation
minus suction loss, NPSHr quadratic
in flow, closed-form capacity flow,
normal unmet-flow loss function)
on a synthetic process-water duty
of 420 m3/h mean over five demand
states, and enumerates 3840 designs
exactly (pump type x unit count x
control x main diameter x tank
elevation x monitoring programme).

The .m script precomputes a metric
matrix and answers every scenario
by vectorised coefficient
arithmetic.  This witness does NOT
trust that code: it rebuilds each
design from first principles per
scenario (Haaland coefficients,
state-by-state duty head, speed,
efficiency and wire power with
staging search, capacity flow,
NPSH margin, velocity, specific
energy, unmet-flow loss function,
failure and downtime charges,
overhaul NPV), re-runs every
design search, ladder, rival,
toggle, robustness redesign,
top-ten and budget point in
enumeration order, and then
measures the labelled approximations
by seeded minute-by-minute
simulation of stochastic AR(1)
demand, control and staging law,
capacity-limited delivery and
cavitation minutes: the chosen
design, the rule-of-thumb rival,
the no-programme rival, the
differential-pressure rival, and
the chosen design under fouling
growth and demand growth.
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

Q0 = 420.0
HOURS0 = 6000.0
ANN = (1 - 1.07 ** -15) / 0.07
NC = [1, 2, 3, 4]
PD = [0.20, 0.25, 0.30, 0.35]
PDC = [140, 180, 230, 290]
ZV = [-2, 0, 2, 4]
ZC = [0, 6000, 14000, 24000]
MULT = [0.45, 0.70, 1.00, 1.20, 1.40]
WSH = [0.15, 0.25, 0.32, 0.18, 0.10]
RHO, G, NU, EPS = 986.0, 9.81, 0.51e-6, 4.5e-5


def darcy_k(diam, length, kminor):
    """Darcy-Weisbach K in H = K Q^2
    (Q in m3/h), Haaland friction at
    mean flow; returns (K, f)."""
    area = math.pi * diam * diam / 4
    vel = Q0 / (3600 * area)
    re = vel * diam / NU
    f = (-1.8 * math.log10(
        (EPS / diam / 3.7) ** 1.11
        + 6.9 / re)) ** -2
    k = ((f * length / diam + kminor)
         / (2 * G * (3600 * area) ** 2))
    return k, f


KP, FP = zip(*[darcy_k(d, 450, 8)
               for d in PD])
KS, _fs = darcy_k(0.30, 30, 4)
# Qbep, Hbep, etaBep, npshBep, cost,
# life, ccurve, maintFrac, install,
# overhaul, motor
TYP = [
    (220, 38, 0.78, 4.5, 18000, 60000,
     0.55, 0.030, 4000, 6000, 0.93),
    (240, 40, 0.84, 4.0, 26000, 70000,
     0.45, 0.028, 4500, 7500, 0.945),
    (450, 42, 0.86, 5.5, 42000, 80000,
     0.40, 0.026, 7000, 12000, 0.95),
    (160, 55, 0.72, 3.5, 24000, 65000,
     0.65, 0.034, 4000, 8000, 0.92),
    (200, 36, 0.62, 6.0, 11000, 40000,
     0.80, 0.050, 3000, 5000, 0.90),
]
# capex per unit, annual per unit
CTRL = [(0, 0), (6500, 300),
        (7500, 350), (9000, 450)]
# deg, failRate, capex, annual, lifefac
POL = [(0.94, 0.35, 0, 0, 0.8),
       (0.98, 0.18, 8000, 3500, 1.0),
       (1.0, 0.10, 18000, 7000, 1.15)]
PAR0 = dict(dscale=1.0, elec=0.18,
            hours=6000.0, kscale=1.0,
            foul=1.0, pen=1.0, life=1.0,
            hst=26.0)

DESIGNS = [(ti, nc, ci, pd, zi, pi)
           for ti in range(1, 6)
           for nc in range(1, 5)
           for ci in range(1, 5)
           for pd in range(1, 5)
           for zi in range(1, 5)
           for pi in range(1, 4)]
IDX = {d: i for i, d in enumerate(DESIGNS)}


def base_arrays():
    """Per-design constants, rebuilt
    design by design."""
    n = len(DESIGNS)
    a = {k: np.zeros(n) for k in
         ("n", "ci", "Qb", "H0", "acoef",
          "etaB", "npshB", "ccurve",
          "motor", "capexBase",
          "maintFrac", "lifeH",
          "overhaulTot", "deg",
          "failRate", "polAnnual",
          "lifefac", "Kpipe", "z",
          "ctrlAnnualTot", "pdiam")}
    for i, (ti, nc, ci, pd, zi, pi) \
            in enumerate(DESIGNS):
        t = TYP[ti - 1]
        cnt = NC[nc - 1]
        h0 = 1.25 * t[1]
        a["n"][i] = cnt
        a["ci"][i] = ci
        a["Qb"][i] = t[0]
        a["H0"][i] = h0
        a["acoef"][i] = (h0 - t[1]) / t[0] ** 2
        a["etaB"][i] = t[2]
        a["npshB"][i] = t[3]
        a["ccurve"][i] = t[6]
        a["motor"][i] = t[10]
        a["capexBase"][i] = (
            cnt * (t[4] + t[8]
                   + CTRL[ci - 1][0])
            + 450 * PDC[pd - 1] + ZC[zi - 1]
            + POL[pi - 1][2] + 7000)
        a["maintFrac"][i] = t[7]
        a["lifeH"][i] = t[5]
        a["overhaulTot"][i] = cnt * t[9]
        a["deg"][i] = POL[pi - 1][0]
        a["failRate"][i] = POL[pi - 1][1]
        a["polAnnual"][i] = POL[pi - 1][3]
        a["lifefac"][i] = POL[pi - 1][4]
        a["Kpipe"][i] = KP[pd - 1]
        a["z"][i] = ZV[zi - 1]
        a["ctrlAnnualTot"][i] = (
            cnt * CTRL[ci - 1][1])
        a["pdiam"][i] = PD[pd - 1]
    return a


BASE = base_arrays()


def scenario(par):
    """All-design metrics under par,
    from the published formulas."""
    p = dict(PAR0)
    p.update(par)
    n = BASE["n"]
    ci = BASE["ci"]
    kpipe = BASE["Kpipe"] * p["foul"]
    margin_min = np.full(len(DESIGNS), 1e9)
    Pavg = np.zeros(len(DESIGNS))
    Qmean = np.zeros(len(DESIGNS))
    Qpeak = np.zeros(len(DESIGNS))
    HsysPk = np.zeros(len(DESIGNS))
    for s in range(5):
        Q = Q0 * MULT[s] * p["dscale"]
        Hsys = p["hst"] + kpipe * Q ** 2
        Ht = Hsys + 4 * (ci == 2)

        def power(running):
            q = Q / running
            sv = np.sqrt(np.maximum(
                Ht + BASE["acoef"] * q ** 2,
                0) / BASE["H0"])
            se = np.maximum(sv, 0.40)
            se = np.where(ci == 1, 1.0, se)
            H = (se ** 2 * BASE["H0"]
                 - BASE["acoef"] * q ** 2)
            x = q / (se * BASE["Qb"])
            eta = np.clip(
                BASE["etaB"] * BASE["deg"]
                * (1 - BASE["ccurve"]
                   * (x - 1) ** 2),
                0.15, 0.92)
            ed = np.where(
                ci == 1, 1.0,
                0.97 - 0.03 * (1 - se))
            return (RHO * G * (Q / 3600) * H
                    / (1000 * eta
                       * BASE["motor"] * ed)), sv

        P, _sv = power(n)
        # staging: best running count at
        # speed at most 1
        Pbest = np.full(len(DESIGNS), 1e18)
        rbest = n.copy()
        for r in range(1, 5):
            Pr, svr = power(float(r))
            valid = ((ci == 4) & (r <= n)
                     & (svr <= 1))
            upd = valid & (Pr < Pbest)
            rbest = np.where(upd, float(r),
                             rbest)
            Pbest = np.where(
                valid, np.minimum(Pbest, Pr),
                Pbest)
        P = np.where(
            ci == 4,
            np.where(Pbest < 1e17, Pbest, P),
            P)
        rrun = np.where(ci == 4, rbest, n)
        npsha_s = (101325 / (RHO * G)
                   - 15760 / (RHO * G)
                   + BASE["z"] - KS * Q ** 2)
        npshr_s = (BASE["npshB"]
                   * ((Q / rrun)
                      / BASE["Qb"]) ** 2)
        margin_min = np.minimum(
            margin_min, npsha_s / npshr_s)
        Pavg += WSH[s] * P
        Qmean += WSH[s] * Q
        if s == 4:
            Qpeak = np.full(len(DESIGNS), Q)
            HsysPk = Hsys
    spec = Pavg / Qmean
    xpk = (Qpeak / n) / BASE["Qb"]
    Qcap = np.sqrt(np.maximum(
        BASE["H0"] - p["hst"], 0)
        / (BASE["acoef"] / n ** 2 + kpipe))
    sig = 0.05 * Qpeak
    z = (Qcap - Qpeak) / sig
    phi = np.exp(-z ** 2 / 2) / math.sqrt(
        2 * math.pi)
    Phi = 0.5 * (1 + np.vectorize(
        math.erf)(z / math.sqrt(2)))
    deficit = sig * (phi - z * (1 - Phi))
    npsha = (101325 / (RHO * G)
             - 15760 / (RHO * G)
             + BASE["z"] - KS * Qpeak ** 2)
    npshr = BASE["npshB"] * xpk ** 2
    margin = margin_min
    vel = Qpeak / (3600 * math.pi
                   * BASE["pdiam"] ** 2 / 4)
    capex = p["kscale"] * BASE["capexBase"]
    energy = Pavg * p["hours"] * p["elec"]
    maint = (BASE["maintFrac"] * capex
             + BASE["polAnnual"]
             + BASE["ctrlAnnualTot"])
    failure = n * BASE["failRate"] * 9000 \
        * p["pen"]
    downtime = (deficit * p["hours"] * 1.8
                * p["pen"])
    annual = energy + maint + failure \
        + downtime
    oy = (BASE["lifeH"] * BASE["lifefac"]
          * p["life"] / p["hours"])
    rr = 1.07 ** (-oy)
    nrep = np.floor(14.999 / oy)
    rep = np.where(
        nrep > 0,
        BASE["overhaulTot"] * rr
        * (1 - rr ** nrep) / (1 - rr), 0.0)
    npv = capex + ANN * annual + rep
    feas = ((Qcap >= Qpeak)
            & (margin >= 1.35)
            & (xpk <= 1.20) & (xpk >= 0.50)
            & (spec <= 0.14)
            & (vel <= 3.2)).astype(float)
    return dict(Qpeak=Qpeak, Qmean=Qmean,
                Pavg=Pavg, spec=spec,
                margin=margin, xpk=xpk,
                deficit=deficit,
                capex=capex, npv=npv,
                annual=annual, energy=energy,
                maint=maint, failure=failure,
                downtime=downtime, Qcap=Qcap,
                HsysPk=HsysPk, npsha=npsha,
                npshr=npshr, oy=oy,
                feas=feas, vel=vel)


def evaluate(des, par=None):
    sc = scenario(par or {})
    i = IDX[des]
    return {k: float(v[i])
            for k, v in sc.items()}


def search(par=None, obj=1, margin_min=1.35,
           spec_max=0.14, capex_max=1e18,
           npv_max=1e18, ti=0, pi=0,
           def_max=1e9, strict=False, ci=0,
           pd_max=0, vel_max=3.2):
    par = par or {}
    sc = scenario(par)
    p = dict(PAR0)
    p.update(par)
    viol = ((sc["Qcap"] < sc["Qpeak"])
            | (sc["margin"] < margin_min)
            | (sc["xpk"] > 1.20)
            | (sc["xpk"] < 0.50)
            | (sc["spec"] > spec_max)
            | (sc["vel"] > vel_max)
            | (sc["capex"] > capex_max)
            | (sc["npv"] > npv_max)
            | (sc["deficit"] > def_max))
    if ti:
        viol = viol | np.array(
            [d[0] != ti for d in DESIGNS])
    if pi:
        viol = viol | np.array(
            [d[5] != pi for d in DESIGNS])
    if ci:
        viol = viol | np.array(
            [d[2] != ci for d in DESIGNS])
    if pd_max:
        viol = viol | np.array(
            [d[3] > pd_max for d in DESIGNS])
    if strict:
        n = BASE["n"]
        qcap1 = np.sqrt(np.maximum(
            BASE["H0"] - p["hst"], 0)
            / (BASE["acoef"]
               / np.maximum(n - 1, 1) ** 2
               + BASE["Kpipe"] * p["foul"]))
        viol = (viol | (n < 2)
                | (qcap1 < sc["Qpeak"])
                | (sc["xpk"] * n
                   / np.maximum(n - 1, 1)
                   > 1.20))
    if obj == 1:
        score = -sc["npv"]
    elif obj == 2:
        score = -sc["capex"]
    else:
        score = sc["Qcap"] - sc["Qpeak"]
    ix = int(np.argmax(score - 1e15 * viol))
    return DESIGNS[ix], {
        k: float(v[ix])
        for k, v in sc.items()}


def design_row(des, ev):
    return [float(x) for x in des] + [
        ev["Qpeak"], ev["Pavg"],
        ev["capex"], ev["npv"],
        ev["deficit"], ev["spec"]]


def simulate(des, foul=1.0, dscale=1.0,
             seed=989, minutes=43200):
    """Minute-by-minute operation:
    AR(1) log demand about the mean
    state, control and staging law
    applied at the demanded flow,
    delivery limited by capacity
    flow, cavitation flagged when
    NPSHa falls below 1.1 NPSHr at
    the running-unit flow."""
    rng = np.random.default_rng(seed)
    ti, nc, ci, pd, zi, pi = des
    t = TYP[ti - 1]
    cnt = NC[nc - 1]
    Qb, Hb = t[0], t[1]
    H0 = 1.25 * Hb
    acoef = (H0 - Hb) / Qb ** 2
    kpipe = KP[pd - 1] * foul
    Qcap = math.sqrt(
        max(H0 - PAR0["hst"], 0)
        / (acoef / cnt ** 2 + kpipe))
    mean_mult = sum(m * w for m, w
                    in zip(MULT, WSH))
    rho = 0.92
    sig_log = 0.22
    x = 0.0
    powers = np.empty(minutes)
    qdels = np.empty(minutes)
    qdems = np.empty(minutes)
    speeds = np.empty(minutes)
    cav = np.zeros(minutes)
    short = np.zeros(minutes)

    def power_at(Q, running):
        Hsys = PAR0["hst"] + kpipe * Q ** 2
        Ht = Hsys + (4.0 if ci == 2 else 0.0)
        q = Q / running
        if ci == 1:
            se = 1.0
        else:
            sv = math.sqrt(max(
                Ht + acoef * q * q, 0) / H0)
            se = max(sv, 0.40)
        H = se * se * H0 - acoef * q * q
        xr = q / (se * Qb)
        eta = min(0.92, max(0.15,
                  t[2] * POL[pi - 1][0]
                  * (1 - t[6] * (xr - 1) ** 2)))
        ed = 1.0 if ci == 1 else \
            0.97 - 0.03 * (1 - se)
        pw = (RHO * G * (Q / 3600) * H
              / (1000 * eta * t[10] * ed))
        return pw, se, q

    for m in range(minutes):
        x = (rho * x + sig_log
             * math.sqrt(1 - rho ** 2)
             * rng.standard_normal())
        mult = mean_mult * math.exp(
            x - sig_log ** 2 / 2)
        qdem = Q0 * mult * dscale
        qdel = min(qdem, Qcap)
        if ci == 4:
            cands = []
            for r in range(1, cnt + 1):
                pw, se, q = power_at(qdel, r)
                if se <= 1.0:
                    cands.append((pw, se, q))
            if not cands:
                cands = [power_at(qdel, cnt)]
            pw, se, q = min(cands)
        else:
            pw, se, q = power_at(qdel, cnt)
        npsha = (101325 / (RHO * G)
                 - 15760 / (RHO * G)
                 + ZV[zi - 1]
                 - KS * qdel ** 2)
        npshr = t[3] * (q / Qb) ** 2
        powers[m] = pw
        qdels[m] = qdel
        qdems[m] = qdem
        speeds[m] = se
        cav[m] = 1.0 if npsha < 1.1 * npshr \
            else 0.0
        short[m] = 1.0 if qdem > Qcap else 0.0
    return dict(
        mean_P=float(powers.mean()),
        energy_day=float(powers.mean() * 24),
        mean_qdel=float(qdels.mean()),
        mean_qdem=float(qdems.mean()),
        mean_speed=float(speeds.mean()),
        frac_cav=float(cav.mean()),
        frac_short=float(short.mean()),
        p99_qdem=float(np.percentile(
            qdems, 99)))


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "pump989.m")) as fh:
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
    check_row([5, 4, 4, 4, 4, 3,
               len(DESIGNS),
               int(feas0.sum()), Q0,
               HOURS0, ANN, 15, 0.07, 26,
               0.14, 1.35, 450, 55],
              exact_pos=set(range(18))
              - {10, 12, 14, 15})

    # ---- (A) designs ----
    modes = {}
    for mode in range(1, 8):
        par, kw = {}, {}
        if mode == 2:
            kw["obj"] = 2
        if mode == 3:
            kw = dict(obj=3,
                      capex_max=280000)
        if mode == 4:
            kw = dict(margin_min=1.80,
                      strict=True)
        if mode == 5:
            par = dict(pen=0.0)
        if mode == 6:
            par = dict(foul=1.6)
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
                  + [ev["Qpeak"], ev["capex"],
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
        ("foul", [0.7, 1, 1.3, 1.6, 2]),
        ("hst", [20, 23, 26, 29, 32]),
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
                + [ev["Qpeak"], ev["capex"],
                   ev["npv"],
                   ev["deficit"]],
                exact_pos=set(range(1, 7)))

    # ---- (C) rivals ----
    rule_des = (3, 2, 1, 3, 2, 1)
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
                kw = dict(ci=1, spec_max=1e9)
            if kind == 4:
                kw["ti"] = 1
            if kind == 5:
                kw = dict(ti=5, spec_max=1e9)
            if kind == 6:
                kw["pi"] = 1
            if kind == 7:
                kw["ci"] = 2
            if kind == 8:
                kw = dict(pd_max=2,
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
                   t[3], t[4], t[5], t[6],
                   t[7], t[10]],
                  exact_pos={0, 1, 2, 5})
    for ci in range(1, 5):
        check_row([ci, CTRL[ci - 1][0],
                   CTRL[ci - 1][1],
                   4.0 if ci == 2 else 0.0,
                   1.0 if ci == 4 else 0.0],
                  exact_pos=set(range(5)))
    for pd in range(1, 5):
        check_row([pd, PD[pd - 1],
                   PDC[pd - 1], KP[pd - 1],
                   FP[pd - 1],
                   Q0 * 1.4 / (3600 * math.pi
                               * PD[pd - 1] ** 2
                               / 4)],
                  exact_pos={0, 2})
    for zi in range(1, 5):
        check_row([zi, ZV[zi - 1],
                   ZC[zi - 1],
                   101325 / (RHO * G)
                   - 15760 / (RHO * G)
                   + ZV[zi - 1]
                   - KS * (Q0 * 1.4) ** 2],
                  exact_pos={0, 1, 2})
    for pi in range(1, 4):
        check_row([pi, POL[pi - 1][0],
                   POL[pi - 1][1],
                   POL[pi - 1][2],
                   POL[pi - 1][3],
                   POL[pi - 1][4]],
                  exact_pos={0, 2, 3})
    for s in range(5):
        check_row([s + 1, MULT[s], WSH[s],
                   Q0 * MULT[s]],
                  exact_pos={0})
    check_row([Q0, HOURS0, ANN, 26, 0.14,
               1.35, 450,
               sum(m * w for m, w
                   in zip(MULT, WSH)),
               KS, 3.2],
              exact_pos={0, 1, 3, 6})

    # ---- (E) chosen summary ----
    check_row([ch["Qpeak"], ch["Qmean"],
               ch["Pavg"], ch["spec"],
               ch["margin"], ch["xpk"],
               ch["deficit"], ch["capex"],
               ch["npv"], ch["annual"],
               ch["Pavg"] * HOURS0,
               ch["Qcap"], ch["HsysPk"],
               ch["npsha"], ch["npshr"]])
    ti_ch, ci_ch, pi_ch = (des_ch[0],
                           des_ch[2],
                           des_ch[5])
    n_ch = NC[des_ch[1] - 1]
    check_row([n_ch * (TYP[ti_ch - 1][4]
                       + TYP[ti_ch - 1][8]
                       + CTRL[ci_ch - 1][0]),
               450 * PDC[des_ch[3] - 1],
               ZC[des_ch[4] - 1],
               POL[pi_ch - 1][2], 7000],
              exact_pos=set(range(5)))
    check_row([ch["energy"], ch["maint"],
               ch["failure"],
               ch["downtime"]])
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
                  dict(foul=1.8),
                  dict(dscale=1.15),
                  dict(kscale=1.4),
                  dict(pen=3.0),
                  dict(life=0.6),
                  dict(hst=32.0)]
    for cs, par in enumerate(sens_cases, 1):
        ev = evaluate(des_ch, par)
        check_row([cs, ev["Qpeak"],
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
            d[3] -= 1
        elif id_ == 9:
            d[3] += 1
        elif id_ == 10:
            d[4] += 1
        elif id_ == 11:
            d[5] -= 1
        elif id_ == 12:
            d[5] += 1
        tog_defs.append(tuple(d))
    lims = [(1, 5), (1, 4), (1, 4),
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
                      + [ev["Qpeak"], ev["npv"],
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
        check_row([cs, ev_ch["Qpeak"],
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
                     ev["Qpeak"],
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
               ch["npv"], ch["Qpeak"],
               ch["deficit"]],
              exact_pos={0, 1, 2, 3})
    check_row([float(feas_npv.min()),
               float(feas_npv.max()),
               float(sc0["Qpeak"][feas0].min()),
               float(sc0["Qpeak"][feas0].max()),
               float(sc0["capex"][feas0].min()),
               float(sc0["Qcap"].max()),
               float(sc0["spec"][feas0].min())])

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
                     ev["Qpeak"],
                     ev["deficit"]],
                  exact_pos=set(range(7)))

    assert cursor == len(printed), (
        cursor, len(printed))

    # ---- ordering assertions, read
    # off the recomputed numbers ----
    assert_check(ch["feas"] == 1,
                 "chosen feasible")
    assert_check(ch["margin"] >= 1.35,
                 "chosen NPSH margin")
    assert_check(0.50 <= ch["xpk"] <= 1.20,
                 "chosen peak in POR band")
    assert_check(ch["spec"] <= 0.14,
                 "chosen specific energy")
    assert_check(ch["Qcap"] >= ch["Qpeak"],
                 "chosen capacity")
    assert_check(ch["vel"] <= 3.2,
                 "chosen velocity")
    for kind in (1, 2, 3, 4, 5, 6, 7, 8):
        assert_check(
            rivals[kind][1]["npv"]
            > ch["npv"],
            f"rival {kind} dearer")
    assert_check(
        rivals[1][1]["feas"] == 0,
        "rule of thumb infeasible")
    assert_check(
        rivals[1][1]["spec"] > 0.14,
        "rule of thumb breaks spec cap")
    assert_check(
        rivals[3][1]["spec"] > 0.14,
        "throttle breaks spec cap")
    assert_check(
        rivals[5][1]["spec"] > 0.14,
        "legacy breaks spec cap")
    assert_check(
        rivals[8][1]["vel"] > 3.2,
        "small main breaks velocity cap")
    assert_check(
        modes[2][1]["capex"] < ch["capex"],
        "min capital cheaper")
    assert_check(
        modes[3][1]["Qcap"] - modes[3][1]["Qpeak"]
        > ch["Qcap"] - ch["Qpeak"],
        "budget buys capacity margin")
    assert_check(
        modes[4][1]["npv"] > ch["npv"],
        "strict costs more")
    assert_check(
        modes[7][1]["Qpeak"] > ch["Qpeak"],
        "growth raises peak")
    # ladders monotone in NPV where the
    # physics forces it
    for name in ("dscale", "elec",
                 "hours", "foul", "hst",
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
    margs = [budgets[b][1]["Qcap"]
             - budgets[b][1]["Qpeak"]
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
    sim_dp = simulate(rivals[7][0])
    sim_foul = simulate(des_ch, foul=1.8)
    sim_grow = simulate(des_ch,
                        dscale=1.15)
    sims = dict(chosen=sim_ch, rot=sim_rot,
                noprog=sim_noprog,
                dp=sim_dp,
                foul18=sim_foul,
                grow15=sim_grow)
    for name, s in sims.items():
        assert_check(s["mean_P"] > 0,
                     f"sim {name} power")
        assert_check(
            s["mean_qdel"]
            <= s["mean_qdem"] + 1e-9,
            f"sim {name} delivery bounded")
        assert_check(
            0 <= s["frac_cav"] <= 1,
            f"sim {name} cavitation range")
        assert_check(
            0 <= s["frac_short"] <= 1,
            f"sim {name} shortfall range")
    assert_check(
        sim_rot["mean_P"] > sim_ch["mean_P"],
        "sim ROT uses more power")
    assert_check(
        sim_noprog["mean_P"]
        > sim_ch["mean_P"],
        "sim no programme dearer")
    assert_check(
        sim_dp["mean_P"] > sim_ch["mean_P"],
        "sim DP control dearer")
    assert_check(
        sim_foul["mean_P"] > sim_ch["mean_P"],
        "sim fouling dearer")
    assert_check(
        sim_grow["mean_P"] > sim_ch["mean_P"],
        "sim demand growth dearer")
    assert_check(
        sim_rot["mean_P"]
        > 1.3 * sim_ch["mean_P"],
        "sim ROT power premium over 30%")
    assert_check(
        sim_ch["frac_cav"] == 0.0,
        "sim chosen never cavitates")
    assert_check(
        sim_grow["frac_short"]
        >= sim_ch["frac_short"],
        "sim growth shortfall no less")
    assert_check(
        sim_foul["frac_short"]
        >= sim_ch["frac_short"],
        "sim fouling shortfall no less")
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
          "Qpeak", round(ch["Qpeak"], 1),
          "Pavg", round(ch["Pavg"], 1),
          "spec", round(ch["spec"], 4),
          "margin", round(ch["margin"], 2),
          "xpk", round(ch["xpk"], 2),
          "Qcap", round(ch["Qcap"], 1),
          "deficit", round(ch["deficit"], 6))
    for name, s in sims.items():
        print("sim", name,
              "meanP", round(s["mean_P"], 1),
              "fracCav", round(s["frac_cav"], 4),
              "fracShort",
              round(s["frac_short"], 4),
              "meanSpeed",
              round(s["mean_speed"], 3),
              "p99Q", round(s["p99_qdem"], 1))


if __name__ == "__main__":
    main()
