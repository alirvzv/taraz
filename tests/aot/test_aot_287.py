#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for the binary set operations in the
AOT subset (step 287).

intersect / union / setdiff / setxor and
ismember were uncompiled: `a=[3 1 3]; b=[1 4];
c=intersect(a,b); r=c(1);` and its [C, ia, ib]
kin all fell back to the interpreter. Now
b = intersect(a, b[, 'sorted' / 'stable']) and
the union / setdiff / setxor kin, b =
ismember(a, b), the [C, ia, ib] / [C, ia] /
[Lia, Locb] multi-output forms (one to three
targets, '~' discarding) and the
scalar-operand forms compile; the names in a
scalar context compile only for a 1-by-1
result.

Semantics are the interpreter's
_set_binary_builtin / _ismember_builtin,
probed before implementation and replicated
exactly: elements run column-major, a scalar
operand is 1-by-1, C is a row only when both
operands are rows (setdiff: when a is), the
empty shapes as the interpreter has them
(0-by-0 only from two 0-by-0 operands, else
1-by-0 for a row result and 0-by-1 otherwise),
ia and ib always columns holding the
first-occurrence linear indices of the entries
taken from each side in result order (a common
union entry counts for ia alone). 'sorted'
(the default) orders ascending with every NaN
distinct and last, a-side NaNs before b-side;
'stable' keeps a-side groups in
first-appearance order, then b-side-only
groups for union/setxor. +0 and -0 are one
group whose value is the first occurrence's,
bit for bit, NaN payload and Inf included.
ismember gives Lia (0/1) and Locb in a's exact
shape, Locb the first index in b or 0, NaN a
member of nothing. 'rows', 'legacy',
TreatMissingAsDistinct, 'first'/'last',
case/space flag variants, a doubled or
conflicting flag, a matrix-literal, nested,
string or expression operand, a wrong argument
or output count, and complex or logical input
stay with the interpreter.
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
class TestAotSet287(unittest.TestCase):
    def check(self, src, expected=None, path="compiled"):
        value, got_path = run_aot(src, "r")
        self.assertEqual(got_path, path, src)
        interp = float(run_source(src).env["r"].ravel()[0])
        # Bitwise; a NaN result checks as NaN unless
        # expected pins it (the sign of a NaN created
        # by 0/0 itself already differs between the
        # paths, pre-existing and not this step's).
        if math.isnan(interp):
            self.assertTrue(math.isnan(value), src)
            if expected is not None \
                    and math.isnan(expected):
                self.assertEqual(bits(value),
                                 bits(expected), src)
            return
        self.assertEqual(bits(value), bits(interp), src)
        if expected is not None:
            self.assertEqual(bits(value), bits(expected),
                             src)

    def test_binary_forms_sorted_and_stable(self):
        # intersect: common values, ia/ib the first
        # occurrence on each side.
        self.check("a=[3 1 3 2]; b=[2 3 3];"
                   " [C,ia,ib]=intersect(a,b);"
                   " r=C(1)*10000+C(2)*1000+ia(1)*100"
                   "+ia(2)*10+ib(1);", 23411.0)
        self.check("a=[3 1 3 2]; b=[2 3 3];"
                   " [C,ia,ib]=intersect(a,b,'stable');"
                   " r=C(1)*10000+C(2)*1000+ia(1)*100"
                   "+ia(2)*10+ib(1);", 32142.0)
        self.check("a=[3 1 3 2]; b=[2 3 3];"
                   " c=intersect(a,b,'sorted');"
                   " r=c(1)*10+c(2)+size(c,1)*100"
                   "+size(c,2)*1000;", 2123.0)
        # union: ia counts every a-side group, ib
        # only the b-side-only entries.
        self.check("a=[3 1 3]; b=[1 4 4];"
                   " [C,ia,ib]=union(a,b);"
                   " r=C(1)*100000+C(2)*10000+C(3)*1000"
                   "+ia(1)*100+ia(2)*10+ib(1);", 134212.0)
        self.check("a=[3 1 3]; b=[1 4 4];"
                   " [C,ia,ib]=union(a,b,'stable');"
                   " r=C(1)*100000+C(2)*10000+C(3)*1000"
                   "+numel(ia)*100+numel(ib)*10+ib(1);",
                   314212.0)
        # setdiff: two outputs, a's row rule alone.
        self.check("a=[3 1 3 2]; b=[2 3];"
                   " [C,ia]=setdiff(a,b);"
                   " r=C(1)*100+ia(1)*10+size(C,1);",
                   121.0)
        self.check("a=[3;1;3;2]; b=[2 3];"
                   " [C,ia]=setdiff(a,b,'stable');"
                   " r=C(1)*100+ia(1)*10+size(C,1)"
                   "+size(C,2)*1000;", 1121.0)
        # setxor: a-only then b-only under 'stable'.
        self.check("a=[3 1 3]; b=[1 4];"
                   " [C,ia,ib]=setxor(a,b);"
                   " r=C(1)*10000+C(2)*1000+ia(1)*100"
                   "+ib(1)*10+numel(C);", 34122.0)
        self.check("a=[3 1 3]; b=[1 4];"
                   " [C,ia,ib]=setxor(a,b,'stable');"
                   " r=C(1)*1000+C(2)*100+ia(1)*10"
                   "+ib(1);", 3412.0)
        # Column and matrix operands: C a column,
        # indices linear column-major.
        self.check("a=[3;1;3]; b=[1;4];"
                   " c=union(a,b);"
                   " r=size(c,1)*1000+size(c,2)*100"
                   "+c(1)*10+c(3);", 3114.0)
        self.check("a=[9 2;9 5]; b=[5 9];"
                   " [C,ia,ib]=intersect(a,b);"
                   " r=C(1)*10000+C(2)*1000+ia(1)*100"
                   "+ia(2)*10+ib(1);", 59411.0)
        self.check("a=[9 2;9 5]; b=[5;9];"
                   " c=union(a,b);"
                   " r=size(c,2)*10000+c(1)*1000"
                   "+c(2)*100+c(3)*10;", 12590.0)
        # One target and '~' discards.
        self.check("a=[2 1 2]; b=[1 3]; [C]=union(a,b);"
                   " r=C(3);", 3.0)
        self.check("a=[2 1 2]; b=[1 3];"
                   " [~,ia,~]=union(a,b);"
                   " r=ia(1)*10+ia(2);", 21.0)
        self.check("a=[2 1 2]; b=[1 3];"
                   " [C,~,ib]=setxor(a,b);"
                   " r=C(1)*10+ib(1);", 22.0)
        # Operands unmodified; the result feeds
        # other compiled forms.
        self.check("a=[3 1 3]; b=[1 4];"
                   " c=union(a,b);"
                   " r=sum(sum(c))+a(1)+b(2);", 15.0)
        self.check("a=[3 1 3]; b=[1 4];"
                   " c=union(a,b); d=flip(c); r=d(1);",
                   4.0)
        # disp of the array result.
        src = "a=[3 1 3]; b=[1 4]; c=union(a,b);" \
              " disp(c); r=c(1);"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            value, path = run_aot(src, "r")
        self.assertEqual(path, "compiled")
        self.assertEqual(bits(value), bits(1.0))
        self.assertEqual(out.getvalue().splitlines(),
                         "\n".join(run_source(src).output)
                         .splitlines())

    def test_ismember_forms(self):
        # Lia and Locb keep a's shape; Locb is the
        # first index in b, 0 for a non-member.
        self.check("a=[3 1;2 3]; b=[3 2 3];"
                   " [L,loc]=ismember(a,b);"
                   " r=L(1)*10000+L(2)*1000+L(3)*100"
                   "+L(4)*10+loc(1);", 11011.0)
        self.check("a=[3 1;2 3]; b=[3 2 3];"
                   " [L,loc]=ismember(a,b);"
                   " r=loc(1)*1000+loc(2)*100"
                   "+loc(3)*10+loc(4)"
                   "+size(loc,1)*10000+size(loc,2)"
                   "*100000;", 221201.0)
        self.check("a=[3 1 3]; b=[1 4];"
                   " L=ismember(a,b);"
                   " r=L(1)*100+L(2)*10+L(3)"
                   "+size(L,2);", 13.0)
        self.check("a=[3;1]; b=[1;4]; [L]=ismember(a,b);"
                   " r=L(2)*10+size(L,1);", 12.0)
        self.check("a=[3 1]; b=[1 4];"
                   " [~,loc]=ismember(a,b); r=loc(2);",
                   1.0)
        # Duplicates in b: the first index stands.
        self.check("a=[7 8]; b=[8 7 8 7];"
                   " [L,loc]=ismember(a,b);"
                   " r=loc(1)*10+loc(2);", 21.0)
        # disp of Lia matches the interpreter's
        # logical rendering (1/0).
        src = "a=[3 1;2 3]; b=[3 2];" \
              " [L,loc]=ismember(a,b); disp(L);" \
              " disp(loc); r=L(1);"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            value, path = run_aot(src, "r")
        self.assertEqual(path, "compiled")
        self.assertEqual(bits(value), bits(1.0))
        self.assertEqual(out.getvalue().splitlines(),
                         "\n".join(run_source(src).output)
                         .splitlines())

    def test_scalar_operands_and_context(self):
        self.check("x=5; b=[5 6]; [C,ia,ib]="
                   "intersect(x,b);"
                   " r=C(1)*100+ia(1)*10+ib(1);", 511.0)
        self.check("a=[5 6]; [C,ia,ib]=union(a,-0);"
                   " r=1/C(1)+numel(C);", -math.inf)
        self.check("a=[5;6]; c=union(a,7);"
                   " r=c(3)*10+size(c,1);", 73.0)
        self.check("a=[5 6]; [C,ia]=setdiff(a,5);"
                   " r=C(1)*10+ia(1);", 62.0)
        self.check("x=5; y=6; [C,ia,ib]=setxor(x,y);"
                   " r=C(1)*1000+C(2)*100+ia(1)*10"
                   "+ib(1);", 5611.0)
        self.check("x=5; y=5; c=intersect(x,y);"
                   " r=c(1);", 5.0)
        self.check("b=[5 6]; [L,loc]=ismember(5,b);"
                   " r=L(1)*10+loc(1);", 11.0)
        self.check("a=[5 6]; [L,loc]=ismember(a,5);"
                   " r=L(1)*10+L(2)+loc(2);", 10.0)
        # Scalar context compiles only at 1-by-1.
        self.check("a=[1 2]; b=[2 3];"
                   " r=intersect(a,b)+10;", 12.0)
        self.check("a=[1]; b=[2]; r=union(a,b);",
                   None, path="interpreter")
        self.check("a=[1 2]; b=[2 3];"
                   " r=union(a,b)+1;", 2.0,
                   path="interpreter")
        self.check("x=5; b=[5 6]; r=ismember(x,b)+1;",
                   2.0)
        self.check("a=[5]; b=[5 6]; r=ismember(a,b)+1;",
                   2.0)
        self.check("a=[1 2]; b=[2];"
                   " r=ismember(a,b)+1;", 1.0,
                   path="interpreter")
        self.check("a=[1 2]; b=[1 2];"
                   " c=setdiff(a,b); r=numel(c);", 0.0)

    def test_nan_inf_signed_zero(self):
        # +0 and -0 are one group; the value is the
        # a-side first occurrence's zero, bit for
        # bit, whichever side carries the other.
        self.check("a=[-0 1]; b=[0 2];"
                   " [C,ia,ib]=intersect(a,b);"
                   " r=1/C(1);", -math.inf)
        self.check("a=[0 1]; b=[-0 2];"
                   " [C,ia,ib]=union(a,b); r=1/C(1);",
                   math.inf)
        self.check("a=[1 -0 0]; b=[2];"
                   " [C,ia]=setdiff(a,b,'stable');"
                   " r=1/C(2);", -math.inf)
        self.check("a=[0]; b=[-0];"
                   " [L,loc]=ismember(a,b);"
                   " r=L(1)*10+loc(1);", 11.0)
        # Every NaN is distinct: union and setxor
        # keep both sides' NaNs (a-side first when
        # sorted), intersect keeps none, setdiff
        # keeps a's, ismember matches none.
        self.check("a=[0/0 1 0/0]; b=[0/0 2];"
                   " [C,ia,ib]=union(a,b);"
                   " r=numel(C)*1000+ia(1)*100"
                   "+ia(2)*10+ia(3);", 5213.0)
        self.check("a=[0/0 1 0/0]; b=[0/0 2];"
                   " [C,ia,ib]=union(a,b,'stable');"
                   " r=numel(C)*1000+ib(1)*100"
                   "+ib(2)*10+numel(ib);", 5122.0)
        self.check("a=[0/0 1]; b=[0/0 1];"
                   " [C,ia,ib]=intersect(a,b);"
                   " r=numel(C)*10+C(1);", 11.0)
        self.check("a=[0/0 1 0/0]; b=[1];"
                   " [C,ia]=setdiff(a,b);"
                   " r=numel(C)*100+ia(1)*10+ia(2);",
                   213.0)
        self.check("a=[0/0 1]; b=[0/0 2];"
                   " [C,ia,ib]=setxor(a,b);"
                   " r=numel(C)*100+ia(1)*10+ib(1);",
                   422.0)
        self.check("a=[0/0 1]; b=[0/0 1];"
                   " [L,loc]=ismember(a,b);"
                   " r=L(1)*1000+L(2)*100+loc(1)*10"
                   "+loc(2);", 102.0)
        # Inf duplicates merge, signs kept; the
        # subnormal keeps its magnitude.
        self.check("a=[1/0 -1/0 1/0]; b=[1/0];"
                   " [C,ia,ib]=intersect(a,b);"
                   " r=numel(C)*10+ia(1);", 11.0)
        self.check("a=[5e-324 0]; b=[1];"
                   " c=union(a,b); r=c(2);", 5e-324)
        self.check("a=[1e308 -1e308]; b=[1e308];"
                   " [C,ia]=setdiff(a,b); r=C(1);",
                   -1e308)
        # A copied NaN keeps its own sign (pinned
        # relative to the compiled seed: the
        # interpreter's 0/0 NaN has the other sign).
        for seed, done in (
                ("a=[-(0/0) 1]; r=a(1);",
                 "a=[-(0/0) 1]; b=[2];"
                 " c=union(a,b,'stable'); r=c(1);"),
                ("a=[1;-(0/0)]; r=a(2);",
                 "b=[1;-(0/0)]; a=[3];"
                 " c=setxor(a,b,'stable'); r=c(3);")):
            seed_v, seed_p = run_aot(seed, "r")
            done_v, done_p = run_aot(done, "r")
            self.assertEqual((seed_p, done_p),
                             ("compiled", "compiled"))
            self.assertEqual(bits(done_v), bits(seed_v),
                             done)

    def test_empty_shapes(self):
        # C's empty shape and ia/ib 0-by-1, the
        # empty pairings that decide the row rule,
        # every operation; ismember keeps a's shape.
        pairs = (("zeros(0,0)", "zeros(0,0)"),
                 ("zeros(1,0)", "zeros(1,0)"),
                 ("zeros(0,1)", "zeros(0,1)"),
                 ("zeros(0,3)", "[1 2]"),
                 ("[1 2]", "zeros(0,0)"),
                 ("zeros(0,0)", "[1;2]"),
                 ("[1;2]", "[1 2]"),
                 ("[1 2]", "[1;2]"),
                 ("zeros(3,0)", "zeros(0,3)"),
                 ("zeros(1,0)", "[1;2]"),
                 ("[1;2]", "zeros(1,0)"),
                 ("[1 2]", "[2 3]"),
                 ("[1;2]", "[2;3]"))
        for sa, sb in pairs:
            for op in ("intersect", "union",
                       "setxor"):
                src = (f"a={sa}; b={sb};"
                       f" [C,ia,ib]={op}(a,b);"
                       " r=size(C,1)*100000"
                       "+size(C,2)*10000"
                       "+size(ia,1)*1000"
                       "+size(ia,2)*100"
                       "+size(ib,1)*10+size(ib,2);")
                self.check(src)
            src = (f"a={sa}; b={sb};"
                   " [C,ia]=setdiff(a,b,'stable');"
                   " r=size(C,1)*10000"
                   "+size(C,2)*1000"
                   "+size(ia,1)*100+size(ia,2)*10"
                   "+numel(C);")
            self.check(src)
            src = (f"a={sa}; b={sb};"
                   " [L,loc]=ismember(a,b);"
                   " r=size(L,1)*10000"
                   "+size(L,2)*1000"
                   "+size(loc,1)*100"
                   "+size(loc,2)*10+numel(L);")
            self.check(src)

    def test_in_place_and_reassignment(self):
        self.check("a=[1 2]; b=[2 3]; a=union(a,b);"
                   " r=a(3)*10+numel(a);", 33.0)
        self.check("a=[1 2]; b=[2 3]; b=intersect(a,b);"
                   " r=b(1);", 2.0)
        self.check("a=[3 1 3]; b=[1 4];"
                   " [a,ia,ib]=union(a,b);"
                   " r=a(3)*100+ia(1)*10+ib(1);",
                   422.0)
        # A repeated target keeps the later output.
        self.check("a=[2 1]; b=[1 3];"
                   " [b,ia,b]=union(a,b); r=b(1);", 2.0)
        self.check("a=[2 1]; b=[1 3];"
                   " [c,c,ib]=union(a,b);"
                   " r=c(1)*10+c(2);", 21.0)
        self.check("a=[3 1]; b=[1 4];"
                   " [L,L]=ismember(a,b); r=L(2);",
                   1.0)
        self.check("a=[3 1]; b=[1 4]; a=ismember(a,b);"
                   " r=a(2)*10+a(1);", 10.0)
        # Reassignment in a hot loop, shapes moving.
        self.check("a=[5 3 5 1]; b=[3 7]; s=0;"
                   " for k=1:50, c=union(a,b);"
                   " s=s+c(1)+numel(c);"
                   " c=intersect(a,b);"
                   " s=s+c(1); end r=s;", 400.0)
        # A scalar target retyped stays with the
        # interpreter, as kron has it.
        self.check("x=5; x=union(x,x); r=x(1);", 5.0,
                   path="interpreter")

    def test_seeded_batch_bitwise(self):
        # 4500 seeded cases in one compiled
        # program: shapes cycle through
        # row/column/matrix extents on both sides,
        # the form cycles twelve spellings (the
        # four binary operations sorted and stable,
        # ismember, and scalar-operand kin). Values
        # are v*2^e with v in -4..4, so duplicates
        # abound; Inf/-Inf/NaN/-(NaN)/-0/0 injected.
        # The shapes and every element of C, ia and
        # ib (Lia/Locb for ismember) are folded into
        # two modular hashes by an exact code: sign,
        # exponent and the 53-bit significand
        # extracted by exact power-of-two scaling,
        # so a one-position or one-bit difference
        # anywhere in the 4500 results changes the
        # hash. Equal hashes and equal disp output
        # against the interpreter. (The NaN code is
        # sign-blind; the copied NaN's sign is
        # pinned bitwise above.)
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
        fill = (
            " for k=1:numel(%s)"
            " s=mod(s*48271,2147483647);"
            " v=mod(s,9)-4; t=mod(s,89);"
            " e=mod(s,7)-3;"
            " x=v*2^e;"
            " if t==0, x=1/0; elseif t==1, x=-1/0;"
            " elseif t==2, x=0/0; elseif t==3, x=-(0/0);"
            " elseif t==4, x=-0; elseif t==5, x=0; end"
            " %s(k)=x; end")
        src = (
            "s=987654321; h1=0; h2=0;"
            " code=0; sg=0; ex=0; mant=0; x=0;"
            " for c=1:4500"
            " nr=1+mod(c,4); nc=1+mod(c*7,5);"
            " mr=1+mod(c*3,4); mc=1+mod(c*11,5);"
            " a=zeros(nr,nc); b=zeros(mr,mc);"
            + fill % ("a", "a")
            + fill % ("b", "b") +
            " s=mod(s*48271,2147483647);"
            " xv=(mod(s,9)-4)*2^(mod(s,7)-3);"
            " d=mod(c,12);"
            " if d==0, [C,ia,ib]=intersect(a,b);"
            " elseif d==1, [C,ia,ib]="
            "intersect(a,b,'stable');"
            " elseif d==2, [C,ia,ib]=union(a,b);"
            " elseif d==3, [C,ia,ib]=union(a,b,'stable');"
            " elseif d==4, [C,ia]=setdiff(a,b);"
            " ib=zeros(0,1);"
            " elseif d==5, [C,ia]=setdiff(a,b,'stable');"
            " ib=zeros(0,1);"
            " elseif d==6, [C,ia,ib]=setxor(a,b);"
            " elseif d==7, [C,ia,ib]=setxor(a,b,'stable');"
            " elseif d==8, [C,ia]=ismember(a,b);"
            " ib=zeros(0,1);"
            " elseif d==9, [C,ia,ib]=union(xv,b,'stable');"
            " elseif d==10, [C,ia]=setdiff(a,xv);"
            " ib=zeros(0,1);"
            " else [C,ia]=ismember(xv,b);"
            " ib=zeros(0,1); end"
            + fold("C") + fold("ia") + fold("ib")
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
        # A user function named intersect is the
        # local function, in both paths; an array
        # named union is indexing.
        self.check("r=intersect(3);\n"
                   "function y=intersect(x)\n"
                   " y=x+10;\nend\n", 13.0)
        self.check("union=[7 8]; r=union(2);", 8.0)
        # Inside a user function, on local arrays.
        self.check("r=f(3);\nfunction y=f(x)\n"
                   " a=[x 1 x]; b=[1 4];"
                   " c=union(a,b); y=c(1)*10+c(3);\nend\n",
                   14.0)

    def test_fallbacks_stay_with_interpreter(self):
        # 'rows' and 'legacy' stay with the
        # interpreter, shapes and indices included.
        self.check("a=[1 2;1 2;3 4]; b=[1 2;5 6];"
                   " [C,ia,ib]=intersect(a,b,'rows');"
                   " r=C(2)*10+ia(1);", 21.0,
                   path="interpreter")
        # Step 1030 (D6): legacy union ia holds only the
        # A-only group (1), so ia is 1-by-1.
        self.check("a=[2 1 2]; b=[2 3 2];"
                   " [C,ia,ib]=union(a,b,'legacy');"
                   " r=size(ia,1)*10+size(ia,2);",
                   11.0, path="interpreter")
        # TreatMissingAsDistinct merges the NaNs.
        self.check("a=[0/0 1]; b=[0/0 2];"
                   " [C,ia,ib]=union(a,b,"
                   "'TreatMissingAsDistinct',false);"
                   " r=numel(C);", 3.0,
                   path="interpreter")
        self.check("a=[0/0 1]; b=[0/0 1];"
                   " [L,loc]=ismember(a,b,"
                   "'TreatMissingAsDistinct',false);"
                   " r=L(1)*10+loc(1);", 11.0,
                   path="interpreter")
        # Case/space flag variants: step 1030 (D5) made the
        # interpreter's flag names exact, so these raise in
        # both paths, as in MATLAB.
        for src in ("a=[3 1]; b=[1 2];"
                    " c=union(a,b,'STABLE'); r=c(1);",
                    "a=[3 1]; b=[1 2];"
                    " c=union(a,b,' stable '); r=c(1);"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)
        # A matrix-literal, nested, expression or
        # transposed operand is not a data operand.
        self.check("b=[1 2]; c=union([3 1],b); r=c(1);",
                   1.0, path="interpreter")
        self.check("a=[3 1]; b=[1 2];"
                   " c=union(sort(a),b); r=c(1);",
                   1.0, path="interpreter")
        self.check("a=[3 1]; b=[1 2];"
                   " c=union(a+1,b); r=c(1);",
                   1.0, path="interpreter")
        self.check("a=[3 1]; b=[1 2];"
                   " c=union(a',b); r=c(1);",
                   1.0, path="interpreter")
        # Complex and logical data never enter the
        # real subset.
        value, path = run_aot(
            "a=[3+4i 0]; b=[0]; c=intersect(a,b);"
            " r=real(c(1));", "r")
        self.assertEqual(path, "interpreter")
        self.assertEqual(value, 0.0)
        self.check("a=[true false true]; b=[true];"
                   " c=union(a,b); r=c(2);", 1.0,
                   path="interpreter")

    def test_errors_stand(self):
        # A wrong argument or output count, an
        # unknown, doubled or conflicting flag,
        # 'first'/'last' on a binary form, a flag on
        # ismember, and an undefined operand are
        # interpreter errors; the compiled path must
        # fall back and reproduce them, never answer
        # silently.
        for src in ("c=intersect(); r=1;",
                    "a=[1 2]; c=intersect(a); r=1;",
                    "a=[1 2]; b=[2];"
                    " c=intersect(a,b,'stable','stable');"
                    " r=c(1);",
                    "a=[1 2]; b=[2];"
                    " c=union(a,b,'stable','sorted');"
                    " r=c(1);",
                    "a=[1 2]; b=[2];"
                    " c=union(a,b,'bogus'); r=c(1);",
                    "a=[1 2]; b=[2];"
                    " c=union(a,b,1); r=c(1);",
                    "a=[1 2]; b=[2];"
                    " c=intersect(a,b,'first'); r=c(1);",
                    "a=[1 2]; b=[2];"
                    " c=setdiff(a,b,'last'); r=c(1);",
                    "a=[1 2]; b=[2];"
                    " [C,ia,ib]=setdiff(a,b); r=C(1);",
                    "a=[1 2]; b=[2];"
                    " [C,ia,ib,extra]=union(a,b);"
                    " r=C(1);",
                    "a=[1 2]; b=[2];"
                    " [L,loc,extra]=ismember(a,b);"
                    " r=L(1);",
                    "a=[1 2]; b=[2];"
                    " L=ismember(a,b,'stable'); r=L(1);",
                    "c=union(y,z); r=c(1);"):
            with self.assertRaises(Exception, msg=src):
                run_aot(src, "r")
            with self.assertRaises(Exception, msg=src):
                run_source(src)

    def test_hot_loop_timing(self):
        # Paired interleaved median timing,
        # interpreter vs binary, same source; exact
        # agreement first. Before step 287 this
        # source fell back, so the interpreter time
        # is the pre-change time.
        src = ("a=zeros(12,20); b=zeros(12,20);"
               " for i=1:240,"
               " a(i)=mod(i*7919,300)/1000;"
               " b(i)=mod(i*104729,300)/1000;"
               " end"
               " s=0; for k=1:100, a(1)=k/10000;"
               " [C,ia,ib]=intersect(a,b);"
               " s=s+C(1)+numel(C)+ia(1)+ib(1);"
               " [C,ia,ib]=union(a,b,'stable');"
               " s=s+C(1)+numel(C)+ia(1);"
               " [C,ia]=setdiff(a,b);"
               " s=s+numel(C)+ia(1);"
               " [C,ia,ib]=setxor(a,b);"
               " s=s+numel(C)+ib(1);"
               " [L,loc]=ismember(a,b);"
               " s=s+L(1)+loc(240)+sum(sum(L));"
               " end r=s;")
        interp_value = float(
            run_source(src).env["r"].ravel()[0])
        with tempfile.TemporaryDirectory(
                prefix="taraz-aot-set287-") as td:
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
        print(f"set-ops hot loop: interpreter "
              f"{interp_ms:.1f} ms, binary "
              f"{binary_ms:.2f} ms, "
              f"{interp_ms / binary_ms:.1f}x"
              " (median of 5 interleaved)")
        self.assertLess(binary_ms, interp_ms)


if __name__ == "__main__":
    unittest.main()
