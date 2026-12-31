#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1263 differential fuzzer: JSON encode/decode family (Lane 2).

Family choice: JSON interchange (jsonencode/jsondecode plus the
documented matlab.net.base64encode/base64decode neighbours) is
genuinely uncovered -- grep over notes/fuzz/ and fuzz/fuzz*.py finds
zero prior mentions of jsonencode, jsondecode, PrettyPrint,
ConvertInfAndNaN or base64 (checked this run), while recent lanes
covered image (1257), graph (1250), dense linear algebra (1244),
signal (1238), interpolation (1231), descriptive statistics (1224)
and, before that, distributions (1171), hypothesis tests (1178),
supervised ML (1185), clustering (1192), ODE (1198), sparse (1205),
strings (1211) and polynomials (1218).  jsonencode/jsondecode exist
in Taraz (exist == 5), so the surface is implemented but never fuzzed.

Oracle: Python's json module for JSON syntax/values plus documented
MATLAB semantics read this run from the MathWorks jsonencode and
jsondecode reference pages:
- encode: scalar -> bare literal; numeric/logical/string vector
  (row OR column) -> flat array; matrix -> nested arrays, one inner
  array per row; char vector -> string, char array -> array of
  strings (one per row), empty char '' -> '""'; string scalar ->
  string, <missing> (string(nan)) -> null; cell scalar -> 1-element
  array, cell vector -> array, 2-D cell array -> flattened to a
  single dimension in column-major order ({1 2;3 4} -> [1,3,2,4]);
  scalar struct -> object, struct vector -> array of objects, 2-D
  struct array -> nested array of objects; table -> array of row
  objects; datetime/categorical -> strings via the string method
  (datetime(2015,4,8) -> "08-Apr-2015"); containers.Map -> object;
  NaN/Inf/-Inf -> null by default, literal NaN/Infinity/-Infinity
  with ConvertInfAndNaN=false; PrettyPrint indents two spaces;
  complex and sparse are not supported (error); documented examples
  write integer-valued numbers without a decimal point ('[1,2,3]',
  '[[1,0],[0,1]]', "Width": 800).
- decode: object -> scalar struct with field names made valid by
  matlab.lang.makeValidName; array of numbers -> double COLUMN
  vector (null element -> NaN); array of booleans -> logical column;
  array of strings -> cell column of char vectors; array of objects
  with the same fields -> struct array (N-by-1), different fields or
  mixed types -> cell column; nested numeric arrays -> matrix with
  inner arrays as rows; lone null -> [] (0-by-0); string -> char
  vector; invalid JSON text -> error.
Encode comparisons are semantic (Python json.loads of Taraz text vs
the oracle structure) except where the documentation fixes the exact
text (integer formatting, D01; PrettyPrint indentation, green S09).
Exact non-integer number text (%.15g vs shortest round-trip) is not
documented, so it is oracle-uncertain (O01), not a defect.

Defect classes (documented MATLAB semantics):
  D01 integer-valued numbers encode with a trailing .0 ('[1.0,2.0]'
      for documented '[1,2]'), including integer classes and -0.
  D02 column vectors (numeric/logical/string/cell) encode as nested
      one-element arrays instead of a flat array.
  D03 char matrix encodes only its first row instead of an array of
      row strings.
  D04 2-D cell array encodes as nested row arrays instead of the
      documented column-major flattening.
  D05 ConvertInfAndNaN option is rejected as unknown.
  D06 <missing> string encodes as "NaN" instead of null.
  D07 categorical scalar/vector/matrix encode errors (documented
      string / array of strings).
  D08 containers.Map encode errors (documented object).
  D09 datetime encodes ISO-like "2015-04-08 00:00:00" instead of the
      documented string-method form "08-Apr-2015".
  D10 jsondecode arrays come back as rows (1-by-N) instead of the
      documented columns (N-by-1): numeric, logical, cellstr,
      struct-array and mixed-cell forms.
  D11 jsondecode of nested boolean arrays returns a cell array
      instead of a logical matrix.
  D12 makeValidName collisions (e.g. keys "a b" and "a_b") produce a
      struct with duplicate field names and a lost value instead of
      unique field names.
  D13 documented matlab.net.base64encode / base64decode are absent
      (exist == 0).
  D14 table cellstr variable encodes each entry wrapped in a
      one-element array ({"Name":["Jones"]}) instead of the
      documented plain string ({"Name":"Jones"}); string and
      logical table variables encode correctly.
Oracle-uncertain classes (counted separately, NOT defects):
  O01 exact text of non-integer / extreme numbers (1/3, pi, single,
      uint64 max, int64 min, 1e20) vs a %.15g model.
  O02 duration encode (fraction of days vs string).
  O03 jsondecode of 3-D nested numeric arrays (cell vs 3-D double).
  O04 jsondecode of nested string arrays (cell of cells vs cell
      matrix).
  O05 jsondecode accepting bare NaN/Infinity literals.
  O06 jsondecode of [null,null] element type.
  O07 jsondecode of nested empty arrays ([[]], [[],[]]).
