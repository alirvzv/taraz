#!/usr/bin/env python3
# غلام: بنچ گام ۱۴۳۵ — خواندن فیلد struct پیش/پس با توگل
# پرچم درهم‌تنیده در یک پروسس، بازوی NumPy/dict داخل
# همون اجرا، کنترل‌های sum/mean/fft16 و مالیات فرم‌های
# واگذاری. عدد مطلق زیر بار موازی قطعی نیست؛ نسبت
# درون‌اجرا شاهد است.
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
for _k in ("1359", "1381", "1404", "1414", "1421", "1428"):
    os.environ.setdefault(f"TARAZ_SPEED{_k}_SYNC", "1")
import numpy as np  # noqa: E402
import mr  # noqa: E402

mr.run_source("x=1;")
it = mr.Interpreter()
it.run(mr.parse_source(
    "s.a=3.5; s.b=1:16; s.name='hi'; vv=1:2000; "
    "x=sin(1:16); acc=0;"))
ENABLED = mr._speed1435_enabled
FORMS = {
    "out=s.a; scalar": "out=s.a;",
    "out=s.b; vector": "out=s.b;",
    "out=s.name; char": "out=s.name;",
    "out=sum(vv); ctrl": "out=sum(vv);",
    "out=mean(vv); ctrl": "out=mean(vv);",
    "y=fft(x); n16 ctrl": "y=fft(x);",
    "acc=acc+1; tax": "acc=acc+1;",
    "out=vv(1); tax": "out=vv(1);",
}
progs = {k: mr.parse_source(v) for k, v in FORMS.items()}
for p in progs.values():
    for _ in range(500):
        it.run(p)
print("loadavg", os.getloadavg(),
      "hits1435", mr._speed1435_hits[0],
      "state1428", mr._speed1428_state["status"])

# غلام: بازوهای NumPy/dict هم‌اسکریپت؛ dict هم‌معنای
# دقیق نیست (فقط lookup پایتونی) و نسبتش کف دیسپچه.
vv_np = np.arange(1, 2001, dtype=float)
x_np = np.sin(np.arange(1, 17, dtype=float))
d = {"a": 3.5}
NP_ARMS = {
    "dict d['a']": lambda: d["a"],
    "np.sum(vv) f64": lambda: np.sum(vv_np),
    "np.mean(vv) f64": lambda: np.mean(vv_np),
    "np.fft.fft(x16)": lambda: np.fft.fft(x_np),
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
    print(f"numpy {name:20s} {statistics.median(ts):8.3f} us")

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
            dt = (time.process_time() - t0) / 2000 * 1e6
            if rep >= 4:
                res.setdefault(en, []).append(dt)
    pre = statistics.median(res[False])
    post = statistics.median(res[True])
    print(f"{name:22s} pre {pre:8.3f} post {post:8.3f} "
          f"ratio {pre / post:7.3f}x delta {post - pre:+.3f}us")
ENABLED[0] = True
# غلام: فرم حلقه‌ای؛ اسکالر مسیر سریع هسته/JIT، بردار
# از wrapper می‌گذره.
for src in ("for k=1:2000, out=s.a; end",
            "for k=1:2000, out=s.b; end",
            "for k=1:2000, acc=acc+1; end"):
    p = mr.parse_source(src)
    res = {}
    for rep in range(13):
        order = (False, True) if rep % 2 == 0 \
            else (True, False)
        for en in order:
            ENABLED[0] = en
            t0 = time.process_time()
            for _ in range(50):
                it.run(p)
            dt = (time.process_time() - t0) / 50 / 2000 * 1e6
            if rep >= 3:
                res.setdefault(en, []).append(dt)
    pre = statistics.median(res[False])
    post = statistics.median(res[True])
    print(f"loop {src:32s} pre {pre:8.3f} post {post:8.3f} "
          f"delta {post - pre:+.3f}us/iter")
ENABLED[0] = True
it.run(mr.parse_source("out=s.a;"))
print("checksum s.a", float(it.env["out"][0, 0]),
      "hits1435", mr._speed1435_hits[0],
      "loadavg", os.getloadavg())
