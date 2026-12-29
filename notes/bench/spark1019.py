#!/usr/bin/env python3
"""Spark 1019 simulations. Rules pre-registered BEFORE measurement:

A ccache x pure-script result memoization (cold/repeat gap):
  alive iff cache-hit CLI median < 15% of cold CLI median AND saving >= 0.30s.
B __pycache__ x cached parse trees (cold gap, large scripts):
  alive iff parse of ~1200-line script >= 100ms AND pickle.loads >= 5x faster
  than tokenize+parse. (Share of 0.62s cold start reported either way.)
C browser preload x speculative import overlap in a thread (cold gap):
  alive iff overlapped wall median < 85% of serial wall median.
D grammar-constrained LLM translation x failing corpus (20/48 gap):
  premise test on the 28 real failures: if top-3 error classes cover >= 50%
  of failures, generic LLM translation is the WRONG tool (dead) and a
  deterministic targeted shim is alive; if diffuse (<50%), LLM premise alive.
E SIMD/BLAS batching x small-FFT dispatch (1.65x NumPy gap):
  alive iff batched fft(X) per-op >= 3x faster than looped fft(x) in Taraz.
F V8 inline cache x interpreter name resolution (loop gap):
  alive iff cached-slot prototype >= 1.3x dict-chain prototype AND real
  Taraz builtin-call loop >= 1.5x scalar loop (headroom exists).

Machine loaded by parallel lanes: A/B arms interleaved, medians, ratios
decide; absolute numbers labelled as under-load.
"""
import contextlib, io, json, math, os, pickle, re, statistics, subprocess
import sys, time
from collections import Counter

REPO = os.path.expanduser("~/workspace/matlab-revival")
sys.path.insert(0, REPO)
print("load_start", os.getloadavg())

def med(xs): return statistics.median(xs)

def run_quiet(mr, src):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mr.run_source(src)
    return buf.getvalue()

# ---------- A: ccache memoization ----------
srcA = "disp(eoq(10000,50,2))"
cache_path = "/tmp/spark1019_cache.txt"
with open(cache_path, "w") as f: f.write("707.107\n")
hit_code = (
    "import hashlib,sys;"
    "h=hashlib.sha256(sys.argv[1].encode()).hexdigest();"
    "sys.stdout.write(open('/tmp/spark1019_cache.txt').read())"
)
cold_t, hit_t, cold_out, hit_out = [], [], None, None
for _ in range(5):
    t = time.perf_counter()
    r = subprocess.run([sys.executable, "mr.py", "-e", srcA], cwd=REPO,
                       capture_output=True, text=True, timeout=120)
    cold_t.append(time.perf_counter() - t); cold_out = r.stdout.strip()
    t = time.perf_counter()
    r = subprocess.run([sys.executable, "-c", hit_code, srcA],
                       capture_output=True, text=True, timeout=60)
    hit_t.append(time.perf_counter() - t); hit_out = r.stdout.strip()
print(f"A cold_med={med(cold_t):.3f}s hit_med={med(hit_t):.3f}s "
      f"ratio={med(hit_t)/med(cold_t):.3f} saving={med(cold_t)-med(hit_t):.3f}s "
      f"out_equal={cold_out == hit_out} cold_out={cold_out!r}")

# ---------- C: speculative import overlap (before importing mr here) ----------
cpu_work = (
    "s=0.0\n"
    "for i in range(300000):\n"
    "    s += (i % 97) * 0.5 - (i % 13)\n"
)
serial_code = "import mr\n" + cpu_work + "print(s)\n"
overlap_code = (
    "import threading\n"
    "th = threading.Thread(target=lambda: __import__('mr'))\n"
    "th.start()\n" + cpu_work + "th.join()\nprint(s)\n"
)
ser_t, ovl_t = [], []
for _ in range(5):
    for code, acc in ((serial_code, ser_t), (overlap_code, ovl_t)):
        t = time.perf_counter()
        subprocess.run([sys.executable, "-c", code], cwd=REPO,
                       capture_output=True, text=True, timeout=180)
        acc.append(time.perf_counter() - t)
print(f"C serial_med={med(ser_t):.3f}s overlap_med={med(ovl_t):.3f}s "
      f"ratio={med(ovl_t)/med(ser_t):.3f}")

import mr  # noqa: E402
import numpy as np  # noqa: E402

# ---------- B: cached parse trees ----------
lines = [f"a{k} = sin({k}) + cos({k}/3) * 2 - sqrt({k}+1) + log({k}+2);"
         for k in range(1, 1201)]
big_src = "\n".join(lines)
parse_t, load_t = [], []
blob = None
for _ in range(7):
    t = time.perf_counter()
    ast = mr.Parser(mr.tokenize(big_src)).parse_program()
    parse_t.append(time.perf_counter() - t)
    if blob is None: blob = pickle.dumps(ast)
    t = time.perf_counter()
    ast2 = pickle.loads(blob)
    load_t.append(time.perf_counter() - t)
