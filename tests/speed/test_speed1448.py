#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1448: METH_FASTCALL sum/mean dispatch
kernel (ext/speed/ext_speed1448.py) -- _exec_body
wrapper plus _exec seat above step 1442, fft branch
reusing step 1442's kernel, struct branch verbatim
step 1435. Differential pre (flag cleared, full
predecessor stack) vs post: sum/mean taken forms and
everything delegated bit-for-bit, fft taken forms
within step 1404's stated tolerance, both entry
points (single-statement wrapper, multi-statement
seat). Plus hits, predecessor flag respect
(1442/1428/1421/1414/1404/1396/1388/1359 sum,
1442 fft, 1435 struct), sum.m/mean.m shadow
mid-session (cwd probe fused in the kernel), _path
delegation, read-only sum input delegated, target
overwrite destruction, echo delegation, killswitch,
and timing witnesses (sum/mean faster, fft/struct
flat). Run with TARAZ_SPEED1359_SYNC=1,
TARAZ_SPEED1381_SYNC=1, TARAZ_SPEED1404_SYNC=1,
TARAZ_SPEED1414_SYNC=1, TARAZ_SPEED1421_SYNC=1,
TARAZ_SPEED1428_SYNC=1, TARAZ_SPEED1442_SYNC=1 and
TARAZ_SPEED1448_SYNC=1 for determinism."""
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
           "TARAZ_SPEED1442_SYNC", "TARAZ_SPEED1448_SYNC"):
    os.environ.setdefault(_k, "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و پیشینی‌ها
ENABLED = mr._speed1448_enabled
HITS = mr._speed1448_hits
STATE = mr._speed1448_state
ENABLED1442 = mr._speed1442_enabled
HITS1442 = mr._speed1442_hits
ENABLED1435 = mr._speed1435_enabled
HITS1435 = mr._speed1435_hits
ENABLED1428 = mr._speed1428_enabled
HITS1428 = mr._speed1428_hits
ENABLED1421 = mr._speed1421_enabled
ENABLED1414 = mr._speed1414_enabled
ENABLED1404 = mr._speed1404_enabled
ENABLED1396 = mr._speed1396_enabled
ENABLED1388 = mr._speed1388_enabled
ENABLED1359 = mr._speed1359_enabled
STATE1428 = mr._speed1428_state
STATE1414 = mr._speed1414_state
STATE1359 = mr._speed1359_state

# Taken sum/mean forms: bit-for-bit differential.
SUM_CASES = [
    "vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=mean(vv);",
    "vv=(1:2000)'; out=sum(vv);",
    "vv=(1:2000)'; out=mean(vv);",
    "vv=sin(1:16); out=sum(vv);",
    "vv=sin(1:17); out=mean(vv);",
    "vv=sin(1:129); out=sum(vv);",
    "vv=[1e16 ones(1,9998) -1e16]; out=sum(vv);",
    "vv=[1e16 ones(1,9998) -1e16]; out=mean(vv);",
    "vv=zeros(1,16); out=sum(vv);",
    "vv=1e150*sin(1:100); out=sum(vv);",
    "vv=1e-150*sin(1:100); out=mean(vv);",
    "vv=1:2000; vv=sum(vv); out=vv;",
]
# Taken fft/struct forms: carried branches.
FFT_CASES = [
    "x=sin(1:16); out=fft(x);",
    "x=(sin(1:16))'; out=fft(x);",
]
STRUCT_CASES = [
    "s.a=3.5; out=s.a;",
    "s.b=1:16; out=s.b;",
    "s.name='hi'; out=s.name;",
    "s.flag=true; out=s.flag;",
]
# Delegated forms: bit-for-bit differential.
DELEGATE_CASES = [
    "vv=[inf ones(1,100)]; out=sum(vv);",
    "vv=[nan ones(1,100)]; out=mean(vv);",
    "vv=1e308*ones(1,16); out=sum(vv);",
    "vv=1:8; out=sum(vv);",
    "vv=reshape(1:256,16,16); out=sum(vv);",
    "vv=single(sin(1:16)); out=sum(vv);",
    "vv=int32(ones(1,16)); out=mean(vv);",
    "vv=true(1,16); out=sum(vv);",
    "vv=(1+2i)*sin(1:16); out=sum(vv);",
    "vv=1:2000; out=sum(vv,2);",
    "vv=1:2000; out=sum(vv+1);",
    "out=sum(missing);",
    "out=mean(missing);",
    "sum=1:16; vv=1:2000; out=sum(vv);",
    "function y=sum(x)\n y=42;\nend\n"
    "vv=1:2000; out=sum(vv);",
    "function y=f1448(x)\n y=sum(x);\nend\n"
    "out=f1448(1:2000);",
    "function y=f1448b(x)\n y=mean(x);\nend\n"
    "out=f1448b(1:2000);",
    "x=[1 -2]; out=abs(x);",
    "x=[1 -2]; out=abs(x)",
    "function y=f1448c(x)\n y=abs(x);\nend\n"
    "out=f1448c([1 -2]);",
    "out=nosuchfn1448(1);",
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


class TestSpeed1448(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True
        ENABLED1442[0] = True
        ENABLED1435[0] = True
        ENABLED1428[0] = True
        ENABLED1421[0] = True
        ENABLED1414[0] = True
        ENABLED1404[0] = True
        ENABLED1396[0] = True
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
                    and STATE1414["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1359["status"] in (
                        "ready", "disabled", "failed"):
                break
            time.sleep(0.1)

    def _ready(self):
        return STATE["status"] == "ready" \
            and STATE1428["status"] == "ready" \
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

    def test_sum_mean_bit_exact_differential(self):
        self._assert_bit_exact(SUM_CASES + STRUCT_CASES)

    def test_sum_multi_statement_seat(self):
        # غلام: بدنهٔ چندجمله‌ای از صندلی می‌گذره و
        # همون نتیجهٔ wrapper رو می‌ده.
        self._assert_bit_exact([
            "vv=1:2000; out=sum(vv); z1448=1;",
            "vv=1:2000; out=mean(vv); z1448=1;",
            "s.b=1:16; out=s.b; z1448=1;",
        ])

    def test_fft_tolerance_differential(self):
        for src in FFT_CASES:
            pre = run_case(src, False)
            post = run_case(src, True)
            self.assertEqual(pre[0], post[0], src)
            a, b = pre[1], post[1]
            self.assertEqual(a.shape, b.shape, src)
            m = float(np.max(np.abs(a))) or 1.0
            diff = float(np.max(np.abs(a - b)))
            self.assertLessEqual(diff, 1e-11 * m,
                                 (src, diff, m))

    def test_delegate_bit_exact(self):
        self._assert_bit_exact(DELEGATE_CASES)

    def test_m_file_shadow_next_call(self):
        # غلام: سایهٔ sum.m و mean.m وسط جلسه از
        # فراخوان بعد؛ پروب cwd تو کرنله و None
        # واگذار می‌کنه.
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                for name, want in (("sum", 42.0),
                                   ("mean", 43.0)):
                    src = f"vv=1:2000; out={name}(vv);"
                    run_case(src, True)
                    with open(os.path.join(
                            d, f"{name}.m"), "w") as fh:
                        fh.write(
                            f"function y={name}(x)\n"
                            f"y={want};\nend\n")
                    post = run_case(src, True)
                    self.assertEqual(
                        post[1].tobytes(),
                        np.array([[want]]).tobytes())
                    os.unlink(os.path.join(d, f"{name}.m"))
            finally:
                os.chdir(old)

    def test_path_and_readonly_delegate(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("vv=1:2000;"))
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_sum])
        if not self._ready():
            self.skipTest("kernels not ready")
        with tempfile.TemporaryDirectory() as d:
            it._path = [d]
            h = HITS[0]
            it.run(p_sum)
            self.assertEqual(HITS[0], h)
            self.assertEqual(float(it.env["out"][0, 0]),
                             2001000.0)
        it._path = []
        # غلام: ورودی فقط‌خواندنی sum عین ۱۴۲۸ واگذار
        # می‌شه و hit بالا نمی‌ره، مقدار دقیق می‌مونه.
        it.env["vv"] = np.frombuffer(
            np.arange(1, 2001, dtype=float).tobytes(),
            dtype=float).reshape(1, -1)
        self.assertFalse(it.env["vv"].flags.writeable)
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)

    def test_target_overwrite_and_echo(self):
        # غلام: هدف با مقدار قبلی غیرآرایه از _set_var
        # می‌ره و تخریب onCleanup سر جاشه؛ اکوی بی‌;
        # واگذار می‌شه تا چاپ هسته دقیق بمونه.
        it = mr.Interpreter()
        it.run(mr.parse_source("vv=1:2000;"))
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_sum])
        if not self._ready():
            self.skipTest("kernels not ready")
        it.run(mr.parse_source(
            "out=onCleanup(@() disp('gone1448'));"))
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h + 1)
        self.assertIn("gone1448", it.output)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)
        for enabled in (False, True):
            ENABLED[0] = enabled
            it2 = mr.run_source("vv=1:2000;\nout=sum(vv)",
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
        p_mean = mr.parse_source("out=mean(vv);")
        p_struct = mr.parse_source("out=s.b;")
        self._warm(it, [p_fft, p_sum, p_mean, p_struct])
        if not self._ready():
            self.skipTest("kernels not ready")
        ENABLED[0] = False
        h, h42, h35 = HITS[0], HITS1442[0], HITS1435[0]
        it.run(p_fft)
        it.run(p_sum)
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        # غلام: با پرچم ما خاموش، پیشینی‌ها خودشون
        # می‌گیرن و شمارنده‌هاشون بالا می‌ره.
        self.assertGreater(HITS1442[0], h42)
        self.assertGreater(HITS1435[0], h35)
        ENABLED[0] = True
        for p in (p_fft, p_sum, p_mean, p_struct):
            h, h42 = HITS[0], HITS1442[0]
            it.run(p)
            self.assertGreater(HITS[0], h)
            # غلام: شمارندهٔ ۱۴۴۲ هم روی فرم‌های گرفتهٔ
            # ما بالا می‌ره عین وقتی لایهٔ خودش می‌گرفت.
            self.assertGreater(HITS1442[0], h42)
        # predecessor sum flags cleared: sum/mean not
        # taken here
        for flag in (ENABLED1442, ENABLED1428,
                     ENABLED1421, ENABLED1414,
                     ENABLED1404, ENABLED1396,
                     ENABLED1388, ENABLED1359):
            flag[0] = False
            h = HITS[0]
            it.run(p_sum)
            it.run(p_mean)
            self.assertEqual(HITS[0], h)
            flag[0] = True
        # غلام: پرچم ۱۴۴۲ خاموش یعنی fft و struct
        # این‌جا گرفته نمی‌شن.
        ENABLED1442[0] = False
        h = HITS[0]
        it.run(p_fft)
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        ENABLED1442[0] = True
        # غلام: پرچم ۱۴۳۵ خاموش یعنی struct این‌جا
        # گرفته نمی‌شه؛ sum سر جاشه.
        ENABLED1435[0] = False
        h = HITS[0]
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        it.run(p_sum)
        self.assertGreater(HITS[0], h)
        ENABLED1435[0] = True
        # non-finite sum delegates: no hit, exact result
        it.run(mr.parse_source("vv=[inf ones(1,100)];"))
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        self.assertFalse(np.all(np.isfinite(it.env["out"])))

    def test_killswitch(self):
        # غلام: TARAZ_NO_SPEED1448=1 یعنی هیچ وصله‌ای
        # ثبت نمی‌شه و sum عادی کار می‌کنه.
        code = (
            "import mr; mr.run_source('x=1;');"
            "assert not hasattr(mr, '_speed1448_enabled');"
            "it = mr.Interpreter();"
            "it.run(mr.parse_source('vv=1:2000;'));"
            "it.run(mr.parse_source('out=sum(vv);'));"
            "assert float(it.env['out'][0,0]) == 2001000.0;"
            "print('killswitch ok')")
        env = dict(os.environ, TARAZ_NO_SPEED1448="1")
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
        progs = {"sum": mr.parse_source("out=sum(vv);"),
                 "mean": mr.parse_source("out=mean(vv);"),
                 "fft": mr.parse_source("y=fft(x);"),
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
        # sum و mean باید جلو بیفتن، fft و struct تخت
        # بمونن.
        res = {k: ([], []) for k in progs}
        for _ in range(3):
            for k, p in progs.items():
                res[k][0].append(med(p, False))
                res[k][1].append(med(p, True))
        for k in ("sum", "mean"):
            pre = statistics.median(res[k][0])
            post = statistics.median(res[k][1])
            self.assertLess(post, 0.88 * pre, (k, pre, post))
        for k in ("fft", "struct"):
            pre = statistics.median(res[k][0])
            post = statistics.median(res[k][1])
            self.assertLess(post, 1.10 * pre, (k, pre, post))


if __name__ == "__main__":
    unittest.main()
