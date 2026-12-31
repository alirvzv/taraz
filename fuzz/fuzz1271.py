#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1271 differential fuzzer: datetime / duration /
calendarDuration, fresh pass (Lane 2).

Family choice: the last dedicated datetime/duration fuzz was step
1105 (fixed step 1109), older than table/timetable (1126) and text
file I/O (1083 is older still, but its defect classes were the
format engine, re-covered by the string pass 1211); recent lanes
covered JSON (1263), image (1257), graph (1250), dense linear
algebra (1244), signal (1238), interpolation (1231), descriptive
statistics (1224), polynomials (1218) and strings (1211).  This
pass targets surfaces 1105 left thin: week/weekofmonth/iso week,
dateshift start/end/dayofweek with next/previous, between/caldiff
component selection, split, calendarDuration constructor forms,
duration display Format defaults, isbetween on duration, numeric
operands in plus/minus, set operations on calendarDuration,
fillmissing on date/time arrays, and the 'uuuu' format identifier,
while re-fuzzing construction/arithmetic/time zones against an
independent Python oracle.

Oracle: Python datetime/timedelta/calendar/zoneinfo where semantics
coincide, and documented MATLAB semantics read this run from
MathWorks pages: week (week 1 starts Jan 1, later weeks start
Sunday; 'weekofmonth' 1..5 per doc; 'iso-weekofyear' since R2023a),
plus (numeric operand with datetime/duration/calendarDuration is
a number of 24-hour days), isbetween (datetime OR duration
interval, closed by default), caldiff/between components (char,
cell or string array of years/quarters/months/weeks/days/time;
doc example caldiff(t,{'weeks','days'}) -> '4w 3d'), Compare
Dates and Time (duration(0:2:6,30,0) displays 00:30:00 02:30:00
...; calendarDuration has no relational operators), datetime
Format identifiers follow Unicode LDML ('uuuu' extended year),
zeros 'like' prototype data types are numeric/logical only.

Defect classes (documented MATLAB semantics):
  D01 duration(H,M,S) default Format is 'h' (char '5.20583 hr')
      instead of documented timer 'hh:mm:ss' ('05:12:21'); also
      duration text, timeofday and diff-of-datetime results.
  D02 duration/calendarDuration +/- numeric rejected instead of
      documented 24-hour-day operand (datetime +/- numeric works).
  D03 isbetween on duration rejected (documented datetime or
      duration interval).
  D04 between/caldiff 'weeks' component ignored: weeks+days
      returns total days ('19d' for documented '2w 5d'), weeks
      alone returns days in whole weeks ('14d' for '2w').
  D05 set operations on calendarDuration (unique/intersect/
      union/setdiff/ismember) crash with a raw class-repr error.
  D06 calendarDuration(X) matrix form (3- or 6-column component
      matrix, one duration per row) rejected.
  D07 Format identifier 'uuuu' rendered literally instead of the
      LDML extended year.
  D08 fillmissing on datetime/duration arrays rejected for every
      method (linear/previous/next/nearest/constant).
Oracle-uncertain classes (counted separately, NOT defects):
  O01 week 'weekofmonth' can return 6 (doc says 1..5; the
      Sunday-start definition yields 6 for 31-Mar-2024).
  O02 dateshift 'dayofweek' on the same weekday returns the same
      day (next-occurrence reading would add 7).
  O03 var(duration) returns a duration in the same unit.
  O04 min/max/sort on calendarDuration succeed although the type
      has no relational operators.
  O05 Format identifiers 'EEEE'/'EEE'/'w'/'ww'/'QQQQ'/'MMMMM'
      rendered literally or doubled (LDML vs MATLAB subset).
  O06 zeros/ones 'like' a datetime/duration prototype rejected
      (doc lists numeric/logical prototypes only).
  O07 duration('1.5') numeric text rejected.
