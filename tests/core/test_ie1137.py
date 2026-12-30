#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: mixed-model assembly
line sequencing (step 1137, ext/misc/ext_ie1137.py,
builtin carseq).

The witness is independent of the solver's DP: the
course optimum is re-derived by exhaustive enumeration
of all 900900 distinct sequences, the four scenario
optima by Dijkstra over the built-count state graph,
and the solver is checked against brute-force
permutation enumeration on 40 seeded small instances.
The three shop rules (goal chasing, levelling by model
mix, batching) are reimplemented from their stated
definitions and every printed sequence is re-costed
from the model definition.  This guard additionally
drives the builtin and its help example end to end
through mr.py and checks the named-error cases.
Headline: optimum 9.0769 against 14.4615 goal chasing
(+59.3%), 14.9231 model-mix levelling (+64.4%) and
241.4615 batching -- levelling is a horizon property,
not a position property.
"""
import heapq
import importlib.util
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
MODELS = [[4, 1, 0, 1], [3, 1, 1, 0],
          [4, 0, 0, 1], [2, 0, 1, 1]]
WEIGHTS = [2, 5, 1]
SCENARIOS = [
    ("mixshift",
     [[6, 1, 0, 1], [3, 1, 1, 0],
      [2, 0, 0, 1], [2, 0, 1, 1]], [2, 5, 1]),
    ("bottleneck", MODELS, [2, 12, 1]),
    ("double",
     [[8, 1, 0, 1], [6, 1, 1, 0],
      [8, 0, 0, 1], [4, 0, 1, 1]], [2, 5, 1]),
    ("rush", MODELS + [[2, 1, 1, 1]], [2, 5, 1]),
]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1137.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1137", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def split(models):
    return ([r[0] for r in models],
            [r[1:] for r in models])


def seq_cost(models, weights, seq):
    """Re-cost a 0-based sequence from the definition."""
    counts, opts = split(models)
    units = sum(counts)
    totals = [sum(counts[i] * opts[i][j]
                  for i in range(len(counts)))
              for j in range(len(weights))]
    cum = [0.0] * len(weights)
    cost = 0.0
    for k, i in enumerate(seq, start=1):
        for j in range(len(weights)):
            cum[j] += opts[i][j]
            cost += weights[j] * (
                cum[j] - k * totals[j] / units) ** 2
    return cost


def exhaustive(models, weights):
    """Min cost over every distinct sequence, by plain
    recursion on remaining counts.  Returns
    (best cost, number of distinct sequences)."""
    counts, opts = split(models)
    m = len(counts)
    units = sum(counts)
    totals = [sum(counts[i] * opts[i][j]
                  for i in range(m))
              for j in range(len(weights))]
    ideal = [[k * totals[j] / units
              for j in range(len(weights))]
             for k in range(units + 1)]
    best = [float("inf")]
    seen = [0]
    rem = list(counts)
    cum = [0.0] * len(weights)

    def rec(k, cost):
        if k == units:
            seen[0] += 1
            if cost < best[0]:
                best[0] = cost
            return
        row = ideal[k + 1]
        for i in range(m):
            if rem[i] > 0:
                rem[i] -= 1
                step = 0.0
                for j in range(len(weights)):
                    cum[j] += opts[i][j]
                    step += weights[j] * (
                        cum[j] - row[j]) ** 2
                rec(k + 1, cost + step)
                for j in range(len(weights)):
                    cum[j] -= opts[i][j]
                rem[i] += 1

    rec(0, 0.0)
    return best[0], seen[0]


def dijkstra(models, weights):
    """Independent optimum: Dijkstra over built-count
    states, edge cost = the position's deviation."""
    counts, opts = split(models)
    m = len(counts)
    units = sum(counts)
    totals = [sum(counts[i] * opts[i][j]
                  for i in range(m))
              for j in range(len(weights))]
    start = tuple([0] * m)
    goal = tuple(counts)
    dist = {start: 0.0}
    heap = [(0.0, start)]
    while heap:
        d, state = heapq.heappop(heap)
        if d > dist.get(state, float("inf")) + 1e-12:
            continue
        if state == goal:
            return d
        k = sum(state)
        cum = [sum(state[i] * opts[i][j]
                   for i in range(m))
               for j in range(len(weights))]
        for i in range(m):
            if state[i] < counts[i]:
                step = sum(
                    weights[j]
                    * (cum[j] + opts[i][j]
                       - (k + 1) * totals[j] / units) ** 2
                    for j in range(len(weights)))
                nxt = list(state)
                nxt[i] += 1
                nxt = tuple(nxt)
                nd = d + step
                if nd < dist.get(nxt,
                                 float("inf")) - 1e-12:
                    dist[nxt] = nd
                    heapq.heappush(heap, (nd, nxt))
    raise AssertionError("goal unreachable")


