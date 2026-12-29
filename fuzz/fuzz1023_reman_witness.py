#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for reman1023.m (remanufacturing
and product recovery: core buy-back price and grade
disposition threshold, step 1023).

The .m script allocates line hours greedily by
delta-per-hour and prices each (a, t) pair by direct
accounting.  This witness reuses neither route:

* allocation: scipy.optimize.linprog (HiGHS) for
  every enumerated pair.  The threshold is a
  commitment -- grades up to t are attempted whenever
  hours remain, even if a misreading turns their
  delta negative -- so the LP objective is
  lexicographic in the delta-per-hour priority
  (coefficient h_g * 1000 * (5 - rank_g) + delta_g,
  whose per-hour values are separated by 1000),
  s.t. h.att <= K and 0 <= att_g <= cores_g for
  grades up to t.  An optional-attempt LP would
  silently forgive a bad threshold; this one prices
  it, by a different algorithm than the .m greedy;
* profit: the decomposition
    profit = D (price - cnew) + delta.att
             + Q (w.sg - a - insp),
  valid while successful remanufacturing stays below
  D (asserted on the whole menu), never the .m
  revenue-minus-costs accounting;
* the menu optimum is challenged on a five-times
  finer price grid (step 1) and by continuous
  minimisation over a at the optimal threshold;
* the optimum itself is rebuilt core by core in
  Monte Carlo: grades sampled from the mix, whole
  cores attempted in priority order until the hours
  run out, yields Bernoulli per grade, profit by
  direct accounting per replication.

