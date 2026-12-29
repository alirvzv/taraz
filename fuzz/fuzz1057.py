#!/usr/bin/env python3
import os as _os, sys as _sys  # repo-layout bootstrap: core lives one level up
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
"""Step 1057 differential fuzzer: date / duration family, second pass (Lane 2).

Family choice: set operations were fuzzed at step 1011 and strings
at 1016 (both recent); date/duration was last fuzzed at step 354,
and most of its D1-D8 defects have since closed (verified by probe
before this run: vector datenum/datevec, ConvertFrom, datestr
codes 23/30/31 and AM/PM, month 'name', fractional second, serial
weekday, duration 'Format', dateshift 'dayofweek', juliandate
'modifiedjuliandate' all now behave).  This pass therefore targets
angles step 354 did not cover: colon sequences, duration
elementary/statistical functions, char/string conversion of
date/time values, empty shapes, and randomized re-verification of
the closed ground.

Oracle: documented MATLAB semantics (MathWorks reference pages,
checked directly for eomdate, weekday, datetime component
adjustment, min/max missing handling, cumsum input types,
floor/round duration units, split being calendarDuration-only)
computed independently in Python with the proleptic Gregorian
calendar (datetime.date ordinal + 366 = MATLAB serial date):
  - datenum(Y,M,D,H,MI,S) and datetime(Y,M,D,...) normalize
    out-of-range components into adjacent units (month 13 is
    January of the next year, day 32 rolls into the next month,
    hour 25 rolls into the next day, negatives roll back);
    datenum alone clamps month < 1 to 1 instead of rolling back
    (documented datenum quirk, probe-verified datenum(2023,0,15)
    = datenum(2023,1,15)).
  - weekday: Sunday=1 .. Saturday=7; the name is the SECOND
    output of weekday(D,'long'/'short').
  - duration units are fixed: 1 year = 365.2425 days, 1 day =
    24 h; abs/floor/ceil/round (default unit seconds, optional
    unit), median, mode, std, var, cumsum, cummax, cummin,
    isnan, isinf operate on duration arrays; median/mode/std
    also operate on datetime arrays (std returns duration).
  - colon: datetime:duration:datetime, datetime:calmonths:...,
    duration:duration:duration and t1:t2 (1 calendar day step)
    generate sequences including the endpoint when it lands.
  - datetime +/- calendarDuration clamps the day to the target
    month length (Jan 31 + calmonths(1) = Feb 28/29).
  - between(t1,t2) is greedy years/months/days/time with
    t2 = t1 + between(t1,t2); reversed order negates every
    component (split-verified).
  - dateshift 'start'/'end' of day/month/quarter/year/week
    (week starts Sunday; 'end' of month/quarter/year/week is
    midnight of the last day, 'end' of day is 23:59:59);
    'dayofweek' next = first such weekday on/after, previous =
    last on/before, nearest = closest, time of day preserved.
  - datestr codes 0-31 per the documented format table
    (17 = 'QQ-YY' e.g. Q2-23, 27 = 'QQ-YYYY'); a vector input
    returns a char matrix, one row per date.
  - char/string convert datetime, duration and calendarDuration
    to text; empty date/time arrays keep their shape.
  - week(t) default: week 1 contains Jan 1, later weeks start
    Sunday; 'iso-weekofyear' is the ISO week.  posixtime of an
    unzoned datetime is seconds since 1970-01-01 UTC;
    juliandate = serial + 1721058.5; exceltime has the 1900
    leap-year bug (serial 60 is the fictitious 29-Feb-1900, so
    1-Jan-1900 = 1, 28-Feb-1900 = 59, 1-Mar-1900 = 61).
  - NaT: isnat/ismissing true, comparisons false, sort puts NaT
    last ascending, unique keeps each NaT distinct, min/max omit
    NaT by default and return NaT with 'includemissing'.
Deliberately not asserted: time zones beyond UTC, locale names,
Statistics-toolbox-only duration functions (range/quantile/iqr/
mad/prctile), display formats, clock/now/today values, split on
duration (documented calendarDuration-only), sum/mean
'omitmissing' spelling (documentation vintage unclear).
Seed fixed.  Exit code 1 if any mismatch.
"""
import calendar
import math
import sys
from datetime import date, datetime, timedelta

