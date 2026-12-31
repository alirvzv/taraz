#!/usr/bin/env python3
"""Independent witness: dynamic facility layout
(step 1265, sample samples/ie-course/
dynlayout1265.m).  Six departments in a 2x3 hall
over six periods, flows interpolating between an
early and a late product, rearrangement charged
per bay travelled at department tariffs, legacy
layout [3 6 2 5 1 4] charged on entry.

Shares no code with the Taraz solver.  Handling
and rearrangement are priced here from their
definitions with explicit department loops, and
the optimum is re-derived by a backward dynamic
program (value of holding each layout from a
period onward), the opposite direction from the
script's forward DP.  Heuristics are rebuilt
from their stated definitions with the same
lexicographic tie-break, scenario optima are
re-solved, the tariff threshold is certified
tie-robustly (dynamic strictly beats the best
static plan at 1.55x, equals it at 1.60x), and
the backward DP is cross-checked against brute
force over every layout path on seeded small
instances.  Headline: optimum 891 (handling 801
+ rearrangement 90, layouts [2 3 6 5 1 4] then
[1 3 6 4 2 5], one mid-horizon rearrangement
before period 4), static 915, greedy 941,
myopic 1074, do-nothing 1245, lower bound 780.
"""
import itertools
import math
import random
import sys

import numpy as np

FE = [[0, 30, 0, 0, 0, 3], [30, 0, 28, 0, 4, 0],
      [0, 28, 0, 26, 0, 0], [0, 0, 26, 0, 12, 0],
      [0, 4, 0, 12, 0, 10], [3, 0, 0, 0, 10, 0]]
FL = [[0, 0, 0, 26, 28, 4], [0, 0, 3, 0, 30, 0],
      [0, 3, 0, 0, 0, 10], [26, 0, 0, 0, 0, 12],
      [28, 30, 0, 0, 0, 0], [4, 0, 10, 12, 0, 0]]
W = [0, 0.2, 0.4, 0.6, 0.8, 1]
LOC = [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2)]
MOVE = [10, 14, 12, 16, 8, 8]
INIT = (2, 5, 1, 4, 0, 3)          # 0-based [3 6 2 5 1 4]
PATH_A = (1, 2, 5, 4, 0, 3)        # [2 3 6 5 1 4]
PATH_B = (0, 2, 5, 3, 1, 4)        # [1 3 6 4 2 5]
MAIN_PATH = [PATH_A] * 3 + [PATH_B] * 3

CHECKS = []


def check(name, ok):
    CHECKS.append((name, bool(ok)))
    if not ok:
        print("FAIL", name)


def dist_matrix(loc):
    return [[abs(a[0] - b[0]) + abs(a[1] - b[1])
             for b in loc] for a in loc]


def handling(assign, F, D):
    """Flow times Manhattan distance, dept loops."""
    n = len(assign)
    return sum(F[i][j] * D[assign[i]][assign[j]]
               for i in range(n)
               for j in range(i + 1, n))


def rearr(a, b, move, D):
    """Tariff for changing layout a to layout b."""
    return sum(move[i] * D[a[i]][b[i]]
               for i in range(len(a)))


def flows(fe, fl, w):
    n = len(fe)
    return [[[math.floor((1 - wt) * fe[i][j]
                          + wt * fl[i][j] + 0.5)
              for j in range(n)] for i in range(n)]
            for wt in w]


