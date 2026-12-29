#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: script result echo, statement-separator and bracket-comma
syntax errors, end-of-input messages, and edit-distance suggestions
for undefined names and help.

Measured gaps (notes/FRICTION-MEASURE-2026-12-29-fa.md): no assignment
echoed in script execution (the REPL was correct), 'x = 5 6' and
'x = [1,,2]' were silently accepted, end of input reported an empty
token '', and an undefined-function call suggested nothing while help
suggested an irrelevant name for a topic word.

Echo scope is deliberate: the command-line script path (file and -e)
echoes as MATLAB does; run_source defaults to no echo because it is
the programmatic path the suites drive with expected outputs written
without echo. run_source(echo_results=True) is the same script mode.
"""
import contextlib
import io
import os
import tempfile

from mr import (run_source, main, repl_incomplete, ReplSession,
                ParseError, EvalError, _suggest_name, _edit_distance)

CHECKS = 0


def check(cond, label):
    global CHECKS
    CHECKS += 1
    assert cond, label


def out(src, echo=True):
    return run_source(src, echo_results=echo).output


def err(src):
    try:
        run_source(src)
    except (ParseError, EvalError) as e:
        return str(e)
    raise AssertionError(f"expected an error: {src!r}")


def main_guard():
    # --- script echo: MATLAB's rule, ';' suppresses, ',' does not
    check(out("x = 5\ny = x + 1\ndisp(y)")
          == ["x =\n    5", "y =\n    6", "6"], "assign echoes")
    check(out("x = 5;\ny = 6;") == [], "semicolon suppresses")
    check(out("x = 5, y = 6") == ["x =\n    5", "y =\n    6"],
          "comma does not suppress")
    check(out("[a, b] = deal(1, 2)") == ["a =\n    1", "b =\n    2"],
          "massign echoes each target")
    check(out("[a, b] = deal(1, 2);") == [], "massign ';' suppresses")
    check(out("A = zeros(2);\nA(1,1) = 9")
          == ["A =\n    9  0\n    0  0"], "indexed assign echoes whole A")
    check(out("s.x = 5") == ["s =\n    struct with fields:\n        x: 5"],
          "field assign echoes whole s")
    check(out("C = {1, 2};\nC{2} = 9")
          == ["C =\n    1x2 cell array\n        {[1]}    {[9]}"],
          "cell assign echoes whole C")
    check(out("for i = 1:2\n q = i * 2\nend")
          == ["q =\n    2", "q =\n    4"], "loop body echoes each turn")
    check(out("for i = 1:2\n q = i * 2;\nend") == [],
          "loop body ';' suppresses")
    check(out("function t = f(v)\n t = v + 1\nend\nz = f(2);")
          == ["t =\n    3"], "function body echoes")
    check(out("A = [1 2; 3 4]") == ["A =\n    1  2\n    3  4"],
          "matrix echoes")
    check(out("s = 'hi'") == ["s =\n    'hi'"], "char echoes quoted")

    # --- bare expression: ans is set and echoed; ';' hides the print
    it = run_source("x = 5;\nx + 1", echo_results=True)
    check(it.output == ["ans =\n    6"]
          and float(it.env["ans"][0, 0]) == 6, "bare expr sets ans")
    it = run_source("x = 5;\nx + 1;\ndisp(ans)", echo_results=True)
    check(it.output == ["6"] and float(it.env["ans"][0, 0]) == 6,
          "';' suppresses ans print, ans still set")
    check(out("fprintf('hi\\n')") == ["hi", "ans =\n    3"],
          "fprintf count lands in ans")
    it = run_source("disp(7)", echo_results=True)
    check(it.output == ["7"] and "ans" not in it.env,
          "zero-output disp sets no ans")
    it = run_source("help sqrt", echo_results=True)
    check(len(it.output) == 1 and "ans" not in it.env,
          "help sets no ans")

    # --- scope: programmatic default unchanged, CLI echoes, REPL once
    check(out("x = 5\ny = 6", echo=False) == [],
          "run_source default does not echo (suite outputs stand)")
    check(run_source("x = 5;\nx + 1").output == ["6"],
          "run_source default bare expr unchanged")
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "s.m")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write("x = 5\ny = x + 1\nz = 9;\n")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["taraz", path])
        check(rc == 0 and buf.getvalue() == "x =\n    5\ny =\n    6\n",
              "CLI script file echoes")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = main(["taraz", "-e", "x = 5"])
        check(rc == 0 and buf.getvalue() == "x =\n    5\n",
              "CLI -e echoes")
    session = ReplSession()
    check(session.feed("x = 5") == ["x =\n    5"],
          "REPL echoes exactly once")

    # --- syntax: two statements need a separator, not a space
    for src in ("x = 5 6", "x = 5 y = 6", "a b",
                "disp(1) disp(2)"):
        msg = err(src)
        check("انتظار ';' یا ',' یا پایان خط بود" in msg,
              f"separator error: {src!r} -> {msg}")
    check(out("x = 5; y = 6", echo=False) == [], "';' separates")
    check(out("if true, disp(1), else, disp(2), end", echo=False)
          == ["1"], "comma separates block statements")
    # a statement right after a block header on the same line is
    # valid MATLAB (try statements, catch statements end); only two
    # statements need a separator
    check(out("if true disp(1) end", echo=False) == ["1"],
          "statement after if header needs no separator")
    check(float(run_source(
        "try error('x'); s = 0; catch; s = 1; end").env["s"][0, 0])
        == 1, "statement after try needs no separator")

    # --- syntax: a bracket comma needs an element before it
    for src in ("x = [1,,2]", "x = {1,,2}", "x = [,1]", "x = [1;,2]"):
        msg = err(src)
        check("',' بی‌جا" in msg, f"bracket comma error: {src!r} -> {msg}")
    check(float(run_source("x = [1,2];").env["x"][0, 1]) == 2,
          "ordinary bracket comma still parses")
    check(float(run_source("x = [1,\n2];").env["x"][0, 1]) == 2,
          "comma-newline row continues")

    # --- syntax: end of input names the expectation, never ''
    for src, want in (("x = (1 +", "انتظار عبارت بود"),
                      ("A = [1 2; 3", "انتظار ']' بود"),
                      ("x = {1, 2", "انتظار '}' بود"),
                      ("disp('hi'", "انتظار ')' بود"),
                      ("if x > 1", "انتظار 'end' بود")):
        msg = err(src)
        check(want in msg and "ورودی تمام شد" in msg and "''" not in msg,
              f"eof message: {src!r} -> {msg}")
    msg = err("x = * 2")
    check("نشانهٔ نامنتظر '*'" in msg and "انتظار عبارت بود" in msg,
          "unexpected token names the expectation")
    check(repl_incomplete("x = (1 +") and repl_incomplete("if x > 1")
          and repl_incomplete("x = [1 2;")
          and not repl_incomplete("x = 5"),
          "REPL still detects incomplete input")

    # --- suggestions: edit distance over the real registry
    check(_edit_distance("srot", "sort", 1) == 1,
          "transposition costs one edit")
    check(_suggest_name("sqqqrt", ["sqrt", "sort"]) is None,
          "past the threshold suggests nothing")
    for src, want in (("y = sqqrt(4);", "منظورت sqrt بود؟"),
                      ("y = sortt([2 1]);", "منظورت sort بود؟"),
                      ("y = srot([2 1]);", "منظورت sort بود؟"),
                      ("y = SQRT(4);", "منظورت sqrt بود؟"),
                      ("help sqqrt", "منظورت sqrt بود؟"),
                      ("help fft2x", "منظورت fft2 بود؟"),
                      ("help meanx", "منظورت mean بود؟"),
                      ("help linprog2", "منظورت linprog بود؟"),
                      ("count = 3;\ncoutn", "منظورت count بود؟")):
        msg = err(src)
        check(want in msg, f"suggestion: {src!r} -> {msg}")
    msg = err("function y = mycalc(x)\n y = x + 1;\nend\nz = mycal(1);")
    check("منظورت mycalc بود؟" in msg,
          f"user-function typo suggests the user function: {msg}")
    # a topic word is not a typo: no irrelevant suggestion
    for src in ("help ode", "help gpu", "help optimization",
                "help matrix", "help symbolic", "help readcsv",
                "help zzzqqq"):
        msg = err(src)
        check("منظورت" not in msg
              and "help فهرست تابع‌ها را نشان می‌دهد" in msg,
              f"topic gets no suggestion: {src!r} -> {msg}")
    msg = err("y = zzzqqq(1);")
    check("تابع تعریف‌نشده: zzzqqq" in msg and "منظورت" not in msg,
          "far undefined name suggests nothing")

    print(f"{CHECKS} checks passed")


if __name__ == "__main__":
    main_guard()
