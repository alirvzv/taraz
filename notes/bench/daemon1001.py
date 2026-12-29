#!/usr/bin/env python3
"""Step-1001 bench: cold CLI vs warm daemon, identical script.

Same script, same input, same machine, same session (the speed-claim
rule): disp(eoq(10000,50,2)) via `taraz_cli.py -e` (cold, median of
5) vs `taraz_cli.py --warm -e` (thin client process per call, median
of 20, daemon auto-started once and stopped at the end). Outputs must
be identical. Isolated socket; never touches a user's daemon.
"""
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SRC = "disp(eoq(10000,50,2))"


def timed(cmd, env):
    t0 = time.perf_counter()
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO,
                       env=env, timeout=300)
    return time.perf_counter() - t0, r


def main():
    tmp = tempfile.mkdtemp(prefix="taraz-bench1001-")
    env = dict(os.environ,
               TARAZ_DAEMON_SOCK=os.path.join(tmp, "daemon.sock"))
    print(f"loadavg_start={tuple(round(x, 2) for x in os.getloadavg())}")

    cold_ts, cold_out = [], None
    for _ in range(5):
        dt, r = timed([sys.executable, "taraz_cli.py", "-e", SRC], env)
        assert r.returncode == 0, r.stderr[-500:]
        cold_ts.append(dt)
        cold_out = r.stdout.strip()
    cold_med = statistics.median(cold_ts)
    print(f"COLD  median={cold_med:.3f}s reps={[round(t, 3) for t in cold_ts]} out={cold_out!r}")

    # First warm call pays daemon spawn; reported separately, not
    # hidden inside the warm median.
    dt, r = timed([sys.executable, "taraz_cli.py", "--warm", "-e", SRC], env)
    assert r.returncode == 0, r.stderr[-500:]
    print(f"SPAWN first-warm={dt:.3f}s out={r.stdout.strip()!r}")
    assert r.stdout.strip() == cold_out

    warm_ts = []
    for _ in range(20):
        dt, r = timed([sys.executable, "taraz_cli.py", "--warm", "-e", SRC], env)
        assert r.returncode == 0, r.stderr[-500:]
        assert r.stdout.strip() == cold_out
        warm_ts.append(dt)
    warm_med = statistics.median(warm_ts)
    print(f"WARM  median={warm_med * 1000:.1f}ms reps_ms={[round(t * 1000) for t in warm_ts]}")

    subprocess.run([sys.executable, "taraz_cli.py", "--warm-stop"],
                   cwd=REPO, env=env, capture_output=True, text=True)
    print(f"RATIO cold/warm={cold_med / warm_med:.1f}x")
    print(f"loadavg_end={tuple(round(x, 2) for x in os.getloadavg())}")


if __name__ == "__main__":
    main()