import numpy as np

import mr

rng = np.random.default_rng(10571057)
cases = 0
mismatch = {}
examples = {}


def record(key, src, detail):
    mismatch[key] = mismatch.get(key, 0) + 1
    examples.setdefault(key, []).append((src, detail))


def check(key, src, expected, tol=1e-9):
    """Run src (assigns y), compare against expected numeric array."""
    global cases
    cases += 1
    exp = np.asarray(expected, dtype=float)
    if exp.ndim == 0:
        exp = exp.reshape(1, 1)
    try:
        got = np.asarray(mr.run_source(src).env["y"], dtype=float)
    except Exception as e:  # noqa: BLE001 - catalogue, not crash
        record(key + ":unexpected-error", src, f"{type(e).__name__}: {e}")
        return
    if got.shape != exp.shape:
        record(key + ":shape", src, f"got {got.shape} want {exp.shape}")
        return
    ok = (np.isnan(got) == np.isnan(exp)) & \
         (np.isinf(got) == np.isinf(exp))
    fin = np.isfinite(exp)
    ok &= ~fin | (np.abs(got - exp) <= tol * np.maximum(1.0, np.abs(exp)))
    if not bool(np.all(ok)):
        record(key + ":value", src,
               f"got {got.tolist()} want {exp.tolist()}")


def check_str(key, src, expected):
    global cases
    cases += 1
    try:
        got = mr.run_source(src).env["y"]
    except Exception as e:  # noqa: BLE001
        record(key + ":unexpected-error", src, f"{type(e).__name__}: {e}")
        return
    got = str(got).strip('"').strip("'")
    if got != expected:
        record(key + ":value", src, f"got {got!r} want {expected!r}")


def check_error(key, src):
    global cases
    cases += 1
    try:
        got = mr.run_source(src).env["y"]
    except Exception:  # noqa: BLE001 - any error is the documented result
        return
    record(key + ":no-error", src, f"returned {got!r}"[:120])


# --- independent oracle -------------------------------------------------
def serial(dt):
    """MATLAB serial date number of a Python datetime."""
    return dt.date().toordinal() + 366 + \
        (dt.hour * 3600 + dt.minute * 60 + dt.second
         + dt.microsecond / 1e6) / 86400.0


def normalize(y, mo, d, h=0, mi=0, s=0.0):
    """Documented component adjustment into adjacent units."""
    y2 = y + (mo - 1) // 12
    m2 = (mo - 1) % 12 + 1
    base = datetime(y2, m2, 1) + timedelta(days=d - 1, hours=h,
                                           minutes=mi, seconds=s)
    return base


def rand_date(ylo=1990, yhi=2035):
    y = int(rng.integers(ylo, yhi + 1))
    mo = int(rng.integers(1, 13))
    d = int(rng.integers(1, calendar.monthrange(y, mo)[1] + 1))
    return y, mo, d


def rand_dt():
    y, mo, d = rand_date()
    return datetime(y, mo, d, int(rng.integers(0, 24)),
                    int(rng.integers(0, 60)), int(rng.integers(0, 60)))


def dt_lit(dt):
    return (f"datetime({dt.year},{dt.month},{dt.day},"
            f"{dt.hour},{dt.minute},{dt.second})")


def matlab_weekday(dt):
    return dt.isoweekday() % 7 + 1  # Sunday=1


# --- datenum / datevec, incl. overflow normalization ---------------------
for _ in range(220):
    y = int(rng.integers(1990, 2036))
    mo = int(rng.integers(-11, 25))
    d = int(rng.integers(-30, 63))
    h = int(rng.integers(-25, 50))
    mi = int(rng.integers(-61, 121))
    s = int(rng.integers(-61, 121))
    # documented datenum quirk: month < 1 is clamped to 1 (no
    # rollback into the previous year); month > 12 overflows.
    exp = serial(normalize(y, max(mo, 1), d, h, mi, s))
    check("datenum-overflow", f"y=datenum({y},{mo},{d},{h},{mi},{s})", exp)
