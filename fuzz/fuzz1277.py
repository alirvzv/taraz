#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1277 differential fuzzer: logical / bitwise, deep pass (Lane 2).

Family choice: the last dedicated logical/bitwise fuzz was step 1026
(1,560 cases, bit ops + base conversion only; its five defect classes
are still open and are NOT recounted here), older than every family
fuzzed since (array manipulation 1046, rounding 1051, elementary math
1067, FFT 1078, text file I/O 1083, containers 1089, table 1126,
categorical 1130, sparse 1205, ODE 1198, optimization 1147) and than
the recent lanes (strings 1211 .. datetime 1271).  This pass targets
the surfaces 1026 left thin: element-wise logical operators and
functions (& | ~ xor and or not), all/any reductions (dim/vecdim/
'all'/empty/3-D/sparse/complex), logical() conversion, true/false
creation, nnz, short-circuit &&/||, and a fresh random re-fuzz of the
bitwise/base-conversion core against a Python integer oracle.

Oracle: Python integers / NumPy truth semantics where they coincide,
and documented MATLAB semantics read this run from MathWorks pages:
any (ignores NaN elements; dim/vecdim/'all'; Data Types include
char; complex support yes), all (same forms), logical (nonzero -> 1,
zero -> 0; complex values and NaNs are a conversion error; Data
Types include char), not (Data Types include char), and (compatible
sizes, implicit expansion), bitshift (double treated as uint64
unless assumedtype; k may be an array), dec2bin/dec2hex (input may
be numeric, char or logical; char treated as its Unicode value),
swapbytes (full, noncomplex, numeric; Data Types single/double/
int*/uint* only), zeros/ones (typename and 'like',p forms; class
support page: zeros(2,3,'uint8'), zeros(2,3,'like',p); true/false
are array-creation functions with prototype support).

Defect classes (documented MATLAB semantics, fresh this pass):
  D01 any() treats NaN as nonzero instead of ignoring it:
      any([0 NaN]) and any(NaN) return true, documented false
      (all() already ignores NaN correctly).
  D02 char input rejected or mangled where Data Types list char:
      all/any/logical error on char, ~'a' errors, not(char([0 97]))
      returns a scalar, dec2bin/dec2hex/dec2base error on char.
  D03 logical(complex(...)) accepted instead of the documented
      conversion error (logical(NaN) already errors correctly).
  D04 array-creation type specification rejected: ones/zeros/eye
      with an integer or single typename, and ones/zeros/true/false
      with the 'like',p prototype form, all error (only 'double'
      and 'logical' typenames work; rand 'like' works).
  D05 surplus arguments silently accepted: all/any with a third
      argument (dim plus 'all', or two dims), not(x,extra),
      nnz(x,extra), islogical(x,extra).
