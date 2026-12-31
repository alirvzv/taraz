#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: quay crane section
assignment (step 1259, sample
samples/ie-course/quay1259.m).  Twelve bays with
move counts and priority weights, three cranes on
one rail parked at bays 3/6/9 making 26/20/30
moves per hour, travel 6 bays per hour; each crane
owns a contiguous section containing its parking
bay and visits its bays in any order, objective
weighted delay plus 8 per hour of berth time.  The
Taraz script solves the exact section optimum by
cut enumeration over Pareto-DP section frontiers,
prices equal-section sweep, equal-section WSPT,
move-balanced WSPT and priority list scheduling
against it, and re-solves rush/cancel/breakdown/
fourth-crane/upgrade/congestion/berth-price
scenarios exactly.

The witness lives in
samples/ie-course/quay1259_witness.py and shares no
code with that solver: the optimum is proved by
brute force over cut combinations and visiting
orders, heuristics are rebuilt from their
definitions, a contiguity-free lower bound of
213.27 is certified by subset DP, scenario optima
are brute-force exact, and the Pareto-DP method is
cross-checked against brute force on seeded small
instances.  This guard runs that witness, runs the
sample end to end through mr.py, and runs this same
Taraz script with its data block replaced by seeded
nine-bay instances (scenario block removed)
against brute-force enumeration, so the script
solver is certified beyond the one printed
instance.  Headline: optimum 229.66 at cuts 3/6
(sections 3/3/6 bays, loads 175/200/260 moves),
equal-section WSPT 264.05, move-balanced WSPT
249.80, list scheduling 220.55 but crossing and
infeasible; losing the slow crane costs 273.65, a
fourth crane brings 194.24.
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
                      "quay1259.m")

EXPECTED_LINES = [
    "PARAM bays 12 cranes 3 moves 635 weightsum 31 "
    "V 6 lam 8 rates 26,20,30 parks 3,6,9",
    "MAIN obj 229.66 wcost 144.33 cmax 10.67 "
    "cuts 3,6,12 seqs 2,3,1|4,5,6|12,11,10,8,7,9 "
    "fins 7.40,10.67,10.33 costs 30.58,31.92,81.83",
    "HEUR eqsweep obj 326.90 wcost 211.56 cmax 14.42 "
    "feasible 1 cuts 4,8,12 "
    "seqs 1,2,3,4|5,6,7,8|9,10,11,12 "
    "fins 9.29,14.42,5.17",
    "HEUR eqwspt obj 264.05 wcost 146.05 cmax 14.75 "
    "feasible 1 cuts 4,8,12 "
    "seqs 2,4,3,1|8,7,5,6|12,10,11,9 "
    "fins 9.46,14.75,6.00",
    "HEUR balwspt obj 249.80 wcost 148.47 cmax 12.67 "
    "feasible 1 cuts 4,7,12 "
    "seqs 2,4,3,1|7,5,6|12,8,10,11,9 "
    "fins 9.46,12.67,7.83",
    "HEUR balloads 220,240,175",
    "HEUR list obj 220.55 wcost 139.22 cmax 10.17 "
    "feasible 0 seqs 2,4,3,1|8,11,9,6|12,10,7,5 "
    "fins 9.46,10.17,9.83",
    "BOUND lb 120.68 secondpart 230.30 "
    "secondcuts 4,6,12",
    "SCEN rush12 obj 251.33 keepold 258.99 "
    "wcost 157.99 cmax 11.67 cuts 3,6,12 "
    "seqs 2,3,1|4,5,6|8,10,11,12,9,7 "
    "fins 7.40,10.67,11.67",
    "SCEN cancel7 obj 193.99 wcost 118.30 cmax 9.46 "
    "cuts 4,6,12 seqs 2,4,3,1|5,6|8,12,11,10,9 "
    "fins 9.46,8.08,7.17",
    "SCEN breakdown2 obj 273.65 wcost 170.68 "
    "cmax 12.87 cuts 5,12 "
    "seqs 2,3,4,5,1|12,11,10,9,8,7,6 "
    "fins 12.87,12.67",
    "SCEN crane4 obj 194.24 wcost 118.55 cmax 9.46 "
    "cuts 4,6,9,12 "
    "seqs 2,4,3,1|5,6|8,7,9|12,11,10 "
    "fins 9.46,8.08,5.67,5.08",
    "SENS upgrade2 obj 209.21 wcost 133.52 cmax 9.46 "
    "cuts 4,7,12 seqs 2,4,3,1|7,5,6|8,12,11,10,9 "
    "fins 9.46,9.24,7.17",
    "SENS v3 obj 254.49 wcost 163.83 cmax 11.33 "
    "cuts 3,6,12 seqs 2,3,1|4,5,6|10,12,11,9,8,7 "
    "fins 8.06,11.33,11.33",
    "SENS lam16 obj 310.30 wcost 150.30 cmax 10.00 "
    "cuts 4,6,12 seqs 2,4,3,1|5,6|12,11,10,9,8,7 "
    "fins 9.46,8.08,10.00",
]


