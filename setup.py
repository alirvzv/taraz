"""Packaging shim: the ext/<family>/ext_*.py toolbox modules must
ship with mr.py, because mr._load_extensions() globs them beside
itself. In the wheel they install as the taraz_ext package (a bare
"ext" package would collide in site-packages); the loader checks
both ext/<family>/ (source tree) and taraz_ext/<family>/
(installed). Without this the installed wheel silently loses every
extension builtin (measured 2026-12-22, Plan-2 step 12). aot.py
ships too: the step-18 binary cache is unreachable for an
installed user if the module that owns it stays in the source tree.

Step 114: anchor everything to this file's directory. Invoking
setup.py from another directory used to look for mr.py and
pyproject.toml in the caller's cwd, silently producing an
UNKNOWN-0.0.0 wheel with no modules at all. chdir to the source
tree first so the module lookup and the pyproject metadata read
the same tree regardless of the caller's cwd.

2026-12-28 repo cleanup: ext_*.py moved from the root into
ext/<family>/ (GitHub truncates directory listings at 1,000
entries); packaging follows the new layout.

Issue #8: the synthetic demo data in ext/data/ (cameraman.tif,
coins.png, pout.tif -- original Taraz substitutes, not
MathWorks files) ships as package data of taraz_ext, landing
at taraz_ext/data/ beside mr.py, which is exactly where
mr._imread_candidates looks after the cwd and the user's
addpath folders.  MANIFEST.in carries the same files into the
sdist; without both, one of the two distributions would
silently lose the demo data.
"""
import os

_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)

from setuptools import setup

setup(py_modules=["mr", "taraz_cli", "taraz_daemon", "bench",
                        "coverage_report", "aot", "taraz_version"],
      # Every ext/<family>/ ships: the 2.0.0a2 wheel listed only
      # phase/compat/fuzz/misc, so installed users silently lost
      # speed, statistics, wavelet, financial, globalopt and the
      # demo data.  smoke_wheel.py (CI + publish) guards this.
      packages=["taraz_ext", "taraz_ext.phase", "taraz_ext.compat",
                "taraz_ext.fuzz", "taraz_ext.misc",
                "taraz_ext.speed", "taraz_ext.statistics",
                "taraz_ext.wavelet", "taraz_ext.financial",
                "taraz_ext.globalopt", "taraz_ext.data"],
      package_dir={"taraz_ext": "ext",
                   "taraz_ext.phase": "ext/phase",
                   "taraz_ext.compat": "ext/compat",
                   "taraz_ext.fuzz": "ext/fuzz",
                   "taraz_ext.misc": "ext/misc",
                   "taraz_ext.speed": "ext/speed",
                   "taraz_ext.statistics": "ext/statistics",
                   "taraz_ext.wavelet": "ext/wavelet",
                   "taraz_ext.financial": "ext/financial",
                   "taraz_ext.globalopt": "ext/globalopt",
                   "taraz_ext.data": "ext/data"},
      package_data={"taraz_ext": ["data/*.tif", "data/*.png",
                                  "data/*.md", "data/*.py",
                                  "data/*.csv",
                                  "_lazy_index.json",
                                  "_lazy_help.json"]})