def goal_chasing(models, weights):
    counts, opts = split(models)
    m = len(counts)
    units = sum(counts)
    totals = [sum(counts[i] * opts[i][j]
                  for i in range(m))
              for j in range(len(weights))]
    rem = list(counts)
    cum = [0.0] * len(weights)
    seq = []
    for k in range(1, units + 1):
        pick = min(
            (i for i in range(m) if rem[i] > 0),
            key=lambda i: (
                sum(weights[j]
                    * (cum[j] + opts[i][j]
                       - k * totals[j] / units) ** 2
                    for j in range(len(weights))), i))
        seq.append(pick)
        rem[pick] -= 1
        for j in range(len(weights)):
            cum[j] += opts[pick][j]
    return seq


def model_level(models):
    counts, _opts = split(models)
    m = len(counts)
    units = sum(counts)
    rem = list(counts)
    done = [0] * m
    seq = []
    for k in range(1, units + 1):
        pick = max(
            (i for i in range(m) if rem[i] > 0),
            key=lambda i: (
                k * counts[i] / units - done[i], -i))
        seq.append(pick)
        rem[pick] -= 1
        done[pick] += 1
    return seq


def batching(models):
    counts, _opts = split(models)
    order = sorted(range(len(counts)),
                   key=lambda i: (-counts[i], i))
    seq = []
    for i in order:
        seq += [i] * counts[i]
    return seq


def witness_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    r = mod.solve_carseq(MODELS, WEIGHTS)
    seq0 = [i - 1 for i in r["seq"]]
    check(abs(r["cost"] - 118.0 / 13) < 1e-9,
          "solver cost is 118/13")
    check(r["seq"] == [3, 2, 1, 4, 1, 3, 2, 3, 1, 4,
                       1, 2, 3],
          "solver sequence")
    check(abs(seq_cost(MODELS, WEIGHTS, seq0)
              - r["cost"]) < 1e-9,
          "printed sequence re-costs to solver cost")
    check(r["totals"] == [7.0, 5.0, 10.0],
          "option totals 7/5/10")

    best, seen = exhaustive(MODELS, WEIGHTS)
    check(seen == 900900,
          "exhaustive saw 900900 distinct sequences")
    check(abs(best - r["cost"]) < 1e-9,
          "exhaustive optimum equals solver")
    check(abs(dijkstra(MODELS, WEIGHTS)
              - r["cost"]) < 1e-9,
          "Dijkstra optimum equals solver")

    rules = [
        ("goalchasing", goal_chasing(MODELS, WEIGHTS),
         188.0 / 13),
        ("modellevel", model_level(MODELS), 194.0 / 13),
        ("batching", batching(MODELS), 3139.0 / 13),
    ]
    for name, seq, want in rules:
        check(abs(seq_cost(MODELS, WEIGHTS, seq)
                  - want) < 1e-9,
              "rule %s costs %.4f" % (name, want))
        check(seq_cost(MODELS, WEIGHTS, seq)
              > r["cost"],
              "rule %s loses to optimum" % name)
    gc = seq_cost(MODELS, WEIGHTS,
                  goal_chasing(MODELS, WEIGHTS))
    ml = seq_cost(MODELS, WEIGHTS, model_level(MODELS))
    check(abs(100 * (gc / r["cost"] - 1) - 59.3) < 0.05,
          "goal chasing +59.3%")
    check(abs(100 * (ml / r["cost"] - 1) - 64.4) < 0.05,
          "model level +64.4%")

    for name, models, weights in SCENARIOS:
        rs = mod.solve_carseq(models, weights)
        check(abs(dijkstra(models, weights)
                  - rs["cost"]) < 1e-9,
              "scenario %s Dijkstra equals solver" % name)
        check(abs(seq_cost(models, weights,
                           [i - 1 for i in rs["seq"]])
                  - rs["cost"]) < 1e-9,
              "scenario %s sequence re-costs" % name)
    dbl = mod.solve_carseq(SCENARIOS[2][1], WEIGHTS)
    check(abs(dbl["cost"] - 2 * r["cost"]) < 1e-9
          and dbl["seq"] == r["seq"] + r["seq"],
          "double horizon repeats at twice the cost")

    rng = random.Random(1137)
    for t in range(40):
        m = rng.randint(2, 4)
        n_opt = rng.randint(1, 3)
        models = [[rng.randint(1, 3)]
                  + [rng.randint(0, 1)
                     for _ in range(n_opt)]
                  for _ in range(m)]
        weights = [rng.randint(1, 5)
                   for _ in range(n_opt)]
        rs = mod.solve_carseq(models, weights)
        brute, _seen = exhaustive(models, weights)
        check(abs(brute - rs["cost"]) < 1e-9,
              "seeded %d solver equals brute force" % t)
        counts, _opts = split(models)
        got = [0] * m
        for i in rs["seq"]:
            got[i - 1] += 1
        check(got == counts
              and abs(seq_cost(models, weights,
                               [i - 1
                                for i in rs["seq"]])
                      - rs["cost"]) < 1e-9,
              "seeded %d sequence feasible, re-costs" % t)
    return checks


