#!/usr/bin/env python3
"""Spark 1000: HTTP keep-alive / DB connection pooling x CLI startup.

Collision: web servers and databases stopped paying connection setup
per request decades ago (keep-alive, connection pools, pre-fork
workers, Gradle/Bazel daemons). Taraz pays full interpreter startup
(import mr: numpy + 1,247 ext modules registering ~7,170 builtins)
on EVERY short CLI call, which is exactly how agents call it.
Collision product: a warm daemon holding one imported mr, serving
short eval requests over a Unix socket, fresh Interpreter per
request (mr.run_source already constructs one).

This is a throwaway simulation/prototype. It does NOT touch mr.py.
Stdlib only at module level; mr is imported only inside --serve, so
the thin client below proves a client that never imports mr.

Pre-registered verdict rule (written before measuring):
  SURVIVE iff all hold:
    - warm end-to-end (thin client process per request) median
      < cold median / 10, and < Octave cold median;
    - outputs identical cold vs warm on every workload;
    - state isolation: x set in request 1 is absent in request 2;
    - error recovery: a failing request does not kill the daemon;
    - daemon RSS < 1 GiB.
  Otherwise KILL, with the failing number recorded.

Workloads are deterministic (no RNG): trivial, an IE call (eoq),
and a 100k interpreter loop (compute-bound bound on the gain).
"""
import json
import os
import shutil
import socket
import statistics
import subprocess
import sys
import threading
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]

WORKLOADS = {
    "trivial": "disp(1+1)",
    "ie_eoq": "disp(eoq(10000,50,2))",
    "loop100k": "s=0; for i=1:100000, s=s+i; end; disp(s)",
}
COLD_REPS = {"trivial": 5, "ie_eoq": 5, "loop100k": 3}
WARM_REPS = 30
THIN_REPS = 15


# ---------------------------------------------------------------- serve
def serve(sock_path):
    sys.path.insert(0, str(REPO))
    import mr  # the one expensive import, paid once

    if os.path.exists(sock_path):
        os.unlink(sock_path)
    srv = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    srv.bind(sock_path)
    srv.listen(8)
    eval_lock = threading.Lock()  # serialize evals: mr thread-safety
    # is unproven, so the daemon design point is one eval at a time.

    def handle(conn):
        f = conn.makefile("rwb")
        try:
            for line in f:
                req = json.loads(line)
                with eval_lock:
                    try:
                        interp = mr.run_source(req["src"])  # fresh interp
                        resp = {"ok": True,
                                "out": [str(x) for x in interp.output],
                                "err": ""}
                    except Exception as e:  # survive user errors
                        out = getattr(e, "output", []) or []
                        resp = {"ok": False,
                                "out": [str(x) for x in out],
                                "err": f"{type(e).__name__}: {e}"}
                f.write((json.dumps(resp) + "\n").encode())
                f.flush()
        finally:
            f.close()
            conn.close()

    while True:
        conn, _ = srv.accept()
        threading.Thread(target=handle, args=(conn,),
                         daemon=True).start()


# ---------------------------------------------------------------- client
def client(sock_path, src):
    """Thin client: stdlib only, never imports mr."""
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
        s.connect(sock_path)
        f = s.makefile("rwb")
        f.write((json.dumps({"src": src}) + "\n").encode())
        f.flush()
        resp = json.loads(f.readline())
        f.close()
    for line in resp["out"]:
        print(line)
    if not resp["ok"]:
        print(resp["err"], file=sys.stderr)
        return 1
    return 0


# ---------------------------------------------------------------- bench
def timed(cmd, cwd=None, timeout=300):
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=cwd,
                       timeout=timeout)
    return time.perf_counter() - t0, r


def median_s(ts):
    return statistics.median(ts)


def pct(ts, q):
    ts = sorted(ts)
    return ts[min(len(ts) - 1, int(q * len(ts)))]


