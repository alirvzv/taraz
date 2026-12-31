#!/usr/bin/env python3
# غلام: بنچ گام ۱۴۴۲ — fft کوچک با کرنل دیسپچ C
# پیش/پس با توگل پرچم درهم‌تنیده در یک پروسس، بازوی
# NumPy داخل همون اجرا، کنترل‌های sum/mean/fft32/
# fft64/struct و مالیات فرم واگذاری. ستون pre پرچم
# خاموش با wrapper نصب‌شده‌ست و مالیات فراخوانش توش
# هست؛ با TARAZ_NO_SPEED1442=1 عدد HEAD خالص چاپ
# می‌شه. عدد مطلق زیر بار موازی قطعی نیست؛ نسبت
# درون‌اجرا شاهد است.
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
for _k in ("1359", "1381", "1404", "1414", "1421",
           "1428", "1442"):
    os.environ.setdefault(f"TARAZ_SPEED{_k}_SYNC", "1")
import numpy as np  # noqa: E402
import mr  # noqa: E402

mr.run_source("x=1;")
it = mr.Interpreter()
it.run(mr.parse_source(
    "s.a=3.5; s.b=1:16; vv=1:2000; x=sin(1:16); "
    "x32=sin(1:32); x64=sin(1:64); acc=0;"))
FORMS = {
    "y=fft(x); n16": "y=fft(x);",
    "y=fft(x32); n32": "y=fft(x32);",
    "y=fft(x64); n64": "y=fft(x64);",
    "out=sum(vv); ctrl": "out=sum(vv);",
    "out=mean(vv); ctrl": "out=mean(vv);",
    "out=s.b; struct ctrl": "out=s.b;",
    "out=s.a; struct ctrl": "out=s.a;",
    "acc=acc+1; tax": "acc=acc+1;",
}
progs = {k: mr.parse_source(v) for k, v in FORMS.items()}
for p in progs.values():
    for _ in range(500):
        it.run(p)
ENABLED = getattr(mr, "_speed1442_enabled", None)
print("loadavg", os.getloadavg(),
      "state1442",
      getattr(mr, "_speed1442_state", {}).get("status"),
      "calib",
      getattr(mr, "_speed1442_state", {}).get("calib"),
      "hits1442",
      getattr(mr, "_speed1442_hits", [None])[0])

# غلام: بازوهای NumPy هم‌اسکریپت؛ sum/mean نامپای
# قرارداد دقت f64 داره و تراز longdouble، نسبت فقط
# برای مرجع شکافه.
vv_np = np.arange(1, 2001, dtype=float)
# غلام: ورودی نامپای از پیش ساخته شه تا ساخت آرایه
# تو زمان نیفته.
_x16 = np.sin(np.arange(1, 17, dtype=float))
_x32 = np.sin(np.arange(1, 33, dtype=float))
_x64 = np.sin(np.arange(1, 65, dtype=float))
NP_ARMS = {
    "np.fft.fft(x16)": lambda: np.fft.fft(_x16),
    "np.fft.fft(x32)": lambda: np.fft.fft(_x32),
    "np.fft.fft(x64)": lambda: np.fft.fft(_x64),
    "np.sum(vv) f64": lambda: np.sum(vv_np),
    "np.mean(vv) f64": lambda: np.mean(vv_np),
}
for name, f in NP_ARMS.items():
    ts = []
    for rep in range(19):
        t0 = time.process_time()
        for _ in range(2000):
            f()
        if rep >= 4:
            ts.append((time.process_time() - t0)
                      / 2000 * 1e6)
    print(f"numpy {name:20s} "
          f"{statistics.median(ts):8.3f} us")

if ENABLED is None:
    # غلام: حالت HEAD با killswitch؛ فقط زمان فرم‌ها.
    for name, p in progs.items():
        ts = []
        for rep in range(19):
            t0 = time.process_time()
            for _ in range(2000):
                it.run(p)
            if rep >= 4:
                ts.append((time.process_time() - t0)
                          / 2000 * 1e6)
        print(f"head {name:22s} "
              f"{statistics.median(ts):8.3f} us")
else:
    for name, p in progs.items():
        res = {}
        for rep in range(19):
            order = (False, True) if rep % 2 == 0 \
                else (True, False)
            for en in order:
                ENABLED[0] = en
                t0 = time.process_time()
                for _ in range(2000):
                    it.run(p)
                dt = (time.process_time() - t0) \
                    / 2000 * 1e6
                if rep >= 4:
                    res.setdefault(en, []).append(dt)
        pre = statistics.median(res[False])
        post = statistics.median(res[True])
        print(f"{name:22s} pre {pre:8.3f} post {post:8.3f} "
              f"ratio {pre / post:7.3f}x "
              f"delta {post - pre:+.3f}us")
    ENABLED[0] = True
it.run(mr.parse_source("y=fft(x);"))
print("checksum fft16[0]",
      complex(it.env["y"][0, 0]),
      "loadavg", os.getloadavg())
