#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1442: METH_FASTCALL fft dispatch kernel
(ext/speed/ext_speed1442.py) -- _exec_body wrapper
plus _exec seat above step 1435, sum/mean branch
verbatim step 1428, struct branch verbatim step
1435. Differential pre (flag cleared, full
predecessor stack) vs post: fft taken forms within
step 1404's stated tolerance, sum/mean/struct taken
forms and everything delegated bit-for-bit, both
entry points (single-statement wrapper,
multi-statement seat). Plus hits, predecessor flag
respect (1428/1421/1414/1404/1396/1381 fft,
1388/1359 sum, 1435 struct), fft.m shadow
mid-session (cwd probe fused in the kernel), _path
delegation, read-only fft input taken, target
overwrite destruction, echo delegation, killswitch,
and timing witnesses (fft faster, sum/struct flat).
Run with TARAZ_SPEED1359_SYNC=1,
TARAZ_SPEED1381_SYNC=1, TARAZ_SPEED1404_SYNC=1,
TARAZ_SPEED1414_SYNC=1, TARAZ_SPEED1421_SYNC=1,
TARAZ_SPEED1428_SYNC=1 and TARAZ_SPEED1442_SYNC=1
for determinism."""
import os
import statistics
import subprocess
import sys
import tempfile
import time
import unittest

import numpy as np

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC",
           "TARAZ_SPEED1421_SYNC", "TARAZ_SPEED1428_SYNC",
           "TARAZ_SPEED1442_SYNC"):
    os.environ.setdefault(_k, "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و پیشینی‌ها
ENABLED = mr._speed1442_enabled
HITS = mr._speed1442_hits
STATE = mr._speed1442_state
ENABLED1435 = mr._speed1435_enabled
HITS1435 = mr._speed1435_hits
ENABLED1428 = mr._speed1428_enabled
HITS1428 = mr._speed1428_hits
ENABLED1421 = mr._speed1421_enabled
ENABLED1414 = mr._speed1414_enabled
ENABLED1404 = mr._speed1404_enabled
ENABLED1396 = mr._speed1396_enabled
ENABLED1381 = mr._speed1381_enabled
ENABLED1388 = mr._speed1388_enabled
ENABLED1359 = mr._speed1359_enabled
STATE1428 = mr._speed1428_state
STATE1421 = mr._speed1421_state
STATE1414 = mr._speed1414_state
STATE1359 = mr._speed1359_state

# Taken fft forms: tolerance differential.
FFT_CASES = [
    "x=sin(1:2); out=fft(x);",
    "x=sin(1:4); out=fft(x);",
    "x=sin(1:8); out=fft(x);",
    "x=sin(1:16); out=fft(x);",
    "x=sin(1:32); out=fft(x);",
    "x=sin(1:64); out=fft(x);",
    "x=(sin(1:16))'; out=fft(x);",
    "x=(1+2i)*sin(1:16); out=fft(x);",
    "x=zeros(1,16); out=fft(x);",
    "x=1e150*sin(1:16); out=fft(x);",
    "x=1e-150*sin(1:16); out=fft(x);",
    "x=sin(1:16); x=fft(x); out=x;",
]
# Taken sum/mean forms: bit-for-bit differential.
SUM_CASES = [
    "vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=mean(vv);",
    "vv=(1:2000)'; out=sum(vv);",
    "vv=sin(1:16); out=sum(vv);",
    "vv=[1e16 ones(1,9998) -1e16]; out=sum(vv);",
]
# Taken struct forms: bit-for-bit differential.
STRUCT_CASES = [
    "s.a=3.5; out=s.a;",
    "s.b=1:16; out=s.b;",
    "s.name='hi'; out=s.name;",
    "s.flag=true; out=s.flag;",
    "s.z=1+2i; out=s.z;",
]
# Delegated forms: bit-for-bit differential.
DELEGATE_CASES = [
    "x=sin(1:15); out=fft(x);",
    "x=sin(1:128); out=fft(x);",
    "x=[inf ones(1,15)]; out=fft(x);",
    "x=[nan ones(1,15)]; out=fft(x);",
    "x=1e308*ones(1,16); out=fft(x);",
    "x=reshape(sin(1:256),16,16); out=fft(x);",
    "x=single(sin(1:16)); out=fft(x);",
    "x=int32(ones(1,16)); out=fft(x);",
    "x=true(1,16); out=fft(x);",
    "x=sin(1:16); out=fft(x,32);",
    "x=sin(1:16); out=fft(x+1);",
    "out=fft(missing);",
    "fft=1:16; x=sin(1:16); out=fft(x);",
    "function y=fft(x)\n y=42;\nend\n"
    "x=sin(1:16); out=fft(x);",
    "function y=f1442(x)\n y=fft(x);\nend\n"
    "out=f1442(sin(1:16));",
    "vv=[inf ones(1,100)]; out=sum(vv);",
    "vv=1:8; out=sum(vv);",
    "out=sum(missing);",
    "x=[1 -2]; out=abs(x);",
    "x=[1 -2]; out=abs(x)",
    "function y=f1442b(x)\n y=abs(x);\nend\n"
    "out=f1442b([1 -2]);",
    "out=nosuchfn1442(1);",
    "s.a=3.5; out=s.missing;",
    "s2(1).a=1; s2(2).a=2; out=s2.a;",
]


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v, list(it.output))
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e),
                list(it.output))


class TestSpeed1442(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True
        ENABLED1435[0] = True
        ENABLED1428[0] = True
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
                    and STATE1428["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1421["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1414["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1359["status"] in (
                        "ready", "disabled", "failed"):
                break
            time.sleep(0.1)

    def _ready(self):
        return STATE["status"] == "ready" \
            and STATE1428["status"] == "ready" \
            and STATE1421["status"] == "ready" \
            and STATE1414["status"] == "ready" \
            and STATE1359["status"] == "ready"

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
                self.assertEqual(pre[2], post[2], src)
            else:
                self.assertEqual(pre[1:], post[1:], src)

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

    def test_fft_multi_statement_seat(self):
        # غلام: بدنهٔ چندجمله‌ای از صندلی می‌گذره و
        # همون نتیجهٔ wrapper رو می‌ده.
        src = "x=sin(1:16); out=fft(x); z1442=1;"
        pre = run_case(src, False)
        post = run_case(src, True)
        a, b = pre[1], post[1]
        m = float(np.max(np.abs(a))) or 1.0
        self.assertLessEqual(float(np.max(np.abs(a - b))),
                             1e-11 * m)

    def test_sum_struct_bit_exact_differential(self):
        self._assert_bit_exact(SUM_CASES + STRUCT_CASES)

    def test_delegate_bit_exact(self):
        self._assert_bit_exact(DELEGATE_CASES)

    def test_m_file_shadow_next_call(self):
        # غلام: سایهٔ fft.m وسط جلسه از فراخوان بعد؛
        # پروب cwd تو کرنله و None واگذار می‌کنه.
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

    def test_path_delegates_and_readonly_taken(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_fft, p_sum])
        if not self._ready():
            self.skipTest("kernels not ready")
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
        it._path = []
        # غلام: ورودی فقط‌خواندنی fft عین ۱۴۲۱ گرفته
        # می‌شه و hit بالا می‌ره.
        it.env["x"] = np.frombuffer(
            np.sin(np.arange(1, 17, dtype=float)).tobytes(),
            dtype=float).reshape(1, -1)
        self.assertFalse(it.env["x"].flags.writeable)
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h + 1)

    def test_target_overwrite_and_echo(self):
        # غلام: هدف با مقدار قبلی غیرآرایه از _set_var
        # می‌ره و تخریب onCleanup سر جاشه؛ اکوی بی‌;
        # واگذار می‌شه تا چاپ هسته دقیق بمونه.
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16);"))
        p_fft = mr.parse_source("y=fft(x);")
        self._warm(it, [p_fft])
        if not self._ready():
            self.skipTest("kernels not ready")
        it.run(mr.parse_source(
            "y=onCleanup(@() disp('gone1442'));"))
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h + 1)
        self.assertIn("gone1442", it.output)
        self.assertEqual(it.env["y"].shape, (1, 16))
        for enabled in (False, True):
            ENABLED[0] = enabled
            it2 = mr.run_source("x=sin(1:16);\nout=fft(x)",
                                echo_results=True)
            self.assertTrue(
                any(line.startswith("out =")
                    for line in it2.output),
                (enabled, it2.output))

    def test_hits_and_predecessor_flag_respect(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "x=sin(1:16); vv=1:2000; s.b=1:16;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        p_struct = mr.parse_source("out=s.b;")
        self._warm(it, [p_fft, p_sum, p_struct])
        if not self._ready():
            self.skipTest("kernels not ready")
        ENABLED[0] = False
        h, h28, h35 = HITS[0], HITS1428[0], HITS1435[0]
        it.run(p_fft)
        it.run(p_sum)
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        # غلام: با پرچم ما خاموش، پیشینی‌ها خودشون
        # می‌گیرن و شمارنده‌هاشون بالا می‌ره.
        self.assertGreater(HITS1428[0], h28)
        self.assertGreater(HITS1435[0], h35)
        ENABLED[0] = True
        for p in (p_fft, p_sum, p_struct):
            h = HITS[0]
            it.run(p)
            self.assertGreater(HITS[0], h)
        # predecessor fft flags cleared: fft not taken
        # here, sum still is (except shared flags)
        for flag in (ENABLED1428, ENABLED1421,
                     ENABLED1414, ENABLED1404,
                     ENABLED1396):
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
        # غلام: پرچم ۱۴۳۵ خاموش یعنی struct این‌جا
        # گرفته نمی‌شه؛ fft و sum سر جاشونن.
        ENABLED1435[0] = False
        h = HITS[0]
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        it.run(p_fft)
        self.assertGreater(HITS[0], h)
        ENABLED1435[0] = True
        # non-finite fft delegates: no hit, exact result
        it.run(mr.parse_source("x=[inf ones(1,15)];"))
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h)
        self.assertFalse(np.all(np.isfinite(it.env["y"])))

    def test_killswitch(self):
        # غلام: TARAZ_NO_SPEED1442=1 یعنی هیچ وصله‌ای
        # ثبت نمی‌شه و fft عادی کار می‌کنه.
        code = (
            "import mr; mr.run_source('x=1;');"
            "assert not hasattr(mr, '_speed1442_enabled');"
            "it = mr.Interpreter();"
            "it.run(mr.parse_source('x=sin(1:16);'));"
            "it.run(mr.parse_source('y=fft(x);'));"
            "assert it.env['y'].shape == (1, 16);"
            "print('killswitch ok')")
        env = dict(os.environ, TARAZ_NO_SPEED1442="1")
        root = os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", code],
                           cwd=root, env=env,
                           capture_output=True, text=True,
                           timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("killswitch ok", r.stdout)

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(
            "x=sin(1:16); vv=1:2000; s.b=1:16;"))
        progs = {"fft": mr.parse_source("y=fft(x);"),
                 "sum": mr.parse_source("out=sum(vv);"),
                 "struct": mr.parse_source("out=s.b;")}
        self._warm(it, list(progs.values()))
        if not self._ready():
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

        # غلام: درهم‌تنیده تا بار موازی شاهد رو نکشه؛
        # fft باید جلو بیفته، sum و struct تخت بمونن.
        res = {k: ([], []) for k in progs}
        for _ in range(3):
            for k, p in progs.items():
                res[k][0].append(med(p, False))
                res[k][1].append(med(p, True))
        fft_pre = statistics.median(res["fft"][0])
        fft_post = statistics.median(res["fft"][1])
        self.assertLess(fft_post, 0.88 * fft_pre,
                        (fft_pre, fft_post))
        for k in ("sum", "struct"):
            pre = statistics.median(res[k][0])
            post = statistics.median(res[k][1])
            self.assertLess(post, 1.10 * pre, (k, pre, post))


if __name__ == "__main__":
    unittest.main()
