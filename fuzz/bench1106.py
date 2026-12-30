#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1106 bench: real-run startup, deferred hook-only side
modules vs full side preload.

Same command, same input, same conditions, interleaved arms:
the only difference is TARAZ_EXT_DEFER_SIDE=0 (pre: every
side-effect ext module preloads, the step-1103 behaviour) vs
unset (post: hook-only side modules defer behind trampolines).
Child CPU time (wait4 rusage) is the reading, because parallel
lanes make wall time noisy; wall is printed too. Stdout must
be byte-identical between arms on every round.

Controls: --version (never imports mr; must not move) and a
struct field assignment (consults a hook slot, so the deferred
modules load during the run; the post arm pays the load then
and must land near the pre arm, not below it by the startup
saving).

Warm-up runs first: mr.pyc and the v2 lazy index must exist,
or the first arm would pay a one-time compile/record that the
other arm does not. The index fingerprint is checked before
and after; a mismatch (a parallel lane added an ext module
mid-bench) invalidates the run and is reported, not hidden.
"""
import json
import os
import statistics
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def run_once(cmd, env_extra):
    env = dict(os.environ)
    env.pop("TARAZ_EXT_DEFER_SIDE", None)
    env.update(env_extra)
    rfd, wfd = os.pipe()
    t0 = time.perf_counter()
    pid = os.fork()
    if pid == 0:
        os.chdir(ROOT)
        os.dup2(wfd, 1)
        os.close(rfd)
        os.close(wfd)
        os.execve(cmd[0], cmd, env)
    os.close(wfd)
    out = b""
    while True:
        chunk = os.read(rfd, 65536)
        if not chunk:
            break
        out += chunk
    os.close(rfd)
    _, status, ru = os.wait4(pid, 0)
    wall = time.perf_counter() - t0
    return (ru.ru_utime + ru.ru_stime, wall,
            os.waitstatus_to_exitcode(status), out)


def fingerprint_ok():
    try:
        with open(os.path.join(ROOT, "ext", "_lazy_index.json"),
                  encoding="utf-8") as fh:
            idx = json.load(fh)
    except (OSError, ValueError):
        return False, None
    import glob
    paths = sorted(
        glob.glob(os.path.join(ROOT, "ext", "*", "ext_*.py")),
        key=lambda p: (os.path.basename(p).startswith("ext_compat"),
                       os.path.basename(p)))
    fp = [[os.path.basename(p), os.stat(p).st_size,
           os.stat(p).st_mtime_ns] for p in paths]
    return fp == idx.get("fp"), idx.get("v")


def bench(label, cmd, rounds=9):
    arms = {"pre": {"TARAZ_EXT_DEFER_SIDE": "0"}, "post": {}}
    # warm-up, one per arm, untimed
    for env in arms.values():
        run_once(cmd, env)
    data = {k: [] for k in arms}
    walls = {k: [] for k in arms}
    outs = {}
    for rnd in range(rounds):
        order = ["pre", "post"] if rnd % 2 == 0 else ["post", "pre"]
        for arm in order:
            cpu, wall, rc, out = run_once(cmd, arms[arm])
            assert rc == 0, (label, arm, rc, out)
            data[arm].append(cpu)
            walls[arm].append(wall)
            outs.setdefault(arm, out)
            assert outs[arm] == out, (label, arm, "stdout moved")
    assert outs["pre"] == outs["post"], (
        label, "stdout differs between arms",
        outs["pre"], outs["post"])
    pre = statistics.median(data["pre"])
    post = statistics.median(data["post"])
    print(f"{label}")
    for arm in ("pre", "post"):
        xs = sorted(data[arm])
        print(f"  {arm:4s} cpu med={statistics.median(xs)*1000:7.1f}ms "
              f"min={xs[0]*1000:7.1f} max={xs[-1]*1000:7.1f} "
              f"wall med={statistics.median(walls[arm])*1000:7.1f}ms "
              f"rounds={[round(x*1000) for x in data[arm]]}")
    print(f"  ratio pre/post={pre/post:.3f}x  "
          f"saving={(pre-post)*1000:.1f}ms  stdout={outs['pre']!r}")
    return pre, post


def main():
    ok, ver = fingerprint_ok()
    print(f"index fingerprint ok={ok} v={ver}")
    py = sys.executable
    cli = os.path.join(ROOT, "taraz_cli.py")
    bench("primary: taraz_cli -e disp(1+1)",
          [py, cli, "-e", "disp(1+1)"], rounds=9)
    with tempfile.NamedTemporaryFile(
            "w", suffix=".m", dir=ROOT, delete=False) as fh:
        fh.write("x = sum(1:100);\ndisp(x)\n")
        script = fh.name
    try:
        bench("script file: sum(1:100) disp",
              [py, cli, script], rounds=7)
    finally:
        os.unlink(script)
    bench("control: taraz_cli --version",
          [py, cli, "--version"], rounds=7)
    bench("trigger control: struct field assignment",
          [py, cli, "-e", "s=struct('x',1); s.x=5; disp(s.x)"],
          rounds=7)
    ok2, ver2 = fingerprint_ok()
    print(f"index fingerprint after ok={ok2} v={ver2}")
    if not (ok and ok2):
        print("WARNING: index was stale during the bench; "
              "numbers may include a one-time record run")


if __name__ == "__main__":
    main()
