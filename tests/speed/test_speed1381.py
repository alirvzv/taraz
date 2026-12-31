#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1381: Rust tiny-component snap for top-level
y=fft(var) on a small exact float64/complex128 array
(ext/speed/ext_speed1381.py). Differential pre (flag
cleared) vs post, bit-for-bit on `out` (dtype/shape/bytes,
or same error type+message), plus fft.m shadow, hits and
timing witnesses. When calibration disabled the kernel (or
the machine has no rustc/scipy pocketfft) the differential
still must hold and the hits/timing witnesses are skipped.
Bench: fuzz/speed1381.py. Run with TARAZ_SPEED1381_SYNC=1
for determinism; without it the first eligible fft may
delegate while the kernel builds, so the hits witness
warms up first."""
import os
import statistics
import tempfile
import time
import unittest

import numpy as np

os.environ.setdefault("TARAZ_SPEED1381_SYNC", "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
ENABLED = mr._speed1381_enabled
HITS = mr._speed1381_hits
STATE = mr._speed1381_state

CASES = [
    "x=sin(1:16); out=fft(x);",
    "x=sin(1:64); out=fft(x);",
    "x=(sin(1:16))'; out=fft(x);",
    "x=(sin(1:64))'; out=fft(x);",
    # snap witness: numerically-zero parts zeroed, -0 -> +0
    "x=cos(2*pi*(0:15)/16); out=fft(x);",
    "x=ones(1,16); out=fft(x);",
    "x=zeros(1,16); out=fft(x);",
    "x=[inf ones(1,15)]; out=fft(x);",
    "x=[inf -inf ones(1,14)]; out=fft(x);",
    "x=[nan ones(1,15)]; out=fft(x);",
    "x=1e308*ones(1,16); out=fft(x);",
    "x=5e-324*ones(1,16); out=fft(x);",
    "x=reshape(sin(1:64),8,8); out=fft(x);",
    "x=reshape(sin(1:96),8,12); out=fft(x);",
    "x=(1+2i)*sin(1:16); out=fft(x);",
    "x=exp(1i*(1:64)); out=fft(x);",
    "x=5; out=fft(x);",
    "x=sin(1:2047); out=fft(x);",
    # delegate: large, single, extra arg, ifft, shadowed
    # name, function frame, missing, empty, expression arg
    "x=sin(1:2048); out=fft(x);",
    "x=single(sin(1:16)); out=fft(x);",
    "x=int32(ones(1,16)); out=fft(x);",
    "x=true(1,16); out=fft(x);",
    "x=sin(1:16); out=fft(x,32);",
    "x=sin(1:16); out=fft(x,[],2);",
    "x=sin(1:16); out=ifft(x);",
    "fft=1:20; x=sin(1:16); out=fft(x);",
    "function out=f(x)\n out=fft(x);\nend\n"
    "out=f(sin(1:16));",
    "out=fft(missing);",
    "x=[]; out=fft(x);",
    "x=sin(1:16); out=fft(x+1);",
    # self-assign and loop reuse
    "x=sin(1:16); x=fft(x); out=x;",
    "x=sin(1:16); s=0; for k=1:20, y=fft(x); "
    "s=s+real(y(1)); end; out=s;",
]
for _n in (1, 2, 3, 5, 7, 8, 15, 17, 31, 63, 65, 127, 128,
           255, 256, 1024):
    CASES.append(f"x=sin(1:{_n}).*exp(cos(1:{_n})); "
                 "out=fft(x);")
    CASES.append(f"x=(sin(1:{_n}))'; out=fft(x);")


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v.dtype.str, v.shape, v.tobytes())
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e))


class TestSpeed1381(unittest.TestCase):
    def setUp(self):
        # غلام: صندلی ۱۴۰۴ بالای این لایه fft توان‌دویی را
        # با تلرانس می‌گیرد؛ نگهبان بیت‌به‌بیت خاموشش می‌کند.
        e = getattr(mr, "_speed1404_enabled", None)
        if e is not None:
            e[0] = False

    def tearDown(self):
        ENABLED[0] = True
        e = getattr(mr, "_speed1404_enabled", None)
        if e is not None:
            e[0] = True

    def test_differential(self):
        for src in CASES:
            self.assertEqual(run_case(src, False),
                             run_case(src, True), src)

    def test_m_file_shadows_next_call(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                src = "x=sin(1:16); out=fft(x);"
                self.assertEqual(run_case(src, False),
                                 run_case(src, True))
                with open(os.path.join(d, "fft.m"),
                          "w") as fh:
                    fh.write("function y=fft(x)\n"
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
        it.run(mr.parse_source("x=sin(1:16);"))
        prog = mr.parse_source("out=fft(x);")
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
        # large input delegates: no hit
        it.run(mr.parse_source("x=sin(1:2048);"))
        h = HITS[0]
        it.run(prog)
        self.assertEqual(HITS[0], h)
        # echo pending delegates: no hit, result echoed
        it2 = mr.Interpreter()
        it2._echo_results = True
        it2.run(mr.parse_source("x=sin(1:16);"))
        h = HITS[0]
        it2.run(mr.parse_source("out=fft(x)"))
        self.assertEqual(HITS[0], h)

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16);"))
        prog = mr.parse_source("out=fft(x);")
        self._warm(it, prog)
        if STATE["status"] != "ready":
            self.skipTest(f"kernel {STATE['status']}")
        med = {}
        for arm, enabled in (("pre", False), ("post", True),
                             ("pre2", False)):
            ENABLED[0] = enabled
            ts = []
            for _ in range(7):
                t0 = time.process_time()
                for _ in range(200):
                    it.run(prog)
                ts.append((time.process_time() - t0) / 200)
            med[arm] = statistics.median(ts)
        self.assertLess(med["post"], 0.8 * med["pre"], med)


if __name__ == "__main__":
    unittest.main()
