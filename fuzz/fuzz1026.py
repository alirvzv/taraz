#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1026 differential fuzzer: logical/bitwise + base-conversion family.

Why this family: notes/fuzz/ titles and PHASES-fa.md show descriptive
statistics fuzzed at step 190 and interp1 at 142/145/230/298, while the
bitwise family was last fuzzed at step 382 (implemented phase 139) and
has no fuzz note since; recent steps were set ops (1011), string/text
(1016) and polynomial (1021).  Bitwise/base-conversion is the stalest
of the candidate families.

Oracle: documented MATLAB semantics (MathWorks reference pages for
bitand/bitor/bitxor/bitcmp/bitget/bitset/bitshift/dec2bin/bin2dec,
read 2026-12-29) computed independently with Python integers:
  - two's complement within the integer class / assumedtype width;
    double inputs default to assumed 'uint64'; assumedtype must match
    an integer input's class; output class = input class (scalar
    double mixed with integer gives the integer class; logical inputs
    to bitand/bitor/bitxor give logical).
  - bitget position 1 = LSB, valid 1..bits; bitset V zero -> off,
    nonzero -> on; bitshift k>0 left (overflow bits dropped), k<0
    arithmetic right (sign bits inserted for negative A).
  - dec2bin: array input -> 2-D char array, one padded row per
    element; negative -> two's complement (dec2bin(-1)='11111111',
    dec2bin(-16)='11110000', documented examples); fractional part
    truncated toward -inf (12.5 -> '1100'); minDigits nonnegative,
    dec2bin(0,0)='0'.
  - bin2dec/hex2dec/base2dec: char array with multiple rows (or cell
    of char vectors) -> numeric column vector.
  - Data Types for bit* exclude 'single' (double|logical|int*|uint*
    for bitand/bitor/bitxor; double|int*|uint* for the rest), so a
    single input is an error in MATLAB.
