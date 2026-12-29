#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for agv973.m
(AGV system design, step 973).

The materials-handling thread
already held warehouse slotting,
ASRS, order picking, cross-docking
and hoist scheduling, and an AGV
appeared only as the subject of a
design FMEA; none asks the system-
design question -- how many
vehicles, of what class, on what
guidepath, under what dispatch rule
and charging strategy, meet the
move demand at least whole-life
cost.  This step builds the Egbelu
and Tanchoco fleet-size model as
presented in Tompkins et al.,
Facilities Planning (expected loaded
and empty travel from the flow and
distance matrices, congestion factor
1 + beta*(N-1), utilisation
rho = Lambda*Tcycle/(3600*N*A*E),
Erlang-C waiting, battery-limited
end-of-shift charging availability)
on a synthetic eight-station loop
with Lambda = 77 moves/h and
enumerates 972 designs exactly
(fleet x vehicle class x guidepath
x dispatch x charging).

The .m script precomputes a metric
matrix and answers every scenario by
vectorised coefficient arithmetic.
This witness does NOT trust that
code: it rebuilds each design from
first principles per scenario
(guidepath distances including
Floyd-Warshall for the shortcut,
dispatch empty-travel expectations,
congestion, charging availability,
Erlang-C waiting by the Erlang-B
recursion, energy from vehicle-
kilometres, one-vehicle-out
outage), re-runs every design
search, ladder, rival, toggle,
robustness redesign, top-ten and
budget point in enumeration order,
and then measures the labelled
approximations by seeded simulation
of the unidirectional loop with
car-following (minimum gap, no
overtaking, lognormal load/unload):
home-return, nearest-idle and random
dispatch at base demand, home and
nearest at 20% more demand, and a
saturated-backlog run for gross
capacity.  The home-return empty-
travel formula assumes a vehicle is
always waiting at the nearest home
stand; the simulation is where that
assumption is priced.  Ordering
assertions are read off the
recomputed numbers: the chosen
design interior to both service
targets because delay cost buys the
headroom, the bidirectional twin a
near tie, the Egbelu-formula rival
infeasible and far dearer, cheaper
single toggles infeasible, and
demand-growth regret dwarfing the
price-input regrets.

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

SPOS = [0, 38, 82, 120, 168, 205, 252, 308]
XPOS = [0, 38, 82, 120, 120, 95, 48, 0]
YPOS = [0, 0, 0, 0, 48, 60, 60, 52]
PER = 360.0
F = [[0, 9, 0, 3, 0, 0, 0, 0],
     [0, 0, 8, 0, 2, 0, 0, 0],
     [1, 0, 0, 7, 0, 3, 0, 0],
     [1.5, 0, 0, 0, 7, 0, 2, 0],
     [0, 1, 0, 0, 0, 6, 0, 3],
     [0, 1.5, 0, 0, 0, 0, 6, 0],
     [2, 0, 0, 1, 0, 0, 0, 8],
     [4, 0, 1, 0, 0, 0, 0, 0]]
LAM = sum(sum(r) for r in F)
PPICK = [sum(F[i]) / LAM for i in range(8)]
QDROP = [sum(F[i][j] for i in range(8)) / LAM
         for j in range(8)]
CHORD = math.dist((XPOS[2], YPOS[2]),
                  (XPOS[6], YPOS[6]))
SPD = [0.8, 1.1, 1.5, 2.0]
VCAP = [42000, 58000, 82000, 118000]
VMAINT = [5200, 6800, 9200, 13400]
VLOAD = [70, 55, 45, 38]
VKWH = [0.35, 0.45, 0.58, 0.80]
VBATT = [10, 15, 20, 28]
VSTBY = [0.15, 0.20, 0.28, 0.40]
GLEN = [360.0, 360.0, 360.0 + CHORD]
GPM = [380, 500, 430]
GAISLE = [1.4, 2.0, 1.7]
GBETA = [0.014, 0.034, 0.020]
DMULT = [1.15, 0.70, 1.00]
HOMES = [0, 3, 5]
ANN = (1 - 1.07 ** -12) / 0.07
PAR0 = dict(dscale=1.0, vdelay=12.0, rent=60.0,
            kscale=1.0, elec=0.22,
            beta_scale=1.0, load_scale=1.0)

# enumeration order: N outermost,
# charging innermost; ci/g/di/ki are
# 1-based as printed by the script
DESIGNS = [(N, ci, g, di, ki)
           for N in range(2, 11)
           for ci in range(1, 5)
           for g in range(1, 4)
           for di in range(1, 4)
           for ki in range(1, 4)]


def distmat(g):
    d = [[0.0] * 8 for _ in range(8)]
    for i in range(8):
        for j in range(8):
            ds = (SPOS[j] - SPOS[i]) % PER
            d[i][j] = ds if g != 2 else min(
                ds, PER - ds)
    if g == 3:
        d[2][6] = min(d[2][6], CHORD)
        d[6][2] = min(d[6][2], CHORD)
        for kk in range(8):
            for i in range(8):
                for j in range(8):
                    if d[i][kk] + d[kk][j] < d[i][j]:
                        d[i][j] = d[i][kk] + d[kk][j]
    return d


