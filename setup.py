"""Packaging shim: the ext_*.py toolbox modules must ship beside
mr.py, because mr._load_extensions() globs ext_*.py next to itself.
pyproject.toml cannot glob py-modules, so the list is built here.
Without this the installed wheel silently loses every extension
builtin (measured 2026-12-22, Plan-2 step 12). aot.py ships too:
the step-18 binary cache is unreachable for an installed user if
the module that owns it stays in the source tree.

Step 114: anchor everything to this file's directory. Invoking
setup.py from another directory used to glob ext_*.py in the
caller's cwd (none there) and setuptools looked for mr.py and
pyproject.toml there too, silently producing an UNKNOWN-0.0.0
wheel with no modules at all. chdir to the source tree first so
the glob, the module lookup and the pyproject metadata all read
the same tree regardless of the caller's cwd."""
import glob
import os

_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)

from setuptools import setup

setup(py_modules=["mr", "taraz_cli", "bench", "coverage_report", "aot"]
      + sorted(os.path.basename(p)[:-3]
               for p in glob.glob(os.path.join(_here, "ext_*.py"))))
