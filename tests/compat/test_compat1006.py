#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1006 (Lane 1/5): figure('Name',...) name-value pairs.

Witness: 2026-12-29c re-measure of the 48 real scripts
(notes/COMPETITOR-COMPAT-REMEASURE-2026-12-29c-fa.md). Largest
failure class was MathWorks demo data (14/29, copyrighted, not
fabricated); next closable-by-ext class was figure('Name',...)
killing both signal scripts. Oracle: documented MATLAB/Octave
figure property contract. Negative pins: unknown property, odd
pair count and bad on/off values are EvalError, never silence;
plain figure/figure(n) keep core behaviour.
"""
import mr
from mr import EvalError, run_source

PASS = 0


def ok(src):
    global PASS
    res = run_source(src)
    PASS += 1
    return res


def bad(src):
    global PASS
    try:
        run_source(src)
    except EvalError:
        PASS += 1
        return
    raise AssertionError(f"expected EvalError: {src!r}")


assert "figure" in mr.BUILTINS and "figure" in mr.BUILTIN_HELP
PASS += 1

# exact corpus lines (MATLAB_DSP project.m:67, FIR fir_filter_design.m:61)
ok("figure('Name', 'AM and FM Modulation/Demodulation (Optimized)', "
   "'NumberTitle', 'off');")
ok("plot_title = 'FIR'; figure('Name', [plot_title ' - Frequency Response']);")
ok("figure('Name','x','Position',[100 100 800 600],'Visible','off',"
   "'Color','w','MenuBar','none','ToolBar','none','Resize','off');")

# handle returned, numbering continues, figure(n,...) reuses n
env = ok("h = figure('Name','a'); h2 = figure;").env
assert float(env["h"].flat[0]) == 1.0
assert float(env["h2"].flat[0]) == 2.0
env = ok("figure(3); h = figure(3,'Name','b'); g = gcf;").env
assert float(env["h"].flat[0]) == 3.0
assert float(env["g"].flat[0]) == 3.0

# core behaviour untouched
ok("figure; figure(1); plot(1:3, [1 4 9]);")
bad("figure(0);")
bad("figure(-1);")

# negative pins
bad("figure('NoSuchProp', 1);")
bad("figure('Name');")
bad("figure('Name', 42);")
bad("figure('NumberTitle', 'maybe');")
bad("figure(1, 'Name');")
bad("figure('Visible', 'yes');")

print(f"test_compat1006: {PASS} checks OK")