DIST = {g: distmat(g) for g in (1, 2, 3)}
DL = {g: sum(F[i][j] * DIST[g][i][j]
             for i in range(8)
             for j in range(8)) / LAM
      for g in (1, 2, 3)}


def empty_dist(g, di, N):
    d = DIST[g]
    if di == 1:
        return sum(QDROP[a] * PPICK[b] * d[a][b]
                   for a in range(8)
                   for b in range(8))
    if di == 2:
        ret = sum(QDROP[b] * min(d[b][h]
                                 for h in HOMES)
                  for b in range(8))
        dsp = sum(PPICK[i] * min(d[h][i]
                                 for h in HOMES)
                  for i in range(8))
        return ret + dsp
    kk = math.ceil(0.35 * N)
    total = 0.0
    for i in range(8):
        prev, ei = 0.0, 0.0
        for v in sorted({d[a][i]
                         for a in range(8)}):
            prob_ge = sum(QDROP[a]
                          for a in range(8)
                          if d[a][i] >= v)
            ei += (v - prev) * prob_ge ** kk
            prev = v
        total += PPICK[i] * ei
    return total


DE = {(g, di, N): empty_dist(g, di, N)
      for g in (1, 2, 3) for di in (1, 2, 3)
      for N in range(2, 11)}


def erlang_wq(c, a, mu, lam):
    """Erlang-C mean wait seconds and
    delay probability; offered load
    capped at 0.999*c, wait at 7200."""
    aa = min(a, 0.999 * c)
    b = 1.0
    for kk in range(1, c + 1):
        b = aa * b / (kk + aa * b)
    prob = b / (1 - (aa / c) * (1 - b))
    wq = prob / (c * mu - lam * aa / a) * 3600
    return min(wq, 7200.0), prob


def evaluate(des, par=None):
    """Direct first-principles design
    evaluation under a scenario."""
    p = dict(PAR0)
    if par:
        p.update(par)
    N, ci, g, di, ki = des
    lam = LAM * p["dscale"]
    dL, dE = DL[g], DE[(g, di, N)]
    dist_sum = dL + dE
    cong = 1 + p["beta_scale"] * GBETA[g - 1] \
        * DMULT[di - 1] * (N - 1)
    tcyc = dist_sum / SPD[ci - 1] * cong \
        + VLOAD[ci - 1] * p["load_scale"]
    emove = dist_sum / 1000 * VKWH[ci - 1]
    usable = 0.8 * VBATT[ci - 1]

    def achg_of(nveh):
        if ki == 1:
            return 0.97
        if ki == 2:
            return 0.995
        return min(1.0, usable
                   / (lam * 16 / nveh * emove))

    achg = achg_of(N)
    A = 0.96 * achg
    rho = lam * tcyc / (3600 * N * A * 0.88)
    cap = lam / rho
    a_load = lam * tcyc / (3600 * A * 0.88)
    mu = 3600 * A * 0.88 / tcyc
    wq, prob = erlang_wq(N, a_load, mu, lam)
    # one vehicle out
    cong1 = 1 + p["beta_scale"] * GBETA[g - 1] \
        * DMULT[di - 1] * (N - 2)
    tcyc1 = dist_sum / SPD[ci - 1] * cong1 \
        + VLOAD[ci - 1] * p["load_scale"]
    A1 = 0.96 * achg_of(N - 1)
    rho1 = lam * tcyc1 / (3600 * (N - 1) * A1
                           * 0.88)
    a1 = lam * tcyc1 / (3600 * A1 * 0.88)
    mu1 = 3600 * A1 * 0.88 / tcyc1
    wq1, _ = erlang_wq(N - 1, a1, mu1, lam)
    # capital and annual cost
    disp_capex = [0, 18000,
                  35000 + 2500 * N][di - 1]
    disp_ann = [0, 600, 4200][di - 1]
    if ki == 1:
        nchg = (N + 2) // 3
        chg_capex, chg_ann = nchg * 14000, \
            nchg * 900
    elif ki == 2:
        chg_capex = 95000 + 6500 * N
        chg_ann = 6000 + 1100 * N
    else:
        chg_capex, chg_ann = 4500 * N, 350 * N
    guide_capex = GLEN[g - 1] * GPM[g - 1]
    capex = p["kscale"] * (
        N * VCAP[ci - 1] + guide_capex
        + disp_capex + chg_capex)
    moves_yr = lam * 16 * 250
    vehkm = moves_yr * dist_sum / 1000
    kwh_var = vehkm * VKWH[ci - 1]
    kwh_stby = N * VSTBY[ci - 1] * 16 * 250
    maint = N * VMAINT[ci - 1]
    sup = N * 11000
    rent_c = GLEN[g - 1] * GAISLE[g - 1] \
        * p["rent"]
    energy_c = (kwh_var + kwh_stby) * p["elec"]
    delay_c = moves_yr * wq / 3600 * p["vdelay"]
    annual = maint + sup + rent_c + energy_c \
        + delay_c + disp_ann + chg_ann
    npv = capex + ANN * annual
    return dict(des=des, dL=dL, dE=dE, cong=cong,
                tcyc=tcyc, rho=rho, wq=wq,
                cap=cap, capex=capex,
                annual=annual, npv=npv, A=A,
                achg=achg, rho1=rho1, wq1=wq1,
                cap1=lam / rho1, maint=maint,
                sup=sup, rent_c=rent_c,
                energy_c=energy_c,
                delay_c=delay_c,
                disp_ann=disp_ann,
                chg_ann=chg_ann, vehkm=vehkm,
                kwh_var=kwh_var,
                kwh_stby=kwh_stby,
                emove=emove, usable=usable,
                a_load=a_load, prob=prob,
                mu=mu, dist_sum=dist_sum)


