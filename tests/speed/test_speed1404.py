#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1404: fused Rust radix-2 fft+snap seat
above step 1396 for power-of-two vectors n in
{2,4,8,16,32,64} (ext/speed/ext_speed1404.py), plus
step 1396's ready sum/mean form verbatim. Differential
pre (flag cleared, full predecessor stack) vs post:
taken fft forms within stated tolerance
|z-pre| <= 1e-11 * max|component| (not bit-identical
to pocketfft; measured worst 1.2e-15 relative),
everything delegated and both sum/mean forms
bit-for-bit. Plus hits, predecessor-flag respect
(1396/1381/1388/1359 toggles keep their meaning),
fft.m shadow mid-session, non-finite/strided delegate
with no hit, and timing witnesses (fft faster, sum
flat). Bench: fuzz/speed1404.py. Run with
TARAZ_SPEED1359_SYNC=1, TARAZ_SPEED1381_SYNC=1 and
TARAZ_SPEED1404_SYNC=1 for determinism."""
import os
import statistics
import tempfile
import time
import unittest

import numpy as np

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC"):
    os.environ.setdefault(_k, "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و پیشینی‌ها
ENABLED = mr._speed1404_enabled
HITS = mr._speed1404_hits
STATE = mr._speed1404_state
ENABLED1396 = mr._speed1396_enabled
ENABLED1381 = mr._speed1381_enabled
STATE1381 = mr._speed1381_state
ENABLED1388 = mr._speed1388_enabled
ENABLED1359 = mr._speed1359_enabled
STATE1359 = mr._speed1359_state

# Taken fft forms: tolerance differential.
FFT_CASES = [
    "x=sin(1:16); out=fft(x);",
    "x=sin(1:64); out=fft(x);",
    "x=sin(1:2); out=fft(x);",
    "x=sin(1:4); out=fft(x);",
    "x=sin(1:8); out=fft(x);",
    "x=sin(1:32); out=fft(x);",
    "x=(sin(1:16))'; out=fft(x);",
    "x=(sin(1:64))'; out=fft(x);",
    "x=cos(2*pi*(0:15)/16); out=fft(x);",
    "x=ones(1,16); out=fft(x);",
    "x=zeros(1,16); out=fft(x);",
    "x=(1+2i)*sin(1:16); out=fft(x);",
    "x=(1+2i)*sin(1:64); out=fft(x);",
    "x=1e-150*sin(1:16); out=fft(x);",
    "x=1e150*sin(1:16); out=fft(x);",
    "x=5e-324*ones(1,16); out=fft(x);",
    "x=sin(1:16); x=fft(x); out=x;",
    "x=sin(1:16); out=fft(x)",
]
# Delegated forms: bit-for-bit differential.
DELEGATE_CASES = [
    "x=[inf ones(1,15)]; out=fft(x);",
    "x=[nan ones(1,15)]; out=fft(x);",
    "x=1e308*ones(1,16); out=fft(x);",
    "x=sin(1:15); out=fft(x);",
    "x=sin(1:128); out=fft(x);",
    "x=reshape(sin(1:64),8,8); out=fft(x);",
    "x=5; out=fft(x);",
    "x=single(sin(1:16)); out=fft(x);",
    "x=int32(ones(1,16)); out=fft(x);",
    "x=true(1,16); out=fft(x);",
    "x=sin(1:16); out=fft(x,32);",
    "x=sin(1:16); out=ifft(x);",
    "fft=1:20; x=sin(1:16); out=fft(x);",
    "function out=f(x)\n out=fft(x);\nend\n"
    "out=f(sin(1:16));",
    "out=fft(missing);",
    "x=[]; out=fft(x);",
    "x=sin(1:16); out=fft(x+1);",
    # sum/mean form (step 1396 window, verbatim)
    "vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=mean(vv);",
    "vv=(1:2000)'; out=sum(vv);",
    "vv=[1e16 ones(1,99998) -1e16]; out=sum(vv);",
    "vv=[inf ones(1,100)]; out=sum(vv);",
    "vv=[nan ones(1,100)]; out=mean(vv);",
    "vv=1:8; out=sum(vv);",
    "A=reshape(sin(1:10000),100,100); out=sum(A);",
    "vv=1:4000; ww=vv(1:2:end); out=sum(ww);",
    "sum=1:20; vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=sum(vv)",
]


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v)
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e))


class TestSpeed1404(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True
        ENABLED1396[0] = True
        ENABLED1381[0] = True
        ENABLED1388[0] = True
        ENABLED1359[0] = True

    def _warm(self, it, progs):
        ENABLED[0] = True
        for _ in range(50):
            for prog in progs:
                it.run(prog)
            if STATE["status"] in ("ready", "disabled",
                                   "failed") \
                    and STATE1359["status"] in (
                        "ready", "disabled", "failed"):
                break
            time.sleep(0.1)

    def test_fft_tolerance_differential(self):
        for src in FFT_CASES:
            pre = run_case(src, False)
            post = run_case(src, True)
            self.assertEqual(pre[0], post[0], src)
            if pre[0] != "ok":
                self.assertEqual(pre[1:], post[1:], src)
                continue
            a, b = pre[1], post[1]
            self.assertEqual(a.dtype, b.dtype, src)
            self.assertEqual(a.shape, b.shape, src)
            m = float(np.max(np.abs(a))) if a.size else 0.0
            diff = float(np.max(np.abs(a - b))) \
                if a.size else 0.0
            self.assertLessEqual(diff, 1e-11 * m,
                                 (src, diff, m))

    def test_delegate_bit_exact(self):
        for src in DELEGATE_CASES:
            pre = run_case(src, False)
            post = run_case(src, True)
            self.assertEqual(pre[0], post[0], src)
            if pre[0] == "ok":
                self.assertEqual(pre[1].dtype.str,
                                 post[1].dtype.str, src)
                self.assertEqual(pre[1].shape,
                                 post[1].shape, src)
                self.assertEqual(pre[1].tobytes(),
                                 post[1].tobytes(), src)
            else:
                self.assertEqual(pre[1:], post[1:], src)

    def test_m_file_shadow_next_call(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                src = "x=sin(1:16); out=fft(x);"
                run_case(src, True)
                with open(os.path.join(d, "fft.m"),
                          "w") as fh:
                    fh.write("function y=fft(x)\n"
                             "y=42;\nend\n")
                post = run_case(src, True)
                self.assertEqual(post[1].tobytes(),
                                 np.array([[42.0]]).tobytes())
            finally:
                os.chdir(old)

    def test_hits_and_predecessor_flag_respect(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_fft, p_sum])
        if STATE["status"] != "ready" \
                or STATE1359["status"] != "ready":
            self.skipTest(
                f"kernels {STATE['status']}/"
                f"{STATE1359['status']}")
        ENABLED[0] = False
        h = HITS[0]
        it.run(p_fft)
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        ENABLED[0] = True
        it.run(p_fft)
        self.assertGreater(HITS[0], h)
        h = HITS[0]
        it.run(p_sum)
        self.assertGreater(HITS[0], h)
        # predecessor flags cleared: that form must not
        # be taken here, the other form still is
        ENABLED1381[0] = False
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h)
        ENABLED1381[0] = True
        ENABLED1388[0] = False
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        ENABLED1388[0] = True
        ENABLED1359[0] = False
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        ENABLED1359[0] = True
        ENABLED1396[0] = False
        h = HITS[0]
        it.run(p_fft)
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        ENABLED1396[0] = True
        # non-finite fft delegates: no hit, exact result
        it.run(mr.parse_source("x=[inf ones(1,15)];"))
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h)
        # strided fft delegates: no hit (indexing in
        # Taraz copies, so plant a real strided view)
        it.env["x"] = np.sin(
            np.arange(1, 33, dtype=float))[::2].reshape(1, -1)
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h)

    def test_readonly_fft_taken_within_tolerance(self):
        it = mr.Interpreter()
        arr = np.sin(np.arange(1, 17, dtype=float)) \
            .reshape(1, -1)
        arr.flags.writeable = False
        it.env["x"] = arr
        prog = mr.parse_source("y=fft(x);")
        self._warm(it, [prog])
        if STATE["status"] != "ready":
            self.skipTest("kernel not ready")
        ENABLED[0] = False
        it.run(prog)
        ref = it.env["y"].copy()
        ENABLED[0] = True
        h = HITS[0]
        it.run(prog)
        self.assertGreater(HITS[0], h)
        m = float(np.max(np.abs(ref)))
        self.assertLessEqual(
            float(np.max(np.abs(it.env["y"] - ref))),
            1e-11 * m)

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        progs = {"fft": mr.parse_source("y=fft(x);"),
                 "sum": mr.parse_source("out=sum(vv);")}
        self._warm(it, list(progs.values()))
        if STATE["status"] != "ready" \
                or STATE1359["status"] != "ready":
            self.skipTest("kernel not ready")
        # غلام: دسته‌های درهم‌تنیده A/B تا بار موازی
        # نسبت رو خراب نکنه
        ts = {k: {"pre": [], "post": []} for k in progs}
        for rep in range(11):
            arms = (("pre", False), ("post", True)) \
                if rep % 2 == 0 else (("post", True),
                                      ("pre", False))
            for arm, enabled in arms:
                ENABLED[0] = enabled
                for name, prog in progs.items():
                    t0 = time.process_time()
                    for _ in range(2000):
                        it.run(prog)
                    ts[name][arm].append(
                        (time.process_time() - t0) / 2000)
        med = {k: {a: statistics.median(v)
                   for a, v in d.items()}
               for k, d in ts.items()}
        self.assertLess(med["fft"]["post"],
                        med["fft"]["pre"], med)
        # sum form must not be taxed by the top seat
        self.assertLess(med["sum"]["post"],
                        1.03 * med["sum"]["pre"], med)


if __name__ == "__main__":
    unittest.main()
