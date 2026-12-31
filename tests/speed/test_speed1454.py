#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1454: C run-seat dispatch kernel
(ext/speed/ext_speed1454.py) -- Interpreter.run
descriptor seat taking the single-statement
y=fft(var); form in one builtin call, sum/mean
carried through step 1448's kernel and the
struct-field read carried in C, everything else
delegated to the predecessor run() untouched.
Differential pre (flag cleared, predecessor stack)
vs post: fft taken forms within step 1404's stated
tolerance, sum/mean/struct taken forms and
everything delegated bit-for-bit. Plus hits,
predecessor flag respect (1448/1442/1428/1421/
1414/1404/1396/1381 fft, 1448 sum, 1448/1442/1435
struct), fft.m shadow mid-session (cwd probe fused
in the kernel), _path delegation, read-only fft
input taken and sum input delegated, target
overwrite destruction, echo delegation, pending
figure delegation, run() call-shape errors,
killswitch. Run with TARAZ_SPEED1359_SYNC=1,
TARAZ_SPEED1381_SYNC=1, TARAZ_SPEED1404_SYNC=1,
TARAZ_SPEED1414_SYNC=1, TARAZ_SPEED1421_SYNC=1,
TARAZ_SPEED1428_SYNC=1, TARAZ_SPEED1442_SYNC=1,
TARAZ_SPEED1448_SYNC=1 and TARAZ_SPEED1454_SYNC=1
for determinism."""
import os
import subprocess
import sys
import tempfile
import time
import unittest

import numpy as np

for _k in ("TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
           "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC",
           "TARAZ_SPEED1421_SYNC", "TARAZ_SPEED1428_SYNC",
           "TARAZ_SPEED1442_SYNC", "TARAZ_SPEED1448_SYNC",
           "TARAZ_SPEED1454_SYNC"):
    os.environ.setdefault(_k, "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و پیشینی‌ها
ENABLED = mr._speed1454_enabled
HITS = mr._speed1454_hits
STATE = mr._speed1454_state
ENABLED1448 = mr._speed1448_enabled
HITS1448 = mr._speed1448_hits
ENABLED1442 = mr._speed1442_enabled
HITS1442 = mr._speed1442_hits
ENABLED1435 = mr._speed1435_enabled
HITS1435 = mr._speed1435_hits
ENABLED1428 = mr._speed1428_enabled
ENABLED1421 = mr._speed1421_enabled
ENABLED1414 = mr._speed1414_enabled
ENABLED1404 = mr._speed1404_enabled
ENABLED1396 = mr._speed1396_enabled
ENABLED1381 = mr._speed1381_enabled
STATE1448 = mr._speed1448_state
STATE1442 = mr._speed1442_state

# Taken fft forms (setup, single statement): tolerance
# differential against the predecessor stack.
FFT_CASES = [
    ("x=sin(1:16);", "out=fft(x);"),
    ("x=(sin(1:16))';", "out=fft(x);"),
    ("x=sin(1:2);", "out=fft(x);"),
    ("x=sin(1:64);", "out=fft(x);"),
    ("x=(1+2i)*sin(1:16);", "out=fft(x);"),
    ("x=zeros(1,16);", "out=fft(x);"),
    ("x=1e150*sin(1:16);", "out=fft(x);"),
    ("x=1e-150*sin(1:16);", "out=fft(x);"),
    ("x=sin(1:16);", "x=fft(x); out=x;"),
]
# Carried taken forms: bit-for-bit differential.
CARRY_CASES = [
    ("vv=1:2000;", "out=sum(vv);"),
    ("vv=1:2000;", "out=mean(vv);"),
    ("vv=(1:2000)';", "out=sum(vv);"),
    ("s.a=3.5;", "out=s.a;"),
    ("s.b=1:16;", "out=s.b;"),
    ("s.name='hi';", "out=s.name;"),
    ("s.flag=true;", "out=s.flag;"),
    ("s.flag=false;", "out=s.flag;"),
]
# Delegated forms: bit-for-bit differential.
DELEGATE_CASES = [
    ("x=[inf ones(1,15)];", "out=fft(x);"),
    ("x=[nan ones(1,15)];", "out=fft(x);"),
    ("x=1e308*ones(1,16);", "out=fft(x);"),
    ("x=sin(1:15);", "out=fft(x);"),
    ("x=sin(1:128);", "out=fft(x);"),
    ("x=reshape(1:16,4,4);", "out=fft(x);"),
    ("x=int32(ones(1,16));", "out=fft(x);"),
    ("x=single(sin(1:16));", "out=fft(x);"),
    ("x=sin(1:16);", "out=fft(x,2);"),
    ("x=sin(1:16);", "out=fft(x+1);"),
    ("", "out=fft(missing);"),
    ("fft=1:16; x=sin(1:16);", "out=fft(x);"),
    ("function y=fft(x)\n y=42;\nend\nx=sin(1:16);",
     "out=fft(x);"),
    ("function y=f1454(x)\n y=fft(x);\nend",
     "out=f1454(sin(1:16));"),
    ("vv=[inf ones(1,100)];", "out=sum(vv);"),
    ("vv=1:8;", "out=sum(vv);"),
    ("", "out=sum(missing);"),
    ("x=[1 -2];", "out=abs(x);"),
    ("x=[1 -2];", "out=abs(x)"),
    ("", "out=nosuchfn1454(1);"),
    ("s.a=3.5;", "out=s.missing;"),
    ("s2(1).a=1; s2(2).a=2;", "out=s2.a;"),
    ("x=sin(1:16);", "out=fft(x)"),
]


def run_case(setup, stmt, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        if setup:
            it.run(mr.parse_source(setup))
        it.run(mr.parse_source(stmt))
        v = np.asarray(it.env["out"])
        return ("ok", v, list(it.output))
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e),
                list(it.output))


class TestSpeed1454(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True
        ENABLED1448[0] = True
        ENABLED1442[0] = True
        ENABLED1435[0] = True
        ENABLED1428[0] = True
        ENABLED1421[0] = True
        ENABLED1414[0] = True
        ENABLED1404[0] = True
        ENABLED1396[0] = True
        ENABLED1381[0] = True

    def _warm(self, it, progs):
        ENABLED[0] = True
        for _ in range(50):
            for prog in progs:
                it.run(prog)
            if STATE["status"] in ("ready", "disabled",
                                   "failed") \
                    and STATE1448["status"] in (
                        "ready", "disabled", "failed") \
                    and STATE1442["status"] in (
                        "ready", "disabled", "failed"):
                break
            time.sleep(0.1)

    def _ready(self):
        return STATE["status"] == "ready" \
            and STATE1448["status"] == "ready" \
            and STATE1442["status"] == "ready"

    def _assert_bit_exact(self, cases):
        for setup, stmt in cases:
            pre = run_case(setup, stmt, False)
            post = run_case(setup, stmt, True)
            self.assertEqual(pre[0], post[0], stmt)
            if pre[0] == "ok":
                self.assertEqual(pre[1].dtype.str,
                                 post[1].dtype.str, stmt)
                self.assertEqual(pre[1].shape,
                                 post[1].shape, stmt)
                self.assertEqual(pre[1].tobytes(),
                                 post[1].tobytes(), stmt)
                self.assertEqual(pre[2], post[2], stmt)
            else:
                self.assertEqual(pre[1:], post[1:], stmt)

    def test_fft_tolerance_differential(self):
        for setup, stmt in FFT_CASES:
            pre = run_case(setup, stmt, False)
            post = run_case(setup, stmt, True)
            self.assertEqual(pre[0], post[0], stmt)
            a, b = pre[1], post[1]
            self.assertEqual(a.shape, b.shape, stmt)
            m = float(np.max(np.abs(a))) or 1.0
            diff = float(np.max(np.abs(a - b)))
            self.assertLessEqual(diff, 1e-11 * m,
                                 (stmt, diff, m))
            self.assertEqual(pre[2], post[2], stmt)

    def test_carry_bit_exact_differential(self):
        self._assert_bit_exact(CARRY_CASES)

    def test_delegate_bit_exact(self):
        self._assert_bit_exact(DELEGATE_CASES)

    def test_multi_statement_delegates(self):
        # غلام: بدنهٔ چندجمله‌ای دست پیشینی می‌مونه و
        # همون نتیجه رو می‌ده.
        self._assert_bit_exact([
            ("", "x=sin(1:16); out=fft(x); z1454=1;"),
            ("", "vv=1:2000; out=sum(vv); z1454=1;"),
            ("", "s.b=1:16; out=s.b; z1454=1;"),
        ])

    def test_m_file_shadow_next_call(self):
        # غلام: سایهٔ fft.m وسط جلسه از فراخوان بعد؛
        # پروب cwd تو کرنله و واگذار می‌کنه.
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                run_case("x=sin(1:16);", "out=fft(x);", True)
                with open(os.path.join(d, "fft.m"),
                          "w") as fh:
                    fh.write("function y=fft(x)\ny=42;\nend\n")
                post = run_case("x=sin(1:16);",
                                "out=fft(x);", True)
                self.assertEqual(
                    post[1].tobytes(),
                    np.array([[42.0]]).tobytes())
                os.unlink(os.path.join(d, "fft.m"))
            finally:
                os.chdir(old)

    def test_path_and_readonly(self):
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
            self.assertEqual(HITS[0], h)
        it._path = []
        # غلام: ورودی فقط‌خواندنی fft عین ۱۴۴۲ گرفته
        # می‌شه، sum عین ۱۴۴۸ واگذار.
        it.env["x"] = np.frombuffer(
            np.sin(np.arange(1, 17, dtype=float)).tobytes(),
            dtype=float).reshape(1, -1)
        self.assertFalse(it.env["x"].flags.writeable)
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h + 1)
        it.env["vv"] = np.frombuffer(
            np.arange(1, 2001, dtype=float).tobytes(),
            dtype=float).reshape(1, -1)
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)

    def test_target_overwrite_echo_and_figure(self):
        # غلام: هدف غیرآرایه‌ای از _set_var می‌ره و
        # تخریب onCleanup سر جاشه؛ اکوی بی‌; واگذار؛
        # فیگور معلق در عمق صفر واگذار و فلاش پیشینی.
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16);"))
        p_fft = mr.parse_source("y=fft(x);")
        self._warm(it, [p_fft])
        if not self._ready():
            self.skipTest("kernels not ready")
        it.run(mr.parse_source(
            "y=onCleanup(@() disp('gone1454'));"))
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h + 1)
        self.assertIn("gone1454", it.output)
        for enabled in (False, True):
            ENABLED[0] = enabled
            it2 = mr.run_source("x=sin(1:16);\ny=fft(x)",
                                echo_results=True)
            self.assertTrue(
                any(line.startswith("y =")
                    for line in it2.output),
                (enabled, it2.output))
        ENABLED[0] = True
        outs = []
        for enabled in (False, True):
            ENABLED[0] = enabled
            it3 = mr.Interpreter()
            it3.run(mr.parse_source("x=sin(1:16);"))
            # غلام: عمق دستی تا فیگور بعد از plot معلق
            # بمونه و فلاشش بیفته گردن run بعدی.
            it3._run_depth = 1
            it3.run(mr.parse_source("plot(1:3);"))
            it3._run_depth = 0
            self.assertTrue(it3.figures)
            h = HITS[0]
            it3.run(p_fft)
            outs.append(list(it3.output))
            if enabled:
                # غلام: فیگور معلق یعنی صندلی نگرفته و
                # فلاش رو پیشینی کرده.
                self.assertEqual(HITS[0], h)
        self.assertEqual(outs[0], outs[1])
        self.assertTrue(outs[1])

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
        h, h48, h42 = HITS[0], HITS1448[0], HITS1442[0]
        it.run(p_fft)
        it.run(p_sum)
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        # غلام: با پرچم ما خاموش، پیشینی‌ها خودشون
        # می‌گیرن و شمارنده‌هاشون بالا می‌ره.
        self.assertGreater(HITS1448[0], h48)
        self.assertGreater(HITS1442[0], h42)
        ENABLED[0] = True
        for p in (p_fft, p_sum, p_mean, p_struct):
            h, h48, h42 = HITS[0], HITS1448[0], HITS1442[0]
            it.run(p)
            self.assertEqual(HITS[0], h + 1)
            # غلام: شمارندهٔ ۱۴۴۸ و ۱۴۴۲ هم روی فرم‌های
            # گرفتهٔ ما بالا می‌ره عین مسیر پیشینی.
            self.assertGreater(HITS1448[0], h48)
            self.assertGreater(HITS1442[0], h42)
        # predecessor fft flags cleared: fft not taken
        for flag in (ENABLED1448, ENABLED1442, ENABLED1428,
                     ENABLED1421, ENABLED1414, ENABLED1404,
                     ENABLED1396, ENABLED1381):
            flag[0] = False
            h = HITS[0]
            it.run(p_fft)
            self.assertEqual(HITS[0], h)
            flag[0] = True
        # غلام: پرچم ۱۴۴۸ خاموش یعنی sum و struct
        # این‌جا گرفته نمی‌شن.
        ENABLED1448[0] = False
        h = HITS[0]
        it.run(p_sum)
        it.run(p_struct)
        self.assertEqual(HITS[0], h)
        ENABLED1448[0] = True
        # غلام: پرچم ۱۴۴۲ و ۱۴۳۵ خاموش یعنی struct
        # این‌جا گرفته نمی‌شه.
        for flag in (ENABLED1442, ENABLED1435):
            flag[0] = False
            h = HITS[0]
            it.run(p_struct)
            self.assertEqual(HITS[0], h)
            flag[0] = True
        # non-finite fft delegates: no hit, exact result
        it.run(mr.parse_source("x=[inf ones(1,15)];"))
        h = HITS[0]
        it.run(p_fft)
        self.assertEqual(HITS[0], h)
        self.assertFalse(np.all(np.isfinite(it.env["y"])))

    def test_run_call_shape(self):
        # غلام: شکل‌های فراخوان run عین پیشینی؛ بسته،
        # نبسته، kwargs و خطای شمار آرگومان.
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16);"))
        p_fft = mr.parse_source("y=fft(x);")
        self._warm(it, [p_fft])
        if not self._ready():
            self.skipTest("kernels not ready")
        self.assertTrue(callable(it.run))
        self.assertEqual(it.run.__name__, "run")
        h = HITS[0]
        mr.Interpreter.run(it, p_fft)
        self.assertEqual(HITS[0], h + 1)
        it.run(stmts=p_fft)
        with self.assertRaises(TypeError):
            it.run()
        with self.assertRaises(TypeError):
            it.run(p_fft, p_fft)
        with self.assertRaises(TypeError):
            it.run(nosuchkw1454=1)

    def test_killswitch(self):
        # غلام: TARAZ_NO_SPEED1454=1 یعنی هیچ وصله‌ای
        # ثبت نمی‌شه و fft عادی کار می‌کنه.
        code = (
            "import mr; mr.run_source('x=1;');"
            "assert not hasattr(mr, '_speed1454_enabled');"
            "it = mr.Interpreter();"
            "it.run(mr.parse_source('x=sin(1:16);'));"
            "it.run(mr.parse_source('y=fft(x);'));"
            "assert abs(it.env['y'][0,0].real"
            " - 1.6477841626804346) < 1e-12;"
            "print('killswitch ok')")
        env = dict(os.environ, TARAZ_NO_SPEED1454="1")
        root = os.path.dirname(os.path.dirname(
            os.path.dirname(os.path.abspath(__file__))))
        r = subprocess.run([sys.executable, "-c", code],
                           cwd=root, env=env,
                           capture_output=True, text=True,
                           timeout=300)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("killswitch ok", r.stdout)


if __name__ == "__main__":
    unittest.main()
