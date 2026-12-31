#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1331: lazy numeric cell column for the
cell-build loop (ext/speed/ext_speed1331.py). Differential
pre (flag cleared) vs post, bit-for-bit on `out`, plus
laziness witnesses and a loose timing witness with a
scalar-loop no-regression control. Bench: fuzz/speed1331.py.
"""
import statistics
import time
import unittest

import numpy as np

import mr

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1331_enabled
BUILD = "c=cell(1,2000); for i=1:2000; c{i}=i; end;"

CASES = [
    BUILD + " out=sum([c{:}]);",
    BUILD + " d=c; d{1}=99; out=[c{1} d{1} sum([c{:}])];",
    BUILD + " x=c{2}; x(1)=77; out=[c{2} x];",
    BUILD + " c{1}=99; out=sum([c{:}]);",
    BUILD + " t=c'; out=[size(t) sum([t{:}])];",
    BUILD + " out=[length(c) numel(c) size(c) c{5}];",
    BUILD + " v=[c{:} 5]; out=[length(v) sum(v)];",
    BUILD + " out=cellfun(@(x) x+1, c); out=sum([out{:}]);",
    "c=cell(2000,1); for i=1:2000; c{i,1}=2*i+1; end; "
    "out=[size(c) sum([c{:}]) c{3,1}];",
    "c=cell(1,2000); k=3; for i=1:2000; c{i}=k*i-1; end; "
    "out=sum([c{:}]);",
    "c=cell(1,200); for i=1:200; c{i}=1e308*i; end; "
    "out=c{2};",
    "for i=1:200; c{i,1}=i; end; out=[size(c) "
    "sum([c{:}])];",
    "c=cell(1,200); for i=1:200; c{i}=i*i; end; "
    "out=sum([c{:}]);",
    "c=cell(1,2000); for i=1:1000; c{i}=i; end; "
    "out=[c{500} isempty(c{1500})];",
    BUILD + " s=1; for i=2000:-1:1; s=s+c{i}; end; out=s;",
    "sum=3; " + BUILD + " out=sum([c{:}]);",
    BUILD + " out=c{2001};",
    BUILD + " e=c; e{1}=1; out=isequal(c, e);",
]


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v.dtype.str, v.tobytes())
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e))


class TestSpeed1331(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True

    def test_differential(self):
        for src in CASES:
            self.assertEqual(run_case(src, False),
                             run_case(src, True), src)

    def test_laziness_witnesses(self):
        ENABLED[0] = True
        it = mr.Interpreter()
        it.run(mr.parse_source(BUILD))
        c = it.env["c"]
        self.assertIs(type(c), mr._speed1331_lazy)
        self.assertIsNotNone(c._buf1331)
        for src in ("out=sum([c{:}]);",
                    "s=0; for i=1:2000; s=s+c{i}; end;",
                    "x=c{5};", "out=length(c);"):
            it.run(mr.parse_source(src))
            self.assertIsNotNone(c._buf1331, src)
        it.run(mr.parse_source("c{1}=99;"))
        self.assertIsNone(c._buf1331)
        it.run(mr.parse_source("out=sum([c{:}]);"))
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0 - 1 + 99)

    def test_build_timing_witness(self):
        it = mr.Interpreter()
        stmts = mr.parse_source(BUILD + " out=i;")
        med = {}
        for arm, enabled in (("pre", False), ("post", True),
                             ("aa", True)):
            ENABLED[0] = enabled
            ts = []
            for rep in range(25):
                t0 = time.process_time()
                it.run(stmts)
                dt = time.process_time() - t0
                if rep >= 4:
                    ts.append(dt)
            med[arm] = statistics.median(ts)
        self.assertLess(med["post"] * 3, med["pre"],
                        med)


if __name__ == "__main__":
    unittest.main()