class Instance:
    """All layouts priced from the definitions,
    optimum by backward DP over layouts."""

    def __init__(self, fe, fl, w, loc, move, init):
        self.n = len(fe)
        self.T = len(w)
        self.D = dist_matrix(loc)
        self.move = move
        self.init = tuple(init)
        self.layouts = list(itertools.permutations(
            range(self.n)))
        self.index = {a: k for k, a in
                      enumerate(self.layouts)}
        self.Fs = flows(fe, fl, w)
        self.C = np.array(
            [[handling(a, F, self.D)
              for a in self.layouts] for F in self.Fs],
            dtype=float)
        self.R = np.array(
            [[rearr(a, b, move, self.D)
              for b in self.layouts]
             for a in self.layouts], dtype=float)
        self.init_idx = self.index[self.init]

    def optimum(self, Rm=None, forced_first=False):
        """Backward DP: V_t(a) = handling_t(a) +
        min_b [Rm(a, b) + V_{t+1}(b)]."""
        if Rm is None:
            Rm = self.R
        V = self.C[-1].copy()
        for t in range(self.T - 2, -1, -1):
            V = self.C[t] + (Rm + V[None, :]).min(axis=1)
        if forced_first:
            return self._forced(Rm)
        return float((Rm[self.init_idx] + V).min())

    def _tail(self, t, Rm):
        V = self.C[-1].copy()
        for s in range(self.T - 2, t - 1, -1):
            V = self.C[s] + (Rm + V[None, :]).min(axis=1)
        return V

    def _forced(self, Rm):
        # Period 1 runs in the legacy layout, no
        # entry rearrangement charged.
        if self.T == 1:
            return float(self.C[0][self.init_idx])
        tail = self._tail(1, Rm)
        return float(self.C[0][self.init_idx] + (
            Rm[self.init_idx] + tail).min())

    def price_path(self, path, Rm=None):
        if Rm is None:
            Rm = self.R
        idx = [self.index[tuple(a)] for a in path]
        total = Rm[self.init_idx, idx[0]]
        for t, k in enumerate(idx):
            total += self.C[t, k]
            if t:
                total += Rm[idx[t - 1], k]
        return float(total)

    def best_static(self, Rm=None):
        if Rm is None:
            Rm = self.R
        vals = self.C.sum(axis=0) + Rm[self.init_idx]
        k = self._lex_pick(vals)
        return float(vals[k]), self.layouts[k]

    def _lex_pick(self, vals):
        m = vals.min()
        cand = [k for k in range(len(vals))
                if vals[k] == m]
        return min(cand, key=lambda k: self.layouts[k])

    def greedy(self):
        prev, path = self.init_idx, []
        for t in range(self.T):
            k = self._lex_pick(self.C[t] + self.R[prev])
            path.append(self.layouts[k])
            prev = k
        return self.price_path(path), path

    def myopic(self):
        path = [self.layouts[self._lex_pick(self.C[t])]
                for t in range(self.T)]
        return self.price_path(path), path

    def do_nothing(self):
        return float(self.C[:, self.init_idx].sum())


def solve_instance(fe, fl, w, loc, move, init):
    """Optimum total for a seeded instance (guard)."""
    return Instance(fe, fl, w, loc, move,
                    init).optimum()


def brute_force(inst):
    """Every layout path, priced from definitions."""
    best = None
    for path in itertools.product(inst.layouts,
                                  repeat=inst.T):
        total = rearr(inst.init, path[0], inst.move,
                       inst.D)
        for t, a in enumerate(path):
            total += handling(a, inst.Fs[t], inst.D)
            if t:
                total += rearr(path[t - 1], a,
                               inst.move, inst.D)
        if best is None or total < best:
            best = total
    return best


