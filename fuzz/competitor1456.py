#!/usr/bin/env python3
# Gholam: بنچ گام ۱۴۵۶ — بازسنجی مستقل پنج فرم گرم بعد از کرنل sum/mean گام ۱۴۴۸
"""Lane-5 competitor re-measure, step 1456, written fresh from the
documented step-1450 method (not copied from lane-3/1448 code):
five warm forms -- out=sum(vv); / out=mean(vv); with vv=1:2000,
y=fft(x); with x=sin(1:16), out=s.a; and out=s.b; with
s.a=3.5, s.b=1:16 -- Taraz vs NumPy in one process with
interleaved batches timed by process_time, Julia and Octave in a
fresh process per cycle when present (absent rivals get no
invented number). All TARAZ_SPEED*_SYNC flags for the seat stack
through 1448 are set before importing mr, so kernels build
synchronously; seat hit counters at the end must match the call
counts to prove the warm seats were actually taken.
3 cycles, block order rotates per cycle; reported value is the
median of the 3 cycle medians. Discarded warmup 2000 calls per
form (Julia sum 5000). Batch sizes: sum/mean 1000, fft/struct
2000; 15 batches per cycle. Checksums compared across arms.
Accuracy contract differs for sum/mean: Taraz keeps longdouble
accumulation, NumPy/Julia/Octave give float64, so those ratios
are a different-precision floor. NumPy struct arms are dict
lookups (nearest equivalent, not same semantics); Julia struct
reads can hoist and are flagged, not claimed. Octave mean is an
m-file function, not a kernel. JSON to stdout; run several times
for run-to-run ranges. Load average stamped start/end and per
cycle: under parallel load ratios are contaminated and absolute
Taraz microseconds plus medians are the witness."""
import os
import sys

# Gholam: پرچم‌های sync کل پشتهٔ صندلی‌ها پیش از import mr، وگرنه کرنل‌ها ناهم‌زمان ساخته می‌شن
for _flag in (
    "TARAZ_SPEED1359_SYNC", "TARAZ_SPEED1381_SYNC",
    "TARAZ_SPEED1404_SYNC", "TARAZ_SPEED1414_SYNC",
    "TARAZ_SPEED1421_SYNC", "TARAZ_SPEED1428_SYNC",
    "TARAZ_SPEED1442_SYNC", "TARAZ_SPEED1448_SYNC",
):
    os.environ.setdefault(_flag, "1")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.chdir(ROOT)

import hashlib  # noqa: E402
import json  # noqa: E402
import shutil  # noqa: E402
import statistics  # noqa: E402
import subprocess  # noqa: E402
import time  # noqa: E402

import numpy as np  # noqa: E402

import mr  # noqa: E402

JULIA = shutil.which("julia") or (
    os.path.expanduser("~/.juliaup/bin/julia")
    if os.path.exists(os.path.expanduser("~/.juliaup/bin/julia"))
    else None)
OCTAVE = shutil.which("octave-cli") or shutil.which("octave")
MATLAB = shutil.which("matlab")
SCILAB = shutil.which("scilab") or shutil.which("scilab-cli")

_VV = np.arange(1, 2001, dtype=float)
_X16 = np.sin(np.arange(1, 17, dtype=float))
_DICT = {"a": 3.5, "b": np.arange(1, 17, dtype=float)}

# Gholam: هر فرم = (setup تراز، جملهٔ تراز، متغیر خروجی، اندازهٔ دسته، دادهٔ NumPy، تابع NumPy)
FORMS = [
    ("sum2000", "vv=1:2000;", "out=sum(vv);", "out", 1000,
     _VV, lambda v: np.sum(v)),
    ("mean2000", "vv=1:2000;", "out=mean(vv);", "out", 1000,
     _VV, lambda v: np.mean(v)),
    ("fft16", "x=sin(1:16);", "y=fft(x);", "y", 2000,
     _X16, lambda v: np.fft.fft(v)),
    ("structscalar", "s.a=3.5; s.b=1:16;", "out=s.a;", "out", 2000,
     _DICT, lambda d: d["a"]),
    ("structvector", "s.a=3.5; s.b=1:16;", "out=s.b;", "out", 2000,
     _DICT, lambda d: d["b"]),
]
NAMES = [f[0] for f in FORMS]


def loadavg():
    with open("/proc/loadavg") as fh:
        return [float(v) for v in fh.read().split()[:3]]