for _ in range(120):
    dt = rand_dt()
    check("datevec", f"y=datevec({serial(dt):.10f})",
          [[dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second]],
          tol=1e-6)
    check("datenum-matrix",
          f"y=datenum([{dt.year} {dt.month} {dt.day} "
          f"{dt.hour} {dt.minute} {dt.second}])", serial(dt))

# --- datetime construction + extraction ---------------------------------
for _ in range(200):
    dt = rand_dt()
    exp = [dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second,
           matlab_weekday(dt), (dt.month - 1) // 3 + 1,
           dt.timetuple().tm_yday]
    check("datetime-extract",
          f"t={dt_lit(dt)}; y=[year(t) month(t) day(t) hour(t) "
          f"minute(t) second(t) weekday(t) quarter(t) "
          f"day(t,'dayofyear')]", [exp], tol=1e-4)
for _ in range(140):  # out-of-range components must normalize (D1?)
    y = int(rng.integers(1990, 2036))
    mo = int(rng.integers(-5, 19))
    d = int(rng.integers(-10, 45))
    h = int(rng.integers(-5, 30))
    exp = serial(normalize(y, mo, d, h))
    check("datetime-overflow",
          f"y=datenum(datetime({y},{mo},{d},{h},0,0))", exp)
for _ in range(40):
    dt = rand_dt()
    check("datetime-convertfrom",
          f"y=datenum(datetime({serial(dt):.10f},"
          f"'ConvertFrom','datenum'))", serial(dt))

# --- duration units + arithmetic -----------------------------------------
UNIT_SEC = {"years": 365.2425 * 86400, "days": 86400, "hours": 3600,
            "minutes": 60, "seconds": 1, "milliseconds": 0.001}
units = list(UNIT_SEC)
for _ in range(240):
    u1, u2 = rng.choice(units, 2)
    v = float(rng.uniform(-100, 100))
    check("duration-convert", f"y={u2}({u1}({v:.10f}))",
          v * UNIT_SEC[u1] / UNIT_SEC[u2], tol=1e-9)
for _ in range(200):
    a = round(float(rng.uniform(-50, 50)), 6)
    b = round(float(rng.uniform(-50, 50)), 6)
    k = round(float(rng.uniform(-5, 5)), 6)
    check("duration-arith",
          f"y=[days(days({a:.6f})+hours({b:.6f})) "
          f"days(days({a:.6f})-days({b:.6f})) "
          f"days({k:.6f}*days({a:.6f})) "
          f"days(days({a:.6f})/2) "
          f"(days({a:.6f})>days({b:.6f}))]",
          [[a + b / 24, a - b, k * a, a / 2, float(a > b)]])
for _ in range(80):
    h = int(rng.integers(-30, 31))
    mi = int(rng.integers(-90, 91))
    s = round(float(rng.uniform(-90, 90)), 6)
    check("duration-hms", f"y=seconds(duration({h},{mi},{s:.6f}))",
          h * 3600 + mi * 60 + s)
for _ in range(80):
    v = np.round(rng.uniform(-10, 10, 5), 3)
    lit = "[" + " ".join(f"{x:.3f}" for x in v) + "]"
    check("duration-reduce",
          f"d=days({lit}); y=[days(sum(d)) days(mean(d)) "
          f"days(min(d)) days(max(d))]",
          [[v.sum(), v.mean(), v.min(), v.max()]])
    check("duration-sort-diff",
          f"y=[days(sort(days({lit}))) days(diff(days({lit})))]",
          [np.concatenate([np.sort(v), np.diff(v)])])

# --- duration elementary / statistical functions (D2?) -------------------
for _ in range(60):
    v = np.round(rng.uniform(-10, 10, 4), 3)
    lit = "[" + " ".join(f"{x:.3f}" for x in v) + "]"
    check("duration-abs", f"y=days(abs(days({lit})))", [np.abs(v)])