Not asserted: 'now'/'today' wall-clock values, nonexistent or
ambiguous local times at DST transitions, leap seconds,
ArithmeticMethod (R2026b), locale names other than en_US.
"""
import calendar as _cal
import datetime as _dt
import random
from collections import Counter
from zoneinfo import ZoneInfo

import numpy as np

import mr

SEED = 12711271
CASES = 0
ELEMENTS = 0
MISMATCHES = []
CASES_BY_CLS = Counter()
rng = random.Random(SEED)
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def record(cls, label, src, got, want):
    MISMATCHES.append((cls, label, src, str(got)[:110], str(want)[:110]))


def norm(got):
    """Normalize an env value for comparison."""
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
    if isinstance(w, list) and w and isinstance(w[0], str):
        ELEMENTS += len(w)
        return g == w
    w = np.asarray(w, dtype=float)
    ELEMENTS += int(w.size)
    if not isinstance(g, np.ndarray):
        return False
    g = g.astype(float)
    if g.shape != w.shape:
        if g.size == w.size:
            g = g.ravel()
            w = w.ravel()
        else:
            return False
    return bool(np.all(np.isclose(g, w, rtol=1e-9, atol=1e-7,
                                  equal_nan=True)
                       | ((g == w) & np.isinf(g))))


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


def rdate(y0=1990, y1=2035):
    y = rng.randint(y0, y1)
    m = rng.randint(1, 12)
    d = rng.randint(1, _cal.monthrange(y, m)[1])
    return _dt.date(y, m, d)


def mdate(d):
    return f"datetime({d.year},{d.month},{d.day})"


def dstr(d):
    return f"{d.day:02d}-{MON[d.month - 1]}-{d.year}"


# ---------------------------------------------------------- S01 construct
for i in range(120):
    d = rdate()
    hh, mi, ss = rng.randint(0, 23), rng.randint(0, 59), rng.randint(0, 59)
    check("S01", f"comp-{i}",
          f"t=datetime({d.year},{d.month},{d.day},{hh},{mi},{ss});"
          f"y=[year(t) month(t) day(t) hour(t) minute(t) second(t)];",
          [[d.year, d.month, d.day, hh, mi, ss]])
    check("S01", f"weekday-{i}", f"y=weekday({mdate(d)});",
          [[d.isoweekday() % 7 + 1]])
    check("S01", f"quarter-{i}", f"y=quarter({mdate(d)});",
          [[(d.month - 1) // 3 + 1]])
    check("S01", f"eomday-{i}", f"y=eomday({d.year},{d.month});",
          [[_cal.monthrange(d.year, d.month)[1]]])
    # week-of-year: week 1 starts Jan 1, later weeks start Sunday
    jan1 = _dt.date(d.year, 1, 1)
    first_sun = jan1 + _dt.timedelta(days=(6 - jan1.weekday()) % 7
                                     if jan1.weekday() != 6 else 7)
    wk = 1 if d < first_sun else 2 + (d - first_sun).days // 7
    check("S01", f"week-{i}", f"y=week({mdate(d)});", [[wk]])
    check("S01", f"isoweek-{i}",
          f"y=week({mdate(d)},'iso-weekofyear');",
          [[d.isocalendar()[1]]])
    check("S01", f"isweekend-{i}", f"y=isweekend({mdate(d)});",
          [[1.0 if d.weekday() >= 5 else 0.0]])
    check("S01", f"datenum-{i}", f"y=datenum({mdate(d)});",
          [[d.toordinal() + 366]])
    check("S01", f"char-{i}", f"y=char({mdate(d)});", dstr(d))

# ---------------------------------------------------------- S02 arithmetic
for i in range(110):
    d = rdate()
    n = rng.randint(-400, 400)
    check("S02", f"plusdays-{i}", f"y=char({mdate(d)}+days({n}));",
          dstr(d + _dt.timedelta(days=n)))
    k = rng.randint(-36, 36)
    total = (d.year * 12 + d.month - 1) + k
    ny, nm = total // 12, total % 12 + 1
    nd = min(d.day, _cal.monthrange(ny, nm)[1])
    check("S02", f"pluscalmonths-{i}",
          f"y=char({mdate(d)}+calmonths({k}));",
          dstr(_dt.date(ny, nm, nd)))
    d2 = rdate()
    check("S02", f"diff-{i}",
          f"y=days({mdate(d2)}-{mdate(d)});", [[(d2 - d).days]])
    check("S02", f"cmp-{i}", f"y={mdate(d)}<{mdate(d2)};",
          [[1.0 if d < d2 else 0.0]])
    check("S02", f"plusnum-{i}", f"y=char({mdate(d)}+{n});",
          dstr(d + _dt.timedelta(days=n)))

# ---------------------------------------------------------- S03 duration
for i in range(110):
    h, mi, s = (rng.uniform(-50, 50), rng.uniform(-90, 90),
                rng.uniform(-120, 120))
    tot = h * 3600 + mi * 60 + s
    check("S03", f"dursec-{i}",
          f"y=seconds(duration({h!r},{mi!r},{s!r}));", [[tot]])
    x = rng.uniform(-100, 100)
    check("S03", f"conv-{i}", f"y=[hours(days({x!r})) minutes(hours({x!r}))"
          f" days(years({x!r}))];", [[x * 24, x * 60, x * 365.2425]])
    u, v = rng.uniform(-10, 10), rng.uniform(-10, 10)
    check("S03", f"durarith-{i}",
          f"y=hours(hours({u!r})+minutes({v!r}));", [[u + v / 60]])
    check("S03", f"durdiv-{i}", f"y=hours({u!r})/hours({v if abs(v) > 0.5 else 2!r});",
          [[u / (v if abs(v) > 0.5 else 2)]])
    for fn, f in (("floor", np.floor), ("ceil", np.ceil)):
        check("S03", f"{fn}-{i}",
              f"y=hours({fn}(duration({h!r},{mi!r},{s!r}),'hours'));",
              [[f(tot / 3600)]])
    check("S03", f"round-{i}",
          f"y=minutes(round(duration({h!r},{mi!r},{s!r}),'minutes'));",
          [[np.floor(tot / 60 + 0.5) if tot >= 0
            else -np.floor(-tot / 60 + 0.5)]])

# ---------------------------------------------------------- S04 dateshift
for i in range(90):
    d = rdate()
    unit = rng.choice(["year", "quarter", "month", "week", "day"])
    if unit == "year":
        start, end = _dt.date(d.year, 1, 1), _dt.date(d.year, 12, 31)
    elif unit == "quarter":
        qm = (d.month - 1) // 3 * 3 + 1
        start = _dt.date(d.year, qm, 1)
        em = qm + 2
        end = _dt.date(d.year, em, _cal.monthrange(d.year, em)[1])
    elif unit == "month":
        start = _dt.date(d.year, d.month, 1)
        end = _dt.date(d.year, d.month,
                       _cal.monthrange(d.year, d.month)[1])
    elif unit == "week":
        start = d - _dt.timedelta(days=(d.weekday() + 1) % 7)
        end = start + _dt.timedelta(days=6)
    else:
        start = end = d
    check("S04", f"shiftstart-{i}",
          f"y=char(dateshift({mdate(d)},'start','{unit}'));",
          dstr(start))
    check("S04", f"shiftend-{i}",
          f"y=char(dateshift({mdate(d)},'end','{unit}'));",
          dstr(end) if unit != "day" else dstr(d) + " 23:59:59")
    wd = rng.randint(1, 7)  # 1=Sunday
    delta = (wd - 1 - (d.weekday() + 1) % 7) % 7
    check("S04", f"dow-{i}",
          f"y=char(dateshift({mdate(d)},'dayofweek',{wd}));",
          dstr(d + _dt.timedelta(days=delta)))
    check("S04", f"dowprev-{i}",
          f"y=char(dateshift({mdate(d)},'dayofweek',{wd},'previous'));",
          dstr(d - _dt.timedelta(days=(7 - delta) % 7)))

# ---------------------------------------------------------- S05 between/split
for i in range(90):
    d = rdate(2000, 2030)
    k = rng.randint(0, 40)
    extra = rng.randint(0, 27)
    total = (d.year * 12 + d.month - 1) + k
    ny, nm = total // 12, total % 12 + 1
    base = _dt.date(ny, nm, min(d.day, _cal.monthrange(ny, nm)[1]))
    d2 = base + _dt.timedelta(days=extra)
    parts = []
    if k // 12:
        parts.append(f"{k // 12}y")
    if k % 12:
        parts.append(f"{k % 12}mo")
    if extra:
        parts.append(f"{extra}d")
    check("S05", f"between-{i}",
          f"y=char(between({mdate(d)},{mdate(d2)}));",
          " ".join(parts) if parts else "0d")
    check("S05", f"betweendays-{i}",
          f"y=char(between({mdate(d)},{mdate(d2)},'days'));",
          f"{(d2 - d).days}d")
    check("S05", f"caldiff-{i}",
          f"y=char(caldiff([{mdate(d)} {mdate(d2)}]));",
          " ".join(parts) if parts else "0d")
    yv, mv, dv = rng.randint(0, 5), rng.randint(0, 11), rng.randint(0, 30)
    check("S05", f"calctor-{i}",
          f"[a,b,c]=split(calendarDuration({yv},{mv},{dv}),"
          f"['years' 'months' 'days']);y=[a b c];"
          .replace("['years' 'months' 'days']",
                   '["years" "months" "days"]'),
          [[yv, mv, dv]])
    check("S05", f"split-{i}",
          f"y=split(calmonths({k}),'months');", [[k]])

# ---------------------------------------------------------- S06 format/parse
FMTS = [("yyyy-MM-dd", lambda d: d.isoformat()),
        ("dd-MMM-yyyy", dstr),
        ("MMMM d, yyyy",
         lambda d: f"{_cal.month_name[d.month]} {d.day}, {d.year}"),
        ("yy/MM/dd",
         lambda d: f"{d.year % 100:02d}/{d.month:02d}/{d.day:02d}"),
        ("eeee", lambda d: _cal.day_name[d.weekday()]),
        ("D", lambda d: str(d.timetuple().tm_yday))]
for i in range(90):
    d = rdate()
    fmt, fn = FMTS[i % len(FMTS)]
    check("S06", f"fmt-{i}",
          f"y=char(datetime({d.year},{d.month},{d.day},"
          f"'Format','{fmt}'));", fn(d))
    check("S06", f"parse-{i}",
          f"y=char(datetime('{d.isoformat()}',"
          f"'InputFormat','yyyy-MM-dd'));", dstr(d))
    hh = rng.randint(0, 23)
    check("S06", f"fmt12-{i}",
          f"y=char(datetime({d.year},{d.month},{d.day},{hh},5,6,"
          f"'Format','h:mm a'));",
          f"{hh % 12 or 12}:05 {'AM' if hh < 12 else 'PM'}")

# ---------------------------------------------------------- S07 time zones
ZONES = ["UTC", "Asia/Tehran", "America/New_York", "Europe/London",
         "Australia/Sydney", "Asia/Kathmandu", "Pacific/Chatham",
         "America/St_Johns"]
for i in range(80):
    d = rdate(2015, 2030)
    z = ZONES[i % len(ZONES)]
    aware = _dt.datetime(d.year, d.month, d.day, 12,
                         tzinfo=ZoneInfo(z))
    off = aware.utcoffset().total_seconds() / 3600
    check("S07", f"tzoff-{i}",
          f"y=hours(tzoffset(datetime({d.year},{d.month},{d.day},12,0,0,"
          f"'TimeZone','{z}')));", [[off]])
    check("S07", f"isdst-{i}",
          f"y=isdst(datetime({d.year},{d.month},{d.day},12,0,0,"
          f"'TimeZone','{z}'));",
          [[1.0 if aware.dst() else 0.0]])
    check("S07", f"posix-{i}",
          f"y=posixtime(datetime({d.year},{d.month},{d.day},12,0,0,"
          f"'TimeZone','{z}'));", [[aware.timestamp()]])

# ---------------------------------------------------------- S08 arrays
for i in range(80):
    ds = [rdate() for _ in range(5)]
    lit = "[" + " ".join(mdate(d) for d in ds) + "]"
    check("S08", f"sort-{i}", f"y=char(sort({lit}));",
          [dstr(d) for d in sorted(ds)])
    check("S08", f"minmax-{i}",
          f"y=[datenum(min({lit})) datenum(max({lit}))];",
          [[min(ds).toordinal() + 366, max(ds).toordinal() + 366]])
    lo, hi = sorted([rdate(), rdate()])
    check("S08", f"isbetween-{i}",
          f"y=isbetween({mdate(ds[0])},{mdate(lo)},{mdate(hi)});",
          [[1.0 if lo <= ds[0] <= hi else 0.0]])
    n = rng.randint(2, 9)
    check("S08", f"colon-{i}",
          f"y=numel({mdate(ds[0])}:caldays(1):"
          f"{mdate(ds[0] + _dt.timedelta(days=n))});", [[n + 1]])
    xs = [rng.randint(-50, 50) for _ in range(5)]
    check("S08", f"dursort-{i}",
          "y=days(sort(days([" + " ".join(map(str, xs)) + "])));",
          [sorted(xs)])

# ---------------------------------------------------------- D01 duration Format
for i in range(70):
    h, mi, s = rng.randint(0, 30), rng.randint(0, 59), rng.randint(0, 59)
    check("D01", f"durfmt-{i}", f"y=char(duration({h},{mi},{s}));",
          f"{h:02d}:{mi:02d}:{s:02d}")
    check("D01", f"durfmtprop-{i}",
          f"d=duration({h},{mi},{s});y=d.Format;", "hh:mm:ss")
for i in range(30):
    d = rdate()
    hh, mi = rng.randint(0, 23), rng.randint(0, 59)
    check("D01", f"timeofday-{i}",
          f"y=char(timeofday(datetime({d.year},{d.month},{d.day},"
          f"{hh},{mi},0)));", f"{hh:02d}:{mi:02d}:00")

# ---------------------------------------------------------- D02 numeric operand
for i in range(60):
    x = rng.randint(-20, 20)
    n = rng.randint(-5, 5)
    form = i % 4
    if form == 0:
        src, want = f"y=days(days({x})+{n});", x + n
    elif form == 1:
        src, want = f"y=days({n}+days({x}));", x + n
    elif form == 2:
        src, want = f"y=days(hours({x * 24})-{n});", x - n
    else:
        src, want = (f"y=char(calmonths({x})+{n});",
                     f"{x}mo {n}d" if x and n else
                     (f"{x}mo" if x else f"{n}d"))
    check("D02", f"numop-{i}", src, [[want]] if form < 3 else want)

# ---------------------------------------------------------- D03 isbetween duration
for i in range(50):
    a, b, c = sorted(rng.randint(-30, 30) for _ in range(3))
    x = rng.randint(-35, 35)
    check("D03", f"isbetdur-{i}",
          f"y=isbetween(days({x}),days({a}),days({c}));",
          [[1.0 if a <= x <= c else 0.0]])

# ---------------------------------------------------------- D04 weeks component
for i in range(60):
    d = rdate(2000, 2030)
    nd = rng.randint(7, 200)
    d2 = d + _dt.timedelta(days=nd)
    w, r = divmod(nd, 7)
    want = f"{w}w" + (f" {r}d" if r else "")
    if i % 2:
        src = (f"y=char(caldiff([{mdate(d)} {mdate(d2)}],"
               f"{{'weeks','days'}}));")
    else:
        src = (f"y=char(between({mdate(d)},{mdate(d2)},"
               f"{{'weeks','days'}}));")
    check("D04", f"weeks-{i}", src, want)

# ---------------------------------------------------------- D05 cal set ops
for i in range(50):
    a = sorted(rng.sample(range(0, 24), 4))
    b = sorted(rng.sample(range(0, 24), 3))
    la = "[" + " ".join(f"calmonths({v})" for v in a) + "]"
    lb = "[" + " ".join(f"calmonths({v})" for v in b) + "]"
    form = i % 5
    if form == 0:
        src = f"y=calmonths(unique({la}));"
        want = [a]
    elif form == 1:
        src = f"y=calmonths(intersect({la},{lb}));"
        want = [sorted(set(a) & set(b))]
    elif form == 2:
        src = f"y=calmonths(union({la},{lb}));"
        want = [sorted(set(a) | set(b))]
    elif form == 3:
        src = f"y=calmonths(setdiff({la},{lb}));"
        want = [sorted(set(a) - set(b))]
    else:
        src = f"y=ismember(calmonths({a[0]}),{lb});"
        want = [[1.0 if a[0] in b else 0.0]]
    check("D05", f"calset-{i}", src, want)

# ---------------------------------------------------------- D06 cal matrix ctor
for i in range(40):
    rows = [[rng.randint(0, 3), rng.randint(0, 11), rng.randint(0, 30)]
            for _ in range(3)]
    mat = "[" + ";".join(" ".join(map(str, r)) for r in rows) + "]"
    check("D06", f"calmat-{i}",
          f"c=calendarDuration({mat});y=[calyears(c) calmonths(c) "
          f"caldays(c)];",
          [[r[0], r[0] * 12 + r[1], r[2]] for r in rows])

# ---------------------------------------------------------- D07 uuuu
for i in range(40):
    d = rdate()
    check("D07", f"uuuu-{i}",
          f"y=char(datetime({d.year},{d.month},{d.day},"
          f"'Format','uuuu-MM-dd'));", d.isoformat())

# ---------------------------------------------------------- D08 fillmissing
for i in range(50):
    d = rdate()
    n = rng.randint(2, 20)
    form = i % 3
    if form == 0:
        src = (f"y=char(fillmissing([{mdate(d)} NaT "
               f"{mdate(d + _dt.timedelta(days=2 * n))}],'linear'));"
               )
        want = [dstr(d), dstr(d + _dt.timedelta(days=n)),
                dstr(d + _dt.timedelta(days=2 * n))]
    elif form == 1:
        src = f"y=days(fillmissing([days({n}) days(NaN) days({n + 4})],'linear'));"
        want = [[n, n + 2, n + 4]]
    else:
        src = (f"y=char(fillmissing([{mdate(d)} NaT],'previous'));"
               )
        want = [dstr(d), dstr(d)]
    check("D08", f"fillmiss-{i}", src, want)

# ---------------------------------------------------------- oracle-uncertain
for i in range(30):
    d = rdate()
    first = _dt.date(d.year, d.month, 1)
    first_sun = first + _dt.timedelta(
        days=(6 - first.weekday()) % 7 if first.weekday() != 6 else 7)
    wk = 1 if d < first_sun else 2 + (d - first_sun).days // 7
    check("O01", f"weekofmonth-{i}",
          f"y=week({mdate(d)},'weekofmonth');", [[min(wk, 5)]])
for i in range(20):
    d = rdate()
    wd = (d.weekday() + 1) % 7 + 1
    check("O02", f"dowsame-{i}",
          f"y=char(dateshift({mdate(d)},'dayofweek',{wd}));",
          dstr(d + _dt.timedelta(days=7)))
for i in range(20):
    xs = [rng.randint(1, 20) for _ in range(4)]
    check("O03", f"vardur-{i}",
          "y=class(var(days([" + " ".join(map(str, xs)) + "])));",
          "double")
for i in range(20):
    a, b = rng.randint(1, 12), rng.randint(13, 24)
    check_err("O04", f"calmin-{i}",
              f"y=min([calmonths({b}) calmonths({a})]);")
for i, fmt in enumerate(["EEEE", "EEE", "w", "ww", "QQQQ", "MMMMM"] * 4):
    d = rdate()
    check("O05", f"fmtx-{i}",
          f"y=char(datetime({d.year},{d.month},{d.day},"
          f"'Format','{fmt}'));",
          {"EEEE": _cal.day_name[d.weekday()],
           "EEE": _cal.day_abbr[d.weekday()],
           "w": "1",
           "ww": "01", "QQQQ": "Q1",
           "MMMMM": _cal.month_name[d.month][0]}[fmt])
for i in range(20):
    check("O06", f"zeroslike-{i}",
          f"y=class(zeros(1,{2 + i % 3},'like',datetime(2024,1,1)));",
          "datetime")
for i in range(20):
    v = rng.randint(1, 9)
    check("O07", f"durnumtext-{i}",
          f"y=hours(duration('{v}.5'));", [[v + 0.5]])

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
