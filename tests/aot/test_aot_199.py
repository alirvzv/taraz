#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for movmin/movmax in the AOT subset
(Plan-2 step 199).

Before this step `a=[1 2 3]; b=movmin(a,3);`
fell back to the interpreter (probed: path
"interpreter", r=1; movmax likewise): movmean/movsum
compiled in step 191 and movstd/movvar in step 195
but no extreme form did. Now movmin/movmax with a
literal fixed window -- scalar k or [kb kf] -- an
optional literal dim 1 or 2 and an exact
'omitnan'/'includenan' flag in any order after the
window compile, assignment and scalar forms alike.
There is no weight: movmin(a,k,1) is dim 1 and
movmin(a,k,2) is dim 2, as the interpreter's
_mov_builtin has it.

Semantics are the interpreter's _mov_stat with
shrink endpoints, probed before implementation and
replicated exactly: NaN is omitted by DEFAULT
(_MOV_OMIT_DEFAULT, unlike movmean/movstd),
'omitnan' says so outright and a repeated flag is
its no-op, 'includenan' poisons every window
holding a NaN with the canonical positive NaN
whatever the NaN's sign, and an all-NaN omitted
window is that same canonical NaN. The extreme is
the first counted element in window order unless a
later one is strictly smaller (movmin) or larger
(movmax), so a tie keeps the first element: a
+0/-0 pair keeps the first zero's sign in either
order and either function, and a scalar
movmin(x,k,...) / movmax(x,k,...) is x itself, -0
and Inf included, except a NaN x is the canonical
NaN. 'Endpoints', 'SamplePoints', 'omitmissing',
case variants, dim >= 3, a non-literal
window/dimension, a window wider than 1000001, a
matrix-literal or nested argument and complex
input stay with the interpreter; mixed 'omitnan' +
'includenan' and a doubled dimension keep their
errors.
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
class TestAotMov199(unittest.TestCase):
    def check(self, src, expected=None, path="compiled"):
        # Bitwise, NaN sign included: the canonical
        # poison/all-NaN NaN and the first zero's sign
        # are part of the semantics pinned here.
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        interp = float(run_source(src).env["r"].ravel()[0])
        self.assertEqual(bits(value), bits(interp), src)
        if expected is not None:
            self.assertEqual(bits(value), bits(expected), src)

    def test_movmin_forms(self):
        self.check("a=[4 8 6 -1 -2 -3 3]; b=movmin(a,3);"
                   " r=b(2)*100+b(5)*10+b(7);", 4 * 100 - 30 - 3)
        # Even k centres on the element and its
        # predecessor; shrink ends are one-element
        # windows.
        self.check("a=[3 1 4 2]; b=movmin(a,2);"
                   " r=b(1)*1000+b(2)*100+b(3)*10+b(4);",
                   3112.0)
        # [kb kf] pair, [k] one-element, [0 0] identity
        # window, column pair.
        self.check("a=[3 1 4 2]; b=movmin(a,[0 2]);"
                   " r=b(1)*10+b(4);", 12.0)
        self.check("a=[3 1 4 2]; b=movmin(a,[3]); r=b(2);",
                   1.0)
        self.check("a=[3 1 4 2]; b=movmin(a,[0 0]);"
                   " r=b(3);", 4.0)
        self.check("a=[3 1 4 2]; b=movmin(a,[0;2]);"
                   " r=b(1);", 1.0)
        # Matrix: default dim 1, dim 2, flag before dim.
        self.check("a=[1 4;3 2]; b=movmin(a,3);"
                   " r=b(2)*10+b(4);", 12.0)
        self.check("a=[1 4;3 2]; b=movmin(a,3,2);"
                   " r=b(3)*10+b(4);", 12.0)
        # b(3) is row 1, column 2: its dim-2 window
        # [1 NaN] omits the NaN by default.
        self.check("a=[1 0/0;3 4];"
                   " b=movmin(a,3,'includenan',2); r=b(3);",
                   math.nan)
        self.check("a=[1 0/0;3 4]; b=movmin(a,3,2);"
                   " r=b(3);", 1.0)
        # Window wider than the slice shrinks to it.
        self.check("a=[1 4;3 2]; b=movmin(a,100); r=b(2);",
                   1.0)
        self.check("a=[3 1 2]; b=movmin(a,1000001);"
                   " r=b(2);", 1.0)
        # In place: windows read the original series.
        self.check("a=[5 1 4 2 3]; a=movmin(a,3);"
                   " r=a(2)*10+a(4);", 12.0)
        self.check("a=[1 4;3 2]; a=movmin(a,3,2);"
                   " r=a(3)*10+a(4);", 12.0)

    def test_movmax_forms(self):
        self.check("a=[4 8 6 -1]; b=movmax(a,3); r=b(2);",
                   8.0)
        self.check("a=[3 1 4 2]; b=movmax(a,2);"
                   " r=b(1)*1000+b(2)*100+b(3)*10+b(4);",
                   3344.0)
        self.check("a=[3 1 4 2]; b=movmax(a,[1 0]);"
                   " r=b(4);", 4.0)
        self.check("a=[1 4;3 2]; b=movmax(a,3,1);"
                   " r=b(2)*10+b(4);", 34.0)
        self.check("a=[5 1 4 2 3]; a=movmax(a,3); r=a(3);",
                   4.0)

    def test_nan_inf_ties_and_signed_zero(self):
        # Omitted by default, either NaN sign, both
        # functions: the extreme of the counted rest.
        self.check("a=[4 -(0/0) 6]; b=movmin(a,3); r=b(2);",
                   4.0)
        self.check("a=[4 0/0 6]; b=movmax(a,3); r=b(2);",
                   6.0)
        # 'omitnan' outright; repeated flag is a no-op.
        self.check("a=[4 0/0 6];"
                   " b=movmin(a,3,'omitnan','omitnan');"
                   " r=b(2);", 4.0)
        # 'includenan' poisons with the canonical
        # positive NaN, bits pinned by check().
        self.check("a=[4 -(0/0) 6];"
                   " b=movmin(a,3,'includenan'); r=b(2);",
                   math.nan)
        self.check("a=[4 -(0/0) 6];"
                   " b=movmax(a,3,'includenan'); r=b(1);",
                   math.nan)
        self.check("a=[4 0/0 6 7 8];"
                   " b=movmin(a,3,'includenan'); r=b(5);",
                   7.0)
        # All-NaN window, default or 'omitnan':
        # canonical positive NaN for both.
        self.check("a=[-(0/0) -(0/0)]; b=movmin(a,3);"
                   " r=b(1);", math.nan)
        self.check("a=[0/0 0/0];"
                   " b=movmax(a,3,'omitnan'); r=b(1);",
                   math.nan)
        # Inf is an ordinary extreme.
        self.check("a=[1/0 1]; b=movmin(a,2); r=b(2);", 1.0)
        self.check("a=[1/0 -1/0]; b=movmax(a,2); r=b(2);",
                   math.inf)
        self.check("a=[-1/0 1]; b=movmin(a,3); r=b(1);",
                   -math.inf)
        self.check("a=[1/0 1/0 1]; b=movmax(a,3); r=b(2);",
                   math.inf)
        # A tie keeps the first element in window
        # order: the first zero's sign survives, in
        # either order, either function, and across a
        # [kb kf] reach. 1/r reads the sign back.
        self.check("a=[-0 0]; b=movmin(a,2); r=1/b(2);",
                   -math.inf)
        self.check("a=[0 -0]; b=movmin(a,2); r=1/b(2);",
                   math.inf)
        self.check("a=[-0 0]; b=movmax(a,2); r=1/b(2);",
                   -math.inf)
        self.check("a=[0 -0]; b=movmax(a,2); r=1/b(2);",
                   math.inf)
        self.check("a=[0 -0 5]; b=movmin(a,[0 2]);"
                   " r=1/b(1);", math.inf)
        self.check("a=[5 -0 0]; b=movmin(a,[2 0]);"
                   " r=1/b(3);", -math.inf)
        # A later strictly smaller/larger element
        # still wins over an earlier zero.
        self.check("a=[-0 -1]; b=movmin(a,2); r=b(2);",
                   -1.0)
        self.check("a=[-0 1]; b=movmax(a,2); r=b(2);", 1.0)

    def test_scalar_forms(self):
        # Assignment from a scalar: x itself, -0 and
        # Inf included; a NaN is the canonical NaN
        # under either flag.
        self.check("x=5; b=movmin(x,3); r=b(1);", 5.0)
        self.check("x=-0; b=movmax(x,3); r=1/b(1);",
                   -math.inf)
        self.check("x=1/0; b=movmin(x,3); r=b(1);",
                   math.inf)
        self.check("x=-(0/0); b=movmin(x,3); r=b(1);",
                   math.nan)
        self.check("x=0/0; b=movmax(x,3,'includenan');"
                   " r=b(1);", math.nan)
        # Scalar context: 1-by-1 array, and a scalar
        # inside an expression.
        self.check("a=[5]; r=movmin(a,3)+1;", 6.0)
        self.check("a=[-(0/0)]; r=movmax(a,3)+0;", math.nan)
        self.check("x=-0; r=1/movmin(x,3);", -math.inf)
        self.check("x=-1/0; r=movmax(x,3)+0;", -math.inf)

    def test_empty_shapes(self):
        for shape in ("zeros(0,3)", "zeros(3,0)",
                      "zeros(0,0)", "zeros(1,0)",
                      "zeros(0,1)"):
            for form in ("movmin(a,3)",
                         "movmin(a,3,2,'includenan')",
                         "movmax(a,[2 1],1)",
                         "movmax(a,2)"):
                src = (f"a={shape}; b={form};"
                       " r=numel(b)+size(b,1)*10+size(b,2);")
                expected = float(run_source(src)
                                 .env["r"].ravel()[0])
                self.check(src, expected)

    def test_seeded_batch_bitwise(self):
        # 4000 seeded cases in one compiled program,
        # forms cycling movmin/movmax x windows
        # 1/2/3/9/21/[2 0]/[0 3]/[0 0] x dims
        # default/1/2 x default-omit/omitnan/
        # includenan, in place included; Inf/-Inf/
        # NaN/-(NaN)/-0/0 injected and the small value
        # range makes ties (signed-zero ties included)
        # frequent. Every result element folded into
        # two modular hashes by exact sign/exponent/
        # significand code (as test_aot_195, the zero
        # sign folded in); equal hashes and disp output
        # against the interpreter. NaN code is
        # sign-blind here; NaN signs pinned above.
        src = (
            "s=987654321; h1=0; h2=0;"
            " for c=1:4000"
            " nr=1+mod(c,5); nc=1+mod(c*7,6);"
            " a=zeros(nr,nc);"
            " for k=1:nr*nc"
            " s=mod(s*48271,2147483647);"
            " v=mod(s,9)-4; t=mod(s,89);"
            " e=mod(s,61)-30;"
            " x=v*2^e;"
            " if t==0, x=1/0; elseif t==1, x=-1/0;"
            " elseif t==2, x=0/0; elseif t==3, x=-(0/0);"
            " elseif t==4, x=-0; elseif t==5, x=0; end"
            " a(k)=x; end"
            " d=mod(c,16);"
            " if d==0, b=movmin(a,3);"
            " elseif d==1, b=movmax(a,2,1);"
            " elseif d==2, b=movmin(a,9,2,'includenan');"
            " elseif d==3, b=movmax(a,3);"
            " elseif d==4, b=movmin(a,[2 0],2);"
            " elseif d==5, b=movmax(a,[0 3],1,'omitnan');"
            " elseif d==6, b=movmin(a,21,'includenan');"
            " elseif d==7, b=movmax(a,1);"
            " elseif d==8, b=movmin(a,[4 4],2);"
            " elseif d==9, b=movmax(a,9,1,'includenan');"
            " elseif d==10, b=movmin(a,5,'omitnan',2);"
            " elseif d==11, b=movmax(a,5,'includenan');"
            " elseif d==12, a=movmin(a,3); b=a;"
            " elseif d==13, a=movmax(a,3,2,'includenan');"
            " b=a;"
            " elseif d==14, b=movmin(a,[0 0]);"
            " else b=movmax(a,2,1); end"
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

    def test_seeded_wide_windows_bitwise(self):
        # Windows wider than the data and long reaches
        # in each direction, both functions, flags and
        # dimensions, NaN/-0 planted: the shrink and
        # first-tie witness at width.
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
            " a=zeros(1,300);"
            " for k=1:300"
            " s=mod(s*48271,2147483647);"
            " a(k)=(mod(s,17)-8)*2^(mod(s,161)-80); end"
            " a(7)=0/0; a(150)=-(0/0); a(299)=-0;"
            " a(151)=0;"
            " b=movmin(a,128);" + fold +
            " b=movmax(a,129,'includenan');" + fold +
            " b=movmin(a,200,'omitnan');" + fold +
            " b=movmax(a,[0 150]);" + fold +
            " b=movmin(a,[150 0],2,'includenan');" + fold +
            " b=movmax(a,1000);" + fold +
            " m=zeros(40,40);"
            " for k=1:1600"
            " s=mod(s*48271,2147483647);"
            " m(k)=(mod(s,13)-6)*2^(mod(s,121)-60); end"
            " b=movmin(m,37,1);" + fold +
            " b=movmax(m,37,2);" + fold +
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
        # Endpoints in every form, SamplePoints,
        # omitmissing, case variants, dim >= 3,
        # non-literal window/dimension, a window over
        # the cap, matrix-literal and nested arguments.
        self.check("a=[1 2 3];"
                   " b=movmin(a,3,'Endpoints','discard');"
                   " r=numel(b);", 1.0, path="interpreter")
        # 'fill' pads NaN for movmin/movmax too (step
        # 1015), dropped under their omit-by-default.
        self.check("a=[1 2 3];"
                   " b=movmin(a,3,'Endpoints','fill');"
                   " r=b(1);", 1.0, path="interpreter")
        self.check("a=[1 2 3];"
                   " b=movmax(a,3,'Endpoints','fill');"
                   " r=b(1);", 2.0, path="interpreter")
        self.check("a=[1 2 3];"
                   " b=movmin(a,3,'Endpoints',0); r=b(1);",
                   0.0, path="interpreter")
        self.check("a=[1 2 3];"
                   " b=movmin(a,3,'SamplePoints',[1 2 3]);"
                   " r=b(2);", 1.0, path="interpreter")
        self.check("a=[1 0/0 3];"
                   " b=movmin(a,3,'omitmissing'); r=b(2);",
                   1.0, path="interpreter")
        self.check("a=[1 0/0 3]; b=movmax(a,3,'OMITNAN');"
                   " r=b(2);", 3.0, path="interpreter")
        # dim 3 is a per-element window: the element
        # itself, signed NaN included.
        self.check("a=[1 2 3]; b=movmin(a,3,3); r=b(2);",
                   2.0, path="interpreter")
        self.check("a=[1 -(0/0) 3]; b=movmax(a,3,3);"
                   " r=b(2);", path="interpreter")
        self.check("a=[1 2 3]; k=3; b=movmin(a,k);"
                   " r=b(2);", 1.0, path="interpreter")
        self.check("a=[1 2;3 4]; d=2;"
                   " b=movmax(a,3,d); r=b(3);",
                   path="interpreter")
        self.check("a=[1 2 3]; b=movmin(a,1000002);"
                   " r=b(2);", 1.0, path="interpreter")
        self.check("b=movmin([1 2 3],3); r=b(2);", 1.0,
                   path="interpreter")
        self.check("a=[1 2 3];"
                   " b=movmin(movmax(a,3),3); r=b(2);",
                   path="interpreter")
        # Scalar context with an array result.
        self.check("a=[1 2 3]; r=movmin(a,3)+1;",
                   path="interpreter")
        # A user function of the same name keeps the
        # interpreter's meaning.
        self.check("function y=movmin(x,k)\n y=x+k;\nend\n"
                   "a=[1 2]; b=movmin(a,3); r=b(1);", 4.0,
                   path="interpreter")
        # An array of the same name indexes, compiled
        # as any array indexing is.
        self.check("movmin=[10 20 30]; r=movmin(2);",
                   20.0)
        # Complex data never enters the real subset
        # (magnitude ordering picks 2+1i itself here,
        # so the result stays complex).
        value, path = run_aot(
            "a=[2+1i 4]; b=movmin(a,3); r=b(1);", "r")
        self.assertEqual(path, "interpreter")
        self.assertEqual(
            value,
            run_source("a=[2+1i 4]; b=movmin(a,3);"
                       " r=b(1);").env["r"].ravel()[0])

    def test_errors_stand(self):
        for src in ("a=[1 2 3]; b=movmin(a,0); r=b(1);",
                    "a=[1 2 3]; b=movmin(a,2.5); r=b(1);",
                    "a=[1 2 3]; b=movmin(a,[-1 0]); r=b(1);",
                    "a=[1 2 3]; b=movmin(a); r=b(1);",
                    # No weight: 0 is the dim error, and
                    # 1 then 2 is a doubled dimension.
                    "a=[1 2 3]; b=movmin(a,3,0); r=b(1);",
                    "a=[1 2 3]; b=movmax(a,3,1,2); r=b(1);",
                    "a=[1 2 3]; b=movmin(a,3,[]); r=b(1);",
                    "a=[1 2 3];"
                    " b=movmin(a,3,'omitnan','includenan');"
                    " r=b(1);",
                    "a=[1 2 3]; b=movmax(a,3,'x'); r=b(1);"):
            with self.assertRaises(EvalError, msg=src):
                run_aot(src, "r")
            with self.assertRaises(EvalError, msg=src):
                run_source(src)

    def test_hot_loop_timing(self):
        # Paired interleaved median timing; before this
        # step the source fell back, so the interpreter
        # time is the pre-change time.
        src = ("a=zeros(1,500);"
               " for i=1:500, a(i)=mod(i*7919,500)/500; end"
               " s=0; for k=1:20, a(1)=k/10000;"
               " b=movmin(a,21);"
               " s=s+b(250)+b(500); end r=s;")
        interp_value = float(run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-mov199-") as td:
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
        print(f"movmin hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary {binary_ms:.2f} ms,"
              f" {interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