def load_witness():
    path = os.path.join(ROOT, "samples", "ie-course",
                        "quay1259_witness.py")
    spec = importlib.util.spec_from_file_location(
        "quay1259_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_taraz(path):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         path],
        capture_output=True, text=True, cwd=ROOT,
        timeout=600)


def script_with_data(w, u):
    """The sample script with its data block replaced
    and its scenario block removed, so a seeded
    instance runs through exactly the solver and
    heuristics the sample prints."""
    with open(SAMPLE) as fh:
        src = fh.read()
    head, rest = src.split("%DATA-BEGIN\n", 1)
    _, rest = rest.split("%DATA-END\n", 1)
    body, rest = rest.split("%SCENARIOS-BEGIN\n", 1)
    _, funcs = rest.split("%SCENARIOS-END\n", 1)
    data = ("W = [%s];\nU = [%s];\n"
            "RATE = [26 20 30];\nPARK = [2 5 7];\n"
            "V = 6;\nLAM = 8;\n"
            % (" ".join(str(x) for x in w),
               " ".join(str(x) for x in u)))
    return head + data + body + funcs


class Quay1259Guard(unittest.TestCase):
    def test_witness(self):
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "samples", "ie-course",
                          "quay1259_witness.py")],
            capture_output=True, text=True, cwd=ROOT,
            timeout=600)
        self.assertEqual(out.returncode, 0,
                         out.stdout + out.stderr)
        self.assertIn("PASS 32/32",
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
        rng = random.Random(1259)
        for _ in range(4):
            n = 9
            w = [5 * rng.randint(5, 18)
                 for _ in range(n)]
            u = [rng.choice([1, 2, 3, 5])
                 for _ in range(n)]
            want = witness.brute_opt(
                w, u, list(range(1, n + 1)),
                [26, 20, 30], [2, 5, 7], 6.0, 8.0)[0]
            src = script_with_data(w, u)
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
            got = float(main[0].split("obj ")[1]
                        .split()[0])
            self.assertAlmostEqual(got, want, delta=0.01,
                                   msg=main[0])
            seqs = main[0].split("seqs ")[1].split()[0]
            bays = sorted(
                int(x) for part in seqs.split("|")
                for x in part.split(","))
            self.assertEqual(bays, list(range(1, n + 1)),
                             main[0])
            for tag in ("eqsweep", "eqwspt", "balwspt"):
                heur = [ln for ln in lines
                        if ln.startswith("HEUR " + tag)]
                self.assertEqual(len(heur), 1,
                                 out.stdout)
                hobj = float(heur[0].split("obj ")[1]
                             .split()[0])
                feas = int(heur[0].split("feasible ")[1]
                           .split()[0])
                if feas:
                    self.assertGreaterEqual(
                        hobj, got - 0.01, heur[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
