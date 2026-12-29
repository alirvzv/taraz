#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives two levels up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__)))))
"""Step 1010 (Lane 1): set/get on graphics handles, findall/findobj.

Witness: the FIR script of the 2026-12-29c 48-script re-measure
died at set(findall(gcf,'Type','line'),'LineWidth',2) with the
control-system set error; findall returned empty with a live
line, findobj(gcf,...) errored, set/get on figure/gca/uifigure
all reached the system error, plot returned no handle and
plot(x,y,'LineWidth',2) was an invalid style. Oracle: the
documented MATLAB/Octave graphics property contract; state is
read back through independent surfaces (xlim(), title text,
legend, the step-1006 figure props store) wherever one exists.
Negative pins: unknown/ambiguous property, read-only property,
bad values and deleted handles are EvalError, never silence;
control-system and GUI set/get/findobj keep their old behaviour.
"""
import numpy as np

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


def num(env, name):
    return float(np.asarray(env[name], dtype=float).ravel()[0])


def vec(env, name):
    return np.asarray(env[name], dtype=float).ravel()


for name in ("set", "get", "findall", "findobj", "plot",
             "subplot"):
    assert name in mr.BUILTINS and name in mr.BUILTIN_HELP, name
PASS += 1
assert "findall" in mr.BUILTIN_HELP["findall"]
assert "LineWidth" in mr.BUILTIN_HELP["plot"]
PASS += 1

# --- the FIR witness line, exact form -------------------------
env = ok("figure('Name','FIR - Frequency Response');"
         " plot(1:5,[1 4 9 16 25]);"
         " set(findall(gcf,'Type','line'),'LineWidth',2);"
         " v=get(findall(gcf,'Type','line'),'LineWidth');").env
assert num(env, "v") == 2.0

# --- figure handles -------------------------------------------
env = ok("h=figure('Name','abc','NumberTitle','off');"
         " a=get(h,'Name'); b=get(h,'NumberTitle');"
         " set(h,'Name','xyz','Visible','off','Tag','f1');"
         " c=get(h,'Name'); d=get(gcf,'Tag');"
         " s=get(h);").env
assert env["a"] == "abc" and env["b"] == "off"
assert env["c"] == "xyz" and env["d"] == "f1"
assert env["s"].data[0][0]["Type"] == "figure"
assert env["s"].data[0][0]["Visible"] == "off"
env = ok("h=figure; set(h,'Position',[10 20 800 600],"
         "'Color','w'); p=get(h,'Position');"
         " c=get(h,'Color'); t=get(h,'Type');"
         " ch=get(h,'Children');").env
assert vec(env, "p").tolist() == [10, 20, 800, 600]
assert vec(env, "c").tolist() == [1, 1, 1]
assert env["t"] == "figure" and vec(env, "ch").size == 1
# partial property name, case-insensitive
env = ok("h=figure; set(h,'nam','p'); v=get(h,'NAME');").env
assert env["v"] == "p"
# set(h) lists writable names, Type is not among them
env = ok("h=figure; names=set(h); n=numel(names);").env
flat = env["names"].flat_column_major()
assert "Name" in flat and "Type" not in flat
assert num(env, "n") == len(flat)

# --- root ------------------------------------------------------
env = ok("figure; figure; cur=get(0,'CurrentFigure');"
         " kids=get(0,'Children');"
         " set(0,'CurrentFigure',1); now=gcf;").env
assert num(env, "cur") == 2.0
assert vec(env, "kids").tolist() == [1, 2]
assert num(env, "now") == 1.0

# --- axes handles: gca object and subplot code agree ----------
env = ok("plot(1:3,[1 4 9]); ax=gca;"
         " set(ax,'XLim',[0 10],'XGrid','on','Box','off');"
         " v=get(ax,'XLim'); w=xlim;"
         " g=get(ax,'XGrid'); b=get(ax,'Box');"
         " t=get(ax,'Type'); p=get(ax,'Parent');").env
assert vec(env, "v").tolist() == [0, 10]
assert vec(env, "w").tolist() == [0, 10]
assert env["g"] == "on" and env["b"] == "off"
assert env["t"] == "axes" and num(env, "p") == 1.0
env = ok("ax=subplot(1,2,2); plot([2 1]);"
         " set(ax,'Title','right','YLim',[0 5]);"
         " s=get(get(ax,'Title'),'String');"
         " y=get(ax,'YLim'); kids=get(ax,'Children');").env