Oracle-uncertain classes (counted separately, NOT defects):
  O01 complex operands to & | xor not && accepted (the and/or/xor/
      not pages list no complex support, but no explicit error is
      documented either).
  O02 all/any vecdim with duplicate dims, empty vecdim error,
      'ALL' uppercase accepted, logical dim accepted.
  O03 bitmax('uint8') typed form accepted (bitmax is documented
      with no argument in current MATLAB).
  O04 dec2base of a negative or fractional value errors (dec2bin/
      dec2hex two's-complement/truncation is step 1026's D2, not
      recounted; dec2base's own contract was not read this run).
Not asserted: table/timetable/categorical/datetime operands (error
is the documented-type outcome), tall/GPU arrays, fi objects.
"""
import random
import struct
from collections import Counter

import numpy as np

import mr

SEED = 12771277
CASES = 0
ELEMENTS = 0
MISMATCHES = []
CASES_BY_CLS = Counter()
rng = random.Random(SEED)

INT_CLASSES = [("int8", 8, True), ("int16", 16, True),
               ("int32", 32, True), ("int64", 64, True),
               ("uint8", 8, False), ("uint16", 16, False),
               ("uint32", 32, False), ("uint64", 64, False)]


def record(cls, label, src, got, want):
    MISMATCHES.append((cls, label, src, str(got)[:110], str(want)[:110]))


def norm(got):
    data = getattr(got, "data", got)
    if isinstance(data, str):
        return data.rstrip()
    a = np.asarray(data)
    if a.dtype.kind in "US":
        return [str(x).rstrip() for x in a.ravel()]
    return a


def same(got, want):
    global ELEMENTS
    g, w = norm(got), want
    if isinstance(w, str):
        ELEMENTS += 1
        return g == w
    w = np.asarray(w, dtype=float)
    ELEMENTS += int(w.size)
    if not isinstance(g, np.ndarray):
        return False
    if g.shape != w.shape:
        return False
    g = g.astype(float)
    return bool(np.all(np.isclose(g, w, rtol=1e-9, atol=1e-7,
                                  equal_nan=True)))


def check(cls, label, src, want, var="y"):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        got = mr.run_source(src).env[var]
    except Exception as e:  # noqa: BLE001
        record(cls, label, src, "ERR " + str(e)[:90], want)
        return
    if not same(got, want):
        record(cls, label, src, repr(norm(got))[:110], want)


def check_err(cls, label, src):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    record(cls, label, src, "no error", "error expected")


def mvec(vals):
    return "[" + " ".join(repr(float(v)) for v in vals) + "]"


def truth(v):
    return 1.0 if v != 0 else 0.0  # NaN != 0 is True, as in MATLAB &


# ------------------------------------------- S01 element-wise logical ops
POOL = [0.0, 1.0, -1.0, 2.0, -0.5, float("inf"), float("-inf"),
        float("nan")]
for i in range(260):
    n = rng.randint(1, 6)
    a = [rng.choice(POOL) for _ in range(n)]
    b = [rng.choice(POOL) for _ in range(n)]
    op = rng.choice(["&", "|"])
    want = [[truth(x) and truth(y) if op == "&"
             else truth(x) or truth(y) for x, y in zip(a, b)]]
    want = [[float(v) for v in want[0]]]
    check("S01", f"op-{i}", f"y={mvec(a)} {op} {mvec(b)};", want)
    fn = rng.choice(["and", "or", "xor"])
    if fn == "and":
        w = [float(truth(x) and truth(y)) for x, y in zip(a, b)]
    elif fn == "or":
        w = [float(truth(x) or truth(y)) for x, y in zip(a, b)]
    else:
        w = [float(truth(x) != truth(y)) for x, y in zip(a, b)]
    check("S01", f"fn-{i}", f"y={fn}({mvec(a)},{mvec(b)});", [w])
    check("S01", f"not-{i}", f"y=~{mvec(a)};",
          [[float(not truth(x)) for x in a]])
    check("S01", f"notfn-{i}", f"y=not({mvec(b)});",
          [[float(not truth(x)) for x in b]])
for i in range(120):  # broadcasting: row vs column, scalar vs matrix
    r = [rng.choice(POOL[:5]) for _ in range(3)]
    c = [rng.choice(POOL[:5]) for _ in range(2)]
    want = [[float(truth(x) and truth(y)) for y in r] for x in c]
    check("S01", f"bcast-{i}",
          f"y=[{c[0]!r};{c[1]!r}] & {mvec(r)};", want)
    s = rng.choice(POOL[:5])
    check("S01", f"scalar-{i}", f"y={mvec(r)} | {s!r};",
          [[float(truth(x) or truth(s)) for x in r]])
for i in range(80):  # typed operands keep logical output
    cls = rng.choice(["uint8", "int16", "single", "logical"])
    a = [rng.randint(0, 3) for _ in range(4)]
    b = [rng.randint(0, 3) for _ in range(4)]
    if cls == "logical":
        ea = "logical(" + mvec(a) + ")"
        eb = "logical(" + mvec(b) + ")"
    else:
        ea, eb = f"{cls}({mvec(a)})", f"{cls}({mvec(b)})"
    check("S01", f"typed-{i}", f"y=xor({ea},{eb});",
          [[float(bool(x) != bool(y)) for x, y in zip(a, b)]])
    check("S01", f"typedcls-{i}", f"y=class({ea} & {eb});", "logical")

# ------------------------------------------------------- S02 all/any core
for i in range(200):
    rows, cols = rng.randint(1, 4), rng.randint(1, 4)
    a = np.array([[rng.choice([0.0, 1.0, 2.0, -3.0])
                   for _ in range(cols)] for _ in range(rows)])
    src_a = "[" + ";".join(" ".join(repr(float(v)) for v in row)
                           for row in a) + "]"
    fn = rng.choice(["all", "any"])
    red = np.all if fn == "all" else np.any
    check("S02", f"default-{i}", f"y={fn}({src_a});",
          red(a != 0, axis=0).astype(float).reshape(1, -1).tolist()
          if rows > 1 else [[float(red(a != 0))]])
    dim = rng.choice([1, 2, 3])
    if dim == 3:
        want = (a != 0).astype(float).tolist()
    else:
        want = red(a != 0, axis=dim - 1).astype(float)
        want = want.reshape(1, -1) if dim == 1 else want.reshape(-1, 1)
        want = want.tolist()
    check("S02", f"dim-{i}", f"y={fn}({src_a},{dim});", want)
    check("S02", f"allopt-{i}", f"y={fn}({src_a},'all');",
          [[float(red(a != 0))]])
    check("S02", f"vecdim-{i}", f"y={fn}({src_a},[1 2]);",
          [[float(red(a != 0))]])
for i in range(60):  # 3-D, empty, sparse, complex, typed
    a = np.array([rng.choice([0.0, 1.0]) for _ in range(8)]).reshape(2, 2, 2)
    flat = " ".join(repr(float(v)) for v in a.ravel(order="F"))
    fn = rng.choice(["all", "any"])
    red = np.all if fn == "all" else np.any
    dim = rng.choice([1, 2, 3])
    want = red(a != 0, axis=dim - 1).astype(float)
    check("S02", f"3d-{i}",
          f"y=squeeze({fn}(reshape([{flat}],2,2,2),{dim}));",
          want.tolist())
    m = np.array([[rng.choice([0.0, 1.0]) for _ in range(2)]
                  for _ in range(2)])
    src_m = "[" + ";".join(" ".join(repr(float(v)) for v in row)
                           for row in m) + "]"
    check("S02", f"sparse-{i}", f"y={fn}(sparse({src_m}));",
          red(m != 0, axis=0).astype(float).reshape(1, -1).tolist())
    z = [complex(rng.choice([0, 1]), rng.choice([0, 2]))
         for _ in range(3)]
    src_z = "[" + " ".join(f"({v.real}+{v.imag}i)" for v in z) + "]"
    check("S02", f"complex-{i}", f"y={fn}({src_z});",
          [[float(red([v != 0 for v in z]))]])
for shape, dim, want_all, want_any in [
        ("zeros(0,3)", None, [[1, 1, 1]], [[0, 0, 0]]),
        ("zeros(3,0)", None, [[]], [[]]),
        ("zeros(0,3)", 2, np.empty((0, 1)), np.empty((0, 1))),
        ("[]", None, [[1]], [[0]]),
        ("zeros(2,0,3)", 1, np.empty((1, 0, 3)),
         np.empty((1, 0, 3)))]:
    for fn, want in [("all", want_all), ("any", want_any)]:
        arg = f",{dim}" if dim else ""
        check("S02", f"empty-{fn}-{shape}",
              f"y={fn}({shape}{arg});", want)
for i in range(40):  # all() already ignores NaN: green witness
    a = [rng.choice([1.0, 2.0, float("nan")]) for _ in range(4)]
    check("S02", f"allnan-{i}", f"y=all({mvec(a)});", [[1.0]])
    b = [rng.choice([0.0, float("nan")]) for _ in range(4)]
    b[rng.randrange(4)] = 0.0
    check("S02", f"allnan0-{i}", f"y=all({mvec(b)});", [[0.0]])

# ------------------------------------- S03 logical()/true/false/nnz/misc
for i in range(160):
    a = [rng.choice(POOL[:6]) for _ in range(rng.randint(1, 5))]
    check("S03", f"logical-{i}", f"y=logical({mvec(a)});",
          [[truth(v) for v in a]])
    check("S03", f"nnz-{i}", f"y=nnz({mvec(a)});",
          [[float(sum(1 for v in a if v != 0))]])
    check("S03", f"sumlog-{i}", f"y=sum(logical({mvec(a)}));",
          [[float(sum(1 for v in a if v != 0))]])
check_err("S03", "logical-nan", "y=logical(NaN);")
check_err("S03", "logical-nan-arr", "y=logical([1 NaN]);")
for i in range(60):
    r, c = rng.randint(0, 4), rng.randint(0, 4)
    check("S03", f"true-{i}", f"y=size(true({r},{c}));",
          [[float(r), float(c)]])
    check("S03", f"false-{i}", f"y=nnz(false({r},{c}));", [[0.0]])
    check("S03", f"truevec-{i}", f"y=size(true([{r} {c}]));",
          [[float(r), float(c)]])
    check("S03", f"islogical-{i}",
          f"y=[islogical(true) islogical(1) islogical('a')];",
          [[1.0, 0.0, 0.0]])
check("S03", "true-scalar", "y=[true false];", [[1.0, 0.0]])
check("S03", "class-true", "y=class(true(2));", "logical")
check_err("S03", "true-neg", "y=true(-1);")
check_err("S03", "true-frac", "y=true(1.5);")

# ------------------------------------------------- S04 bitwise core fresh
def wrap(v, bits, signed):
    v &= (1 << bits) - 1
    if signed and v >= (1 << (bits - 1)):
        v -= 1 << bits
    return v


for i in range(220):
    cls, bits, signed = rng.choice(INT_CLASSES)
    lo = -(1 << (bits - 1)) if signed else 0
    hi = (1 << (bits - 1)) - 1 if signed else (1 << bits) - 1
    a = rng.randint(max(lo, -100000), min(hi, 100000))
    b = rng.randint(max(lo, -100000), min(hi, 100000))
    op = rng.choice(["bitand", "bitor", "bitxor"])
    want = {"bitand": a & b, "bitor": a | b, "bitxor": a ^ b}[op]
    check("S04", f"typed-{i}", f"y=double({op}({cls}({a}),{cls}({b})));",
          [[float(wrap(want, bits, signed))]])
    check("S04", f"typedcls-{i}", f"y=class({op}({cls}({a}),{cls}({b})));",
          cls)
    pos = rng.randint(1, bits)
    check("S04", f"bitget-{i}", f"y=double(bitget({cls}({a}),{pos}));",
          [[float((a >> (pos - 1)) & 1)]])
    v = rng.randint(0, 1)
    want_set = (a | (1 << (pos - 1))) if v else (a & ~(1 << (pos - 1)))
    check("S04", f"bitset-{i}",
          f"y=double(bitset({cls}({a}),{pos},{v}));",
          [[float(wrap(want_set, bits, signed))]])
    k = rng.randint(-bits - 2, bits + 2)
    if k >= 0:
        want_shift = wrap(a << k, bits, signed) if k < bits + 64 else 0
        if k >= bits:
            want_shift = 0
    else:
        want_shift = a >> (-k)  # arithmetic for signed, logical else
    check("S04", f"bitshift-{i}",
          f"y=double(bitshift({cls}({a}),{k}));",
          [[float(wrap(want_shift, bits, signed))]])
    check("S04", f"bitcmp-{i}", f"y=double(bitcmp({cls}({a})));",
          [[float(wrap(~a, bits, signed))]])
for i in range(120):  # double + assumedtype, array k / pos
    cls, bits, signed = rng.choice(INT_CLASSES)
    lo = -(1 << (bits - 1)) if signed else 0
    hi = (1 << (bits - 1)) - 1 if signed else (1 << bits) - 1
    a = rng.randint(max(lo, -5000), min(hi, 5000))
    b = rng.randint(max(lo, -5000), min(hi, 5000))
    check("S04", f"assumed-{i}",
          f"y=bitand({a},{b},'{cls}');",
          [[float(wrap(a & b, bits, signed))]])
    ks = [rng.randint(-4, 8) for _ in range(3)]
    want = []
    for k in ks:
        w = (a << k) if k >= 0 else (a >> (-k))
        want.append(float(wrap(w, bits, signed)) if abs(k) < bits
                    else (0.0 if k > 0 else float(wrap(a >> (-k),
                                                       bits, signed))))
    check("S04", f"shiftarr-{i}",
          f"y=bitshift({a},{mvec(ks)},'{cls}');", [want])
    poss = [rng.randint(1, bits) for _ in range(4)]
    check("S04", f"getarr-{i}",
          f"y=bitget({a},{mvec(poss)},'{cls}');",
          [[float((a >> (p - 1)) & 1) for p in poss]])
for i in range(60):  # swapbytes vs struct oracle
    cls, bits, signed = rng.choice(
        [c for c in INT_CLASSES if c[1] > 8])
    lo = -(1 << (bits - 1)) if signed else 0
    hi = (1 << (bits - 1)) - 1 if signed else (1 << bits) - 1
    a = rng.randint(max(lo, -1000000), min(hi, 1000000))
    fmt = {16: "h", 32: "i", 64: "q"}[bits]
    if not signed:
        fmt = fmt.upper()
    want = struct.unpack("<" + fmt,
                         struct.pack(">" + fmt, a))[0]
    check("S04", f"swap-{i}", f"y=double(swapbytes({cls}({a})));",
          [[float(want)]])
    check("S04", f"swapcls-{i}", f"y=class(swapbytes({cls}({a})));", cls)
check_err("S04", "swap-logical", "y=swapbytes(true);")
check_err("S04", "swap-complex", "y=swapbytes(complex(1,2));")
check_err("S04", "swap-char", "y=swapbytes('ab');")
check_err("S04", "bitget-logical", "y=bitget(true,1);")
check_err("S04", "bitget-pos0", "y=bitget(13,0);")
check_err("S04", "bitset-wide", "y=bitset(uint8(8),9);")

# ------------------------------------------------ S05 base conversion core
DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def to_base(v, base):
    if v == 0:
        return "0"
    out = ""
    while v:
        out = DIGITS[v % base] + out
        v //= base
    return out


for i in range(200):
    v = rng.randint(0, 10 ** rng.randint(1, 12))
    base = rng.randint(2, 36)
    s = to_base(v, base)
    check("S05", f"dec2base-{i}", f"y=dec2base({v},{base});", s)
    check("S05", f"base2dec-{i}", f"y=base2dec('{s}',{base});",
          [[float(v)]])
    w = rng.randint(1, 20)
    check("S05", f"dec2bin-{i}", f"y=dec2bin({v},{w});",
          to_base(v, 2).rjust(w, "0"))
    check("S05", f"dec2hex-{i}", f"y=dec2hex({v},{w});",
          to_base(v, 16).rjust(w, "0"))
    check("S05", f"bin2dec-{i}", f"y=bin2dec('{to_base(v, 2)}');",
          [[float(v)]])
    check("S05", f"hex2dec-{i}", f"y=hex2dec('{to_base(v, 16)}');",
          [[float(v)]])
for i in range(40):  # cellstr rows, logical input, invalid digits
    vs = [rng.randint(0, 255) for _ in range(3)]
    check("S05", f"cellbin-{i}",
          "y=bin2dec({" + ";".join(f"'{to_base(v, 2)}'" for v in vs)
          + "});", [[float(v)] for v in vs])
    check("S05", f"cellhex-{i}",
          "y=hex2dec({" + ";".join(f"'{to_base(v, 16)}'" for v in vs)
          + "});", [[float(v)] for v in vs])
check("S05", "dec2bin-logical", "y=dec2bin(true);", "1")
check_err("S05", "bin2dec-bad", "y=bin2dec('102');")
check_err("S05", "base2dec-base1", "y=base2dec('10',1);")
check_err("S05", "base2dec-base37", "y=base2dec('10',37);")
check_err("S05", "hex2dec-bad", "y=hex2dec('fg');")

# --------------------------------------------------- S06 short-circuit ops
for i in range(80):
    a, b = rng.choice(POOL[:6]), rng.choice(POOL[:6])
    check("S06", f"andsc-{i}", f"y={a!r} && {b!r};",
          [[float(truth(a) and truth(b))]])
    check("S06", f"orsc-{i}", f"y={a!r} || {b!r};",
          [[float(truth(a) or truth(b))]])
check("S06", "sc-skip-and", "y=0 && undefinedvar1277;", [[0.0]])
check("S06", "sc-skip-or", "y=1 || undefinedvar1277;", [[1.0]])
check_err("S06", "sc-nonscalar", "y=[1 1] && 1;")
check_err("S06", "sc-empty", "y=[] && 1;")
check_err("S06", "sc-char", "y='a' && 1;")

# ------------------------------------------------------------- D01 any NaN
for i in range(60):
    a = [rng.choice([0.0, float("nan")]) for _ in range(rng.randint(1, 5))]
    check("D01", f"any-nan-{i}", f"y=any({mvec(a)});", [[0.0]])
    check("D01", f"any-nan-all-{i}", f"y=any({mvec(a)},'all');", [[0.0]])
check("D01", "any-nan-scalar", "y=any(NaN);", [[0.0]])
check("D01", "any-nan-col", "y=any([0;NaN]);", [[0.0]])
check("D01", "any-nan-single", "y=any(single([0 NaN]));", [[0.0]])

# ------------------------------------------------------------ D02 char in
for i in range(40):
    codes = [rng.choice([0, 32, 65, 97, 255]) for _ in range(3)]
    src = "char([" + " ".join(str(c) for c in codes) + "])"
    check("D02", f"logical-char-{i}", f"y=logical({src});",
          [[float(c != 0) for c in codes]])
    check("D02", f"not-char-{i}", f"y=not({src});",
          [[float(c == 0) for c in codes]])
    check("D02", f"all-char-{i}", f"y=all({src});",
          [[float(all(c != 0 for c in codes))]])
    check("D02", f"any-char-{i}", f"y=any({src});",
          [[float(any(c != 0 for c in codes))]])
    v = rng.randint(0, 255)
    check("D02", f"dec2bin-char-{i}", f"y=dec2bin(char({v}));",
          to_base(v, 2))
    check("D02", f"dec2hex-char-{i}", f"y=dec2hex(char({v}));",
          to_base(v, 16))
check("D02", "tilde-char", "y=~'a';", [[0.0]])

# ------------------------------------------------------- D03 logical cx
for i in range(30):
    re_, im_ = rng.randint(-3, 3), rng.randint(-3, 3)
    check_err("D03", f"logical-complex-{i}",
              f"y=logical(complex({re_},{im_}));")
check_err("D03", "logical-complex-arr", "y=logical([1+1i 0]);")

# ---------------------------------------------- D04 typename / like forms
for cls in ["single", "int8", "int16", "int32", "int64",
            "uint8", "uint16", "uint32", "uint64"]:
    for fn in ["ones", "zeros", "eye"]:
        check("D04", f"typename-{fn}-{cls}",
              f"y=class({fn}(2,3,'{cls}'));", cls)
        check("D04", f"typename1-{fn}-{cls}",
              f"y=class({fn}('{cls}'));", cls)
for fn, proto, cls in [("ones", "uint8(1)", "uint8"),
                       ("zeros", "single(1)", "single"),
                       ("ones", "true", "logical"),
                       ("zeros", "int16(1)", "int16"),
                       ("eye", "uint8(1)", "uint8"),
                       ("true", "true", "logical"),
                       ("false", "false", "logical"),
                       ("true", "sparse(true)", "logical")]:
    check("D04", f"like-{fn}-{cls}",
          f"y=class({fn}(2,3,'like',{proto}));", cls)
    check("D04", f"like-sz-{fn}-{cls}",
          f"y=size({fn}(2,3,'like',{proto}));", [[2.0, 3.0]])
check("D04", "like-sparse", "y=issparse(zeros(2,3,'like',sparse(1)));",
      [[1.0]])
check("D04", "like-complex", "y=isreal(zeros(2,'like',complex(1,1)));",
      [[0.0]])

# ------------------------------------------------------- D05 surplus args
check_err("D05", "all-dim-all", "y=all([1 2],2,'all');")
check_err("D05", "any-all-dim", "y=any([1 2],'all',2);")
check_err("D05", "all-two-dims", "y=all([1 0],1,2);")
check_err("D05", "any-two-opts", "y=any([1 0],'all','all');")
check_err("D05", "not-extra", "y=not(1,2);")
check_err("D05", "nnz-extra", "y=nnz([1 0],2);")
check_err("D05", "islogical-extra", "y=islogical(true,true);")
for i in range(20):
    a = [rng.randint(0, 1) for _ in range(3)]
    check_err("D05", f"all-extra-{i}", f"y=all({mvec(a)},1,2);")
    check_err("D05", f"not-extra-{i}", f"y=not({a[0]},{a[1]});")

# -------------------------------------------------- O01..O04 uncertain
for i in range(20):
    z = complex(rng.randint(-2, 2), rng.randint(-2, 2))
    check("O01", f"complex-and-{i}", f"y=({z.real}+{z.imag}i) & 1;",
          [[float(z != 0)]])
    check("O01", f"complex-not-{i}", f"y=~({z.real}+{z.imag}i);",
          [[float(z == 0)]])
check("O02", "vecdim-dup", "y=all([1 2;3 4],[1 1]);", [[1.0, 1.0]])
check_err("O02", "vecdim-empty", "y=all([1 2],[]);")
check("O02", "all-upper", "y=all([1 2],'ALL');", [[1.0]])
check("O02", "dim-logical", "y=all([1 2],true);", [[1.0, 1.0]])
check("O03", "bitmax-typed", "y=double(bitmax('uint8'));", [[255.0]])
check_err("O04", "dec2base-neg", "y=dec2base(-1,16);")
check_err("O04", "dec2base-frac", "y=dec2base(12.5,16);")

if __name__ == "__main__":
    by_cls = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(CASES_BY_CLS):
        print(f"{cls}: cases={CASES_BY_CLS[cls]} "
              f"mismatches={by_cls.get(cls, 0)}")
    for cls, label, src, got, want in MISMATCHES[:40]:
        print(f"[{cls}] {label}: {src} got={got} want={want}")
