#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1435: prepared struct-field read
(ext/speed/ext_speed1435.py) -- one-statement
_exec_body wrapper plus _exec seat above step 1428.
Differential pre (flag cleared, full predecessor stack)
vs post for both entry points (single-statement body
through the wrapper, multi-statement body through the
seat): taken forms exact (scalar f64/logical copied
fresh, everything else the identical shared object),
delegated forms exact including errors, echo, function
frames, onCleanup target destruction, sum.m shadow
through the wrapper's call dispatch, killswitch, hits,
and timing witnesses (struct scalar/vector faster,
sum control not slower). Run with the predecessor
SYNC env vars for determinism."""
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
           "TARAZ_SPEED1421_SYNC", "TARAZ_SPEED1428_SYNC"):
    os.environ.setdefault(_k, "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و پیشینی ۱۴۲۸
ENABLED = mr._speed1435_enabled
HITS = mr._speed1435_hits
HITS1428 = mr._speed1428_hits
STATE1428 = mr._speed1428_state

SETUP = ("s.a=3.5; s.b=1:16; s.m=[1 2;3 4]; s.name='hi'; "
         "s.flag=true; s.off=false; s.z=1+2i; "
         "s.one=single(2.5); s.i=int32(7); s.c={1,'x'}; "
         "s.inner.x=9; s.empty=[]; s.neg=-0; s.inf=inf; "
         "s.f=@sin;")
# Taken reads: exact differential, hit must rise.
TAKEN = ["out=s.a;", "out=s.b;", "out=s.m;", "out=s.name;",
         "out=s.flag;", "out=s.off;", "out=s.z;",
         "out=s.one;", "out=s.i;", "out=s.c;",
         "out=s.inner;", "out=s.empty;", "out=s.neg;",
         "out=s.inf;", "out=s.f;"]
# Delegated reads: exact differential, no hit.
DELEGATE = [
    ("out=s.missing;", SETUP),
    ("out=q.a;", SETUP),
    ("out=s.('a');", SETUP),
    ("out=s.inner.x;", SETUP),
    ("out=vv.a;", "vv=1:16;"),
    ("out=c.a;", "c={1,2};"),
    ("out=s2.a;", "s2(1).a=1; s2(2).a=2;"),
    ("out=s2.a;", "s2=struct('a',{});"),
    ("[x,y]=s2.a;", "s2(1).a=1; s2(2).a=2;"),
    ("out=s.a+1;", SETUP),
    ("s.a;", SETUP),
]


def snap(v):
    # غلام: عکس مقدار برای دیفرانسیل؛ آرایه بیت‌به‌بیت،
    # struct/cell بازگشتی، بقیه نوع و repr.
    if type(v) is np.ndarray:
        return ("nd", v.dtype.str, v.shape, v.tobytes())
    if isinstance(v, mr.StructArray):
        return ("struct", tuple(v.fields),
                tuple(tuple(tuple((f, snap(d[f]))
                                  for f in v.fields)
                            for d in row)
                      for row in v.data))
    if isinstance(v, mr.CellArray):
        return ("cell", tuple(tuple(snap(c) for c in row)
                              for row in v.data))
    return (type(v).__name__, repr(v))


def run_case(setup, read, enabled, multi=False):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        if setup:
            it.run(mr.parse_source(setup))
        src = read + " z1435=1;" if multi else read
        it.run(mr.parse_source(src))
        return ("ok", snap(it.env.get("out")),
                snap(it.env.get("s")), list(it.output))
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e),
                list(it.output))


class TestSpeed1435(unittest.TestCase):
    def tearDown(self):
        ENABLED[0] = True

    def _diff(self, setup, read):
        for multi in (False, True):
            pre = run_case(setup, read, False, multi)
            post = run_case(setup, read, True, multi)
            self.assertEqual(pre, post, (read, multi))

    def test_taken_differential_both_entries(self):
        for read in TAKEN:
            self._diff(SETUP, read)

    def test_delegate_differential_both_entries(self):
        for read, setup in DELEGATE:
            self._diff(setup, read)

    def test_hits_taken_and_delegated(self):
        it = mr.Interpreter()
        it.run(mr.parse_source(SETUP))
        ENABLED[0] = False
        h = HITS[0]
        it.run(mr.parse_source("out=s.b;"))
        self.assertEqual(HITS[0], h)
        ENABLED[0] = True
        it.run(mr.parse_source("out=s.b;"))       # wrapper
        self.assertEqual(HITS[0], h + 1)
        # غلام: اسکالر چندجمله‌ای رو مسیر سریع هسته
        # می‌گیره؛ صندلی برای غیراسکالره.
        it.run(mr.parse_source("out=s.b; z=1;"))  # seat
        self.assertEqual(HITS[0], h + 2)
        for read, _setup in DELEGATE[:7]:
            try:
                it.run(mr.parse_source(read))
            except Exception:  # noqa: BLE001
                pass
        self.assertEqual(HITS[0], h + 2)

    def test_scalar_fresh_other_shared_identity(self):
        # غلام: اسکالر f64/منطقی کپی تازه عین هسته، بقیه
        # همون شیء مشترک _field_value.
        it = mr.Interpreter()
        it.run(mr.parse_source(SETUP))
        d = it.env["s"].data[0][0]
        it.run(mr.parse_source("out=s.a;"))
        self.assertIsNot(it.env["out"], d["a"])
        it.env["out"][0, 0] = 99
        self.assertEqual(float(d["a"][0, 0]), 3.5)
        it.run(mr.parse_source("out=s.flag;"))
        self.assertIsNot(it.env["out"], d["flag"])
        self.assertEqual(it.env["out"].dtype, np.dtype(bool))
        for read, field in (("out=s.b;", "b"),
                            ("out=s.name;", "name"),
                            ("out=s.z;", "z"),
                            ("out=s.one;", "one"),
                            ("out=s.c;", "c"),
                            ("out=s.inner;", "inner")):
            it.run(mr.parse_source(read))
            self.assertIs(it.env["out"], d[field], read)

    def test_target_old_types_and_self_assign(self):
        # غلام: هدف با مقدار قبلی غیرآرایه (رشته/struct)
        # از _set_var می‌ره و تخریب onCleanup سر جاشه؛
        # انتساب به خود پایه هم دقیق.
        self._diff(SETUP + " out='old';", "out=s.b;")
        self._diff(SETUP + " out=s;", "out=s.name;")
        self._diff(SETUP, "s=s.a;")
        self._diff(SETUP, "s=s.b;")
        for enabled in (False, True):
            ENABLED[0] = enabled
            it = mr.Interpreter()
            it.run(mr.parse_source(SETUP))
            it.run(mr.parse_source(
                "out=onCleanup(@() disp('gone1435'));"))
            it.run(mr.parse_source("out=s.b;"))
            self.assertIn("gone1435", it.output)
            self.assertEqual(it.env["out"].shape, (1, 16))

    def test_function_frame_and_nested(self):
        # غلام: درون تابع هم گرفته می‌شه (env همون
        # Scope هسته‌ست) و نتیجه دقیق.
        setup = (SETUP + " function y=f1435(s)\n"
                 " y=s.b;\nend\n"
                 "function y=g1435(s)\n"
                 " y=s.a;\nend\n")
        self._diff(setup, "out=f1435(s);")
        self._diff(setup, "out=g1435(s);")
        it = mr.Interpreter()
        it.run(mr.parse_source(setup))
        h = HITS[0]
        it.run(mr.parse_source("out=f1435(s);"))
        self.assertGreater(HITS[0], h)

    def test_echo_delegates_suppressed_takes(self):
        # غلام: اکوی اسکریپت یعنی واگذاری تا چاپ هسته
        # دقیق بمونه؛ با ; گرفته می‌شه و چاپی نیست.
        for enabled in (False, True):
            ENABLED[0] = enabled
            it = mr.run_source("s.a=3.5;\nout=s.a",
                               echo_results=True)
            self.assertEqual(it.output,
                             ["out =\n    3.5"])
        ENABLED[0] = True
        it = mr.Interpreter()
        it._echo_results = True
        it.run(mr.parse_source(SETUP))
        h = HITS[0]
        it.run(mr.parse_source("out=s.a"))
        self.assertEqual(HITS[0], h)
        it.run(mr.parse_source("out=s.a;"))
        self.assertEqual(HITS[0], h + 1)

    def test_injected_edge_values_delegate(self):
        # غلام: مقدار MultiOut ذخیره‌شده، کلید اضافهٔ
        # بیرون fields، فیلد بی‌کلید و زیرکلاس struct
        # همه واگذار می‌شن و رفتار هسته می‌ایسته.
        def run_injected(mutate, enabled, read="out=s.a;"):
            ENABLED[0] = enabled
            it = mr.Interpreter()
            it.run(mr.parse_source(SETUP))
            mutate(it)
            h = HITS[0]
            try:
                it.run(mr.parse_source(read))
                return ("ok", snap(it.env.get("out")),
                        HITS[0] - h)
            except Exception as e:  # noqa: BLE001
                return ("err", type(e).__name__, str(e),
                        HITS[0] - h)

        def multi(it):
            it.env["s"].data[0][0]["a"] = mr.MultiOut(
                [np.array([[1.0]])])

        def extra_key(it):
            it.env["s"].data[0][0]["ghost"] = \
                np.array([[5.0]])

        def missing_key(it):
            del it.env["s"].data[0][0]["a"]

        class Sub(mr.StructArray):
            pass

        def subclass(it):
            s = it.env["s"]
            sub = object.__new__(Sub)
            sub.fields = s.fields
            sub.data = s.data
            sub._ncols = None
            it.env["s"] = sub

        for mutate, read in ((multi, "out=s.a;"),
                             (extra_key, "out=s.ghost;"),
                             (missing_key, "out=s.a;"),
                             (subclass, "out=s.a;")):
            pre = run_injected(mutate, False, read)
            post = run_injected(mutate, True, read)
            self.assertEqual(pre[:2] if pre[0] == "ok"
                             else pre[:3],
                             post[:2] if post[0] == "ok"
                             else post[:3], mutate)
            self.assertEqual(post[-1], 0, mutate)

    def test_shadow_sum_m_and_struct_resident(self):
        # غلام: سایهٔ sum.m وسط جلسه از مسیر dispatch
        # wrapper هم دیده می‌شه؛ خواندن struct ساکن env
        # سایه‌پذیر نیست و گرفته می‌شه.
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                it = mr.Interpreter()
                it.run(mr.parse_source(
                    SETUP + " vv=1:2000;"))
                it.run(mr.parse_source("out=sum(vv);"))
                self.assertEqual(float(it.env["out"][0, 0]),
                                 2001000.0)
                with open(os.path.join(d, "sum.m"),
                          "w") as fh:
                    fh.write("function y=sum(x)\n"
                             "y=42;\nend\n")
                with open(os.path.join(d, "s.m"),
                          "w") as fh:
                    fh.write("function y=s()\n"
                             "y=43;\nend\n")
                it.run(mr.parse_source("out=sum(vv);"))
                self.assertEqual(float(it.env["out"][0, 0]),
                                 42.0)
                h = HITS[0]
                it.run(mr.parse_source("out=s.b;"))
                self.assertEqual(HITS[0], h + 1)
                self.assertEqual(it.env["out"].shape,
                                 (1, 16))
            finally:
                os.chdir(old)

    def test_sum_dispatch_reaches_1428(self):
        # غلام: dispatch wrapper خودش sum نمی‌گیره؛ hit
        # صندلی ۱۴۲۸ بالا می‌ره و hit این گام نه.
        it = mr.Interpreter()
        it.run(mr.parse_source("vv=1:2000;"))
        p = mr.parse_source("out=sum(vv);")
        ENABLED[0] = True
        for _ in range(50):
            it.run(p)
            if STATE1428["status"] in ("ready",
                                       "disabled",
                                       "failed"):
                break
            time.sleep(0.1)
        if STATE1428["status"] != "ready":
            self.skipTest("kernel 1428 not ready")
        h, h28 = HITS[0], HITS1428[0]
        it.run(p)
        self.assertEqual(HITS[0], h)
        self.assertGreater(HITS1428[0], h28)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)

    def test_killswitch(self):
        # غلام: TARAZ_NO_SPEED1435=1 یعنی هیچ وصله‌ای
        # ثبت نمی‌شه و خواندن struct عادی کار می‌کنه.
        code = (
            "import mr; mr.run_source('x=1;');"
            "assert not hasattr(mr, '_speed1435_enabled');"
            "it = mr.Interpreter();"
            "it.run(mr.parse_source('s.b=1:16;'));"
            "it.run(mr.parse_source('out=s.b;'));"
            "assert it.env['out'].shape == (1, 16);"
            "print('killswitch ok')")
        env = dict(os.environ, TARAZ_NO_SPEED1435="1")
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
        it.run(mr.parse_source(SETUP + " vv=1:2000;"))
        progs = {"scalar": mr.parse_source("out=s.a;"),
                 "vector": mr.parse_source("out=s.b;"),
                 "sum": mr.parse_source("out=sum(vv);")}
        ENABLED[0] = True
        for _ in range(300):
            for p in progs.values():
                it.run(p)

        def med(prog, enabled):
            ENABLED[0] = enabled
            ts = []
            for _ in range(9):
                t0 = time.process_time()
                for _ in range(2000):
                    it.run(prog)
                ts.append((time.process_time() - t0)
                          / 2000)
            return statistics.median(ts)

        # غلام: بردار شکاف اصلیه (مرتبهٔ بزرگی)، اسکالر
        # هم باید جلو بیفته و sum کنترل پسرفت نکنه.
        self.assertLess(med(progs["vector"], True),
                        0.5 * med(progs["vector"], False))
        self.assertLess(med(progs["scalar"], True),
                        0.95 * med(progs["scalar"], False))
        self.assertLess(med(progs["sum"], True),
                        1.10 * med(progs["sum"], False))


if __name__ == "__main__":
    unittest.main()
