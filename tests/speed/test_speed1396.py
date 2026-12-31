#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Guard step1396: one lean top _exec seat taking both
ready forms of steps 1381 (small fft) and 1388 (ready
vector sum/mean), reusing their kernels
(ext/speed/ext_speed1396.py). Differential pre (flag
cleared, full predecessor stack) vs post, bit-for-bit on
`out` for both forms, plus hits, predecessor-flag
respect (1381/1388/1359 toggles keep their meaning),
.m shadow mid-session and timing witnesses. Bench:
fuzz/speed1396.py. Run with TARAZ_SPEED1359_SYNC=1 and
TARAZ_SPEED1381_SYNC=1 for determinism."""
import os
import statistics
import tempfile
import time
import unittest

import numpy as np

os.environ.setdefault("TARAZ_SPEED1359_SYNC", "1")
os.environ.setdefault("TARAZ_SPEED1381_SYNC", "1")
import mr  # noqa: E402

mr.run_source("x=1;")  # ext load
# غلام: پرچم و شمارندهٔ خود گام و هر سه پیشینی
ENABLED = mr._speed1396_enabled
HITS = mr._speed1396_hits
ENABLED1381 = mr._speed1381_enabled
STATE1381 = mr._speed1381_state
ENABLED1388 = mr._speed1388_enabled
ENABLED1359 = mr._speed1359_enabled
STATE1359 = mr._speed1359_state

CASES = [
    # fft form (step 1381 window)
    "x=sin(1:16); out=fft(x);",
    "x=sin(1:64); out=fft(x);",
    "x=(sin(1:16))'; out=fft(x);",
    "x=cos(2*pi*(0:15)/16); out=fft(x);",
    "x=ones(1,16); out=fft(x);",
    "x=zeros(1,16); out=fft(x);",
    "x=[inf ones(1,15)]; out=fft(x);",
    "x=[nan ones(1,15)]; out=fft(x);",
    "x=1e308*ones(1,16); out=fft(x);",
    "x=5e-324*ones(1,16); out=fft(x);",
    "x=reshape(sin(1:64),8,8); out=fft(x);",
    "x=(1+2i)*sin(1:16); out=fft(x);",
    "x=5; out=fft(x);",
    "x=sin(1:2047); out=fft(x);",
    "x=sin(1:2048); out=fft(x);",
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
    "x=sin(1:16); x=fft(x); out=x;",
    "x=sin(1:16); out=fft(x)",
    # sum/mean form (step 1388 window)
    "vv=1:2000; out=sum(vv);",
    "vv=1:2000; out=mean(vv);",
    "vv=(1:2000)'; out=sum(vv);",
    "vv=sin(1:2000).*exp(cos(1:2000)*20); out=sum(vv);",
    "vv=[1e16 ones(1,99998) -1e16]; out=sum(vv);",
    "vv=[inf ones(1,100)]; out=sum(vv);",
    "vv=[inf -inf ones(1,100)]; out=sum(vv);",
    "vv=[nan ones(1,100)]; out=mean(vv);",
    "vv=-zeros(1,100); out=sum(vv);",
    "vv=5e-324*ones(1,100); out=sum(vv);",
    "vv=1e308*ones(1,100); out=mean(vv);",
    "vv=1:8; out=sum(vv);",
    "A=reshape(sin(1:10000),100,100); out=sum(A);",
    "vv=1:4000; ww=vv(1:2:end); out=sum(ww);",
    "vv=1:2000; out=sum(vv,2);",
    "vv=1:2000; out=sum(vv+1);",
    "vv=(1+2i)*ones(1,100); out=sum(vv);",
    "vv=int32(ones(1,100)); out=sum(vv);",
    "vv=true(1,100); out=sum(vv);",
    "out=sum(missing);",
    "sum=1:20; vv=1:2000; out=sum(vv);",
    "mean=1:20; vv=1:2000; out=mean(vv);",
    "function out=f(vv)\n out=sum(vv);\nend\n"
    "out=f(1:2000);",
    "vv=1:2000; out=sum(vv)",
    "vv=1:2000; vv=sum(vv); out=vv;",
    # mixed forms in one program
    "x=sin(1:16); vv=1:2000; y=fft(x); out=sum(vv);",
    "x=sin(1:16); vv=1:2000; s=sum(vv); out=fft(x);",
]
for _n in (1, 2, 3, 5, 15, 16, 17, 63, 64, 65, 128, 255,
           1024):
    CASES.append(f"x=sin(1:{_n}).*exp(cos(1:{_n})); "
                 "out=fft(x);")
for _n in (15, 16, 17, 128, 129, 2000):
    CASES.append(
        f"vv=sin(1:{_n}).*exp(cos(1:{_n})*15); out=sum(vv);")
    CASES.append(
        f"vv=sin(1:{_n}).*exp(cos(1:{_n})*15); out=mean(vv);")


def run_case(src, enabled):
    ENABLED[0] = enabled
    it = mr.Interpreter()
    try:
        it.run(mr.parse_source(src))
        v = np.asarray(it.env["out"])
        return ("ok", v.dtype.str, v.shape, v.tobytes())
    except Exception as e:  # noqa: BLE001
        return ("err", type(e).__name__, str(e))


class TestSpeed1396(unittest.TestCase):
    def setUp(self):
        # غلام: صندلی ۱۴۰۴ بالای این لایه fft توان‌دویی را
        # با تلرانس می‌گیرد؛ نگهبان بیت‌به‌بیت خاموشش می‌کند.
        e = getattr(mr, "_speed1404_enabled", None)
        if e is not None:
            e[0] = False

    def tearDown(self):
        ENABLED[0] = True
        ENABLED1381[0] = True
        ENABLED1388[0] = True
        ENABLED1359[0] = True
        e = getattr(mr, "_speed1404_enabled", None)
        if e is not None:
            e[0] = True

    def _warm(self, it, progs):
        ENABLED[0] = True
        for _ in range(50):
            for prog in progs:
                it.run(prog)
            if STATE1381["status"] in ("ready", "disabled",
                                       "failed") \
                    and STATE1359["status"] in (
                        "ready", "disabled", "failed"):
                break
            time.sleep(0.1)

    def test_differential(self):
        for src in CASES:
            self.assertEqual(run_case(src, False),
                             run_case(src, True), src)

    def test_m_file_shadows_next_call(self):
        with tempfile.TemporaryDirectory() as d:
            old = os.getcwd()
            try:
                os.chdir(d)
                for src, fname in (
                        ("x=sin(1:16); out=fft(x);",
                         "fft.m"),
                        ("vv=1:2000; out=sum(vv);",
                         "sum.m")):
                    name = fname[:-2]
                    self.assertEqual(run_case(src, False),
                                     run_case(src, True))
                    with open(os.path.join(d, fname),
                              "w") as fh:
                        fh.write(f"function y={name}(x)\n"
                                 "y=42;\nend\n")
                    self.assertEqual(run_case(src, False),
                                     run_case(src, True))
                    self.assertEqual(
                        run_case(src, True)[3],
                        np.array([[42.0]]).tobytes())
                    os.unlink(os.path.join(d, fname))
            finally:
                os.chdir(old)

    def test_readonly_sum_delegates(self):
        it = mr.Interpreter()
        arr = np.arange(1, 2001, dtype=float).reshape(1, -1)
        arr.flags.writeable = False
        it.env["vv"] = arr
        prog = mr.parse_source("out=sum(vv);")
        self._warm(it, [prog])
        ENABLED[0] = True
        h = HITS[0]
        it.run(prog)
        self.assertEqual(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         2001000.0)

    def test_hits_and_predecessor_flag_respect(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        p_fft = mr.parse_source("y=fft(x);")
        p_sum = mr.parse_source("out=sum(vv);")
        self._warm(it, [p_fft, p_sum])
        if STATE1381["status"] != "ready" \
                or STATE1359["status"] != "ready":
            self.skipTest(
                f"kernels {STATE1381['status']}/"
                f"{STATE1359['status']}")
        # own flag cleared: no take on either form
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
        # be taken here (1381/1388/1359 toggles keep
        # their meaning), the other form still is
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
        # non-finite sum delegates: no hit, exact result
        it.run(mr.parse_source("vv=[inf ones(1,100)];"))
        h = HITS[0]
        it.run(p_sum)
        self.assertEqual(HITS[0], h)
        self.assertEqual(float(it.env["out"][0, 0]),
                         float("inf"))

    def test_timing_witness(self):
        it = mr.Interpreter()
        it.run(mr.parse_source("x=sin(1:16); vv=1:2000;"))
        progs = {"fft": mr.parse_source("y=fft(x);"),
                 "sum": mr.parse_source("out=sum(vv);")}
        self._warm(it, list(progs.values()))
        if STATE1381["status"] != "ready" \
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
