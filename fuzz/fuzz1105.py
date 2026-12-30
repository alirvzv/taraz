#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1105 differential fuzzer: datetime / duration /
calendarDuration, fresh pass (Lane 2).

Previous pass was step 1057 (fixed step 1061); it explicitly left
time zones (except UTC) and display format unasserted.  This pass
targets those plus property assignment, text parsing failure mode,
mixed-operand comparisons, element-wise duration division, matrix
multiplication of durations, growth assignment, and the proleptic
year range, while re-fuzzing construction/arithmetic/indexing/
sorting against an independent Python oracle.

Oracle: Python datetime/timedelta/calendar/zoneinfo where semantics
coincide, and documented MATLAB semantics read live this run from
MathWorks pages: datetime (component arrays must be integer except
seconds; fractional seconds in S; 'InputFormat'/'Format'/'TimeZone'
name-value pairs; ConvertFrom datenum/excel/juliandate/posixtime;
Year property zero/negative for BCE, proleptic ISO calendar),
NaT (datetime creates NaT automatically when it cannot convert
text; NaT(sz,'Format',fmt) and NaT(___,'TimeZone',tz) forms),
Extract/Assign components (t.Year=2014, t.Month=[1 2 3],
t.TimeZone='Europe/Berlin', t.Day=[-1 1 32] adjust), Set Display
Format (datetime tokens yyyy-MM-dd, MMMM d yyyy, eeee...h:mm a,
HH:mm:ss Z, quoted literals, 'default'/'defaultdate'; duration
'y/d/h/m/s' and timer 'dd:hh:mm:ss'/'hh:mm:ss'; calendarDuration
Format chars y q m w d t, must include m, d, t), Compare Dates and
Time (relational operators take time zones/DST into account;
calendarDuration has no relational operators; numeric compared to
duration counts as fixed 24-hour days; datetime compared to text),
rdivide (duration is a supported type, implicit expansion since
R2020b), Core Functions Supporting Date and Time Arrays (eq..gt,
plus/minus/times/rdivide/ldivide/mtimes/mrdivide/mldivide/diff/
sum, abs/floor/ceil/round, min/max/mean/median/mode, set ops,
char/string/cellstr), string (string(A,dateFmt); missing displays
as <missing>), calmonths (integer calendar units only; Jan 31 +
1 calmonth clamps to Feb 28/29), between/caldiff (t1+between==t2).

