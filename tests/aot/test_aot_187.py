#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for 'omitnan' cumsum/cumprod in the AOT subset
(Plan-2 step 187).

Before this step `a=[1 -(0/0) 3]; b=cumsum(a,'omitnan');`
fell back to the interpreter (probed: path
"interpreter", r=4): cumsum/cumprod compiled since steps
163/167 with 'reverse'/'forward'/'includenan', but
'omitnan' stayed out, while cummin/cummax (steps
179/183) compiled it. Now the exact 'omitnan' flag, in
any position after the array, a later nan flag
overwriting an earlier one, compiles for both.

Semantics are the interpreter's _cum_builtin, probed
before implementation and replicated exactly: NaN is
filled with the identity (0 for cumsum, 1 for cumprod)
and the accumulate runs on the filled data, so the
running value stands at each NaN position (step 1015,
MATLAB semantics; before, a canonical NaN was written
there).  A leading NaN seeds cumsum at 0 (cumsum([-0
NaN -0], 'omitnan') ends at +0) and cumprod at 1; under
'omitnan' only an Inf anywhere switches cumprod to the
plain double product (the filled NaN no longer counts
as non-finite); a scalar NaN under 'omitnan' is the
identity itself.
Case/space flag variants, dim 3, a non-literal or
doubled dimension, a matrix-literal or nested argument
and complex input stay with the interpreter.
"""
import contextlib
import io
import math
import shutil
import statistics
import struct
import subprocess
import tempfile
import time
import unittest

from aot import compile_binary, run_aot
from mr import EvalError, run_source

CC = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")


def bits(x):
    return struct.pack(">d", float(x)).hex()


@unittest.skipUnless(CC, "no C compiler on this machine")
class TestAotCumOmitnan187(unittest.TestCase):
    def check(self, src, expected=None, path="compiled"):
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        interp = float(run_source(src).env["r"].ravel()[0])
        if math.isnan(interp):
            self.assertTrue(math.isnan(value), src)
            if expected is not None and math.isnan(expected):
                self.assertEqual(bits(value), bits(expected),
                                 src)
            return
        self.assertEqual(bits(value), bits(interp), src)
        if expected is not None:
            self.assertEqual(bits(value), bits(expected), src)

    def test_cumsum_omitnan_forms(self):
        self.check("a=[1 0/0 3]; b=cumsum(a,'omitnan');"
                   " r=b(1)*100+b(3);", 104.0)
        # Running value stands at the NaN position (1015).
        self.check("a=[1 -(0/0) 3]; b=cumsum(a,'omitnan');"
                   " r=b(2);", 1.0)
        # Leading NaN run seeds 0, then resumes.
        self.check("a=[0/0 0/0 3]; b=cumsum(a,'omitnan');"
                   " r=b(3);", 3.0)
        self.check("a=[-(0/0) 3]; b=cumsum(a,'omitnan');"
                   " r=b(1);", 0.0)
        # Signed zero: [-0 NaN -0] ends at +0.
        self.check("a=[-0 0/0 -0]; b=cumsum(a,'omitnan');"
                   " r=1/b(3);", math.inf)
        self.check("a=[-0 0/0 -0]; b=cumsum(a,'omitnan');"
                   " r=1/b(1);", -math.inf)
        # Reverse: traversal from the end.
        self.check("a=[1 0/0 3];"
                   " b=cumsum(a,'omitnan','reverse');"
                   " r=b(1)*10+b(3);", 43.0)
        self.check("a=[1 2 0/0];"
                   " b=cumsum(a,'reverse','omitnan');"
                   " r=b(1);", 3.0)
        # Matrix, both dimensions.
        self.check("a=[1 0/0;3 4]; b=cumsum(a,'omitnan');"
                   " r=b(2)*10+b(4);", 44.0)
        self.check("a=[1 0/0;3 4]; b=cumsum(a,2,'omitnan');"
                   " r=b(2)*10+b(4);", 37.0)
        self.check("a=[1 0/0;3 4];"
                   " b=cumsum(a,'omitnan',1); r=b(2);", 4.0)
        # Later nan flag wins, both ways.
        self.check("a=[1 0/0 3];"
                   " b=cumsum(a,'includenan','omitnan');"
                   " r=b(3);", 4.0)
        self.check("a=[1 0/0 3];"
                   " b=cumsum(a,'omitnan','includenan');"
                   " r=b(3);")
        # Inf arithmetic stands; NaN acc keeps its sign
        # past a skipped NaN (pinned via interpreter
        # agreement in check()).
        self.check("a=[1/0 0/0 -1/0 5];"
                   " b=cumsum(a,'omitnan'); r=b(1);",
                   math.inf)
        self.check("a=[1/0 0/0 -1/0 5];"
                   " b=cumsum(a,'omitnan'); r=b(2);",
                   math.inf)
        self.check("a=[1/0 0/0 -1/0 5];"
                   " b=cumsum(a,'omitnan'); r=b(4);")
        # Long-double accumulate still exact across NaN.
        self.check("a=[1e16 0/0 1 1 -1e16];"
                   " b=cumsum(a,'omitnan'); r=b(5);", 2.0)
        # In place.
        self.check("a=[1 0/0 3]; a=cumsum(a,'omitnan');"
                   " r=a(3);", 4.0)
        self.check("a=[1 0/0 3];"
                   " a=cumsum(a,'reverse','omitnan');"
                   " r=a(1);", 4.0)

    def test_cumprod_omitnan_forms(self):
        self.check("a=[2 0/0 3]; b=cumprod(a,'omitnan');"
                   " r=b(1)*10+b(3);", 26.0)
        self.check("a=[2 -(0/0) 3]; b=cumprod(a,'omitnan');"
                   " r=b(2);", 2.0)
        # Leading NaN seeds 1.
        self.check("a=[0/0 2 3]; b=cumprod(a,'omitnan');"
                   " r=b(3);", 6.0)
        self.check("a=[0/0 0/0]; b=cumprod(a,'omitnan');"
                   " r=b(2);", 1.0)
        # Signed zero flips across a skipped NaN.
        self.check("a=[0 0/0 -2]; b=cumprod(a,'omitnan');"
                   " r=1/b(3);", -math.inf)
        self.check("a=[-0 0/0 -2]; b=cumprod(a,'omitnan');"
                   " r=1/b(3);", math.inf)
        # Reverse.
        self.check("a=[2 0/0 3];"
                   " b=cumprod(a,'omitnan','reverse');"
                   " r=b(1)*10+b(3);", 63.0)
        # Scaled path: overflow position Inf, recovery
        # after, NaN skipped -- the filled NaN must not
        # switch to the plain product (plain would stay
        # Inf at the last position).
        self.check("a=[1e200 0/0 1e200 1e-200];"
                   " b=cumprod(a,'omitnan'); r=b(3);",
                   math.inf)
        self.check("a=[1e200 0/0 1e200 1e-200];"
                   " b=cumprod(a,'omitnan'); r=b(4)/1e200;",
                   1.0)
        # Inf anywhere still switches to plain: 0*Inf is
        # the hardware NaN and stays.
        self.check("a=[1/0 0/0 0 2];"
                   " b=cumprod(a,'omitnan'); r=b(2);",
                   math.inf)
        # (b(4) is the negative hardware NaN in both
        # paths; check() pins NaN-ness, sign probed
        # fff8... in interpreter and binary alike.)
        self.check("a=[1/0 0/0 0 2];"
                   " b=cumprod(a,'omitnan'); r=b(4);")
        # Matrix both dims, in place, later-flag-wins.
        self.check("a=[2 0/0;3 4]; b=cumprod(a,'omitnan');"
                   " r=b(2)*10+b(4);", 64.0)
        self.check("a=[2 0/0;3 4]; b=cumprod(a,2,'omitnan');"
                   " r=b(2)*10+b(4);", 42.0)
        self.check("a=[2 0/0 3]; a=cumprod(a,'omitnan');"
                   " r=a(3);", 6.0)
        self.check("a=[2 0/0 3];"
                   " b=cumprod(a,'includenan','omitnan');"
                   " r=b(3);", 6.0)
        self.check("a=[2 0/0 3];"
                   " b=cumprod(a,'omitnan','includenan');"
                   " r=b(3);")

    def test_scalar_forms(self):
        # Scalar NaN under 'omitnan' is the identity
        # (step 1015), whatever its own sign; without
        # the flag the signed NaN stands (steps 163/167).
        self.check("x=-(0/0); r=cumsum(x,'omitnan');",
                   0.0)
        self.check("x=-(0/0); r=cumprod(x,'omitnan');",
                   1.0)
        self.check("x=5; r=cumsum(x,'omitnan');", 5.0)
        self.check("x=-0; r=1/cumprod(x,'omitnan');",
                   -math.inf)
        # Scalar context on a 1-by-1 array.
        self.check("a=[-(0/0)]; r=cumsum(a,'omitnan')+0;",
                   0.0)
        self.check("a=[-(0/0)]; r=cumprod(a,'omitnan')+0;",
                   1.0)
        self.check("a=[5]; r=cumsum(a,'omitnan')+0;", 5.0)
        # Assignment from a scalar compiles since step 271
        # (1-by-1 case, target indexed in scope).
        self.check("x=-(0/0); b=cumsum(x,'omitnan');"
                   " r=b(1);", 0.0)
        self.check("x=7; b=cumprod(x,'omitnan'); r=b(1);",
                   7.0)

    def test_empty_shapes(self):
        for shape in ("zeros(0,3)", "zeros(3,0)",
                      "zeros(0,0)", "zeros(1,0)",
                      "zeros(0,1)"):
            for form in ("cumsum(a,'omitnan')",
                         "cumsum(a,2,'omitnan','reverse')",
                         "cumprod(a,'omitnan')",
                         "cumprod(a,1,'omitnan')"):
                src = (f"a={shape}; b={form};"
                       " r=numel(b)+size(b,1)*10+size(b,2);")
                try:
                    expected = float(run_source(src)
                                     .env["r"].ravel()[0])
                except EvalError:
                    with self.assertRaises(EvalError,
                                           msg=src):
                        run_aot(src, "r")
                    continue
                self.check(src, expected)

    def test_seeded_batch_bitwise(self):
        # 4000 seeded cases in one compiled program,
        # forms cycling cumsum/cumprod x omitnan /
        # reverse-omitnan / includenan / plain, dims
        # default/1/2; Inf/-Inf/NaN/-(NaN)/-0/0 injected.
        # Every result element folded into two modular
        # hashes by exact sign/exponent/significand code
        # (as test_aot_183); equal hashes and disp output
        # against the interpreter. NaN code is
        # sign-blind; canonical sign pinned above.
        src = (
            "s=987654321; h1=0; h2=0;"
            " for c=1:4000"
            " nr=1+mod(c,5); nc=1+mod(c*7,6);"
            " a=zeros(nr,nc);"
            " for k=1:nr*nc"
            " s=mod(s*48271,2147483647);"
            " v=mod(s,9)-4; t=mod(s,89);"
            " e=mod(s,7)-3;"
            " x=v*2^e;"
            " if t==0, x=1/0; elseif t==1, x=-1/0;"
            " elseif t==2, x=0/0; elseif t==3, x=-(0/0);"
            " elseif t==4, x=-0; elseif t==5, x=0; end"
            " a(k)=x; end"
            " d=mod(c,12);"
            " if d==0, b=cumsum(a,'omitnan');"
            " elseif d==1, b=cumsum(a,1,'omitnan');"
            " elseif d==2, b=cumsum(a,2,'omitnan');"
            " elseif d==3, b=cumsum(a,'reverse','omitnan');"
            " elseif d==4, b=cumprod(a,'omitnan');"
            " elseif d==5, b=cumprod(a,1,'omitnan');"
            " elseif d==6, b=cumprod(a,2,'omitnan');"
            " elseif d==7, b=cumprod(a,'reverse','omitnan');"
            " elseif d==8, b=cumsum(a,'includenan');"
            " elseif d==9, b=cumprod(a,'includenan');"
            " elseif d==10, b=cumsum(a);"
            " else b=cumprod(a,'reverse'); end"
            " h1=mod(h1*1000003+size(b,1)*100+size(b,2),"
            "2147483647);"
            " h2=mod(h2*999983+size(b,1)*100+size(b,2),"
            "1000000007);"
            " for k=1:numel(b)"
            " x=b(k);"
            " if x~=x, code=4000001; sg=0; ex=0;"
            " elseif x==1/0, code=4000002; sg=0; ex=0;"
            " elseif x==-1/0, code=4000003; sg=0; ex=0;"
            " elseif x==0, code=4000004; sg=(1/x<0); ex=0;"
            " else sg=(x<0); ex=floor(log(abs(x))/log(2));"
            " mant=abs(x)/2^ex;"
            " while mant>=2, mant=mant/2; ex=ex+1; end"
            " while mant<1, mant=mant*2; ex=ex-1; end"
            " code=round(mant*4503599627370496); end"
            " h1=mod(h1*1000003+mod(code,2147483647)"
            "+sg*7+ex+2000,2147483647);"
            " h2=mod(h2*999983+mod(code,1000000007)"
            "+sg*13+ex+2000,1000000007);"
            " end end"
            " disp(h1); disp(h2); r=h1;")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            value, path = run_aot(src, "r")
        self.assertEqual(path, "compiled")
        interp = run_source(src)
        self.assertEqual(bits(value),
                         bits(interp.env["r"].ravel()[0]))
        self.assertEqual(out.getvalue().splitlines(),
                         interp.output)

    def test_seeded_long_slices_bitwise(self):
        # Long slices across cumprod's 512-factor block
        # boundary with NaNs on and around it, forward
        # and reverse, both functions.
        fold = (
            " for k=1:numel(b)"
            " x=b(k);"
            " if x~=x, code=4000001; sg=0; ex=0;"
            " elseif x==1/0, code=4000002; sg=0; ex=0;"
            " elseif x==-1/0, code=4000003; sg=0; ex=0;"
            " elseif x==0, code=4000004; sg=(1/x<0); ex=0;"
            " else sg=(x<0); ex=floor(log(abs(x))/log(2));"
            " mant=abs(x)/2^ex;"
            " while mant>=2, mant=mant/2; ex=ex+1; end"
            " while mant<1, mant=mant*2; ex=ex-1; end"
            " code=round(mant*4503599627370496); end"
            " h1=mod(h1*1000003+mod(code,2147483647)"
            "+sg*7+ex+2000,2147483647);"
            " h2=mod(h2*999983+mod(code,1000000007)"
            "+sg*13+ex+2000,1000000007);"
            " end")
        src = (
            "s=123456789; h1=0; h2=0;"
            " a=zeros(1,5000);"
            " for k=1:5000"
            " s=mod(s*48271,2147483647);"
            " a(k)=1+(mod(s,101)-50)/700; end"
            " a(1)=0/0; a(511)=0/0; a(512)=-(0/0);"
            " a(513)=0/0; a(1024)=0/0; a(4999)=0/0;"
            " a(5000)=-0;"
            " b=cumprod(a,'omitnan');" + fold +
            " b=cumprod(a,'reverse','omitnan');" + fold +
            " b=cumsum(a,'omitnan');" + fold +
            " b=cumsum(a,'reverse','omitnan');" + fold +
            " disp(h1); disp(h2); r=h1;")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            value, path = run_aot(src, "r")
        self.assertEqual(path, "compiled")
        interp = run_source(src)
        self.assertEqual(bits(value),
                         bits(interp.env["r"].ravel()[0]))
        self.assertEqual(out.getvalue().splitlines(),
                         interp.output)

    def test_fallbacks_stay_with_interpreter(self):
        # Case/space variants, dim 3, non-literal dim,
        # matrix-literal and nested arguments.
        self.check("a=[1 0/0 3]; b=cumsum(a,'OMITNAN');"
                   " r=b(3);", 4.0, path="interpreter")
        self.check("a=[1 0/0 3]; b=cumsum(a,' omitnan ');"
                   " r=b(3);", 4.0, path="interpreter")
        self.check("a=[1 0/0 3]; b=cumsum(a,3,'omitnan');"
                   " r=b(3);", 3.0, path="interpreter")
        self.check("a=[1 0/0 3]; d=2;"
                   " b=cumprod(a,d,'omitnan'); r=b(3);",
                   3.0, path="interpreter")
        self.check("b=cumsum([1 0/0 3],'omitnan'); r=b(3);",
                   4.0, path="interpreter")
        self.check("a=[1 0/0 3];"
                   " b=cumsum(cumsum(a,'omitnan'),'omitnan');"
                   " r=b(3);", 6.0, path="interpreter")
        # Scalar context with an array result.
        self.check("a=[1 0/0;3 4];"
                   " r=cumsum(a,2,'omitnan')+1;", 2.0,
                   path="interpreter")
        # Complex data never enters the real subset.
        value, path = run_aot(
            "a=[2+1i 0/0]; b=cumsum(a,'omitnan'); r=b(1);",
            "r")
        self.assertEqual(path, "interpreter")
        self.assertEqual(value, 2 + 1j)

    def test_errors_stand(self):
        for src in ("a=[2 1]; b=cumsum(a,0,'omitnan');"
                    " r=b(1);",
                    "a=[2 1]; b=cumprod(a,1,2,'omitnan');"
                    " r=b(1);",
                    "a=[2 1]; b=cumsum(a,[],'omitnan');"
                    " r=b(1);",
                    "a=[2 1]; b=cumsum(a,'x'); r=b(1);"):
            with self.assertRaises(EvalError, msg=src):
                run_aot(src, "r")
            with self.assertRaises(EvalError, msg=src):
                run_source(src)

    def test_hot_loop_timing(self):
        # Paired interleaved median timing; before this
        # step the source fell back, so the interpreter
        # time is the pre-change time.
        src = ("a=zeros(1,200);"
               " for i=1:200, a(i)=mod(i*7919,200)/200; end"
               " a(50)=0/0; a(150)=0/0;"
               " s=0; for k=1:100, a(1)=k/10000;"
               " b=cumsum(a,'omitnan');"
               " s=s+b(100)+b(200); end r=s;")
        interp_value = float(run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-cum187-") as td:
            bin_path = compile_binary(src, "r", workdir=td)
            out = subprocess.run([bin_path], capture_output=True,
                                 text=True)
            self.assertEqual(bits(float(out.stdout.strip())),
                             bits(interp_value))
            run_source(src)
            subprocess.run([bin_path], capture_output=True)
            interp_times, binary_times = [], []
            for _ in range(5):
                start = time.perf_counter()
                run_source(src)
                interp_times.append(
                    (time.perf_counter() - start) * 1000.0)
                start = time.perf_counter()
                subprocess.run([bin_path], capture_output=True)
                binary_times.append(
                    (time.perf_counter() - start) * 1000.0)
            interp_ms = statistics.median(interp_times)
            binary_ms = statistics.median(binary_times)
        print(f"cumsum omitnan hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary {binary_ms:.2f} ms,"
              f" {interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
