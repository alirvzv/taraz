#!/usr/bin/env python3
"""Post-install smoke test for the built wheel (issue: packaging).

Run this from OUTSIDE the source tree against an installed
taraz-ie, e.g. in CI right after ``pip install dist/*.whl``:

    cd /tmp && python /path/to/checkout/smoke_wheel.py

It fails loudly when a whole ext/<family>/ toolbox directory is
missing from the wheel -- the 2.0.0a2 release silently shipped
without speed/statistics/wavelet/financial/globalopt/data, so
installed users lost those builtins (and the side-effect patches
of speed/misc) with no error anywhere.
"""
import glob
import importlib.util
import os
import sys

# Python puts this script's directory first on sys.path; drop it so
# `import mr` resolves to the INSTALLED package, not a source tree
# checkout that happens to contain a smoke_wheel.py.
_script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path[:] = [p for p in sys.path
               if os.path.abspath(p or os.getcwd()) != _script_dir]

# Minimum ext_*.py counts per family in the installed taraz_ext
# package (current tree counts, minus a small margin).
MIN_FILES = {
    "phase": 800, "compat": 200, "fuzz": 200, "misc": 60,
    "speed": 20, "statistics": 10, "wavelet": 3, "financial": 2,
    "globalopt": 1,
}
# Builtins that only exist when the statistics/financial families
# loaded (final owners in the lazy index).
MUST_HAVE = ["mnrval", "truncate", "negloglik", "tick2ret", "dec2bin"]
DEMO_FILES = ["cameraman.tif", "coins.png", "pout.tif", "rice.png",
              "fisheriris.csv", "make_demo_data.py"]


def main():
    spec = importlib.util.find_spec("taraz_ext")
    if spec is None or not spec.origin:
        print("smoke: taraz_ext package not installed", file=sys.stderr)
        return 1
    root = os.path.dirname(spec.origin)
    problems = []
    for fam, minimum in MIN_FILES.items():
        got = glob.glob(os.path.join(root, fam, "ext_*.py"))
        if len(got) < minimum:
            problems.append(
                f"taraz_ext/{fam}: {len(got)} ext modules "
                f"(need >= {minimum}) -- family missing from wheel?")
    for name in DEMO_FILES:
        if not os.path.isfile(os.path.join(root, "data", name)):
            problems.append(f"taraz_ext/data/{name} missing")
    for cache in ("_lazy_index.json", "_lazy_help.json"):
        if not os.path.isfile(os.path.join(root, cache)):
            problems.append(f"taraz_ext/{cache} missing "
                            "(first-run lazy startup lost)")
    import mr

    for name in MUST_HAVE:
        if name not in mr.BUILTINS:
            problems.append(f"builtin {name!r} missing after install")
    if len(mr.BUILTINS) < 7000:
        problems.append(f"only {len(mr.BUILTINS)} builtins registered")
    interp = mr.run_source("x = dec2bin([5; 6]);")
    if "101" not in repr(interp.env["x"]):
        problems.append("installed interpreter misbehaves on dec2bin")
    if problems:
        for problem in problems:
            print("smoke FAIL:", problem, file=sys.stderr)
        return 1
    print(f"smoke OK: {len(mr.BUILTINS)} builtins, mr at {mr.__file__}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
