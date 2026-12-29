#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Independent witness for inspplace1013.m (inspection-
station placement on a serial line, step 1013).

The .m script scores each of the 256 station subsets by
flowing good/defective probability masses stage by
stage.  This witness does not reuse that construction:
it evaluates a subset by recursion over a single unit's
history tree -- state (stage, already defective or not),
branching on defect generation and on inspection catch /
false-reject outcomes, with expected remaining profit
and outcome shares combined branch by branch.  Subsets
are enumerated as itertools combinations, the greedy
heuristic is rebuilt on the recursive evaluator, and
every printed number is compared (masks exactly, floats
to 1e-6 relative; the script prints %.10g).

Outside identities, independent of both constructions:
outcome shares sum to 1 in every scenario; with no
inspection the shipped-defective share equals
1 - prod(1 - p); under the perfect-inspection scenario
the best plan ships zero defectives and every good unit
survives, so its good share equals prod(1 - p).  Ordering
assertions are read off the recomputed numbers: the
optimum is unique in each scenario, beats final-only and
inspect-everywhere, the perfect-assumption plan differs
from the base plan and loses money under base reality,
doubling the penalty leaves the plan unchanged, doubling
defect rates strictly expands it, and greedy matches the
optimum except under the perfect-inspection assumption,
where it falls short.
"""
import itertools
import math
import os
import subprocess
import sys
from functools import lru_cache

ROOT = os.path.dirname(os.path.dirname(
    os.path.abspath(__file__)))

P = (0.02, 0.015, 0.04, 0.01, 0.03, 0.012, 0.025, 0.008)
A = (3, 4, 6, 5, 8, 4, 7, 10)
C = (0.8, 0.8, 1.2, 1.0, 1.5, 1.0, 1.4, 2.0)
SE = (0.90, 0.92, 0.95, 0.90, 0.94, 0.91, 0.93, 0.97)
FP = (0.02, 0.015, 0.01, 0.02, 0.012, 0.018, 0.014, 0.008)
M, L0, D, VOL, N = 90.0, 180.0, 3.0, 200000, 8

SCEN = {
    1: (P, SE, FP, L0),
    2: (P, (1.0,) * N, (0.0,) * N, L0),
    3: (P, SE, FP, 2 * L0),
    4: (tuple(2 * x for x in P), SE, FP, L0),
}

checks = 0


def ok(cond, label):
    global checks
    checks += 1
    if not cond:
        raise AssertionError(label)


def close(got, want, label):
    ok(abs(got - want) <= 1e-6 * max(1.0, abs(want)),
       f"{label}: printed {got} vs witness {want}")


def evaluate(mask, scen):
    """Expected (profit, good, defective, removed,
    processing, inspection) per started unit, by
    recursion over the unit-history tree."""
    pp, ss, ff, ll = SCEN[scen]

    @lru_cache(maxsize=None)
    def rec(i, defective):
        # Unit is about to enter stage i (0-based), or
        # i == N: it ships in its current state.
        if i == N:
            if defective:
                return (-ll, 0.0, 1.0, 0.0, 0.0, 0.0)
            return (M, 1.0, 0.0, 0.0, 0.0, 0.0)
        # Processing cost, then defect generation.
        branches = []
        if defective:
            branches.append((1.0, True))
        else:
            branches.append((pp[i], True))
            branches.append((1.0 - pp[i], False))
        tot = [0.0] * 6
        tot[0] -= A[i]
        tot[4] += A[i]
        for prob, now_def in branches:
            if prob == 0.0:
                continue
            if mask >> i & 1:
                # Inspection: pay c, then catch / false
                # reject removes the unit at scrap cost.
                reject = ss[i] if now_def else ff[i]
                cont = rec(i + 1, now_def)
                for k in range(6):
                    tot[k] += prob * (1.0 - reject) * cont[k]
                tot[0] += prob * (-C[i] - reject * D)
                tot[3] += prob * reject
                tot[5] += prob * C[i]
            else:
                cont = rec(i + 1, now_def)
                for k in range(6):
                    tot[k] += prob * cont[k]
        return tuple(tot)

    return rec(0, False)


def table(scen):
    """Profit of every subset, subsets built as
    combinations rather than bit counting."""
    prof = {}
    for r in range(N + 1):
        for combo in itertools.combinations(range(N), r):
            mask = sum(1 << i for i in combo)
            prof[mask] = evaluate(mask, scen)[0]
    return prof


def greedy(prof):
    cur = 0
    while True:
        cand = [(prof[cur | (1 << i)], i) for i in range(N)
                if not cur >> i & 1]
        val, i = max(cand)
        if val > prof[cur] + 1e-12:
            cur |= 1 << i
        else:
            return cur


def main():
    out = subprocess.run(
        [sys.executable, "taraz_cli.py",
         "samples/ie-course/inspplace1013.m"],
        cwd=ROOT, capture_output=True, text=True,
        timeout=300)
    ok(out.returncode == 0,
       f"taraz_cli exit {out.returncode}: {out.stderr}")

    lines = {}
    for line in out.stdout.strip().splitlines():
        toks = line.split()
        lines.setdefault(toks[0], []).append(toks)

    prof = {s: table(s) for s in SCEN}
    best = {}
    for s in SCEN:
        ranked = sorted(prof[s].items(),
                        key=lambda kv: -kv[1])
        best[s] = ranked[0][0]
        second = ranked[1][1]
        gmask = greedy(prof[s])

        toks = lines["SCEN"][s - 1]
        ok(int(toks[1]) == s, f"scen {s} label")
        fields = dict(zip(toks[2::2], toks[3::2]))
        ok(int(fields["bestMask"]) == best[s],
           f"scen {s} bestMask")
        close(float(fields["best"]), ranked[0][1],
              f"scen {s} best")
        close(float(fields["none"]), prof[s][0],
              f"scen {s} none")
        close(float(fields["final"]), prof[s][1 << 7],
              f"scen {s} final")
        close(float(fields["all"]), prof[s][255],
              f"scen {s} all")
        ok(int(fields["greedyMask"]) == gmask,
           f"scen {s} greedyMask")
        close(float(fields["greedy"]), prof[s][gmask],
              f"scen {s} greedy")
        close(float(fields["second"]), second,
              f"scen {s} second")

        comp = evaluate(best[s], s)
        ctoks = lines["COMP"][s - 1]
        ok(int(ctoks[1]) == s, f"comp {s} label")
        for k in range(5):
            close(float(ctoks[2 + k]), comp[1 + k],
                  f"comp {s} field {k}")
        ok(abs(comp[1] + comp[2] + comp[3] - 1.0) < 1e-12,
           f"scen {s} outcome shares sum to 1")
        ok(ranked[0][1] > second + 1e-9,
           f"scen {s} optimum unique")
        ok(ranked[0][1] > prof[s][1 << 7] > prof[s][255],
           f"scen {s} optimum > final-only > inspect-all")

    # Outside identities.
    no_insp = evaluate(0, 1)
    closed = 1.0 - math.prod(1.0 - x for x in P)
    ok(abs(no_insp[2] - closed) < 1e-12,
       "no-inspection defective share = 1-prod(1-p)")
    itoks = lines["IDENT"][0]
    close(float(itoks[2]), no_insp[2], "IDENT noInspDef")
    close(float(itoks[4]), closed, "IDENT closed")
    close(float(itoks[6]), no_insp[1], "IDENT good")
    perf = evaluate(best[2], 2)
    ok(perf[2] == 0.0,
       "perfect scenario best ships no defectives")
    ok(abs(perf[1] - math.prod(1.0 - x for x in P)) < 1e-12,
       "perfect scenario good share = prod(1-p)")

    # Cross-evaluations and decision orderings.
    xtoks = lines["CROSS"][0]
    xfields = dict(zip(xtoks[1::2], xtoks[2::2]))
    close(float(xfields["perfectPlanUnderBase"]),
          prof[1][best[2]], "CROSS perfectPlanUnderBase")
    close(float(xfields["baseBest"]), prof[1][best[1]],
          "CROSS baseBest")
    close(float(xfields["basePlanUnderDrift"]),
          prof[4][best[1]], "CROSS basePlanUnderDrift")
    close(float(xfields["driftBest"]), prof[4][best[4]],
          "CROSS driftBest")
    close(float(xfields["basePlanUnderRecall"]),
          prof[3][best[1]], "CROSS basePlanUnderRecall")
    close(float(xfields["recallBest"]), prof[3][best[3]],
          "CROSS recallBest")
    ok(best[2] != best[1],
       "perfect-assumption plan differs from base plan")
    ok(prof[1][best[2]] < prof[1][best[1]] - 0.1,
       "perfect-assumption plan loses under base reality")
    ok(best[3] == best[1],
       "doubling penalty leaves plan unchanged")
    ok(best[4] & best[1] == best[1] and best[4] != best[1],
       "doubling defect rates strictly expands plan")
    ok(prof[4][best[1]] < prof[4][best[4]] - 0.1,
       "replanning under drift gains")
    for s in (1, 3, 4):
        ok(greedy(prof[s]) == best[s],
           f"greedy optimal in scen {s}")
    ok(greedy(prof[2]) != best[2]
       and prof[2][greedy(prof[2])] < prof[2][best[2]],
       "greedy suboptimal under perfect assumption")

    # Marginals around the base optimum.
    seen_drop, seen_add = set(), set()
    for toks in lines.get("DROP", []):
        i = int(toks[1]) - 1
        seen_drop.add(i)
        close(float(toks[2]),
              prof[1][best[1]] - prof[1][best[1] ^ (1 << i)],
              f"DROP {i + 1}")
        ok(float(toks[2]) > 0, f"DROP {i + 1} positive")
    for toks in lines.get("ADD", []):
        i = int(toks[1]) - 1
        seen_add.add(i)
        close(float(toks[2]),
              prof[1][best[1] | (1 << i)] - prof[1][best[1]],
              f"ADD {i + 1}")
        ok(float(toks[2]) < 0, f"ADD {i + 1} negative")
    ok(seen_drop == {i for i in range(N) if best[1] >> i & 1},
       "DROP lines cover chosen stations")
    ok(seen_add == {i for i in range(N)
                    if not best[1] >> i & 1},
       "ADD lines cover unchosen stations")

    # Annual money at the stated volume.
    atoks = lines["ANNUAL"][0]
    afields = dict(zip(atoks[1::2], atoks[2::2]))
    ok(int(afields["vol"]) == VOL, "ANNUAL vol")
    close(float(afields["optVsFinal"]),
          VOL * (prof[1][best[1]] - prof[1][1 << 7]),
          "ANNUAL optVsFinal")
    close(float(afields["optVsNone"]),
          VOL * (prof[1][best[1]] - prof[1][0]),
          "ANNUAL optVsNone")
    close(float(afields["perfectPlanLoss"]),
          VOL * (prof[1][best[1]] - prof[1][best[2]]),
          "ANNUAL perfectPlanLoss")
    close(float(afields["driftReplanGain"]),
          VOL * (prof[4][best[4]] - prof[4][best[1]]),
          "ANNUAL driftReplanGain")

    print(f"PASS {checks}/{checks}")


if __name__ == "__main__":
    main()
