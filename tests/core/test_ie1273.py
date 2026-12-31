#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: electric vehicle
routing with battery-swap stations (step 1273,
sample samples/ie-course/evrp1273.m).  Eight
customers east and west of a depot, at most two
electric vans of capacity 14, range 34 km,
speed 0.5 km/min, five minutes service, three
swap stations at 6 minutes a swap, objective
total route time.  The Taraz script solves the
exact optimum by Pareto label-setting over
(served set, last customer) with battery
carried in the label, prices every subset as a
route from the same labels, partitions the set
into at most K routes, prices diesel,
nearest-neighbour and Clarke-Wright plans
against it, and re-solves range, swap-time,
station-closure, winter, degradation, surge,
no-station, drop-customer, traffic and
third-van scenarios exactly.

The witness lives in
samples/ie-course/evrp1273_witness.py and
shares no code with that solver: the optimum is
re-derived by exhaustive permutation x cut
enumeration with optimal swap insertion by
recursion over legs, the diesel bound and the
no-station fleet by Held-Karp DP plus set
partition, the printed routes are simulated
from their definition, heuristics are rebuilt
from their stated definitions, thresholds are
certified by tie/equality at the stated values,
and seeded small instances cross-check two
enumerations.  This guard runs that witness,
runs the sample end to end through mr.py, and
runs this same Taraz script with its data block
replaced by seeded six-customer instances
(scenario block removed) against the witness
optimum, so the script solver is certified
beyond the one printed instance.  Headline:
optimum 248.758 (east [4 1 2 3] swap after 1
at station 1, west [7 6 8 5] swap after 7 at
station 2), diesel 212.754, nearest-neighbour
286.410, Clarke-Wright 251.259, no stations
infeasible up to four vans, 314.667 with five;
swaps vanish from 44.5 km range and a third
van wins once a swap reaches 23 minutes.
"""
import importlib.util
import os
import random
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
SAMPLE = os.path.join(ROOT, "samples", "ie-course",
                      "evrp1273.m")

EXPECTED_LINES = [
    "PARAM cust 8 stations 3 Q 14 K 2 B 34 tau 6 "
    "speed 0.5 serv 5 dem 3 4 2 5 4 3 2 4",
    "MAIN total 248.758 swaps 2 makespan 129.766 "
    "routes 2",
    "ROUTE 1 seq 4 1 2 3 load 14 time 118.992 "
    "swaps 1 swapafter 1 station 1",
    "ROUTE 2 seq 7 6 8 5 load 13 time 129.766 "
    "swaps 1 swapafter 7 station 2",
    "BOUND diesel 212.754 penalty 16.9",
    "HEUR nn total 286.410 gap 15.1 routes 2 "
    "swaps 2",
    "HEUR cw total 251.259 gap 1.0 routes 2",
    "SCEN range 28 total 257.886 swaps 3",
    "SCEN range 38 total 240.062 swaps 3",
    "SCEN range 42 total 229.046 swaps 2",
    "SCEN range 44 total 221.881 swaps 1",
    "SCEN range 44.5 total 212.754 swaps 0",
    "SCEN range 46 total 212.754 swaps 0",
    "SCEN tau 0 total 234.306",
    "SCEN tau 12 total 260.758",
    "SCEN tau 24 total 284.758",
    "SCEN tau 22 k2 280.758 k3 280.758",
    "SCEN tau 23 k2 282.758 k3 282.276",
    "SCEN close 1 total 273.606",
    "SCEN close 2 total 272.551",
    "SCEN close 3 total 248.758",
    "SCEN winter total 263.653 swaps 3",
    "SCEN degrade total 257.886",
    "SCEN surge k2 Inf k3 272.665",
    "SCEN nostations k4 Inf k5 314.667",
    "SCEN drop4 total 206.639",
    "SCEN traffic total 297.948",
    "SCEN k3 total 248.758",
]


def load_witness():
    path = os.path.join(
        ROOT, "samples", "ie-course",
        "evrp1273_witness.py")
    spec = importlib.util.spec_from_file_location(
        "evrp1273_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_taraz(path):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         path],
        capture_output=True, text=True, cwd=ROOT,
        timeout=900)


def script_with_data(cust, dem, st, q, k, batt,
                     tau, speed, serv):
    """The sample script with its data block
    replaced and its scenario block removed, so a
    seeded instance runs through exactly the
    solver and heuristics the sample prints."""
    with open(SAMPLE) as fh:
        src = fh.read()
    head, rest = src.split("%DATA-BEGIN\n", 1)
    _, rest = rest.split("%DATA-END\n", 1)
    body, rest = rest.split("%SCENARIOS-BEGIN\n", 1)
    _, funcs = rest.split("%SCENARIOS-END\n", 1)

    def mat(rows):
        return "[%s]" % "; ".join(
            " ".join("%g" % v for v in row)
            for row in rows)

    data = ("cust = %s;\ndem = %s;\nst = %s;\n"
            "Q = %g;\nK = %g;\nB = %g;\ntau = %g;\n"
            "speed = %g;\nserv = %g;\n"
            % (mat(cust), mat([dem]), mat(st),
               q, k, batt, tau, speed, serv))
    return head + data + body + funcs


class Evrp1273Guard(unittest.TestCase):
    def test_witness(self):
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "samples", "ie-course",
                          "evrp1273_witness.py")],
            capture_output=True, text=True, cwd=ROOT,
            timeout=900)
        self.assertEqual(out.returncode, 0,
                         out.stdout + out.stderr)
        self.assertIn("PASS 47/47",
                      out.stdout.splitlines())

    def test_sample_end_to_end(self):
        out = run_taraz(SAMPLE)
        self.assertEqual(out.returncode, 0,
                         out.stdout + out.stderr)
        lines = [ln.strip()
                 for ln in out.stdout.splitlines()]
        for want in EXPECTED_LINES:
            self.assertIn(want, lines)

    def test_script_solver_on_small_instances(self):
        witness = load_witness()
        rng = random.Random(1273)
        for _ in range(3):
            cust = [(rng.randint(-12, 12),
                     rng.randint(-12, 12))
                    for _ in range(6)]
            dem = [rng.randint(1, 5) for _ in range(6)]
            st = [(rng.randint(-8, 8),
                   rng.randint(-8, 8))
                  for _ in range(2)]
            want = witness.solve_instance(
                cust, dem, st, 12, 2, 34, 6)
            src = script_with_data(cust, dem, st,
                                   12, 2, 34, 6,
                                   0.5, 5)
            with tempfile.NamedTemporaryFile(
                    "w", suffix=".m",
                    delete=False) as fh:
                fh.write(src)
                path = fh.name
            try:
                out = run_taraz(path)
            finally:
                os.unlink(path)
            self.assertEqual(out.returncode, 0,
                             out.stdout + out.stderr)
            lines = [ln.strip()
                     for ln in out.stdout.splitlines()]
            main = [ln for ln in lines
                    if ln.startswith("MAIN ")]
            self.assertEqual(len(main), 1, out.stdout)
            got = float(main[0].split("total ")[1]
                        .split()[0])
            self.assertAlmostEqual(got, want, places=3,
                                   msg=main[0])
            bound = [ln for ln in lines
                     if ln.startswith("BOUND ")]
            self.assertEqual(len(bound), 1, out.stdout)
            diesel = float(bound[0].split("diesel ")[1]
                           .split()[0])
            self.assertLessEqual(diesel, want + 1e-3,
                                 bound[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