Not asserted (oracle ambiguous or version-dependent): calendar-
Duration == / ~= (core-functions page lists eq for the family,
Compare page says no relational operators), flip/circshift on
date/time arrays, [calendarDuration duration] concatenation,
duration from cellstr, duration + numeric, floor(datetime,unit),
dateshift 'end' time-of-day, nonexistent/ambiguous local times at
DST transitions, 'QQQ'/'w' format tokens, sum/diff/cumsum of
calendarDuration (sum errors in MATLAB per MathWorks Answers),
ArithmeticMethod='endofmonth' (R2026b), leap seconds/TimeStandard.
"""
import calendar as _cal
import datetime as _dt
import math
import random
from collections import Counter
from zoneinfo import ZoneInfo

import numpy as np

import mr

SEED = 11051105
CASES = 0
ELEMENTS = 0
MISMATCHES = []  # (class, repro, got, want)


def run(src):
    return mr.run_source(src).env


def arr_eq(got, want):
    if isinstance(want, str):
        return got == want
    g = np.asarray(got)
    w = np.asarray(want)
    if g.dtype.kind in "US" or w.dtype.kind in "US":
        return g.tolist() == w.tolist()
    if g.shape != w.shape:
        if g.size == 1 and w.size == 1:
            g, w = g.ravel(), w.ravel()
        else:
            return False
    if g.dtype.kind == "b" or w.dtype.kind == "b":
        return bool(np.array_equal(g.astype(bool), w.astype(bool)))
    g = g.astype(float)
    w = w.astype(float)
    both_nan = np.isnan(g) & np.isnan(w)
    close = np.isclose(g, w, rtol=1e-9, atol=1e-7, equal_nan=False)
    inf_eq = (g == w) & np.isinf(g)
    return bool(np.all(close | both_nan | inf_eq))


def check(cls, src, want, var="y"):
    global CASES, ELEMENTS
    CASES += 1
    ELEMENTS += int(np.asarray(want).size) if not isinstance(want, str) else 1
    try:
        got = run(src)[var]
    except Exception as e:  # noqa: BLE001
        MISMATCHES.append((cls, src, "ERR " + str(e)[:90], repr(want)[:90]))
        return
    data = got if isinstance(got, (np.ndarray, str)) \
        else getattr(got, "data", got)
    if not arr_eq(data, want):
        MISMATCHES.append((cls, src, repr(data)[:110], repr(want)[:110]))


def check_err(cls, src):
    global CASES
    CASES += 1
    try:
        run(src)
    except Exception:  # noqa: BLE001
        return
    MISMATCHES.append((cls, src, "no error", "error"))


rng = random.Random(SEED)
EPOCH = _dt.datetime(1970, 1, 1)


def rand_dt(y0=1990, y1=2035):
    return _dt.datetime(rng.randint(y0, y1), rng.randint(1, 12),
                        rng.randint(1, 28), rng.randint(0, 23),
                        rng.randint(0, 59), rng.randint(0, 59))


def dtlit(w):
    return (f"datetime({w.year},{w.month},{w.day},"
            f"{w.hour},{w.minute},{w.second})")


def vec(v):
    return "[" + " ".join(repr(float(x)) for x in v) + "]"


# ------------------------------------------------------------------
# 1. Construction, normalization, component extraction vs Python
# ------------------------------------------------------------------
for _ in range(250):
    w = rand_dt()
    src = f"t={dtlit(w)};"
    check("D11", src + "y=[year(t) month(t) day(t) hour(t) minute(t) second(t)];",
          [[w.year, w.month, w.day, w.hour, w.minute, w.second]])
    check("OK", src + "y=[t.Year t.Month t.Day t.Hour t.Minute t.Second];",
          [[w.year, w.month, w.day, w.hour, w.minute, w.second]])
    check("D11", src + "[a,b,c]=ymd(t);[d,e,f]=hms(t);y=[a b c d e f];",
          [[w.year, w.month, w.day, w.hour, w.minute, w.second]])
    # MATLAB weekday: Sunday=1 .. Saturday=7
    check("OK", src + "y=weekday(t);", [[(w.weekday() + 1) % 7 + 1]])
    check("OK", src + "y=[quarter(t) day(t,'dayofyear')];",
          [[(w.month - 1) // 3 + 1, w.timetuple().tm_yday]])
    check("OK", src + "y=hours(timeofday(t));",
          [[w.hour + w.minute / 60 + w.second / 3600]])

# out-of-range components normalize into adjacent units (documented)
for _ in range(120):
    y, mo = rng.randint(2000, 2030), rng.randint(-14, 26)
    d, h = rng.randint(-40, 70), rng.randint(-30, 50)
    mi, s = rng.randint(-90, 130), rng.randint(-90, 130)
    yy = y + (mo - 1) // 12
    mm = (mo - 1) % 12 + 1
    w = _dt.datetime(yy, mm, 1) + _dt.timedelta(days=d - 1, hours=h,
                                                minutes=mi, seconds=s)
    check("D11", f"t=datetime({y},{mo},{d},{h},{mi},{s});"
                "y=[year(t) month(t) day(t) hour(t) minute(t) second(t)];",
          [[w.year, w.month, w.day, w.hour, w.minute, w.second]])

# fractional seconds and the millisecond argument (documented)
for _ in range(40):
    ms = rng.choice([1, 25, 125, 500, 999])
    check("OK", f"t=datetime(2024,1,15,10,30,15,{ms});y=second(t);",
          [[15 + ms / 1000]])
    check("OK", f"t=datetime(2024,1,15,10,30,{15 + ms / 1000});y=second(t);",
          [[15 + ms / 1000]])

# datevec matrix construction
for _ in range(40):
    rows = [rand_dt() for _ in range(3)]
    lit = "[" + ";".join(f"{w.year} {w.month} {w.day} {w.hour} "
                         f"{w.minute} {w.second}" for w in rows) + "]"
    check("OK", f"t=datetime({lit});y=[year(t) month(t) day(t)];",
          [[w.year, w.month, w.day] for w in rows])

# ------------------------------------------------------------------
# 2. Text parsing: ISO/common forms and InputFormat
# ------------------------------------------------------------------
for _ in range(120):
    w = rand_dt()
    iso = w.strftime("%Y-%m-%d %H:%M:%S")
    check("OK", f"t=datetime('{iso}');y=[year(t) month(t) day(t) hour(t)];",
          [[w.year, w.month, w.day, w.hour]])
    check("OK", f"t=datetime('{w.strftime('%d-%b-%Y')}');"
                "y=[year(t) month(t) day(t)];",
          [[w.year, w.month, w.day]])
    check("OK", f"t=datetime('{w.strftime('%d/%m/%Y')}','InputFormat',"
                "'dd/MM/yyyy');y=[year(t) month(t) day(t)];",
          [[w.year, w.month, w.day]])
    check("OK", f"t=datetime('{w.strftime('%m/%d/%Y')}','InputFormat',"
                "'MM/dd/yyyy');y=[year(t) month(t) day(t)];",
          [[w.year, w.month, w.day]])
check("OK", "t=datetime({'2024-01-01';'2024-01-02'});y=size(t);", [[2, 1]])
check("OK", 't=datetime(["2024-01-01" "2024-01-02"]);y=size(t);', [[1, 2]])

# ------------------------------------------------------------------
# 3. ConvertFrom / inverse conversions
# ------------------------------------------------------------------
for _ in range(80):
    w = rand_dt()
    posix = (w - EPOCH).total_seconds()
    check("D11", f"t=datetime({posix!r},'ConvertFrom','posixtime');"
                "y=[year(t) month(t) day(t) hour(t) minute(t) second(t)];",
          [[w.year, w.month, w.day, w.hour, w.minute, w.second]])
    check("OK", f"y=posixtime({dtlit(w)});", [[posix]])
    # datenum: days since 0-Jan-0000 proleptic = ordinal + 366
    dn = w.toordinal() + 366 + (w.hour * 3600 + w.minute * 60
                                 + w.second) / 86400
    check("OK", f"y=datenum({dtlit(w)});", [[dn]])
    check("OK", f"t=datetime({dn!r},'ConvertFrom','datenum');"
                "y=[year(t) month(t) day(t)];",
          [[w.year, w.month, w.day]])
    # juliandate = datenum + 1721058.5 - 1 ... via known anchor:
    # datetime(2024,1,1) juliandate 2460310.5, datenum 739252
    check("OK", f"y=juliandate({dtlit(w)})-datenum({dtlit(w)});",
          [[2460310.5 - 739252]])
    # excel serial: 44927 = 2023-01-01, datenum(2023,1,1)=738887
    check("OK", f"y=exceltime({dtlit(w)})-datenum({dtlit(w)});",
          [[44927 - 738887]])

# ------------------------------------------------------------------
# 4. Duration arithmetic vs timedelta
# ------------------------------------------------------------------
UNITS = {"years": 365.2425 * 86400, "days": 86400, "hours": 3600,
         "minutes": 60, "seconds": 1, "milliseconds": 0.001}
for _ in range(200):
    a = rng.uniform(-100, 100)
    b = rng.uniform(-100, 100)
    ua, ub = rng.choice(list(UNITS)), rng.choice(list(UNITS))
    sa, sb = a * UNITS[ua], b * UNITS[ub]
    base = f"x={ua}({a!r});z={ub}({b!r});"
    check("OK", base + "y=seconds(x+z);", [[sa + sb]])
    check("OK", base + "y=seconds(x-z);", [[sa - sb]])
    check("OK", base + "y=x>z;", [[sa > sb]])
    check("OK", base + "y=x==z;", [[sa == sb]])
    if sb != 0:
        check("OK", base + "y=x/z;", [[sa / sb]])
    k = rng.choice([-2.5, -1, 0.5, 2, 3])
    check("OK", base + f"y=seconds(x*{k});", [[sa * k]])
    check("OK", base + f"y=seconds({k}*x);", [[sa * k]])
    if k != 0:
        check("OK", base + f"y=seconds(x/{k});", [[sa / k]])
    check("OK", base + "y=seconds(-x);", [[-sa]])
    check("OK", base + "y=seconds(abs(x));", [[abs(sa)]])
for _ in range(80):
    h, mi, s = (rng.uniform(-30, 30), rng.uniform(-90, 90),
                rng.uniform(-90, 90))
    check("OK", f"d=duration({h!r},{mi!r},{s!r});y=seconds(d);",
          [[h * 3600 + mi * 60 + s]])
    hh, mm, ss = rng.randint(0, 99), rng.randint(0, 59), rng.randint(0, 59)
    check("OK", f"d=duration('{hh:02d}:{mm:02d}:{ss:02d}');y=seconds(d);",
          [[hh * 3600 + mm * 60 + ss]])
    check("OK", f"d=duration('-{hh:02d}:{mm:02d}:{ss:02d}');y=seconds(d);",
          [[-(hh * 3600 + mm * 60 + ss)]])

# ------------------------------------------------------------------
# 5. Datetime +/- duration/calendarDuration, between round trip
# ------------------------------------------------------------------
for _ in range(200):
    w = rand_dt()
    secs = rng.randint(-10**6, 10**6)
    w2 = w + _dt.timedelta(seconds=secs)
    check("D11", f"t={dtlit(w)}+seconds({secs});"
                "y=[year(t) month(t) day(t) hour(t) minute(t) second(t)];",
          [[w2.year, w2.month, w2.day, w2.hour, w2.minute, w2.second]])
    check("OK", f"y=seconds({dtlit(w2)}-{dtlit(w)});", [[secs]])
    # calendar months clamp the day to the target month
    months = rng.randint(-36, 36)
    total = w.year * 12 + (w.month - 1) + months
    yy, mm = divmod(total, 12)
    mm += 1
    dd = min(w.day, _cal.monthrange(yy, mm)[1])
    check("OK", f"t={dtlit(w)}+calmonths({months});"
                "y=[year(t) month(t) day(t)];", [[yy, mm, dd]])
    total_m = w.year * 12 + (w.month - 1) - months
    yy_m, mm_m = divmod(total_m, 12)
    mm_m += 1
    check("OK", f"t={dtlit(w)}-calmonths({months});"
                "y=[year(t) month(t) day(t)];",
          [[yy_m, mm_m, min(w.day, _cal.monthrange(yy_m, mm_m)[1])]])
for _ in range(80):
    a, b = rand_dt(), rand_dt()
    if a > b:
        a, b = b, a
    # between round trip: t1 + between(t1,t2) == t2 (documented)
    check("D11", f"t1={dtlit(a)};t2={dtlit(b)};y=(t1+between(t1,t2))==t2;",
          [[True]])
    check("D11", f"t1={dtlit(a)};t2={dtlit(b)};y=(t2+between(t2,t1))==t1;",
          [[True]])
    check("OK", f"y=caldays(between({dtlit(a)},{dtlit(b)},'days'));",
          [[(b.date() - a.date()).days if
            (b.hour, b.minute, b.second) >= (a.hour, a.minute, a.second)
            else (b.date() - a.date()).days - 1]])
# calendarDuration component extraction truncates toward zero
for _ in range(60):
    months = rng.randint(-50, 50)
    days_ = rng.randint(-40, 40)
    src = f"c=calmonths({months})+caldays({days_});"
    check("OK", src + "y=[calyears(c) calquarters(c) calmonths(c) "
                      "calweeks(c) caldays(c)];",
          [[math.trunc(months / 12), math.trunc(months / 3), months,
            math.trunc(days_ / 7), days_]])
    check("OK", src + "[a,b,d]=split(c,{'years','months','days'});"
                      "y=[a b d];",
          [[math.trunc(months / 12),
            months - 12 * math.trunc(months / 12), days_]])

# ------------------------------------------------------------------
# 6. Indexing, sorting, set ops, shape ops, NaT/NaN edges (green)
# ------------------------------------------------------------------
for _ in range(80):
    vals = [rng.randint(1, 28) for _ in range(6)]
    lit = "datetime(2024,1," + vec(vals) + ")"
    check("OK", f"t={lit};y=day(sort(t));", [sorted(vals)])
    check("OK", f"t={lit};y=day(sort(t,'descend'));", [sorted(vals)[::-1]])
    check("OK", f"t={lit};y=[day(min(t)) day(max(t))];",
          [[min(vals), max(vals)]])
    check("OK", f"d=days({vec(vals)});y=days(sort(d));", [sorted(vals)])
    check("OK", f"d=days({vec(vals)});y=[days(sum(d)) days(mean(d)) "
                      "days(median(d))];",
          [[sum(vals), sum(vals) / 6, float(np.median(vals))]])
    check("OK", f"t={lit};y=day(t([3 1]));", [[vals[2], vals[0]]])
    check("OK", f"t={lit};y=day(unique(t));", [sorted(set(vals))])
check("OK", "y=day(sort([datetime(2024,1,3) NaT datetime(2024,1,1)]));",
      [[1, 3, float("nan")]])
check("OK", "y=days(sort(days([3 NaN 1])));", [[1, 3, float("nan")]])
check("OK", "y=[day(min([datetime(2024,1,3) NaT])) "
            "day(max([datetime(2024,1,3) NaT]))];", [[3, 3]])
check("OK", "y=[NaT==NaT NaT~=NaT isnat(NaT)];", [[False, True, True]])
check("OK", "y=days(diff([datetime(2024,1,1) NaT datetime(2024,1,3)]));",
      [[float("nan"), float("nan")]])
check("OK", "t=[datetime(2024,1,1) datetime(2024,1,2)];"
            "t(4)=datetime(2024,1,4);y=[numel(t) isnat(t(3)) day(t(4))];",
      [[4, True, 4]])
check("OK", "d=days([1 2]);d(4)=days(4);y=days(d);", [[1, 2, 0, 4]])
check("OK", "y=isequal(days(1),hours(24));", [[True]])
check("OK", "y=isequaln([datetime(2024,1,1) NaT],"
            "[datetime(2024,1,1) NaT]);", [[True]])
check("OK", "y=days(intersect(days([1 2]),days([2 3])));", [[2]])
check("OK", "y=days(union(days([1 2]),days([2 3])));", [[1, 2, 3]])
check("OK", "y=issorted(days([1 2]));", [[True]])
check("OK", "y=size(permute(days([1 2]),[2 1]));", [[2, 1]])
check("OK", "y=days(cat(1,days(1),days(2)));", [[1], [2]])
check("OK", "y=day(linspace(datetime(2024,1,1),datetime(2024,1,3),3));",
      [[1, 2, 3]])
check("OK", "t=datetime(2024,1,31):calmonths(1):datetime(2024,4,30);"
            "y=day(t);", [[31, 29, 31, 30]])
check("OK", "d=days(5):days(-2):days(0);y=days(d);", [[5, 3, 1]])
check("OK", "y=isbetween(datetime(2024,1,15),datetime(2024,1,1),"
            "datetime(2024,1,31));", [[True]])
check("OK", "y=[isdatetime(days(1)) isduration(calmonths(1)) "
            "iscalendarduration(days(1)) isdatetime(NaT)];",
      [[False, False, False, True]])
check("OK", "y=class(datetime(2024,1,1));", "datetime")
check("OK", "y=class(days(1));", "duration")
check("OK", "y=class(calmonths(1));", "calendarDuration")
check_err("OK", "y=calmonths(1)<calmonths(2);")  # no relational ops
check_err("OK", "c=calmonths(1.5);")             # integer units only
check_err("OK", "t=datetime(2024,1,1,'TimeZone','Bogus/Zone');")

# ------------------------------------------------------------------
# 7. Time zones: offset/DST extraction vs zoneinfo (green part)
# ------------------------------------------------------------------
ZONES = ["America/New_York", "Europe/Berlin", "Asia/Tehran",
         "Australia/Sydney", "America/Santiago", "Asia/Kathmandu",
         "Pacific/Chatham", "UTC"]
for _ in range(160):
    zone = rng.choice(ZONES)
    w = rand_dt(2015, 2030).replace(hour=12, minute=0, second=0)
    aware = w.replace(tzinfo=ZoneInfo(zone))
    off = aware.utcoffset().total_seconds() / 3600
    dst = aware.dst() not in (None, _dt.timedelta(0))
    src = (f"t=datetime({w.year},{w.month},{w.day},12,0,0,"
           f"'TimeZone','{zone}');")
    check("OK", src + "y=hours(tzoffset(t));", [[off]])
    check("OK", src + "y=isdst(t);", [[dst]])
    check("OK", src + "y=posixtime(t);",
          [[aware.timestamp()]])
for off_txt, off_h in [("+03:30", 3.5), ("-05:00", -5.0), ("+00:00", 0.0)]:
    check("OK", f"t=datetime(2024,1,15,12,0,0,'TimeZone','{off_txt}');"
                "y=hours(tzoffset(t));", [[off_h]])

# ------------------------------------------------------------------
# 8. Display format, green tokens
# ------------------------------------------------------------------
for _ in range(60):
    w = rand_dt()
    check("OK", f"t=datetime({w.year},{w.month},{w.day},{w.hour},"
                f"{w.minute},{w.second},'Format','yyyy-MM-dd HH:mm:ss');"
                "y=string(t);",
          [[w.strftime("%Y-%m-%d %H:%M:%S")]])
    check("OK", f"t={dtlit(w)};y=string(t);",
          [[w.strftime("%d-%b-%Y") + ("" if (w.hour, w.minute, w.second)
                                      == (0, 0, 0)
                                      else w.strftime(" %H:%M:%S"))]])
check("OK", "y=char(datetime(2024,1,15));", "15-Jan-2024")
check("OK", "y=string(calyears(1)+calmonths(2)+caldays(3)+hours(4));",
      [["1y 2mo 3d 4h"]])
check("OK", "y=string(hours(1.5));", [["1.5 hr"]])
check("OK", "y=string(days(1));", [["1 day"]])

# ==================================================================
# Defect probes D01-D10 (documented contract; see note)
# ==================================================================
# D01 zoned arithmetic/comparison ignores the zone: DST elapsed
# time, fixed vs calendar day, cross-zone equality/difference,
# zoned-vs-unzoned must error.
for zone, spring, fall in [("America/New_York", (2024, 3, 9), (2024, 11, 2)),
                           ("Europe/Berlin", (2024, 3, 30), (2024, 10, 26))]:
    for (y, m, d), cal_h, fix_h in [(spring, 23, 24), (fall, 25, 24)]:
        base = (f"t=datetime({y},{m},{d},12,0,0,'TimeZone','{zone}');")
        check("D01", base + "u=t+caldays(1);y=[hour(u) hours(u-t)];",
              [[12, cal_h]])
        # fixed 24h day lands one wall hour off across the shift
        check("D01", base + "u=t+days(1);y=[hour(u) hours(u-t)];",
              [[12 + (24 - cal_h), fix_h]])
        check("D01", base + "v=datetime("
              f"{y},{m},{d + 2},12,0,0,'TimeZone','{zone}');"
              "y=hours(v-t);", [[cal_h + 24]])
check("D01", "a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
             "b=datetime(2024,1,15,7,0,0,'TimeZone','America/New_York');"
             "y=a==b;", [[True]])
check("D01", "a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
             "b=datetime(2024,1,15,7,0,0,'TimeZone','America/New_York');"
             "y=hours(a-b);", [[0]])
check_err("D01", "a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                 "b=datetime(2024,1,15,12,0,0);y=a==b;")
check_err("D01", "a=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
                 "b=datetime(2024,1,15,12,0,0);y=hours(a-b);")
check("D01", "t=datetime(2024,3,10,1,30,0,'TimeZone','America/New_York');"
             "u=t+hours(1);y=[hour(u) minute(u)];", [[3, 30]])

# D02 property assignment / TimeZone property access rejected
check("D02", "t=datetime(2024,1,15);y=t.TimeZone;", "")
check("D02", "t=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
             "y=t.TimeZone;", "UTC")
check("D02", "t=datetime(2024,1,15,12,0,0,'TimeZone','UTC');"
             "t.TimeZone='America/New_York';y=[hour(t)];", [[7]])
check("D02", "t=datetime(2024,1,15);t.TimeZone='UTC';y=t.TimeZone;",
      "UTC")
check("D02", "t=datetime(2024,1,15);t.Year=2025;y=[year(t)];", [[2025]])
check("D02", "t=datetime(2024,1,15);t.Month=13;y=[year(t) month(t)];",
      [[2025, 1]])
check("D02", "t=datetime(2024,1,31);t.Month=2;y=[month(t) day(t)];",
      [[2, 29]])  # Feb 2024 has 29 days; day adjusts (documented)
check("D02", "t=datetime(2024,2,29);t.Year=2023;y=[month(t) day(t)];",
      [[3, 1]])   # leap day to nonleap year -> Mar 1 (documented)
check("D02", "t=datetime(2024,1,15,10,30,0);t.Hour=25;y=[day(t) hour(t)];",
      [[16, 1]])
check("D02", "t=datetime(2024,1,15);t.Day=[-1];y=[month(t) day(t)];",
      [[12, 30]])  # Day -1 adjusts into previous month (documented
                   # example t.Day=[-1 1 32]); Dec has 31 days -> 30
check("D02", "t=datetime(2024,1,15);t.Second=NaN;y=isnat(t);", [[True]])

# D03 datetime Format tokens mangled
w = _dt.datetime(2024, 1, 15, 13, 5, 9)  # Monday
for fmt, want in [
        ("MMMM d, yyyy", "January 15, 2024"),
        ("eeee, MMMM d, yyyy h:mm a", "Monday, January 15, 2024 1:05 PM"),
        ("eee dd-MMM-yy", "Mon 15-Jan-24"),
        ("yy-M-d", "24-1-15"),
        ("h:mm a", "1:05 PM"),
        ("hh:mm:ss a", "01:05:09 PM"),
        ("DDD", "015"),
        ("yyyy-MM-dd'T'HH:mm:ss", "2024-01-15T13:05:09"),
        ("default", "15-Jan-2024 13:05:09"),
        ("defaultdate", "15-Jan-2024"),
        ("HH:mm:ss.SSS", "13:05:09.000"),
]:
    check("D03", f"t=datetime(2024,1,15,13,5,9,'Format','{fmt}');"
                 "y=string(t);", [[want]])
check("D03", "t=datetime(2024,1,15,0,5,9,'Format','h:mm a');y=string(t);",
      [["12:05 AM"]])
check("D03", "t=datetime(2024,1,15,12,5,9,'Format','h:mm a');y=string(t);",
      [["12:05 PM"]])
check("D03", "t=datetime(2024,2,29,'Format','DDD');y=string(t);",
      [["060"]])
check("D03", "t=datetime(2024,1,15,10,30,15.25,'Format','HH:mm:ss.SSS');"
             "y=string(t);", [["10:30:15.250"]])
check("D03", "t=datetime(2024,1,15,12,0,0,'TimeZone','America/New_York',"
             "'Format','yyyy-MM-dd HH:mm:ss Z');y=string(t);",
      [["2024-01-15 12:00:00 -0500"]])
check("D03", "t=datetime(2024,1,15,12,0,0,'TimeZone','America/New_York',"
             "'Format','yyyy-MM-dd HH:mmXXX');y=string(t);",
      [["2024-01-15 12:00-05:00"]])

# D04 duration timer Format, constructor Format pairs,
# calendarDuration Format property, negative cal display sign
check("D04", "d=hours(1.5);d.Format='hh:mm:ss';y=string(d);",
      [["01:30:00"]])
check("D04", "d=hours(25.5);d.Format='dd:hh:mm:ss';y=string(d);",
      [["01:01:30:00"]])
check("D04", "d=minutes(90);d.Format='mm:ss';y=string(d);",
      [["90:00"]])
check("D04", "d=seconds(90.25);d.Format='hh:mm:ss.SSS';y=string(d);",
      [["00:01:30.250"]])
check("D04", "d=duration(12,30,0,'Format','hh:mm:ss');y=string(d);",
      [["12:30:00"]])
check("D04", "d=duration('12:30:00','Format','hh:mm:ss');y=string(d);",
      [["12:30:00"]])
check("D04", "c=calmonths(14)+caldays(3);y=c.Format;", "ymdt")
check("D04", "c=calmonths(14)+caldays(3)+hours(2);c.Format='ymdt';"
             "y=string(c);", [["1y 2mo 3d 2h"]])
check("D04", "c=calendarDuration(1,2,3,'Format','ymdt');y=string(c);",
      [["1y 2mo 3d"]])
check("D04", "y=string(calmonths(-14));", [["-1y -2mo"]])
check("D04", "y=string(calendarDuration(0,-14,-3));",
      [["-1y -2mo -3d"]])

# D05 unparseable / common text: NaT, not an error (documented);
# ISO T separator and 'Jan 15, 2024' are common formats
check("D05", "t=datetime('notadate');y=isnat(t);", [[True]])
check("D05", "t=datetime({'2024-01-01','bad'});y=isnat(t);",
      [[False, True]])
check("D05", "t=datetime('2024-13-01');y=isnat(t);", [[True]])
check("D05", "t=datetime('2024-02-30');y=isnat(t);", [[True]])
check("D05", "t=datetime('Jan 15, 2024');y=[year(t) month(t) day(t)];",
      [[2024, 1, 15]])
check("D05", "t=datetime('2024-01-15T10:30:00');y=[day(t) hour(t)];",
      [[15, 10]])
check("D05", "t=datetime('15-Jan-2024 10:30:00');y=[day(t) hour(t)];",
      [[15, 10]])

# D06 element-wise duration division and mixed comparisons
check("D06", "y=hours([2 4])./hours([1 2]);", [[2, 2]])
check("D06", "y=hours(1)./hours([1 2]);", [[1, 0.5]])
check("D06", "y=hours(2).\\hours(1);", [[0.5]])
check("D06", "y=[days(2)>1 hours(12)<1 days(1)==1];",
      [[True, True, True]])
check("D06", "y=datetime(2024,1,15)=='15-Jan-2024';", [[True]])
check("D06", "y=datetime(2024,1,15)>'14-Jan-2024';", [[True]])
check("D06", "y='15-Jan-2024'==datetime(2024,1,15);", [[True]])

# D07 calendarDuration growth assignment crashes (raw Python)
check("D07", "c=calmonths([1 2]);c(4)=calmonths(4);y=calmonths(c);",
      [[1, 2, 0, 4]])
check("D07", "c=calmonths(1);c(2,2)=calmonths(4);y=size(c);", [[2, 2]])
check("D07", "c=calmonths(1);c(2,2)=calmonths(4);y=calmonths(c);",
      [[1, 0], [0, 4]])

# D08 proleptic year range and Inf datetime (raw Python crash)
check("D08", "t=datetime(0,1,1);y=[year(t) month(t) day(t)];",
      [[0, 1, 1]])
check("D08", "t=datetime(-1,6,15);y=[year(t) month(t) day(t)];",
      [[-1, 6, 15]])
check("D08", "t=datetime(10000,1,1);y=[year(t)];", [[10000]])
check("D08", "t=datetime(2024,1,1)+days(Inf);y=isinf(t);", [[True]])
check("D08", "y=string(datetime(2024,1,1)+days(Inf));", [["Inf"]])
check("D08", "t=datetime(2024,1,1)-days(Inf);y=isinf(t);", [[True]])

# D09 duration mtimes is not matrix multiplication (silent wrong)
check("D09", "y=hours(hours([1 2;3 4])*[1;1]);", [[3], [7]])
check("D09", "y=hours([1 1]*hours([1 2;3 4]));", [[4, 6]])
check("D09", "y=hours(hours([1 2])*[3;4]);", [[11]])

# D11 second() carries ~1e-5 s datenum-float noise and the
# documented between round trip t1+between(t1,t2)==t2 fails on
# ~15% of random pairs (the D11-classed random checks above).
check("D11", "y=second(datetime(2006,7,23,7,30,51));", [[51]])

# D10 string(A, dateFmt) rejected (documented)
check("D10", "y=string(datetime(2024,1,15),'dd/MM/yyyy');",
      [["15/01/2024"]])
check("D10", "y=string(hours(1.5),'hh:mm:ss');", [["01:30:00"]])
check("D10", "y=string(calmonths(14),'ymdt');", [["1y 2mo"]])

if __name__ == "__main__":
    counts = Counter(c for c, *_ in MISMATCHES)
    print(f"seed={SEED} cases={CASES} elements={ELEMENTS} "
          f"mismatches={len(MISMATCHES)}")
    for cls in sorted(counts):
        print(f"  {cls}: {counts[cls]}")
    seen = set()
    for cls, src, got, want in MISMATCHES:
        if cls in seen:
            continue
        seen.add(cls)
        print(f"[{cls}] {src}\n  got  {got}\n  want {want}")
