#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for Plan-2 step 1001: lazy extension registry.

Cold startup used to execute all 1,248 ext modules before the
first answer (4.977 s vs Octave 0.200 s, 2026-12-29 bench).
With a valid index cache only the side-effect modules (hooks,
_mldivide, Interpreter patches) preload; every other ext
builtin is a placeholder that loads its owning module on first
call, with predecessor restoration so ORIG captures in an
overriding register() see eager-load semantics. A stale index
falls back to eager load and rewrites the cache.

Witnesses: lazy and eager subprocesses must agree on registry
size, help/arity/categories and a battery of expressions that
cross core, rare-ext, override-chain and hook paths; the lazy
process must start with most modules unloaded.
"""
import json
import os
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

PROBE = r"""
import json, mr
out = {}
out["builtins"] = len(mr.BUILTINS)
out["arity"] = len(mr.BUILTIN_ARITY)
out["help"] = len(mr.BUILTIN_HELP)
out["cats"] = [len(mr._HELP_CATEGORIES),
               sum(len(n) for _, n in mr._HELP_CATEGORIES)]
out["lazy"] = mr._EXT_LAZY is not None
if mr._EXT_LAZY is not None:
    out["loaded_at_start"] = len(mr._EXT_LAZY["loaded"])
    out["placeholders"] = sum(
        1 for v in mr.BUILTINS.values()
        if isinstance(v, mr._LazyBuiltin))
exprs = [
    "disp(1+1)",
    "disp(sinpi(0.5))",
    "disp(sort([3 1 2]))",
    "disp(unique([3 1 3 2]))",
    "disp(eoq(10000,50,2))",
    "s = struct('a', 1); s.a = 2; disp(s.a)",
    "disp(exist('sinpi','builtin'))",
    "disp(mean([1 2 3]))",
    "A = sparse([0 2; 3 0]); disp(full(A))",
    "disp(class(1))",
    "disp(nargin('sinpi'))",
    "fis = mamfis('NumInputs',2,'NumOutputs',1); disp(class(fis))",
]
out["exprs"] = []
for src in exprs:
    try:
        out["exprs"].append(mr.run_source(src).output)
    except Exception as exc:  # error text must match too
        out["exprs"].append(["ERROR", type(exc).__name__,
                             str(exc)])
if mr._EXT_LAZY is not None:
    # Regression: loading a predecessor module after the final
    # owner (a preloaded side-effect module) installed must not
    # drop the name from BUILTINS.
    mr._load_ext_module("ext_compat553")
    # Regression: a predecessor module loading first must not
    # install its entry over the placeholder (final owner of
    # mamfis is ext_compat413, predecessor ext_fuzz410).
    mr._load_ext_module("ext_fuzz410")
out["isLocked_present"] = "isLocked" in mr.BUILTINS
out["builtins_after"] = len(mr.BUILTINS)
out["help_sinpi"] = mr.builtin_help("sinpi")
out["help_sort"] = mr.builtin_help("sort")
print(json.dumps(out, ensure_ascii=False))
"""


def probe(eager):
    env = dict(os.environ)
    if eager:
        env["TARAZ_EXT_EAGER"] = "1"
    else:
        env.pop("TARAZ_EXT_EAGER", None)
    run = subprocess.run([sys.executable, "-c", PROBE], cwd=ROOT,
                         capture_output=True, text=True, env=env)
    if run.returncode != 0:
        raise AssertionError(
            f"probe eager={eager} failed: {run.stderr[-2000:]}")
    return json.loads(run.stdout)


class TestLazyRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # First lazy probe may build the index cache (eager
        # fallback); the second must come up lazy.
        probe(eager=False)
        cls.lazy = probe(eager=False)
        cls.eager = probe(eager=True)

    def test_lazy_active_and_mostly_unloaded(self):
        self.assertTrue(self.lazy["lazy"])
        self.assertFalse(self.eager["lazy"])
        self.assertLess(self.lazy["loaded_at_start"], 100)
        self.assertGreater(self.lazy["placeholders"], 1000)

    def test_registry_shape_matches_eager(self):
        for key in ("builtins", "arity", "help", "cats"):
            self.assertEqual(self.lazy[key], self.eager[key], key)

    def test_expressions_match_eager(self):
        self.assertEqual(self.lazy["exprs"], self.eager["exprs"])

    def test_help_matches_eager(self):
        self.assertEqual(self.lazy["help_sinpi"],
                         self.eager["help_sinpi"])
        self.assertEqual(self.lazy["help_sort"],
                         self.eager["help_sort"])


if __name__ == "__main__":
    unittest.main()