assert env["s"] == "right"
assert vec(env, "y").tolist() == [0, 5]
assert vec(env, "kids").size == 1
# title() text is the same state get(ax,'Title') reads
env = ok("plot([1 2]); title('hello'); ax=gca;"
         " th=get(ax,'Title'); s=get(th,'String');"
         " set(th,'String','bye');").env
assert env["s"] == "hello"
# NextPlot <-> hold
env = ok("plot([1 2]); ax=gca; set(ax,'NextPlot','add');"
         " plot([2 1]); n=numel(findall(gcf,'Type','line'));"
         " m=get(ax,'NextPlot');").env
assert num(env, "n") == 2 and env["m"] == "add"
# XLimMode auto clears a manual limit
env = ok("plot(1:3,[1 4 9]); ax=gca;"
         " set(ax,'XLim',[0 10]);"
         " set(ax,'XLimMode','auto');"
         " m=get(ax,'XLimMode'); v=get(ax,'XLim');").env
assert env["m"] == "auto"
assert vec(env, "v").tolist() == [1, 3]

# --- line handles ---------------------------------------------
env = ok("h=plot(1:3,[1 4 9]);"
         " x=get(h,'XData'); y=get(h,'YData');"
         " t=get(h,'Type'); lw=get(h,'LineWidth');"
         " c=get(h,'Color');").env
assert vec(env, "x").tolist() == [1, 2, 3]
assert vec(env, "y").tolist() == [1, 4, 9]
assert env["t"] == "line" and num(env, "lw") == 0.5
assert np.allclose(vec(env, "c"),
                   [0.0, 0x72 / 255, 0xbd / 255])
env = ok("h=plot(1:3,[1 4 9]);"
         " set(h,'LineWidth',2.5,'Color','r','Marker','o',"
         "'MarkerSize',8,'LineStyle','--','Tag','ln1',"
         "'DisplayName','data');"
         " v=get(h,{'LineWidth','Marker','LineStyle',"
         "'Tag','DisplayName'});").env
cells = env["v"].data[0]
assert float(np.asarray(cells[0]).ravel()[0]) == 2.5
assert cells[1:] == ["o", "--", "ln1", "data"]
# XData/YData write reaches the series itself
env = ok("h=plot(1:3,[1 4 9]);"
         " set(h,'XData',[10 20 30],'YData',[3 2 1]);"
         " x=get(h,'XData'); y=get(h,'YData');").env
assert vec(env, "x").tolist() == [10, 20, 30]
assert vec(env, "y").tolist() == [3, 2, 1]
# several series: column of handles, vector set, cell get
env = ok("h=plot(1:3,[1 4 9; 2 3 4]');"
         " n=numel(h); set(h,'LineWidth',4);"
         " v=get(h,'LineWidth'); m=numel(v);").env
assert num(env, "n") == 2 and num(env, "m") == 2
assert [float(np.asarray(c).ravel()[0])
        for c in env["v"].flat_column_major()] == [4, 4]
# plot name-value pairs and axes target
env = ok("h=plot(1:3,[1 4 9],'LineWidth',2,'Color','r');"
         " v=get(h,'LineWidth'); c=get(h,'Color');").env
assert num(env, "v") == 2.0
assert vec(env, "c").tolist() == [1, 0, 0]
env = ok("ax=subplot(1,2,1); h=plot(ax,[1 2],[3 4]);"
         " n=numel(findall(gcf,'Type','line'));").env
assert num(env, "n") == 1
# set cell and struct forms
env = ok("h=plot([1 2]);"
         " set(h,{'LineWidth','Tag'},{3,'a'});"
         " a=get(h,'LineWidth');"
         " set(h,struct('LineWidth',5,'Tag','b'));"
         " b=get(h,'LineWidth'); t=get(h,'Tag');").env
assert num(env, "a") == 3 and num(env, "b") == 5
assert env["t"] == "b"
# get(h) struct carries the real values
env = ok("h=plot([1 2]); set(h,'LineWidth',7);"
         " s=get(h);").env
assert float(np.asarray(
    env["s"].data[0][0]["LineWidth"]).ravel()[0]) == 7

# --- findall / findobj ----------------------------------------
env = ok("figure; plot([1 2]); figure; plot([2 1]);"
         " a=findall(0,'Type','figure');"
         " b=findall(gcf,'Type','line');"
         " c=findobj('Type','axes');"
         " na=numel(a); nb=numel(b); nc=numel(c);").env
