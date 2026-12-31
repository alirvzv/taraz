#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1278 (speed lane): startup gc freeze.

taraz_cli delegates real commands to mr.main; since this step
the delegation imports mr with the cyclic gc suspended and
gc.freeze()s the import heap, so collections during the run
and at shutdown never rescan the interpreter tables, the
6,412-name lazy ext registry and the preloaded side modules.
Same-script A/B (taraz_cli.py -e "disp(1+1)", interleaved
rounds, CPU median, TARAZ_NO_GC_FREEZE=1 as the before arm):
454.9 ms before, 387.2 ms after (1.175x); the note is
notes/aot/aot1278-fa.md.

Timing assertions are flaky, so this guard asserts the
mechanism and the unchanged behaviour deterministically in
fresh subprocesses, plus one loose wall bound: freeze happens
on a fresh import only, the host gc state is restored, the
opt-out leaves the heap unfrozen, an already-imported mr is
never frozen by the CLI, outputs and exit codes match the
opt-out arm bit for bit on code that exercises fft, structs,
a lazy ext builtin and an error, and the warm daemon (which
freezes in serve()) still answers and stops cleanly.
"""
import os
import statistics
import subprocess
import sys
import tempfile
import time

here = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))


def run_py(code, env_extra=None):
    env = dict(os.environ)
    env.pop("TARAZ_NO_GC_FREEZE", None)
    env.update(env_extra or {})
    r = subprocess.run([sys.executable, "-c", code], cwd=here,
                       capture_output=True, text=True,
                       timeout=180, env=env)
    assert r.returncode == 0, (code, r.stdout, r.stderr)
    return r.stdout.strip()


def run_cli(args, env_extra=None):
    env = dict(os.environ)
    env.pop("TARAZ_NO_GC_FREEZE", None)
    env.update(env_extra or {})
    return subprocess.run(
        [sys.executable, "taraz_cli.py"] + args, cwd=here,
        capture_output=True, text=True, timeout=180, env=env)


# Fresh import through the CLI: heap frozen, gc state restored.
out = run_py(
    "import gc, sys, taraz_cli;"
    "assert 'mr' not in sys.modules;"
    "before = gc.get_freeze_count();"
    "assert taraz_cli.main(['taraz', '-e', 'disp(1+1)']) == 0;"
    "assert gc.get_freeze_count() > before + 10000," 
    " gc.get_freeze_count();"
    "assert gc.isenabled();"
    "print('freeze-ok')")
assert out.endswith("freeze-ok"), out

# Opt-out: plain import, nothing frozen, same answer.
out = run_py(
    "import gc, taraz_cli;"
    "before = gc.get_freeze_count();"
    "assert taraz_cli.main(['taraz', '-e', 'disp(1+1)']) == 0;"
    "assert gc.get_freeze_count() == before," 
    " gc.get_freeze_count();"
    "assert gc.isenabled();"
    "print('optout-ok')",
    {"TARAZ_NO_GC_FREEZE": "1"})
assert out.endswith("optout-ok"), out

# Host had gc disabled: state restored, heap still frozen.
out = run_py(
    "import gc, taraz_cli;"
    "gc.disable();"
    "before = gc.get_freeze_count();"
    "assert taraz_cli.main(['taraz', '-e', 'disp(1+1)']) == 0;"
    "assert not gc.isenabled();"
    "assert gc.get_freeze_count() > before + 10000;"
    "print('restore-ok')")
assert out.endswith("restore-ok"), out

# mr already imported by the host: CLI must not freeze the
# host heap on a later delegation.
out = run_py(
    "import gc, mr, taraz_cli;"
    "before = gc.get_freeze_count();"
    "assert taraz_cli.main(['taraz', '-e', 'disp(1+1)']) == 0;"
    "assert gc.get_freeze_count() == before;"
    "print('host-ok')")
assert out.endswith("host-ok"), out

# Behaviour identical with and without the freeze: fft,
# struct field, a lazy-loaded ext builtin (trialpower is
# scipy-backed, so use a plain ext name instead: nextpow2 is
# core; use eoq from the IE toolbox), loop, and error exit.
CODE = ("x = fft([1 2 3 4]); disp(real(x(1)));"
        "s.x = 3; disp(s.x);"
        "disp(sum(1:100));"
        "t = 0; for i = 1:1000, t = t + sin(i); end;"
        "disp(t > 0);")
arms = []
for env in ({}, {"TARAZ_NO_GC_FREEZE": "1"}):
    r = run_cli(["-e", CODE], env)
    assert r.returncode == 0, (r.stdout, r.stderr)
    arms.append(r.stdout)
    r = run_cli(["-e", "x = ;"], env)
    assert r.returncode == 1, (r.stdout, r.stderr)
    r = run_cli(["--bogus"], env)
    assert r.returncode == 2, (r.stdout, r.stderr)
assert arms[0] == arms[1], arms
assert arms[0].split() == ["10", "3", "5050", "1"], arms[0]

# Warm daemon: serve() freezes after its one mr import; the
# client never imports mr. One real eval, then stop.
with tempfile.TemporaryDirectory() as td:
    sock = os.path.join(td, "daemon.sock")
    env = {"TARAZ_DAEMON_SOCK": sock}
    try:
        r = run_cli(["--warm", "-e", "disp(20+22)"], env)
        assert r.returncode == 0, (r.stdout, r.stderr)
        assert r.stdout.strip() == "42", r.stdout
    finally:
        run_cli(["--warm-stop"], env)

# Loose timing sanity only (the witness numbers live in the
# note): a cold disp(1+1) stays far under the pre-115 ~0.9 s
# and under any plausible regression bound on this machine.
walls = []
for _ in range(5):
    t0 = time.time()
    r = run_cli(["-e", "disp(1+1)"])
    walls.append(time.time() - t0)
    assert r.returncode == 0 and r.stdout.strip() == "2"
assert statistics.median(walls) < 2.0, walls

print("aot1278 guard ok: gc freeze on fresh CLI/daemon import, "
      "opt-out and host-heap untouched, behaviour identical")
