#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: dynamic facility
layout (step 1265, sample
samples/ie-course/dynlayout1265.m).  Six
departments in a 2x3 hall over six periods, flows
interpolating between an early and a late product,
rearrangement charged per bay travelled at
department tariffs, legacy layout [3 6 2 5 1 4]
charged on entry.  The Taraz script prices all
720 layouts under every period and every layout
pair under the tariff, solves the exact optimum
by forward dynamic programming over layouts,
prices static, greedy one-step, myopic and
do-nothing plans against it, and re-solves
tariff-scale, breakdown, surge, no-window,
fixed-charge and extended-horizon scenarios
exactly.

The witness lives in
samples/ie-course/dynlayout1265_witness.py and
shares no code with that solver: handling and
rearrangement are priced from their definitions
with explicit department loops, the optimum is
re-derived by a backward dynamic program,
heuristics are rebuilt from their definitions
with the same lexicographic tie-break, the
tariff threshold is certified tie-robustly, and
the DP is cross-checked against brute force over
every layout path on seeded small instances.
This guard runs that witness, runs the sample end
to end through mr.py, and runs this same Taraz
script with its data block replaced by seeded
five-department instances (scenario block
removed) against the witness optimum, so the
script solver is certified beyond the one printed
instance.  Headline: optimum 891 (handling 801 +
rearrangement 90, one mid-horizon rearrangement
before period 4), static 915, greedy 941, myopic
1074, do-nothing 1245, lower bound 780; dynamic
plan dies just past 1.55x the stated tariff.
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
                      "dynlayout1265.m")

EXPECTED_LINES = [
    "PARAM depts 6 locs 6 periods 6 perms 720 "
    "init 3 6 2 5 1 4 move 10 14 12 16 8 8",
    "MAIN total 891 handling 801 rearr 90 "
    "layouts 2 deptmoves 7 changeperiods 1 4",
    "PERIOD 1 assign 2 3 6 5 1 4 handling 132 "
    "rearr 48",
    "PERIOD 2 assign 2 3 6 5 1 4 handling 137 "
    "rearr 0",
    "PERIOD 3 assign 2 3 6 5 1 4 handling 140 "
    "rearr 0",
    "PERIOD 4 assign 1 3 6 4 2 5 handling 145 "
    "rearr 42",
    "PERIOD 5 assign 1 3 6 4 2 5 handling 130 "
    "rearr 0",
    "PERIOD 6 assign 1 3 6 4 2 5 handling 117 "
    "rearr 0",
    "BOUND lb 780 below 12.5 peropt 113 135 140 "
    "145 130 117",
    "HEUR static total 915 gap 2.7 "
    "assign 2 3 6 5 1 4",
    "HEUR greedy total 941 gap 5.6 layouts 2",
    "HEUR myopic total 1074 gap 20.5 layouts 3",
    "HEUR donothing total 1245 gap 39.7",
    "SCEN mult 0 total 780 layouts 3 deptmoves 18",
    "SCEN mult 0.25 total 816.5 layouts 3 "
    "deptmoves 9",
    "SCEN mult 0.5 total 843 layouts 3 deptmoves 9",
    "SCEN mult 1 total 891 layouts 2 deptmoves 7",
    "SCEN mult 2 total 963 layouts 1 deptmoves 3",
    "SCEN mult 4 total 1059 layouts 1 deptmoves 3",
    "SCEN threshold mult 1.60",
    "SCEN breakdown dept 5 period 4 replan 824 "
    "keep 840 saving 16 changeperiods 1 5",
    "SCEN surge replan 843 keep 865 saving 22 "
    "changeperiods 1 3",
    "SCEN nowindow total 926 delta 35 "
    "changeperiods 2 4",
    "SCEN fixedcharge 25 total 940 layouts 1 "
    "mainpath 941",
    "SCEN horizon 8 total 1125 changeperiods 1 4",
]


def load_witness():
    path = os.path.join(
        ROOT, "samples", "ie-course",
        "dynlayout1265_witness.py")
    spec = importlib.util.spec_from_file_location(
        "dynlayout1265_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_taraz(path):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         path],
        capture_output=True, text=True, cwd=ROOT,
        timeout=600)


def script_with_data(fe, fl, w, loc, move, init):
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

    data = ("Fe = %s;\nFl = %s;\nw = %s;\n"
            "loc = %s;\nmove = %s;\ninit = %s;\n"
            % (mat(fe), mat(fl),
               mat([w]), mat(loc), mat([move]),
               mat([init])))
    return head + data + body + funcs


class DynLayout1265Guard(unittest.TestCase):
    def test_witness(self):
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "samples", "ie-course",
                          "dynlayout1265_witness.py")],
            capture_output=True, text=True, cwd=ROOT,
            timeout=600)
        self.assertEqual(out.returncode, 0,
                         out.stdout + out.stderr)
        self.assertIn("PASS 34/34",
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
        rng = random.Random(1265)
        n = 5
        loc = [(0, c) for c in range(n)]
        w = [0, 0.25, 0.5, 0.75, 1]
        for _ in range(3):
            fe = [[0] * n for _ in range(n)]
            fl = [[0] * n for _ in range(n)]
            for i in range(n):
                for j in range(i + 1, n):
                    fe[i][j] = fe[j][i] = \
                        rng.randint(0, 30)
                    fl[i][j] = fl[j][i] = \
                        rng.randint(0, 30)
            move = [rng.randint(4, 20)
                    for _ in range(n)]
            init = list(range(1, n + 1))
            rng.shuffle(init)
            want = witness.solve_instance(
                fe, fl, w, loc, move,
                [a - 1 for a in init])
            src = script_with_data(fe, fl, w, loc,
                                   move, init)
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
            self.assertEqual(got, want, main[0])
            bound = [ln for ln in lines
                     if ln.startswith("BOUND ")]
            self.assertEqual(len(bound), 1, out.stdout)
            lb = float(bound[0].split("lb ")[1]
                       .split()[0])
            self.assertLessEqual(lb, want + 1e-6,
                                 bound[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