assert vec(env, "a").tolist() == [1, 2]
assert num(env, "nb") == 1 and num(env, "nc") == 2
env = ok("h=plot([1 2]); set(h,'Tag','target');"
         " f=findobj('Tag','target'); n=numel(f);"
         " same=(f==h);").env
assert num(env, "n") == 1 and num(env, "same") == 1
env = ok("plot([1 2]);"
         " a=findall(gcf,'-depth',1,'Type','axes');"
         " b=findall(gcf,'-depth',1,'Type','line');"
         " c=findall(gcf,'-property','LineWidth');"
         " na=numel(a); nb=numel(b); nc=numel(c);").env
assert num(env, "na") == 1 and num(env, "nb") == 0
assert num(env, "nc") >= 1
env = ok("h=plot([1 2]); set(h,'Tag','alpha');"
         " f=findobj('-regexp','Tag','^alp'); n=numel(f);"
         " g=findobj('Type','line','-or','Type','figure');"
         " m=numel(g);").env
assert num(env, "n") == 1 and num(env, "m") == 2
# HandleVisibility: findobj hides, findall shows
env = ok("h=plot([1 2]); set(h,'HandleVisibility','off');"
         " a=numel(findobj(gcf,'Type','line'));"
         " b=numel(findall(gcf,'Type','line'));"
         " set(0,'ShowHiddenHandles','on');"
         " c=numel(findobj(gcf,'Type','line'));").env
assert num(env, "a") == 0 and num(env, "b") == 1
assert num(env, "c") == 1
# no match is an empty column, not an error
env = ok("figure; h=findall(gcf,'Type','line');"
         " n=numel(h);").env
assert num(env, "n") == 0

# --- preserved behaviour: systems and GUI ----------------------
env = ok("sys=set(tf(1,[1 1]),'Ts',0.1);"
         " v=get(sys,'Ts'); s=get(sys);").env
assert num(env, "v") == 0.1
env = ok("h=msgbox('x'); c=uicontrol(h,'Tag','ok1010');"
         " n=length(findobj('Tag','ok1010'));"
         " set(c,'Position',[0 0 10 5]);"
         " v=get(c,'Tag');").env
assert num(env, "n") == 1 and env["v"] == "ok1010"
env = ok("f=uifigure('Name','app');"
         " set(f,'Name','app2','Visible','off');"
         " v=get(f,'Name'); w=get(f,'Visible');").env
assert env["v"] == "app2" and env["w"] == "off"
# plain plot/subplot/title flow unchanged
ok("subplot(1,2,1); plot([1 2]); title('Left');"
   " subplot(1,2,2); plot([2 1]); title('Right');"
   " sgtitle('Both');")
ok("figure; figure(1); plot(1:3,[1 4 9],'o'); grid('on');"
   " legend('a');")

# --- negative pins ---------------------------------------------
bad("h=figure; set(h,'NoSuchProp',1);")
bad("h=figure; v=get(h,'NoSuchProp');")
bad("h=figure; set(h,'Type','axes');")
bad("h=figure; set(h,'Visible','maybe');")
bad("h=figure; set(h,'Name',42);")
bad("h=plot([1 2]); set(h,'LineWidth',-1);")
bad("h=plot([1 2]); set(h,'LineWidth','thick');")
bad("h=plot([1 2]); set(h,'Color',[2 0 0]);")
bad("h=plot([1 2]); set(h,'Marker','bogus');")
bad("h=plot([1 2]); set(h,'LineStyle','wavy');")
bad("ax=gca; set(ax,'XLim',[10 0]);")
bad("ax=gca; set(ax,'XScale','sqrt');")
bad("h=figure; set(h,'T',1);")          # ambiguous prefix
bad("set(99,'Name','x');")              # no such figure
bad("h=findall(99,'Type','line');")     # invalid parent
bad("h=plot([1 2]); clf; set(h,'LineWidth',2);")  # deleted
bad("h=plot([1 2]); plot([3 4]);"
    " set(h,'LineWidth',2);")           # replaced series
bad("h=plot([1 2]); set(h,'XData',[1 2 3]);")  # length clash
bad("h=findall(gcf,'Type');")           # dangling criterion
bad("h=findall(gcf,'-bogus','line');")  # unknown option

print(f"test_compat1010: {PASS} checks OK")