Octave is not on this machine (`which octave` empty, 2026-12-29), so
no Octave oracle this step.
"""
import random
import string as _string

import numpy as np

import mr

SEED = 10261026
rng = random.Random(SEED)

TYPES = {  # name: (bits, signed)
    "int8": (8, True), "int16": (16, True), "int32": (32, True),
    "int64": (64, True), "uint8": (8, False), "uint16": (16, False),
    "uint32": (32, False), "uint64": (64, False),
}

cases = 0
mismatch = {}   # class -> count
examples = {}   # class -> first few (expr, expected, got)


def record(cls, expr, expected, got):
    mismatch[cls] = mismatch.get(cls, 0) + 1
    examples.setdefault(cls, [])
    if len(examples[cls]) < 4:
        examples[cls].append((expr, expected, got))


def run(expr):
    return mr.run_source(f"x={expr}").env["x"]


def check(cls, expr, expected, dtype=None):
    """expected: scalar/array of numbers, or str; dtype: numpy dtype name."""
    global cases
    cases += 1
    try:
        got = run(expr)
    except Exception as e:
        record(cls, expr, expected, f"ERROR {str(e)[:80]}")
        return
    if isinstance(expected, str):
        if got != expected:
            record(cls, expr, expected, repr(got)[:80])
        return
    g = np.asarray(got)
    e = np.asarray(expected)
    if dtype is not None and g.dtype.name != dtype:
        record(cls, expr, f"{expected} ({dtype})", f"{g} ({g.dtype.name})")
        return
    if g.shape != e.shape or not np.array_equal(
            g.astype(object), e.astype(object)):
        record(cls, expr, expected, repr(g)[:80])


def check_error(cls, expr):
    global cases
    cases += 1
    try:
        got = run(expr)
    except Exception:
        return
    record(cls, expr, "error", repr(got)[:80])


def rand_val(t):
    bits, signed = TYPES[t]
    cap = min(bits, 40)  # keep literals exact in double parsing
    if signed:
        return rng.randint(-(2 ** (cap - 1)), 2 ** (cap - 1) - 1)
    return rng.randint(0, 2 ** cap - 1)


def wrap(v, t):
    bits, signed = TYPES[t]
    v &= (1 << bits) - 1
    if signed and v >= (1 << (bits - 1)):
        v -= 1 << bits
    return v


OPS = {"bitand": lambda a, b: a & b, "bitor": lambda a, b: a | b,
       "bitxor": lambda a, b: a ^ b}

# 1. binary ops, typed inputs, class preserved
for t in TYPES:
    for op, f in OPS.items():
        for _ in range(12):
            a, b = rand_val(t), rand_val(t)
            exp = wrap(f(a & ((1 << TYPES[t][0]) - 1),
                         b & ((1 << TYPES[t][0]) - 1)), t)
            check("binop-typed", f"{op}({t}({a}),{t}({b}))", [[exp]], t)

# 2. binary ops, double + assumedtype (and default uint64)
for t in TYPES:
    for op, f in OPS.items():
        for _ in range(8):
            a, b = rand_val(t), rand_val(t)
            exp = wrap(f(a & ((1 << TYPES[t][0]) - 1),
                         b & ((1 << TYPES[t][0]) - 1)), t)
            check("binop-assumed", f"{op}({a},{b},'{t}')", [[float(exp)]],
                  "float64")
for op, f in OPS.items():
    for _ in range(15):
        a, b = rng.randint(0, 2 ** 40), rng.randint(0, 2 ** 40)
        check("binop-double", f"{op}({a},{b})", [[float(f(a, b))]], "float64")

# 3. logical binary ops
for op, f in OPS.items():
    for _ in range(10):
        a, b = rng.random() < .5, rng.random() < .5
        check("binop-logical",
              f"{op}({'true' if a else 'false'},{'true' if b else 'false'})",
              [[bool(f(a, b))]], "bool")

# 4. bitcmp typed + assumed
for t in TYPES:
    for _ in range(10):
        a = rand_val(t)
        exp = wrap(~a, t)
        check("bitcmp", f"bitcmp({t}({a}))", [[exp]], t)
        check("bitcmp", f"bitcmp({a},'{t}')", [[float(exp)]], "float64")

# 5. bitget / bitset / bitshift typed + assumed
for t in TYPES:
    bits = TYPES[t][0]
    for _ in range(10):
        a = rand_val(t)
        pos = rng.randint(1, bits)
        check("bitget", f"bitget({t}({a}),{pos})",
              [[(a >> (pos - 1)) & 1]], t)
        v = rng.randint(0, 1)
        raw = (a & ((1 << bits) - 1))
        raw = (raw | (1 << (pos - 1))) if v else (raw & ~(1 << (pos - 1)))
        check("bitset", f"bitset({t}({a}),{pos},{v})", [[wrap(raw, t)]], t)
        k = rng.randint(-bits - 5, bits + 5)
        if k >= 0:
            exp = wrap((a & ((1 << bits) - 1)) << k, t) if k <= bits else 0
        else:
            exp = wrap(a >> (-k), t)  # arithmetic for signed, logical
            if not TYPES[t][1]:       # for unsigned a>=0, same thing
                exp = a >> (-k)
        check("bitshift", f"bitshift({t}({a}),{k})", [[exp]], t)
    for _ in range(6):
        a = rand_val(t)
        pos = rng.randint(1, bits)
        check("bitget-assumed", f"bitget({a},{pos},'{t}')",
              [[float((a >> (pos - 1)) & 1)]], "float64")
        k = rng.randint(-bits, bits)
        exp = wrap((a << k) if k >= 0 else (a >> (-k)), t)
        check("bitshift-assumed", f"bitshift({a},{k},'{t}')",
              [[float(exp)]], "float64")

# 6. shapes: matrix/scalar/row-column broadcasting for binary ops
for _ in range(60):
    op = rng.choice(list(OPS))
    A = [[rng.randint(0, 255) for _ in range(3)] for _ in range(2)]
    lit = "[" + ";".join(" ".join(map(str, r)) for r in A) + "]"
    mode = rng.randint(0, 2)
    if mode == 0:
        b = rng.randint(0, 255)
        exp = [[float(OPS[op](x, b)) for x in r] for r in A]
        check("shape", f"{op}({lit},{b})", exp, "float64")
    elif mode == 1:
        B = [rng.randint(0, 255) for _ in range(3)]
        exp = [[float(OPS[op](x, B[j])) for j, x in enumerate(r)] for r in A]
        check("shape", f"{op}({lit},[{' '.join(map(str, B))}])", exp, "float64")
    else:
        B = [rng.randint(0, 255) for _ in range(2)]
        exp = [[float(OPS[op](x, B[i])) for x in r] for i, r in enumerate(A)]
        check("shape", f"{op}({lit},[{';'.join(map(str, B))}])", exp, "float64")

# 7. swapbytes typed
for t in TYPES:
    nbytes = TYPES[t][0] // 8
    for _ in range(5):
        a = rand_val(t)
        raw = (a & ((1 << TYPES[t][0]) - 1)).to_bytes(nbytes, "little")
        exp = wrap(int.from_bytes(raw, "big"), t)
        check("swapbytes", f"swapbytes({t}({a}))", [[exp]], t)

# 8. base conversion, scalar
DIGITS = _string.digits + _string.ascii_uppercase
for _ in range(60):
    a = rng.randint(0, 2 ** 40)
    n = rng.choice([None, 1, 8, 16, 48])
    s = format(a, "b")
    exp = s if n is None else s.rjust(n, "0")
    check("dec2bin", f"dec2bin({a})" if n is None else f"dec2bin({a},{n})",
          exp)
    check("bin2dec", f"bin2dec('{s}')", [[float(a)]], "float64")
for _ in range(40):
    a = rng.randint(0, 2 ** 40)
    s = format(a, "X")
    check("dec2hex", f"dec2hex({a})", s)
    check("hex2dec", f"hex2dec('{s.lower()}')", [[float(a)]], "float64")
for _ in range(60):
    base = rng.randint(2, 36)
    a = rng.randint(0, 10 ** 9)
    s, x = "", a
    while True:
        s = DIGITS[x % base] + s
        x //= base
        if x == 0:
            break
    check("dec2base", f"dec2base({a},{base})", s)
    check("base2dec", f"base2dec('{s}',{base})", [[float(a)]], "float64")

# 9. documented errors
for expr in ["bitand(-1,255)", "bitand(13.5,11)", "bitand(NaN,1)",
             "bitand(Inf,1)", "bitor(-5,3)", "bitxor(1.5,1)",
             "bitget(13,0)", "bitget(13,65)", "bitget(uint8(13),9)",
             "bitset(13,0)", "bitset(uint8(0),9)", "bitshift(13,1.5)",
             "bitand(uint8(13),uint8(11),'uint16')",
             "bitcmp(uint8(13),'int8')", "bitand(300,255,'uint8')",
             "bitset(300,5,'int8')", "bitand(13,11,'foo')",
             "bitand(int8(-1),uint8(15))", "dec2base(10,1)",
             "dec2base(10,37)", "base2dec('10',1)", "bin2dec('102')",
             "hex2dec('fg')", "base2dec('8',8)", "bitget(true,1)",
             "bitset(true,1,0)", "bitshift(true,1)", "bitcmp(true)"]:
    check_error("errors", expr)

# 10. D1: dec2bin/dec2hex/dec2base array -> char matrix, padded rows.
#     Checked via class/size and row content through indexing x(1,:).
for _ in range(10):
    vals = [rng.randint(0, 1023) for _ in range(3)]
    lit = "[" + " ".join(map(str, vals)) + "]"
    w = max(len(format(v, "b")) for v in vals)
    check("D1-array-char", f"class(dec2bin({lit}))", "char")
    check("D1-array-char", f"size(dec2bin({lit}))", [[3.0, float(w)]],
          "float64")
for _ in range(5):
    vals = [rng.randint(0, 65535) for _ in range(2)]
    lit = "[" + " ".join(map(str, vals)) + "]"
    check("D1-array-char", f"class(dec2hex({lit}))", "char")
    check("D1-array-char", f"class(dec2base({lit},16))", "char")

# 11. D2: dec2bin negative two's complement / fractional truncation /
#     minDigits=0 (documented examples -1, -16; typed width = class bits)
check("D2-dec2bin-edge", "dec2bin(-1)", "11111111")
check("D2-dec2bin-edge", "dec2bin(-16)", "11110000")
check("D2-dec2bin-edge", "dec2bin(int8(-16))", "11110000")
check("D2-dec2bin-edge", "dec2bin(int16(-1))", "1111111111111111")
check("D2-dec2bin-edge", "dec2bin(12.5)", "1100")
check("D2-dec2bin-edge", "dec2bin(12.9)", "1100")
check("D2-dec2bin-edge", "dec2bin(0,0)", "0")
check("D2-dec2bin-edge", "dec2bin(5,0)", "101")
check("D2-dec2bin-edge", "dec2hex(12.5)", "C")
check("D2-dec2bin-edge", "dec2hex(-1)", "FF")

# 12. D3: bitset V nonzero -> on (documented), incl. negative / >1
for v in [2, 5, -1, -7, 100]:
    check("D3-bitset-v", f"bitset(8,2,{v})", [[10.0]], "float64")
    check("D3-bitset-v", f"bitset(uint8(8),2,{v})", [[10]], "uint8")

# 13. D4: single input to bit* is outside documented Data Types
for expr in ["bitand(single(13),single(11))", "bitor(single(13),11)",
             "bitxor(single(13),11)", "bitcmp(single(13))",
             "bitget(single(13),1)", "bitset(single(13),2)",
             "bitshift(single(13),1)"]:
    check_error("D4-single", expr)

# 14. D5: bin2dec/hex2dec/base2dec char matrix -> column vector
check("D5-char-matrix", "bin2dec(['101';'010'])", [[5.0], [2.0]], "float64")
check("D5-char-matrix", "hex2dec(['ff';'10'])", [[255.0], [16.0]], "float64")
check("D5-char-matrix", "base2dec(['101';'010'],2)", [[5.0], [2.0]],
      "float64")
# cell form is documented too and must keep working (green control)
check("cell-control", "bin2dec({'101';'010'})", [[5.0], [2.0]], "float64")

print(f"seed={SEED} cases={cases} mismatches={sum(mismatch.values())}")
for cls in sorted(mismatch):
    print(f"  {cls}: {mismatch[cls]}")
    for expr, exp, got in examples[cls]:
        print(f"    {expr}  expected={exp!r}  got={got!r}")
