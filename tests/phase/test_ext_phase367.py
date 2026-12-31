#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Phase 367 tests: string extraction/insertion/pad/reverse."""
from mr import run_source, EvalError


def val(src):
    return run_source(src).env["x"]


def expect_error(src):
    try:
        run_source(src)
    except EvalError:
        return
    raise AssertionError(f"expected EvalError: {src}")

# step 1357 (D04+N06): char input returns a cell column,
# every match, single match a 1x1 cell
assert val("x = extractBetween('a[42]b', '[', ']');").data == [["42"]]
assert val("x = extractBetween('x=1;y=2', '=', ';');").data == [["1"]]
assert val("x = extractBetween('abc', '[', ']');").data == [[""]]
assert val("x = extractBetween('[abc', '[', ']');").data == [[""]]
assert val("x = extractAfter('key=value=2', '=');") == "value=2"
assert val("x = extractBefore('key=value', '=');") == "key"
assert val("x = extractAfter('abc', 'z');") == ""
assert val("x = insertAfter('ab', 'a', 'X');") == "aXb"
assert val("x = insertBefore('ab', 'b', 'X');") == "aXb"
assert val("x = insertAfter('ab', 'z', 'X');") == "ab"
assert val("x = pad('42', 5, 'left');") == "   42"
assert val("x = pad('42', 5);") == "42   "
assert val("x = pad('42', 6, 'both');") == "  42  "
assert val("x = pad('longer', 3);") == "longer"
assert val("x = reverse('abc');") == "cba"
assert val("x = reverse('');") == ""
# cell input keeps shape
c = val("x = extractAfter({'a=1','b=2'}, '=');")
assert c.data == [["1", "2"]]
c = val("x = pad({'a','bb'}, 3, 'left');")
assert c.data == [["  a", " bb"]]
# string scalar stays string
s = val('x = reverse("abc");')
assert s.data == [["cba"]]
expect_error("x = extractBetween('abc', '', ']');")
expect_error("x = pad('a', -1);")
expect_error("x = pad('a', 3, 'middle');")
expect_error("x = reverse(42);")
print("phase 367 extract/pad/reverse: all tests passed")
