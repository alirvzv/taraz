#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: truck-drone tandem
delivery / flying sidekick TSP (step 1069,
ext/misc/ext_ie1069.py).

The workflow runs through Taraz itself: the script below
is written to a temp .m and executed with taraz_cli.py.
It prices the worked example (eight customers, depot at
the origin, truck Manhattan speed 1, drone Euclidean
speed 2, endurance 30), a nearest-neighbour truck-only
rule computed in Taraz, the exact truck-only tour
(endurance too small for any sortie), endurance and
drone-speed sweeps, a congested-truck scenario and every
single-customer drop.

Nothing is recomputed with Taraz code.  Every printed
optimum is re-derived by exhaustive depth-first
enumeration of action sequences (launch choices and drive
choices, admissible return bounds) -- a different method
from the solver's label-setting DP over subsets, sharing
no code.  The printed plan is simulated stop by stop:
every customer served once, each sortie inside the
endurance, waits only at rendezvous, makespan equal to
the printed optimum.  The nearest-neighbour number is
recomputed in Python with the stated tie rule.  Then the
ext solver is stressed directly on random small instances
against the same enumeration, with plan simulation and
named-error checks, plus register-level validation
through the CLI.
Headline: optimum 94.472 against 156 exact truck-only
and 172 for nearest neighbour; endurance 16 raises the
optimum to 132.
"""
import importlib.util
import math
import os
import random
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))

C0 = [(4, -9), (14, 13), (-14, -11), (14, -7),
      (13, 13), (-6, 9), (-9, 16), (10, -15)]
DEPOT = (0, 0)
TRUCK_SVC, DRONE_SVC, LAUNCH, RECOVER = 2.0, 1.0, 1.0, 1.0

SCRIPT = r"""
% Truck-drone tandem delivery (step 1069): eight customers,
% one truck on the road grid, one drone flying straight.
C = [4 -9; 14 13; -14 -11; 14 -7; 13 13; -6 9; -9 16; 10 -15];
depot = [0 0];

[c, r, s] = truckdrone(C, depot, 1, 2, 30);
fprintf('BASE %.6f\n', c);
fprintf('ROUTE %s\n', sprintf('%g ', r));
for i = 1:size(s, 1)
  fprintf('SORTIE %g %g %g\n', s(i, 1), s(i, 2), s(i, 3));
end

% nearest-neighbour truck-only rule, ties to the lowest index
pts = [depot; C];
left = 2:9;  % rows of pts; row 1 is the depot
node = 1;
t = 0;
while ~isempty(left)
  d = abs(pts(left, 1) - pts(node, 1)) ...
    + abs(pts(left, 2) - pts(node, 2));
  [dmin, pos] = min(d);
  t = t + dmin + 2;
  node = left(pos);
  left(pos) = [];
end
t = t + abs(pts(node, 1)) + abs(pts(node, 2));
fprintf('NN %.6f\n', t);

% exact truck-only tour: endurance too small for any sortie
c = truckdrone(C, depot, 1, 2, 0.001);
fprintf('TRUCKONLY %.6f\n', c);

for E = [16 20 25 40]
  c = truckdrone(C, depot, 1, 2, E);
  fprintf('ENDUR %g %.6f\n', E, c);
end
for vd = [1 1.5 2.5 3]
  c = truckdrone(C, depot, 1, vd, 30);
  fprintf('VDRONE %g %.6f\n', vd, c);
end
c = truckdrone(C, depot, 0.8, 2, 30);
fprintf('CONGESTED %.6f\n', c);

for i = 1:8
  keep = [1:i-1, i+1:8];
  c = truckdrone(C(keep, :), depot, 1, 2, 30);
  fprintf('DROP %d %.6f\n', i, c);
