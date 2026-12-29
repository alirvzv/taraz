#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for unique in the AOT subset (Plan-2
step 243).

unique was the next uncompiled simple family:
before this step `a=[9 2 9 5]; b=unique(a);
r=b(1);` and its [C, ia, ic] kin all fell back to
the interpreter. Now b = unique(a[, 'sorted' /
'stable'][, 'first' / 'last']),
[C, ia, ic] = unique(...) (one to three targets,
'~' discarding), and the scalar-source forms
compile; the name in a scalar context compiles
only when the result is 1-by-1.

Semantics are the interpreter's _unique_builtin,
probed before implementation and replicated
exactly: elements run column-major, a matrix
giving a column C and a row vector a row C, the
empty shapes as the interpreter has them (0-by-0
stays 0-by-0, 1-by-0 stays 1-by-0, any other
empty is 0-by-1), ia and ic always columns.
'sorted' (the default) orders ascending with
every NaN distinct and last in appearance order,
'stable' keeps first-appearance order, +0 and
-0 are one group whose value and ia come from
the 'first' (default) or 'last' occurrence, bit
for bit, NaN payload and Inf included. 'rows',
'legacy', TreatMissingAsDistinct, case/space
flag variants, a doubled or conflicting flag
(the interpreter's error), a matrix-literal or
nested argument, and complex input stay with the
interpreter.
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
from mr import run_source

CC = shutil.which("cc") or shutil.which("gcc") \
    or shutil.which("clang")


def bits(x):
    return struct.pack(">d", float(x)).hex()


@unittest.skipUnless(CC, "no C compiler on this machine")
class TestAotUnique243(unittest.TestCase):
    def check(self, src, expected=None, path="compiled"):
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        interp = float(run_source(src).env["r"].ravel()[0])
        # Bitwise, not closeness: unique copies its
        # picked elements bit for bit in both paths.
        # One exception, pre-existing and not this
        # step's: a NaN created by 0/0 is negative
        # in compiled code and positive in the
        # interpreter, and the copy preserves
        # whichever sign it was handed, so a NaN
        # result checks as NaN unless expected is a
        # NaN, whose sign must then match bitwise
        # (pinned relative to a compiled seed below).
        if math.isnan(interp):
            self.assertTrue(math.isnan(value), src)
            if expected is not None and math.isnan(expected):
                self.assertEqual(bits(value), bits(expected),
                                 src)
            return
        self.assertEqual(bits(value), bits(interp), src)
        if expected is not None:
            self.assertEqual(bits(value), bits(expected), src)

    def test_vector_matrix_and_multi_output(self):
        # Row vector: C is a row, sorted ascending.
        self.check("a=[9 2 9 5]; b=unique(a);"
                   " r=size(b,1)*10000+size(b,2)*1000"
                   "+b(1)*100+b(2)*10+b(3);", 13259.0)
        # Column vector: C is a column.
        self.check("a=[9;2;9;5]; b=unique(a);"
                   " r=size(b,1)*10000+size(b,2)*1000"
                   "+b(1)*100+b(2)*10+b(3);", 31259.0)
        # Matrix: column-major flattening, C a
        # column, ia the linear indices, ic a
        # column mapping A(:) = C(ic).
        self.check("a=[9 2;9 5]; [C,ia,ic]=unique(a);"
                   " r=C(1)*100000+C(2)*10000+C(3)*1000"
                   "+ia(1)*100+ia(2)*10+ia(3);", 259341.0)
        self.check("a=[9 2;9 5]; [C,ia,ic]=unique(a);"
                   " r=ic(1)*1000+ic(2)*100+ic(3)*10+ic(4)"
                   "+size(ic,1)*10000+size(ic,2)*100000;",
                   143312.0)
        # ia and ic are columns even for a row
        # source.
        self.check("a=[9 2 9 5]; [C,ia,ic]=unique(a);"
                   " r=size(C,1)*100000+size(C,2)*10000"
                   "+size(ia,1)*1000+size(ia,2)*100"
                   "+size(ic,1)*10+size(ic,2);", 133141.0)
        # One and two targets, '~' discards.
        self.check("a=[2 1 2]; [C]=unique(a); r=C(2);", 2.0)
        self.check("a=[2 1 2]; [C,ia]=unique(a);"
                   " r=C(1)*10+ia(1);", 12.0)
        self.check("a=[2 1 2]; [~,ia,ic]=unique(a);"
                   " r=ia(1)*10+ic(1);", 22.0)
        self.check("a=[2 1 2]; [C,~,~]=unique(a);"
                   " r=C(1)*10+C(2);", 12.0)
        # Already unique, all duplicates, one
        # element.
        self.check("a=[3 1 2]; b=unique(a);"
                   " r=b(1)*100+b(2)*10+b(3);", 123.0)
        self.check("a=[7 7 7]; [C,ia,ic]=unique(a);"
                   " r=numel(C)*100+ia(1)*10+ic(3);", 111.0)
        self.check("a=[5]; [C,ia,ic]=unique(a);"
                   " r=C(1)*100+ia(1)*10+ic(1);", 511.0)
        # The source array is never modified.
        self.check("a=[3 1 3]; b=unique(a);"
                   " r=b(1)*10+a(1);", 13.0)
        # In place, single and multi output; a
        # repeated target keeps the later output.
        self.check("a=[3 1 3]; a=unique(a);"
                   " r=a(1)*10+a(2);", 13.0)
        self.check("a=[3 1 3]; [a,ia,ic]=unique(a);"
                   " r=a(1)*100+ia(2)*10+ic(3);", 112.0)
        self.check("a=[3 1 3]; [b,b,ic]=unique(a);"
                   " r=b(1)*10+b(2);", 21.0)
        self.check("a=[3 1 3]; [b,ia,b]=unique(a);"
                   " r=b(1)*100+b(2)*10+b(3);", 212.0)
        # Reassignment in a hot loop.
        self.check("a=[5 3 5 1]; s=0;"
                   " for k=1:50, b=unique(a);"
                   " s=s+b(1)+numel(b); end r=s;", 200.0)
        # disp of the array result.
        src = "a=[9 2 9 5]; b=unique(a); disp(b);" \
              " r=b(1);"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            value, path = run_aot(src, "r")
        self.assertEqual(path, "compiled")
        self.assertEqual(bits(value), bits(2.0))
        self.assertEqual(out.getvalue().splitlines(),
                         "\n".join(run_source(src).output)
                         .splitlines())

    def test_order_and_occurrence_flags(self):
        # 'stable' keeps first-appearance order,
        # 'sorted' is the default, either flag in
        # either position.
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'stable');"
                   " r=C(1)*100000+C(2)*10000+C(3)*1000"
                   "+ia(1)*100+ia(2)*10+ia(3);", 925124.0)
        self.check("a=[9 2 9 5]; b=unique(a,'sorted');"
                   " r=b(1)*100+b(2)*10+b(3);", 259.0)
        # 'last' picks the last occurrence for ia;
        # 'first' is the default.
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'last');"
                   " r=ia(1)*100+ia(2)*10+ia(3);", 243.0)
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'first');"
                   " r=ia(1)*100+ia(2)*10+ia(3);", 241.0)
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'stable','last');"
                   " r=C(1)*1000+ia(1)*100+ic(1)*10"
                   "+size(ic,1);", 9314.0)
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'last','stable');"
                   " r=C(1)*1000+ia(1)*100+ic(1)*10"
                   "+size(ic,1);", 9314.0)
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'sorted','first');"
                   " r=ia(1)*100+ia(2)*10+ia(3);", 241.0)

    def test_scalar_forms(self):
        # Scalar context on an array: only a 1-by-1
        # result (one distinct value) compiles.
        self.check("a=[2 2]; r=unique(a)+1;", 3.0)
        self.check("a=[-0 0]; r=1/unique(a);", -math.inf)
        self.check("a=[0 -0]; r=1/unique(a,'last');",
                   -math.inf)
        # Scalar source: the one element itself,
        # ia and ic 1, signed zero included.
        self.check("x=-5; b=unique(x); r=b(1);", -5.0)
        self.check("x=-5; b=unique(x,'stable','last');"
                   " r=b(1);", -5.0)
        self.check("x=-0; [C,ia,ic]=unique(x);"
                   " r=1/C(1)+ia(1)+ic(1);", -math.inf)
        self.check("x=1e308; b=unique(x); r=b(1);", 1e308)
        self.check("x=5; r=unique(x)+1;", 6.0)
        # A copied NaN keeps its own sign (pinned
        # relative to the compiled seed: the
        # interpreter's 0/0 NaN has the other sign).
        # Two NaNs are two distinct entries.
        for seed, done in (
                ("a=[-(0/0) 1]; r=a(1);",
                 "a=[-(0/0) 1]; b=unique(a); r=b(2);"),
                ("a=[1;-(0/0)]; r=a(2);",
                 "a=[1;-(0/0)]; b=unique(a,'stable');"
                 " r=b(2);"),
                ("x=-(0/0); r=x;",
                 "x=-(0/0); b=unique(x); r=b(1);")):
            seed_v, seed_p = run_aot(seed, "r")
            done_v, done_p = run_aot(done, "r")
            self.assertEqual((seed_p, done_p),
                             ("compiled", "compiled"))
            self.assertEqual(bits(done_v), bits(seed_v), done)

    def test_nan_inf_signed_zero(self):
        # +0 and -0 are one group; the value is the
        # picked occurrence's zero, bit for bit.
        self.check("a=[-0 0 -0 0]; [C,ia,ic]=unique(a);"
                   " r=1/C(1);", -math.inf)
        self.check("a=[0 -0]; [C,ia,ic]=unique(a);"
                   " r=1/C(1)+ia(1);", math.inf)
        self.check("a=[0 -0]; [C,ia,ic]="
                   "unique(a,'last'); r=1/C(1);",
                   -math.inf)
        self.check("a=[-0 0]; b=unique(a,'stable','last');"
                   " r=1/b(1);", math.inf)
        # Every NaN is distinct, sorted last in
        # appearance order; ia/ic name each one.
        self.check("a=[0/0 1 0/0 2]; [C,ia,ic]=unique(a);"
                   " r=numel(C)*10000+C(1)*1000+C(2)*100"
                   "+ia(3)*10+ia(4);", 41213.0)
        self.check("a=[0/0 1 0/0 2]; [C,ia,ic]=unique(a);"
                   " r=ic(1)*1000+ic(2)*100+ic(3)*10+ic(4);",
                   3142.0)
        self.check("a=[0/0 1 0/0 2];"
                   " [C,ia,ic]=unique(a,'stable');"
                   " r=ia(1)*1000+ia(2)*100+ia(3)*10+ia(4);",
                   1234.0)
        # Inf duplicates merge, signs kept; the
        # subnormal keeps its magnitude.
        self.check("a=[1/0 -1/0 1/0]; [C,ia,ic]=unique(a);"
                   " r=numel(C)*10+ia(1);", 22.0)
        self.check("a=[5e-324 0 5e-324]; b=unique(a);"
                   " r=b(2);", 5e-324)
        self.check("a=[1e308 -1e308 1e308]; b=unique(a);"
                   " r=b(2);", 1e308)

    def test_empty_shapes(self):
        # C's empty shape, ia and ic 0-by-1, every
        # empty shape, every flag combination.
        forms = ("unique(a)", "unique(a,'stable')",
                 "unique(a,'sorted','last')")
        for shape in ("zeros(0,3)", "zeros(3,0)",
                      "zeros(0,0)", "zeros(1,0)",
                      "zeros(0,1)"):
            for form in forms:
                src = (f"a={shape}; [C,ia,ic]={form};"
                       " r=size(C,1)*100000+size(C,2)*10000"
                       "+size(ia,1)*1000+size(ia,2)*100"
                       "+size(ic,1)*10+size(ic,2);")
                self.check(src)

    def test_seeded_batch_bitwise(self):
        # 4000 seeded cases in one compiled program:
        # shapes cycle through row/column/matrix
        # extents (1-by-1 included), the form cycles
        # eight flag spellings. Values are v*2^e
        # with v in -4..4, so duplicates abound;
        # Inf/-Inf/NaN/-(NaN)/-0/0 injected. The
        # shapes and every element of C, ia and ic
        # are folded into two modular hashes by an
        # exact code: sign, exponent and the 53-bit
        # significand extracted by exact
        # power-of-two scaling, so a one-position or
        # one-bit difference anywhere in the 4000
        # results changes the hash. Equal hashes and
        # equal disp output against the interpreter.
        # (The NaN code is sign-blind; the copied
        # NaN's sign is pinned bitwise above.)
        def fold(var):
            return (
                f" h1=mod(h1*1000003+size({var},1)*100"
                f"+size({var},2),2147483647);"
                f" h2=mod(h2*999983+size({var},1)*100"
                f"+size({var},2),1000000007);"
                f" for k=1:numel({var})"
                f" x={var}(k);"
                " if x~=x, code=4000001; sg=0; ex=0;"
                " elseif x==1/0, code=4000002; sg=0; ex=0;"
                " elseif x==-1/0, code=4000003; sg=0; ex=0;"
                " elseif x==0, code=4000004;"
                " sg=(1/x<0); ex=0;"
                " else sg=(x<0);"
                " ex=floor(log(abs(x))/log(2));"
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
            " d=mod(c,8);"
            " if d==0, [b,ia,ic]=unique(a);"
            " elseif d==1, [b,ia,ic]=unique(a,'sorted');"
            " elseif d==2, [b,ia,ic]=unique(a,'stable');"
            " elseif d==3, [b,ia,ic]=unique(a,'first');"
            " elseif d==4, [b,ia,ic]=unique(a,'last');"
            " elseif d==5, [b,ia,ic]="
            "unique(a,'sorted','last');"
            " elseif d==6, [b,ia,ic]="
            "unique(a,'stable','last');"
            " else [b,ia,ic]=unique(a,'last','stable');"
            " end"
            + fold("b") + fold("ia") + fold("ic")
            + " end"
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

    def test_shadowing_keeps_interpreter_meaning(self):
        # A user function named unique is the local
        # function, in both paths; an array named
        # unique is indexing.
        self.check("r=unique(3);\nfunction y=unique(x)\n"
                   " y=x+10;\nend\n", 13.0)
        self.check("unique=[7 8]; r=unique(2);", 8.0)
        # Inside a user function, on a local array.
        self.check("r=f(3);\nfunction y=f(x)\n"
                   " a=[x 1 x]; b=unique(a);"
                   " y=b(1)*10+b(2);\nend\n", 13.0)

    def test_fallbacks_stay_with_interpreter(self):
        # 'rows' and 'legacy' stay with the
        # interpreter, shapes included.
        self.check("a=[1 2;1 2;3 4]; [C,ia,ic]="
                   "unique(a,'rows'); r=C(2)*10+ia(2);",
                   33.0, path="interpreter")
        self.check("a=[9 2 9 5]; [C,ia,ic]="
                   "unique(a,'legacy');"
                   " r=size(ia,1)*10+size(ia,2);",
                   13.0, path="interpreter")
        # TreatMissingAsDistinct merges the NaNs.
        self.check("a=[0/0 1 0/0]; [C,ia,ic]=unique(a,"
                   "'TreatMissingAsDistinct',false);"
                   " r=numel(C);", 2.0, path="interpreter")
        # Case/space flag variants: step 1030 (D5) made the
        # interpreter's flag names exact, so these raise in
        # both paths, as in MATLAB.
        for src in ("a=[2 1 2]; b=unique(a,'STABLE');"
                    " r=b(1);",
                    "a=[2 1 2]; b=unique(a,' stable ');"
                    " r=b(1);"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        # A matrix-literal or nested argument is not
        # an array variable.
        self.check("b=unique([1 2 1]); r=b(1);", 1.0,
                   path="interpreter")
        self.check("a=[2 1 2]; b=unique(sort(a)); r=b(1);",
                   1.0, path="interpreter")
        # Scalar context with an array result:
        # runtime fallback, the interpreter's array
        # stands.
        self.check("a=[1 2]; r=unique(a)+1;", 2.0,
                   path="interpreter")
        # Complex data never enters the real subset.
        value, path = run_aot(
            "a=[3+4i 0]; b=unique(a); r=b(1);", "r")
        self.assertEqual(path, "interpreter")
        self.assertEqual(value, run_source(
            "a=[3+4i 0]; b=unique(a); r=b(1);"
        ).env["r"].ravel()[0])

    def test_errors_stand(self):
        # No argument, a non-string or unknown flag,
        # a doubled or conflicting flag, and a
        # fourth output are interpreter errors; the
        # compiled path must fall back and reproduce
        # them, never answer silently.
        for src in ("b=unique(); r=1;",
                    "a=[1 2 1]; b=unique(a,1); r=b(1);",
                    "a=[1 2 1]; b=unique(a,'bogus'); r=b(1);",
                    "a=[1 2 1]; b=unique(a,'stable',"
                    "'stable'); r=b(1);",
                    "a=[1 2 1]; b=unique(a,'stable',"
                    "'sorted'); r=b(1);",
                    "a=[1 2 1]; b=unique(a,'first','last');"
                    " r=b(1);",
                    "a=[1 2 1]; [C,ia,ic,extra]=unique(a);"
                    " r=C(1);"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)

    def test_hot_loop_timing(self):
        # Paired interleaved median timing,
        # interpreter vs binary, same source; exact
        # agreement first, then the medians. Before
        # this step the source fell back, so the
        # interpreter time is the pre-change time.
        src = ("a=zeros(20,30);"
               " for i=1:600, a(i)=mod(i*7919,500)/1000;"
               " end"
               " s=0; for k=1:500, a(1)=k/10000;"
               " [b,ia,ic]=unique(a);"
               " s=s+b(1)+ia(1)+ic(600); end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-unique243-") as td:
            bin_path = compile_binary(src, "r", workdir=td)
            out = subprocess.run([bin_path],
                                 capture_output=True,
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
                subprocess.run([bin_path],
                               capture_output=True)
                binary_times.append(
                    (time.perf_counter() - start) * 1000.0)
            interp_ms = statistics.median(interp_times)
            binary_ms = statistics.median(binary_times)
        print(f"unique hot loop: interpreter {interp_ms:.1f} ms,"
              f" binary {binary_ms:.2f} ms,"
              f" {interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
