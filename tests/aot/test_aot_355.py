#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for mov kin 'Endpoints' in the AOT subset
(step 355).

movmean/movsum gained 'Endpoints' in step 351; the
other mov kin (movstd/movvar step 195, movmin/
movmax 199, movmedian/movmad 203, movprod 207)
kept every 'Endpoints' form with the interpreter.
Now an exact 'Endpoints' pair -- 'shrink',
'discard', 'fill' or a real numeric fill literal
(unary sign included) -- compiles for all nine
mov functions, in any position after the window
(for movstd/movvar after the positional weight,
which only the argument immediately after the
window can be) beside dim and the nan flag, a
later pair overwriting an earlier one.

Semantics are the interpreter's _mov_builtin,
probed before implementation: 'discard' keeps only
wholly-inside windows and shortens the operating
dimension to max(extent-kb-kf, 0), empty shapes
included; 'fill' pads with NaN, poisoning the
window with the canonical NaN unless 'omitnan'
drops the padding -- movmin/movmax included since
step 1015 (before, their fill padding was +-Inf,
counted and never poisoning), so an all-NaN omitted
movmin window with padding is NaN and 'includenan'
poisons on the fill NaN at the endpoints too;
a numeric fill is counted in every statistic at
its padding positions in window order (movvar/
movstd mean, squared deviations and divisor;
movmin/movmax tie order, so a left -0 fill beats
a +0 element; movmedian/movmad sorted window,
zero-sign guard included; movprod factor, an Inf
fill switching its positions to the plain
product as a counted Inf element does). A scalar
source is the 1-by-1 case, except 'discard'
wider than the one element, which is the 0-by-1
(dim 1 or default) or 1-by-0 (dim 2) empty. In a
scalar context only a 1-by-1 result compiles
('discard' can shorten a longer single slice to
one). In place goes through the aside copy, the
recorded shape updated after a 'discard'. A
missing, unknown, case/space-variant, non-literal,
matrix or complex 'Endpoints' value,
'SamplePoints', mixed nan flags, a movstd/movvar
weight other than 0/1 and the two-output
[s, mu] = movstd(...) form stay with the
interpreter.
"""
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
class TestAotMovKinEndpoints355(unittest.TestCase):
    def check(self, src, expected=None, path="compiled"):
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        interp = float(run_source(src).env["r"].ravel()[0])
        if math.isnan(interp):
            self.assertTrue(math.isnan(value), src)
            return
        self.assertEqual(bits(value), bits(interp), src)
        if expected is not None:
            self.assertEqual(bits(value),
                             bits(expected), src)

    def test_assignment_forms(self):
        # movstd/movvar: discard, weight beside
        # Endpoints, fill poison / omitnan, numeric
        # fill counted in mean, ss and divisor.
        self.check("a=[1 2 3 4];"
                   " b=movstd(a,3,'Endpoints','discard');"
                   " r=size(b,2)*100+b(1)*10+b(2);",
                   211.0)
        self.check("a=[1 2 3 4];"
                   " b=movvar(a,3,1,'Endpoints',10);"
                   " r=b(1);", 16.22222222222222)
        self.check("a=[1 2 3 4];"
                   " b=movvar(a,3,'Endpoints','fill',"
                   "'omitnan'); r=b(1)*10+b(4);", 5.5)
        self.check("a=[1 2 3 4];"
                   " b=movstd(a,3,'Endpoints','fill');"
                   " r=(b(1)~=b(1))*10+b(2);", 11.0)
        # Endpoints first means no weight; a following
        # 1/2 after the pair is the dim.
        self.check("a=[1 2 3];"
                   " b=movstd(a,3,'Endpoints',1,2);"
                   " r=b(1);", 0.5773502691896257)
        # movmin/movmax: fill padding is NaN (step
        # 1015), dropped by default, poisoning under
        # includenan at the endpoints too.
        self.check("a=[1 0/0 3];"
                   " b=movmin(a,3,'Endpoints','fill');"
                   " r=b(1)*10+b(2)*10+b(3);", 23.0)
        self.check("a=[1 0/0 3];"
                   " b=movmin(a,3,'Endpoints','fill',"
                   "'includenan');"
                   " r=(b(2)~=b(2))*10+(b(1)~=b(1));",
                   11.0)
        self.check("a=[0/0 0/0];"
                   " b=movmin(a,3,'Endpoints','fill');"
                   " r=b(1);", math.nan)
        self.check("a=[0/0 0/0];"
                   " b=movmax(a,3,'Endpoints','fill');"
                   " r=b(1);", math.nan)
        self.check("a=[1 2 3 4];"
                   " b=movmax(a,3,'Endpoints',10);"
                   " r=b(1)*10+b(4);", 110.0)
        # Numeric fill tie order: a left +0 fill beats
        # a -0 element, a left -0 fill beats +0.
        self.check("a=[-0 1];"
                   " b=movmin(a,[1 0],'Endpoints',0);"
                   " r=1/b(1);", float("inf"))
        self.check("a=[0 1];"
                   " b=movmin(a,[1 0],'Endpoints',-0);"
                   " r=1/b(1);", float("-inf"))
        # movmedian/movmad: numeric fill in the
        # sorted window, fill omitnan drops padding.
        self.check("a=[1 2 3 4];"
                   " b=movmedian(a,3,'Endpoints',10);"
                   " r=b(1)*10+b(4);", 24.0)
        self.check("a=[1 2 3 4];"
                   " b=movmedian(a,3,'Endpoints','fill',"
                   "'omitnan'); r=b(1)*10+b(4);", 18.5)
        self.check("a=[1 2 3 4];"
                   " b=movmad(a,3,'Endpoints',10);"
                   " r=b(1)*10+b(2);", 11.0)
        # movprod: numeric fill factor, fill poison /
        # omitnan, an Inf fill switching its position
        # to the plain product (0 * Inf), scaled
        # overflow beside a numeric fill.
        self.check("a=[1 2 3 4];"
                   " b=movprod(a,3,'Endpoints',10);"
                   " r=b(1)*10+b(4);", 320.0)
        self.check("a=[1 2 3 4];"
                   " b=movprod(a,3,'Endpoints','fill');"
                   " r=(b(1)~=b(1))*10+b(2);", 16.0)
        self.check("a=[1 2 3 4];"
                   " b=movprod(a,3,'Endpoints','fill',"
                   "'omitnan'); r=b(1)*10+b(4);", 32.0)
        self.check("a=[0 2];"
                   " b=movprod(a,[1 0],'Endpoints',1e999);"
                   " r=(b(1)~=b(1))*10+(1/b(1)<0);",
                   10.0)
        self.check("a=[1e200 1e200 1e-200];"
                   " b=movprod(a,3,'Endpoints',1);"
                   " r=(b(1)==1/0)*10+b(2)/1e200;", 11.0)
        # Explicit shrink is the default; a later pair
        # overwrites an earlier one; dim any order.
        self.check("a=[1 2 3];"
                   " b=movmedian(a,3,'Endpoints','shrink');"
                   " r=b(1)*10+b(3);", 17.5)
        self.check("a=[1 2 3 4];"
                   " b=movmin(a,3,'Endpoints','discard',"
                   "'Endpoints','fill');"
                   " r=size(b,2)*10+b(1);", 41.0)
        self.check("a=[1 2;3 4;5 6];"
                   " b=movvar(a,3,0,2,'Endpoints',-7);"
                   " r=b(1,1)+b(3,2);",
                   76.66666666666667)

    def test_empty_and_scalar_source(self):
        # Empty shapes: discard shortens the operating
        # dimension even then.
        self.check("a=zeros(0,5);"
                   " b=movmin(a,3,2,'Endpoints','discard');"
                   " r=size(b,1)*10+size(b,2);", 3.0)
        self.check("a=zeros(5,0);"
                   " b=movstd(a,3,1,'Endpoints','discard');"
                   " r=size(b,1)*10+size(b,2);", 30.0)
        self.check("a=zeros(0,5);"
                   " b=movprod(a,3,'Endpoints','fill');"
                   " r=size(b,1)*10+size(b,2);", 5.0)
        # Scalar source, numeric fill counted.
        self.check("x=5; b=movstd(x,3,'Endpoints',10);"
                   " r=b(1);", 2.8867513459481287)
        self.check("x=5; b=movvar(x,3,1,'Endpoints',10);"
                   " r=b(1);", 5.555555555555555)
        self.check("x=5; b=movmedian(x,3,'Endpoints',10);"
                   " r=b(1);", 10.0)
        self.check("x=5; b=movmad(x,3,'Endpoints',10);"
                   " r=b(1);", 0.0)
        self.check("x=5; b=movprod(x,3,'Endpoints',10);"
                   " r=b(1);", 500.0)
        self.check("x=0/0; b=movmin(x,3,'Endpoints',"
                   "'fill'); r=b(1);", math.nan)
        self.check("x=0/0; b=movmax(x,3,'Endpoints',"
                   "'fill','includenan');"
                   " r=(b(1)~=b(1));", 1.0)
        self.check("x=5; b=movprod(x,3,'Endpoints',"
                   "'fill','omitnan'); r=b(1);", 5.0)
        # Scalar discard wider than one element:
        # 0-by-1 by default / dim 1, 1-by-0 dim 2.
        self.check("x=5;"
                   " b=movmedian(x,3,'Endpoints','discard');"
                   " r=size(b,1)*10+size(b,2);", 1.0)
        self.check("x=5;"
                   " b=movstd(x,3,'Endpoints','discard',2);"
                   " r=size(b,1)*10+size(b,2);", 10.0)
        self.check("x=5;"
                   " b=movprod(x,[0 0],'Endpoints',"
                   "'discard'); r=b(1);", 5.0)

    def test_scalar_context_and_in_place(self):
        # discard shortening a single slice to 1-by-1
        # compiles in a scalar context; a wider result
        # falls back.
        self.check("a=[1 2 3];"
                   " r=movstd(a,3,'Endpoints','discard')"
                   "+0;", 1.0)
        self.check("a=[1;2;3];"
                   " r=movmedian(a,3,'Endpoints','discard')"
                   "+0;", 2.0)
        self.check("a=[1 2 3 4];"
                   " r=movmin(a,3,'Endpoints','discard')"
                   "+0;", 1.0, path="interpreter")
        self.check("a=[5];"
                   " r=movmedian(a,3,'Endpoints',10)+0;",
                   10.0)
        self.check("x=5; r=movprod(x,3,'Endpoints',10)"
                   "+0;", 500.0)
        # In place, discard included: the recorded
        # shape follows the shrunken result and a
        # second pass reads the new extent.
        self.check("a=[1 2 3 4];"
                   " a=movmedian(a,3,'Endpoints','discard');"
                   " r=size(a,2)*10+a(1)*10+a(2);", 43.0)
        self.check("a=[1;2;3;4];"
                   " a=movstd(a,3,'Endpoints','discard');"
                   " a=movstd(a,3,'Endpoints','discard');"
                   " r=size(a,1)*10+size(a,2);", 1.0)
        self.check("a=[1 2 3];"
                   " a=movprod(a,3,'Endpoints',100);"
                   " r=a(1)+a(3);", 800.0)

    def test_seeded_batch_bitwise(self):
        # 4000 seeded cases in one compiled program:
        # the form cycles sixteen spellings covering
        # all seven kin (discard default/weight+dim/
        # dim 2, fill, fill includenan, fill omitnan,
        # numeric fill, numeric fill omitnan with
        # weight, [kb kf] numeric fill dim 2, in-place
        # discard), source shapes cycle through 0..4
        # rows and 0..4 columns, and the values are
        # v*2^e with v in -3..3 and e in -2..2, with
        # -0, NaN, +/-Inf, +/-1e308 and 5e-324
        # injected (-0 except in the two movmedian
        # spellings, whose mixed-sign zero block
        # falls back by design; that path is covered
        # in the fallback test). The output is folded into two
        # modular hashes by the exact code of step
        # 347, so a one-position or one-bit difference
        # anywhere changes the hash.
        def fold(var):
            return (
                f" h1=mod(h1*1000003+size({var},1)*100"
                f"+size({var},2),2147483647);"
                f" h2=mod(h2*999983+size({var},1)*100"
                f"+size({var},2),1000000007);"
                f" for k=1:numel({var})"
                f" x={var}(k);"
                " if x~=x, code=4000001;"
                " sg=(1/x<0); ex=0;"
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
        value = (
            " s=mod(s*48271,2147483647);"
            " v=mod(s,7)-3; t=mod(s,89);"
            " e=mod(s,5)-2;"
            " %s=v*2^e;"
            " if t==4, if d~=5, if d~=12, %s=-0;"
            " end, end"
            " elseif t==5, %s=0/0;"
            " elseif t==6, %s=1/0;"
            " elseif t==7, %s=-1/0;"
            " elseif t==8, %s=1e308;"
            " elseif t==9, %s=-1e308;"
            " elseif t==10, %s=5e-324; end")
        src = (
            "s=987654321; h1=0; h2=0; el=0;"
            " code=0; sg=0; ex=0; mant=0; x=0;"
            " v=0; t=0; e=0; d=0;"
            " a=zeros(1,1); out=zeros(1,1);"
            " for cc=1:4000"
            " d=mod(cc,16);"
            " a=zeros(mod(cc,5),mod(cc*3,5));"
            " for i=1:numel(a)"
            + (value % (("a(i)",) * 8)) +
            " end"
            " if d==0,"
            " out=movstd(a,3,'Endpoints','discard');"
            " elseif d==1,"
            " out=movvar(a,4,1,1,'Endpoints','discard');"
            " elseif d==2,"
            " out=movmin(a,2,2,'Endpoints','discard');"
            " elseif d==3,"
            " out=movmax(a,3,'Endpoints','fill');"
            " elseif d==4,"
            " out=movmin(a,3,'Endpoints','fill',"
            "'includenan');"
            " elseif d==5,"
            " out=movmedian(a,5,'Endpoints','fill',"
            "'omitnan');"
            " elseif d==6,"
            " out=movmad(a,3,'Endpoints','fill');"
            " elseif d==7,"
            " out=movprod(a,4,'Endpoints','fill',"
            "'omitnan');"
            " elseif d==8,"
            " out=movstd(a,3,'Endpoints',10);"
            " elseif d==9,"
            " out=movvar(a,4,1,'Endpoints',-0.5,"
            "'omitnan');"
            " elseif d==10,"
            " out=movmin(a,3,'Endpoints',0);"
            " elseif d==11,"
            " out=movmax(a,[2 1],2,'Endpoints',-7);"
            " elseif d==12,"
            " out=movmedian(a,3,'Endpoints',10);"
            " elseif d==13,"
            " out=movprod(a,3,'Endpoints',10);"
            " elseif d==14,"
            " out=movmad(a,[2 1],'Endpoints',-7);"
            " else"
            " a=movprod(a,3,'Endpoints','discard');"
            " out=a;"
            " end"
            " el=el+numel(out);"
            + fold("out") +
            " end"
            " r=h1+h2/1e9+el/1e15;"
            " disp(h1); disp(h2); disp(el);")
        value_aot, path = run_aot(src, "r")
        self.assertEqual(path, "compiled")
        interp = float(run_source(src).env["r"]
                       .ravel()[0])
        self.assertEqual(bits(value_aot), bits(interp))

    def test_fallbacks_stay_with_interpreter(self):
        # Case/space variants normalise in the
        # interpreter.
        self.check("a=[1 2 3];"
                   " b=movmedian(a,3,' endpoints ',"
                   "' DISCARD '); r=b(1);",
                   2.0, path="interpreter")
        # A non-literal fill, SamplePoints.
        self.check("a=[1 2 3]; f=10;"
                   " b=movstd(a,3,'Endpoints',f);"
                   " r=b(1);", path="interpreter")
        self.check("a=[1 2 3];"
                   " b=movmin(a,3,'SamplePoints',"
                   "[1 2 3]); r=b(2);",
                   1.0, path="interpreter")
        # The two-output movstd form.
        self.check("a=[1 2 3];"
                   " [s,mu]=movstd(a,3,'Endpoints',10);"
                   " r=s(1)+mu(1);",
                   9.26621619564958, path="interpreter")
        # Scalar-context 'discard' emptying the one
        # element falls back; the empty result stands.
        self.check("x=5;"
                   " y=movmedian(x,3,'Endpoints','discard')"
                   "+0; r=size(y,1)*10+size(y,2);",
                   1.0, path="interpreter")
        # An odd movmedian window whose middle lands
        # in a mixed-sign zero block falls back at
        # run time, numeric fill included in the
        # counted window or not.
        self.check("a=[-0 0 1];"
                   " b=movmedian(a,[0 2],'Endpoints',5);"
                   " r=(b(1)==0);", 1.0,
                   path="interpreter")
        # A matrix-literal source.
        self.check("b=movprod([1 2 3],3,'Endpoints',"
                   "'discard'); r=b(1);",
                   6.0, path="interpreter")

    def test_errors_stand(self):
        for src in ("a=[1 2 3];"
                    " b=movmin(a,3,'Endpoints'); r=1;",
                    "a=[1 2 3];"
                    " b=movmedian(a,3,'Endpoints','bogus');"
                    " r=1;",
                    "a=[1 2 3];"
                    " b=movprod(a,3,'Endpoints',[1 2]);"
                    " r=1;",
                    "a=[1 2 3];"
                    " b=movstd(a,3,2,'Endpoints','fill');"
                    " r=1;",
                    "a=[1 2 3];"
                    " b=movmad(a,3,'omitnan',"
                    "'includenan','Endpoints','fill');"
                    " r=1;",
                    "a=[1 2 3];"
                    " b=movmax(a,3,1,2,'Endpoints',"
                    "'fill'); r=1;"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)

    def test_hot_loop_timing(self):
        # Paired interleaved median timing,
        # interpreter vs binary, same source; the
        # results agree bit for bit first. Before
        # step 355 this source fell back, so the
        # interpreter time is the pre-change time.
        src = ("a=zeros(1,500); s=12345;"
               " for i=1:numel(a)"
               " s=mod(s*48271,2147483647);"
               " a(i)=mod(s,1000)/10; end"
               " t=0; for k=1:1000,"
               " b=movmedian(a,5,'Endpoints',0);"
               " t=t+b(1)+b(500);"
               " end r=t;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-movep355-") as td:
            bin_path = compile_binary(src, "r", workdir=td)
            out = subprocess.run([bin_path],
                                 capture_output=True,
                                 text=True)
            self.assertEqual(
                bits(float(out.stdout.strip())),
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
        print(f"movmedian Endpoints hot loop: "
              f"interpreter {interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