def mr_sha():
    with open(os.path.join(ROOT, "mr.py"), "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def first_real(val):
    return float(np.asarray(val, dtype=complex).ravel()[0].real)


def taraz_numpy_cycle(cycle, warm):
    """One cycle: fresh interpreters, interleaved Taraz/NumPy batches."""
    engines = {}
    for name, setup, stmt, _var, _batch, _data, _fn in FORMS:
        it = mr.Interpreter()
        it.run(mr.parse_source(setup))
        engines[name] = (it, mr.parse_source(stmt))
    if warm:
        for name, _s, _t, _v, _b, data, fn in FORMS:
            it, prog = engines[name]
            for _ in range(2000):
                it.run(prog)
            for _ in range(2000):
                fn(data)
    taraz_batches = {name: [] for name in NAMES}
    numpy_batches = {name: [] for name in NAMES}
    spec = {f[0]: f for f in FORMS}
    for rep in range(15):
        shift = rep % len(NAMES)
        for name in NAMES[shift:] + NAMES[:shift]:
            _n, _s, _t, _v, batch, data, fn = spec[name]
            it, prog = engines[name]
            arms = ("taraz", "numpy") if (rep + cycle) % 2 == 0 \
                else ("numpy", "taraz")
            for arm in arms:
                start = time.process_time()
                if arm == "taraz":
                    for _ in range(batch):
                        it.run(prog)
                    taraz_batches[name].append(
                        (time.process_time() - start) / batch * 1e6)
                else:
                    for _ in range(batch):
                        fn(data)
                    numpy_batches[name].append(
                        (time.process_time() - start) / batch * 1e6)
    result = {}
    for name, _s, _t, var, _b, data, fn in FORMS:
        it, prog = engines[name]
        it.run(prog)  # Gholam: یک اجرای چک‌سام در پایان هر چرخه
        val = it.env[var]
        result[name] = {
            "taraz_us": statistics.median(taraz_batches[name]),
            "taraz_min_us": min(taraz_batches[name]),
            "numpy_us": statistics.median(numpy_batches[name]),
            "numpy_min_us": min(numpy_batches[name]),
            "taraz_check": first_real(val),
            "taraz_check_sum": float(
                np.asarray(val, dtype=complex).sum().real),
            "numpy_check": first_real(fn(data)),
        }
    return result


# Gholam: بازوی Julia؛ اختلال vv[1]+=1 جلوی بالاکشیدن حلقهٔ sum/mean رو می‌گیره
JULIA_SRC = r"""
using Statistics, FFTW
vv0 = collect(1.0:2000)
x16 = sin.(1.0:16)
function timed(f, batch)
    ts = Float64[]
    for r in 1:15
        t0 = time_ns()
        f(batch)
        push!(ts, (time_ns() - t0) / batch / 1000)
    end
    return median(ts)
end
# sum: warmup 5000, batches of 1000, checksum = perturbation series mean
function sum_loop(v, n)
    acc = 0.0
    for k in 1:n
        v[1] += 1.0
        acc += sum(v)
    end
    return acc
end
sum_loop(copy(vv0), 5000)
chk = Ref(0.0)
us = timed(1000) do n
    chk[] = sum_loop(copy(vv0), n) / n
end
println("sum2000 ", us, " ", chk[])
# mean: warmup 2000, batches of 1000
function mean_loop(v, n)
    acc = 0.0
    for k in 1:n
        v[1] += 1.0
        acc += mean(v)
    end
    return acc
end
mean_loop(copy(vv0), 2000)
us = timed(1000) do n
    chk[] = mean_loop(copy(vv0), n) / n
end
println("mean2000 ", us, " ", chk[])
# fft: warmup 2000, batches of 2000; argument, not a captured global
function fft_loop(x, n)
    acc = 0.0
    for k in 1:n acc += real(fft(x)[1]) end
    return acc
end
fft_loop(x16, 2000)
us = timed(2000) do n
    chk[] = fft_loop(x16, n) / n
end
println("fft16 ", us, " ", chk[])
# struct reads: mutable struct, mutation each iteration; may still hoist
mutable struct S1456
    a::Float64
    b::Vector{Float64}
end
function scalar_loop(s, n)
    acc = 0.0
    for k in 1:n
        acc += s.a
        s.a = 3.5 + (k % 2) * 0.0
    end
    return acc
end
function vector_loop(s, n)
    acc = 0.0
    for k in 1:n
        acc += s.b[1]
        s.b[1] = 1.0 + (k % 2) * 0.0
    end
    return acc
end
s = S1456(3.5, collect(1.0:16))
scalar_loop(s, 2000); vector_loop(s, 2000)
us = timed(2000) do n
    chk[] = scalar_loop(s, n) / n
end
println("structscalar ", us, " ", chk[])
us = timed(2000) do n
    chk[] = vector_loop(s, n) / n
end
println("structvector ", us, " ", chk[])
"""

# Gholam: بازوی Octave هم‌اسکریپت؛ حلقهٔ مفسر Octave تو عدد هست، مثل تراز
OCTAVE_SRC = """
vv=1:2000; x16=sin(1:16); s.a=3.5; s.b=1:16;
for w=1:2000, out=sum(vv); out=mean(vv); y=fft(x16); out=s.a; out=s.b; end
labels={'sum2000','mean2000','fft16','structscalar','structvector'};
sizes=[1000 1000 2000 2000 2000];
for form=1:5
  ts=zeros(1,15);
  for r=1:15
    tic;
    switch form
      case 1, for k=1:1000, out=sum(vv); end
      case 2, for k=1:1000, out=mean(vv); end
      case 3, for k=1:2000, y=fft(x16); end
      case 4, for k=1:2000, out=s.a; end
      case 5, for k=1:2000, out=s.b; end
    endswitch
    ts(r)=toc;
  end
  printf('%s %.17g\\n', labels{form}, median(ts)/sizes(form)*1e6);
end
printf('check %.17g %.17g %.17g %.17g %.17g\\n', ...
  sum(vv), mean(vv), real(fft(x16)(1)), s.a, s.b(1));
"""


def julia_cycle():
    if not JULIA:
        return None
    proc = subprocess.run(
        [JULIA, "--startup-file=no", "-e", JULIA_SRC],
        capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError("julia failed: " + proc.stderr[-500:])
    out = {}
    for line in proc.stdout.strip().splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0] in NAMES:
            out[parts[0]] = {"us": float(parts[1]),
                              "check": float(parts[2])}
    return out


def octave_cycle():
    if not OCTAVE:
        return None
    proc = subprocess.run(
        [OCTAVE, "--no-gui", "--quiet", "--eval", OCTAVE_SRC],
        capture_output=True, text=True, timeout=600)
    if proc.returncode != 0:
        raise RuntimeError("octave failed: " + proc.stderr[-500:])
    vals, checks = {}, None
    for line in proc.stdout.strip().splitlines():
        parts = line.split()
        if parts[0] in NAMES:
            vals[parts[0]] = float(parts[1])
        elif parts[0] == "check":
            checks = [float(v) for v in parts[1:]]
    return {name: {"us": vals[name], "check": checks[i]}
            for i, name in enumerate(NAMES)}


def rival_version(path):
    if not path:
        return "absent"
    proc = subprocess.run([path, "--version"], capture_output=True,
                          text=True, timeout=120)
    lines = (proc.stdout or proc.stderr).strip().splitlines()
    return lines[0] if lines else "unknown"


def seat_counters():
    """Hit counters and states of every speed seat from 1359 up."""
    seats = {}
    for attr in sorted(dir(mr)):
        if not attr.startswith("_speed"):
            continue
        try:
            num = int(attr[6:].split("_")[0])
        except ValueError:
            continue
        if num < 1359:
            continue
        if attr.endswith("_hits"):
            value = getattr(mr, attr)
            seats[attr] = value[0] if isinstance(value, list) else value
        elif attr.endswith("_state"):
            value = getattr(mr, attr)
            if isinstance(value, dict):
                seats[attr] = {k: str(value.get(k))
                               for k in ("status", "error", "calib")}
    return seats


def main():
    mr.run_source("x=1;")  # Gholam: لود ext و ساخت هم‌زمان کرنل‌ها
    payload = {
        "step": 1456,
        "head": subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"], cwd=ROOT,
            capture_output=True, text=True).stdout.strip(),
        "mr_sha256_start": mr_sha(),
        "python": sys.version.split()[0],
        "numpy": np.__version__,
        "julia": JULIA or "absent",
        "julia_version": rival_version(JULIA),
        "octave": OCTAVE or "absent",
        "octave_version": rival_version(OCTAVE),
        "matlab": MATLAB or "absent",
        "scilab": SCILAB or "absent",
        "nproc": os.cpu_count(),
        "loadavg_start": loadavg(),
        "cycles": [],
    }
    blocks = ["taraz_numpy", "julia", "octave"]
    for cycle in range(3):
        order = blocks[cycle:] + blocks[:cycle]
        entry = {"order": order, "loadavg_before": loadavg()}
        for block in order:
            if block == "taraz_numpy":
                entry["taraz_numpy"] = taraz_numpy_cycle(
                    cycle, warm=(cycle == 0))
            elif block == "julia":
                entry["julia"] = julia_cycle()
            else:
                entry["octave"] = octave_cycle()
        entry["loadavg_after"] = loadavg()
        payload["cycles"].append(entry)

    summary = {}
    for name in NAMES:
        tn = [c["taraz_numpy"][name] for c in payload["cycles"]]
        row = {
            "taraz_us": statistics.median([t["taraz_us"] for t in tn]),
            "taraz_cycles": [t["taraz_us"] for t in tn],
            "taraz_min_us": min(t["taraz_min_us"] for t in tn),
            "numpy_us": statistics.median([t["numpy_us"] for t in tn]),
            "numpy_cycles": [t["numpy_us"] for t in tn],
            "numpy_min_us": min(t["numpy_min_us"] for t in tn),
            "taraz_check": tn[0]["taraz_check"],
            "taraz_check_sum": tn[0]["taraz_check_sum"],
            "numpy_check": tn[0]["numpy_check"],
        }
        row["ratio_vs_numpy"] = row["taraz_us"] / row["numpy_us"]
        for rival in ("julia", "octave"):
            arms = [c[rival][name] for c in payload["cycles"]
                    if c.get(rival) and name in c[rival]]
            if arms:
                row[rival + "_us"] = statistics.median(
                    [a["us"] for a in arms])
                row[rival + "_cycles"] = [a["us"] for a in arms]
                row[rival + "_check"] = arms[0]["check"]
                row["ratio_vs_" + rival] = row["taraz_us"] / row[rival + "_us"]
        summary[name] = row
    payload["summary"] = summary
    payload["seats"] = seat_counters()
    payload["mr_sha256_end"] = mr_sha()
    payload["loadavg_end"] = loadavg()
    print(json.dumps(payload, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
