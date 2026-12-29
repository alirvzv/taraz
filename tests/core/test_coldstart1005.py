#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for Plan-2 step 1005: lazy scipy at cold start.

Measured gap (notes/COMPETITOR-REMEASURE-2026-12-29b-fa.md):
cold `python3 mr.py -e "disp(1+1)"` took 3.727-4.312 s wall
against Octave's 0.174-0.215 s. Profiling (notes/bench/
coldstart1005-fa.md) showed a few extension register()
bodies importing scipy eagerly (ext_fuzz342 scipy.stats,
ext_fuzz162 scipy.special), so every cold start paid
scipy.stats even for disp(1+1). mr.py now installs lazy
scipy stand-ins in sys.modules only while extensions load
and evicts them right after; the real scipy imports on
first use of a builtin that needs it.

This guard is timing-free (absolute seconds are brittle
under parallel-lane load; the numbers live in the note).
It pins, in fresh subprocesses: scipy absent after
`import mr` and after disp(1+1); the full registry still
present (core, phase and compat-override names); a
scipy-backed extension builtin from each eager importer
(ricepdf, ksdensity) computing the same value as before
the change and only then pulling scipy in; the
TARAZ_EAGER_SCIPY=1 opt-out restoring eager import; and
the CLI cold path printing exactly "2".
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
CHECKS = 0


def check(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        raise AssertionError(label)


def child(code, env_extra=None):
    env = dict(os.environ)
    env.pop("TARAZ_EAGER_SCIPY", None)
    if env_extra:
        env.update(env_extra)
    r = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env=env,
        capture_output=True, text=True, timeout=300)
    check(r.returncode == 0,
          f"child rc={r.returncode}: {r.stderr.strip()[-400:]}")
    return r.stdout


def main():
    out = child(
        "import sys, mr\n"
        "print('scipy_after_import', 'scipy' in sys.modules)\n"
        "print('builtins', len(mr.BUILTINS))\n"
        "print('names', all(n in mr.BUILTINS for n in\n"
        "      ('disp', 'sort', 'ricepdf', 'ksdensity',\n"
        "       'normpdf', 'linprog')))\n"
        "mr.run_source('disp(1+1)')\n"
        "print('scipy_after_disp', 'scipy' in sys.modules)\n"
        "e = mr.run_source('p = ricepdf(1, 0.5, 1);'\n"
        "                  'x = sort([3 1 2]); d = x(2);'\n"
        "                  'q = exist(\\'ricepdf\\');').env\n"
        "print('ricepdf', float(e['p'].flat[0]))\n"
        "print('sort_mid', float(e['d'].flat[0]))\n"
        "print('exist_ricepdf', float(e['q'].flat[0]))\n"
        "print('scipy_after_ricepdf', 'scipy' in sys.modules)\n"
        "e = mr.run_source('[f, xi] = ksdensity([1 2 3 4 5]);'\n"
        "                  'g = f(50);').env\n"
        "print('ksdensity50', float(e['g'].flat[0]))\n")
    got = dict(line.split(" ", 1) for line in out.splitlines()
               if " " in line)
    check(got["scipy_after_import"] == "False",
          "scipy must not load during import mr")
    check(int(got["builtins"]) > 7000,
          f"registry shrank: {got['builtins']}")
    check(got["names"] == "True",
          "core/compat/ext names all registered")
    check(got["scipy_after_disp"] == "False",
          "scipy must not load for disp(1+1)")
    check(abs(float(got["ricepdf"]) - 0.569242) < 1e-6,
          f"ricepdf value drifted: {got['ricepdf']}")
    check(float(got["sort_mid"]) == 2.0,
          "compat sort override still live")
    check(float(got["exist_ricepdf"]) == 5.0,
          "exist('ricepdf') still 5")
    check(got["scipy_after_ricepdf"] == "True",
          "scipy loads on first scipy-backed builtin")
    check(abs(float(got["ksdensity50"]) - 0.195318) < 1e-6,
          f"ksdensity value drifted: {got['ksdensity50']}")

    out = child(
        "import sys, mr\n"
        "print('scipy_eager', 'scipy' in sys.modules)\n",
        env_extra={"TARAZ_EAGER_SCIPY": "1"})
    check("scipy_eager True" in out,
          "TARAZ_EAGER_SCIPY=1 restores eager scipy")

    r = subprocess.run(
        [sys.executable, "mr.py", "-e", "disp(1+1)"],
        cwd=ROOT, capture_output=True, text=True, timeout=300)
    check(r.returncode == 0 and r.stdout == "2\n",
          f"CLI cold disp: rc={r.returncode} out={r.stdout!r}")

    print(f"PASS {CHECKS}")


if __name__ == "__main__":
    main()
