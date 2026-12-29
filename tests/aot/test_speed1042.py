#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1042 (speed lane): saxutils/urllib cold chain.

ext/misc/ext_speed1042.py seats lazy stand-ins for xml.sax /
xml.sax.saxutils around extension loads, so ext_compat741's
module-level ``from xml.sax.saxutils import escape`` no longer
drags urllib.request -> http.client -> email.parser + ssl
into every cold start, and caches the scipy proxy modules
mr._install_lazy_scipy used to rebuild on every load. Pinned
here, in fresh subprocesses (cold start is a process-start
property): no chain module and no scipy after import mr or
after disp(1+1); disp output identical with the patch
disabled (TARAZ_NO_SPEED1042=1), where the chain is present;
sbioexport (the escape caller) still writes its SBML file and
loads the real saxutils on first use; the erf formula path
through ext_compat449 still computes after repeated
install/evict cycles; a host that imported saxutils first
keeps the real module; TARAZ_EAGER_SCIPY=1 still loads scipy
eagerly. Timing lives in notes/aot/aot1042-fa.md; no
wall-clock assertions.
"""
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

CHAIN = ("('urllib.request', 'http.client', 'email.parser',"
         " 'ssl', 'xml.sax', 'xml.sax.saxutils', 'scipy')")


def run_child(code, env_extra=None):
    env = dict(os.environ)
    env.pop("TARAZ_NO_SPEED1042", None)
    env.pop("TARAZ_EAGER_SCIPY", None)
    env.update(env_extra or {})
    p = subprocess.run([sys.executable, "-c", code],
                       capture_output=True, text=True,
                       cwd=ROOT, env=env, timeout=300)
    assert p.returncode == 0, p.stderr
    return p.stdout


class ColdStartNoSaxChain(unittest.TestCase):
    def test_no_chain_after_import_and_disp(self):
        out = run_child(
            "import sys\n"
            "import mr\n"
            f"print([m for m in {CHAIN} if m in sys.modules])\n"
            "print(mr.run_source('disp(1+1)').output)\n"
            f"print([m for m in {CHAIN} if m in sys.modules])\n")
        self.assertEqual(out, "[]\n['2']\n[]\n")

    def test_disp_identical_patch_disabled_chain_present(self):
        code = ("import sys\n"
                "import mr\n"
                "print(mr.run_source('disp(1+1)').output)\n"
                f"print([m for m in {CHAIN} if m in sys.modules])\n")
        post = run_child(code)
        pre = run_child(code, {"TARAZ_NO_SPEED1042": "1"})
        self.assertEqual(post.splitlines()[0],
                         pre.splitlines()[0])
        self.assertIn("urllib.request", pre)
        self.assertIn("xml.sax.saxutils", pre)
        self.assertNotIn("scipy", pre.splitlines()[1])

    def test_sbioexport_loads_real_saxutils_on_first_use(self):
        out = run_child(
            "import os, sys, tempfile\n"
            f"sys.path.insert(0, {ROOT!r})\n"
            "import mr\n"
            "print('cold', 'xml.sax.saxutils' in sys.modules)\n"
            "os.chdir(tempfile.mkdtemp())\n"
            "mr.run_source("
            "\"m=sbiomodel('pk1042');\""
            " \" c=addcompartment(m,'central',1);\""
            " \" addspecies(c,'A',10);\""
            " \" sbioexport(m,'m1042.xml');\")\n"
            "print('warm', 'xml.sax.saxutils' in sys.modules)\n"
            "print('sbml', '<sbml' in open('m1042.xml').read())\n"
            "print('name', 'pk1042' in open('m1042.xml').read())\n")
        self.assertEqual(
            out, "cold False\nwarm True\nsbml True\nname True\n")

    def test_erf_after_repeated_install_evict_cycles(self):
        out = run_child(
            "import math, sys\n"
            "import mr\n"
            "for _ in range(50):\n"
            "    mr._load_ext_module('ext_speed1042')\n"
            "print('scipy', any(m == 'scipy' or"
            " m.startswith('scipy.') for m in sys.modules))\n"
            "it = mr.run_source("
            "\"f = cfit(fittype('a*erf(x)'), 2);"
            " y = f(0.5);\")\n"
            "print('y', float(it.env['y'].flat[0]))\n"
            "print('expected', 2 * math.erf(0.5))\n")
        lines = dict(line.split(None, 1)
                     for line in out.splitlines())
        self.assertEqual(lines["scipy"], "False")
        self.assertAlmostEqual(float(lines["y"]),
                               float(lines["expected"]),
                               places=12)

    def test_host_saxutils_first_keeps_real_module(self):
        out = run_child(
            "import xml.sax.saxutils as su\n"
            "import mr\n"
            "print(su.escape('<a & b>'))\n"
            "print(mr.run_source('disp(1+1)').output)\n")
        self.assertEqual(out, "&lt;a &amp; b&gt;\n['2']\n")

    def test_eager_scipy_env_still_loads_scipy(self):
        out = run_child(
            "import sys\n"
            "import mr\n"
            "print(any(m == 'scipy' or"
            " m.startswith('scipy.') for m in sys.modules))\n",
            {"TARAZ_EAGER_SCIPY": "1"})
        self.assertEqual(out.strip(), "True")


if __name__ == "__main__":
    unittest.main()
