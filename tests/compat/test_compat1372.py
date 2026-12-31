#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(
    _os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1372: idivide was entirely missing (undefined-function
error) although it is core MATLAB/Octave integer division.
Semantics pinned from the documented MATLAB/Octave contract
(no Octave binary on this machine at measurement time):
- default 'fix' rounds toward zero: idivide(int8(-7),int8(2))=-3,
  unlike integer ./ which rounds to nearest (-4, already green).
- 'floor'=-4, 'ceil'=-3 for -7/2; 'round' ties away from zero:
  5/2=3, -5/2=-3.
- class preserved; scalar double on either side; implicit
  expansion of a scalar divisor.
- division by zero saturates (5/0=127, -5/0=-128, 0/0=0 for
  int8), matching the existing integer ./ behaviour, and the
  quotient saturates: idivide(int8(-128),int8(-1))=127.
- mixed integer classes and double/double are errors.
"""
import numpy as np

from mr import run_source

PASS = 0


def val(src):
    global PASS
    PASS += 1
    return run_source(src).env["x"]


def scalar(src):
    return np.asarray(val(src)).ravel().tolist()


assert scalar("x=idivide(int8(-7),int8(2));") == [-3]
assert scalar("x=idivide(int8(7),int8(2));") == [3]
assert scalar("x=idivide(int8(-7),int8(2),'fix');") == [-3]
assert scalar("x=idivide(int8(-7),int8(2),'floor');") == [-4]
assert scalar("x=idivide(int8(-7),int8(2),'ceil');") == [-3]
assert scalar("x=idivide(int8(7),int8(-2),'floor');") == [-4]
assert scalar("x=idivide(int8(5),int8(2),'round');") == [3]
assert scalar("x=idivide(int8(-5),int8(2),'round');") == [-3]
assert scalar("x=idivide(int8(7),int8(2),'round');") == [4]
assert scalar("x=idivide(int8([7 -7]),int8(2));") == [3, -3]
assert scalar("x=idivide(int8([7 -7]),int8([2 2]),'floor');") == [3, -4]
assert scalar("x=idivide(int8(7),2);") == [3]
assert scalar("x=idivide(7,int8(2));") == [3]
assert scalar("x=idivide(uint8(7),uint8(2));") == [3]
assert val("x=class(idivide(int16(7),int16(2)));") == "int16"
assert val("x=class(idivide(uint32(7),uint32(2)));") == "uint32"
assert scalar("x=idivide(int8(5),int8(0));") == [127]
assert scalar("x=idivide(int8(-5),int8(0));") == [-128]
assert scalar("x=idivide(int8(0),int8(0));") == [0]
assert scalar("x=idivide(int8(-128),int8(-1));") == [127]
assert scalar("x=idivide(int64(-7),int64(2),'floor');") == [-4]
for bad in ("x=idivide(7,2);",
            "x=idivide(int8(7),int16(2));",
            "x=idivide(int8(7),int8(2),'banker');",
            "x=idivide(int8([1 2]),[1 2]);"):
    PASS += 1
    try:
        run_source(bad)
    except Exception:
        pass
    else:
        raise AssertionError(f"expected error: {bad}")
print(f"PASS {PASS}/{PASS}")