def design_row(e):
    return list(e["des"]) + [
        e["dL"], e["dE"], e["tcyc"],
        e["rho"], e["wq"], e["cap"],
        e["capex"], e["npv"], e["A"]]


def search(par=None, obj=1, rho_max=0.85,
           wq_max=180.0, capex_max=math.inf,
           npv_max=math.inf, rho1_max=math.inf,
           g_req=0, di_req=0, ki_req=0):
    best, best_key = None, None
    for des in DESIGNS:
        e = evaluate(des, par)
        if e["rho"] > rho_max \
                or e["wq"] > wq_max \
                or e["capex"] > capex_max \
                or e["npv"] > npv_max \
                or e["rho1"] > rho1_max:
            continue
        if g_req and des[2] != g_req:
            continue
        if di_req and des[3] != di_req:
            continue
        if ki_req and des[4] != ki_req:
            continue
        key = {1: -e["npv"], 2: -e["capex"],
               3: -e["wq"], 4: e["cap"]}[obj]
        if best is None or key > best_key:
            best, best_key = e, key
    return best


# ---- loop simulation (witness only) ----
PAIRS = [(i, j) for i in range(8)
         for j in range(8) if F[i][j] > 0]
PAIR_P = np.array([F[i][j] for i, j in PAIRS],
                  dtype=float)
PAIR_P /= PAIR_P.sum()


