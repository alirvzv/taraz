#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1037 (speed lane): scipy leak in lazy preload.

ext/misc/ext_speed1037.py seats mr.py's lazy scipy stand-ins
(step 1005) around lazy-registry module loads, which
_load_ext_module never did, so ext_compat449's register-level
``from scipy.special import erf`` imported 154 scipy modules
on every cold start. Pinned here, in fresh subprocesses (the
leak is a process-start property): no scipy module in
sys.modules after import mr or after disp(1+1); disp output
identical with the patch disabled (TARAZ_NO_SPEED1037=1); the
erf formula path through ext_compat449 still computes and
loads real scipy on first use; a host that imported scipy
first keeps the real module; TARAZ_EAGER_SCIPY=1 still loads
scipy eagerly. Timing lives in notes/aot/speed1037-fa.md; no
wall-clock assertions.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

COUNT = (
    "def n(): return sum(1 for m in sys.modules"
    " if m == 'scipy' or m.startswith('scipy.'))\n"
)


def run_child(code, env_extra=None):
    env = dict(os.environ)
    env.pop("TARAZ_NO_SPEED1037", None)
    env.pop("TARAZ_EAGER_SCIPY", None)
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-c", code],
                       capture_output=True, text=True,
                       cwd=ROOT, env=env, timeout=300)
    assert p.returncode == 0, p.stderr
    return p.stdout


class ColdStartNoScipy(unittest.TestCase):
    def test_no_scipy_after_import_and_disp(self):
        out = run_child(
            "import sys\n" + COUNT +
            "print('before', n())\n"
            "import mr\n"
            "print('after_import', n())\n"
            "print('disp', mr.run_source('disp(1+1)').output)\n"
            "print('after_disp', n())\n")
        self.assertEqual(
            out,
            "before 0\nafter_import 0\ndisp ['2']\n"
            "after_disp 0\n")

    def test_disp_output_identical_patch_disabled(self):
        code = ("import mr\n"
                "print(mr.run_source('disp(1+1)').output)\n")
        self.assertEqual(
            run_child(code),
            run_child(code, {"TARAZ_NO_SPEED1037": "1"}))

    def test_erf_formula_loads_scipy_on_first_use(self):
        out = run_child(
            "import sys, math\n" + COUNT +
            "import mr\n"
            "print('cold', n())\n"
            "it = mr.run_source("
            "\"f = cfit(fittype('a*erf(x)'), 2);"
            " y = f(0.5);\")\n"
            "print('y', float(it.env['y'].flat[0]))\n"
            "print('expected', 2 * math.erf(0.5))\n"
            "print('scipy_loaded', n() > 0)\n")
        lines = dict(line.split(None, 1)
                     for line in out.splitlines())
        self.assertEqual(lines["cold"], "0")
        self.assertAlmostEqual(float(lines["y"]),
                               float(lines["expected"]),
                               places=12)
        self.assertEqual(lines["scipy_loaded"], "True")

    def test_host_scipy_first_keeps_real_module(self):
        out = run_child(
            "import scipy\n"
            "import mr\n"
            "print(scipy.__version__)\n"
            "print(mr.run_source('disp(1+1)').output)\n")
        self.assertIn("['2']", out)
        self.assertNotIn("lazy", out)

    def test_eager_env_still_loads_scipy(self):
        out = run_child(
            "import sys\n" + COUNT +
            "import mr\n"
            "print(n() > 0)\n",
            {"TARAZ_EAGER_SCIPY": "1"})
        self.assertEqual(out.strip(), "True")


if __name__ == "__main__":
    unittest.main()