def main():
    inst = Instance(FE, FL, W, LOC, MOVE, INIT)
    D = inst.D

    check("optimum 891", inst.optimum() == 891)
    check("printed path prices to 891",
          inst.price_path(MAIN_PATH) == 891)
    hand = [handling(a, inst.Fs[t], D)
            for t, a in enumerate(MAIN_PATH)]
    check("printed handling by period",
          hand == [132, 137, 140, 145, 130, 117]
          and sum(hand) == 801)
    rc = [rearr(INIT, MAIN_PATH[0], MOVE, D)] + [
        rearr(MAIN_PATH[t - 1], MAIN_PATH[t], MOVE, D)
        for t in range(1, 6)]
    check("printed rearrangement by period",
          rc == [48, 0, 0, 42, 0, 0] and sum(rc) == 90)
    peropt = [float(inst.C[t].min()) for t in range(6)]
    check("per-period optima and LB 780",
          peropt == [113, 135, 140, 145, 130, 117]
          and sum(peropt) == 780)
    check("first layout concedes periods 1-2, "
          "optimal 3-6",
          hand[0] > peropt[0] and hand[1] > peropt[1]
          and hand[2:] == peropt[2:])

    stot, sassign = inst.best_static()
    check("static 915 in first optimum layout",
          stot == 915 and sassign == PATH_A)
    check("greedy 941", inst.greedy()[0] == 941)
    check("myopic 1074", inst.myopic()[0] == 1074)
    check("do nothing 1245", inst.do_nothing() == 1245)

    for mult, want in [(0, 780), (0.25, 816.5),
                       (0.5, 843), (1, 891),
                       (2, 963), (4, 1059)]:
        check("mult %g total %g" % (mult, want),
              inst.optimum(mult * inst.R) == want)
    check("dynamic strictly wins at 1.55x",
          inst.optimum(1.55 * inst.R)
          < inst.best_static(1.55 * inst.R)[0])
    check("static ties optimum at 1.60x",
          inst.optimum(1.60 * inst.R)
          == inst.best_static(1.60 * inst.R)[0])

    # Breakdown: department 5 (index 4) down in
    # period 4 -- zero its flows that period only.
    inst_b = Instance(FE, FL, W, LOC, MOVE, INIT)
    F4 = [row[:] for row in inst_b.Fs[3]]
    for j in range(6):
        F4[4][j] = F4[j][4] = 0
    inst_b.Fs[3] = F4
    inst_b.C = np.array(
        [[handling(a, F, D) for a in inst_b.layouts]
         for F in inst_b.Fs], dtype=float)
    check("breakdown replan 824",
          inst_b.optimum() == 824)
    check("breakdown keep path 840",
          inst_b.price_path(MAIN_PATH) == 840)
    check("breakdown delays move to period 5",
          inst_b.price_path([PATH_A] * 4
                            + [PATH_B] * 2) == 824)

    inst_s = Instance(FE, FL, [0, 0.4, 0.8, 1, 1, 1],
                      LOC, MOVE, INIT)
    check("surge replan 843", inst_s.optimum() == 843)
    check("surge keep path 865",
          inst_s.price_path(MAIN_PATH) == 865)
    check("surge pulls move to period 3",
          inst_s.price_path([PATH_A] * 2
                            + [PATH_B] * 4) == 843)

    check("no window 926",
          inst.optimum(forced_first=True) == 926)
    check("no window path prices to 926",
          inst.price_path([INIT, PATH_A, PATH_A,
                           PATH_B, PATH_B, PATH_B])
          - rearr(INIT, INIT, MOVE, D) == 926)

    nP = len(inst.layouts)
    Rf = inst.R + 25 * (np.ones((nP, nP)) - np.eye(nP))
    check("fixed charge optimum 940 static",
          inst.optimum(Rf) == 940
          and inst.best_static(Rf)[0] == 940)
    check("fixed charge main path 941",
          inst.price_path(MAIN_PATH, Rf) == 941)

    inst_h = Instance(FE, FL, W + [1, 1], LOC, MOVE,
                      INIT)
    check("horizon 8 total 1125",
          inst_h.optimum() == 1125)
    check("horizon 8 move still period 4",
          inst_h.price_path([PATH_A] * 3
                            + [PATH_B] * 5) == 1125)

    rng = random.Random(1265)
    for trial in range(4):
        n = 4
        fe = [[0] * n for _ in range(n)]
        fl = [[0] * n for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                fe[i][j] = fe[j][i] = rng.randint(0, 30)
                fl[i][j] = fl[j][i] = rng.randint(0, 30)
        loc = [(0, 0), (0, 1), (1, 0), (1, 1)]
        move = [rng.randint(4, 20) for _ in range(n)]
        init = list(range(n))
        rng.shuffle(init)
        small = Instance(fe, fl, [0, 0.5, 1], loc,
                         move, init)
        check("seeded %d DP == brute force" % trial,
              small.optimum() == brute_force(small))

    failed = [name for name, ok in CHECKS if not ok]
    print("PASS %d/%d" % (len(CHECKS) - len(failed),
                          len(CHECKS)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