Not asserted: readstruct/writestruct file round-trips, exact error
text, object/enumeration encoding, name=value option syntax (parser
surface, not JSON), recursive structures.
"""
import json as _json
from collections import Counter

import numpy as np

import mr

SEED = 12631263
CASES = 0
ELEMENTS = 0
MISMATCHES = []
CASES_BY_CLS = Counter()
rng = np.random.default_rng(SEED)

WORDS = ["alpha", "beta", "gamma", "delta", "x", "hello world", "a'b",
         'say "hi"', "back\\slash", "tab\there", "line\nbreak",
         "سلام", "café", "naïve", "", " ", "trailing ", "0", "true",
         "null", "[1,2]", "a,b;c", "ünïcödé", "emoji😀"]


def record(cls, label, src, got, want):
    MISMATCHES.append((cls, label, src, str(got)[:110], str(want)[:110]))


def deep_same(got, want):
    """Semantic JSON equality; counts compared leaf elements."""
    global ELEMENTS
    if isinstance(want, dict):
        return (isinstance(got, dict) and set(got) == set(want)
                and all(deep_same(got[k], want[k]) for k in want))
    if isinstance(want, list):
        return (isinstance(got, list) and len(got) == len(want)
                and all(deep_same(g, w) for g, w in zip(got, want)))
    ELEMENTS += 1
    if isinstance(want, bool) or isinstance(got, bool):
        return got is want
    if want is None or got is None:
        return got is want
    if isinstance(want, (int, float)) and isinstance(got, (int, float)):
        return abs(float(got) - float(want)) <= 1e-9 * max(1.0, abs(want))
    return got == want


def check_encode(cls, label, expr, want, options=""):
    """y = jsonencode(expr[, options]); semantic compare."""
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    src = f"y=jsonencode({expr}{options});"
    try:
        txt = mr.run_source(src).env["y"]
    except Exception as e:  # noqa: BLE001
        record(cls, label, src, "ERROR: " + str(e)[:80], want)
        return
    try:
        got = _json.loads(txt)
    except Exception:  # noqa: BLE001
        record(cls, label, src, "unparsable: " + str(txt)[:80], want)
        return
    if not deep_same(got, want):
        record(cls, label, src, txt, want)


def check_encode_text(cls, label, expr, want_text, options=""):
    global CASES, ELEMENTS
    CASES += 1
    CASES_BY_CLS[cls] += 1
    ELEMENTS += 1
    src = f"y=jsonencode({expr}{options});"
    try:
        txt = mr.run_source(src).env["y"]
    except Exception as e:  # noqa: BLE001
        record(cls, label, src, "ERROR: " + str(e)[:80], want_text)
        return
    if txt != want_text:
        record(cls, label, src, txt, want_text)


def check_error(cls, label, src):
    global CASES
    CASES += 1
    CASES_BY_CLS[cls] += 1
    try:
        mr.run_source(src)
    except Exception:  # noqa: BLE001
        return
    record(cls, label, src, "no error", "error expected")


def check_prop(cls, label, src, fn, nelem=1):
    """Run src, assert fn(env); used for decode extraction checks."""
    global CASES, ELEMENTS
    CASES += 1
    CASES_BY_CLS[cls] += 1
    ELEMENTS += nelem
    try:
        env = mr.run_source(src).env
        ok = bool(fn(env))
        detail = "" if ok else "property false: " + repr(
            {k: env[k] for k in env if k in ("y", "v", "c", "s", "f")})[:100]
    except Exception as e:  # noqa: BLE001
        ok, detail = False, "ERROR: " + str(e)[:80]
    if not ok:
        record(cls, label, src, detail, "property true")


def mchar(s):
    """MATLAB char literal for a Python string (control chars via char())."""
    if all(32 <= ord(ch) < 0xD800 and ch not in "'" for ch in s) or s == "":
        return "'" + s.replace("'", "''") + "'"
    codes = " ".join(str(ord(ch)) for ch in s)
    return f"char([{codes}])"


def mstr(s):
    if '"' not in s and "\\" not in s and all(ord(ch) >= 32 for ch in s):
        return '"' + s + '"'
    return f"string({mchar(s)})"


def mnum(x):
    if np.isnan(x):
        return "nan"
    if np.isinf(x):
        return "inf" if x > 0 else "-inf"
    return repr(float(x))


def mvec(xs, col=False):
    return "[" + (";".join if col else " ".join)(mnum(x) for x in xs) + "]"


def mmat(A):
    return "[" + ";".join(" ".join(mnum(v) for v in row) for row in A) + "]"


def rand_nums(n, integer=False):
    if integer:
        return [float(v) for v in rng.integers(-1000, 1000, size=n)]
    return [float(v) for v in rng.normal(0, 10, size=n)]


def rand_word():
    return WORDS[int(rng.integers(0, len(WORDS)))]


# ---------------------------------------------------------------- S01
# encode numeric scalars / row vectors / matrices (semantic)
for i in range(240):
    kind = i % 4
    if kind == 0:
        x = rand_nums(1)[0]
        check_encode("S01", f"num-scalar-{i}", mnum(x), x)
    elif kind == 1:
        xs = rand_nums(int(rng.integers(1, 9)))
        check_encode("S01", f"num-row-{i}", mvec(xs), xs if len(xs) > 1 else xs[0])
    elif kind == 2:
        r, c = int(rng.integers(2, 5)), int(rng.integers(2, 5))
        A = [rand_nums(c) for _ in range(r)]
        check_encode("S01", f"num-mat-{i}", mmat(A), A)
    else:
        xs = rand_nums(int(rng.integers(2, 7)))
        xs[int(rng.integers(0, len(xs)))] = float("nan")
        xs.append(float("inf"))
        want = [None if (np.isnan(v) or np.isinf(v)) else v for v in xs]
        check_encode("S01", f"num-naninf-{i}", mvec(xs), want)

# ---------------------------------------------------------------- S02
# encode logical / char / string row forms (semantic)
for i in range(240):
    kind = i % 6
    if kind == 0:
        bs = [bool(v) for v in rng.integers(0, 2, size=int(rng.integers(2, 8)))]
        expr = "logical([" + " ".join("1" if b else "0" for b in bs) + "])"
        check_encode("S02", f"logical-row-{i}", expr, bs)
    elif kind == 1:
        A = [[bool(v) for v in rng.integers(0, 2, size=3)] for _ in range(2)]
        expr = "logical([" + ";".join(
            " ".join("1" if b else "0" for b in row) for row in A) + "])"
        check_encode("S02", f"logical-mat-{i}", expr, A)
    elif kind == 2:
        w = rand_word()
        check_encode("S02", f"char-{i}", mchar(w), w)
    elif kind == 3:
        ws = [rand_word() for _ in range(int(rng.integers(2, 5)))]
        expr = "[" + " ".join(mstr(w) for w in ws) + "]"
        check_encode("S02", f"string-row-{i}", expr, ws)
    elif kind == 4:
        ws = [[rand_word() for _ in range(2)] for _ in range(2)]
        expr = "[" + ";".join(" ".join(mstr(w) for w in row) for row in ws) + "]"
        check_encode("S02", f"string-mat-{i}", expr, ws)
    else:
        w = rand_word()
        check_encode("S02", f"string-scalar-{i}", mstr(w), w)

# ---------------------------------------------------------------- S03
# encode cell row / nested cell / cellstr row (semantic)
for i in range(200):
    kind = i % 4
    if kind == 0:
        ws = [rand_word() for _ in range(int(rng.integers(1, 6)))]
        expr = "{" + ",".join(mchar(w) for w in ws) + "}"
        check_encode("S03", f"cellstr-{i}", expr, ws)
    elif kind == 1:
        xs = rand_nums(3)
        w = rand_word()
        expr = "{" + mnum(xs[0]) + "," + mchar(w) + ",true," + mvec(xs[1:]) + "}"
        check_encode("S03", f"cell-mixed-{i}", expr, [xs[0], w, True, xs[1:]])
    elif kind == 2:
        xs = rand_nums(4)
        expr = "{{" + mnum(xs[0]) + "," + mnum(xs[1]) + "},{" + mnum(xs[2]) + "}}"
        check_encode("S03", f"cell-nested-{i}", expr, [[xs[0], xs[1]], [xs[2]]])
    else:
        x = rand_nums(1)[0]
        check_encode("S03", f"cell-scalar-{i}", "{" + mnum(x) + "}", [x])

# ---------------------------------------------------------------- S04
# encode struct scalar / vector / nested / 2-D (semantic)
for i in range(240):
    kind = i % 4
    a, b = rand_nums(2)
    w = rand_word()
    if kind == 0:
        expr = f"struct('a',{mnum(a)},'b',{mchar(w)},'c',true)"
        check_encode("S04", f"struct-{i}", expr, {"a": a, "b": w, "c": True})
    elif kind == 1:
        xs = rand_nums(3)
        expr = "struct('a',{" + ",".join(mnum(x) for x in xs) + "})"
        check_encode("S04", f"struct-vec-{i}", expr, [{"a": x} for x in xs])
    elif kind == 2:
        expr = (f"struct('outer',struct('x',{mnum(a)},'y',{mvec([a, b])}),"
                f"'name',{mchar(w)})")
        check_encode("S04", f"struct-nested-{i}", expr,
                     {"outer": {"x": a, "y": [a, b]}, "name": w})
    else:
        xs = rand_nums(4)
        expr = ("struct('a',{" + mnum(xs[0]) + "," + mnum(xs[1]) + ";"
                + mnum(xs[2]) + "," + mnum(xs[3]) + "})")
        check_encode("S04", f"struct-2d-{i}", expr,
                     [[{"a": xs[0]}, {"a": xs[1]}],
                      [{"a": xs[2]}, {"a": xs[3]}]])

# ---------------------------------------------------------------- S05
# encode empty forms / table / errors for complex, sparse, handle
for i in range(120):
    kind = i % 6
    if kind == 0:
        expr = ["[]", "{}", "zeros(0,3)", "zeros(3,0)", "logical([])",
                "cell(0,2)", "struct('a',{})"][i % 7]
        check_encode("S05", f"empty-{i}", expr, [])
    elif kind == 1:
        check_encode("S05", f"empty-char-{i}", "''", "")
    elif kind == 2:
        check_encode("S05", f"empty-struct-{i}", "struct()", {})
    elif kind == 3:
        ages = [float(v) for v in rng.integers(18, 90, size=3)]
        names = [rand_word() or "n" for _ in range(3)]
        expr = ("table([" + ";".join(mstr(n) for n in names) + "],"
                + mvec(ages, col=True)
                + ",'VariableNames',{'Name','Age'})")
        check_encode("S05", f"table-{i}", expr,
                     [{"Name": n, "Age": a} for n, a in zip(names, ages)])
    elif kind == 4:
        check_error("S05", f"complex-err-{i}",
                    f"y=jsonencode({mnum(rand_nums(1)[0])}+2i);")
    else:
        check_error("S05", f"sparse-err-{i}", "y=jsonencode(sparse(eye(2)));")

# ---------------------------------------------------------------- S06
# decode scalars / objects / nested objects / duplicate keys
for i in range(240):
    kind = i % 6
    a, b = rand_nums(2)
    w = rand_word()
    if kind == 0:
        txt = _json.dumps(a)
        check_prop("S06", f"dec-num-{i}",
                   f"y=jsondecode({mchar(txt)});c=class(y);",
                   lambda env, a=a: env["c"] == "double"
                   and abs(float(np.asarray(env["y"]).ravel()[0]) - a) < 1e-12)
    elif kind == 1:
        txt = _json.dumps(w)
        check_prop("S06", f"dec-str-{i}", f"y=jsondecode({mchar(txt)});",
                   lambda env, w=w: env["y"] == w)
    elif kind == 2:
        txt = _json.dumps({"a": a, "b": w, "c": True, "d": None})
        check_prop("S06", f"dec-obj-{i}",
                   f"s=jsondecode({mchar(txt)});y=s.a;v=s.b;c=class(s.c);"
                   "f=fieldnames(s);",
                   lambda env, a=a, w=w: abs(float(np.asarray(env["y"]).ravel()[0]) - a) < 1e-12
                   and env["v"] == w and env["c"] == "logical")
    elif kind == 3:
        txt = _json.dumps({"outer": {"x": a, "list": [a, b]}})
        check_prop("S06", f"dec-nested-{i}",
                   f"s=jsondecode({mchar(txt)});y=s.outer.x;v=s.outer.list(:).';",
                   lambda env, a=a, b=b: abs(float(np.asarray(env["y"]).ravel()[0]) - a) < 1e-12
                   and np.allclose(np.asarray(env["v"], dtype=float).ravel(), [a, b]))
    elif kind == 4:
        check_prop("S06", f"dec-null-{i}", "y=jsondecode('null');s=size(y);",
                   lambda env: list(np.asarray(env["s"]).ravel()) == [0, 0])
    else:
        txt = '{"a":%r,"a":%r}' % (a, b)
        check_prop("S06", f"dec-dupkey-{i}",
                   f"s=jsondecode({mchar(txt)});y=s.a;",
                   lambda env, b=b: abs(float(np.asarray(env["y"]).ravel()[0]) - b) < 1e-12)

# ---------------------------------------------------------------- S07
# decode array VALUES (shape asserted separately in D10): numeric,
# boolean, string, struct-array, mixed, nested numeric matrix
for i in range(300):
    kind = i % 6
    if kind == 0:
        xs = rand_nums(int(rng.integers(1, 8)))
        txt = _json.dumps(xs)
        check_prop("S07", f"dec-numarr-{i}",
                   f"y=jsondecode({mchar(txt)});v=y(:).';c=class(y);",
                   lambda env, xs=xs: env["c"] == "double"
                   and np.allclose(np.asarray(env["v"], dtype=float).ravel(), xs),
                   nelem=len(xs))
    elif kind == 1:
        bs = [bool(v) for v in rng.integers(0, 2, size=4)]
        txt = _json.dumps(bs)
        check_prop("S07", f"dec-boolarr-{i}",
                   f"y=jsondecode({mchar(txt)});v=double(y(:).');c=class(y);",
                   lambda env, bs=bs: env["c"] == "logical"
                   and list(np.asarray(env["v"]).ravel()) == [float(b) for b in bs],
                   nelem=len(bs))
    elif kind == 2:
        ws = [rand_word() or "w" for _ in range(3)]
        txt = _json.dumps(ws)
        check_prop("S07", f"dec-strarr-{i}",
                   f"y=jsondecode({mchar(txt)});v=strjoin(y,'|');c=class(y);",
                   lambda env, ws=ws: env["c"] == "cell"
                   and env["v"] == "|".join(ws), nelem=len(ws))
    elif kind == 3:
        xs = rand_nums(3)
        txt = _json.dumps([{"a": x, "b": "n"} for x in xs])
        check_prop("S07", f"dec-structarr-{i}",
                   f"y=jsondecode({mchar(txt)});v=[y.a];c=class(y);",
                   lambda env, xs=xs: env["c"] == "struct"
                   and np.allclose(np.asarray(env["v"], dtype=float).ravel(), xs),
                   nelem=len(xs))
    elif kind == 4:
        a = rand_nums(1)[0]
        w = rand_word()
        txt = _json.dumps([a, w, True, None])
        check_prop("S07", f"dec-mixed-{i}",
                   f"y=jsondecode({mchar(txt)});c=class(y);"
                   "v=[class(y{1}) ',' class(y{2}) ',' class(y{3}) ',' class(y{4})];",
                   lambda env: env["c"] == "cell"
                   and env["v"] == "double,char,logical,double", nelem=4)
    else:
        A = [rand_nums(3) for _ in range(2)]
        txt = _json.dumps(A)
        flat_colmajor = [A[0][0], A[1][0], A[0][1], A[1][1], A[0][2], A[1][2]]
        check_prop("S07", f"dec-matrix-{i}",
                   f"y=jsondecode({mchar(txt)});v=y(:).';s=size(y);",
                   lambda env, f=flat_colmajor: list(np.asarray(env["s"]).ravel()) == [2, 3]
                   and np.allclose(np.asarray(env["v"], dtype=float).ravel(), f),
                   nelem=6)

# ---------------------------------------------------------------- S08
# decode escapes/unicode, makeValidName basics, invalid JSON errors,
# big/exponent numbers
for i in range(240):
    kind = i % 6
    if kind == 0:
        w = rand_word()
        txt = _json.dumps(w)  # ensure_ascii: \uXXXX escapes
        check_prop("S08", f"dec-escape-{i}", f"y=jsondecode({mchar(txt)});",
                   lambda env, w=w: env["y"] == w)
    elif kind == 1:
        key, want = [("a-b", "a_b"), ("a b", "a_b"), ("1x", "x1x"),
                     ("a.b", "a_b"), ("_ok", "x_ok"), ("", "x")][i % 6]
        txt = _json.dumps({key: 1})
        check_prop("S08", f"dec-validname-{i}",
                   f"s=jsondecode({mchar(txt)});f=fieldnames(s);v=f{{1}};",
                   lambda env, want=want: env["v"] == want)
    elif kind == 2:
        bad = ["[1,2,]", "{bad}", "", "[1 2]", '{"a":}', "[1,2",
               "{'a':1}", "tru", "[1,,2]", '"unterminated'][i % 10]
        check_error("S08", f"dec-invalid-{i}", f"y=jsondecode({mchar(bad)});")
    elif kind == 3:
        txt = ["1e400", "-1e400", "9007199254740993", "1e-400",
               "123456789012345678901234567890"][i % 5]
        want = float(txt)
        check_prop("S08", f"dec-bignum-{i}", f"y=jsondecode({mchar(txt)});",
                   lambda env, want=want: float(np.asarray(env["y"]).ravel()[0]) == want
                   or (np.isinf(want) and np.isinf(float(np.asarray(env["y"]).ravel()[0]))))
    elif kind == 4:
        xs = rand_nums(3)
        txt = "  [ " + " , ".join(repr(x) for x in xs) + " ]  "
        check_prop("S08", f"dec-ws-{i}",
                   f"y=jsondecode({mchar(txt)});v=y(:).';",
                   lambda env, xs=xs: np.allclose(
                       np.asarray(env["v"], dtype=float).ravel(), xs), nelem=3)
    else:
        # null inside numeric array -> NaN (documented)
        a, b = rand_nums(2)
        txt = _json.dumps([a, None, b])
        check_prop("S08", f"dec-null-in-arr-{i}",
                   f"y=jsondecode({mchar(txt)});v=y(:).';",
                   lambda env, a=a, b=b: np.allclose(
                       np.asarray(env["v"], dtype=float).ravel(), [a, np.nan, b],
                       equal_nan=True), nelem=3)

# ---------------------------------------------------------------- S09
# PrettyPrint semantic + two-space indentation; round-trip values
for i in range(160):
    kind = i % 4
    a, b = rand_nums(2)
    if kind == 0:
        expr = f"struct('a',{mnum(a)},'b',{mvec([a, b])})"
        check_encode("S09", f"pretty-struct-{i}", expr,
                     {"a": a, "b": [a, b]}, options=",'PrettyPrint',true")
    elif kind == 1:
        check_prop("S09", f"pretty-indent-{i}",
                   f"y=jsonencode(struct('a',{mnum(a)}),'PrettyPrint',true);",
                   lambda env: env["y"].startswith('{\n  "a": ')
                   and env["y"].endswith("\n}"))
    elif kind == 2:
        w = rand_word()
        src = (f"s=struct('a',{mnum(a)},'b',{mchar(w)},'c',{mvec([a, b])});"
               "t=jsondecode(jsonencode(s));y=t.a;v=t.b;f=t.c(:).';")
        check_prop("S09", f"roundtrip-{i}", src,
                   lambda env, a=a, b=b, w=w:
                   abs(float(np.asarray(env["y"]).ravel()[0]) - a) < 1e-12
                   and env["v"] == w
                   and np.allclose(np.asarray(env["f"], dtype=float).ravel(), [a, b]),
                   nelem=4)
    else:
        xs = rand_nums(4)
        check_encode("S09", f"pretty-vec-{i}", mvec(xs), xs,
                     options=",'PrettyPrint',true")

# ---------------------------------------------------------------- D01
# integer-valued numbers: exact documented text (no .0)
for i in range(240):
    kind = i % 6
    if kind == 0:
        n = int(rng.integers(-10**6, 10**6))
        check_encode_text("D01", f"int-scalar-{i}", str(n), str(n))
    elif kind == 1:
        ns = [int(v) for v in rng.integers(-100, 100, size=4)]
        check_encode_text("D01", f"int-vec-{i}", mvec([float(n) for n in ns]),
                          "[" + ",".join(str(n) for n in ns) + "]")
    elif kind == 2:
        ns = [int(v) for v in rng.integers(-9, 10, size=4)]
        A = [ns[:2], ns[2:]]
        check_encode_text("D01", f"int-mat-{i}",
                          mmat([[float(v) for v in row] for row in A]),
                          _json.dumps(A, separators=(",", ":")))
    elif kind == 3:
        n = int(rng.integers(-2**31, 2**31))
        cls = ["int32", "int16", "uint8", "int64"][i % 4]
        m = {"int32": n, "int16": n % 30000, "uint8": abs(n) % 256,
             "int64": n}[cls]
        check_encode_text("D01", f"int-class-{i}", f"{cls}({m})", str(m))
    elif kind == 4:
        n = int(rng.integers(0, 1000))
        check_encode_text("D01", f"int-struct-{i}",
                          f"struct('Width',{n},'Height',{n + 1})",
                          '{"Width":%d,"Height":%d}' % (n, n + 1))
    else:
        expr, want = [("-0", "-0"), ("2^53", "9007199254740992"),
                      ("1e15", "1000000000000000"), ("0", "0")][i % 4]
        check_encode_text("D01", f"int-special-{i}", expr, want)

# ---------------------------------------------------------------- D02
# column vectors must encode flat
for i in range(200):
    kind = i % 4
    if kind == 0:
        xs = rand_nums(int(rng.integers(2, 7)))
        check_encode("D02", f"col-num-{i}", mvec(xs, col=True), xs)
    elif kind == 1:
        bs = [bool(v) for v in rng.integers(0, 2, size=4)]
        expr = "logical([" + ";".join("1" if b else "0" for b in bs) + "])"
        check_encode("D02", f"col-logical-{i}", expr, bs)
    elif kind == 2:
        ws = [rand_word() or "w" for _ in range(3)]
        expr = "[" + ";".join(mstr(w) for w in ws) + "]"
        check_encode("D02", f"col-string-{i}", expr, ws)
    else:
        ws = [rand_word() or "w" for _ in range(3)]
        expr = "{" + ";".join(mchar(w) for w in ws) + "}"
        check_encode("D02", f"col-cell-{i}", expr, ws)

# ---------------------------------------------------------------- D03
# char matrix -> array of row strings
for i in range(120):
    r = int(rng.integers(2, 5))
    width = int(rng.integers(1, 7))
    rows = ["".join(chr(int(rng.integers(97, 123))) for _ in range(width))
            for _ in range(r)]
    expr = "[" + ";".join(mchar(row) for row in rows) + "]"
    check_encode("D03", f"char-mat-{i}", expr, rows)

# ---------------------------------------------------------------- D04
# 2-D cell -> column-major flattening
for i in range(120):
    if i % 2 == 0:
        xs = rand_nums(6)
        expr = ("{" + ",".join(mnum(x) for x in xs[:3]) + ";"
                + ",".join(mnum(x) for x in xs[3:]) + "}")
        want = [xs[0], xs[3], xs[1], xs[4], xs[2], xs[5]]
        check_encode("D04", f"cell2d-num-{i}", expr, want)
    else:
        ws = [rand_word() or "w" for _ in range(4)]
        expr = ("{" + mchar(ws[0]) + "," + mchar(ws[1]) + ";"
                + mchar(ws[2]) + "," + mchar(ws[3]) + "}")
        check_encode("D04", f"cell2d-str-{i}", expr,
                     [ws[0], ws[2], ws[1], ws[3]])

# ---------------------------------------------------------------- D05
# ConvertInfAndNaN option
for i in range(80):
    kind = i % 4
    if kind == 0:
        check_encode_text("D05", f"conv-false-{i}", "[1 NaN Inf -Inf]",
                          "[1,NaN,Infinity,-Infinity]",
                          options=",'ConvertInfAndNaN',false")
    elif kind == 1:
        check_encode_text("D05", f"conv-true-{i}", "[1 NaN Inf]",
                          "[1,null,null]", options=",'ConvertInfAndNaN',true")
    elif kind == 2:
        check_encode_text("D05", f"conv-scalar-{i}", "-Inf", "-Infinity",
                          options=",'ConvertInfAndNaN',false")
    else:
        a = rand_nums(1)[0]
        check_encode("D05", f"conv-struct-{i}",
                     f"struct('a',{mnum(a)},'b',nan)", {"a": a, "b": None},
                     options=",'ConvertInfAndNaN',true")

# ---------------------------------------------------------------- D06
# <missing> string -> null
for i in range(60):
    kind = i % 3
    if kind == 0:
        check_encode("D06", f"missing-scalar-{i}", "string(nan)", None)
    elif kind == 1:
        w = rand_word() or "w"
        check_encode("D06", f"missing-in-arr-{i}",
                     f"[{mstr(w)} string(nan)]", [w, None])
    else:
        check_encode("D06", f"missing-struct-{i}",
                     "struct('a',string(nan))", {"a": None})

# ---------------------------------------------------------------- D07
# categorical -> string / array of strings
for i in range(90):
    kind = i % 3
    cats = ["r", "g", "b"]
    if kind == 0:
        c = cats[i % 3]
        check_encode("D07", f"cat-scalar-{i}",
                     f"categorical({{{mchar(c)}}})", c)
    elif kind == 1:
        ws = [cats[int(v)] for v in rng.integers(0, 3, size=3)]
        expr = "categorical({" + ";".join(mchar(w) for w in ws) + "})"
        check_encode("D07", f"cat-vec-{i}", expr, ws)
    else:
        ws = [[cats[int(v)] for v in rng.integers(0, 3, size=3)]
              for _ in range(2)]
        expr = ("categorical({" + ";".join(
            ",".join(mchar(w) for w in row) for row in ws) + "})")
        check_encode("D07", f"cat-mat-{i}", expr, ws)

# ---------------------------------------------------------------- D08
# containers.Map -> object
for i in range(60):
    keys = ["Jan", "Feb", "Mar", "Apr"][:int(rng.integers(2, 5))]
    vals = [float(v) for v in rng.integers(0, 1000, size=len(keys))]
    expr = ("containers.Map({" + ",".join(mchar(k) for k in keys) + "},{"
            + ",".join(mnum(v) for v in vals) + "})")
    check_encode("D08", f"map-{i}", expr, dict(zip(keys, vals)))

# ---------------------------------------------------------------- D09
# datetime -> documented string-method form
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
for i in range(90):
    y = int(rng.integers(2000, 2030))
    mo = int(rng.integers(1, 13))
    d = int(rng.integers(1, 29))
    kind = i % 3
    if kind == 0:
        check_encode("D09", f"dt-scalar-{i}", f"datetime({y},{mo},{d})",
                     f"{d:02d}-{MONTHS[mo - 1]}-{y}")
    elif kind == 1:
        hh, mm, ss = (int(rng.integers(0, 24)), int(rng.integers(0, 60)),
                      int(rng.integers(0, 60)))
        check_encode("D09", f"dt-time-{i}",
                     f"datetime({y},{mo},{d},{hh},{mm},{ss})",
                     f"{d:02d}-{MONTHS[mo - 1]}-{y} {hh:02d}:{mm:02d}:{ss:02d}")
    else:
        check_encode("D09", f"dt-vec-{i}",
                     f"[datetime({y},{mo},{d}),datetime({y},{mo},{d})]",
                     [f"{d:02d}-{MONTHS[mo - 1]}-{y}"] * 2)

# ---------------------------------------------------------------- D10
# jsondecode arrays are columns, not rows (size assertion)
for i in range(240):
    kind = i % 5
    n = int(rng.integers(2, 7))
    if kind == 0:
        txt = _json.dumps(rand_nums(n))
    elif kind == 1:
        txt = _json.dumps([bool(v) for v in rng.integers(0, 2, size=n)])
    elif kind == 2:
        txt = _json.dumps([rand_word() or "w" for _ in range(n)])
    elif kind == 3:
        txt = _json.dumps([{"a": x} for x in rand_nums(n)])
    else:
        txt = _json.dumps([rand_nums(1)[0], "s", True, None, 2.5][:max(n, 2)])
        n = len(_json.loads(txt))
    check_prop("D10", f"dec-col-{i}",
               f"y=jsondecode({mchar(txt)});s=size(y);",
               lambda env, n=n: list(np.asarray(env["s"]).ravel()) == [n, 1])

# ---------------------------------------------------------------- D11
# nested boolean arrays -> logical matrix
for i in range(90):
    r, c = int(rng.integers(2, 4)), int(rng.integers(2, 5))
    A = [[bool(v) for v in rng.integers(0, 2, size=c)] for _ in range(r)]
    txt = _json.dumps(A)
    flat = [float(A[row][col]) for col in range(c) for row in range(r)]
    check_prop("D11", f"dec-boolmat-{i}",
               f"y=jsondecode({mchar(txt)});c=class(y);s=size(y);"
               "v=double(y(:).');",
               lambda env, r=r, c=c, flat=flat: env["c"] == "logical"
               and list(np.asarray(env["s"]).ravel()) == [r, c]
               and list(np.asarray(env["v"]).ravel()) == flat,
               nelem=r * c)

# ---------------------------------------------------------------- D12
# makeValidName collisions -> unique fields, no lost value
for i in range(60):
    pairs = [("a b", "a_b"), ("a-b", "a_b"), ("a.b", "a_b"),
             ("x y", "x_y"), ("1a", "x1a")][i % 5]
    a, b = rand_nums(2)
    txt = _json.dumps({pairs[0]: a, pairs[1]: b})
    check_prop("D12", f"validname-collide-{i}",
               f"s=jsondecode({mchar(txt)});f=fieldnames(s);"
               "n=numel(unique(f));"
               "v=sort(cellfun(@(x) x, struct2cell(s)));",
               lambda env, a=a, b=b: float(np.asarray(env["n"]).ravel()[0]) == 2
               and np.allclose(np.asarray(env["v"], dtype=float).ravel(),
                               sorted([a, b])),
               nelem=2)

# ---------------------------------------------------------------- D13
# documented base64 neighbours exist
for i in range(20):
    name = ["matlab.net.base64encode", "matlab.net.base64decode"][i % 2]
    check_prop("D13", f"base64-exist-{i}", f"y=exist('{name}');",
               lambda env: float(np.asarray(env["y"]).ravel()[0]) != 0)

# ---------------------------------------------------------------- D14
# table cellstr variable -> plain string per row (documented example)
for i in range(60):
    ages = [float(v) for v in rng.integers(18, 90, size=3)]
    names = [rand_word() or "n" for _ in range(3)]
    expr = ("table({" + ";".join(mchar(n) for n in names) + "},"
            + mvec(ages, col=True)
            + ",'VariableNames',{'Name','Age'})")
    check_encode("D14", f"table-cellstr-{i}", expr,
                 [{"Name": n, "Age": a} for n, a in zip(names, ages)])

# ---------------------------------------------------------------- O01
# exact number text vs %.15g model (oracle-uncertain)
for i, (expr, val) in enumerate([
        ("1/3", 1 / 3), ("pi", np.pi), ("0.1+0.2", 0.1 + 0.2),
        ("single(0.1)", float(np.float32(0.1))),
        ("uint64(18446744073709551615)", float(2**64 - 1)),
        ("int64(-9223372036854775808)", float(-2**63)),
        ("1e20", 1e20), ("1e-7", 1e-7), ("123456789.123456789", 123456789.123456789),
        ("2^-1074", 5e-324)] * 4):
    want = "%.15g" % val
    check_encode_text("O01", f"numtext-{i}", expr, want)

# ---------------------------------------------------------------- O02
for i in range(20):
    check_encode("O02", f"duration-{i}", "duration(1,2,3)", "01:02:03")

# ---------------------------------------------------------------- O03
for i in range(30):
    A = [[[float(v) for v in rng.integers(0, 9, size=2)] for _ in range(2)]
         for _ in range(2)]
    txt = _json.dumps(A)
    check_prop("O03", f"dec-3d-{i}",
               f"y=jsondecode({mchar(txt)});c=class(y);s=size(y);",
               lambda env: env["c"] == "double"
               and list(np.asarray(env["s"]).ravel()) == [2, 2, 2], nelem=8)

# ---------------------------------------------------------------- O04
for i in range(30):
    ws = [[rand_word() or "w" for _ in range(2)] for _ in range(2)]
    txt = _json.dumps(ws)
    check_prop("O04", f"dec-strmat-{i}",
               f"y=jsondecode({mchar(txt)});c=class(y);s=size(y);",
               lambda env: env["c"] == "cell"
               and list(np.asarray(env["s"]).ravel()) == [2, 2], nelem=4)

# ---------------------------------------------------------------- O05
for i in range(20):
    txt = ["NaN", "Infinity", "-Infinity", "[1,NaN]"][i % 4]
    check_error("O05", f"dec-literal-{i}", f"y=jsondecode({mchar(txt)});")

# ---------------------------------------------------------------- O06
for i in range(20):
    check_prop("O06", f"dec-nulls-{i}",
               "y=jsondecode('[null,null]');c=class(y);v=y(:).';",
               lambda env: env["c"] == "double" and np.all(
                   np.isnan(np.asarray(env["v"], dtype=float))), nelem=2)

# ---------------------------------------------------------------- O07
for i in range(20):
    txt = ["[[]]", "[[],[]]", "[[1],[]]"][i % 3]
    check_prop("O07", f"dec-empty-nest-{i}",
               f"y=jsondecode({mchar(txt)});c=class(y);s=size(y);",
               lambda env: env["c"] == "cell", nelem=1)

if __name__ == "__main__":
    by_cls = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(CASES_BY_CLS):
        print(f"  {cls}: {by_cls.get(cls, 0)}/{CASES_BY_CLS[cls]} mismatches")
    shown = Counter()
    for cls, label, src, got, want in MISMATCHES:
        if shown[cls] < 3:
            print(f"[{cls}] {label}: {src[:110]}")
            print(f"    got {got}")
            print(f"    want {want}")
            shown[cls] += 1
