#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1106 (speed lane): deferred hook-only side
modules at startup.

Profile (2026-12-30, notes/aot/speed1106-fa.md): `import mr`
cost ~449 ms CPU, of which side-effect ext preload was
~167 ms and the hook-only compat modules ~110 ms. Those
modules now defer behind hook trampolines and load on the
first struct operation that consults a hook slot, or when one
of their own builtins is called. This guard pins behaviour,
not timing: the same programs run with deferral on and with
TARAZ_EXT_DEFER_SIDE=0 (full preload, the old behaviour) in
fresh subprocesses and must produce byte-identical stdout and
exit codes, including the hook paths themselves (struct field
assignment, dynamic-system and symbolic struct algebra, GUI
handle creation, struct indexing, help text, fft).
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import mr  # noqa: E402

passed = failed = 0


def check(label, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
    else:
        failed += 1
        print(f"FAIL {label} {detail}")


# --- classification unit checks
check("hook-only defers",
      mr._deferrable_side(["_SYS_BINOP_HOOK"], False, set()))
check("two hooks defer",
      mr._deferrable_side(
          ["_SYS_BINOP_HOOK", "_STRUCT_CALL_HOOK"], False, set()))
check("other global preloads",
      not mr._deferrable_side(["_mldivide"], False, set()))
check("hook plus other global preloads",
      not mr._deferrable_side(
          ["_SYS_BINOP_HOOK", "_COMPAT529_TRACE"], False, set()))
check("interp patch preloads",
      not mr._deferrable_side(["_SYS_BINOP_HOOK"], True, set()))
check("direct write preloads",
      not mr._deferrable_side(
          ["_SYS_BINOP_HOOK"], False, {"fft"}))
check("no effect is not a side module",
      not mr._deferrable_side([], False, set()))


def run_cli(code, defer):
    env = dict(os.environ)
    if defer:
        env.pop("TARAZ_EXT_DEFER_SIDE", None)
    else:
        env["TARAZ_EXT_DEFER_SIDE"] = "0"
    r = subprocess.run(
        [sys.executable, os.path.join(ROOT, "taraz_cli.py"),
         "-e", code],
        capture_output=True, cwd=ROOT, env=env, timeout=300)
    return r.returncode, r.stdout, r.stderr


PROGRAMS = [
    "disp(1+1)",
    "x=sum(1:100); disp(x)",
    # struct field assignment consults the assign hook
    "s=struct('x',1); s.x=5; disp(s.x)",
    # struct indexing consults the struct-call hook
    "s=struct('x',1); disp(s(1).x)",
    # dynamic-system struct algebra (binop hook, compat333)
    "a=tf([1],[1 1]); b=a+a; disp(class(b))",
    # symbolic struct algebra (binop hook, compat685)
    "x=sym('x'); y=x+1; disp(class(y))",
    # GUI handle creation (compat769 builtins load it)
    "f=figure; disp(class(f))",
    # help text comes from the index in both modes
    "disp(help('fft'))",
    "disp(fft([1 2 3 4]))",
    # plain struct binop still errors identically
    "s=struct('x',1); t=s+s; disp(t)",
    # transpose of a plain struct (fixed-transpose hook slot)
    "s=struct('x',1); disp(s')",
]

for code in PROGRAMS:
    on = run_cli(code, defer=True)
    off = run_cli(code, defer=False)
    check(f"identical output: {code}", on == off,
          f"on={on!r} off={off!r}")


def run_probe(defer):
    """Deferred count before/after a struct assignment, in a
    fresh interpreter."""
    env = dict(os.environ)
    if defer:
        env.pop("TARAZ_EXT_DEFER_SIDE", None)
    else:
        env["TARAZ_EXT_DEFER_SIDE"] = "0"
    src = (
        "import mr\n"
        "print(len(mr._EXT_LAZY['deferred']))\n"
        "mr.run_source(\"s=struct('x',1); s.x=5;\")\n"
        "print(len(mr._EXT_LAZY['deferred']))\n"
        "print(len(mr.BUILTINS))\n")
    r = subprocess.run([sys.executable, "-c", src],
                       capture_output=True, text=True,
                       cwd=ROOT, env=env, timeout=300)
    assert r.returncode == 0, r.stderr
    return [int(x) for x in r.stdout.split()]


on = run_probe(defer=True)
off = run_probe(defer=False)
check("deferral off preloads everything", off[0] == 0, str(off))
check("struct assignment loads the deferred modules",
      on[1] == 0, str(on))
check("builtin count identical", on[2] == off[2], f"{on} {off}")
# With a v2 index the deferred set is non-empty at startup;
# a v1 cache defers nothing until the next record (by design,
# so an upgrade never forces a one-time eager load).
try:
    with open(os.path.join(ROOT, "ext", "_lazy_index.json"),
              encoding="utf-8") as fh:
        index_v = json.load(fh).get("v")
except (OSError, ValueError):
    index_v = None
if index_v == 2:
    check("hook-only modules deferred at startup", on[0] > 0,
          str(on))

print(f"speed1106: {passed} passed, {failed} failed")
sys.exit(1 if failed else 0)
