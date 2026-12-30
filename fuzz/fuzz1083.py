#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1083 differential fuzzer: text file I/O family (Lane 2).

Family: fopen/fclose/fprintf/fscanf/fgetl/fgets/feof/frewind/fseek/
ftell/textscan/readmatrix/writematrix/readtable/writetable/
importdata/fileread, plus sprintf/sscanf (the format engine fprintf
and fscanf share) and ferror (documented, checked for existence).
All 16 named functions exist in Taraz; ferror does not (D17).

Oracle: documented MATLAB semantics, with live Octave 8.4.0
(/usr/bin/octave) as an independent oracle for the sprintf format
engine where MATLAB and Octave semantics coincide (one batch run,
length-prefixed results).  MATLAB documentation wins where they
differ; known divergences NOT asserted as Taraz defects:
  - %d/%x of non-integer or negative values: Octave prints '3.7' /
    '-1'; MATLAB overrides a conversion that does not fit the data
    with %e (MathWorks fprintf/num2str docs: '%s' converts pi to
    '3.141593e+00'; integer values under %c/%s become characters).
    Taraz truncates/wraps instead -- that is D02, asserted against
    the MATLAB rule, not against Octave.
  - %*d / %.*f dynamic width: Octave supports, MATLAB format spec
    has integer width only; Taraz rejects.  Not asserted.
  - positional %2$s and subtype %bx/%tx: MATLAB documented, Octave
    8.4.0 rejects both.  Positional is asserted green from MATLAB
    docs; subtype absence is D03.
  - importdata on header CSV: Octave returns cellstr lines, MATLAB
    returns a struct (data/textdata/colheaders); asserted from
    MATLAB docs (D14 for the textdata shape).
  - readmatrix/writematrix/readtable/writetable: absent in Octave
    8.4.0; asserted from MATLAB docs (writematrix example writes
    '17,24,1,8,15' -- plain integers, LF line ends on Linux; D13).
  - feof immediately after fgetl reads the final newline-terminated
    line: Octave and Taraz both report 1; MATLAB wording ("a
    previous operation set the indicator") is ambiguous offline, so
    only feof after a failed read / mid-file is asserted green, and
    feof after an exhaustive fscanf (format recycles until EOF) is
    D08.
  - textscan %c output class: Octave returns a cell, MATLAB docs
    say character array; Taraz returns a cell.  Not asserted.
  - sprintf('%s', char matrix): Octave column-major 'acbd', MATLAB
    behaviour not verifiable offline.  Not asserted.
Seed fixed.  Temp files under a mkdtemp dir, removed at the end.
Exit code 1 if any mismatch.
"""
import shutil
import subprocess
import sys
import tempfile

import numpy as np

import mr

SEED = 10831083
rng = np.random.default_rng(SEED)
stats = {}
examples = {}
runs = 0
TMP = tempfile.mkdtemp(prefix="taraz-fuzz1083-")


def record(sec, nbad, ntot, example=None):
    st = stats.setdefault(sec, [0, 0])
    st[0] += nbad
    st[1] += ntot
    if nbad and example:
        examples.setdefault(sec, example)


def norm(v):
    """Normalize a Taraz env value for comparison."""
    if isinstance(v, str):
        return ("str", v)
    a = np.asarray(v)
    if a.dtype == object:
        return ("obj", repr(v))
    return ("arr", a.shape, tuple(np.asarray(a, dtype=float).ravel()))


def check(sec, src, expected):
    """src must assign y; expected is str, number, or nested list."""
    global runs
    runs += 1
    src = src.replace("@TMP@", TMP)
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:
        record(sec, 1, 1, f"{src} -> {type(e).__name__}: {e}")
        return
    if isinstance(expected, str):
        ok = isinstance(got, str) and got == expected
        want = repr(expected)
    else:
        exp = np.asarray(expected, dtype=float)
        if exp.ndim == 0:
            exp = exp.reshape(1, 1)
        if exp.ndim == 1:
            exp = exp.reshape(1, -1)
        try:
            g = np.asarray(got, dtype=float)
        except (TypeError, ValueError):
            g = None
        ok = (g is not None and g.shape == exp.shape and
              bool(np.all((g == exp) | (np.isnan(g) & np.isnan(exp)))))
        want = f"{exp.tolist()} shape {exp.shape}"
    record(sec, 0 if ok else 1, 1,
           f"{src} -> {norm(got)}, want {want}")


def check_err(sec, src):
    global runs
    runs += 1
    src = src.replace("@TMP@", TMP)
    try:
        mr.run_source(src)
        record(sec, 1, 1, f"{src} -> no error")
    except mr.EvalError:
        record(sec, 0, 1)
    except Exception as e:
        record(sec, 1, 1, f"{src} -> raw leak {type(e).__name__}: {e}")


def check_output(sec, src, expected_joined):
    """Screen fprintf: MATLAB writes a byte stream; Taraz output is a
    list of lines, so the stream is lines joined by newline."""
    global runs
    runs += 1
    try:
        out = mr.run_source(src).output
    except Exception as e:
        record(sec, 1, 1, f"{src} -> {type(e).__name__}: {e}")
        return
    joined = "\n".join(out)
    record(sec, 0 if joined == expected_joined else 1, 1,
           f"{src} -> output {out!r}, want stream {expected_joined!r}")


def write_file(name, content):
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(f"{TMP}/{name}", mode) as f:
        f.write(content)


def check_file(sec, src, name, expected_text):
    global runs
    runs += 1
    src = src.replace("@TMP@", TMP)
    try:
        mr.run_source(src)
        got = open(f"{TMP}/{name}", "rb").read().decode("utf-8")
    except Exception as e:
        record(sec, 1, 1, f"{src} -> {type(e).__name__}: {e}")
        return
    record(sec, 0 if got == expected_text else 1, 1,
           f"{src} -> file {got!r}, want {expected_text!r}")


# ------------------------------------------------------------------
# sprintf format engine vs live Octave 8.4.0 (coinciding semantics)
# ------------------------------------------------------------------
def octave_oracle(cases):
    """cases: list of (fmt_literal, args_literal). Returns list of
    result strings, or None if Octave is unavailable/fails."""
    exe = shutil.which("octave") or "/usr/bin/octave"
    if not _os.path.exists(exe):
        return None
    lines = [f"f=fopen('{TMP}/oracle.bin','w');"]
    for fmt, args in cases:
        call = f"sprintf('{fmt}'{',' + args if args else ''})"
        lines.append(f"s={call}; fprintf(f,'%d:',length(s)); "
                     "fwrite(f,s,'char');")
    lines.append("fclose(f);")
    script = f"{TMP}/oracle.m"
    with open(script, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    try:
        r = subprocess.run([exe, "--no-gui", "--quiet", script],
                           capture_output=True, timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        return None
    if r.returncode != 0:
        return None
    data = open(f"{TMP}/oracle.bin", "rb").read()
    out, i = [], 0
    while i < len(data):
        j = data.index(b":", i)
        n = int(data[i:j])
        out.append(data[j + 1:j + 1 + n].decode("utf-8"))
        i = j + 1 + n
    return out if len(out) == len(cases) else None


def rand_spec(conv):
    if conv == "c":
        allowed = "-"
    elif conv == "s":
        allowed = "-"
    elif conv in "di":
        allowed = "-+ 0"
    elif conv == "u":
        allowed = "-0"  # +/-space on %u: Octave ignores, MATLAB
        # unverifiable offline; Taraz prints the sign.  Not asserted.
    elif conv in "oxX":
        allowed = "-#0"
    else:
        allowed = "-+ 0#"
    flags = "".join(rng.choice(list(allowed),
                               size=int(rng.integers(0, len(allowed) + 1)),
                               replace=False)) if rng.random() < 0.7 else ""
    width = str(int(rng.integers(1, 14))) if rng.random() < 0.6 else ""
    prec = ""
    if conv != "c" and rng.random() < 0.6:
        prec = "." + str(int(rng.integers(0, 9)))
    if prec and conv in "diuoxX":
        # C rule (Octave/MATLAB): 0 flag ignored when precision is
        # given for integer conversions.  Taraz zero-pads anyway --
        # asserted structured as D19, kept out of the oracle pool.
        flags = flags.replace("0", "")
    return f"%{flags}{width}{prec}{conv}"


oracle_cases = []
prefixes = ["", "x=", "[", "val: ", "|", "a\\tb ", "n=\\n"]
suffixes = ["", "]", "|", " ", "\\n", ";"]
for _ in range(620):
    conv = str(rng.choice(list("diuoxXeEfgGsc")))  # no %F: not MATLAB
    spec = rand_spec(conv)
    fmt = (str(rng.choice(prefixes)) + spec + str(rng.choice(suffixes)))
    if conv in "di":
        vals = [int(rng.integers(-10**6, 10**6)) for _ in range(3)]
    elif conv in "uoxX":
        vals = [int(rng.integers(0, 10**6)) for _ in range(3)]
    elif conv in "eEfFgG":
        vals = [float(rng.standard_normal() * 10.0 ** int(rng.integers(-6, 7)))
                for _ in range(3)]
    elif conv == "s":
        vals = None
    else:
        vals = [int(rng.integers(33, 127)) for _ in range(3)]
    if conv == "s":
        # Octave sprintf rejects cellstr args (MATLAB recycles over
        # them; that path is asserted in sprintf-green instead)
        words = ["hi", "hello", "a", "Taraz", "x y"]
        args = "'" + str(rng.choice(words)) + "'"
    elif rng.random() < 0.45:
        args = "[" + " ".join(repr(v) for v in vals) + "]"
    else:
        args = repr(vals[0])
    oracle_cases.append((fmt, args))
# multi-specifier, scalar args and matrix recycling (column-major)
for _ in range(180):
    k = int(rng.integers(2, 4))
    convs = [str(rng.choice(list("difg"))) for _ in range(k)]
    fmt = " ".join(rand_spec(c) for c in convs) + "\\n"
    if rng.random() < 0.5:
        args = ", ".join(
            repr(int(rng.integers(-1000, 1000))) if c in "di"
            else repr(float(rng.standard_normal() * 100))
            for c in convs)
    else:
        rows = []
        for _r in range(2):
            row = []
            for c in convs:
                row.append(str(int(rng.integers(-100, 100))) if c in "di"
                           else repr(float(rng.standard_normal() * 10)))
            rows.append(" ".join(row))
        # one matrix arg recycles column-major through all specs;
        # %d columns must stay integer-valued in every position the
        # column-major walk can land on, so use all-%f/%g here
        fmt = " ".join(rand_spec(str(rng.choice(list("fg"))))
                       for _ in range(k)) + "\\n"
        args = "[" + ";".join(
            " ".join(repr(float(rng.standard_normal() * 10))
                     for _ in range(k)) for _r in range(3)) + "]"
    oracle_cases.append((fmt, args))

oracle = octave_oracle(oracle_cases)
if oracle is None:
    print("NOTE: Octave oracle unavailable; sprintf-oracle section "
          "skipped (0 cases), structured sections still run")
else:
    for (fmt, args), want in zip(oracle_cases, oracle):
        check("sprintf-octave-oracle",
              f"y=sprintf('{fmt}'{',' + args if args else ''});", want)

# ------------------------------------------------------------------
# sprintf structured green (MATLAB documented)
# ------------------------------------------------------------------
check("sprintf-green", r"y=sprintf('%2$s %1$s','a','b');", "b a")
check("sprintf-green", r"y=sprintf('%3$d %1$d %2$d',1,2,3);", "3 1 2")
check("sprintf-green", r"y=sprintf('a\tb\nc\\d');", "a\tb\nc\\d")
check("sprintf-green", r"y=sprintf('100%%');", "100%")
check("sprintf-green", r"y=sprintf('%s ',{'a','bb'});", "a bb ")
check("sprintf-green", r"y=sprintf('%d ',[1 2;3 4]);", "1 3 2 4 ")
check("sprintf-green", r"y=sprintf('%d',true);", "1")
check("sprintf-green", r"y=sprintf('%d','A');", "65")
check("sprintf-green", r"y=sprintf('%f',1+2i);", "1.000000")
check("sprintf-green", r"y=sprintf('%f|%g|%e',Inf,NaN,-Inf);",
      "Inf|NaN|-Inf")
check("sprintf-green", r"y=sprintf('%s',pi);", "3.141593e+00")
check("sprintf-green", r"y=sprintf('%s',65);", "A")
check("sprintf-green", r"y=sprintf('abc',1,2);", "abc")
check("sprintf-green", r'y=sprintf("%s","hi");', "hi")
check("sprintf-green", r"y=class(sprintf('%d',5));", "char")
check("sprintf-green", r"y=sprintf('it''s %d',5);", "it's 5")
check("sprintf-green", r"y=sprintf('%c',[65 66 67]);", "ABC")
check_err("sprintf-green", r"y=sprintf('%q',5);")
check_err("sprintf-green", r"y=sprintf(5);")

# D19: 0 flag must be ignored when precision is given for an
# integer conversion (C rule, Octave oracle); Taraz zero-pads.
check("D19-zero-flag-precision", r"y=sprintf('%010.1o',36268);",
      "     106654")
check("D19-zero-flag-precision", r"y=sprintf('%#08.4X',442608);",
      "  0X6C0F0")
check("D19-zero-flag-precision", r"y=sprintf('%0+11.2d',-230);",
      "       -230")
check("D19-zero-flag-precision", r"y=sprintf('% 08.6i',206);",
      "  000206")

# D01: fprintf to screen adds a newline between calls that have no
# trailing \n (recorded steps 1033/1048; file writes are exact).
check_output("D01-fprintf-screen-newline",
             r"fprintf('abc'); fprintf('def');", "abcdef")
check_output("D01-fprintf-screen-newline",
             r"fprintf('abc'); fprintf('def\n'); fprintf('ghi');",
             "abcdef\nghi")
check_output("D01-fprintf-screen-newline",
             r"fprintf('%d',1); fprintf('%d',2); fprintf('\n');",
             "12\n")
check_output("fprintf-screen-green", r"fprintf('a\n\nb\n');", "a\n\nb")
check("fprintf-screen-green", r"y=fprintf(1,'hi\n');", 3)

# D02: conversion that does not fit the data -> MATLAB overrides
# with %e; Taraz truncates (%d/%x of fractions) or wraps (%u/%x/%o
# of negatives) or prints huge integers beyond flintmax.
for fmt, val in [("%d", 3.7), ("%d", -3.7), ("%i", 0.5), ("%x", -1),
                 ("%X", -255), ("%u", -1), ("%o", -8), ("%x", 3.5),
                 ("%u", 3.5), ("%d", 1e20), ("%d", float("inf"))]:
    if val == float("inf"):
        want = "Inf"
    else:
        want = f"{val:.6e}"
    check("D02-int-conversion-override",
          f"y=sprintf('{fmt}',{val!r});", want)

# D03: subtype specifiers %bx/%tx (and %bu/%bo/%bX/%tu) unsupported.
check("D03-subtype-specifier", r"y=sprintf('%bx',1.5);",
      "3ff8000000000000")
check("D03-subtype-specifier", r"y=sprintf('%tx',1.5);", "3fc00000")
check("D03-subtype-specifier", r"y=sprintf('%bu',1.5);",
      str(0x3FF8000000000000))
check("D03-subtype-specifier", r"y=sprintf('%bX',-2.5);",
      "C004000000000000")

# D04: char array consumed elementwise by recycling; Taraz takes
# only the first character (%c) or errors (%d/%f of a char vector).
check("D04-char-vector-consumption", r"y=sprintf('%c','abc');", "abc")
check("D04-char-vector-consumption", r"y=sprintf('%d ','ABC');",
      "65 66 67 ")
check("D04-char-vector-consumption", r"y=sprintf('%f ','AB');",
      "65.000000 66.000000 ")
check("D04-char-vector-consumption", r"y=sprintf('%c|','xy');", "x|y|")

# D05: incomplete final recycling cycle prints the partial format;
# empty argument prints nothing.  Taraz errors on both.
check("D05-incomplete-recycle", r"y=sprintf('%d %d\n',[1 2 3]);",
      "1 2\n3 ")
check("D05-incomplete-recycle", r"y=sprintf('%d-%d-%d\n',[1 2 3 4 5]);",
      "1-2-3\n4-5-")
check("D05-incomplete-recycle", r"y=sprintf('%d',[]);", "")
check("D05-incomplete-recycle", r"y=sprintf('%d %s',1);", "1 ")

# D06: sprintf with %% plus literal text and an extra argument
# hangs (infinite loop).  Probed in a subprocess with a timeout so
# the fuzz run itself cannot hang.
for src in ("y=sprintf('%%d',5);", "y=sprintf('100%% done',5);"):
    runs += 1
    code = ("import sys; sys.path.insert(0, %r); import mr; "
            "print(mr.run_source(%r).env['y'])" %
            (_os.path.dirname(_os.path.dirname(
                _os.path.abspath(__file__))), src))
    try:
        r = subprocess.run([sys.executable, "-c", code],
                           capture_output=True, timeout=8)
        got = r.stdout.decode().strip()
        want = "%d" if "%%d" in src else "100% done"
        record("D06-percent-extra-arg-hang", 0 if got == want else 1, 1,
               f"{src} -> {got!r}, want {want!r}")
    except subprocess.TimeoutExpired:
        record("D06-percent-extra-arg-hang", 1, 1,
               f"{src} -> TIMEOUT >8s (hang)")

# ------------------------------------------------------------------
# fopen / fclose / fprintf-to-file / fgetl / fgets / feof / fseek
# ------------------------------------------------------------------
write_file("nums.txt", "1 2 3 4 5 6\n")
write_file("words.txt", "hello world\nfoo bar\n")
write_file("lines.txt", "one\ntwo\nthree")
write_file("crlf.txt", b"one\r\ntwo\r\nthree")
write_file("empty.txt", "")
write_file("mix.txt", "10,20,30\n")
write_file("hex.txt", "ff 10 zz\n")
write_file("csv.txt", "name,age\nalice,30\nbob,25\n")
write_file("data.csv", "1,2,3\n4,5,6\n")
write_file("head.csv", "a,b,c\n1,2,3\n4,5,6\n")
write_file("ragged.csv", "1,2,3\n4,5\n")
write_file("semi.txt", "1;2\n3;4\n")
write_file("mixed.csv", "1,x,3\n4,y,6\n")

check("fopen-fclose", r"[y,msg]=fopen('@TMP@/nope.txt','r');", -1)
check("fopen-fclose",
      r"[fid,y]=fopen('@TMP@/nope.txt','r');", "No such file or directory")
check("fopen-fclose",
      r"fid=fopen('@TMP@/nums.txt','r'); y=fopen(fid); fclose(fid);",
      f"{TMP}/nums.txt")
check("fopen-fclose",
      r"fid=fopen('@TMP@/nums.txt','r'); y=any(fopen('all')==fid); "
      r"fclose(fid);", 1)
check("fopen-fclose", r"y=fclose('all');", 0)
check_err("fopen-fclose", r"y=fopen('@TMP@/nums.txt','q');")
check_file("fopen-fclose",
           r"fid=fopen('@TMP@/app.txt','w'); fprintf(fid,'one\n'); "
           r"fclose(fid); fid=fopen('@TMP@/app.txt','a'); "
           r"fprintf(fid,'two\n'); fclose(fid);",
           "app.txt", "one\ntwo\n")
check_file("fopen-fclose",
           r"fid=fopen('@TMP@/rw.txt','w+'); fprintf(fid,'abc'); "
           r"frewind(fid); y=fgetl(fid); fclose(fid);",
           "rw.txt", "abc")
check("fprintf-file",
      r"fid=fopen('@TMP@/w1.txt','w'); y=fprintf(fid,'%d %f\n',3,2.5); "
      r"fclose(fid);", 11)
check_file("fprintf-file",
           r"fid=fopen('@TMP@/w2.txt','w'); fprintf(fid,'abc'); "
           r"fprintf(fid,'def'); fclose(fid);",
           "w2.txt", "abcdef")
check_file("fprintf-file",
           r"fid=fopen('@TMP@/w3.txt','w'); "
           r"fprintf(fid,'%d %d\n',[1 2;3 4]); fclose(fid);",
           "w3.txt", "1 3\n2 4\n")
# D16: fprintf return is bytes written; Taraz counts characters.
check("D16-fprintf-byte-count",
      "fid=fopen('@TMP@/uni.txt','w'); y=fprintf(fid,'سلام'); "
      "fclose(fid);", 8)
check("D16-fprintf-byte-count",
      "fid=fopen('@TMP@/uni2.txt','w'); y=fprintf(fid,'héllo'); "
      "fclose(fid);", 6)

check("fgetl-fgets",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fgetl(fid); fclose(fid);",
      "one")
check("fgetl-fgets",
      r"fid=fopen('@TMP@/lines.txt','r'); fgetl(fid); fgetl(fid); "
      r"y=fgetl(fid); fclose(fid);", "three")
check("fgetl-fgets",
      r"fid=fopen('@TMP@/lines.txt','r'); fgetl(fid); fgetl(fid); "
      r"fgetl(fid); y=fgetl(fid); fclose(fid);", -1)
check("fgetl-fgets",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fgets(fid); fclose(fid);",
      "one\n")
check("fgetl-fgets",
      r"fid=fopen('@TMP@/crlf.txt','r'); y=fgetl(fid); fclose(fid);",
      "one")
check("fgetl-fgets",
      r"fid=fopen('@TMP@/empty.txt','r'); y=fgetl(fid); fclose(fid);", -1)
# D15: fgets(fid,nchar) reads at most nchar characters; Taraz
# ignores nchar and returns the whole line.
check("D15-fgets-nchar",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fgets(fid,2); fclose(fid);",
      "on")
check("D15-fgets-nchar",
      r"fid=fopen('@TMP@/words.txt','r'); y=fgets(fid,5); fclose(fid);",
      "hello")

check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); y=feof(fid); fclose(fid);", 0)
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/empty.txt','r'); fgetl(fid); y=feof(fid); "
      r"fclose(fid);", 1)
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); fseek(fid,4,'bof'); "
      r"y=ftell(fid); fclose(fid);", 4)
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); fseek(fid,-5,'eof'); "
      r"y=fgetl(fid); fclose(fid);", "three")
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); fgetl(fid); "
      r"fseek(fid,0,'cof'); y=ftell(fid); fclose(fid);", 4)
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fseek(fid,2,-1); "
      r"z=ftell(fid); fclose(fid); y=z;", 2)
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); fgetl(fid); frewind(fid); "
      r"y=ftell(fid); fclose(fid);", 0)
check("feof-fseek-ftell",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fseek(fid,-5,'bof'); "
      r"fclose(fid);", -1)
# D07: fseek beyond EOF must fail (-1, position unchanged);
# Taraz succeeds and ftell reports the beyond-EOF position.
check("D07-fseek-beyond-eof",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fseek(fid,1000,'bof'); "
      r"fclose(fid);", -1)
check("D07-fseek-beyond-eof",
      r"fid=fopen('@TMP@/lines.txt','r'); fseek(fid,1000,'bof'); "
      r"y=ftell(fid); fclose(fid);", 0)
check("D07-fseek-beyond-eof",
      r"fid=fopen('@TMP@/lines.txt','r'); y=fseek(fid,10,'eof'); "
      r"fclose(fid);", -1)

# D12: fclose of an invalid fid errors in MATLAB (and Octave);
# Taraz silently returns -1.
check_err("D12-fclose-invalid-fid", r"y=fclose(999);")
check_err("D12-fclose-invalid-fid",
          r"fid=fopen('@TMP@/nums.txt','r'); fclose(fid); y=fclose(fid);")
check_err("D12-fclose-invalid-fid", r"y=fclose(-1);")

for fn, call in [("fgetl", "fgetl(999)"), ("feof", "feof(999)"),
                 ("fprintf", "fprintf(999,'x')"),
                 ("fscanf", "fscanf(999,'%d')"),
                 ("ftell", "ftell(999)"), ("frewind", "frewind(999)"),
                 ("fseek", "fseek(999,0,'bof')")]:
    check_err("errors-bad-fid", f"y={call};")

# ------------------------------------------------------------------
# fscanf / sscanf
# ------------------------------------------------------------------
check("fscanf",
      r"fid=fopen('@TMP@/nums.txt','r'); y=fscanf(fid,'%d'); fclose(fid);",
      [[1], [2], [3], [4], [5], [6]])
check("fscanf",
      r"fid=fopen('@TMP@/nums.txt','r'); y=fscanf(fid,'%d',[2 3]); "
      r"fclose(fid);", [[1, 3, 5], [2, 4, 6]])
check("fscanf",
      r"fid=fopen('@TMP@/nums.txt','r'); y=fscanf(fid,'%d',3); "
      r"fclose(fid);", [[1], [2], [3]])
check("fscanf",
      r"fid=fopen('@TMP@/nums.txt','r'); [a,y]=fscanf(fid,'%d %f'); "
      r"fclose(fid);", 6)  # format recycles over all six values
check("fscanf",
      r"fid=fopen('@TMP@/mix.txt','r'); y=fscanf(fid,'%d,%d,%d'); "
      r"fclose(fid);", [[10], [20], [30]])
check("fscanf",
      r"fid=fopen('@TMP@/mix.txt','r'); y=fscanf(fid,'%*d,%d'); "
      r"fclose(fid);", [[20]])
check("fscanf",
      r"fid=fopen('@TMP@/hex.txt','r'); [y,c]=fscanf(fid,'%x'); "
      r"fclose(fid);", [[255], [16]])
check("fscanf",
      r"fid=fopen('@TMP@/words.txt','r'); y=fscanf(fid,'%s'); "
      r"fclose(fid);", "helloworldfoobar")
check("fscanf",
      r"fid=fopen('@TMP@/words.txt','r'); y=fscanf(fid,'%c',5); "
      r"fclose(fid);", "hello")
check("fscanf",
      r"fid=fopen('@TMP@/empty.txt','r'); [a,y]=fscanf(fid,'%d'); "
      r"fclose(fid);", 0)
check("fscanf", r"[a,y]=sscanf('3 2.5','%d %f');", 2)
check("fscanf", r"y=sscanf('hello world','%s');", "helloworld")
for _ in range(60):
    vals = rng.integers(-999, 1000, size=int(rng.integers(1, 12)))
    write_file("rand.txt", " ".join(str(int(v)) for v in vals) + "\n")
    check("fscanf-random",
          r"fid=fopen('@TMP@/rand.txt','r'); y=fscanf(fid,'%d'); "
          r"fclose(fid);", [[int(v)] for v in vals])
# D08: after an exhaustive fscanf the format has recycled into EOF,
# so feof is 1 (Octave agrees); Taraz stops before the trailing
# newline and feof stays 0.
check("D08-feof-after-fscanf",
      r"fid=fopen('@TMP@/nums.txt','r'); fscanf(fid,'%d'); "
      r"y=feof(fid); fclose(fid);", 1)
check("D08-feof-after-fscanf",
      r"fid=fopen('@TMP@/mix.txt','r'); fscanf(fid,'%d,%d,%d'); "
      r"y=feof(fid); fclose(fid);", 1)
check("D08-feof-after-fscanf",
      r"fid=fopen('@TMP@/words.txt','r'); fscanf(fid,'%s'); "
      r"y=feof(fid); fclose(fid);", 1)

# ------------------------------------------------------------------
# textscan
# ------------------------------------------------------------------
check("textscan",
      r"fid=fopen('@TMP@/words.txt','r'); C=textscan(fid,'%s %s'); "
      r"y=C{2}{2}; fclose(fid);", "bar")
check("textscan",
      r"fid=fopen('@TMP@/csv.txt','r'); "
      r"C=textscan(fid,'%s %f','Delimiter',',','HeaderLines',1); "
      r"y=C{2}; fclose(fid);", [[30], [25]])
check("textscan", r"C=textscan('1 2 3 4','%f %f','CollectOutput',true); "
      r"y=C{1};", [[1, 2], [3, 4]])
check("textscan", r"C=textscan('1 2 3 4','%f',2); y=C{1};", [[1], [2]])
check("textscan", r"C=textscan('1 2 3 4','%*f %f'); y=C{1};",
      [[2], [4]])
# D18: a single-field format with an explicit Delimiter must keep
# reading delimiter-separated fields; Taraz stops after the first.
check("D18-textscan-delimiter-repeat",
      r"C=textscan('a,b,c','%s','Delimiter',','); y=C{1}{2};", "b")
check("D18-textscan-delimiter-repeat",
      r"C=textscan('1,2,3','%f','Delimiter',','); y=C{1};",
      [[1], [2], [3]])
check("D18-textscan-delimiter-repeat",
      r"C=textscan('a;b;c','%s','Delimiter',';'); y=C{1}{3};", "c")
for _ in range(40):
    vals = rng.standard_normal(int(rng.integers(1, 10)))
    s = " ".join(repr(float(v)) for v in vals)
    check("textscan-random", f"C=textscan('{s}','%f'); y=C{{1}};",
          [[float(v)] for v in vals])
# D09: scanset %[...] and quoted %q are documented MATLAB
# textscan specifiers (fscanf also takes %[...] in MATLAB/Octave);
# Taraz rejects all of them.
check("D09-scanset-quoted", r"C=textscan('a,b,c','%[^,]'); y=C{1}{2};",
      "b")
check("D09-scanset-quoted",
      r"fid=fopen('@TMP@/words.txt','r'); y=fscanf(fid,'%[^ ]'); "
      r"fclose(fid);", "hello")
check("D09-scanset-quoted", r"""C=textscan('"hi there" 5','%q %f'); y=C{1}{1};""",
      "hi there")
check("D09-scanset-quoted", r"C=textscan('abc123','%[a-z]'); y=C{1}{1};",
      "abc")
# D10: typed textscan specifiers carry classes (%d int32, %u
# uint32, %d8 int8, %f32 single); Taraz returns double for %d/%u
# and rejects %d8/%f32 outright.
check("D10-textscan-classes", r"C=textscan('1 2','%d'); y=class(C{1});",
      "int32")
check("D10-textscan-classes", r"C=textscan('1 2','%u'); y=class(C{1});",
      "uint32")
check("D10-textscan-classes", r"C=textscan('1 2','%d8'); y=class(C{1});",
      "int8")
check("D10-textscan-classes",
      r"C=textscan('1.5 2.5','%f32'); y=class(C{1});", "single")
# D11: 'EmptyValue' fills empty numeric fields; Taraz stops at the
# empty field and drops the rest.
check("D11-textscan-emptyvalue",
      r"C=textscan('1,,3','%f','Delimiter',',','EmptyValue',-1); "
      r"y=C{1};", [[1], [-1], [3]])
check("D11-textscan-emptyvalue",
      r"C=textscan(',2','%f','Delimiter',',','EmptyValue',0); y=C{1};",
      [[0], [2]])

# ------------------------------------------------------------------
# readmatrix / writematrix / readtable / writetable / importdata /
# fileread
# ------------------------------------------------------------------
check("readmatrix", r"y=readmatrix('@TMP@/data.csv');",
      [[1, 2, 3], [4, 5, 6]])
check("readmatrix", r"y=readmatrix('@TMP@/head.csv');",
      [[1, 2, 3], [4, 5, 6]])
check("readmatrix", r"y=readmatrix('@TMP@/ragged.csv');",
      [[1, 2, 3], [4, 5, float("nan")]])
check("readmatrix", r"y=readmatrix('@TMP@/semi.txt');", [[1, 2], [3, 4]])
check("readmatrix", r"y=readmatrix('@TMP@/mixed.csv');",
      [[1, float("nan"), 3], [4, float("nan"), 6]])
check("readmatrix",
      r"y=readmatrix('@TMP@/head.csv','NumHeaderLines',1);",
      [[1, 2, 3], [4, 5, 6]])
check("readmatrix", r"y=readmatrix('@TMP@/data.csv','Range','A1:B1');",
      [[1, 2]])
check_err("readmatrix", r"y=readmatrix('@TMP@/nope.csv');")
for _ in range(30):
    A = rng.integers(-100, 100, size=(int(rng.integers(1, 6)),
                                      int(rng.integers(1, 6))))
    lit = "[" + ";".join(" ".join(str(int(v)) for v in row) for row in A) + "]"
    check("writematrix-roundtrip",
          f"writematrix({lit},'@TMP@/rt.csv'); y=readmatrix('@TMP@/rt.csv');",
          A.tolist())
check("writematrix-roundtrip",
      r"writematrix([1 2;3 4],'@TMP@/rt2.txt','Delimiter',';'); "
      r"y=readmatrix('@TMP@/rt2.txt');", [[1, 2], [3, 4]])
check("writematrix-roundtrip",
      r"writematrix([1 2],'@TMP@/rt3.csv'); "
      r"writematrix([3 4],'@TMP@/rt3.csv','WriteMode','append'); "
      r"y=readmatrix('@TMP@/rt3.csv');", [[1, 2], [3, 4]])
# D13: writematrix/writetable file text: MATLAB writes plain
# integers ('17,24,...') and LF ends on Linux; Taraz writes '1.0'
# and CRLF.
check_file("D13-writematrix-text",
           r"writematrix([1 2;3 4],'@TMP@/wm.csv');",
           "wm.csv", "1,2\n3,4\n")
check_file("D13-writematrix-text",
           r"writematrix([1.5 2.25],'@TMP@/wm2.csv');",
           "wm2.csv", "1.5,2.25\n")
check_file("D13-writematrix-text",
           r"T=table([1;2],'VariableNames',{'x'}); "
           r"writetable(T,'@TMP@/wt.csv');",
           "wt.csv", "x\n1\n2\n")
check("readtable",
      r"T=readtable('@TMP@/csv.txt'); y=T.Properties.VariableNames{2};",
      "age")
check("readtable", r"T=readtable('@TMP@/csv.txt'); y=T.age;",
      [[30], [25]])
check("readtable", r"T=readtable('@TMP@/csv.txt'); y=size(T);", [[2, 2]])
check_err("readtable", r"y=readtable('@TMP@/nope.csv');")
check("writetable-roundtrip",
      r"T=table([1;2],[3;4],'VariableNames',{'x','y'}); "
      r"writetable(T,'@TMP@/wt2.csv'); T2=readtable('@TMP@/wt2.csv'); "
      r"y=T2.y;", [[3], [4]])
check("importdata", r"y=importdata('@TMP@/data.csv');",
      [[1, 2, 3], [4, 5, 6]])
check("importdata", r"S=importdata('@TMP@/head.csv'); y=S.data;",
      [[1, 2, 3], [4, 5, 6]])
check("importdata", r"S=importdata('@TMP@/head.csv'); y=S.colheaders{2};",
      "b")
# D14: importdata textdata holds every text cell (header row plus
# one row per data line, '' where numeric); Taraz keeps only the
# header row.
check("D14-importdata-textdata",
      r"S=importdata('@TMP@/csv.txt'); y=size(S.textdata);", [[3, 2]])
check("D14-importdata-textdata",
      r"S=importdata('@TMP@/csv.txt'); y=S.textdata{2,1};", "alice")
check("D14-importdata-textdata",
      r"S=importdata('@TMP@/csv.txt'); y=S.textdata{3,2};", "")
check("fileread", r"y=fileread('@TMP@/words.txt');",
      "hello world\nfoo bar\n")
check("fileread", r"y=class(fileread('@TMP@/words.txt'));", "char")
check("fileread", r"y=size(fileread('@TMP@/words.txt'));", [[1, 20]])
check_err("fileread", r"y=fileread('@TMP@/nope.txt');")
# D17: ferror is a documented MATLAB function; Taraz lacks it.
check("D17-ferror-missing", r"y=exist('ferror');", 5)
check("D17-ferror-missing",
      r"fid=fopen('@TMP@/nums.txt','r'); y=ferror(fid); fclose(fid);",
      "")

shutil.rmtree(TMP, ignore_errors=True)
tot_bad = sum(s[0] for s in stats.values())
tot = sum(s[1] for s in stats.values())
print(f"seed={SEED} runs={runs} cases={tot} mismatches={tot_bad}")
for sec in sorted(stats):
    bad, n = stats[sec]
    print(f"  {sec}: {bad}/{n}")
    if bad and sec in examples:
        print(f"    e.g. {examples[sec][:500]}")
sys.exit(1 if tot_bad else 0)
