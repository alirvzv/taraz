#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Plan-2 step 115 guard: CLI startup must not pay for scipy.

Before: 22 extension modules imported scipy at top level and the
console entry imported all of mr, so `./taraz --version` and
`./taraz -e "disp(1+1)"` both took a median ~0.90-0.95 s warm on
this machine (core without extensions: 0.29 s; scipy bundle
alone: ~0.41 s over numpy). After: --help/--version/bad-usage
are answered by taraz_cli without importing mr/numpy/scipy, and
importing mr loads every extension builtin without importing
scipy -- scipy loads on first use of a builtin that needs it.

Timing assertions are flaky, so this guard asserts the mechanism
deterministically in fresh subprocesses: scipy absent from
sys.modules after startup, present after a scipy builtin runs,
with its documented answer unchanged.
"""
import os
import subprocess
import sys

here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_py(code):
    r = subprocess.run([sys.executable, "-c", code], cwd=here,
                       capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, (code, r.stdout, r.stderr)
    return r.stdout.strip()


# Light entry: no mr, no numpy, no scipy for --version/--help/usage.
out = run_py(
    "import sys, taraz_cli;"
    "assert taraz_cli.main(['taraz', '--version']) == 0;"
    "assert taraz_cli.main(['taraz', '--bogus']) == 2;"
    "assert taraz_cli.main(['taraz', '-e']) == 2;"
    "assert 'mr' not in sys.modules, 'mr imported';"
    "assert 'numpy' not in sys.modules, 'numpy imported';"
    "assert not any(m == 'scipy' or m.startswith('scipy.')"
    " for m in sys.modules), 'scipy imported';"
    "print('light-ok')")
assert out.endswith("light-ok"), out

# Full import: every builtin registered, scipy still untouched.
out = run_py(
    "import sys, mr;"
    "assert len(mr.BUILTINS) >= 7395, len(mr.BUILTINS);"  # trued step 1282 (was stale 2584)
    "assert not any(m == 'scipy' or m.startswith('scipy.')"
    " for m in sys.modules), [m for m in sys.modules"
    " if m.startswith('scipy')];"
    "print('import-ok')")
assert out == "import-ok", out

# First use loads scipy and answers as before: trialpower
# (ext_phase837, lazy norm) and stepinfo (ext_phase179, lazy expm).
out = run_py(
    "import sys, mr;"
    "it = mr.run_source('[n, info] = trialpower(0.5, 0.6);');"
    "n = float(it.env['n'][0, 0].real);"
    "assert n == 388, n;"
    "assert any(m.startswith('scipy') for m in sys.modules);"
    "it = mr.run_source('s = stepinfo(tf(1, [1 1]));');"
    # cusum2's module-level helper uses the lazy _st global
    "mr.run_source('[tbl, info] = cusum2([10.1 9.9 10.2], 10, 0.5);');"
    "print('use-ok')")
assert out == "use-ok", out

# VERSION/USAGE copies in taraz_cli stay in sync with mr.
import mr  # noqa: E402
import taraz_cli  # noqa: E402

assert taraz_cli.VERSION == mr.VERSION
assert taraz_cli.USAGE == mr.USAGE

# Delegated paths keep mr.main's contract exactly.
for argv, want in [(["taraz", "--help"], 0),
                   (["taraz", "--version"], 0),
                   (["taraz", "-e", "disp(1+2)"], 0),
                   (["taraz", "-e", "x = ;"], 1),
                   (["taraz", "--bogus"], 2),
                   (["taraz", "-e"], 2),
                   (["taraz", "--repl", "x"], 2),
                   (["taraz", "no_such_file_xyz.m"], 1),
                   (["taraz", "a.m", "b.m"], 2)]:
    got = taraz_cli.main(argv)
    assert got == want, (argv, got, want)

print("startup115 guard ok: light CLI, scipy-free import, "
      "lazy scipy on first use, >=7395 builtins")
