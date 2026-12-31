#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1352: tiled Rust matmul for plain float64
A*B (ext/speed/ext_speed1352.py). Differential pre (flag
cleared) vs post, bit-for-bit on `out` (dtype/shape/bytes,
or same error type+message), plus hits and timing witnesses.
When calibration disabled the kernel (optimised BLAS
machine) the differential still must hold and the hits /
timing witnesses are skipped. Bench: fuzz/bench1352.py.
Run with TARAZ_SPEED1352_SYNC=1 for determinism; without it
the first eligible multiply may delegate while the kernel
builds, so the hits witness warms up first."""
import os
import statistics
import time
import unittest

import numpy as np

os.environ.setdefault("TARAZ_SPEED1352_SYNC", "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1352_enabled
HITS = mr._speed1352_hits
STATE = mr._speed1352_state

CASES = [
    "A=sin((1:100)'*(1:100)); out=A*A;",
    "A=reshape(sin(1:37*53),37,53); "
    "B=reshape(cos(1:53*41),53,41); out=A*B;",
    "A=reshape(sin(1:10000),100,100); out=A*A';",
    "A=reshape(sin(1:10000),100,100); out=A'*A;",
    "A=ones(100,100); out=(A+A)*A;",
    # non-finite / signed zero: sequential mul/add order
    "A=zeros(50,50); A(1,1)=inf; A(2,2)=-0; B=eye(50); "
    "B(1,1)=0; out=A*B;",
    "A=nan(40,40); B=ones(40,40); out=A*B;",
    "A=reshape(sin(1:1600),40,40)*1e308; B=eye(40)*10; "
    "out=A*B;",
    # delegate: mismatch, small, scalar scale, complex, int,
    # logical, elementwise, missing, skinny below gate
    "A=ones(100,30); B=ones(31,100); out=A*B;",
    "A=ones(8,8); out=A*A;",
    "A=2; B=ones(100,100); out=A*B;",
    "A=(1+2i)*ones(50,50); B=ones(50,50); out=A*B;",
    "A=int32(ones(50,50)); B=ones(50,50); out=A*B;",
    "A=true(50,50); B=ones(50,50); out=A*B;",
    "A=ones(100,100); out=A.*A;",
    "out=missing*missing2;",
    "A=ones(100,100); B=ones(100,2); out=A*B;",
    "s=1; for i=1:1000; s=s*1.001; end; out=s;",
    # function local and anonymous-function operands
    "function out=f(A)\n B=A;\n out=A*B;\nend\n"
    "A=ones(50,50); out=f(A);",
    "f=@(A) A*A; A=ones(50,50); out=f(A);",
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


class TestSpeed1352(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True

    def test_differential(self):
        for src in CASES:
            self.assertEqual(run_case(src, False),
                             run_case(src, True), src)

    def _warm(self, it, prog):
        ENABLED[0] = True
        for _ in range(50):
            it.run(prog)
            if STATE["status"] in ("ready", "disabled",
                                   "failed"):
                break
            time.sleep(0.1)

    def test_hits_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("A=sin((1:100)'*(1:100));"))
        prog = mr.parse_source("out=A*A;")
        self._warm(it, prog)
        if STATE["status"] != "ready":
            self.skipTest(f"kernel {STATE['status']}: "
                          f"{STATE['error']} calib="
                          f"{STATE['calib']}")
        ENABLED[0] = False
        h = HITS[0]
        it.run(prog)
        self.assertEqual(HITS[0], h)
        ENABLED[0] = True
        it.run(prog)
        self.assertGreater(HITS[0], h)

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("A=sin((1:100)'*(1:100));"))
        prog = mr.parse_source("out=A*A;")
        self._warm(it, prog)
        if STATE["status"] != "ready":
            self.skipTest(f"kernel {STATE['status']}")
        med = {}
        for arm, enabled in (("pre", False), ("post", True),
                             ("pre2", False)):
            ENABLED[0] = enabled
            ts = []
            for rep in range(21):
                t0 = time.process_time()
                it.run(prog)
                dt = time.process_time() - t0
                if rep >= 3:
                    ts.append(dt)
            med[arm] = statistics.median(ts)
        self.assertLess(med["post"] * 2, med["pre"], med)


if __name__ == "__main__":
    unittest.main()
