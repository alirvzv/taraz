#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact forest
harvest scheduling with green-up adjacency (step
1200, sample samples/ie-course/harvest1200.m; no
builtin exists yet, so the exact branch and bound
is written in the Taraz script itself from
existing constructs).

The witness lives in
samples/ie-course/harvest1200_witness.py and
shares no code with that branch and bound: the
course optimum and six scenario optima are
re-derived by a mixed-integer program (SciPy/
HiGHS), the MILP formulation is checked against
brute-force enumeration on 20 seeded small
instances, and the two planner rules are
reimplemented from their stated definitions.
This guard runs that witness, runs the sample end
to end through mr.py, and runs this same Taraz
script with its data block replaced by seeded
small instances (and two edge cases) against
brute-force enumeration, so the script solver is
certified beyond the one printed instance.
Headline: optimum 805 with 8 of 9 stands cut,
against 696 / 6 for value-density greedy (13.5%
below) and 570 / 6 for period-by-period greedy
(29.2% below).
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
                      "harvest1200.m")

EXPECTED_LINES = [
    "PARAM stands 9 periods 4 cap 30 edges 12",
    "OPT total 805 harvested 8 nodes 533",
    "ASSIGN 2 4 1 4 1 3 0 3 1",
    "PERIODAREA 30 16 22 24",
    "HEUR density total 696 harvested 6",
    "HEUR period total 570 harvested 6",
    "SCEN cap24 total 764 harvested 7",
    "SCEN cap38 total 924 harvested 9",
    "SCEN greenup0 total 940 harvested 9",
    "SCEN noAdj total 959 harvested 9",
    "SCEN protect9 total 722 harvested 7",
    "SCEN discountShock total 687 harvested 8",
]


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "harvest1200_witness.py")
    spec = importlib.util.spec_from_file_location(
        "harvest1200_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_taraz(path):
    out = subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         path],
        capture_output=True, text=True, cwd=ROOT,
        timeout=600)
    return out


def script_with_data(values, area, adj, cap,
                     greenup):
    """The sample script with its data block
    replaced and its scenario block removed, so a
    seeded instance runs through exactly the
    solver and planner rules the sample prints."""
    with open(SAMPLE) as fh:
        src = fh.read()
    head, rest = src.split("%DATA-BEGIN\n", 1)
    _, rest = rest.split("%DATA-END\n", 1)
    body, rest = rest.split("%SCENARIOS-BEGIN\n", 1)
    _, funcs = rest.split("%SCENARIOS-END\n", 1)

    def mat(rows):
        return "[" + "; ".join(
            " ".join(str(x) for x in row)
            for row in rows) + "]"

    data = ("V = %s;\narea = %s;\nadj = %s;\n"
            "cap = %d;\ngreenup = %d;\n"
            % (mat(values), mat([area]), mat(adj),
               cap, greenup))
    return head + data + body + funcs


class Harvest1200Guard(unittest.TestCase):
    def test_witness(self):
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "samples", "ie-course",
                          "harvest1200_witness.py")],
            capture_output=True, text=True, cwd=ROOT,
            timeout=600)
        self.assertEqual(out.returncode, 0,
                         out.stdout + out.stderr)
        self.assertIn("PASS 40/40",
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
        rng = random.Random(1200)
        cases = []
        for _ in range(6):
            n, periods = 7, 3
            values = [[rng.randint(20, 160)
                       for _ in range(periods)]
                      for _ in range(n)]
            area = [rng.randint(6, 16)
                    for _ in range(n)]
            adj = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(i + 1, n):
                    if rng.random() < 0.35:
                        adj[i][j] = adj[j][i] = 1
            cases.append((values, area, adj,
                          rng.randint(18, 34),
                          rng.choice([0, 1])))
        # Edge cases: nothing worth cutting, and a
        # single stand.
        cases.append(([[0, 0], [0, 0], [0, 0]],
                      [10, 10, 10],
                      [[0, 1, 0], [1, 0, 1],
                       [0, 1, 0]],
                      30, 1))
        cases.append(([[40, 55]], [12], [[0]], 30, 1))
        for values, area, adj, cap, greenup in cases:
            want_total, want_harv = \
                witness.brute_optimum(
                    values, area, adj, cap, greenup)
            src = script_with_data(values, area, adj,
                                   cap, greenup)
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
            opt = [ln.strip() for ln in
                   out.stdout.splitlines()
                   if ln.strip().startswith("OPT ")]
            self.assertEqual(len(opt), 1, out.stdout)
            fields = opt[0].split()
            self.assertEqual(int(fields[2]),
                             want_total, opt[0])
            self.assertEqual(int(fields[4]),
                             want_harv, opt[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
