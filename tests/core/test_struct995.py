#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard for Plan-2 step 995: struct-array copy-on-write.

Measured gap (notes/COMPETITOR-BENCH-2026-12-29-fa.md): building a
10000-element struct array element by element took Taraz 220.558 s
against Octave 8.4's 2.522 s, because every t(i).a = v rebuilt
every element dict twice. Step 995 copies grid rows shallow and
only the touched element dict; these pins hold MATLAB value
semantics exactly where sharing could leak: scalar and indexed
field writes through an alias, nested structs, new fields landing
on every element, growth filling [], deletion, whole-element and
deal writes, setfield/rmfield/orderfields, a struct held in a
cell, a struct passed to a function, transpose-then-write, and
correctness of the bench shape itself at n = 2000 (timing-free;
the numbers live in notes/bench/struct995-fa.md).
"""
import numpy as np

from mr import run_source

CHECKS = 0


def env(src):
    return run_source(src).env


def scalar(e, name):
    return float(np.asarray(e[name], dtype=float).ravel()[0])


def check(cond, label):
    global CHECKS
    CHECKS += 1
    assert cond, label


def main():
    # scalar alias: T = S; T.x = 9 must not change S
    e = env("S = struct('x', 1, 'y', 2); T = S; T.x = 9;"
            "sx = S.x; tx = T.x; ty = T.y;")
    check(scalar(e, "sx") == 1, "scalar alias source unchanged")
    check(scalar(e, "tx") == 9 and scalar(e, "ty") == 2,
          "scalar alias write lands, sibling field kept")

    # indexed alias on an array: T(2).x = 9 must not change S
    e = env("S = struct('a', {1, 2, 3}); T = S; T(2).a = 99;"
            "s2 = S(2).a; t1 = T(1).a; t2 = T(2).a; t3 = T(3).a;")
    check(scalar(e, "s2") == 2, "indexed alias source unchanged")
    check((scalar(e, "t1"), scalar(e, "t2"), scalar(e, "t3"))
          == (1, 99, 3), "indexed write lands, neighbours kept")

    # nested struct, scalar and inside an array element
    e = env("D = struct('inner', struct('v', 1)); E = D;"
            "E.inner.v = 9; dv = D.inner.v; ev = E.inner.v;")
    check(scalar(e, "dv") == 1 and scalar(e, "ev") == 9,
          "nested scalar write does not leak")
    e = env("A = struct('inner', {struct('v', 1), struct('v', 2)});"
            "B = A; B(2).inner.v = 9;"
            "a2 = A(2).inner.v; b1 = B(1).inner.v; b2 = B(2).inner.v;")
    check(scalar(e, "a2") == 2, "nested array write does not leak")
    check(scalar(e, "b1") == 1 and scalar(e, "b2") == 9,
          "nested array write lands on the touched element only")

    # new field: scalar, and on an array it lands on every element
    e = env("S = struct('x', 1); T = S; T.newf = 5;"
            "has = isfield(S, 'newf'); tv = T.newf;")
    check(scalar(e, "has") == 0 and scalar(e, "tv") == 5,
          "new scalar field does not leak to source")
    e = env("A = struct('a', {1, 2, 3}); C = A; C(2).newf = 5;"
            "has = isfield(A, 'newf'); e1 = isempty(C(1).newf);"
            "e3 = isempty(C(3).newf); v2 = C(2).newf;"
            "a1 = C(1).a; a3 = C(3).a;")
    check(scalar(e, "has") == 0, "new array field absent on source")
    check(scalar(e, "e1") == 1 and scalar(e, "e3") == 1,
          "new array field is [] on untouched elements")
    check(scalar(e, "v2") == 5, "new array field value on touched")
    check(scalar(e, "a1") == 1 and scalar(e, "a3") == 3,
          "existing fields survive new-field rebuild")

    # growth fills [] and leaves the source size alone
    e = env("A = struct('a', 0, 'b', 0);"
            "for i = 1:5; A(i).a = i; end\n"
            "B = A; B(7).b = 7;"
            "na = numel(A); nb = numel(B);"
            "g6 = isempty(B(6).a); g7 = isempty(B(7).a);"
            "b7 = B(7).b; b5 = B(5).a;")
    check(scalar(e, "na") == 5 and scalar(e, "nb") == 7,
          "growth extends only the written alias")
    check(scalar(e, "g6") == 1 and scalar(e, "g7") == 1,
          "grown elements hold [] in unwritten fields")
    check(scalar(e, "b7") == 7 and scalar(e, "b5") == 5,
          "growth write lands, old elements kept")

    # 2-D growth
    e = env("M = struct('a', 1); M(2, 3).a = 9;"
            "sz = size(M); v = M(2, 3).a; g = isempty(M(1, 2).a);"
            "o = M(1, 1).a;")
    check(list(np.asarray(e["sz"], dtype=float).ravel()) == [2, 3],
          "2-D growth shape")
    check(scalar(e, "v") == 9 and scalar(e, "g") == 1
          and scalar(e, "o") == 1, "2-D growth values and [] fill")

    # deletion: linear and whole-column, source untouched,
    # and a write after deletion still does not leak
    e = env("A = struct('a', {1, 2, 3, 4}); F = A; F(2) = [];"
            "F(1).a = 99;"
            "na = numel(A); nf = numel(F); a1 = A(1).a;"
            "f1 = F(1).a; f2 = F(2).a; f3 = F(3).a;")
    check(scalar(e, "na") == 4 and scalar(e, "nf") == 3,
          "linear deletion sizes")
    check(scalar(e, "a1") == 1 and scalar(e, "f1") == 99,
          "write after deletion does not leak")
    check(scalar(e, "f2") == 3 and scalar(e, "f3") == 4,
          "linear deletion keeps order")
    e = env("A = struct('a', {1, 2; 3, 4}); F = A; F(:, 1) = [];"
            "sz = size(F); v1 = F(1).a; v2 = F(2).a; na = numel(A);")
    check(list(np.asarray(e["sz"], dtype=float).ravel()) == [2, 1],
          "column deletion shape")
    check(scalar(e, "v1") == 2 and scalar(e, "v2") == 4
          and scalar(e, "na") == 4, "column deletion values")

    # whole-element assignment and broadcast
    e = env("A = struct('a', {1, 2, 3}); B = A;"
            "B(2) = struct('a', 99);"
            "a2 = A(2).a; b2 = B(2).a; b3 = B(3).a;")
    check(scalar(e, "a2") == 2 and scalar(e, "b2") == 99
          and scalar(e, "b3") == 3, "whole-element write, no leak")
    e = env("A = struct('a', {1, 2, 3}); B = A;"
            "B(1:3) = struct('a', 7);"
            "s = sum([A.a]); t = sum([B.a]);")
    check(scalar(e, "s") == 6 and scalar(e, "t") == 21,
          "broadcast whole-element write, no leak")
    e = env("A = struct('a', 0); A(3) = struct('a', 3);"
            "n = numel(A); g = isempty(A(2).a); v = A(3).a;")
    check(scalar(e, "n") == 3 and scalar(e, "g") == 1
          and scalar(e, "v") == 3, "whole-element growth fills []")

    # [S.x] = deal(...)
    e = env("A = struct('a', {1, 2, 3}); B = A;"
            "[B.a] = deal(10, 20, 30);"
            "s = sum([A.a]); t = sum([B.a]);")
    check(scalar(e, "s") == 6 and scalar(e, "t") == 60,
          "deal field write, no leak")

    # setfield / rmfield / orderfields leave the source alone
    e = env("A = struct('a', {1, 2}, 'b', {3, 4});"
            "B = setfield(A, 2, 'a', 99);"
            "C = rmfield(A, 'b'); D = orderfields(A, {'b', 'a'});"
            "a2 = A(2).a; b2 = B(2).a;"
            "hc = isfield(C, 'b'); ha = isfield(A, 'b');"
            "fn = fieldnames(D); first = fn{1};")
    check(scalar(e, "a2") == 2 and scalar(e, "b2") == 99,
          "setfield copies")
    check(scalar(e, "hc") == 0 and scalar(e, "ha") == 1,
          "rmfield copies")
    check(e["first"] == "b", "orderfields reorders the copy only")

    # struct held in a cell; write through the cell and through
    # an extracted alias
    e = env("S = struct('x', 1); C = {S}; T = C{1}; T.x = 9;"
            "sx = S.x; cx = C{1}.x; tx = T.x;")
    check(scalar(e, "sx") == 1 and scalar(e, "cx") == 1
          and scalar(e, "tx") == 9, "cell-held struct alias")
    e = env("S = struct('x', 1); C = {S}; C{1}.x = 9;"
            "sx = S.x; cx = C{1}.x;")
    check(scalar(e, "sx") == 1 and scalar(e, "cx") == 9,
          "write through cell content does not leak")

    # function argument: callee writes stay in the callee
    e = env("S = struct('a', {1, 2});"
            "out = bump(S); sx = S(1).a; ox = out(1).a;"
            "function r = bump(s); s(1).a = 99; r = s; end")
    check(scalar(e, "sx") == 1 and scalar(e, "ox") == 99,
          "function-argument struct is a value")

    # transpose then write
    e = env("A = struct('a', {1, 2, 3}); T = A'; T(2).a = 99;"
            "a2 = A(2).a; t2 = T(2).a; sz = size(T);")
    check(scalar(e, "a2") == 2 and scalar(e, "t2") == 99,
          "transpose-then-write does not leak")
    check(list(np.asarray(e["sz"], dtype=float).ravel()) == [3, 1],
          "transpose shape")

    # dynamic field name through an index
    e = env("A = struct('a', {1, 2}); B = A; f = 'a';"
            "B(1).(f) = 99; a1 = A(1).a; b1 = B(1).a;")
    check(scalar(e, "a1") == 1 and scalar(e, "b1") == 99,
          "dynamic field indexed write, no leak")

    # the bench shape at n = 2000: correctness only, no timing.
    # Element-by-element growth, field sums, and an alias write
    # at the far end after the build.
    e = env("v = 1:2000; t = struct('a', 0, 'b', 0);"
            "for i = 1:2000; t(i).a = v(i); t(i).b = v(i) * 2; end\n"
            "sm = sum([t.a]); smb = sum([t.b]); n = numel(t);"
            "u = t; u(2000).a = -1; u(1).b = -1;"
            "ta = t(2000).a; ua = u(2000).a;"
            "tb = t(1).b; ub = u(1).b; mid = t(1234).a;")
    check(scalar(e, "n") == 2000, "n=2000 build size")
    check(scalar(e, "sm") == 2001000, "n=2000 field a sum")
    check(scalar(e, "smb") == 4002000, "n=2000 field b sum")
    check(scalar(e, "mid") == 1234, "n=2000 middle element")
    check(scalar(e, "ta") == 2000 and scalar(e, "ua") == -1,
          "n=2000 alias write at far end does not leak")
    check(scalar(e, "tb") == 2 and scalar(e, "ub") == -1,
          "n=2000 alias write at near end does not leak")

    print(f"PASS {CHECKS}")


if __name__ == "__main__":
    main()
