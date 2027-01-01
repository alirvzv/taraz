# -*- coding: utf-8 -*-
# Gholam: datemnth مستند Financial Toolbox تعریف‌نشده بود؛ این فایل
# هر پنج ورودی مستندش را می‌بندد (StartDate و NumberMonths و
# DayFlag و Basis و EndMonthRule) با برداری‌سازی و خروجی datetime
# وقتی ورودی datetime است و شمارهٔ سریالی در غیر این صورت.
# معناشناسی از صفحهٔ مرجع MathWorks است؛ هیچ کد MATLAB کپی نشده.
"""Step 1526 (Lane 2, vertical toolbox depth): documented MATLAB
Financial Toolbox ``datemnth`` (date of day in future/past month).

Probe witness before this module (mr.run_source, tree at step
1525, builtins 7528): ``datemnth(datenum(2020,1,31),1)`` errored
"undefined function: datemnth".  Scout rejections the same run:
``deprdb``/``deprsl``/``prtbill``/``cdprice`` are not MATLAB names
(Excel-style); the documented MATLAB names ``depfixdb``,
``depgendb``, ``depstln``, ``tbillprice`` already exist and
``depfixdb(11000,1500,8,5)`` already matches the documented
example [2425.08 1890.44 1473.67 1148.78 895.52].  ``holidays``
(US holiday calendar data) and ``busdays`` (depends on that
calendar) were rejected as too big for one step.

Documented semantics (MathWorks datemnth reference page; no
MATLAB code copied):
- ``TargetDate = datemnth(StartDate, NumberMonths)`` moves
  forward (positive) or backward (negative) by whole months.
- ``datemnth(___, DayFlag, Basis, EndMonthRule)``: DayFlag 0
  (default) keeps the start day-of-month, clamped to the target
  month's length; 1 = first day of target month; 2 = last day.
- EndMonthRule 1: starting on the last day of a month with 30
  or fewer days ends on the last actual day of the target
  month, overriding DayFlag (documented example:
  datemnth('02/28/2023',4,1,0,1) = 30-Jun-2023).  Starting on
  the 31st does not trigger the rule; DayFlag 0 clamping gives
  the documented vector example datemnth(31-Jan-2001,
  [1;3;5;7;9]) = 28-Feb, 30-Apr, 30-Jun, 31-Aug, 31-Oct-2001.
- Any input may hold multiple values if every other input holds
  the same number or a single value; output is N-by-1 or 1-by-N.
- StartDate as datetime returns datetime; as string/char (or
  serial) returns serial date numbers.
- Basis 0..13 (default 0).  Actual-family bases do not change
  calendar month arithmetic.  For the 30/360 family
  (1, 4, 5, 6, 11) the day-of-month is capped at 30 before
  clamping, per the 30-day-month convention those bases name.

Labelled assumptions (page does not state them; MATLAB is not
on this machine and Octave here has no financial package):
- EndMonthRule default is 1, the Financial Toolbox convention
  for coupon-date generation; DayFlag/Basis defaults (0/0) are
  documented on the page.
- The 30/360 day cap above, and fractional time-of-day being
  preserved, follow the conventions but are not pinned by a
  documented example; the guard test labels them as such.
- Exact MATLAB error texts are not reproduced; invalid input
  raises named Taraz errors instead of guessed behaviour.
"""
import calendar
import datetime
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    CharArray = H["CharArray"]
    StringArray = H["StringArray"]
    DateTimeArray = H["DateTimeArray"]
    cat = "اقتصاد مهندسی و مالی"

    def err(msg):
        raise EvalError(f"datemnth: {msg}")

    _FMTS = ("%d-%b-%Y", "%d-%B-%Y", "%Y-%m-%d", "%m/%d/%Y",
             "%d-%b-%y", "%d %b %Y", "%Y/%m/%d", "%d/%m/%Y")

    def parse_text(t):
        # Gholam: قالب‌های مستند تاریخ متنی؛ اول قالب‌های بی‌ابهام
        # و در پایان dd/mm تا 02/28/2023 ماه/روز خوانده شود
        for fmt in _FMTS:
            try:
                return datetime.datetime.strptime(
                    t.strip(), fmt).date()
            except ValueError:
                continue
        err(f"StartDate تاریخ خوانده نشد: {t!r}")

    def start_dates(v):
        """Return (list of (date, fraction), is_datetime, shape)."""
        if isinstance(v, DateTimeArray):
            a = np.asarray(v.data, dtype=float)
            out = []
            for x in a.ravel(order="F"):
                if not math.isfinite(x):
                    err("StartDate مقدار NaN یا نامتناهی دارد")
                whole = math.floor(x)
                out.append((_from_serial(whole), x - whole))
            return out, True, a.shape
        if isinstance(v, CharArray) and v.shape[0] > 1:
            # Gholam: ماتریس char هر سطرش یک تاریخ است
            rows = [str(r[0]) if isinstance(r, (list, tuple))
                    else str(r) for r in v.data]
            return [(parse_text(t), 0.0) for t in rows], \
                False, (len(rows), 1)
        if text_of(v) is not None:
            return [(parse_text(text_of(v)), 0.0)], False, (1, 1)
        if isinstance(v, (CellArray, StringArray)):
            texts = [text_of(x) for x in v.flat_column_major()]
            if any(t is None for t in texts):
                err("StartDate سلول/رشتهٔ تاریخ است")
            return [(parse_text(t), 0.0) for t in texts], \
                False, v.shape
        try:
            a = np.asarray(H["as_array"](v))
        except Exception:
            err("StartDate تاریخ سریالی یا متنی یا datetime است")
        if a.ndim != 2 or np.iscomplexobj(a) or a.size == 0:
            err("StartDate بردار تاریخ است")
        a = np.asarray(a, dtype=float)
        out = []
        for x in a.ravel(order="F"):
            if not math.isfinite(x):
                err("StartDate مقدار NaN یا نامتناهی دارد")
            whole = math.floor(x)
            out.append((_from_serial(whole), x - whole))
        return out, False, a.shape

    def _from_serial(whole):
        # Gholam: شمارهٔ سریالی MATLAB روز ۱ یعنی ۱ ژانویهٔ سال صفر؛
        # ordinal پایتون به‌علاوهٔ 366 همان شماره است، پس برعکسش این
        try:
            return datetime.date.fromordinal(int(whole) - 366)
        except (ValueError, OverflowError):
            err("StartDate بیرون از بازهٔ تاریخ معتبر است")

    def int_vector(v, what, lo, hi):
        if text_of(v) is not None or isinstance(
                v, (CellArray, CharArray, StringArray,
                    DateTimeArray)):
            err(f"{what} بردار عددی است")
        try:
            a = np.asarray(H["as_array"](v))
        except Exception:
            err(f"{what} بردار عددی است")
        if a.ndim != 2 or np.iscomplexobj(a) or a.size == 0:
            err(f"{what} بردار عددی ناتهی است")
        a = np.asarray(a, dtype=float)
        if not np.all(np.isfinite(a)) or \
                np.any(a != np.floor(a)):
            err(f"{what} عدد صحیح است")
        if np.any(a < lo) or np.any(a > hi):
            err(f"{what} در بازهٔ [{lo}, {hi}] است")
        return [int(x) for x in a.ravel(order="F")], a.shape

    def shift_one(start, months, day_flag, basis, eom_rule):
        # Gholam: ماه هدف با حساب ماه مطلق؛ روز با سه قانون مستند
        # (EndMonthRule بر DayFlag مقدم است، فقط وقتی ماه شروع
        # حداکثر ۳۰ روز دارد و شروع روز آخر آن است)
        total = (start.year * 12 + (start.month - 1)) + months
        year, month0 = divmod(total, 12)
        month = month0 + 1
        if not 1 <= year <= 9999:
            err("تاریخ هدف بیرون از بازهٔ معتبر است")
        last_target = calendar.monthrange(year, month)[1]
        last_start = calendar.monthrange(
            start.year, start.month)[1]
        if eom_rule == 1 and start.day == last_start \
                and last_start <= 30:
            day = last_target
        elif day_flag == 1:
            day = 1
        elif day_flag == 2:
            day = last_target
        else:
            day = start.day
            if basis in (1, 4, 5, 6, 11):
                # Gholam: خانوادهٔ 30/360 ماه را ۳۰ روزه می‌گیرد،
                # پس روز ۳۱ پیش از بستن به طول ماه واقعی ۳۰ می‌شود
                day = min(day, 30)
            day = min(day, last_target)
        return datetime.date(year, month, day)

    def datemnth(it, a):
        args = list(a)
        if not 2 <= len(args) <= 5:
            err("TargetDate = datemnth(StartDate,NumberMonths"
                "[,DayFlag,Basis,EndMonthRule])")
        starts, is_dt, start_shape = start_dates(args[0])
        months, months_shape = int_vector(
            args[1], "NumberMonths", -120000, 120000)
        flags, flags_shape = ([0], (1, 1)) if len(args) < 3 \
            else int_vector(args[2], "DayFlag", 0, 2)
        bases, bases_shape = ([0], (1, 1)) if len(args) < 4 \
            else int_vector(args[3], "Basis", 0, 13)
        rules, rules_shape = ([1], (1, 1)) if len(args) < 5 \
            else int_vector(args[4], "EndMonthRule", 0, 1)
        parts = [(starts, start_shape), (months, months_shape),
                 (flags, flags_shape), (bases, bases_shape),
                 (rules, rules_shape)]
        n = max(len(p[0]) for p in parts)
        for values, _shape in parts:
            if len(values) not in (1, n):
                err("همهٔ ورودی‌ها هم‌شمار یا اسکالرند")
        # Gholam: جهت خروجی از نخستین ورودی غیراسکالر می‌آید؛
        # مثال مستند NumberMonths ستونی خروجی ستونی می‌دهد
        shape = (n, 1)
        for values, shp in parts:
            if len(values) == n and n > 1:
                shape = (1, n) if shp[0] == 1 and shp[1] == n \
                    else (n, 1)
                break

        def pick(values, i):
            return values[0] if len(values) == 1 else values[i]

        serials = []
        for i in range(n):
            start, frac = pick(starts, i)
            target = shift_one(start, pick(months, i),
                               pick(flags, i), pick(bases, i),
                               pick(rules, i))
            serials.append(target.toordinal() + 366 + frac)
        if is_dt:
            grid = [[None] * shape[1] for _ in range(shape[0])]
            for i, x in enumerate(serials):
                r, c = (0, i) if shape[0] == 1 else (i, 0)
                grid[r][c] = x
            return DateTimeArray(grid, ncols=shape[1])
        return np.asarray(serials, dtype=float).reshape(
            shape, order="F")

    return {"datemnth": (
        datemnth,
        "TargetDate = datemnth(StartDate,NumberMonths) | "
        "TargetDate = datemnth(___,DayFlag,Basis,EndMonthRule)\n"
        "تاریخ روز متناظر در ماه آینده یا گذشته: NumberMonths "
        "مثبت جلو و منفی عقب می‌رود. DayFlag صفر (پیش‌فرض) روز "
        "شروع را نگه می‌دارد و به طول ماه هدف می‌بندد، یک روز "
        "اول و دو روز آخر ماه هدف است. EndMonthRule یک (پیش‌فرض) "
        "یعنی شروع از روز آخر ماه حداکثر ۳۰ روزه به روز آخر "
        "واقعی ماه هدف می‌رسد و بر DayFlag مقدم است؛ شروع از "
        "روز ۳۱ قانون را روشن نمی‌کند. Basis از ۰ تا ۱۳ است و "
        "خانوادهٔ 30/360 روز را حداکثر ۳۰ می‌گیرد. ورودی‌ها "
        "هم‌شمار یا اسکالرند و خروجی N-by-1 یا 1-by-N است؛ "
        "StartDate از نوع datetime خروجی datetime و در غیر این "
        "صورت شمارهٔ سریالی می‌دهد.\n"
        "مثال: datemnth(datenum(2001,1,31),[1;3;5;7;9])  % "
        "28-Feb, 30-Apr, 30-Jun, 31-Aug, 31-Oct-2001",
        (-1, 1), cat)}