def error_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    mod = load_solver()
    bad = [
        ("no models", [], WEIGHTS),
        ("row width mismatch",
         [[4, 1, 0, 1], [3, 1, 1]], WEIGHTS),
        ("negative count",
         [[-1, 1, 0, 1]] + MODELS[1:], WEIGHTS),
        ("fractional count",
         [[2.5, 1, 0, 1]] + MODELS[1:], WEIGHTS),
        ("zero units",
         [[0, 1, 0, 1], [0, 0, 1, 0]], [1, 1, 1]),
        ("negative option",
         [[4, -1, 0, 1]] + MODELS[1:], WEIGHTS),
        ("nonfinite model",
         [[4, float("inf"), 0, 1]] + MODELS[1:],
         WEIGHTS),
        ("weights wrong length", MODELS, [2, 5]),
        ("zero weight", MODELS, [2, 0, 1]),
        ("negative weight", MODELS, [2, -5, 1]),
        ("nonfinite weight", MODELS,
         [2, float("nan"), 1]),
        ("over model cap",
         [[1, 1]] * 9, [1]),
        ("over option cap",
         [[1] + [1] * 9], [1] * 9),
        ("over state cap",
         [[100, 1], [100, 0], [100, 1]], [1]),
    ]
    for label, models, weights in bad:
        try:
            mod.solve_carseq(models, weights)
            check(False, "error case: %s" % label)
        except ValueError:
            check(True, "error case: %s" % label)
    # Edge cases that must still solve exactly.
    r = mod.solve_carseq([[1, 1]], [3])
    check(r["cost"] == 0 and r["seq"] == [1],
          "single unit costs zero")
    r = mod.solve_carseq([[0, 1], [2, 0]], [1])
    check(r["seq"] == [2, 2] and r["cost"] == 0,
          "zero-count model never sequenced")
    r = mod.solve_carseq([[2, 0], [2, 0]], [5])
    check(r["cost"] == 0,
          "all-zero option column costs zero")
    r = mod.solve_carseq([[2, 1], [2, 0]], [1])
    check(r["seq"] == [1, 2, 1, 2]
          and abs(r["cost"] - 0.5) < 1e-12,
          "help example alternates at cost 0.5")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    code = ("[seq, cost, info] = carseq("
            "[4 1 0 1; 3 1 1 0; 4 0 0 1; 2 0 1 1], "
            "[2 5 1]); "
            "fprintf('COST %.4f INFO %s\\n', cost, "
            "sprintf('%d ', info)); "
            "fprintf('SEQ %s\\n', sprintf('%d ', seq));")
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0,
          "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("COST 9.0769 INFO 13 4 3 " in lines,
          "builtin prints 9.0769 / 13 4 3")
    check("SEQ 3 2 1 4 1 3 2 3 1 4 1 2 3 " in lines,
          "builtin sequence vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[seq, cost] = carseq([2 1; 2 0], [1]); "
               "fprintf('EX %.4f %s\\n', cost, "
               "sprintf('%d ', seq));"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 0.5000 1 2 1 2 " in out.stdout.splitlines(),
          "help example cost 0.5 seq 1 2 1 2")
    # Named error through the builtin, not a silent
    # approximation.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[s, c] = carseq([2.5 1; 2 0], [1]);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode != 0
          and "carseq" in (out.stdout + out.stderr),
          "fractional count is a named builtin error")
    # Course sample end to end.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         os.path.join("samples", "ie-course",
                      "carseq1137.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "sample runs")
    lines = out.stdout.splitlines()
    for want in (
            "PARAM units 13 models 4 options 3",
            "OPT cost 9.0769 seq "
            "3 2 1 4 1 3 2 3 1 4 1 2 3 ",
            "HEUR goalchasing cost 14.4615 seq "
            "1 4 1 4 1 3 2 3 2 3 1 2 3 ",
            "HEUR modellevel cost 14.9231 seq "
            "1 3 2 4 1 3 2 1 3 4 2 1 3 ",
            "HEUR batching cost 241.4615 seq "
            "1 1 1 1 3 3 3 3 2 2 2 4 4 ",
            "SCEN mixshift cost 9.3846 seq "
            "1 4 1 2 3 1 2 1 3 2 1 4 1 ",
            "SCEN bottleneck cost 16.6154 seq "
            "3 2 1 4 1 3 2 3 1 4 1 2 3 ",
            "SCEN double cost 18.1538 seq "
            "3 2 1 4 1 3 2 3 1 4 1 2 3 "
            "3 2 1 4 1 3 2 3 1 4 1 2 3 ",
            "SCEN rush cost 11.0222 seq "
            "1 4 1 2 3 5 3 2 3 5 1 4 1 2 3 "):
        check(want in lines, "sample prints: %s" % want)
    return checks


class TestIe1137(unittest.TestCase):
    def test_independent_witness(self):
        checks = witness_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("PASS %d/%d" % (len(checks), len(checks)))

    def test_named_errors_and_edges(self):
        checks = error_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1137 error checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1137 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