def main():
    results = {"repo": str(REPO), "python": sys.version.split()[0],
               "loadavg_start": os.getloadavg()}
    print(f"ENV   python={results['python']} "
          f"loadavg={tuple(round(x,2) for x in os.getloadavg())}")

    # ---- cold: fresh process per call (today's CLI shape)
    cold = {}
    for name, src in WORKLOADS.items():
        ts, outs = [], []
        for _ in range(COLD_REPS[name]):
            dt, r = timed([sys.executable, str(REPO / "mr.py"), "-e", src],
                          cwd=REPO)
            assert r.returncode == 0, (name, r.stderr[-500:])
            ts.append(dt)
            outs.append(r.stdout.strip())
        cold[name] = {"median_s": median_s(ts), "reps_s": ts,
                      "out": outs[0]}
        print(f"COLD  {name:9s} median={median_s(ts):.3f}s "
              f"reps={[round(t, 3) for t in ts]} out={outs[0]!r}")

    # ---- Octave cold, trivial workload (the 25x gap's other side)
    octave = shutil.which("octave")
    if octave:
        ts, out = [], ""
        for _ in range(5):
            dt, r = timed([octave, "--no-gui", "--quiet", "--eval",
                           "disp(1+1)"])
            ts.append(dt)
            out = r.stdout.strip()
        results["octave_cold_trivial"] = {"median_s": median_s(ts),
                                          "reps_s": ts, "out": out}
        print(f"COLD  octave    median={median_s(ts):.3f}s "
              f"reps={[round(t, 3) for t in ts]} out={out!r}")
    else:
        results["octave_cold_trivial"] = None
        print("COLD  octave    NOT MEASURED (not on PATH)")

    # ---- warm daemon: pay import once, serve many
    tmp = tempfile.mkdtemp(prefix="spark1000-")
    sock_path = os.path.join(tmp, "taraz.sock")
    t0 = time.perf_counter()
    server = subprocess.Popen(
        [sys.executable, str(Path(__file__).resolve()), "--serve", sock_path],
        cwd=REPO, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        while not os.path.exists(sock_path):
            if server.poll() is not None:
                raise RuntimeError("server died: " + server.stderr.read())
            if time.perf_counter() - t0 > 300:
                raise RuntimeError("server not ready in 300s")
            time.sleep(0.02)
        ready_s = time.perf_counter() - t0
        print(f"WARM  daemon ready (import paid once) in {ready_s:.3f}s "
              f"pid={server.pid}")

        rss_kib = None
        try:
            for line in open(f"/proc/{server.pid}/status"):
                if line.startswith("VmRSS:"):
                    rss_kib = int(line.split()[1])
        except OSError:
            pass
        print(f"WARM  daemon RSS={rss_kib} KiB")

        # persistent connection: per-request round trip (library shape)
        warm = {}
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as s:
            s.connect(sock_path)
            f = s.makefile("rwb")

            def ask(src):
                f.write((json.dumps({"src": src}) + "\n").encode())
                f.flush()
                return json.loads(f.readline())

            for name, src in WORKLOADS.items():
                ts, outs = [], []
                for _ in range(WARM_REPS):
                    t1 = time.perf_counter()
                    resp = ask(src)
                    ts.append(time.perf_counter() - t1)
                    assert resp["ok"], (name, resp)
                    outs.append("\n".join(resp["out"]).strip())
                warm[name] = {"median_s": median_s(ts),
                              "p95_s": pct(ts, 0.95), "out": outs[0]}
                print(f"WARM  {name:9s} median={median_s(ts)*1000:.2f}ms "
                      f"p95={pct(ts, 0.95)*1000:.2f}ms out={outs[0]!r}")

            # isolation + error recovery on the same daemon
            r1 = ask("x=42; disp(x)")
            r2 = ask("disp(x)")            # x must NOT leak across requests
            r3 = ask("disp(1/0 + undefined_fn_xyz(1))")  # error request
            r4 = ask(WORKLOADS["ie_eoq"])  # daemon still alive after error
            isolation = r1["ok"] and not r2["ok"]
            recovery = (not r3["ok"]) and r4["ok"]
            print(f"WARM  isolation x-leak: r1_ok={r1['ok']} "
                  f"r2_ok={r2['ok']} -> {'PASS' if isolation else 'FAIL'}")
            print(f"WARM  error recovery: bad_ok={r3['ok']} "
                  f"after_ok={r4['ok']} -> {'PASS' if recovery else 'FAIL'}")
            f.close()

        # thin client process per request (agent shell-call shape)
        ts, outs = [], []
        for _ in range(THIN_REPS):
            dt, r = timed([sys.executable, str(Path(__file__).resolve()),
                           "--client", sock_path, WORKLOADS["ie_eoq"]],
                          timeout=60)
            assert r.returncode == 0, r.stderr[-500:]
            ts.append(dt)
            outs.append(r.stdout.strip())
        thin = {"median_s": median_s(ts), "p95_s": pct(ts, 0.95),
                "out": outs[0]}
        print(f"WARM  thin-client ie_eoq median={median_s(ts)*1000:.2f}ms "
              f"p95={pct(ts, 0.95)*1000:.2f}ms out={outs[0]!r}")
    finally:
        server.terminate()
        try:
            server.wait(timeout=10)
        except subprocess.TimeoutExpired:
            server.kill()
        shutil.rmtree(tmp, ignore_errors=True)

    # ---- ceilings, break-even, verdict
    same_out = all(cold[n]["out"] == warm[n]["out"] for n in WORKLOADS)
    print(f"CHECK outputs cold==warm all workloads: {same_out}")
    for name in WORKLOADS:
        share = 1 - warm[name]["median_s"] / cold[name]["median_s"]
        print(f"CEIL  {name:9s} startup share of cold call = {share:.1%} "
              f"(cold {cold[name]['median_s']:.3f}s -> warm "
              f"{warm[name]['median_s']*1000:.2f}ms, "
              f"{cold[name]['median_s']/warm[name]['median_s']:.0f}x)")
    # break-even: daemon_ready + N*thin  vs  N*cold  (ie workload)
    c, w = cold["ie_eoq"]["median_s"], thin["median_s"]
    breakeven = ready_s / (c - w) if c > w else float("inf")
    print(f"CEIL  break-even N (ie_eoq, thin client) = {breakeven:.2f} calls")
    for n in (1, 5, 20, 100):
        print(f"CEIL  N={n:3d} short calls: cold={n*c:.2f}s "
              f"daemon={ready_s + n*w:.2f}s")

    oct_med = (results["octave_cold_trivial"] or {}).get("median_s")
    checks = {
        "thin_lt_cold_over_10": thin["median_s"] < c / 10,
        "thin_lt_octave_cold": (oct_med is not None
                                and thin["median_s"] < oct_med),
        "outputs_identical": same_out,
        "isolation": isolation,
        "error_recovery": recovery,
        "rss_lt_1gib": rss_kib is not None and rss_kib < 1024 * 1024,
    }
    verdict = "SURVIVE" if all(checks.values()) else "KILL"
    print(f"VERDICT {verdict} checks={checks}")

    results.update({
        "cold": cold, "warm_persistent": warm, "warm_thin_client_ie": thin,
        "daemon_ready_s": ready_s, "daemon_rss_kib": rss_kib,
        "isolation_pass": isolation, "error_recovery_pass": recovery,
        "outputs_identical": same_out, "breakeven_n_ie": breakeven,
        "checks": checks, "verdict": verdict,
        "loadavg_end": os.getloadavg(),
    })
    print("SPARK1000_JSON " + json.dumps(results))
    return 0


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--serve":
        serve(sys.argv[2])
    elif len(sys.argv) >= 4 and sys.argv[1] == "--client":
        sys.exit(client(sys.argv[2], sys.argv[3]))
    else:
        sys.exit(main())
