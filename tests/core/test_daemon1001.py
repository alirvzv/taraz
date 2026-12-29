#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Plan-2 step 1001 guard: warm daemon (spark-1000 backlog).

Cold start is the largest measured competitor gap (25-33x Octave,
2026-12-29). The daemon pays the mr import once and serves short
evals over a Unix socket; the client never imports mr. This guard
asserts the mechanism, not timings (timings live in
notes/bench/daemon1001.py): output equality with known answers,
workspace isolation between requests, error and exit survival,
per-request cwd, stale-hash replacement, idle-timeout exit, and
0600 socket permissions. Runs against an isolated socket in a temp
dir via TARAZ_DAEMON_SOCK; never touches a user's real daemon.
"""
import os
import stat
import subprocess
import sys
import tempfile
import time

here = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))
tmp = tempfile.mkdtemp(prefix="taraz-daemon1001-")
sock = os.path.join(tmp, "daemon.sock")
os.environ["TARAZ_DAEMON_SOCK"] = sock

import taraz_daemon  # noqa: E402

checks = 0


def check(cond, label):
    global checks
    checks += 1
    assert cond, label


try:
    # First warm eval auto-starts the daemon; answers are the known
    # cold answers (eoq witness from the spark-1000 bench).
    ok, out, err = taraz_daemon.eval_warm("disp(1+1)")
    check(ok and out == ["2"], (ok, out, err))
    ok, out, err = taraz_daemon.eval_warm("disp(eoq(10000,50,2))")
    check(ok and out == ["707.107"], (ok, out, err))

    hello = taraz_daemon.daemon_status()
    check(hello is not None and hello["v"] == 1, hello)
    check(hello["mr_hash"] == taraz_daemon.mr_hash(), hello)
    mode = stat.S_IMODE(os.stat(sock).st_mode)
    check(mode == 0o600, oct(mode))

    # Workspace isolation: x set in one request is absent in the next.
    ok, out, err = taraz_daemon.eval_warm("x=42; disp(x)")
    check(ok and out == ["42"], (ok, out, err))
    ok, out, err = taraz_daemon.eval_warm("disp(x)")
    check(not ok and "x" in err, (ok, out, err))

    # Error survival: the daemon answers after a failing request.
    ok, out, err = taraz_daemon.eval_warm("disp(2+2)")
    check(ok and out == ["4"], (ok, out, err))

    # exit in user code is an error reply, not a dead daemon.
    ok, out, err = taraz_daemon.eval_warm("exit")
    check(not ok, (ok, out, err))
    ok, out, err = taraz_daemon.eval_warm("disp(3+3)")
    check(ok and out == ["6"], (ok, out, err))

    # Per-request cwd: a relative file read lands in the caller's cwd.
    with open(os.path.join(tmp, "probe.txt"), "w") as fh:
        fh.write("hello-daemon")
    ok, out, err = taraz_daemon.eval_warm(
        "disp(fileread('probe.txt'))", cwd=tmp)
    check(ok and any("hello-daemon" in line for line in out),
          (ok, out, err))

    # Stale-hash replacement: a daemon reporting a wrong mr_hash is
    # shut down and replaced. Simulated by monkeypatching the
    # client's expected hash for one ensure_daemon call.
    real_hash = taraz_daemon.mr_hash
    taraz_daemon.mr_hash = lambda: "0" * 64
    try:
        _, hello2 = taraz_daemon.ensure_daemon()
    finally:
        taraz_daemon.mr_hash = real_hash
    check(hello2["pid"] != hello["pid"], (hello, hello2))
    ok, out, err = taraz_daemon.eval_warm("disp(5+5)")
    check(ok and out == ["10"], (ok, out, err))

    # Shutdown removes the socket; status then reports none.
    check(taraz_daemon.stop_daemon() is True, "stop")
    for _ in range(100):
        if not os.path.exists(sock):
            break
        time.sleep(0.05)
    check(not os.path.exists(sock), "socket removed")
    check(taraz_daemon.daemon_status() is None, "status none")
    check(taraz_daemon.stop_daemon() is False, "stop again")

    # Idle timeout: a daemon with a 1 s idle limit exits on its own.
    env = dict(os.environ, TARAZ_DAEMON_SOCK=sock)
    proc = subprocess.Popen(
        [sys.executable, "-m", "taraz_daemon", "serve",
         "--idle-timeout", "1"],
        cwd=here, env=env, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)
    try:
        deadline = time.monotonic() + 60
        while taraz_daemon.daemon_status() is None:
            assert time.monotonic() < deadline, "daemon never came up"
            time.sleep(0.1)
        rc = proc.wait(timeout=30)
        check(rc == 0, rc)
        check(not os.path.exists(sock), "idle socket removed")
    finally:
        if proc.poll() is None:
            proc.kill()
finally:
    taraz_daemon.stop_daemon()

print(f"PASS {checks}/{checks}")