def simulate(dispatch, lam=LAM, nveh=6,
             speed=1.5, load=22.5, seed=973,
             hours=6.0, warm=1.0,
             saturated=False, dt=0.5):
    """Unidirectional loop, car-following
    with 14 m minimum gap and no
    overtaking; load/unload at station
    spurs off the loop, lognormal with
    CV 0.25; home-return vehicles go
    home only when no request waits."""
    rng = np.random.default_rng(seed)
    # state: 0 idle, 1 to pickup,
    # 2 loading, 3 to drop, 4 unloading,
    # 5 returning home
    veh = [dict(pos=float(SPOS[HOMES[i % 3]]),
                state=0, timer=0.0, req=None,
                tgt=None, empty=0.0, ret=0.0)
           for i in range(nveh)]
    reqs = []   # arr, orig, dest, dispatch,
    # pickup, done, empty dist, return dist
    queue = []

    def cw(a, b):
        return (b - a) % PER

    def new_req(t):
        oi = rng.choice(len(PAIRS), p=PAIR_P)
        o, d = PAIRS[oi]
        reqs.append([t, o, d, None, None,
                     None, 0.0, 0.0])
        return len(reqs) - 1

    if saturated:
        for _ in range(300):
            queue.append(new_req(0.0))
        next_arr = math.inf
    else:
        next_arr = rng.exponential(3600 / lam)
    sig = math.sqrt(math.log(1 + 0.25 ** 2))
    busy = 0.0
    steps = int(hours * 3600 / dt)
    for step in range(steps):
        t = step * dt
        if not saturated:
            while next_arr <= t:
                queue.append(new_req(next_arr))
                next_arr += rng.exponential(
                    3600 / lam)
        while queue:
            idle = [i for i, v in enumerate(veh)
                    if v["state"] == 0]
            if not idle:
                break
            ri = queue[0]
            o = reqs[ri][1]
            if dispatch == "random":
                vi = int(rng.choice(idle))
            else:
                vi = min(idle, key=lambda i: (
                    cw(veh[i]["pos"], SPOS[o]),
                    i))
            v = veh[vi]
            v["state"] = 1
            v["req"] = ri
            v["tgt"] = o
            v["empty"] = 0.0
            reqs[ri][3] = t
            queue.pop(0)
            if saturated:
                queue.append(new_req(t))
        moving = [i for i, v in enumerate(veh)
                  if v["state"] in (1, 3, 5)]
        step_sz = {}
        for i in moving:
            v = veh[i]
            rem = cw(v["pos"], SPOS[v["tgt"]])
            gap = min([cw(v["pos"],
                          veh[j]["pos"])
                       for j in moving
                       if j != i] + [PER])
            allow = max(0.0, gap - 14.0) \
                if gap > 1e-9 else speed * dt
            step_sz[i] = min(speed * dt, rem,
                             allow)
        for i in moving:
            v = veh[i]
            d = step_sz[i]
            v["pos"] = (v["pos"] + d) % PER
            if v["state"] == 1:
                v["empty"] += d
            if v["state"] == 5:
                v["ret"] += d
            if cw(v["pos"], SPOS[v["tgt"]]) < 1e-9:
                if v["state"] == 1:
                    v["state"] = 2
                    v["timer"] = rng.lognormal(
                        math.log(load)
                        - sig ** 2 / 2, sig)
                    reqs[v["req"]][4] = t + dt
                    reqs[v["req"]][6] = v["empty"]
                elif v["state"] == 3:
                    v["state"] = 4
                    v["timer"] = rng.lognormal(
                        math.log(load)
                        - sig ** 2 / 2, sig)
                else:
                    v["state"] = 0
                    if v["req"] is not None:
                        reqs[v["req"]][7] = v["ret"]
        for v in veh:
            if v["state"] in (2, 4):
                v["timer"] -= dt
                if v["timer"] <= 0:
                    if v["state"] == 2:
                        v["state"] = 3
                        v["tgt"] = reqs[v["req"]][2]
                    else:
                        reqs[v["req"]][5] = t + dt
                        if dispatch == "home" \
                                and not queue:
                            h = min(
                                HOMES,
                                key=lambda h: cw(
                                    v["pos"],
                                    SPOS[h]))
                            v["state"] = 5
                            v["tgt"] = h
                            v["ret"] = 0.0
                        else:
                            v["state"] = 0
        if t >= warm * 3600:
            busy += sum(1 for v in veh
                        if v["state"] != 0) * dt
    done = [r for r in reqs
            if r[5] is not None
            and r[5] >= warm * 3600
            and r[0] >= warm * 3600]
    done_all = [r for r in reqs
                if r[5] is not None
                and r[5] >= warm * 3600]

    def mean(idx, sub=None):
        vals = [(r[idx] if sub is None
                 else r[idx] - r[sub])
                for r in done]
        return float(np.mean(vals)) if vals \
            else 0.0

    return dict(
        n=len(done),
        thr=len(done_all) / (hours - warm),
        wait=mean(3, 0), resp=mean(4, 0),
        empty=mean(6), ret=mean(7),
        cycle=mean(5, 3),
        busy=busy / ((hours - warm) * 3600
                     * nveh))


