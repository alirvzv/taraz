#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard + independent witness: bike-share
rebalancing with one capacity-limited truck
(step 1279, sample samples/ie-course/
bike1279.m).  Eight stations around a depot,
current bikes against evening-peak targets
(total surplus = total deficit = 23), one truck
of capacity 7 starting empty, 1.2 per km, 0.35
handling per bike moved, closing penalty 9 per
bike of shortage and 4 per bike of excess.
The Taraz script solves the exact optimum by
dynamic programming over (visited set, last
station, load, trip) with moves restricted
toward target, prices the capacity-11 bound,
do-nothing, nearest-neighbour and angle-sweep
plans against it, and re-solves capacity,
shortage-penalty, travel-cost, excess-penalty,
handling, surge, station-closure and second-
trip scenarios exactly.

The witness lives in
samples/ie-course/bike1279_witness.py and
shares no code with that solver: the optimum
is re-derived by backward recursion with the
full move range allowed at every station, so
the toward-target restriction is certified
rather than assumed; the printed route is
simulated from its definition, heuristics are
rebuilt from their stated definitions,
thresholds are certified by station 8 entering
the route between shortage penalty 2.5 and 2.8
and by the truck staying home at 5 per km,
capacity saturation by equality at 11 and 23,
and seeded small instances cross-check the
recursion against exhaustive permutation
enumeration.  This guard runs that witness,
runs the sample end to end through mr.py, and
runs this same Taraz script with its data
block replaced by seeded six-station instances
(scenario block removed) against the witness
optimum, so the script solver is certified
beyond the one printed instance.  Headline:
optimum 105.670 (route 4 5 6 1 7 8 2 3, one
surplus bike stranded and one deficit dock
short at capacity 7), capacity-11 bound
89.639, do-nothing 299.000, nearest-neighbour
114.739, sweep 144.495, capacity 8 clears the
imbalance, second trip buys nothing.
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
                      "bike1279.m")

EXPECTED_LINES = [
    "PARAM stations 8 Q 7 K 1 ckm 1.2 h 0.35 "
    "ps 9 pe 4",
    "MAIN total 105.670 km 64.392 travel 77.270 "
    "handling 15.400 penalty 13.000 visited 8 "
    "endload 0",
    "ROUTE seq 4 5 6 1 7 8 2 3",
    "ROUTE delta -6 5 -5 6 -4 4 -7 7",
    "FINAL inv 8 5 8 4 7 6 5 5",
    "FINAL short 1 excess 1",
    "BOUND cap11 total 89.639 gap 17.9",
    "HEUR nothing total 299.000 gap 183.0",
    "HEUR nn total 114.739 gap 8.6 seq 4 3 2 1 7 8 6 5",
    "HEUR sweep total 144.495 gap 36.7 seq 4 3 2 8 1 7 6 5",
    "SCEN cap 5 total 140.692 penalty 52.000",
    "SCEN cap 6 total 116.092 penalty 26.000",
    "SCEN cap 8 total 93.370 penalty 0.000",
    "SCEN cap 10 total 93.370 penalty 0.000",
    "SCEN ps 2.5 total 97.874 visited 7",
    "SCEN ps 2.8 total 99.470 visited 8",
    "SCEN ps 14 total 110.670 visited 8",
    "SCEN ckm 2.4 total 182.941 visited 8",
    "SCEN ckm 4.5 total 297.260 visited 4",
    "SCEN ckm 5 total 299.000 visited 0",
    "SCEN pe 9 total 108.734",
    "SCEN h 1 total 134.270",
    "SCEN surge total 163.492 penalty 72.000",
    "SCEN close6 total 121.959",
    "SCEN close8 total 98.970",
    "SCEN k2 total 105.670 visited 8",
]


def load_witness():
    path = os.path.join(
        ROOT, "samples", "ie-course",
        "bike1279_witness.py")
    spec = importlib.util.spec_from_file_location(
        "bike1279_witness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_taraz(path):
    return subprocess.run(
        [sys.executable, os.path.join(ROOT, "mr.py"),
         path],
        capture_output=True, text=True, cwd=ROOT,
        timeout=900)


def script_with_data(st, q, k, ckm, h, ps, pe):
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

    data = ("st = %s;\nQ = %g;\nK = %g;\n"
            "ckm = %g;\nh = %g;\nps = %g;\npe = %g;\n"
            % (mat(st), q, k, ckm, h, ps, pe))
    return head + data + body + funcs


class Bike1279Guard(unittest.TestCase):
    def test_witness(self):
        out = subprocess.run(
            [sys.executable,
             os.path.join(ROOT, "samples", "ie-course",
                          "bike1279_witness.py")],
            capture_output=True, text=True, cwd=ROOT,
            timeout=900)
        self.assertEqual(out.returncode, 0,
                         out.stdout + out.stderr)
        self.assertIn("PASS 60/60",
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
        rng = random.Random(1279)
        for _ in range(3):
            st = []
            for _ in range(6):
                cur = rng.randint(0, 12)
                tgt = rng.randint(0, 12)
                cap = max(cur, tgt) + rng.randint(0, 4)
                st.append((rng.randint(-10, 10),
                           rng.randint(-10, 10),
                           cur, tgt, cap))
            want = witness.solve_instance(
                st, 6, 1.2, 0.35, 9, 4, 1)
            src = script_with_data(st, 6, 1, 1.2,
                                   0.35, 9, 4)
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
            cap_bound = float(
                bound[0].split("total ")[1].split()[0])
            self.assertLessEqual(cap_bound,
                                 want + 1e-3, bound[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
