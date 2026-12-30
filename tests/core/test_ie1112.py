#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: open-pit ultimate pit
limit as maximum closure (step 1112, ext/misc/
ext_ie1112.py, builtin pitclosure).

No optimum is recomputed with Taraz code and no method
is shared with the solver: the solver is Picard's
reduction to a minimum s-t cut (Dinic max flow), while
this witness re-derives every optimum -- base case and
all five scenarios -- by brute-force enumeration of all
2^18 subsets, keeping only precedence-closed ones, with
no flow or cut anywhere.  The two operator rules are
reimplemented from their stated definitions, the solver
is stressed on 40 seeded random small pits against the
same enumeration, named-error cases are checked, and
the builtin is driven end to end through mr.py -e.
Headline: optimum 76 (thousand dollars) against 59 by
"mine every positive block and whatever it drags along"
(-22.4%) and 56 by greedy marginal value (-26.3%); the
naive ceiling, the sum of positive values, is 204 and
certifies nothing -- the enumeration does.
"""
import importlib.util
import os
import random
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
# Net block values, thousand dollars; waste negative.
VALUES = [50, -10, 20, 20, -30, 40, -55, 18, 12, -20,
          15, -5, -5, 9, -4, 6, 14, -16]
# (block, predecessor), 0-based: block 3 and 4 share the
# waste block 5; rich block 6 sits under waste 7; blocks
# 8 and 9 share waste 10; block 11 chains through 12, 13.
PREC = [(0, 1), (2, 4), (3, 4), (5, 6), (7, 9), (8, 9),
        (10, 11), (11, 12), (13, 14), (16, 17)]


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1112.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1112", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def brute_optimum(values, prec):
    """Enumerate every subset; keep the closed ones.
    Returns (best value, best mask)."""
    n = len(values)
    best, best_mask = 0.0, 0
    for mask in range(1 << n):
        if any((mask >> a) & 1 and not (mask >> b) & 1
               for a, b in prec):
            continue
        total = sum(values[i] for i in range(n)
                    if (mask >> i) & 1)
        if total > best:
            best, best_mask = total, mask
    return best, best_mask


def closure_of(seed, prec):
    s = set(seed)
    changed = True
    while changed:
        changed = False
        for a, b in prec:
            if a in s and b not in s:
                s.add(b)
                changed = True
    return s


def rule_all_positive(values, prec):
    s = closure_of(
        [i for i, v in enumerate(values) if v > 0], prec)
    return sum(values[i] for i in s), s


def rule_greedy(values, prec):
    s = set()
    for i in sorted(range(len(values)),
                    key=lambda i: -values[i]):
        if values[i] <= 0 or i in s:
            continue
        add = closure_of({i}, prec) - s
        if sum(values[j] for j in add) > 0:
            s |= add
    return sum(values[i] for i in s), s


def scenarios():
    sunk = list(VALUES)
    sunk[4] = 0
    rich = list(VALUES)
    rich[5] = 60
    deep = list(VALUES)
    deep[1] = -55
    return {
        "price20": [v * 1.2 if v > 0 else v
                    for v in VALUES],
        "waste50": [v * 1.5 if v < 0 else v
                    for v in VALUES],
        "wsunk": sunk,
        "c60": rich,
        "dwaste55": deep,
    }


EXPECTED = {"base": 76.0, "price20": 106.8,
            "waste50": 44.0, "wsunk": 106.0,
            "c60": 81.0, "dwaste55": 36.0}


def base_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver().solve_pitclosure
    r = solve(VALUES, PREC)
    best, _mask = brute_optimum(VALUES, PREC)
    check(best == EXPECTED["base"],
          "brute optimum is the printed 76")
    check(r["total"] == best, "solver total vs brute")
    check(r["sel"] == [i + 1 in
                       {1, 2, 3, 4, 5, 8, 9, 10, 11,
                        12, 13, 14, 15, 16}
                       for i in range(18)],
          "optimal pit is the printed 14 blocks")
    check(all(not r["sel"][a] or r["sel"][b]
              for a, b in PREC), "optimal pit is closed")
    check(r["cut"] == r["posbound"] - r["total"] == 128,
          "cut = posbound - total = 128")
    check(r["posbound"] == 204, "naive ceiling 204")
    check(r["mined"] == 14 and r["blocks"] == 18
          and r["arcs"] == 10, "info counts")

    total1, s1 = rule_all_positive(VALUES, PREC)
    check(total1 == 59 and len(s1) == 18,
          "all-positive rule mines all 18 for 59")
    check(abs(100.0 * (76 - 59) / 76 - 22.4) < 0.05,
          "all-positive gap 22.4%")
    total2, s2 = rule_greedy(VALUES, PREC)
    check(total2 == 56
          and s2 == {0, 1, 10, 11, 12, 13, 14, 15},
          "greedy rule 56 on 8 blocks")
    check(abs(100.0 * (76 - 56) / 76 - 26.3) < 0.05,
          "greedy gap 26.3%")
    # The two shared-waste pairs each lose alone, gain
    # together -- the mechanism both rules miss or pay.
    check(20 - 30 < 0 and 20 + 20 - 30 == 10,
          "blocks 3,4 share waste 5: -10 alone, +10 pair")
    check(18 - 20 < 0 and 12 - 20 < 0
          and 18 + 12 - 20 == 10,
          "blocks 8,9 share waste 10: lose alone, +10 pair")
    check(40 - 55 == -15 and 14 - 16 == -2,
          "rich traps 6 and 17 net -15 and -2")

    for name, vals in scenarios().items():
        r = solve(vals, PREC)
        best, _ = brute_optimum(vals, PREC)
        check(abs(best - EXPECTED[name]) < 1e-9,
              "SCEN %s brute is the printed value" % name)
        check(abs(r["total"] - best) < 1e-9,
              "SCEN %s solver vs brute" % name)
        check(all(not r["sel"][a] or r["sel"][b]
                  for a, b in PREC),
              "SCEN %s pit is closed" % name)
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver().solve_pitclosure
    rng = random.Random(1112)
    for trial in range(40):
        n = rng.randint(6, 13)
        values = [rng.randint(-30, 40) for _ in range(n)]
        prec = [(a, b) for a in range(n)
                for b in range(n)
                if a != b and rng.random() < 0.12]
        best, _ = brute_optimum(values, prec)
        r = solve(values, prec)
        check(abs(r["total"] - best) < 1e-9,
              "random %d total vs brute" % trial)
        check(all(not r["sel"][a] or r["sel"][b]
                  for a, b in prec)
              and abs(sum(v for v, s
                          in zip(values, r["sel"]) if s)
                      - r["total"]) < 1e-9
              and r["total"] >= 0,
              "random %d pit closed, total honest" % trial)

    bad = [
        ([], [], "empty pit"),
        ([1, float("inf")], [], "infinite value"),
        ([1, float("nan")], [], "nan value"),
        ([1, 2], [(0, 2)], "predecessor out of range"),
        ([1, 2], [(-1, 0)], "negative index"),
        ([1, 2], [(0, 0)], "self predecessor"),
        ([1, 2], [(0.5, 1)], "non-integer index"),
    ]
    for values, prec, label in bad:
        try:
            solve(values, prec)
            check(False, "error %s" % label)
        except ValueError:
            check(True, "error %s" % label)
    # All-waste pit: the empty pit wins, total 0.
    r = solve([-5, -3], [(0, 1)])
    check(r["total"] == 0 and not any(r["sel"]),
          "all-waste pit stays unmined")
    return checks


def builtin_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    vals = " ".join(str(v) for v in VALUES)
    prec = "; ".join("%d %d" % (a + 1, b + 1)
                      for a, b in PREC)
    code = ("[sel, tot, cut, info] = pitclosure("
            "[%s], [%s]); "
            "fprintf('TOT %%g CUT %%g MINED %%g\\n', "
            "tot, cut, sum(sel)); "
            "fprintf('SEL'); fprintf(' %%g', sel); "
            "fprintf('\\n');" % (vals, prec))
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", code],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "builtin runs via mr.py -e")
    lines = out.stdout.splitlines()
    check("TOT 76 CUT 128 MINED 14" in lines,
          "builtin prints 76 / 128 / 14")
    sel_rows = [[int(t) for t in ln.split()]
                for ln in lines
                if len(ln.split()) == 18
                and set(ln.split()) <= {"0", "1"}]
    want = [1 if i + 1 in {1, 2, 3, 4, 5, 8, 9, 10, 11,
                           12, 13, 14, 15, 16} else 0
            for i in range(18)]
    check(sel_rows == [want], "builtin sel vector")
    # Help example from the docstring, run as printed.
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         "-e", "[sel, tot] = pitclosure([20 20 -30], "
               "[1 3; 2 3]); fprintf('EX %g\\n', tot);"],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0
          and "EX 10" in out.stdout.splitlines(),
          "help example: pair under shared waste = 10")
    return checks


class TestIe1112(unittest.TestCase):
    def test_base_against_witness(self):
        checks = base_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1112 base checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1112 random witness checks %d/%d"
              % (len(checks), len(checks)))

    def test_builtin_end_to_end(self):
        checks = builtin_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1112 builtin checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