end
"""


def load_solver():
    path = os.path.join(ROOT, "ext", "misc",
                        "ext_ie1069.py")
    spec = importlib.util.spec_from_file_location(
        "ext_ie1069", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.solve_truckdrone


def brute(customers, depot, vt, vd, endurance):
    """Exhaustive action-sequence enumeration: at every
    state try every launch and every drive.  No labels, no
    memoisation; pruning only by an admissible bound (the
    truck must still get home, and if the drone is away
    the truck must still meet it and then get home)."""
    n = len(customers)
    pts = [depot] + list(customers)

    def tt(a, b):
        return (abs(pts[a][0] - pts[b][0])
                + abs(pts[a][1] - pts[b][1])) / vt

    def ft(a, b):
        return math.hypot(pts[a][0] - pts[b][0],
                          pts[a][1] - pts[b][1]) / vd

    full = (1 << n) - 1
    best = [float("inf")]

    def dfs(mask, node, dk, clock, darr):
        lb = clock + tt(node, 0)
        if dk >= 0:
            lb = max(lb, darr + RECOVER + tt(dk, 0))
        if lb >= best[0] - 1e-12:
            return
        if mask == full:
            if dk == -1:
                best[0] = min(best[0], clock + tt(node, 0))
            elif dk == 0:
                best[0] = min(
                    best[0],
                    max(clock + tt(node, 0), darr) + RECOVER)
            return
        un = [j for j in range(1, n + 1)
              if not mask >> (j - 1) & 1]
        if dk == -1:
            for j in un:
                for k in un + [0]:
                    if k == j:
                        continue
                    flight = ft(node, j) + DRONE_SVC + ft(j, k)
                    if flight <= endurance + 1e-12:
                        dfs(mask | (1 << (j - 1)), node, k,
                            clock + LAUNCH,
                            clock + LAUNCH + flight)
        for j in un:
            arr = clock + tt(node, j)
            ndk, ndarr = dk, darr
            if dk == j:
                arr = max(arr, darr) + RECOVER
                ndk, ndarr = -1, -1.0
            dfs(mask | (1 << (j - 1)), j, ndk,
                arr + TRUCK_SVC, ndarr)

    dfs(0, 0, -1, 0.0, -1.0)
    return best[0]


def simulate(customers, depot, vt, vd, endurance,
             route, sorties):
    """Replay a returned plan; return its makespan, or
    None if the plan is infeasible or serves anyone twice
    or not at all."""
    n = len(customers)
    pts = [depot] + list(customers)

    def tt(a, b):
        return (abs(pts[a][0] - pts[b][0])
                + abs(pts[a][1] - pts[b][1])) / vt

    def ft(a, b):
        return math.hypot(pts[a][0] - pts[b][0],
                          pts[a][1] - pts[b][1]) / vd

    if not route or route[0] != 0 or route[-1] != 0:
        return None
    served = []
    pending = list(sorties)   # sorties in launch order
    clock = 0.0
    airborne = None           # (rendezvous, arrival)
    for pos, node in enumerate(route):
        if pos > 0:
            clock += tt(route[pos - 1], node)
        if airborne is not None and airborne[0] == node:
            clock = max(clock, airborne[1]) + RECOVER
            airborne = None
        if node != 0:
            served.append(node)
            clock += TRUCK_SVC
        # launch every sortie that starts at this stop,
        # in order; only one can be airborne at a time
        while pending and pending[0][0] == node:
            if airborne is not None:
                return None
            _, j, k = pending.pop(0)
            flight = ft(node, j) + DRONE_SVC + ft(j, k)
            if flight > endurance + 1e-9:
                return None
            served.append(j)
            airborne = (k, clock + LAUNCH + flight)
            clock += LAUNCH
    if pending or airborne is not None:
        return None
    if sorted(served) != list(range(1, n + 1)):
        return None
    return clock


def nn_cost(customers, depot):
    pts = [depot] + list(customers)
    left = set(range(1, len(customers) + 1))
    node, t = 0, 0.0
    while left:
        j = min(left, key=lambda j: (
            abs(pts[node][0] - pts[j][0])
            + abs(pts[node][1] - pts[j][1]), j))
        t += (abs(pts[node][0] - pts[j][0])
              + abs(pts[node][1] - pts[j][1]) + TRUCK_SVC)
        node = j
        left.remove(j)
    return t + abs(pts[node][0]) + abs(pts[node][1])


def script_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write(SCRIPT)
        script = fh.name
    try:
        out = subprocess.run(
            [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
             script],
            capture_output=True, text=True, cwd=ROOT,
            timeout=600)
    finally:
        os.unlink(script)
    check(out.returncode == 0, "script runs: %s" % out.stderr)
    by = {}
    for line in out.stdout.splitlines():
        tok = line.split()
        if tok:
            by.setdefault(tok[0], []).append(tok)

    def val(tag, idx=0):
        return float(by[tag][idx][1])

    base = val("BASE")
    check(abs(base - brute(C0, DEPOT, 1, 2, 30)) < 1e-6,
          "base optimum vs enumeration")
    route = [int(float(x)) for x in by["ROUTE"][0][1:]]
    sorties = [tuple(int(float(x)) for x in tok[1:4])
               for tok in by.get("SORTIE", [])]
    sim = simulate(C0, DEPOT, 1, 2, 30, route, sorties)
    check(sim is not None and abs(sim - base) < 1e-6,
          "printed plan simulates to the printed optimum")
    check(abs(val("NN") - nn_cost(C0, DEPOT)) < 1e-6,
          "nearest neighbour vs Python")
    check(abs(val("TRUCKONLY")
              - brute(C0, DEPOT, 1, 2, 0.001)) < 1e-6,
          "exact truck-only vs enumeration")
    for tok in by.get("ENDUR", []):
        e, c = float(tok[1]), float(tok[2])
        check(abs(c - brute(C0, DEPOT, 1, 2, e)) < 1e-6,
              "endurance %g vs enumeration" % e)
    for tok in by.get("VDRONE", []):
        vd, c = float(tok[1]), float(tok[2])
        check(abs(c - brute(C0, DEPOT, 1, vd, 30)) < 1e-6,
              "drone speed %g vs enumeration" % vd)
    check(abs(val("CONGESTED")
              - brute(C0, DEPOT, 0.8, 2, 30)) < 1e-6,
          "congested truck vs enumeration")
    for tok in by.get("DROP", []):
        i, c = int(tok[1]), float(tok[2])
        rest = [x for k, x in enumerate(C0) if k != i - 1]
        check(abs(c - brute(rest, DEPOT, 1, 2, 30)) < 1e-6,
              "drop %d vs enumeration" % i)
    check(len(by.get("ENDUR", [])) == 4
          and len(by.get("VDRONE", [])) == 4
          and len(by.get("DROP", [])) == 8,
          "all scenario lines printed")
    return checks


def random_checks():
    checks = []

    def check(ok, label):
        checks.append((bool(ok), label))
        if not ok:
            print("FAIL", label)

    solve = load_solver()
    rng = random.Random(1069)
    for trial in range(120):
        n = rng.randint(1, 6)
        cust = [(rng.randint(-16, 16), rng.randint(-16, 16))
                for _ in range(n)]
        depot = (rng.randint(-4, 4), rng.randint(-4, 4))
        vt = rng.choice([0.8, 1.0, 1.25])
        vd = rng.choice([1.0, 1.5, 2.0, 3.0])
        endur = rng.choice([0.001, 8.0, 14.0, 22.0, 40.0])
        cost, route, sorties = solve(cust, depot, vt, vd, endur)
        want = brute(cust, depot, vt, vd, endur)
        sim = simulate(cust, depot, vt, vd, endur,
                       route, sorties)
        check(abs(cost - want) < 1e-9
              and sim is not None
              and abs(sim - cost) < 1e-9,
              "random %d n=%d vt=%g vd=%g E=%g"
              % (trial, n, vt, vd, endur))

    for label, args in [
            ("nine customers refused",
             ([(i, i) for i in range(9)], DEPOT, 1, 2, 30)),
            ("zero truck speed refused",
             (C0, DEPOT, 0, 2, 30)),
            ("negative drone speed refused",
             (C0, DEPOT, 1, -2, 30)),
            ("zero endurance refused",
             (C0, DEPOT, 1, 2, 0))]:
        try:
            solve(*args)
            check(False, label)
        except ValueError:
            check(True, label)

    # register-level validation through the CLI
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", delete=False) as fh:
        fh.write("c = truckdrone([4 -9; 14 13], [0 0], "
                 "1, 0, 30);\n")
        bad = fh.name
    try:
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "taraz_cli.py"), bad],
            capture_output=True, text=True, cwd=ROOT,
            timeout=600)
        check(out.returncode != 0
              and "truckdrone" in out.stderr,
              "CLI rejects zero drone speed by name")
    finally:
        os.unlink(bad)
    return checks


class TestIe1069(unittest.TestCase):
    def test_script_against_witness(self):
        checks = script_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1069 script checks %d/%d"
              % (len(checks), len(checks)))

    def test_random_instances_vs_witness(self):
        checks = random_checks()
        failed = [label for ok, label in checks if not ok]
        self.assertEqual(failed, [])
        print("ie1069 random witness checks %d/%d"
              % (len(checks), len(checks)))


if __name__ == "__main__":
    unittest.main()