def main():
    with open(os.path.join(
            ROOT, "samples", "ie-course",
            "agv973.m")) as fh:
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
            if base[des]["rho"] <= 0.85
            and base[des]["wq"] <= 180]
    take_row([8, PER, LAM, len(DESIGNS),
              len(feas), ANN, 12, 0.07, 0.85,
              180, LAM * 16 * 250, 12, 60,
              CHORD],
             exact_cols=(0, 1, 2, 3, 4, 6,
                         9, 10, 11, 12))

    # (A) designs
    modes = {}
    mode_kw = {
        1: dict(),
        2: dict(obj=2),
        3: dict(obj=3, capex_max=900000),
        4: dict(obj=4, rho_max=9,
                wq_max=99999,
                npv_max=3200000),
        5: dict(par=dict(vdelay=0.0)),
        6: dict(rho_max=0.60, wq_max=15),
        7: dict(rho1_max=0.75),
        8: dict(par=dict(dscale=1.25)),
    }
    for mode in range(1, 9):
        e = search(**mode_kw[mode])
        modes[mode] = e
        take_row([mode] + design_row(e),
                 exact_cols=tuple(range(6)))
    ch = modes[1]
    des_ch = ch["des"]

    pairs = {}
    for dscale, vdelay in ((0.85, 20),
                           (1.15, 5),
                           (1.3, 20),
                           (0.7, 5)):
        e = search(par=dict(dscale=dscale,
                            vdelay=vdelay))
        pairs[(dscale, vdelay)] = e
        take_row([dscale, vdelay]
                 + list(e["des"])
                 + [e["capex"], e["npv"],
                    e["rho"], e["wq"]],
                 exact_cols=(1,)
                 + tuple(range(2, 7)))

    # (B) ladders
    ladders = {}
    for name, vals, kw in (
            ("dscale", (0.7, 0.85, 1, 1.15, 1.3),
             lambda v: dict(
                 par=dict(dscale=v))),
            ("vdelay", (0, 5, 12, 30, 80),
             lambda v: dict(
                 par=dict(vdelay=v))),
            ("kscale", (0.6, 0.8, 1, 1.4, 2),
             lambda v: dict(
                 par=dict(kscale=v))),
            ("rho", (0.60, 0.65, 0.70, 0.75,
                     0.85),
             lambda v: dict(rho_max=v)),
            ("wq", (15, 25, 40, 70, 180),
             lambda v: dict(wq_max=v))):
        ladders[name] = {}
        for val in vals:
            e = search(**kw(val))
            ladders[name][val] = e
            take_row([val] + list(e["des"])
                     + [e["capex"], e["npv"],
                        e["rho"], e["wq"]],
                     exact_cols=tuple(
                         range(1, 6)))

    # (C) rivals
    t0_rule = (DL[1] + DE[(1, 1, 6)]) \
        / SPD[1] + VLOAD[1]
    a_rule = 0.96 * 0.97
    ratio_rule = LAM * t0_rule \
        / (3600 * a_rule * 0.88 * 0.85)
    n_rule = math.ceil(ratio_rule)
    riv_des = {1: (n_rule, 2, 1, 1, 1),
               2: modes[2]["des"],
               8: des_ch}
    riv_des[3] = search(g_req=2)["des"]
    riv_des[4] = search(g_req=3)["des"]
    riv_des[5] = search(di_req=1)["des"]
    riv_des[6] = search(ki_req=2)["des"]
    riv_des[7] = search(ki_req=3)["des"]
    rivals = {}
    for kind in range(1, 9):
        e = base[riv_des[kind]]
        rivals[kind] = e
        take_row([kind] + design_row(e),
                 exact_cols=tuple(range(6)))

    # (D) tables
    for ci in range(1, 5):
        take_row([ci, SPD[ci - 1],
                  VCAP[ci - 1],
                  VMAINT[ci - 1],
                  VLOAD[ci - 1],
                  VKWH[ci - 1],
                  VBATT[ci - 1],
                  VSTBY[ci - 1]],
                 exact_cols=(0, 2, 3, 4, 6))
    for g in range(1, 4):
        take_row([g, GLEN[g - 1], GPM[g - 1],
                  GAISLE[g - 1],
                  GBETA[g - 1], DL[g],
                  DE[(g, 1, 6)], DE[(g, 2, 6)],
                  empty_dist(g, 3, 5)],
                 exact_cols=(0, 2))
    for di, row in enumerate(
            ([1, 1.15, 0, 0, 0],
             [2, 0.70, 18000, 0, 600],
             [3, 1.00, 35000, 2500, 4200]),
            1):
        take_row(row, exact_cols=tuple(
            range(5)))
    for row in ([1, 0.97, 28000, 1800],
                [2, 0.995, 134000, 12600],
                [3, 1, 27000, 2100]):
        take_row(row, exact_cols=(0, 2, 3))
    for i in range(8):
        take_row([i + 1, SPOS[i], XPOS[i],
                  YPOS[i], PPICK[i],
                  QDROP[i], sum(F[i]),
                  sum(F[r][i]
                      for r in range(8))],
                 exact_cols=(0, 1, 2, 3))
    for i in range(8):
        take_row(F[i],
                 exact_cols=tuple(range(8)))

    # (E) chosen summary
    take_row(list(des_ch)
             + [ch["dL"], ch["dE"],
                ch["tcyc"], ch["rho"],
                ch["wq"], ch["cap"],
                ch["capex"], ch["annual"],
                ch["npv"], ch["A"],
                ch["achg"]],
             exact_cols=tuple(range(5))
             + (11,))
    take_row([ch["maint"], ch["sup"],
              ch["rent_c"], ch["energy_c"],
              ch["delay_c"], ch["disp_ann"],
              ch["chg_ann"], ch["annual"]],
             exact_cols=(0, 1, 5, 6))
    take_row([ch["capex"],
              ANN * ch["maint"],
              ANN * ch["sup"],
              ANN * ch["rent_c"],
              ANN * ch["energy_c"],
              ANN * ch["delay_c"],
              ANN * (ch["disp_ann"]
                     + ch["chg_ann"]),
              ch["npv"]],
             exact_cols=(0,))
    travel0 = ch["dist_sum"] / SPD[des_ch[1] - 1]
    take_row([ch["dL"], ch["dE"], travel0,
              ch["cong"], travel0 * ch["cong"],
              VLOAD[des_ch[1] - 1],
              ch["tcyc"]],
             exact_cols=(5,))
    resp = ch["wq"] + ch["dE"] \
        / SPD[des_ch[1] - 1] * ch["cong"]
    take_row([LAM, ch["cap"], ch["rho"],
              ch["cap"] - LAM, ch["wq"], resp],
             exact_cols=(0,))
    take_row([ch["rho1"], ch["wq1"],
              ch["cap1"]])
    eshift = LAM * 16 / des_ch[0] * ch["emove"]
    take_row([ch["vehkm"], ch["kwh_var"],
              ch["kwh_stby"],
              ch["kwh_var"] + ch["kwh_stby"],
              ch["energy_c"], ch["emove"],
              eshift, ch["usable"],
              ch["achg"]])
    drain = des_ch[0] * ch["mu"] - LAM
    wq_pct = []
    for pr in (0.5, 0.9, 0.99):
        wq_pct.append(
            -math.log((1 - pr) / ch["prob"])
            / drain * 3600
            if ch["prob"] > 1 - pr else 0.0)
    take_row([ch["a_load"], ch["prob"],
              ch["prob"] * math.exp(
                  -drain * 60 / 3600),
              ch["prob"] * math.exp(
                  -drain * 180 / 3600)]
             + wq_pct)
    cum = 0.0
    for yr in range(13):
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
        take_row([dscale, e["rho"], e["wq"],
                  e["npv"]])
    take_row([t0_rule, a_rule, 0.88,
              ratio_rule, n_rule],
             exact_cols=(4,))

    # (F) single-dimension toggles
    N, ci, g, di, ki = des_ch
    toggle_des = [
        (N - 1, ci, g, di, ki),
        (N + 1, ci, g, di, ki),
        (N + 2, ci, g, di, ki),
        (N, ci + 1, g, di, ki),
        (N, ci - 1, g, di, ki),
        (N, ci, 2, di, ki),
        (N, ci, 3, di, ki),
        (N, ci, g, 1, ki),
        (N, ci, g, 3, ki),
        (N, ci, g, di, 2),
        (N, ci, g, di, 3),
        (N - 1, ci + 1, g, di, ki),
    ]
    toggles = {}
    for tid, des in enumerate(toggle_des, 1):
        valid = (2 <= des[0] <= 10
                 and 1 <= des[1] <= 4)
        if not valid:
            row = [tid, 0, 0, 0, 0, 0, 0,
                   ch["npv"]]
            toggles[tid] = None
        else:
            e = base[des]
            svc = 1 if (e["rho"] <= 0.85
                        and e["wq"] <= 180) \
                else 0
            row = [tid, 1, svc,
                   e["capex"] - ch["capex"],
                   e["npv"] - ch["npv"],
                   e["rho"] - ch["rho"],
                   e["wq"] - ch["wq"],
                   e["npv"]]
            toggles[tid] = (svc, e)
        take_row(row, exact_cols=(0, 1, 2))

    # (G) robustness
    robust = {}
    scen = [dict(), dict(dscale=1.2),
            dict(dscale=0.7),
            dict(vdelay=36.0),
            dict(kscale=1.4),
            dict(beta_scale=2.5),
            dict(load_scale=1.3),
            dict(rent=120.0, elec=0.44)]
    for cs in range(1, 9):
        e_ch = evaluate(des_ch, scen[cs - 1])
        e_re = search(par=scen[cs - 1])
        row = [cs, e_ch["npv"], e_ch["rho"],
               e_ch["wq"], e_re["npv"],
               e_ch["npv"] - e_re["npv"]] \
            + list(e_re["des"]) \
            + [e_re["rho"], e_re["wq"]]
        robust[cs] = (e_ch, e_re)
        take_row(row, exact_cols=(0,)
                 + tuple(range(6, 11)))

    # (H) ten best feasible
    feas_sorted = sorted(
        feas, key=lambda d: base[d]["npv"])
    top = []
    for rk in range(10):
        e = base[feas_sorted[rk]]
        row = [rk + 1] + list(e["des"]) \
            + [e["capex"], e["npv"],
               e["npv"] - ch["npv"],
               e["rho"], e["wq"]]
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
             ch["npv"], ch["rho"], ch["wq"]]
    take_row(ident, exact_cols=(0, 1, 2, 3,
                                5))
    take_row([min(feas_npv), max(feas_npv),
              min(base[d]["rho"] for d in feas),
              min(base[d]["wq"] for d in feas),
              min(base[d]["capex"]
                  for d in feas),
              max(base[d]["cap"]
                  for d in DESIGNS),
              min(base[d]["rho"]
                  for d in DESIGNS)])

    # (J) budget curve
    bud_rows = {}
    for bud in (500000, 650000, 800000,
                950000, 1100000, 1400000):
        e = search(obj=4, rho_max=9,
                   wq_max=99999,
                   capex_max=bud)
        bud_rows[bud] = e
        take_row([bud] + list(e["des"])
                 + [e["capex"], e["npv"],
                    e["rho"], e["wq"],
                    e["cap"]],
                 exact_cols=(0,)
                 + tuple(range(1, 6)))

    assert cursor == len(printed), (cursor, len(printed))

    # ---- ordering assertions ----
    assert_check(des_ch == (6, 3, 1, 2, 1),
                 des_ch)
    assert_check(0.63 < ch["rho"] < 0.69
                 and ch["wq"] < 40
                 and ch["rho1"] <= 0.80,
                 "chosen interior to targets, "
                 "one-out still serviceable")
    assert_check(rivals[1]["des"][0] == 9
                 and rivals[1]["rho"] > 0.85
                 and rivals[1]["npv"]
                 > ch["npv"] + 1000000,
                 "Egbelu rival infeasible, dear")
    assert_check(0 < rivals[3]["npv"]
                 - ch["npv"] < 0.01 * ch["npv"]
                 and rivals[3]["des"][0] == 5,
                 "bidirectional twin near tie")
    assert_check(rivals[4]["npv"]
                 > ch["npv"] + 100000
                 and rivals[5]["npv"]
                 > ch["npv"] + 250000
                 and rivals[6]["npv"]
                 > ch["npv"] + 100000,
                 "shortcut, random, swap price")
    assert_check(0 < rivals[7]["npv"]
                 - ch["npv"] < 0.01 * ch["npv"],
                 "best end-of-shift near tie")
    assert_check(modes[2]["capex"]
                 < ch["capex"]
                 and modes[2]["npv"]
                 > ch["npv"] + 300000,
                 "least capital is not least NPV")
    assert_check(modes[5]["des"][0] == 5
                 and modes[5]["rho"] > 0.75
                 and modes[5]["npv"]
                 < ch["npv"] - 300000,
                 "delay value buys the sixth "
                 "vehicle")
    assert_check(modes[6]["des"][2] == 2
                 and 0 < modes[6]["npv"]
                 - ch["npv"] < 60000,
                 "strict targets flip guidepath")
    assert_check(modes[7]["des"] == modes[6]["des"],
                 "resilience design = strict")
    assert_check(ladders["vdelay"][0]["des"][0]
                 == 5
                 and ladders["vdelay"][80]["des"][0]
                 == 9,
                 "delay-value ladder ends")
    assert_check(all(
        ladders["rho"][v]["des"] == des_ch
        for v in (0.70, 0.75, 0.85))
        and ladders["rho"][0.60]["des"]
        != des_ch
        and all(ladders["wq"][v]["des"]
                == des_ch
                for v in (40, 70, 180)),
        "service caps slack until tight")
    feas_toggles = [t for t in toggles.values()
                    if t and t[0] == 1]
    assert_check(all(t[1]["npv"] > ch["npv"]
                     for t in feas_toggles),
                 "local optimality among feasible")
    assert_check(toggles[5][0] == 0
                 and toggles[8][0] == 0
                 and toggles[8][1]["rho"] > 0.90,
                 "class down and random "
                 "dispatch infeasible")
    assert_check(toggles[11][0] == 1
                 and toggles[11][1]["npv"]
                 - ch["npv"] > 100000,
                 "end-of-shift toggle price")
    assert_check(robust[2][0]["npv"]
                 - robust[2][1]["npv"] > 200000
                 and robust[2][1]["des"][2] == 2
                 and robust[3][0]["npv"]
                 - robust[3][1]["npv"] > 150000,
                 "demand regret, redesign "
                 "bidirectional")
    assert_check(abs(robust[6][0]["npv"]
                     - robust[6][1]["npv"]) < 1
                 and abs(robust[8][0]["npv"]
                         - robust[8][1]["npv"])
                 < 1,
                 "congestion and price regret nil")
    assert_check(ident[2] >= 2
                 and 0 < second_gap < 15000,
                 "near-optimal crowd is close")
    assert_check(all(
        bud_rows[b]["cap"]
        <= bud_rows[b2]["cap"]
        for b, b2 in zip(
            (500000, 650000, 800000,
             950000, 1100000),
            (650000, 800000, 950000,
             1100000, 1400000))),
        "budget curve buys capacity")
    assert_check(ch["energy_c"]
                 < 0.05 * ch["annual"]
                 and ch["sup"] + ch["maint"]
                 > 0.55 * ch["annual"],
                 "energy small, people dominate")

    # ---- simulation of labelled
    # approximations ----
    sims = {}
    for tag, kw in (
            ("home", dict(dispatch="home")),
            ("nearest", dict(dispatch="nearest")),
            ("random", dict(dispatch="random")),
            ("home12", dict(dispatch="home",
                            lam=LAM * 1.2)),
            ("nearest12",
             dict(dispatch="nearest",
                  lam=LAM * 1.2)),
            ("sat", dict(dispatch="home",
                         saturated=True))):
        rs = [simulate(seed=s, **kw)
              for s in (973, 974, 975, 976)]
        sims[tag] = {kk: float(np.mean(
            [r[kk] for r in rs])) for kk in rs[0]}

    home_empty = sims["home"]["empty"] \
        + sims["home"]["ret"]
    assert_check(home_empty > 1.7 * ch["dE"],
                 ("home empty travel formula "
                  "optimistic", home_empty,
                  ch["dE"]))
    near_formula = DE[(1, 3, 6)]
    assert_check(1.15 * near_formula
                 < sims["nearest"]["empty"]
                 < 1.6 * near_formula,
                 ("nearest-idle empty travel",
                  sims["nearest"]["empty"],
                  near_formula))
    rand_formula = DE[(1, 1, 6)]
    assert_check(abs(sims["random"]["empty"]
                     - rand_formula)
                 <= 0.06 * rand_formula,
                 ("random empty travel exact",
                  sims["random"]["empty"],
                  rand_formula))
    assert_check(sims["home"]["wait"]
                 > 1.3 * ch["wq"]
                 and sims["nearest"]["wait"]
                 < 0.65 * sims["home"]["wait"],
                 ("simulated waiting, home vs "
                  "nearest", sims["home"]["wait"],
                  ch["wq"],
                  sims["nearest"]["wait"]))
    assert_check(sims["home"]["resp"]
                 > 1.4 * resp,
                 ("response time", 
                  sims["home"]["resp"], resp))
    gross_rho = ch["rho"] * ch["A"] * 0.88
    assert_check(sims["home"]["busy"]
                 > 1.25 * gross_rho
                 and abs(sims["nearest"]["busy"]
                         - toggles[9][1]["rho"]
                         * ch["A"] * 0.88)
                 <= 0.15 * toggles[9][1]["rho"]
                 * ch["A"] * 0.88,
                 ("busy fraction", 
                  sims["home"]["busy"], gross_rho,
                  sims["nearest"]["busy"]))
    assert_check(sims["home12"]["wait"]
                 > 2.5 * sims["home"]["wait"]
                 and sims["home12"]["wait"]
                 > 1.4 * grid[1.2]["wq"]
                 and sims["nearest12"]["wait"]
                 < 0.55 * sims["home12"]["wait"],
                 ("demand growth waiting",
                  sims["home12"]["wait"],
                  grid[1.2]["wq"],
                  sims["nearest12"]["wait"]))
    assert_check(1.2 * LAM < sims["sat"]["thr"]
                 < ch["cap"],
                 ("saturated throughput below "
                  "analytic capacity",
                  sims["sat"]["thr"], ch["cap"]))

    print(f"PASS {checks}/{checks} "
          f"printed={len(printed)}")
    print("A designs: " + "; ".join(
        f"mode{m} des={modes[m]['des']} "
        f"rho={modes[m]['rho']:.3f} "
        f"wq={modes[m]['wq']:.1f} "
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
        f"rho={rivals[kind]['rho']:.3f} "
        f"wq={rivals[kind]['wq']:.1f} "
        f"NPV={rivals[kind]['npv']:.0f}"
        for kind in range(1, 9)))
    print(f"E chosen dL={ch['dL']:.2f} "
          f"dE={ch['dE']:.2f} tcyc="
          f"{ch['tcyc']:.2f} rho="
          f"{ch['rho']:.3f} wq={ch['wq']:.2f} "
          f"cap={ch['cap']:.2f} resp="
          f"{resp:.2f} A={ch['A']:.4f} "
          f"annual={ch['annual']:.0f} "
          f"(maint {ch['maint']:.0f} sup "
          f"{ch['sup']:.0f} rent "
          f"{ch['rent_c']:.0f} energy "
          f"{ch['energy_c']:.0f} delay "
          f"{ch['delay_c']:.0f}) "
          f"one-out rho={ch['rho1']:.3f} "
          f"wq={ch['wq1']:.1f}")
    print("F toggles dNPV: " + "; ".join(
        f"t{tid}={'infeas' if toggles[tid][0] == 0 else 'feas'}"
        f" {toggles[tid][1]['npv'] - ch['npv']:.0f}"
        for tid in range(1, 13)))
    print("G robust: " + "; ".join(
        f"case{cs} chosenNPV="
        f"{robust[cs][0]['npv']:.0f} "
        f"chosenRho={robust[cs][0]['rho']:.3f} "
        f"redesignNPV={robust[cs][1]['npv']:.0f} "
        f"regret={robust[cs][0]['npv'] - robust[cs][1]['npv']:.0f} "
        f"des={robust[cs][1]['des']}"
        for cs in range(1, 9)))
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
        f"{tag} wait={sims[tag]['wait']:.1f} "
        f"resp={sims[tag]['resp']:.1f} "
        f"empty={sims[tag]['empty']:.1f} "
        f"ret={sims[tag]['ret']:.1f} "
        f"cycle={sims[tag]['cycle']:.1f} "
        f"busy={sims[tag]['busy']:.3f} "
        f"thr={sims[tag]['thr']:.1f}"
        for tag in sims)
        + f" (analytic dE home {ch['dE']:.1f} "
          f"nearest {near_formula:.1f} "
          f"random {rand_formula:.1f}; "
          f"wq {ch['wq']:.1f} resp {resp:.1f} "
          f"cap {ch['cap']:.1f})")


if __name__ == "__main__":
    main()
