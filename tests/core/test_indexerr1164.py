#!/usr/bin/env python3
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Guard: out-of-range index message names size and index.

Daily user simulation 2026-12-30, friction 9: A(5) on a
two-element row said only that the index was out of range.
The message now names the requested index, the matrix size
and the selected dimension's length. The other two open
frictions of that day already hold in this tree and are
pinned here too: help with an unknown name suggests nothing
irrelevant, and an unterminated bracket names the expected
closing bracket.
"""
import subprocess
import sys
import os

ROOT = os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))
CHECKS = 0


def check(cond, label):
    global CHECKS
    CHECKS += 1
    if not cond:
        raise AssertionError(label)


def run(code):
    r = subprocess.run([sys.executable, "mr.py", "-e", code],
                       cwd=ROOT, capture_output=True, text=True,
                       timeout=300)
    return r.returncode, r.stdout + r.stderr


def main():
    rc, out = run("A=[1 2]; disp(A(5))")
    check(rc == 1, f"index rc={rc}: {out}")
    check("اندیس 5" in out and "1×2" in out and "2 عنصر" in out,
          f"index message lacks size/index: {out}")
    rc, out = run("A=[1 2;3 4]; disp(A(3,1))")
    check(rc == 1 and "اندیس 3" in out and "2×2" in out,
          f"2-D index message: {out}")
    rc, out = run("help nosuchfunc123")
    check(rc == 1 and "منظورت" not in out,
          f"irrelevant help suggestion: {out}")
    rc, out = run("x = [1 2;")
    check(rc == 1 and "انتظار ']'" in out,
          f"syntax expectation unnamed: {out}")
    rc, out = run("A=[1 2]; disp(A(2))")
    check(rc == 0 and out.strip() == "2",
          f"valid index broke: rc={rc} {out}")
    print(f"PASS {CHECKS}/{CHECKS}")


if __name__ == "__main__":
    main()