assert ast == ast2
short_src = "x=0; for i=1:100, x=x+sin(i); end; disp(x)"
t = time.perf_counter()
for _ in range(50): mr.Parser(mr.tokenize(short_src)).parse_program()
short_parse_ms = (time.perf_counter() - t) / 50 * 1000
print(f"B lines=1200 parse_med={med(parse_t)*1000:.1f}ms "
      f"pickle_loads_med={med(load_t)*1000:.2f}ms blob={len(blob)}B "
      f"speedup={med(parse_t)/med(load_t):.1f}x short_parse={short_parse_ms:.3f}ms")

# ---------- D: corpus failure concentration ----------
res = json.load(open(os.path.expanduser(
    "~/workspace/.tmp/taraz-corpus48/results-after.json")))
fails = [r for r in res if r["code"] != 0]
def norm(msg):
    m = re.sub(r"خط \d+:", "", msg or "").strip()
    m = re.sub(r"'[^']*'", "'X'", m)
    m = re.sub(r"\d+", "N", m)
    return m[:90]
classes = Counter(norm(r["last"]) for r in fails)
top3 = sum(c for _, c in classes.most_common(3))
print(f"D total={len(res)} pass={len(res)-len(fails)} fail={len(fails)} "
      f"distinct_classes={len(classes)} top3={top3} "
      f"top3_share={top3/len(fails):.3f}")
for msg, c in classes.most_common(8):
    print(f"D   x{c}  {msg}")

# ---------- E: FFT batching ----------
loop_src = ("x = sin(1:1024); s = 0; "
            "for k = 1:200, y = fft(x); s = s + abs(y(1)); end; disp(s)")
batch_src = ("x = sin(1:1024); X = x' * ones(1,200); Y = fft(X); "
             "disp(sum(abs(Y(1,:))))")
out_loop = run_quiet(mr, loop_src).strip()
out_batch = run_quiet(mr, batch_src).strip()
loop_t, batch_t = [], []
for _ in range(5):
    t = time.perf_counter(); run_quiet(mr, loop_src)
    loop_t.append(time.perf_counter() - t)
    t = time.perf_counter(); run_quiet(mr, batch_src)
    batch_t.append(time.perf_counter() - t)
xn = np.sin(np.arange(1, 1025, dtype=float))
Xn = np.tile(xn[:, None], (1, 200))
t = time.perf_counter()
for _ in range(200): np.fft.fft(xn)
np_loop = time.perf_counter() - t
t = time.perf_counter(); np.fft.fft(Xn, axis=0); np_batch = time.perf_counter() - t
print(f"E taraz_loop200_med={med(loop_t)*1000:.1f}ms "
      f"taraz_batch_med={med(batch_t)*1000:.1f}ms "
      f"batch_speedup={med(loop_t)/med(batch_t):.2f}x "
      f"out_loop={out_loop} out_batch={out_batch}")
print(f"E numpy_loop200={np_loop*1000:.1f}ms numpy_batch={np_batch*1000:.1f}ms "
      f"taraz_batch_vs_numpy_batch={med(batch_t)/np_batch:.2f}x")

# ---------- F: inline cache ----------
N = 200_000
builtins = {"sin": math.sin, "cos": math.cos, "abs": abs}
def proto_chain():
    env = {}
    acc = 0.0
    for i in range(N):
        fn = env.get("sin")
        if fn is None: fn = builtins["sin"]
        acc += fn(i * 0.001)
    return acc
slot = [None]
def proto_cached():
    acc = 0.0
    for i in range(N):
        fn = slot[0]
        if fn is None:
            fn = builtins["sin"]; slot[0] = fn
        acc += fn(i * 0.001)
    return acc
assert abs(proto_chain() - proto_cached()) < 1e-6
chain_t, cached_t = [], []
for _ in range(5):
    t = time.perf_counter(); proto_chain(); chain_t.append(time.perf_counter() - t)
    t = time.perf_counter(); proto_cached(); cached_t.append(time.perf_counter() - t)
scalar_src = "s=0; for i=1:100000, s=s+i*i-i/3; end; disp(s)"
call_src = "s=0; for i=1:100000, s=s+sin(i); end; disp(s)"
scalar_t, call_t = [], []
for _ in range(5):
    t = time.perf_counter(); run_quiet(mr, scalar_src)
    scalar_t.append(time.perf_counter() - t)
    t = time.perf_counter(); run_quiet(mr, call_src)
    call_t.append(time.perf_counter() - t)
print(f"F proto_chain_med={med(chain_t)*1000:.1f}ms "
      f"proto_cached_med={med(cached_t)*1000:.1f}ms "
      f"speedup={med(chain_t)/med(cached_t):.2f}x")
print(f"F taraz_scalar100k_med={med(scalar_t)*1000:.1f}ms "
      f"taraz_sin100k_med={med(call_t)*1000:.1f}ms "
      f"call_ratio={med(call_t)/med(scalar_t):.2f}x")
print("load_end", os.getloadavg())