for name, fn in [("floor", math.floor), ("ceil", math.ceil)]:
    for _ in range(50):
        v = np.round(rng.uniform(-10000, 10000, 4), 2)  # seconds
        lit = "[" + " ".join(f"{x:.2f}" for x in v) + "]"
        check(f"duration-{name}", f"y=seconds({name}(seconds({lit})))",
              [[fn(x) for x in v]])
        check(f"duration-{name}-unit",
              f"y=hours({name}(seconds({lit}),'hours'))",
              [[fn(x / 3600) for x in v]])
for _ in range(50):
    v = np.round(rng.uniform(-10000, 10000, 4), 2)
    lit = "[" + " ".join(f"{x:.2f}" for x in v) + "]"
    exp = [math.copysign(math.floor(abs(x) + 0.5), x) for x in v]
    check("duration-round", f"y=seconds(round(seconds({lit})))", [exp])
for _ in range(60):
    v = np.round(rng.uniform(-10, 10, 5), 3)
    lit = "[" + " ".join(f"{x:.3f}" for x in v) + "]"
    check("duration-median", f"y=days(median(days({lit})))",
          float(np.median(v)))
    check("duration-cumsum", f"y=days(cumsum(days({lit})))",
          [np.cumsum(v)])
    check("duration-cummax", f"y=days(cummax(days({lit})))",
          [np.maximum.accumulate(v)])
    check("duration-cummin", f"y=days(cummin(days({lit})))",
          [np.minimum.accumulate(v)])
    check("duration-std", f"y=days(std(days({lit})))",
          float(np.std(v, ddof=1)))
    check("duration-var", f"y=days(var(days({lit})))",
          float(np.var(v, ddof=1)))
for _ in range(30):
    v = [1.0, 2.0, 2.0, 3.0]
    rng.shuffle(v)
    lit = "[" + " ".join(f"{x:.0f}" for x in v) + "]"
    check("duration-mode", f"y=days(mode(days({lit})))", 2.0)
check("duration-isnan", "y=isnan([days(1) days(NaN) days(Inf)])",
      [[0, 1, 0]])
check("duration-isinf", "y=isinf([days(1) days(NaN) days(Inf)])",
      [[0, 0, 1]])
for _ in range(40):
    ds = sorted(rand_dt().replace(hour=0, minute=0, second=0)
                for _ in range(5))
    lit = "[" + " ".join(dt_lit(d) for d in ds) + "]"
    check("datetime-median", f"y=datenum(median({lit}))",
          serial(ds[2]))
    check("datetime-std", f"y=days(std({lit}))",
          float(np.std([serial(d) for d in ds], ddof=1)))
check("datetime-mode",
      "y=datenum(mode([datetime(2023,1,1) datetime(2023,1,1) "
      "datetime(2023,1,2)]))", serial(datetime(2023, 1, 1)))