Ordering assertions are read off the recomputed
numbers: delta is positive for grades 1-4 and
negative for grade 5, priority is 1,3,2,4,5 (grade 3
outranks grade 2 per hour), the optimum is interior
in a, paying 100 and attempting everything falls
below doing nothing, capacity profit is monotone in
K, the carbon price leaves the decision unchanged
through 160 a tonne and moves it by 800, and the
largest fragility regret comes from misreading how
expensive returns are to attract (a0 doubled).
"""
import math
import os
import subprocess
import sys

import numpy as np
from scipy.optimize import linprog, minimize_scalar

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))

D, PRICE, CNEW, INSP = 20000.0, 600.0, 360.0, 15.0
QMAX, A0, SCALE, K = 14000.0, 70.0, 1.0, 7000.0
CG = np.array([90., 170., 180., 270., 350.])
YG = np.array([0.98, 0.95, 0.90, 0.82, 0.70])
SG = np.array([45., 38., 30., 22., 15.])
HG = np.array([1.0, 2.2, 1.6, 3.0, 4.5])
W0 = np.array([0.30, 0.28, 0.22, 0.13, 0.07])
KK = np.array([-0.2, 0.0, 0.2, 0.45, 0.7])
MENU = [5.0 * i for i in range(41)]

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(label)


def close(got, want, label, tol=1e-6):
    ok(abs(got - want) <= tol * max(1.0, abs(want)),
       f"{label}: printed {got} vs witness {want}")


def evaluate(a, t, K=K, cnew=CNEW, qmax=QMAX, a0=A0,
             scale=SCALE, cg=CG, yg=YG, sg=SG):
    """LP allocation + profit decomposition."""
    Q = qmax * (1.0 - math.exp(-a / a0)) if a > 0 else 0.0
    w = W0 * np.exp(scale * KK * a / 100.0)
    w = w / w.sum()
    cores = Q * w
    delta = yg * (cnew - sg) - cg
    bounds = [(0.0, cores[g] if g < t else 0.0)
              for g in range(5)]
    rank = np.empty(5, dtype=int)
    rank[np.argsort(-delta / HG)] = np.arange(5)
    coeff = HG * 1000.0 * (5 - rank) + delta
    res = linprog(c=-coeff, A_ub=[HG], b_ub=[K],
                  bounds=bounds, method="highs")
    assert res.success, f"LP failed a={a} t={t}"
    att = np.maximum(res.x, 0.0)
    succ = float(att @ yg)
    assert succ < D, "decomposition needs succ < D"
    profit = (D * (PRICE - cnew) + float(delta @ att)
              + Q * (float(w @ sg) - a - INSP))
    salv = float(cores @ sg - (att * yg) @ sg)
    co2 = (D - succ) * 85.0 + att.sum() * 22.0 + Q * 3.0
    return dict(profit=profit, Q=Q, w=w, cores=cores,
                att=att, succ=succ, salv=salv, co2=co2,
                hours=float(att @ HG), delta=delta)


def menu_best(**kw):
    """Best (profit, a, t) on the menu; ties break to
    smallest a then smallest t, as in the .m script."""
    best = (-1e18, 0.0, 0)
    table = {}
    for a in MENU:
        for t in range(6):
            p = evaluate(a, t, **kw)["profit"]
            table[(a, t)] = p
            if p > best[0] + 1e-6:
                best = (p, a, t)
    return best, table


def fields(toks):
    return dict(zip(toks[1::2], toks[2::2]))


def main():
    out = subprocess.run(
        [sys.executable,
         os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "reman1023.m")],
        capture_output=True, text=True, cwd=ROOT)
    ok(out.returncode == 0,
       f"taraz exit {out.returncode}: {out.stderr[-500:]}")
    lines = {}
    for line in out.stdout.strip().splitlines():
        toks = line.split()
        lines.setdefault(toks[0], []).append(toks)

    delta = YG * (CNEW - SG) - CG
    for toks in lines["GRADE"]:
        g = int(toks[1]) - 1
        f = fields(toks[1:])
        close(float(f["delta"]), delta[g], f"GRADE{g+1} delta")
        close(float(f["deltah"]), delta[g] / HG[g],
              f"GRADE{g+1} deltah")
        close(float(f["cg"]), CG[g], f"GRADE{g+1} cg")
        close(float(f["yg"]), YG[g], f"GRADE{g+1} yg")
        close(float(f["sg"]), SG[g], f"GRADE{g+1} sg")
        close(float(f["hg"]), HG[g], f"GRADE{g+1} hg")
    ok(list(np.argsort(-delta / HG) + 1) == [1, 3, 2, 4, 5],
       "priority order 1,3,2,4,5")
    ok(all(delta[g] > 0 for g in range(4)) and delta[4] < 0,
       "delta signs + + + + -")
    f = fields(lines["PRIORITY"][0])
    for j in range(5):
        ok(int(f[f"ord{j+1}"]) == [1, 3, 2, 4, 5][j],
           f"PRIORITY ord{j+1}")

    (bestP, bestA, bestT), table = menu_best()
    ev = evaluate(bestA, bestT)
    baseline = D * (PRICE - CNEW)
    second = max(p for (a, t), p in table.items()
                 if a != bestA)
    f = fields(lines["OPT"][0])
    close(float(f["a"]), bestA, "OPT a")
    ok(int(f["t"]) == bestT, "OPT t")
    close(float(f["profit"]), bestP, "OPT profit")
    close(float(f["second"]), second, "OPT second")
    close(float(f["baseline"]), baseline, "OPT baseline")
    close(float(f["gain"]), bestP - baseline, "OPT gain")
    close(float(f["Q"]), ev["Q"], "OPT Q")
    close(float(f["succ"]), ev["succ"], "OPT succ")
    close(float(f["newUnits"]), D - ev["succ"], "OPT newUnits")
    close(float(f["attTotal"]), ev["att"].sum(), "OPT attTotal")
    close(float(f["hours"]), ev["hours"], "OPT hours")
    close(float(f["salv"]), ev["salv"], "OPT salv")
    close(float(f["remanShare"]), ev["succ"] / D,
          "OPT remanShare")
    close(float(f["returnRate"]), ev["Q"] / D, "OPT returnRate")
    close(float(f["yieldOverall"]),
          ev["succ"] / ev["att"].sum(), "OPT yieldOverall")
    close(float(f["co2"]), ev["co2"], "OPT co2")
    close(float(f["co2base"]), D * 85.0, "OPT co2base")
    close(float(f["co2savePct"]),
          100.0 * (D * 85.0 - ev["co2"]) / (D * 85.0),
          "OPT co2savePct")
    ok(0 < bestA < 200, "optimum interior in a")
    ok(bestP > baseline, "remanufacturing beats baseline")

    f = fields(lines["MIX"][0])
    for g in range(5):
        close(float(f[f"w{g+1}"]), ev["w"][g], f"MIX w{g+1}")
        close(float(f[f"cores{g+1}"]), ev["cores"][g],
              f"MIX cores{g+1}")
    f = fields(lines["ATT"][0])
    for g in range(5):
        close(float(f[f"att{g+1}"]), ev["att"][g],
              f"ATT att{g+1}")
    # Grade 4's whole contribution is att4 * delta4:
    # the t=3 to t=4 step at the optimal price.
    close(table[(bestA, 4)] - table[(bestA, 3)],
          ev["att"][3] * delta[3], "grade-4 contribution")

    for toks in lines["NAMED"]:
        f = fields(toks)
        t = int(f["t"])
        bp, ba = -1e18, 0.0
        for a in MENU:
            if table[(a, t)] > bp + 1e-6:
                bp, ba = table[(a, t)], a
        close(float(f["bestA"]), ba, f"NAMED t{t} bestA")
        close(float(f["profit"]), bp, f"NAMED t{t} profit")
    ok(table[(10.0, 0)] > baseline,
       "salvage-only arbitrage beats baseline")
    f = fields(lines["FOLK"][0])
    close(float(f["a100t5"]), table[(100.0, 5)], "FOLK a100t5")
    close(float(f["a100t3"]), table[(100.0, 3)], "FOLK a100t3")
    close(float(f["a0"]), table[(0.0, 0)], "FOLK a0")
    close(float(f["a200t5"]), table[(200.0, 5)], "FOLK a200t5")
    ok(table[(100.0, 5)] < baseline,
       "pay 100 attempt all falls below baseline")
    ok(table[(100.0, 5)] == table[(100.0, 3)],
       "capacity, not threshold, binds at a=100")

    f = fields(lines["FLAT"][0])
    close(float(f["minus"]), table[(bestA - 5, bestT)],
          "FLAT minus")
    close(float(f["best"]), bestP, "FLAT best")
    close(float(f["plus"]), table[(bestA + 5, bestT)],
          "FLAT plus")
    last_good = max(a for a in MENU
                    if table[(a, bestT)] >= baseline)
    close(float(f["lastGoodA"]), last_good, "FLAT lastGoodA")

    cap_profits = []
    for toks in lines["CAP"]:
        f = fields(toks)
        Kx = float(f["K"])
        (bp, ba, bt), _ = menu_best(K=Kx)
        close(float(f["bestA"]), ba, f"CAP K{Kx} bestA")
        ok(int(f["bestT"]) == bt, f"CAP K{Kx} bestT")
        close(float(f["profit"]), bp, f"CAP K{Kx} profit")
        cap_profits.append(bp)
    ok(all(cap_profits[i] <= cap_profits[i + 1] + 1e-6
           for i in range(len(cap_profits) - 1)),
       "capacity profit monotone in K")

    co2tab = {(a, t): evaluate(a, t)["co2"]
              for a in MENU for t in range(6)}
    carbon_a = []
    for toks in lines["CARBON"]:
        f = fields(toks)
        cp = float(f["cp"])
        bp, ba, bt = -1e18, 0.0, 0
        for a in MENU:
            for t in range(6):
                p = table[(a, t)] - cp * co2tab[(a, t)] / 1000.0
                if p > bp + 1e-6:
                    bp, ba, bt = p, a, t
        close(float(f["bestA"]), ba, f"CARBON cp{cp} bestA")
        ok(int(f["bestT"]) == bt, f"CARBON cp{cp} bestT")
        close(float(f["netProfit"]), bp,
              f"CARBON cp{cp} netProfit")
        close(float(f["co2"]), co2tab[(ba, bt)],
              f"CARBON cp{cp} co2")
        carbon_a.append(ba)
    ok(carbon_a[:4] == [bestA] * 4,
       "carbon price to 160 leaves decision unchanged")
    ok(carbon_a[4] > bestA,
       "carbon price 800 raises buy-back price")

    scen_kw = [
        {}, {"yg": np.maximum(YG - 0.10, 0.0)},
        {"cnew": 300.0}, {"cnew": 420.0},
        {"qmax": QMAX / 2}, {"a0": A0 * 2},
        {"scale": 2.0}, {"scale": 0.0},
        {"sg": SG / 2}, {"cg": CG * 1.2},
    ]
    regrets = []
    for toks in lines["SCEN"]:
        s = int(toks[1])
        f = fields(toks[1:])
        (bp, ba, bt), stab = menu_best(**scen_kw[s - 1])
        base_p = stab[(bestA, bestT)]
        close(float(f["bestA"]), ba, f"SCEN{s} bestA")
        ok(int(f["bestT"]) == bt, f"SCEN{s} bestT")
        close(float(f["bestProfit"]), bp, f"SCEN{s} bestProfit")
        close(float(f["baseProfit"]), base_p,
              f"SCEN{s} baseProfit")
        close(float(f["regret"]), bp - base_p, f"SCEN{s} regret")
        regrets.append(bp - base_p)
    ok(int(np.argmax(regrets)) == 5,
       "largest regret: a0 doubled (scenario 6)")
    ok(regrets[7] == 0.0 and regrets[8] == 0.0,
       "no regret when adverse selection absent / salvage halved")

    f = fields(lines["IDENT"][0])
    close(float(f["mixSum"]), 1.0, "IDENT mixSum")
    close(float(f["Q0"]), 0.0, "IDENT Q0")
    close(float(f["succNew"]), D, "IDENT succNew")
    close(float(f["hoursSlack"]), K - ev["hours"],
          "IDENT hoursSlack")
    close(float(f["delta5"]), delta[4], "IDENT delta5")
    close(float(f["w5at0"]), W0[4], "IDENT w5at0")
    w200 = W0 * np.exp(KK * 2.0)
    close(float(f["w5at200"]), w200[4] / w200.sum(),
          "IDENT w5at200")
    ok(ev["w"][4] > W0[4], "adverse selection at optimum")

    # Finer price grid and continuous challenge: the
    # menu optimum must be near-optimal, not an artefact
    # of the 5-unit price steps.
    fine_best, fine_a = -1e18, 0.0
    for ai in range(201):
        a = float(ai)
        for t in range(6):
            p = evaluate(a, t)["profit"]
            if p > fine_best:
                fine_best, fine_a = p, a
    ok(fine_best >= bestP - 1e-6, "finer grid dominates menu")
    ok(fine_best - bestP < 10000.0,
       f"menu regret vs finer grid {fine_best - bestP:.1f}")
    ok(25.0 <= fine_a <= 50.0, f"finer best a {fine_a}")
    res = minimize_scalar(
        lambda a: -evaluate(a, bestT)["profit"],
        bounds=(0.0, 200.0), method="bounded",
        options={"xatol": 1e-9})
    ok(-res.fun >= bestP - 1e-6,
       "continuous optimum dominates menu")
    ok(-res.fun - bestP < 10000.0,
       f"menu regret vs continuous {-res.fun - bestP:.1f}")

    # Monte Carlo, core by core, at the optimum.
    rng = np.random.default_rng(1023)
    reps = 4000
    Qint = int(round(ev["Q"]))
    order = [0, 2, 1, 3]          # grades 1,3,2,4
    profits = np.empty(reps)
    for r in range(reps):
        cores = rng.multinomial(Qint, ev["w"]).astype(float)
        att = np.zeros(5)
        rem = K
        for g in order:
            take = min(cores[g], math.floor(rem / HG[g]))
            att[g] = take
            rem -= take * HG[g]
        succ_g = rng.binomial(att.astype(int), YG).astype(float)
        succ = succ_g.sum()
        salv = float((cores - att) @ SG
                     + (att - succ_g) @ SG)
        profits[r] = (PRICE * D - CNEW * (D - succ)
                      - bestA * Qint - INSP * Qint
                      - float(att @ CG) + salv)
    mean = float(profits.mean())
    se = float(profits.std(ddof=1) / math.sqrt(reps))
    ok(abs(mean - bestP) < 4.0 * se + 2000.0,
       f"MC profit {mean:.0f} vs {bestP:.0f} (se {se:.0f})")

    print(f"PASS {checks}/{checks}")


if __name__ == "__main__":
    main()
