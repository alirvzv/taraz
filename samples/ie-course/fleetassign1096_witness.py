#!/usr/bin/env python3
"""Independent witness: fleet assignment (step 1096,
samples/ie-course/fleetassign1096.m,
ext/misc/ext_ie1096.py).

The .m runs through Taraz itself.  No optimum is recomputed
with Taraz code and no method is shared with the solver:
every printed optimum -- base case and all six scenarios --
is re-derived by exhaustive enumeration of all 3^12 =
531441 type assignments, checking flow balance per station
and type and overnight cover of every prefix deficit from
first principles (the solver is a time-space MILP; the
witness contains no MILP).  Every printed assignment is
checked feasible and re-costed leg by leg.  The printed LP
bounds are re-derived by an independently assembled
linprog (equality/inequality split, not the solver's
integrality switch).  The two planner rules -- cheapest
type leg by leg and one type per out-and-back pair -- are
reimplemented and their printed totals, balance violations
and overnight needs re-derived.  A 60-minute turnaround is
shown infeasible by enumeration and must raise in the
solver.  Then the ext solver is stressed on 40 seeded
random small instances against enumeration, feasible and
infeasible alike, plus named-error cases.  Headline:
optimum 117100 against 121600 by the rotation rule
(+3.8%) and 104600 leg-by-leg cheapest, which is not a
plan: six balance violations, overnight [3 3 2] against a
fleet of [2 2 2].
"""
import importlib.util
import math
import os
import random
import subprocess
import sys

import numpy as np
from scipy.optimize import linprog

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
LEGS0 = [[1, 2, 360, 450, 165], [2, 1, 495, 585, 60],
         [1, 3, 375, 495, 110], [3, 1, 540, 660, 115],
         [1, 4, 390, 540, 65], [4, 1, 585, 735, 170],
         [1, 2, 630, 720, 118], [2, 1, 765, 855, 172],
         [1, 3, 705, 825, 62], [3, 1, 870, 990, 66],
         [2, 3, 600, 690, 95], [3, 2, 735, 825, 58]]
