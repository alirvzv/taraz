#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1348: direct sum/length/numel over [c{:}]
and assembly for materialised lazy cells
(ext/speed/ext_speed1348.py). Differential pre (flag
cleared) vs post, bit-for-bit on `out`, plus a hits
witness and a loose timing witness on the materialised
form (the resurrected ~3.8 ms core path). Bench:
fuzz/speed1348.py.
"""
import statistics
import time
import unittest

import numpy as np

import mr

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1348_enabled
HITS = mr._speed1348_hits
LAZY = "c=cell(1,2000); for i=1:2000; c{i}=i; end; "
MAT = LAZY + "x=cellfun(@(v) v, c); "
PLAIN = "c=num2cell(1:2000); "

CASES = [
    LAZY + "out=sum([c{:}]);",
    LAZY + "out=[length([c{:}]) numel([c{:}])];",
    LAZY + "out=[c{:}]; out=[out(1) out(2000) sum(out)];",
    MAT + "out=sum([c{:}]);",
    MAT + "out=[length([c{:}]) numel([c{:}])];",
    MAT + "v=[c{:}]; out=[v(1) v(2000) sum(v)];",
    MAT + "c{1}=99; out=sum([c{:}]);",
    "c=cell(2000,1); for i=1:2000; c{i,1}=2*i+1; end; "
    "x=cellfun(@(v) v, c); out=sum([c{:}]);",
    PLAIN + "out=sum([c{:}]);",
    PLAIN + "out=[length([c{:}]) numel([c{:}])];",
    # accuracy witness: long-double accumulation (step 27)
    "c=num2cell([1e16 ones(1,200) -1e16]); "
    "out=sum([c{:}]);",
    "c=num2cell([inf -inf ones(1,100)]); "
    "out=sum([c{:}]);",
    "c=num2cell([nan ones(1,100)]); out=sum([c{:}]);",
    # mixed / non-scalar contents: delegate whole
    PLAIN + "c{2}=[1 2]; out=sum([c{:}]);",
    PLAIN + "c{2}=[]; out=sum([c{:}]);",
    PLAIN + "c{2}=true; out=sum([c{:}]);",
    PLAIN + "c{2}=1+2i; out=sum([c{:}]);",
    PLAIN + "c{2}=int32(5); out=sum([c{:}]);",
    MAT + "c{2}=[1 2]; out=sum([c{:}]);",
    # shadowing, extra args, multi-segment, small: delegate
    "sum=3; " + LAZY + "out=sum([c{:}]);",
    LAZY + "out=sum([c{:}], 2);",
    LAZY + "out=sum([c{:} c{:}]);",
    "c=num2cell(1:10); out=sum([c{:}]);",
    LAZY + "out=sum([missing{:}]);",
]


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v.dtype.str, v.shape, v.tobytes())
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e))


class TestSpeed1348(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True

    def test_differential(self):
        for src in CASES:
            self.assertEqual(run_case(src, False),
                             run_case(src, True), src)

    def test_hits_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(MAT))
        prog = mr.parse_source("out=sum([c{:}]);")
        ENABLED[0] = False
        h = HITS[0]
        it.run(prog)
        self.assertEqual(HITS[0], h)
        ENABLED[0] = True
        it.run(prog)
        self.assertGreater(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)

    def test_materialised_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(MAT))
        prog = mr.parse_source("out=sum([c{:}]);")
        med = {}
        for arm, enabled in (("pre", False), ("post", True),
                             ("aa", True)):
            ENABLED[0] = enabled
            ts = []
            for rep in range(15):
                t0 = time.process_time()
                it.run(prog)
                dt = time.process_time() - t0
                if rep >= 3:
                    ts.append(dt)
            med[arm] = statistics.median(ts)
        self.assertLess(med["post"] * 3, med["pre"], med)


if __name__ == "__main__":
    unittest.main()