# --- colon sequences (D3?) ------------------------------------------------
for _ in range(60):
    y, mo, d = rand_date()
    n = int(rng.integers(1, 12))
    step = int(rng.integers(1, 10))
    base = datetime(y, mo, d)
    exp = [serial(base + timedelta(days=step * i))
           for i in range(n // step + 1)]
    check("colon-datetime",
          f"y=datenum(datetime({y},{mo},{d}):days({step}):"
          f"datetime({y},{mo},{d})+days({n}))", [exp])
for _ in range(40):
    y, mo, d = rand_date()
    d = min(d, 28)
    k = int(rng.integers(1, 8))
    base = datetime(y, mo, d)
    exp = []
    for i in range(k + 1):
        mm = base.month - 1 + i
        exp.append(serial(datetime(base.year + mm // 12, mm % 12 + 1, d)))
    check("colon-calmonths",
          f"y=datenum(datetime({y},{mo},{d}):calmonths(1):"
          f"datetime({y},{mo},{d})+calmonths({k}))", [exp])
for _ in range(40):
    a = float(rng.integers(-5, 6))
    step = float(rng.integers(1, 5))
    n = int(rng.integers(0, 15))
    exp = [a + step * i for i in range(n // int(step) + 1)]
    check("colon-duration",
          f"y=days(days({a:.0f}):days({step:.0f}):days({a + n:.0f}))",
          [exp])
check("colon-datetime-default",
      "y=datenum(datetime(2023,1,1):datetime(2023,1,4))",
      [[serial(datetime(2023, 1, d)) for d in (1, 2, 3, 4)]])

# --- calendar arithmetic + between ----------------------------------------
def add_months(dt, k):
    mm = dt.month - 1 + k
    y2, m2 = dt.year + mm // 12, mm % 12 + 1
    d2 = min(dt.day, calendar.monthrange(y2, m2)[1])
    return dt.replace(year=y2, month=m2, day=d2)


for _ in range(160):
    dt = rand_dt()
    k = int(rng.integers(-36, 37))
    check("calmonths-add",
          f"y=datenum({dt_lit(dt)}+calmonths({k}))",
          serial(add_months(dt, k)))
    check("calyears-add",
          f"y=datenum({dt_lit(dt)}+calyears({k // 12}))",
          serial(add_months(dt, 12 * (k // 12))))
for _ in range(80):
    dt = rand_dt()
    k = int(rng.integers(-30, 31))
    check("caldays-add", f"y=datenum({dt_lit(dt)}+caldays({k}))",
          serial(dt + timedelta(days=k)))
    check("calweeks-add", f"y=datenum({dt_lit(dt)}+calweeks({k}))",
          serial(dt + timedelta(weeks=k)))


def between_oracle(t1, t2):
    if t2 < t1:
        return [-x for x in between_oracle(t2, t1)]
    years = 0
    while add_months(t1, 12 * (years + 1)) <= t2:
        years += 1
    cur = add_months(t1, 12 * years)
    months = 0
    while add_months(cur, months + 1) <= t2:
        months += 1
    cur = add_months(cur, months)
    days = (t2 - cur).days
    cur += timedelta(days=days)
    secs = (t2 - cur).total_seconds()
    return [years, months, days, secs / 3600.0]


for _ in range(120):
    t1 = rand_dt().replace(day=min(rand_dt().day, 28))
    t2 = t1 + timedelta(days=int(rng.integers(-1500, 1501)),
                        seconds=int(rng.integers(0, 86400)))
    exp = between_oracle(t1, t2)
    check("between-split",
          f"[a,b,c,d]=split(between({dt_lit(t1)},{dt_lit(t2)}),"
          f"{{'years','months','days','time'}}); y=[a b c hours(d)]",
          [exp], tol=1e-6)

# --- dateshift --------------------------------------------------------------
for _ in range(120):
    dt = rand_dt()
    unit = rng.choice(["day", "month", "quarter", "year", "week"])
    which = rng.choice(["start", "end"])
    if unit == "day":
        exp_dt = dt.replace(hour=0, minute=0, second=0) if which == "start" \
            else dt.replace(hour=23, minute=59, second=59)
    elif unit == "month":
        first = dt.replace(day=1, hour=0, minute=0, second=0)
        last = dt.replace(
            day=calendar.monthrange(dt.year, dt.month)[1],
            hour=0, minute=0, second=0)
        exp_dt = first if which == "start" else last
    elif unit == "quarter":
        qm = (dt.month - 1) // 3 * 3 + 1
        first = dt.replace(month=qm, day=1, hour=0, minute=0, second=0)
        em = qm + 2
        last = dt.replace(month=em,
                          day=calendar.monthrange(dt.year, em)[1],
                          hour=0, minute=0, second=0)
        exp_dt = first if which == "start" else last
    elif unit == "year":
        exp_dt = dt.replace(month=1, day=1, hour=0, minute=0, second=0) \
            if which == "start" else dt.replace(
                month=12, day=31, hour=0, minute=0, second=0)
    else:  # week, Sunday start
        sunday = dt.replace(hour=0, minute=0, second=0) - \
            timedelta(days=matlab_weekday(dt) - 1)
        exp_dt = sunday if which == "start" else sunday + timedelta(days=6)
    check("dateshift-boundary",
          f"y=datenum(dateshift({dt_lit(dt)},'{which}','{unit}'))",
          serial(exp_dt))
for _ in range(120):
    dt = rand_dt()
    dow = int(rng.integers(1, 8))
    rule = rng.choice(["next", "previous", "nearest"])
    cur = matlab_weekday(dt)
    fwd = (dow - cur) % 7
    back = (cur - dow) % 7
    delta = {"next": fwd, "previous": -back,
             "nearest": fwd if fwd <= back else -back}[rule]
    check("dateshift-dayofweek",
          f"y=datenum(dateshift({dt_lit(dt)},'dayofweek',{dow},'{rule}'))",
          serial(dt + timedelta(days=int(delta))))

# --- datestr codes + char/string conversion --------------------------------
MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
       "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MONF = ["January", "February", "March", "April", "May", "June", "July",
        "August", "September", "October", "November", "December"]
DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]


def datestr_oracle(dt, code):
    y, mo, d = dt.year, dt.month, dt.day
    h, mi, s = dt.hour, dt.minute, dt.second
    h12 = h % 12 or 12
    ampm = "AM" if h < 12 else "PM"
    q = (mo - 1) // 3 + 1
    table = {
        0: f"{d:02d}-{MON[mo-1]}-{y} {h:02d}:{mi:02d}:{s:02d}",
        1: f"{d:02d}-{MON[mo-1]}-{y}",
        2: f"{mo:02d}/{d:02d}/{y % 100:02d}",
        3: MON[mo - 1],
        4: MON[mo - 1][0],
        5: f"{mo:02d}",
        6: f"{mo:02d}/{d:02d}",
        7: f"{d:02d}",
        8: DOW[matlab_weekday(dt) - 1],
        9: DOW[matlab_weekday(dt) - 1][0],
        10: f"{y}",
        11: f"{y % 100:02d}",
        12: f"{MON[mo-1]}{y % 100:02d}",
        13: f"{h:02d}:{mi:02d}:{s:02d}",
        14: f"{h12}:{mi:02d}:{s:02d} {ampm}",
        15: f"{h:02d}:{mi:02d}",
        16: f"{h12}:{mi:02d} {ampm}",
        17: f"Q{q}-{y % 100:02d}",
        18: f"Q{q}",
        19: f"{d:02d}/{mo:02d}",
        20: f"{d:02d}/{mo:02d}/{y % 100:02d}",
        21: f"{MON[mo-1]}.{d:02d},{y} {h:02d}:{mi:02d}:{s:02d}",
        22: f"{MON[mo-1]}.{d:02d},{y}",
        23: f"{mo:02d}/{d:02d}/{y}",
        24: f"{d:02d}/{mo:02d}/{y}",
        25: f"{y % 100:02d}/{mo:02d}/{d:02d}",
        26: f"{y}/{mo:02d}/{d:02d}",
        27: f"Q{q}-{y}",
        28: f"{MON[mo-1]}{y}",
        29: f"{y}-{mo:02d}-{d:02d}",
        30: f"{y}{mo:02d}{d:02d}T{h:02d}{mi:02d}{s:02d}",
        31: f"{y}-{mo:02d}-{d:02d} {h:02d}:{mi:02d}:{s:02d}",
    }
    return table[code]


for _ in range(160):
    dt = rand_dt()
    code = int(rng.integers(0, 32))
    check_str("datestr-code",
              f"y=datestr(datenum({dt.year},{dt.month},{dt.day},"
              f"{dt.hour},{dt.minute},{dt.second}),{code})",
              datestr_oracle(dt, code))
for _ in range(20):  # vector datestr is a char matrix (D4?)
    d1, d2 = rand_dt(), rand_dt()
    check("datestr-vector-class",
          f"y=[strcmp(class(datestr([datenum({d1.year},{d1.month},"
          f"{d1.day});datenum({d2.year},{d2.month},{d2.day})],29)),"
          f"'char') size(datestr([datenum({d1.year},{d1.month},"
          f"{d1.day});datenum({d2.year},{d2.month},{d2.day})],29))]",
          [[1, 2, 10]])
check_str("char-datetime", "y=char(datetime(2023,1,31))", "31-Jan-2023")
check_str("char-duration", "y=char(hours(1.5))", "1.5 hr")
check_str("string-calduration", "y=string(calmonths(14))", "1y 2mo")
check_str("string-duration", "y=string(hours(1.5))", "1.5 hr")
check_str("cellstr-datetime",
          "c=cellstr(datetime(2023,1,31)); y=c{1}", "31-Jan-2023")

# --- empty shapes (D5?) ------------------------------------------------------
check("empty-duration-shape", "y=size(days(zeros(0,3)))", [[0, 3]])
check("empty-duration-shape", "y=size(days(zeros(3,0)))", [[3, 0]])
check("empty-datetime-shape", "y=size(datetime(2023,1,[]))", [[1, 0]])
check("empty-datetime-shape", "y=size(NaT(0,3))", [[0, 3]])

# --- week / eom / conversions / NaT ------------------------------------------
def week_oracle(dt):
    jan1 = date(dt.year, 1, 1)
    # week 1 contains Jan 1; later weeks start on Sunday, i.e. weeks
    # are counted from the Sunday on or before Jan 1
    start = jan1 - timedelta(days=(jan1.isoweekday() % 7))
    return 1 + (dt.date() - start).days // 7


for _ in range(120):
    dt = rand_dt()
    check("week-default", f"y=week({dt_lit(dt)})", week_oracle(dt))
    check("week-iso", f"y=week({dt_lit(dt)},'iso-weekofyear')",
          dt.isocalendar()[1])
    check("eomday", f"y=eomday({dt.year},{dt.month})",
          calendar.monthrange(dt.year, dt.month)[1])
    check("isweekend", f"y=isweekend({dt_lit(dt)})",
          float(matlab_weekday(dt) in (1, 7)))
for _ in range(80):
    dt = rand_dt()
    check("posixtime", f"y=posixtime({dt_lit(dt)})",
          (dt - datetime(1970, 1, 1)).total_seconds())
    check("juliandate", f"y=juliandate({dt_lit(dt)})",
          serial(dt) + 1721058.5)
    check("exceltime", f"y=exceltime({dt_lit(dt)})", serial(dt) - 693960)
    check("yyyymmdd", f"y=yyyymmdd({dt_lit(dt)})",
          dt.year * 10000 + dt.month * 100 + dt.day)
check("exceltime-1900", "y=exceltime(datetime(1900,1,1))", 1)
check("exceltime-1900", "y=exceltime(datetime(1900,2,28))", 59)
check("exceltime-1900", "y=exceltime(datetime(1900,3,1))", 61)
check("nat-isnat", "y=[isnat(NaT) ismissing(NaT) (NaT==NaT) "
      "(NaT<datetime(2023,1,1))]", [[1, 1, 0, 0]])
check("nat-sort",
      "y=isnat(sort([datetime(2023,1,2) NaT datetime(2023,1,1)]))",
      [[0, 0, 1]])
check("nat-unique",
      "y=length(unique([NaT NaT datetime(2023,1,1)]))", 3)
check("nat-minmax",
      "y=[datenum(min([datetime(2023,1,1) NaT])) "
      "datenum(max([datetime(2023,1,1) NaT]))]", [[738887, 738887]])
check("nat-minmax-include",
      "y=datenum(min([datetime(2023,1,1) NaT],'includemissing'))",
      float("nan"))

# --- documented errors ---------------------------------------------------------
check_error("error-duration-text", "y=duration('1.5')")
check_error("error-dateshift-unit",
            "y=dateshift(datetime(2023,1,1),'start','fortnight')")
check_error("error-datetime-option",
            "y=datetime(2023,1,1,'Bogus',1)")
check_error("error-calmonths-fraction", "y=calmonths(1.5)")

total_mismatch = sum(mismatch.values())
print(f"cases={cases} mismatches={total_mismatch}")
for key in sorted(mismatch):
    print(f"  {key}: {mismatch[key]}")
    for src, detail in examples[key][:3]:
        print(f"    {src}  -- {detail}")
sys.exit(1 if total_mismatch else 0)
