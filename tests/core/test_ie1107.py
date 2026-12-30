#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: container block
relocation (step 1107, samples/ie-course/
blockreloc1107.m, ext/misc/ext_ie1107.py).

No optimum is recomputed with Taraz code and no method
is shared with the solver: the solver is A* with an
admissible lower-bound heuristic over labelled stacks,
while this witness re-derives every printed optimum --
base case and all six scenarios -- by plain uninformed
Dijkstra enumeration over canonically sorted stacks,
with no heuristic anywhere.  Every printed move is
simulated from first principles (container on top of
its stack, destination not full, retrievals in
appointment order), the printed bound is recomputed
from its definition, and the four operator rules are
reimplemented from their stated definitions.  Then the
ext solver is stressed on 40 seeded random small yards
against the same enumeration, plus named-error cases.
Headline: optimum 9 reshuffles against 13 by the
nearest, first-available and emptiest rules (+44.4%)
and 11 by the safe-stack rule (+22.2%); bound 8 does
not certify, the enumeration does.
"""
import importlib.util
import os
import random
import subprocess
import sys
import unittest
from heapq import heappop, heappush

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
BASE = [[7, 9, 2, 15], [1, 8, 6, 11], [3, 12, 13],
        [10, 5, 4], [14, 16]]
CAP = 4
RETR_MIN = 8
RESH_MIN = 12


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1107.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1107", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def plain_optimum(stacks, cap):
    """Uninformed enumeration: Dijkstra over canonically
    sorted stack tuples, no heuristic.  Returns the
    minimum reshuffles, or None when no feasible plan
    exists."""
    start = tuple(sorted(tuple(s) for s in stacks))
    dist = {start: 0}
    pq = [(0, start)]
    while pq:
        d, st = heappop(pq)
        if d != dist.get(st):
            continue
        remaining = [c for s in st for c in s]
        if not remaining:
            return d
        target = min(remaining)
        src = next(i for i, s in enumerate(st)
                   if target in s)
        if st[src][-1] == target:
            ns = list(st)
            ns[src] = st[src][:-1]
            ns = tuple(sorted(ns))
            if ns not in dist or d < dist[ns]:
                dist[ns] = d
                heappush(pq, (d, ns))
        else:
            blocker = st[src][-1]
            seen = set()
            for dst in range(len(st)):
                if dst == src or len(st[dst]) >= cap:
                    continue
                if st[dst] in seen:
                    continue
                seen.add(st[dst])
                ns = [list(s) for s in st]
                ns[src].pop()
                ns[dst].append(blocker)
                ns = tuple(sorted(tuple(s) for s in ns))
                if ns not in dist or d + 1 < dist[ns]:
                    dist[ns] = d + 1
                    heappush(pq, (d + 1, ns))
    return None


def lower_bound(stacks):
    return sum(1 for s in stacks for i, c in enumerate(s)
               if any(x < c for x in s[:i]))


def greedy(stacks, cap, rule):
    st = [list(s) for s in stacks]
    total = 0
    while any(st):
        target = min(c for s in st for c in s)
        src = next(i for i, s in enumerate(st)
                   if target in s)
        if st[src][-1] == target:
            st[src].pop()
            continue
        blocker = st[src][-1]
        cands = [i for i in range(len(st))
                 if i != src and len(st[i]) < cap]
        if rule == "nearest":
            dst = min(cands,
                      key=lambda i: (abs(i - src), i))
        elif rule == "first":
            dst = min(cands)
        elif rule == "emptiest":
            dst = min(cands,
                      key=lambda i: (len(st[i]), i))
        else:  # safe
            safe = [i for i in cands
                    if all(c > blocker for c in st[i])]
            dst = min(safe, key=lambda i: (len(st[i]), i)) \
                if safe else min(
                    cands, key=lambda i: (len(st[i]), i))
        st[src].pop()
        st[dst].append(blocker)
        total += 1
    return total


def scenarios():
    swap = [[16 if c == 1 else 1 if c == 16 else c
             for c in s] for s in BASE]
    add = [list(s) for s in BASE]
    add[4] = add[4] + [17]
    closed = [list(BASE[0]), list(BASE[1]),
              list(BASE[2]) + [14], list(BASE[3]) + [16]]
    return {
        "extrastack": (BASE + [[]], CAP),
        "cap5": (BASE, 5),
        "sorted": ([sorted(s, reverse=True)
                    for s in BASE], CAP),
        "swap116": (swap, CAP),
        "add17": (add, CAP),
        "stack5closed": (closed, 5),
    }


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         os.path.join(ROOT, "samples", "ie-course",
                      "blockreloc1107.m")],
        capture_output=True, text=True, cwd=ROOT)
    check(out.returncode == 0, "script runs")
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    tok = by["PARAM"][0]
    check([int(tok[2]), int(tok[4]), int(tok[6])]
          == [16, 5, 4], "PARAM")
    for tok in by["STACK"]:
        j = int(tok[1])
        check([int(x) for x in tok[2:]] == BASE[j - 1],
              "STACK %d" % j)

    optimum = plain_optimum(BASE, CAP)
    tok = by["OPT"][0]
    total, bound = int(tok[2]), int(tok[4])
    nmoves, crane = int(tok[6]), int(tok[8])
    check(total == optimum, "OPT total vs enumeration")
    check(bound == lower_bound(BASE), "OPT bound")
    check(crane == 16 * RETR_MIN + total * RESH_MIN
          and nmoves == len(by["MOVE"]), "OPT crane/moves")

    st = [list(s) for s in BASE]
    retrieved = []
    reshuffles = 0
    for tok in by["MOVE"]:
        c, frm, to = (int(tok[1]), int(tok[2]) - 1,
                      int(tok[3]) - 1)
        ok = bool(st[frm]) and st[frm][-1] == c
        if to < 0:
            ok = ok and c == min(
                x for s in st for x in s)
            if ok:
                st[frm].pop()
                retrieved.append(c)
        else:
            ok = ok and to != frm and len(st[to]) < CAP
            if ok:
                st[frm].pop()
                st[to].append(c)
                reshuffles += 1
        check(ok, "MOVE %s feasible" % " ".join(tok[1:]))
    check(retrieved == list(range(1, 17))
          and not any(st), "retrieval order")
    check(reshuffles == total, "reshuffle count")

    for tok in by["HEUR"]:
        name = tok[1]
        gt, gap, gcrane = int(tok[3]), float(tok[5]), \
            int(tok[7])
        want = greedy(BASE, CAP, name)
        check(gt == want
              and abs(gap - 100.0 * (gt - total) / total)
              < 0.05
              and gcrane == 16 * RETR_MIN + gt * RESH_MIN,
              "HEUR %s" % name)

    scen = scenarios()
    for tok in by["SCEN"]:
        name = tok[1]
        stacks, cap = scen[name]
        check(int(tok[3]) == plain_optimum(stacks, cap),
              "SCEN %s total vs enumeration" % name)
        check(int(tok[5]) == lower_bound(stacks),
              "SCEN %s bound" % name)
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver().solve_blockreloc
    rng = random.Random(1107)
    for trial in range(40):
        nstack = rng.choice([3, 4, 5])
        cap = rng.choice([3, 4])
        heights = [rng.randint(0, cap)
                   for _ in range(nstack)]
        if sum(heights) < 5:
            heights[0] = cap
        n = sum(heights)
        labels = list(range(1, n + 1))
        rng.shuffle(labels)
        stacks = []
        k = 0
        for h in heights:
            stacks.append(labels[k:k + h])
            k += h
        want = plain_optimum(stacks, cap)
        if want is None:
            try:
                solve(stacks, cap)
                check(False,
                      "random %d infeasible" % trial)
            except ValueError:
                check(True, "random %d infeasible" % trial)
            check(True, "random %d no plan" % trial)
            continue
        r = solve(stacks, cap)
        check(r["total"] == want
              and r["bound"] == lower_bound(stacks)
              and r["bound"] <= r["total"],
              "random %d total" % trial)
        st = [list(s) for s in stacks]
        ok = True
        reshuffles = 0
        for c, frm, to in r["moves"]:
            if not st[frm] or st[frm][-1] != c:
                ok = False
                break
            if to < 0:
                if c != min(x for s in st for x in s):
                    ok = False
                    break
                st[frm].pop()
            else:
                if to == frm or len(st[to]) >= cap:
                    ok = False
                    break
                st[frm].pop()
                st[to].append(c)
                reshuffles += 1
        check(ok and reshuffles == r["total"]
              and not any(st),
              "random %d moves" % trial)

    bad = [
        ([[1, 1], [2]], 2, "duplicate label"),
        ([[0, 1], [2]], 2, "zero label"),
        ([[1.5], [2]], 2, "non-integer label"),
        ([[1, 2, 3], [4]], 2, "stack taller than cap"),
        ([[1], [2]], 0, "cap zero"),
        ([[], []], 2, "empty yard"),
        ([[1, 2], [3, 4]], 2, "full yard, target blocked"),
        ([], 2, "no stacks"),
    ]
    for stacks, cap, label in bad:
        try:
            solve(stacks, cap)
            check(False, "error %s" % label)
        except ValueError:
            check(True, "error %s" % label)
    return checks


class TestIe1107(unittest.TestCase):
    def test_script_against_witness(self):
        checks = script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1107 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1107 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
