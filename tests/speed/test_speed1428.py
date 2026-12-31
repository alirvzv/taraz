#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1428: METH_FASTCALL sum/mean kernel seat
above step 1421 (ext/speed/ext_speed1428.py), fft form
verbatim in effect. Differential pre (flag cleared,
full predecessor stack) vs post: sum/mean taken forms
bit-for-bit, fft taken forms within step 1404's stated
tolerance, everything delegated bit-for-bit. Plus
hits, predecessor flag respect (1421/1414/1404/1396/
1381/1388/1359 toggles keep their meaning), sum.m and
mean.m shadow mid-session (cwd probe fused in the
kernel), _path delegation, read-only delegation, and timing
witnesses (sum faster, fft flat). Run with
TARAZ_SPEED1359_SYNC=1, TARAZ_SPEED1381_SYNC=1,
TARAZ_SPEED1404_SYNC=1, TARAZ_SPEED1414_SYNC=1,
TARAZ_SPEED1421_SYNC=1 and TARAZ_SPEED1428_SYNC=1 for
determinism."""
import os
import statistics
import tempfile
import time
import unittest

import numpy as np

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC",
           "TARAZ_SPEED1421_SYNC", "TARAZ_SPEED1428_SYNC"):
    os.environ.setdefault(_k, "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و پیشینی‌ها
ENABLED = mr._speed1428_enabled
HITS = mr._speed1428_hits
STATE = mr._speed1428_state
ENABLED1421 = mr._speed1421_enabled
ENABLED1414 = mr._speed1414_enabled
ENABLED1404 = mr._speed1404_enabled
ENABLED1396 = mr._speed1396_enabled
ENABLED1381 = mr._speed1381_enabled
ENABLED1388 = mr._speed1388_enabled
ENABLED1359 = mr._speed1359_enabled
STATE1421 = mr._speed1421_state
STATE1414 = mr._speed1414_state
STATE1359 = mr._speed1359_state

# Taken sum/mean forms: bit-for-bit differential.
SUM_CASES = [
    "vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=mean(vv);",
    "vv=(1:2000)'; out=sum(vv);",
    "vv=sin(1:16); out=sum(vv);",
    "vv=sin(1:17); out=mean(vv);",
    "vv=sin(1:100); out=sum(vv);",
    "vv=sin(1:128); out=mean(vv);",
    "vv=sin(1:129); out=sum(vv);",
    "vv=[1e16 ones(1,99998) -1e16]; out=sum(vv);",
    "vv=1e150*sin(1:2000); out=mean(vv);",
    "vv=1e-150*sin(1:2000); out=sum(vv);",
    "vv=5e-324*ones(1,16); out=sum(vv);",
    "vv=-0*ones(1,16); out=sum(vv);",
    "vv=1e308*ones(1,16); out=mean(vv);",
    "vv=zeros(1,16); out=mean(vv);",
    "vv=1:2000; out=sum(vv)",
]
# Taken fft forms: tolerance differential.
FFT_CASES = [
    "x=sin(1:16); out=fft(x);",
    "x=sin(1:32); out=fft(x);",
    "x=sin(1:64); out=fft(x);",
    "x=(sin(1:16))'; out=fft(x);",
    "x=(1+2i)*sin(1:16); out=fft(x);",
]
# Delegated forms: bit-for-bit differential.
DELEGATE_CASES = [
    "vv=[inf ones(1,100)]; out=sum(vv);",
    "vv=[nan ones(1,100)]; out=mean(vv);",
    "vv=1e308*ones(1,16); out=sum(vv);",
    "vv=1:8; out=sum(vv);",
    "vv=1:15; out=mean(vv);",
    "A=reshape(sin(1:256),16,16); out=sum(A);",
    "vv=(1+2i)*sin(1:100); out=sum(vv);",
    "vv=single(sin(1:100)); out=sum(vv);",
    "vv=int32(ones(1,100)); out=sum(vv);",
    "vv=true(1,100); out=sum(vv);",
    "vv=1:2000; out=sum(vv,2);",
    "sum=1:20; vv=1:2000; out=sum(vv);",
    "function out=f(vv)\n out=sum(vv);\nend\n"
    "out=f(1:2000);",
    "out=sum(missing);",
    "vv=[]; out=sum(vv);",
    "vv=1:2000; out=sum(vv+1);",
    "x=sin(1:15); out=fft(x);",
    "x=sin(1:128); out=fft(x);",
    "x=[inf ones(1,15)]; out=fft(x);",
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


class TestSpeed1428(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True
        ENABLED1421[0] = True
        ENABLED1414[0] = True
        ENABLED1404[0] = True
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
                    and STATE1421["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1414["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1359["status"] in (
                        "ready", "disabled", "failed"):
                break
            time.sleep(0.1)

    def _assert_bit_exact(self, cases):
        for src in cases:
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

    def test_sum_bit_exact_differential(self):
        self._assert_bit_exact(SUM_CASES)

    def test_fft_tolerance_differential(self):
        for src in FFT_CASES:
            pre = run_case(src, False)
            post = run_case(src, True)
            self.assertEqual(pre[0], post[0], src)
            a, b = pre[1], post[1]
            self.assertEqual(a.shape, b.shape, src)
            self.assertEqual(a.dtype.str, b.dtype.str, src)
            m = float(np.max(np.abs(a))) or 1.0
            diff = float(np.max(np.abs(a - b)))
            self.assertLessEqual(diff, 1e-11 * m,
                                 (src, diff, m))

    def test_delegate_bit_exact(self):
        self._assert_bit_exact(DELEGATE_CASES)

    def test_m_file_shadow_next_call(self):
        # غلام: سایهٔ sum.m و mean.m وسط جلسه از فراخوان
        # بعد؛ پروب cwd تو کرنله و None واگذار می‌کنه.
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                src_sum = "vv=1:2000; out=sum(vv);"
                src_mean = "vv=1:2000; out=mean(vv);"
                run_case(src_sum, True)
                run_case(src_mean, True)
                with open(os.path.join(d, "sum.m"),
                          "w") as fh:
                    fh.write("function y=sum(x)\n"
                             "y=42;\nend\n")
                post = run_case(src_sum, True)
                self.assertEqual(post[1].tobytes(),
                                 np.array([[42.0]]).tobytes())
                # غلام: mean هنوز سایه نداره، عادی گرفته شه
                post = run_case(src_mean, True)
                self.assertEqual(float(post[1][0, 0]), 1000.5)
                with open(os.path.join(d, "mean.m"),
                          "w") as fh:
                    fh.write("function y=mean(x)\n"
                             "y=43;\nend\n")
                post = run_case(src_mean, True)
                self.assertEqual(post[1].tobytes(),
                                 np.array([[43.0]]).tobytes())
            finally:
                os.chdir(old)

    def test_path_delegates(self):
        # غلام: _path خالی نیست یعنی واگذار به ۱۴۲۱؛
        # نتیجه درست و hit این صندلی بالا نمی‌ره.
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_fft, p_sum])
        if STATE["status"] != "ready":
            self.skipTest("kernel not ready")
        with tempfile.TemporaryDirectory() as d:
            it._path = [d]
            h = HITS[0]
            it.run(p_fft)
            it.run(p_sum)
            self.assertEqual(HITS[0], h)
            self.assertAlmostEqual(
                float(np.real(it.env["y"][0, 0])),
                1.6477841626804346, places=12)
            self.assertEqual(float(it.env["out"][0, 0]),
                             2001000.0)
            with open(os.path.join(d, "sum.m"), "w") as fh:
                fh.write("function y=sum(x)\ny=44;\nend\n")
            it.run(p_sum)
            self.assertEqual(float(it.env["out"][0, 0]), 44.0)

    def test_readonly_input_delegates(self):
        # غلام: ورودی فقط‌خواندنی عین ۱۳۸۸/۱۴۱۴ واگذار
        # می‌شه، hit بالا نمی‌ره و نتیجه درسته.
        it = mr.Interpreter()
        it.run(mr.parse_source("vv=1:2000;"))
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_sum])
        if STATE["status"] != "ready":
            self.skipTest("kernel not ready")
        it.env["vv"] = np.frombuffer(
            np.arange(1, 2001, dtype=float).tobytes(),
            dtype=float).reshape(1, -1)
        self.assertFalse(it.env["vv"].flags.writeable)
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)

    def test_hits_and_predecessor_flag_respect(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_fft, p_sum])
        if STATE["status"] != "ready" \
                or STATE1421["status"] != "ready" \
                or STATE1414["status"] != "ready" \
                or STATE1359["status"] != "ready":
            self.skipTest(
                f"kernels {STATE['status']}/"
                f"{STATE1421['status']}/"
                f"{STATE1414['status']}/"
                f"{STATE1359['status']}")
        ENABLED[0] = False
        h = HITS[0]
        it.run(p_fft)
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        ENABLED[0] = True
        it.run(p_sum)
        self.assertGreater(HITS[0], h)
        h = HITS[0]
        it.run(p_fft)
        self.assertGreater(HITS[0], h)
        # predecessor flags cleared: that form must not
        # be taken here, the other form still is
        for flag in (ENABLED1421, ENABLED1414,
                     ENABLED1404, ENABLED1396):
            flag[0] = False
            h = HITS[0]
            it.run(p_fft)
            it.run(p_sum)
            self.assertEqual(HITS[0], h)
            flag[0] = True
        ENABLED1381[0] = False
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h)
        ENABLED1381[0] = True
        for flag in (ENABLED1388, ENABLED1359):
            flag[0] = False
            h = HITS[0]
            it.run(p_sum)
            self.assertEqual(HITS[0], h)
            flag[0] = True
        # non-finite sum delegates: no hit, exact result
        it.run(mr.parse_source("vv=[inf ones(1,100)];"))
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        self.assertFalse(np.all(np.isfinite(it.env["out"])))

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_fft, p_sum])
        if STATE["status"] != "ready" \
                or STATE1421["status"] != "ready" \
                or STATE1414["status"] != "ready" \
                or STATE1359["status"] != "ready":
            self.skipTest("kernels not ready")

        def med(prog, enabled):
            ENABLED[0] = enabled
            ts = []
            for _ in range(9):
                t0 = time.process_time()
                for _ in range(1000):
                    it.run(prog)
                ts.append((time.process_time() - t0)
                          / 1000 * 1e6)
            return statistics.median(ts)

        # غلام: درهم‌تنیده تا بار موازی شاهد رو نکشه
        fft_pre, fft_post, sum_pre, sum_post = [], [], [], []
        for _ in range(3):
            fft_pre.append(med(p_fft, False))
            fft_post.append(med(p_fft, True))
            sum_pre.append(med(p_sum, False))
            sum_post.append(med(p_sum, True))
        self.assertLess(statistics.median(sum_post),
                        0.88 * statistics.median(sum_pre),
                        (sum_pre, sum_post))
        self.assertLess(statistics.median(fft_post),
                        1.10 * statistics.median(fft_pre),
                        (fft_pre, fft_post))


if __name__ == "__main__":
    unittest.main()
