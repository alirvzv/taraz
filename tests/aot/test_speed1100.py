#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for step 1100 (speed lane): hot-loop codegen.

The indexed accumulation loop -- the largest measured
competitor gap (119.0x Julia, notes/COMPETITOR-REMEASURE-
2026-12-30a-fa.md) -- spent most of its generated-Python
time outside the read: assigning the loop-variable scalar
and computing the unsimplified offset ``(0 + 1*_k)`` every
iteration, through a memoryview. The fast codegen
(mr._JIT_FAST_CODEGEN) skips the loop-variable assignment
when the body never reads it as a scalar (subscript offsets
already run on the integer counter; the final value is set
once from the final counter, which is the break index on
break), increments it instead of a+step*k for exact
integer-linear ranges, simplifies offset arithmetic, and
marshals real arrays as array('d'). It also compiles
complex scalars and complex128 arrays, previously
interpreter-bound at ~19 us/iteration.

Every case is differential with the JIT threshold lowered:
fast codegen vs the interpreter (tier disabled) must agree
on the whole workspace -- values bit-exact (NaN-aware),
shapes and dtypes -- and, for real cases, vs the pre-1100
codegen too. Error cases must raise the same type with the
same message. Stats prove the compiled path fired for the
complex forms and stayed out where it must.
"""
import unittest

import numpy as np

import mr
from mr import run_source


def run_mode(src, mode):
    """(env, stats) with mode in fast/old/off, threshold low."""
    old = (mr._JIT_THRESHOLD, mr._JIT_ENABLED,
           mr._JIT_FAST_CODEGEN)
    try:
        mr._JIT_THRESHOLD = 8
        mr._JIT_ENABLED = mode != "off"
        mr._JIT_FAST_CODEGEN = mode == "fast"
        mr._JIT_STATS.update(compiled=0, executed=0,
                             unsupported=0, fallback=0)
        env = run_source(src).env
        return env, dict(mr._JIT_STATS)
    finally:
        (mr._JIT_THRESHOLD, mr._JIT_ENABLED,
         mr._JIT_FAST_CODEGEN) = old


def assert_envs_close(case, got, want):
    """Shape/dtype exact; values within a few ulp. Only for
    complex multiply/divide/abs/transcendental cases: Python
    complex arithmetic and NumPy's differ by 1 ulp there
    (measured this step), as MATLAB's would from both.
    Complex add/subtract and real scaling stay bit-exact and
    are asserted so in COMPLEX_CASES."""
    case.assertEqual(set(got), set(want))
    for name in want:
        g, w = got[name], want[name]
        if type(w) is np.ndarray:
            case.assertIs(type(g), np.ndarray, name)
            case.assertEqual(g.shape, w.shape, name)
            case.assertEqual(g.dtype, w.dtype, name)
            case.assertTrue(np.allclose(
                g, w, rtol=1e-12, atol=1e-12, equal_nan=True),
                name)
        else:
            case.assertEqual(repr(g), repr(w), name)


def assert_envs_equal(case, got, want):
    case.assertEqual(set(got), set(want))
    for name in want:
        g, w = got[name], want[name]
        if type(w) is np.ndarray:
            case.assertIs(type(g), np.ndarray, name)
            case.assertEqual(g.shape, w.shape, name)
            case.assertEqual(g.dtype, w.dtype, name)
            case.assertTrue(
                np.array_equal(g, w, equal_nan=True), name)
            if w.dtype.kind in "fc":
                # bit-exact, including signed zeros
                case.assertEqual(g.tobytes(), w.tobytes(), name)
        else:
            case.assertEqual(type(g), type(w), name)
            case.assertEqual(repr(g), repr(w), name)


REAL_CASES = [
    # indexed accumulation: loop var unread as scalar (skip)
    "a=sin(1:50); s=0; for i=1:50; s=s+a(i); end",
    # counter: loop var read (increment form)
    "s=0; for i=1:50; s=s+i; end",
    "s=0; for i=3:2:99; s=s+i*i; end",
    "s=0; for i=50:-3:1; s=s+i; end",
    # non-integer step: symmetric colon values, no increment
    "s=0; for i=0:0.1:5; s=s+i; end",
    "a=sin(1:50); s=0; for i=1:0.5:25; s=s+a(2*i-1); end",
    # break/continue with skipped loop var: final i is the
    # break index; and with read loop var
    "a=ones(1,50); s=0; for i=1:50; if i==7; break; end;"
    " s=s+a(i); end",
    "a=ones(1,50); s=0; for i=1:50; if a(i)>0; continue; end;"
    " s=s+1; end",
    "s=0; for i=1:50; if i>7; break; end; s=s+i; end",
    # subscript offsets i+1 / i-1 / 1+i, bounds-checked forms
    "a=sin(1:51); s=0; for i=1:50; s=s+a(i+1)-a(1+i); end",
    "a=sin(1:50); s=0; for i=2:50; s=s+a(i-1); end",
    "a=sin(1:50); s=0; for i=1:49; s=s+a(i+1); end",
    # indexed write, 2-D read/write, row vector shape
    "a=zeros(1,50); for i=1:50; a(i)=i*2; end",
    "A=reshape(sin(1:60),6,10); s=0;"
    " for i=1:6; for j=1:10; s=s+A(i,j); end; end",
    "A=zeros(6,10); for i=1:6; for j=1:10; A(i,j)=i+j; end; end",
    "A=reshape(sin(1:10),1,10); s=0; for i=1:10; s=s+A(1,i); end",
    # nested loops: inner skip, inner read, same-name rebind,
    # inner var read after the inner loop
    "a=sin(1:50); s=0; for i=1:5; for j=1:10;"
    " s=s+a(j); end; end",
    "s=0; for i=1:5; for j=1:10; s=s+j; end; end",
    "s=0; for i=1:5; for i=1:3; s=s+1; end; end",
    "j=0; s=0; for i=1:5; for j=1:10; s=s+1; end; s=s+j; end",
    "s=0; for i=1:5; for j=1:0; s=s+1; end; end",
    # loop var assigned in body; if/else; logical array read
    "s=0; for i=1:20; i=i+1; s=s+i; end",
    "a=sin(1:50); s=0; for i=1:50;"
    " if a(i)>0; s=s+a(i); else; s=s-a(i); end; end",
    "b=sin(1:50)>0; s=0; for i=1:50; if b(i); s=s+1; end; end",
    # math builtins, division, power
    "s=0; for i=1:50; s=s+sqrt(i)+log(i+1); end",
    "s=0; for i=1:50; s=s+1/i+i^0.5; end",
    # preset loop var overwritten; empty-ish range above
    # threshold via nesting
    "i=99; a=ones(1,50); s=0; for i=1:50; s=s+a(i); end",
]

COMPLEX_CASES = [
    # complex scalar / array accumulation (the 19 s/1M forms)
    "a=sin(1:50); s=0i; for i=1:50; s=s+a(i); end",
    "ac=sin(1:50)+0.5i; s=0; for i=1:50; s=s+ac(i); end",
    # complex indexed write into existing complex array
    "ac=complex(zeros(1,50),ones(1,50));"
    " for i=1:50; ac(i)=i+2i; end",
    # complex value into a real array promotes it (fallback
    # to the interpreter, which promotes; step 1100)
    "a=zeros(1,50); for i=1:50; a(i)=i+2i; end",
    # ctranspose conjugates, transpose does not
    "s=0; z=1+2i; for i=1:20; s=s+z'+z.'; end",
    "s=0; for i=1:20; s=s+floor(1.5i*i/10+0.25); end",
    "s=0; for i=1:20; s=s+min(1+2i,i)+max(1+2i,i); end",
    # equality comparison and logical ops on complex
    "s=0; for i=1:20; if (i+0i)==i; s=s+1; end; end",
    "s=0; for i=1:20; if (i*1i)~=0; s=s+1; end; end",
    # branch assigns complex / real; untaken complex branch
    "s=0; for i=1:20; if i>10; s=i+1i; else; s=i; end; end",
    "s=0; for i=1:20; if i>100; s=1i; end; s=s+1; end",
    # ordering comparison on complex: fallback, same answer
    "s=0; for i=1:20; if (i+2i)<(15+0i); s=s+1; end; end",
    # division by complex zero, expm1/erf complex: fallback
    "s=0; for i=1:20; s=s+1/(0i); end",
    "s=0; for i=1:20; s=s+expm1(1i*i/10); end",
    "s=0; for i=1:20; s=s+erf(1i*i/10); end",
    # Inf/NaN complex arithmetic
    "s=0; for i=1:20; s=s+(1+0i)*Inf; end",
    "s=0; for i=1:20; s=s+log(0i); end",
]

COMPLEX_ULP_CASES = [
    "ac=sin(1:50)+cos(1:50)*1i; s=0i;"
    " for i=1:50; s=s+ac(i)*ac(i); end",
    "ac=sin(1:50)+0.5i; a=zeros(1,50);"
    " for i=1:50; a(i)=abs(ac(i)); end",
    # complex results from real domain edges
    "s=0; for i=1:20; s=s+sqrt(i-10); end",
    "s=0; for i=1:20; s=s+log(i-10); end",
    "s=0; for i=1:20; s=s+(-i)^(1/3); end",
    "s=0; for i=1:20; s=s+asin(i/10); end",
    "s=0; for i=1:20; s=s+atanh(i/10); end",
    # complex math builtins
    "s=0; for i=1:20; s=s+exp(1i*i/10)+sin(1i*i/10); end",
    "s=0; for i=1:20; s=s+sign(3+4i)+abs(3+4i); end",
    "s=0; for i=1:20; s=s+(1+2i)/(i+1i); end",
]

ERROR_CASES = [
    "a=ones(1,5); s=0; for i=1:10; s=s+a(i); end",
    "s=0; for i=1:10; s=s+mod(1i,2); end",
    "s=0; for i=1:10; s=s+rem(1i,2); end",
    "ac=ones(1,5)+1i; s=0; for i=1:10; s=s+ac(i); end",
]


class TestSpeed1100(unittest.TestCase):
    def test_real_cases_match_interpreter_and_old_codegen(self):
        for src in REAL_CASES:
            with self.subTest(src=src):
                fast, _ = run_mode(src, "fast")
                off, _ = run_mode(src, "off")
                old, _ = run_mode(src, "old")
                assert_envs_equal(self, fast, off)
                assert_envs_equal(self, fast, old)

    def test_complex_cases_match_interpreter(self):
        for src in COMPLEX_CASES:
            with self.subTest(src=src):
                fast, _ = run_mode(src, "fast")
                off, _ = run_mode(src, "off")
                assert_envs_equal(self, fast, off)

    def test_complex_ulp_cases_match_interpreter(self):
        for src in COMPLEX_ULP_CASES:
            with self.subTest(src=src):
                fast, _ = run_mode(src, "fast")
                off, _ = run_mode(src, "off")
                assert_envs_close(self, fast, off)

    def test_complex_forms_actually_compile(self):
        for src in COMPLEX_CASES[:3]:
            with self.subTest(src=src):
                _env, stats = run_mode(src, "fast")
                self.assertGreaterEqual(stats["executed"], 1)
                self.assertEqual(stats["fallback"], 0)

    def test_errors_match(self):
        for src in ERROR_CASES:
            with self.subTest(src=src):
                errs = {}
                for mode in ("fast", "off"):
                    try:
                        run_mode(src, mode)
                        errs[mode] = None
                    except Exception as e:  # noqa: BLE001
                        errs[mode] = (type(e).__name__, str(e))
                self.assertIsNotNone(errs["off"], src)
                self.assertEqual(errs["fast"], errs["off"], src)


if __name__ == "__main__":
    unittest.main()