CAP0 = [70, 120, 180]
FIXED0 = [1800, 2600, 3800]
RATE0 = [2600, 3400, 4600]
FLEET0 = [2, 2, 2]
SPILL0 = 220
TURN0 = 45
PAIRS0 = [(0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (10, 11)]


def opcost_of(legs):
    return [[FIXED0[t] + RATE0[t] * (l[3] - l[2]) / 60.0
             for t in range(3)] for l in legs]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1096.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1096", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def diag(assign, legs, turn, T=3):
    """Balance violations and overnight need per type,
    from first principles.  assign is 0-based."""
    S = max(max(l[0], l[1]) for l in legs)
    viol = 0
    need = [0] * T
    for s in range(1, S + 1):
        for t in range(T):
            dep = sum(1 for i, l in enumerate(legs)
                      if assign[i] == t and l[0] == s)
            arr = sum(1 for i, l in enumerate(legs)
                      if assign[i] == t and l[1] == s)
            if dep != arr:
                viol += 1
            ns = 0
            for tau in sorted(set(l[2] for l in legs
                                  if l[0] == s)):
                d = sum(1 for i, l in enumerate(legs)
                        if assign[i] == t and l[0] == s
                        and l[2] <= tau)
                a = sum(1 for i, l in enumerate(legs)
                        if assign[i] == t and l[1] == s
                        and l[3] + turn <= tau)
                ns = max(ns, d - a)
            need[t] += ns
    return viol, need


def plan_cost(assign, legs, cap, opcost, spill):
    op = sum(opcost[l][assign[l]] for l in range(len(legs)))
    spilled = sum(max(0, legs[l][4] - cap[assign[l]])
                  for l in range(len(legs)))
    return op + spill * spilled, op, spill * spilled, spilled


def enum_optimum(legs, cap, opcost, fleet, spill, turn):
    """Exhaustive enumeration of every type assignment.
    Returns (best cost or None, feasible count)."""
    n = len(legs)
    T = len(cap)
    S = max(max(l[0], l[1]) for l in legs)
    idx = np.arange(T ** n, dtype=np.int64)
    digits = ((idx[:, None]
               // (T ** np.arange(n, dtype=np.int64)))
              % T).astype(np.int16)
    cost = np.array([[opcost[l][t] + spill * max(
        0, legs[l][4] - cap[t]) for t in range(T)]
        for l in range(n)], dtype=float)
    total = cost[np.arange(n)[None, :], digits].sum(axis=1)
    feas = np.ones(T ** n, dtype=bool)
    for t in range(T):
        is_t = (digits == t).astype(np.int16)
        overnight = np.zeros(T ** n, dtype=np.int16)
        for s in range(1, S + 1):
            bal = np.array([(1 if l[0] == s else 0)
                            - (1 if l[1] == s else 0)
                            for l in legs], dtype=np.int16)
            feas &= (is_t @ bal) == 0
            need_s = np.zeros(T ** n, dtype=np.int16)
            for tau in sorted(set(l[2] for l in legs
                                  if l[0] == s)):
                pref = np.array(
                    [(1 if l[0] == s and l[2] <= tau
                      else 0)
                     - (1 if l[1] == s
                        and l[3] + turn <= tau else 0)
                     for l in legs], dtype=np.int16)
                need_s = np.maximum(need_s, is_t @ pref)
            overnight += need_s
        feas &= overnight <= fleet[t]
    if not feas.any():
        return None, 0
    return float(total[feas].min()), int(feas.sum())


def lp_bound(legs, cap, opcost, fleet, spill, turn):
    """LP relaxation assembled independently: equality rows
    for assignment and balance, inequality rows for prefix
    cover and fleet size, solved by linprog."""
    n = len(legs)
    T = len(cap)
    S = max(max(l[0], l[1]) for l in legs)
    nx = n * T
    nv = nx + S * T
    c = np.zeros(nv)
    for l in range(n):
        for t in range(T):
            c[l * T + t] = opcost[l][t] + spill * max(
                0, legs[l][4] - cap[t])
    a_eq, b_eq, a_ub, b_ub = [], [], [], []
    for l in range(n):
        row = np.zeros(nv)
        row[l * T:(l + 1) * T] = 1.0
        a_eq.append(row)
        b_eq.append(1.0)
    for s in range(1, S + 1):
        for t in range(T):
            row = np.zeros(nv)
            for l in range(n):
                if legs[l][0] == s:
                    row[l * T + t] += 1.0
                if legs[l][1] == s:
                    row[l * T + t] -= 1.0
            a_eq.append(row)
            b_eq.append(0.0)
            for tau in sorted(set(l[2] for l in legs
                                  if l[0] == s)):
                row = np.zeros(nv)
                row[nx + (s - 1) * T + t] = -1.0
                for l in range(n):
                    if legs[l][0] == s and legs[l][2] <= tau:
                        row[l * T + t] += 1.0
                    if legs[l][1] == s \
                            and legs[l][3] + turn <= tau:
                        row[l * T + t] -= 1.0
                a_ub.append(row)
                b_ub.append(0.0)
    for t in range(T):
        row = np.zeros(nv)
        for s in range(S):
            row[nx + s * T + t] = 1.0
        a_ub.append(row)
        b_ub.append(float(fleet[t]))
    res = linprog(c, A_ub=np.array(a_ub), b_ub=np.array(b_ub),
                  A_eq=np.array(a_eq), b_eq=np.array(b_eq),
                  bounds=[(0, 1)] * nx + [(0, None)] * (S * T),
                  method="highs")
    assert res.success, res.message
    return float(res.fun)


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "fleetassign1096.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), int(tok[4]), int(tok[6]),
           int(tok[8])] == [12, 4, 3, 1256], "PARAM")
    for tok in by["LEG"]:
        i = int(tok[1])
        check([int(x) for x in tok[2:7]] == LEGS0[i - 1],
              "LEG %d" % i)
    check([int(x) for x in by["CAP"][0][1:]] == CAP0, "CAP")
    check([int(x) for x in by["FLEET"][0][1:]] == FLEET0,
          "FLEET")

    op0 = opcost_of(LEGS0)
    opt_enum, nfeas = enum_optimum(LEGS0, CAP0, op0, FLEET0,
                                   SPILL0, TURN0)
    bound_lp = lp_bound(LEGS0, CAP0, op0, FLEET0, SPILL0,
                        TURN0)
    tok = by["OPT"][0]
    total = float(tok[2])
    check(abs(total - opt_enum) < 1e-6
          and abs(total - 117100) < 1e-6,
          "OPT total = enumeration optimum")
    check(abs(float(tok[4]) - bound_lp) < 1e-6
          and float(tok[4]) <= total + 1e-6,
          "OPT bound = independent LP, below optimum")
    assign = [int(x) - 1 for x in by["ASSIGN"][0][1:]]
    check(len(assign) == 12, "ASSIGN length")
    viol, need = diag(assign, LEGS0, TURN0)
    check(viol == 0 and all(need[t] <= FLEET0[t]
                            for t in range(3)),
          "ASSIGN feasible (balance + overnight)")
    check(need == [int(x) for x in by["OVERNIGHT"][0][1:]],
          "OVERNIGHT matches first-principles need")
    tc, opc, spc, spilled = plan_cost(assign, LEGS0, CAP0,
                                      op0, SPILL0)
    check(abs(tc - total) < 1e-6
          and abs(opc - float(tok[6])) < 1e-6
          and abs(spc - float(tok[8])) < 1e-6
          and spilled == int(tok[10]),
          "OPT cost split re-costed leg by leg")

    # planner rule 1: cheapest type leg by leg
    cheap = []
    for l in range(12):
        cheap.append(min(range(3), key=lambda t: op0[l][t]
                         + SPILL0 * max(0, LEGS0[l][4]
                                        - CAP0[t])))
    check([int(x) - 1 for x in by["CHEAPASSIGN"][0][1:]]
          == cheap, "cheap rule assignment reimplemented")
    tok = [t for t in by["HEUR"] if t[1] == "cheap"][0]
    cviol, cneed = diag(cheap, LEGS0, TURN0)
    check(abs(float(tok[3]) - plan_cost(
        cheap, LEGS0, CAP0, op0, SPILL0)[0]) < 1e-6
        and int(tok[5]) == cviol
        and [int(x) for x in tok[7:10]] == cneed,
        "cheap total/viol/overnight re-derived")
    check(cviol > 0 or any(cneed[t] > FLEET0[t]
                           for t in range(3)),
          "cheap rule is infeasible, as printed")

    # planner rule 2: one type per out-and-back pair
    pair = [0] * 12
    for a, b in PAIRS0:
        t = min(range(3), key=lambda t: sum(
            op0[l][t] + SPILL0 * max(0, LEGS0[l][4] - CAP0[t])
            for l in (a, b)))
        pair[a] = pair[b] = t
    check([int(x) - 1 for x in by["PAIRASSIGN"][0][1:]]
          == pair, "pairing rule assignment reimplemented")
    tok = [t for t in by["HEUR"] if t[1] == "pairing"][0]
    pviol, pneed = diag(pair, LEGS0, TURN0)
    ptot, _, _, pspilled = plan_cost(pair, LEGS0, CAP0, op0,
                                     SPILL0)
    check(abs(float(tok[3]) - ptot) < 1e-6
          and int(tok[5]) == pviol
          and [int(x) for x in tok[7:10]] == pneed
          and int(tok[11]) == pspilled,
          "pairing total/viol/overnight/spilled re-derived")
    check(pviol == 0 and all(pneed[t] <= FLEET0[t]
                             for t in range(3))
          and ptot > total,
          "pairing feasible but above optimum")

    # scenarios, each optimum by enumeration
    legs20 = [[l[0], l[1], l[2], l[3],
               math.ceil(1.2 * l[4])] for l in LEGS0]
    scen = {
        "bigminus1": (LEGS0, CAP0, [2, 2, 1], SPILL0),
        "bigplus1": (LEGS0, CAP0, [2, 2, 3], SPILL0),
        "smallgrounded": (LEGS0, CAP0, [1, 2, 2], SPILL0),
        "demand20": (legs20, CAP0, FLEET0, SPILL0),
        "spill440": (LEGS0, CAP0, FLEET0, 440),
        "upgauge1": (LEGS0, [100, 120, 180], FLEET0, SPILL0),
    }
    seen = set()
    for tok in by["SCEN"]:
        name = tok[1]
        seen.add(name)
        legs, cap, fleet, spill = scen[name]
        op = opcost_of(legs)
        enum, _ = enum_optimum(legs, cap, op, fleet, spill,
                               TURN0)
        check(abs(float(tok[3]) - enum) < 1e-6,
              "SCEN %s total = enumeration" % name)
        check(abs(float(tok[5]) - lp_bound(
            legs, cap, op, fleet, spill, TURN0)) < 1e-6,
            "SCEN %s bound = independent LP" % name)
        asg = [int(x) - 1 for x in tok[9:21]]
        v, nd = diag(asg, legs, TURN0)
        tc, _, _, sp = plan_cost(asg, legs, cap, op, spill)
        check(v == 0 and all(nd[t] <= fleet[t]
                             for t in range(3))
              and abs(tc - float(tok[3])) < 1e-6
              and sp == int(tok[7]),
              "SCEN %s assignment feasible, re-costed" % name)
    check(seen == set(scen), "all six scenarios printed")

    # 60-minute turnaround: infeasible by enumeration, and
    # the solver must refuse rather than relax
    enum60, nfeas60 = enum_optimum(LEGS0, CAP0, op0, FLEET0,
                                   SPILL0, 60)
    check(enum60 is None and nfeas60 == 0,
          "turn 60 infeasible by enumeration")
    solver = load_solver()
    try:
        solver.solve_fleetassign(LEGS0, CAP0, op0, FLEET0,
                                 SPILL0, 60)
        check(False, "solver refuses turn 60")
    except ValueError:
        check(True, "solver refuses turn 60")
    print("feasible assignments base %d of %d"
          % (nfeas, 3 ** 12))
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solver = load_solver()
    rng = random.Random(1096)
    n_infeasible = 0
    for k in range(40):
        legs = []
        for _ in range(4):
            a, b = rng.sample([1, 2, 3], 2)
            dep = rng.randrange(360, 901, 15)
            arr = dep + rng.randrange(60, 151, 15)
            dep2 = arr + rng.choice([45, 60, 90, 120])
            arr2 = dep2 + rng.randrange(60, 151, 15)
            legs.append([a, b, dep, arr,
                         rng.randrange(30, 201)])
            legs.append([b, a, dep2, arr2,
                         rng.randrange(30, 201)])
        cap = [60, 110, 170]
        opcost = []
        for _ in legs:
            base = rng.uniform(4000, 9000)
            opcost.append([round(base * m, 2) for m in
                           (0.8, 1.0, 1.35)])
        fleet = [rng.randrange(0, 4) for _ in range(3)]
        spill = rng.choice([0, 100, 220, 400])
        turn = rng.choice([30, 45, 60])
        enum, _ = enum_optimum(legs, cap, opcost, fleet,
                               spill, turn)
        if enum is None:
            n_infeasible += 1
            try:
                solver.solve_fleetassign(
                    legs, cap, opcost, fleet, spill, turn)
                check(False, "random %d infeasible refused" % k)
            except ValueError:
                check(True, "random %d infeasible refused" % k)
            continue
        r = solver.solve_fleetassign(legs, cap, opcost,
                                     fleet, spill, turn)
        check(abs(r["total"] - enum) < 1e-6,
              "random %d total = enumeration" % k)
        v, nd = diag(r["assign"], legs, turn)
        tc, _, _, _ = plan_cost(r["assign"], legs, cap,
                                opcost, spill)
        check(v == 0 and all(nd[t] <= fleet[t]
                             for t in range(3))
              and abs(tc - r["total"]) < 1e-6,
              "random %d assignment feasible, re-costed" % k)
        check(r["bound"] <= r["total"] + 1e-6,
              "random %d bound below optimum" % k)

    op0 = opcost_of(LEGS0)
    bad = [
        ("empty legs", ([], CAP0, [], FLEET0, SPILL0, TURN0)),
        ("leg row shape",
         ([[1, 2, 360, 450]], CAP0, [[1, 2, 3]], FLEET0,
          SPILL0, TURN0)),
        ("same station",
         ([[1, 1, 360, 450, 10]], CAP0, [[1, 2, 3]],
          FLEET0, SPILL0, TURN0)),
        ("dep after arr",
         ([[1, 2, 450, 360, 10]], CAP0, [[1, 2, 3]],
          FLEET0, SPILL0, TURN0)),
        ("negative demand",
         ([[1, 2, 360, 450, -1]], CAP0, [[1, 2, 3]],
          FLEET0, SPILL0, TURN0)),
        ("cap/fleet mismatch",
         (LEGS0, CAP0, op0, [2, 2], SPILL0, TURN0)),
        ("opcost shape",
         (LEGS0, CAP0, op0[:5], FLEET0, SPILL0, TURN0)),
        ("negative fleet",
         (LEGS0, CAP0, op0, [2, -1, 2], SPILL0, TURN0)),
        ("negative spill",
         (LEGS0, CAP0, op0, FLEET0, -1, TURN0)),
        ("negative turn",
         (LEGS0, CAP0, op0, FLEET0, SPILL0, -5)),
    ]
    for label, args in bad:
        try:
            solver.solve_fleetassign(*args)
            check(False, "error case: " + label)
        except ValueError:
            check(True, "error case: " + label)
    print("random infeasible instances %d of 40" % n_infeasible)
    return checks


if __name__ == "__main__":
    sc = script_checks()
    rc = random_checks()
    bad = [label for ok, label in sc + rc if not ok]
    print("PASS %d/%d (script %d, random %d)"
          % (len(sc) + len(rc) - len(bad),
             len(sc) + len(rc), len(sc), len(rc)))
    sys.exit(1 if bad else 0)
