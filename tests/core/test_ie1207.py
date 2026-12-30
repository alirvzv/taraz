#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: exact reservoir
operation by dynamic programming (step 1207,
sample samples/ie-course/reservoir1207.m; no
builtin exists yet, so the exact backward DP over
integer storage levels is written in the Taraz
script itself from existing constructs).

The witness lives in
samples/ie-course/reservoir1207_witness.py and
shares no code with that dynamic program: the
course optimum and six scenario optima are
re-derived by a mixed-integer program (SciPy/
HiGHS), the MILP formulation is checked against
brute-force enumeration of every release sequence
on 20 seeded small instances, and the two operator
rules are reimplemented from their stated
definitions.  This guard runs that witness, runs
the sample end to end through mr.py, and runs this
same Taraz script with its data block replaced by
seeded small instances (and two edge cases)
against brute-force enumeration, so the script
solver is certified beyond the one printed
instance.  Headline: optimum 644 with releases
[0 6 12 12 14 16 14 10], shortage 22, against 395
for demand-first (38.7% below, same delivered
volume and shortage) and 87 for max-release
(86.5% below).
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
                      "reservoir1207.m")

EXPECTED_LINES = [
    "PARAM periods 8 cap 50 s0 15 rmax 18 supply 84 demand 106",
    "OPT total 644 shortage 22 delivered 84 spill 0",
    "RELEASE 0 6 12 12 14 16 14 10",
    "STORAGE 15 33 49 49 41 29 15 4 0",
    "HEUR demand total 395 shortage 22 delivered 84",
    "HEUR max total 87 shortage 41 delivered 65",
    "SCEN cap35 total 574",
    "SCEN cap70 total 644",
    "SCEN drought total 374",
    "SCEN vterm8 total 647 endstorage 11",
    "SCEN rmax12 total 542",
    "SCEN peakEarly total 600",
]


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "reservoir1207_witness.py")
    spec = importlib.util.spec_from_file_location(
        "reservoir1207_witness", path)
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


def script_with_data(inflow, demand, price, cap, s0,
                     rmax, qpen, vterm):
    """The sample script with its data block
    replaced and its scenario block removed, so a
    seeded instance runs through exactly the
    solver and operator rules the sample prints."""
    with open(SAMPLE) as fh:
        src = fh.read()
    head, rest = src.split("%DATA-BEGIN\n", 1)
    _, rest = rest.split("%DATA-END\n", 1)
    body, rest = rest.split("%SCENARIOS-BEGIN\n", 1)
    _, funcs = rest.split("%SCENARIOS-END\n", 1)

    def vec(xs):
        return "[" + " ".join(str(x) for x in xs) + "]"

    data = ("inflow = %s;\ndemand = %s;\n"
            "price = %s;\ncap = %d;\ns0 = %d;\n"
            "rmax = %d;\nqpen = %d;\nvterm = %d;\n"
            % (vec(inflow), vec(demand), vec(price),
               cap, s0, rmax, qpen, vterm))
    return head + data + body + funcs


class Reservoir1207Guard(unittest.TestCase):
    def test_witness(self):
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "samples", "ie-course",
                          "reservoir1207_witness.py")],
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
        rng = random.Random(1207)
        cases = []
        for _ in range(6):
            periods = 4
            cap = rng.randint(6, 12)
            cases.append((
                [rng.randint(0, 8)
                 for _ in range(periods)],
                [rng.randint(0, 8)
                 for _ in range(periods)],
                [rng.randint(0, 9)
                 for _ in range(periods)],
                cap,
                rng.randint(0, cap),
                rng.randint(1, 7),
                rng.randint(0, 5),
                rng.randint(0, 5)))
        # Edge cases: no water and no demand, and a
        # single period.
        cases.append(([0, 0], [0, 0], [5, 5],
                      10, 0, 4, 3, 2))
        cases.append(([7], [5], [9], 10, 3, 6, 4, 1))
        for (inflow, demand, price, cap, s0, rmax,
             qpen, vterm) in cases:
            want = witness.brute_optimum(
                inflow, demand, price, cap, s0, rmax,
                qpen, vterm)
            src = script_with_data(
                inflow, demand, price, cap, s0, rmax,
                qpen, vterm)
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
            self.assertEqual(int(fields[2]), want,
                             opt[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
