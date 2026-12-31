#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1359: x87 long-double pairwise kernel for
top-level y=sum(var)/y=mean(var) on a ready float64 vector
(ext/speed/ext_speed1359.py). Differential pre (flag
cleared) vs post, bit-for-bit on `out` (dtype/shape/bytes,
or same error type+message), plus hits and timing
witnesses. When calibration disabled the kernel (or the
machine has no x87/rustc) the differential still must hold
and the hits/timing witnesses are skipped. Bench:
fuzz/bench1359.py. Run with TARAZ_SPEED1359_SYNC=1 for
determinism; without it the first eligible sum may
delegate while the kernel builds, so the hits witness
warms up first."""
import os
import statistics
import tempfile
import time
import unittest

import numpy as np

os.environ.setdefault("TARAZ_SPEED1359_SYNC", "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1359_enabled
HITS = mr._speed1359_hits
STATE = mr._speed1359_state

CASES = [
    "vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=mean(vv);",
    "vv=(1:2000)'; out=sum(vv);",
    "vv=(1:2000)'; out=mean(vv);",
    "vv=sin(1:2000).*exp(cos(1:2000)*20); out=sum(vv);",
    "vv=sin(1:2000).*exp(cos(1:2000)*20); out=mean(vv);",
    "vv=sin(1:20000).*exp(sin(1:20000)*30); out=sum(vv);",
    # step-27 cancellation witness, taken size
    "vv=[1e16 ones(1,99998) -1e16]; out=sum(vv);",
    "vv=[1e16 ones(1,99998) -1e16]; out=mean(vv);",
    # non-finite / signed zero / subnormal: delegate or
    # exact path, either way bit-identical
    "vv=[inf ones(1,100)]; out=sum(vv);",
    "vv=[inf -inf ones(1,100)]; out=sum(vv);",
    "vv=[nan ones(1,100)]; out=mean(vv);",
    "vv=-zeros(1,100); out=sum(vv);",
    "vv=-zeros(1,100); out=mean(vv);",
    "vv=5e-324*ones(1,100); out=sum(vv);",
    "vv=1e308*ones(1,100); out=sum(vv);",
    "vv=1e308*ones(1,100); out=mean(vv);",
    "vv=-1e308*ones(1,100); out=mean(vv);",
    # delegate: small, matrix, extra arg, expression arg,
    # complex, int, logical, missing, shadowed name,
    # function frame, echo
    "vv=1:8; out=sum(vv);",
    "A=reshape(sin(1:10000),100,100); out=sum(A);",
    "vv=1:2000; out=sum(vv,2);",
    "vv=1:2000; out=sum(vv+1);",
    "vv=(1+2i)*ones(1,100); out=sum(vv);",
    "vv=int32(ones(1,100)); out=sum(vv);",
    "vv=true(1,100); out=sum(vv);",
    "out=sum(missing);",
    "sum=1:20; vv=1:2000; out=sum(vv);",
    "function out=f(vv)\n out=sum(vv);\nend\n"
    "out=f(1:2000);",
    "vv=1:2000; out=sum(vv)",
    # self-assign and loop reuse
    "vv=1:2000; vv=sum(vv); out=vv;",
    "vv=sin(1:500); s=0; for k=1:20, y=sum(vv); "
    "s=s+y; end; out=s;",
]
# size sweep across the pairwise leaf/recursion edges
for _n in (16, 17, 31, 63, 64, 127, 128, 129, 255, 256,
           1000, 2000):
    CASES.append(
        f"vv=sin(1:{_n}).*exp(cos(1:{_n})*15); "
        "out=sum(vv);")
    CASES.append(
        f"vv=sin(1:{_n}).*exp(cos(1:{_n})*15); "
        "out=mean(vv);")


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v.dtype.str, v.shape, v.tobytes())
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e))


class TestSpeed1359(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True

    def test_differential(self):
        for src in CASES:
            self.assertEqual(run_case(src, False),
                             run_case(src, True), src)

    def test_m_file_shadows_next_call(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                src = "vv=1:2000; out=sum(vv);"
                self.assertEqual(run_case(src, False),
                                 run_case(src, True))
                with open(os.path.join(d, "sum.m"),
                          "w") as fh:
                    fh.write("function y=sum(x)\n"
                             "y=42;\nend\n")
                self.assertEqual(run_case(src, False),
                                 run_case(src, True))
                self.assertEqual(
                    run_case(src, True)[3],
                    np.array([[42.0]]).tobytes())
            finally:
                os.chdir(old)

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
        it.run(mr.parse_source("vv=1:2000;"))
        prog = mr.parse_source("out=sum(vv);")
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
        # non-finite delegates: no hit, exact result
        it.run(mr.parse_source("vv=[inf ones(1,100)];"))
        h = HITS[0]
        it.run(prog)
        self.assertEqual(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         float("inf"))

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("vv=1:2000;"))
        prog = mr.parse_source("out=sum(vv);")
        self._warm(it, prog)
        if STATE["status"] != "ready":
            self.skipTest(f"kernel {STATE['status']}")
        med = {}
        for arm, enabled in (("pre", False), ("post", True),
                             ("pre2", False)):
            ENABLED[0] = enabled
            ts = []
            for rep in range(31):
                t0 = time.process_time()
                it.run(prog)
                if rep >= 5:
                    ts.append(time.process_time() - t0)
            med[arm] = statistics.median(ts)
        self.assertLess(med["post"], 0.7 * med["pre"],
                        med)


if __name__ == "__main__":
    unittest.main()
