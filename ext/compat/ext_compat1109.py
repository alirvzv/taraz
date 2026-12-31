# -*- coding: utf-8 -*-
"""گام ۱۱۰۹ — خانوادهٔ تاریخ و مدت: بستن رده‌های واقعی
فازینگ ۱۱۰۵ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰). mr.py دست نخورد
(لاین سرعت مالک آن است)؛ اصلاح‌ها رهگیری و پچ در همین
فایل‌اند. شاهد پیش از اصلاح، همان اسکریپت fuzz/fuzz1105.py
با بذر 11051105 روی همین ماشین: ۷٬۳۸۰ مورد، ۱۸٬۰۴۶ عنصر،
۱۶۶ ناهمخوانی در ۱۱ رده (D01 تا D11).

داوری هر رده در برابر معنای مستند MATLAB (صفحات MathWorks
که لاین فازینگ خوانده بود و صفحهٔ «Extract or Assign Date
and Time Components» که در همین اجرا بازخوانی شد):

بسته‌شده (واقعی):
- D01 حساب منطقه‌دار: datetime منطقه‌دار ساعت دیواری ذخیره
  می‌کند و منطقه روی زیرکلاس می‌نشیند (گام ۳۵۷)، اما عملگرها
  منطقه را نادیده می‌گرفتند. اکنون جمع duration و عدد روز
  سپری‌شده (elapsed) است (days(1) روی گذر بهاری ساعت دیواری
  را یک ساعت جلو می‌برد)، جمع calendarDuration دیواری است
  (caldays(1) همان ساعت، ۲۳ ساعت سپری‌شده)، تفاضل و مقایسهٔ
  دو منطقه‌دار بر لحظهٔ UTC است و آمیختن منطقه‌دار و
  بی‌منطقه در تفاضل و مقایسه خطاست، چنان‌که سند می‌گوید.
- D02 ویژگی‌ها: t.TimeZone خواندنی و نوشتنی شد (بی‌منطقه
  ''؛ انتساب منطقه به بی‌منطقه ساعت دیواری را نگه می‌دارد و
  به منطقه‌دار لحظه را تبدیل می‌کند) و انتساب مؤلفه
  Year/Month/Day/Hour/Minute/Second با نرمال‌سازی مستند
  (سرریز به واحد مجاور، NaN مؤلفه یعنی NaT) پیاده شد.
- D03 نشانه‌های قالب datetime: قالب‌بند کامل نشانه‌ها —
  yyyy/yy و MMMM/MMM/MM/M و dd/d و eeee/eee و HH/H و hh/h
  و mm/m و ss/s و SSS و a و DDD و Z و XXX و لفظ نقل‌قولی و
  default/defaultdate/defaulttime و Q/QQ/QQQ — جای ترجمهٔ
  ناقص پیشین نشست؛ Z و XXX آفست منطقهٔ خود مقدار است.
- D04 قالب duration و تقویمی: قالب تایمر dd:hh:mm:ss و
  hh:mm:ss و mm:ss و hh:mm (با .SSS اختیاری) در نمایش و
  string و char و جفت Format سازنده و انتساب d.Format
  کار می‌کند؛ calendarDuration ویژگی Format دارد (پیش‌فرض
  'ymdt'، جفت Format سازنده نیز) و نمایش منفی هر مؤلفه
  علامت خودش را می‌گیرد (-1y -2mo -3d).
- D05 متن خوانده‌نشدنی: datetime از متن نامعتبر NaT می‌دهد
  نه خطا (سند NaT)، عنصربه‌عنصر در سلول و آرایهٔ رشته‌ای؛
  صورت‌های رایج ISO با T و 'Jan 15, 2024' و
  '15-Jan-2024 10:30:00' نیز خوانده می‌شوند و پسوند Z و
  آفست در متن ISO منطقه می‌سازد.
- D06 تقسیم عنصری و مقایسهٔ آمیخته: duration ./ و .\\
  duration نسبت عددی عنصری است؛ عدد در برابر duration روز
  ثابت ۲۴ساعته است؛ datetime با متن (char و string و سلول)
  مقایسه می‌شود.
- D07 رشد تقویمی: خانهٔ پرکنندهٔ رشد calendarDuration
  (0,0,0.0) شد، نه float خام که کرش پایتون می‌داد؛ رشد
  زیرکلاس‌های منطقه‌دار و قالب‌دار نیز دیگر خطای نوع
  نمی‌دهد و ویژگی‌هایشان می‌ماند.
- D08 دامنهٔ سال و Inf: سال صفر و منفی و ۱۰۰۰۰ و فراتر در
  تقویم پیش‌نگر ISO ساخته و استخراج می‌شود (حساب مدنی
  بدون datetime پایتون)؛ datetime بی‌نهایت (از جمع
  days(Inf) یا مؤلفهٔ Inf) isinf و isnan و isfinite و
  نمایش 'Inf' دارد، بی‌کرش خام. NaT(sz,'Format',fmt) و
  NaT(___,'TimeZone',tz) مستند نیز پیاده شد.
- D09 ضرب ماتریسی duration: duration در ماتریس عددی و
  وارونش ضرب ماتریسی واقعی است (mtimes مستند خانواده)،
  نه پخش عنصری خاموش؛ calendarDuration در ماتریس عددی
  نیز، با شرط صحیح ماندن ماه و روز.
- D10 string(A,dateFmt): صورت مستند برای هر سه نوع، با
  همان قالب‌بند D03 و D04.
- D11 نویز ثانیه: ذخیرهٔ سریالی double نزدیک ۷٫۴e۵ روز
  شبکه‌ای حدود ۱۰ میکروثانیه دارد و second() نویز 1e-5
  نشان می‌داد و برابری t1+between(t1,t2)==t2 می‌شکست.
  اکنون سریال ساخته‌شده و نتیجهٔ عملگرها، هرگاه در
  ۰٫۱ میلی‌ثانیهٔ شبکهٔ میلی‌ثانیه باشد، به همان شبکه
  چفت می‌شود و استخراج ثانیه و hms و t.Second و ثانیهٔ
  between پاک می‌شود؛ برابری رفت‌وبرگشت برقرار است.

ردشده (اوراکل فازینگ نادرست بود؛ رفتار مستند نگه داشته
شد): یک مورد D03 نیز در اسکریپت فازینگ لفظ نقل‌قولی را با
نحو نامعتبر متلب نوشته است ('yyyy-MM-dd'T'HH:mm:ss' به‌جای
''T'' با گریز دوتایی) و در متلب نیز خطای تجزیه است؛
قالب‌بند صورت درست ''T'' را می‌دهد و در نگهبان سنجاق شد.
یک مورد D02 — t=datetime(2024,1,31); t.Month=2 —
فازینگ گیره به ۲۹ فوریه می‌خواست، اما سند MathWorks
نرمال‌سازی می‌گوید و پاسخ مستند ۲ مارس ۲۰۲۴ است (۳۱
فوریه یعنی ۲۹ فوریه به‌علاوهٔ دو روز؛ نمونهٔ پذیرفته‌شدهٔ
MATLAB Answers روی همان صفحهٔ مؤلفه‌ها: تغییر ماه ۳۱
مارس به آوریل ۱ مه می‌دهد). پس آن یک ناهمخوانی در
اسکریپت فازینگ می‌ماند و عددش ساخته نشد؛ پین نگهبان
D02 بسته شد چون صورت‌های مستندش همه درست‌اند.

محدودیت‌های صادقانه: دقت زیر میلی‌ثانیه روی شبکهٔ سریال
double ذاتاً حدود ۱۰ میکروثانیه نویز دارد و چفت
میلی‌ثانیه فقط نویز را می‌زداید، مقدار زیرمیلی‌ثانیهٔ
واقعی دست نمی‌خورد اما دقیق هم نمی‌شود؛ ساعت محلی
ناموجود و مبهم در گذر DST با خوانش fold=0 zoneinfo
است (گام ۳۵۷)؛ نشانهٔ قالب w و zzz پیاده نشد و لفظی
می‌ماند؛ مقایسهٔ datetime منطقه‌دار با متن، متن را در
همان منطقه می‌خواند. وابستگی تازه جز numpy نیست.
"""
import datetime as _dt
import math
import re


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    CalDur = H["CalendarDurationArray"]
    StringArray = H["StringArray"]
    CellArray = H["CellArray"]

    import mr as _mr
    # ext_compat1109 loads early in basename order, so later
    # compat modules (357 datetime/second, 201 calendarDuration,
    # 249 ymd/hms, 461 string) override these entries in
    # BUILTINS.  The handlers therefore also intercept
    # Interpreter.call_named (the ext_compat1104 pattern) and
    # delegate through ORIG to the final builtin; when the
    # final builtin delegates back to this module's entry
    # (its chain predecessor), the active-name guard routes
    # that inner call to this module's own predecessor, so
    # delegation never recurses.
    _ORIG_EARLY = dict(_mr.BUILTINS)
    _active = set()
    _wrapped = {}

    def _predecessor(name):
        state = getattr(_mr, "_EXT_LAZY", None)
        if state:
            chain = state["chains"].get(name) or []
            midx = state["midx"].get("ext_compat1109")
            if midx in chain:
                pos = chain.index(midx)
                if pos == 0:
                    return None
                prev = chain[pos - 1]
                if prev == -1:
                    return state["core"].get(name)
                return _mr._LazyBuiltin(name, pos - 1)
        return _ORIG_EARLY.get(name)

    class _OrigMap:
        def __getitem__(self, name):
            final = _mr.BUILTINS.get(name)
            if final is None or final is _wrapped.get(name):
                pred = _predecessor(name)
                if pred is not None:
                    return pred
            return final

    ORIG = _OrigMap()
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for nm in names:
            CATEGORY[nm] = title
    CAT = CATEGORY.get("datetime", "تاریخ و زمان")

    MONTHS = ("January", "February", "March", "April", "May",
              "June", "July", "August", "September", "October",
              "November", "December")
    DOWS = ("Sunday", "Monday", "Tuesday", "Wednesday",
            "Thursday", "Friday", "Saturday")

    class ZonedDT(DateTimeArray):
        tz = None
        tz_name = None

        def _spawn(self, rows, ncols=None):
            out = ZonedDT(rows, self.fmt,
                          ncols=ncols if ncols is not None
                          else (len(rows[0]) if rows
                                else self.shape[1]))
            out.tz = self.tz
            out.tz_name = self.tz_name
            return out

    class FmtDuration(DurationArray):
        fmt = None

        def _spawn(self, rows, ncols=None):
            out = FmtDuration(rows, self.unit,
                              ncols=ncols if ncols is not None
                              else (len(rows[0]) if rows
                                    else self.shape[1]))
            out.fmt = self.fmt
            return out

    class FmtCalDur(CalDur):
        fmt = None

        def _spawn(self, rows, ncols=None):
            out = FmtCalDur(rows, self.eom,
                            ncols=ncols if ncols is not None
                            else (len(rows[0]) if rows
                                  else self.shape[1]))
            out.fmt = self.fmt
            return out

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # -------------------------------------------------- civil math
    def days_from_civil(y, m, d):
        y -= 1 if m <= 2 else 0
        era = y // 400
        yoe = y - era * 400
        mp = m - 3 if m > 2 else m + 9
        doy = (153 * mp + 2) // 5 + d - 1
        doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
        return era * 146097 + doe - 719468

    def civil_from_days(z):
        z += 719468
        era = z // 146097
        doe = z - era * 146097
        yoe = (doe - doe // 1460 + doe // 36524
               - doe // 146096) // 365
        y = yoe + era * 400
        doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
        mp = (5 * doy + 2) // 153
        d = doy - (153 * mp + 2) // 5 + 1
        m = mp + 3 if mp < 10 else mp - 9
        return y + (1 if m <= 2 else 0), m, d

    def serial_ymd(y, m, d):
        return float(days_from_civil(y, m, d) + 719529)

    def month_last(y, m):
        if m == 12:
            return 31
        return int(serial_ymd(y, m + 1, 1)
                   - serial_ymd(y, m, 1))

    def clean_secs(secs):
        """Seconds-of-day with datenum float dust removed: a
        value within 0.1 ms of the millisecond grid snaps to
        it (the serial double grid near 7.4e5 days is ~10 us,
        so whole-second and millisecond values otherwise carry
        ~1e-5 s of noise); genuine sub-ms values pass through."""
        ms = round(secs * 1000.0)
        if abs(secs * 1000.0 - ms) < 0.1:
            return ms / 1000.0
        return secs

    def snap_serial(x):
        if not math.isfinite(x):
            return x
        day = math.floor(x)
        secs = (x - day) * 86400.0
        ms = round(secs * 1000.0)
        if abs(secs * 1000.0 - ms) < 0.1:
            return day + ms / 86400000.0
        return x

    def components(x):
        """(y, mo, d, H, MI, S) of a finite serial, any year."""
        day = math.floor(x)
        secs = clean_secs((x - day) * 86400.0)
        if secs >= 86400.0:
            day += 1
            secs -= 86400.0
        y, mo, d = civil_from_days(day - 719529)
        hh = int(secs // 3600)
        mi = int((secs - hh * 3600) // 60)
        ss = secs - hh * 3600 - mi * 60
        return y, mo, d, hh, mi, ss

    def serial_of(y, mo, d, hh=0, mi=0, ss=0.0):
        """Components with documented normalization: month and
        day and time overflow roll into adjacent units."""
        y = int(y)
        mo = int(mo)
        y += (mo - 1) // 12
        mo = (mo - 1) % 12 + 1
        return snap_serial(serial_ymd(y, mo, 1) + (int(d) - 1)
                           + (hh * 3600 + mi * 60 + ss) / 86400.0)

    def weekday_of(y, mo, d):
        # serial day 719529 = 1970-01-01 = Thursday; Sun=0
        return (days_from_civil(y, mo, d) + 4) % 7

    # -------------------------------------------------- zones
    def zone_of(name, zone):
        """(kind, value, display name) or None for unzoned.
        The tuple shape matches ext_compat357's stored tz."""
        if zone is None:
            return None
        z = zone.strip()
        if z == "":
            return None
        if z.upper() in ("UTC", "GMT", "Z"):
            return ("fixed", 0), z.upper() if z.upper() != "Z" \
                else "UTC"
        m = re.fullmatch(r"([+-])(\d{1,2})(?::?(\d{2}))?", z)
        if m:
            secs = int(m.group(2)) * 3600 \
                + int(m.group(3) or 0) * 60
            if secs > 14 * 3600:
                err(name, f"TimeZone '{zone}' معتبر نیست")
            return ("fixed", secs if m.group(1) == "+"
                    else -secs), z
        if z.lower() == "local":
            return ("local", None), "local"
        try:
            from zoneinfo import ZoneInfo
            return ("named", ZoneInfo(z)), z
        except Exception:
            err(name, f"TimeZone '{zone}' شناخته نیست؛ نام "
                "IANA مثل 'America/New_York' یا 'UTC' یا "
                "'+03:30' بده")

    def tz_of(v):
        return getattr(v, "tz", None)

    def tz_name_of(v):
        name = getattr(v, "tz_name", None)
        if name:
            return name
        tz = tz_of(v)
        if tz is None:
            return ""
        kind, val = tz
        if kind == "fixed":
            if val == 0:
                return "UTC"
            sign = "+" if val >= 0 else "-"
            a = abs(int(val))
            return f"{sign}{a // 3600:02d}:{a % 3600 // 60:02d}"
        if kind == "local":
            return "local"
        return str(val)

    def wall_offset(tz, serial):
        kind, val = tz
        if kind == "fixed":
            return float(val)
        y, mo, d, hh, mi, ss = components(serial)
        naive = _dt.datetime(y, mo, d, hh, mi, int(ss))
        aware = naive.astimezone() if kind == "local" \
            else naive.replace(tzinfo=val)
        off = aware.utcoffset() or _dt.timedelta(0)
        return off.total_seconds()

    def utc_offset(tz, utc_serial):
        kind, val = tz
        if kind == "fixed":
            return float(val)
        y, mo, d, hh, mi, ss = components(utc_serial)
        aware = _dt.datetime(y, mo, d, hh, mi, int(ss),
                             tzinfo=_dt.timezone.utc)
        local = aware.astimezone() if kind == "local" \
            else aware.astimezone(val)
        off = local.utcoffset() or _dt.timedelta(0)
        return off.total_seconds()

    def to_utc(tz, wall):
        if tz is None or not math.isfinite(wall):
            return wall
        return wall - wall_offset(tz, wall) / 86400.0

    def from_utc(tz, utc):
        if tz is None or not math.isfinite(utc):
            return utc
        return utc + utc_offset(tz, utc) / 86400.0

    def make_dt(rows, fmt=None, tz=None, tz_name=None,
                ncols=None):
        rows = [[snap_serial(float(x)) if isinstance(x, float)
                 else x for x in row] for row in rows]
        if tz is None:
            return DateTimeArray(rows, fmt, ncols=ncols)
        out = ZonedDT(rows, fmt, ncols=ncols)
        out.tz = tz
        out.tz_name = tz_name
        return out

    def rewrap_dt(src, rows):
        return make_dt(rows, src.fmt, tz_of(src),
                       tz_name_of(src) or None,
                       ncols=len(rows[0]) if rows
                       else src.shape[1])

    def snap_duration(x):
        if not math.isfinite(x):
            return x
        ms = round(x * 86400000.0)
        if abs(x * 86400000.0 - ms) < 1e-6:
            return ms / 86400000.0
        return x

    def make_dur(rows, unit="d", fmt=None, ncols=None):
        rows = [[snap_duration(float(x)) for x in row]
                for row in rows]
        if fmt is None:
            return DurationArray(rows, unit, ncols=ncols)
        out = FmtDuration(rows, unit, ncols=ncols)
        out.fmt = fmt
        return out

    def rewrap_dur(src, rows):
        return make_dur(rows, src.unit, getattr(src, "fmt", None),
                        ncols=len(rows[0]) if rows
                        else src.shape[1])

    def make_cal(rows, eom=False, fmt=None, ncols=None):
        if fmt is None:
            return CalDur(rows, eom, ncols=ncols)
        out = FmtCalDur(rows, eom, ncols=ncols)
        out.fmt = fmt
        return out

    def rewrap_cal(src, rows):
        return make_cal(rows, src.eom, getattr(src, "fmt", None),
                        ncols=len(rows[0]) if rows
                        else src.shape[1])

    # -------------------------------------------------- formatting
    def fmt_year(y):
        return f"{y:04d}" if y >= 0 else f"-{abs(y):04d}"

    def offset_text(tz, serial, style):
        off = wall_offset(tz, serial) if tz is not None else 0.0
        sign = "+" if off >= 0 else "-"
        a = abs(int(round(off)))
        hh, mm = a // 3600, a % 3600 // 60
        if style == "Z":
            return f"{sign}{hh:02d}{mm:02d}"
        if style == "XXX":
            return f"{sign}{hh:02d}:{mm:02d}"
        if style == "XX":
            return f"{sign}{hh:02d}{mm:02d}"
        return f"{sign}{hh:02d}"

    def datetime_text(x, fmt=None, tz=None):
        if x != x:
            return "NaT"
        if math.isinf(x):
            return "Inf" if x > 0 else "-Inf"
        y, mo, d, hh, mi, ss = components(x)
        if not fmt:
            base = f"{d:02d}-{MONTHS[mo - 1][:3]}-{fmt_year(y)}"
            if hh or mi or ss:
                base += f" {hh:02d}:{mi:02d}:{int(ss):02d}"
            return base
        if fmt == "default":
            fmt = "dd-MMM-yyyy HH:mm:ss"
        elif fmt == "defaultdate":
            fmt = "dd-MMM-yyyy"
        elif fmt == "defaulttime":
            fmt = "HH:mm:ss"
        dow = DOWS[weekday_of(y, mo, d)]
        doy = int(serial_ymd(y, mo, d) - serial_ymd(y, 1, 1)) + 1
        frac = ss - int(ss)
        tokens = [
            # step 1276 (fuzz1271 D07): LDML extended year
            ("uuuu", fmt_year(y)),
            ("yyyy", fmt_year(y)), ("yy", f"{y % 100:02d}"),
            ("MMMM", MONTHS[mo - 1]), ("MMM", MONTHS[mo - 1][:3]),
            ("MM", f"{mo:02d}"), ("M", str(mo)),
            ("eeee", dow), ("eee", dow[:3]), ("ee", dow[:2]),
            ("e", str(weekday_of(y, mo, d) + 1)),
            ("dd", f"{d:02d}"), ("d", str(d)),
            ("DDD", f"{doy:03d}"), ("DD", f"{doy:02d}"),
            ("D", str(doy)),
            ("HH", f"{hh:02d}"), ("H", str(hh)),
            ("hh", f"{hh % 12 or 12:02d}"),
            ("h", str(hh % 12 or 12)),
            ("mm", f"{mi:02d}"), ("m", str(mi)),
            ("ss", f"{int(ss):02d}"), ("s", str(int(ss))),
            ("QQQ", f"Q{(mo - 1) // 3 + 1}"),
            ("QQ", f"{(mo - 1) // 3 + 1:02d}"),
            ("Q", str((mo - 1) // 3 + 1)),
            ("XXX", offset_text(tz, x, "XXX")),
            ("XX", offset_text(tz, x, "XX")),
            ("X", offset_text(tz, x, "X")),
            ("Z", offset_text(tz, x, "Z")),
            ("a", "AM" if hh < 12 else "PM"),
        ]
        out, i = [], 0
        while i < len(fmt):
            ch = fmt[i]
            if ch == "'":
                if fmt.startswith("''", i):
                    out.append("'")
                    i += 2
                    continue
                j = fmt.find("'", i + 1)
                if j < 0:
                    out.append(fmt[i + 1:])
                    break
                out.append(fmt[i + 1:j])
                i = j + 1
                continue
            if ch == "S":
                j = i
                while j < len(fmt) and fmt[j] == "S":
                    j += 1
                digits = j - i
                scaled = int(round(frac * 10 ** digits))
                if scaled >= 10 ** digits:
                    scaled = 10 ** digits - 1
                out.append(f"{scaled:0{digits}d}")
                i = j
                continue
            for tok, val in tokens:
                if fmt.startswith(tok, i):
                    out.append(val)
                    i += len(tok)
                    break
            else:
                out.append(ch)
                i += 1
        return "".join(out)

    _DUR_UNITS = ("y", "d", "h", "m", "s", "ms")
    _TIMER_BASES = ("dd:hh:mm:ss", "hh:mm:ss", "mm:ss", "hh:mm")

    def valid_duration_format(fmt):
        if fmt in _DUR_UNITS:
            return True
        base = re.sub(r"\.S+$", "", fmt)
        return base in _TIMER_BASES

    def duration_text(days, unit="d", fmt=None):
        if days != days:
            return "NaN"
        if math.isinf(days):
            if fmt and fmt not in _DUR_UNITS:
                return "Inf" if days > 0 else "-Inf"
            return _mr._duration_text_orig(days, unit) \
                if hasattr(_mr, "_duration_text_orig") \
                else ("Inf hr" if days > 0 else "-Inf hr")
        if not fmt or fmt in _DUR_UNITS:
            return _orig_duration_text(days, fmt or unit)
        # timer format
        frac_digits = 0
        m = re.search(r"\.(S+)$", fmt)
        if m:
            frac_digits = len(m.group(1))
        base = re.sub(r"\.S+$", "", fmt)
        total = clean_secs(abs(days) * 86400.0) \
            if abs(days) < 1 else abs(days) * 86400.0
        if frac_digits:
            total = round(total, frac_digits)
        sign = "-" if days < 0 else ""
        parts = base.split(":")
        scales = {"dd": 86400, "hh": 3600, "mm": 60, "ss": 1}
        vals = []
        rem = total
        for k, part in enumerate(parts):
            scale = scales[part]
            if k == len(parts) - 1:
                vals.append(rem / scale)
            else:
                v = int(rem // scale)
                vals.append(v)
                rem -= v * scale
        texts = []
        for k, part in enumerate(parts):
            v = vals[k]
            if k == len(parts) - 1 and frac_digits:
                whole = int(v)
                frac = v - whole
                scaled = int(round(frac * 10 ** frac_digits))
                if scaled >= 10 ** frac_digits:
                    whole += 1
                    scaled = 0
                texts.append(f"{whole:02d}."
                             f"{scaled:0{frac_digits}d}")
            elif k == len(parts) - 1:
                texts.append(f"{int(round(v)):02d}")
            else:
                texts.append(f"{int(v):02d}")
        return sign + ":".join(texts)

    def cal_text(elem, fmt=None):
        months, days, secs = elem
        fmt = fmt or "ymdt"
        parts = []
        rem_m, rem_d = months, days
        if "y" in fmt:
            v = math.trunc(rem_m / 12)
            rem_m -= v * 12
            if v:
                parts.append(f"{v}y")
        if "q" in fmt:
            v = math.trunc(rem_m / 3)
            rem_m -= v * 3
            if v:
                parts.append(f"{v}q")
        if "m" in fmt and rem_m:
            parts.append(f"{rem_m}mo")
        if "w" in fmt:
            v = math.trunc(rem_d / 7)
            rem_d -= v * 7
            if v:
                parts.append(f"{v}w")
        if "d" in fmt and rem_d:
            parts.append(f"{rem_d}d")
        if "t" in fmt and secs:
            total = abs(secs)
            sign = -1 if secs < 0 else 1
            h, rem = divmod(total, 3600)
            mi, sec = divmod(rem, 60)
            sec = clean_secs(sec) if sec < 60 else sec
            if h:
                parts.append(f"{sign * int(h)}h")
            if mi:
                parts.append(f"{sign * int(mi)}m")
            if sec:
                txt = f"{sec:g}"
                parts.append(f"{'-' if sign < 0 else ''}{txt}s")
        if parts:
            return " ".join(parts)
        if fmt and "t" not in fmt and fmt != "ymdt":
            # step 1276: smallest included unit, e.g. 'w' -> 0w
            return "0mo" if fmt[-1] == "m" else f"0{fmt[-1]}"
        # all-zero: MATLAB shows the smallest included unit
        if "t" in fmt and not (months or days):
            return "0s" if fmt == "t" else "0d"
        return "0d"

    # -------------------------------------------------- text parse
    _TEXT_FMTS = (
        "%Y-%m-%d %H:%M:%S.%f", "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S",
        "%Y/%m/%d", "%d-%b-%Y %H:%M:%S.%f", "%d-%b-%Y %H:%M:%S",
        "%d-%b-%Y %H:%M", "%d-%b-%Y", "%d-%B-%Y",
        "%b %d, %Y %H:%M:%S", "%b %d, %Y", "%B %d, %Y",
        "%d %b %Y", "%d %B %Y",
        "%m/%d/%Y %H:%M:%S", "%m/%d/%Y", "%d/%m/%Y",
        "%m/%d/%y", "%d-%b-%y", "%Y%m%dT%H%M%S",
        "%Y-%m-%dT%H:%M:%S.%f", "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%dT%H:%M", "%H:%M:%S.%f", "%H:%M:%S",
        "%H:%M", "%I:%M:%S %p", "%I:%M %p")

    def parse_text(text):
        """(serial, tz, tz_name) or None when unreadable.
        Documented MATLAB behaviour: unreadable text is NaT,
        never an error."""
        t = text.strip()
        if not t:
            return None
        tz = tz_name = None
        m = re.search(r"(Z|[+-]\d{2}:?\d{2})$", t)
        body = t
        if m and "T" in t:
            body = t[:m.start()]
            suffix = m.group(1)
            if suffix == "Z":
                tz, tz_name = ("fixed", 0), "UTC"
            else:
                got = zone_of("datetime", suffix)
                tz, tz_name = got
        for f in _TEXT_FMTS:
            try:
                w = _dt.datetime.strptime(body, f)
            except ValueError:
                continue
            if f in ("%H:%M:%S.%f", "%H:%M:%S", "%H:%M",
                     "%I:%M:%S %p", "%I:%M %p"):
                today = _dt.datetime.now().date()
                w = _dt.datetime.combine(today, w.time())
            serial = serial_of(w.year, w.month, w.day, w.hour,
                               w.minute,
                               w.second + w.microsecond / 1e6)
            return serial, tz, tz_name
        return None

    def text_items(v):
        return _mr._text_items(v)

    def rows_of(shape, flat):
        r, c = shape
        return [[flat[j * r + i] for j in range(c)]
                for i in range(r)]

    def num_grid(name, v):
        if text_of(v) is not None or isinstance(
                v, (DateTimeArray, DurationArray, CalDur,
                    StringArray, CellArray)):
            return None
        try:
            a = np.asarray(_mr.as_array(v), dtype=float)
        except Exception:
            return None
        if a.ndim == 0:
            a = a.reshape(1, 1)
        elif a.ndim == 1:
            a = a.reshape(1, -1)
        if a.ndim > 2:
            return None
        return a

    def broadcast_grids(name, grids):
        try:
            return np.broadcast_arrays(*grids)
        except ValueError:
            err(name, "ابعاد ورودی‌ها با هم نمی‌خواند")

    # -------------------------------------------------- datetime()
    def split_pairs(a, keys):
        opts, args, i = {}, [], 0
        while i < len(a):
            key = text_of(a[i])
            if key is not None and key.strip().lower() in keys \
                    and args and i + 1 < len(a):
                canon = key.strip().lower()
                if canon in opts:
                    err("datetime", f"گزینهٔ '{key}' دوبار آمده است")
                opts[canon] = a[i + 1]
                i += 2
            else:
                args.append(a[i])
                i += 1
        return args, opts

    def datetime_fn(it, a):
        ensure_display_patch()
        name = "datetime"
        args, opts = split_pairs(
            list(a), ("format", "convertfrom", "inputformat",
                      "timezone", "locale", "pivotyear"))
        fmt = text_of(opts["format"]) if "format" in opts \
            else None
        zone = zone_name = None
        if "timezone" in opts:
            zt = text_of(opts["timezone"])
            if zt is None:
                err(name, "TimeZone رشته است")
            got = zone_of(name, zt)
            if got is not None:
                zone, zone_name = got
        # text input: unreadable -> NaT elementwise (D05);
        # InputFormat keeps the previous parser per element
        if len(args) == 1 and text_items(args[0]) is not None:
            shape, texts = text_items(args[0])
            if shape == (1, 1) and texts[0] is not None and \
                    texts[0].strip().lower() in (
                        "now", "today", "yesterday", "tomorrow") \
                    and "inputformat" not in opts:
                out = ORIG[name](it, list(a))
                return snap_dt(out)
            if "inputformat" in opts:
                vals = []
                for t in texts:
                    if t is None:
                        vals.append(np.nan)
                        continue
                    try:
                        one = ORIG[name](it, [t] + [
                            x for pair in (
                                ("InputFormat",
                                 opts["inputformat"]),)
                            for x in pair])
                        vals.append(float(one.data[0][0]))
                    except EvalError:
                        vals.append(np.nan)
                return make_dt(rows_of(shape, vals), fmt, zone,
                               zone_name, ncols=shape[1])
            vals, found_tz, found_name = [], None, None
            for t in texts:
                if t is None:
                    vals.append(np.nan)
                    continue
                got = parse_text(t)
                if got is None:
                    vals.append(np.nan)
                else:
                    vals.append(got[0])
                    if got[1] is not None:
                        found_tz, found_name = got[1], got[2]
            return make_dt(rows_of(shape, vals), fmt,
                           zone if zone is not None else found_tz,
                           zone_name or found_name,
                           ncols=shape[1])
        # component / datevec input outside Python's year range,
        # or with Inf/NaN components (D08)
        grids = [num_grid(name, v) for v in args]
        if 3 <= len(args) <= 7 and all(g is not None
                                       for g in grids):
            years = grids[0]
            if np.any(~np.isfinite(years)) or \
                    np.any((years < 1) | (years > 9999)):
                return build_components(name, grids, fmt, zone,
                                        zone_name)
        if len(args) == 1 and grids and grids[0] is not None \
                and "convertfrom" not in opts:
            g = grids[0]
            if g.shape[1] in (3, 6) and g.size > 1 and (
                    np.any(~np.isfinite(g[:, 0])) or
                    np.any((g[:, 0] < 1) | (g[:, 0] > 9999))):
                rows = []
                for r in g:
                    vals = list(r) + [0, 0, 0]
                    rows.append([component_serial(name, vals)])
                return make_dt(rows, fmt, zone, zone_name)
        if "convertfrom" in opts and len(args) == 1:
            g = num_grid(name, args[0])
            if g is not None and np.any(np.isinf(g)):
                kind = (text_of(opts["convertfrom"]) or "") \
                    .strip().lower()
                offsets = {"datenum": 0.0, "excel": None,
                           "excel1904": 695422.0,
                           "juliandate": -1721058.5,
                           "modifiedjuliandate": 678942.0}
                if kind in offsets or kind == "posixtime":
                    finite = np.where(np.isfinite(g), g, 0.0)
                    sub = [finite] + [x for pair in opts.items()
                                      for x in pair]
                    out = ORIG[name](it, sub)
                    rows = [[float(g[i, j]) if np.isinf(g[i, j])
                             else out.data[i][j]
                             for j in range(g.shape[1])]
                            for i in range(g.shape[0])]
                    return make_dt(rows, out.fmt, tz_of(out),
                                   tz_name_of(out) or None,
                                   ncols=g.shape[1])
        out = ORIG[name](it, list(a))
        return snap_dt(out) if isinstance(out, DateTimeArray) \
            else out

    def snap_dt(dt):
        rows = [[snap_serial(float(x)) for x in row]
                for row in dt.data]
        if tz_of(dt) is not None:
            return make_dt(rows, dt.fmt, tz_of(dt),
                           tz_name_of(dt) or None,
                           ncols=dt.shape[1])
        return DateTimeArray(rows, dt.fmt, ncols=dt.shape[1])

    def component_serial(name, vals):
        y, mo, d, hh, mi, ss = (list(vals) + [0, 0, 0])[:6]
        if any(v != v for v in (y, mo, d, hh, mi, ss)):
            return np.nan
        if any(math.isinf(v) for v in (y, mo, d, hh, mi, ss)):
            sign = 1.0
            for v in (y, mo, d, hh, mi, ss):
                if math.isinf(v):
                    sign = math.copysign(1.0, v)
                    break
            return sign * np.inf
        if any(v != int(v) for v in (y, mo, d, hh, mi)):
            err(name, "مؤلفه‌ها صحیح‌اند جز ثانیه")
        return serial_of(y, mo, d, hh, mi, ss)

    def build_components(name, grids, fmt, zone, zone_name):
        grids = broadcast_grids(name, grids)
        shape = grids[0].shape
        rows = []
        for i in range(shape[0]):
            row = []
            for j in range(shape[1]):
                vals = [float(g[i, j]) for g in grids]
                if len(vals) == 7:
                    vals[5] += vals[6] / 1000.0
                    vals = vals[:6]
                row.append(component_serial(name, vals))
            rows.append(row)
        return make_dt(rows, fmt, zone, zone_name,
                       ncols=shape[1])

    def nat_fn(it, a):
        name = "NaT"
        args, opts = split_pairs(list(a), ("format", "timezone"))
        if not opts:
            return ORIG[name](it, list(a))
        fmt = text_of(opts["format"]) if "format" in opts \
            else None
        zone = zone_name = None
        if "timezone" in opts:
            zt = text_of(opts["timezone"])
            if zt is None:
                err(name, "TimeZone رشته است")
            got = zone_of(name, zt)
            if got is not None:
                zone, zone_name = got
        dims = []
        for v in args:
            g = num_grid(name, v)
            if g is None:
                err(name, "NaT(sz) یا NaT(m,n) با جفت‌های "
                    "'Format' و 'TimeZone'")
            dims.extend(float(x) for x in g.ravel(order="F"))
        if not dims:
            shape = (1, 1)
        elif len(dims) == 1:
            shape = (int(dims[0]), int(dims[0]))
        elif len(dims) == 2:
            shape = (int(dims[0]), int(dims[1]))
        else:
            err(name, "NaT فقط دو بُعد می‌گیرد")
        rows = [[np.nan] * shape[1] for _ in range(shape[0])]
        return make_dt(rows, fmt, zone, zone_name,
                       ncols=shape[1])

    def calendar_duration_fn(it, a):
        name = "calendarDuration"
        args, opts = split_pairs(
            list(a), ("format", "arithmeticmethod"))
        if not opts:
            return ORIG[name](it, list(a))
        out = ORIG[name](it, args) if args else CalDur([[(0, 0, 0.0)]])
        fmt = text_of(opts["format"]) if "format" in opts \
            else getattr(out, "fmt", None)
        if fmt is not None:
            validate_cal_format(name, fmt)
        eom = out.eom
        if "arithmeticmethod" in opts:
            method = (text_of(opts["arithmeticmethod"]) or "") \
                .strip().lower()
            if method not in ("clampday", "endofmonth"):
                err(name, "ArithmeticMethod یکی از 'clampday' و "
                    "'endofmonth' است")
            eom = method == "endofmonth"
        return make_cal([list(r) for r in out.data], eom, fmt,
                        ncols=out.shape[1])

    def validate_cal_format(name, fmt):
        if not fmt or any(ch not in "yqm wdt".replace(" ", "")
                          for ch in fmt) \
                or len(set(fmt)) != len(fmt):
            err(name, "Format تقویمی از حروف y و q و m و w و d "
                "و t است، هر یک یک بار: مثل 'ymdt'")

    # -------------------------------------------------- string/char
    def grid_texts(v, fmt=None):
        if isinstance(v, DateTimeArray):
            return [[None if x != x else
                     datetime_text(x, fmt or v.fmt, tz_of(v))
                     for x in row] for row in v.data]
        if isinstance(v, DurationArray):
            use = fmt or getattr(v, "fmt", None)
            return [[None if x != x else
                     duration_text(x, v.unit, use)
                     for x in row] for row in v.data]
        if isinstance(v, CalDur):
            use = fmt or getattr(v, "fmt", None)
            if use is not None:
                validate_cal_format("string", use)
            return [[cal_text(x, use) for x in row]
                    for row in v.data]
        return None

    def string_fn(it, a):
        ensure_display_patch()
        if len(a) == 2 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            fmt = text_of(a[1])
            if fmt is None:
                err("string", "string(A,dateFmt)؛ dateFmt رشته است")
            if isinstance(a[0], DurationArray) and \
                    not valid_duration_format(fmt):
                err("string", "dateFmt duration یکی از y/d/h/m/s/ms "
                    "یا قالب تایمر مثل 'hh:mm:ss' است")
            rows = grid_texts(a[0], fmt)
            return StringArray(rows, ncols=a[0].shape[1])
        if len(a) == 1 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            rows = grid_texts(a[0])
            return StringArray(rows, ncols=a[0].shape[1])
        return ORIG["string"](it, list(a))

    def char_fn(it, a):
        if len(a) == 1 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            rows = grid_texts(a[0])
            flat = [x if x is not None else "NaT"
                    if isinstance(a[0], DateTimeArray) else "NaN"
                    for row in rows for x in row]
            if len(flat) == 1:
                return flat[0]
            return _mr.CharArray(flat)
        return ORIG["char"](it, list(a))

    def cellstr_fn(it, a):
        if len(a) == 1 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            rows = grid_texts(a[0])
            return CellArray(
                [[x if x is not None else
                  "NaT" if isinstance(a[0], DateTimeArray)
                  else "NaN" for x in row] for row in rows],
                ncols=a[0].shape[1])
        return ORIG["cellstr"](it, list(a))

    # -------------------------------------------------- extraction
    def part_fn(idx):
        def run(it, a):
            if len(a) == 1 and isinstance(a[0], DateTimeArray):
                dt = a[0]
                rows = []
                for row in dt.data:
                    out = []
                    for x in row:
                        if x != x:
                            out.append(np.nan)
                        elif math.isinf(x):
                            out.append(float(x))
                        else:
                            out.append(float(components(x)[idx]))
                    rows.append(out)
                return np.array(rows, dtype=float).reshape(
                    dt.shape) if dt.size else np.empty(dt.shape)
            return ORIG[("year", "month", "day", "hour",
                         "minute", "second")[idx]](it, list(a))
        return run

    def second_fn(it, a):
        if len(a) >= 1 and isinstance(a[0], DateTimeArray):
            kind = None
            if len(a) == 2:
                kind = (text_of(a[1]) or "").strip().lower()
                if kind != "secondofday":
                    err("second", "ورودی دوم 'secondofday' است")
            elif len(a) != 1:
                err("second", "s = second(t) یا "
                    "second(t,'secondofday')")
            dt = a[0]
            rows = []
            for row in dt.data:
                out = []
                for x in row:
                    if x != x:
                        out.append(np.nan)
                    elif math.isinf(x):
                        out.append(float(x))
                    else:
                        _y, _mo, _d, hh, mi, ss = components(x)
                        out.append(hh * 3600 + mi * 60 + ss
                                   if kind else ss)
                rows.append(out)
            return np.array(rows, dtype=float).reshape(dt.shape) \
                if dt.size else np.empty(dt.shape)
        return ORIG["second"](it, list(a))

    def ymd_fn(it, a):
        if len(a) == 1 and isinstance(a[0], DateTimeArray):
            dt = a[0]
            cols = [[], [], []]
            for idx in range(3):
                for row in dt.data:
                    cols[idx].append([
                        np.nan if x != x else
                        float(x) if math.isinf(x) else
                        float(components(x)[idx]) for x in row])
            outs = [np.array(c, dtype=float).reshape(dt.shape)
                    if dt.size else np.empty(dt.shape)
                    for c in cols]
            return multi_out(it, outs)
        return ORIG["ymd"](it, list(a))

    def hms_fn(it, a):
        if len(a) == 1 and isinstance(a[0], DateTimeArray):
            dt = a[0]
            cols = [[], [], []]
            for row in dt.data:
                split = []
                for x in row:
                    if x != x:
                        split.append((np.nan,) * 3)
                    elif math.isinf(x):
                        split.append((float(x),) * 3)
                    else:
                        _y, _mo, _d, hh, mi, ss = components(x)
                        split.append((float(hh), float(mi), ss))
                for k in range(3):
                    cols[k].append([p[k] for p in split])
            outs = [np.array(c, dtype=float).reshape(dt.shape)
                    if dt.size else np.empty(dt.shape)
                    for c in cols]
            return multi_out(it, outs)
        out = ORIG["hms"](it, list(a))
        return out

    def isinf_fn(it, a):
        if len(a) == 1 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            v = a[0]
            if isinstance(v, CalDur):
                rows = [[False for _ in row] for row in v.data]
            else:
                rows = [[bool(math.isinf(x)) for x in row]
                        for row in v.data]
            return np.array(rows, dtype=bool).reshape(v.shape) \
                if v.size else np.empty(v.shape, dtype=bool)
        return ORIG["isinf"](it, list(a))

    def isnan_fn(it, a):
        if len(a) == 1 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            v = a[0]
            if isinstance(v, CalDur):
                rows = [[bool(x[2] != x[2]) for x in row]
                        for row in v.data]
            else:
                rows = [[bool(x != x) for x in row]
                        for row in v.data]
            return np.array(rows, dtype=bool).reshape(v.shape) \
                if v.size else np.empty(v.shape, dtype=bool)
        return ORIG["isnan"](it, list(a))

    def isfinite_fn(it, a):
        if len(a) == 1 and isinstance(
                a[0], (DateTimeArray, DurationArray, CalDur)):
            v = a[0]
            if isinstance(v, CalDur):
                rows = [[bool(math.isfinite(x[2]))
                         for x in row] for row in v.data]
            else:
                rows = [[bool(math.isfinite(x)) for x in row]
                        for row in v.data]
            return np.array(rows, dtype=bool).reshape(v.shape) \
                if v.size else np.empty(v.shape, dtype=bool)
        return ORIG["isfinite"](it, list(a))

    # between/caldiff: greedy in the direction of travel, so
    # t1 + between(t1,t2) == t2 also when t2 < t1.  The prior
    # implementation negated the positive decomposition, which
    # is not an inverse across month lengths (D11: 24 of 160
    # random pairs failed the documented round trip).
    _COMPONENTS = ("years", "quarters", "months", "weeks",
                   "days", "time")

    def parse_components(name, v):
        if v is None:
            return ["years", "months", "days", "time"]
        items = text_items(v)
        if items is None:
            err(name, "components نام واحدهای تقویمی است")
        comps = []
        for t in items[1]:
            key = (t or "").strip().lower()
            if key not in _COMPONENTS:
                err(name, "components یکی از years و quarters و "
                    "months و weeks و days و time است")
            if key not in comps:
                comps.append(key)
        return sorted(comps, key=_COMPONENTS.index)

    def as_dt_grid(name, v):
        if isinstance(v, DateTimeArray):
            return v
        items = text_items(v)
        if items is not None:
            shape, texts = items
            vals = []
            for t in texts:
                got = parse_text(t) if t else None
                vals.append(got[0] if got else np.nan)
            return make_dt(rows_of(shape, vals), None, None,
                           None, ncols=shape[1])
        err(name, "ورودی datetime است")

    def cal_add_wall(serial, months, days, eom=False):
        if serial != serial or math.isinf(serial):
            return serial
        y, mo, d, hh, mi, ss = components(serial)
        total = y * 12 + (mo - 1) + months
        yy, mm = divmod(total, 12)
        mm += 1
        last = month_last(yy, mm)
        if eom and d == month_last(y, mo):
            day = last
        else:
            day = min(d, last)
        return serial_of(yy, mm, day, hh, mi, ss) + days

    def between_one(x1, x2, comps):
        if x1 != x1 or x2 != x2:
            return (0, 0, np.nan)
        if math.isinf(x1) or math.isinf(x2):
            return (0, 0, (x2 - x1) * 86400.0)
        sign = 1 if x2 >= x1 else -1
        months = days = 0
        secs = 0.0
        cur = x1
        step_months = {"years": 12, "quarters": 3, "months": 1}
        for comp in comps:
            if comp in step_months:
                per = step_months[comp]
                y1, mo1 = components(cur)[:2]
                y2, mo2 = components(x2)[:2]
                est = max(0, sign * ((y2 - y1) * 12
                                     + mo2 - mo1) // per)
                def passes(k):
                    cand = cal_add_wall(cur, sign * per * k, 0)
                    return cand <= x2 + 1e-9 if sign > 0 \
                        else cand >= x2 - 1e-9
                while passes(est + 1):
                    est += 1
                while est > 0 and not passes(est):
                    est -= 1
                months += sign * per * est
                cur = cal_add_wall(cur, sign * per * est, 0)
            elif comp in ("weeks", "days"):
                per = 7 if comp == "weeks" else 1
                whole = int(math.floor(
                    abs(x2 - cur) / per + 1e-9))
                days += sign * per * whole
                cur += sign * per * whole
            else:  # time
                secs = clean_secs((x2 - cur) * 86400.0) \
                    if abs(x2 - cur) < 2 else (x2 - cur) * 86400.0
                cur = x2
        return (months, days, secs)

    def between_fn(it, a):
        name = "between"
        if not 2 <= len(a) <= 3:
            err(name, "dt = between(t1, t2[, components])")
        t1 = as_dt_grid(name, a[0])
        t2 = as_dt_grid(name, a[1])
        comps = parse_components(
            name, a[2] if len(a) == 3 else None)
        shape = broadcast_grids(
            name, [np.empty(t1.shape), np.empty(t2.shape)])[0].shape
        rows = []
        for i in range(shape[0]):
            row = []
            for j in range(shape[1]):
                x1 = float(t1.data[min(i, t1.shape[0] - 1)]
                           [min(j, t1.shape[1] - 1)])
                x2 = float(t2.data[min(i, t2.shape[0] - 1)]
                           [min(j, t2.shape[1] - 1)])
                row.append(between_one(x1, x2, comps))
            rows.append(row)
        # step 1276 (fuzz1271 D04): the result Format follows
        # the requested components, so {'weeks','days'} shows
        # '2w 5d', not total days
        letters = {"years": "y", "quarters": "q",
                   "months": "m", "weeks": "w", "days": "d",
                   "time": "t"}
        return make_cal(rows, False,
                        "".join(letters[c] for c in comps),
                        ncols=shape[1])

    _UNIT_SECS = {"years": 365.2425 * 86400, "days": 86400.0,
                  "hours": 3600.0, "minutes": 60.0,
                  "seconds": 1.0, "milliseconds": 0.001}
    _UNIT_LETTER = {"years": "y", "days": "d", "hours": "h",
                    "minutes": "m", "seconds": "s",
                    "milliseconds": "ms"}

    def unit_fn(unit):
        def run(it, a):
            if len(a) == 1 and isinstance(a[0], DurationArray):
                v = a[0]
                rows = []
                for row in v.data:
                    out = []
                    for x in row:
                        if x != x or math.isinf(x):
                            out.append(float(x)
                                       if x == x else np.nan)
                            continue
                        val = x * 86400.0 / _UNIT_SECS[unit]
                        # datenum-serial dust (datetime diff
                        # across DST) leaves whole-unit values
                        # ~1e-9 off the integer; genuine
                        # fractional values are untouched
                        if abs(val - round(val)) < 1e-7:
                            val = float(round(val))
                        out.append(val)
                    rows.append(out)
                return np.array(rows, dtype=float).reshape(
                    v.shape) if v.size else np.empty(v.shape)
            if len(a) == 1 and type(a[0]) is np.ndarray:
                arr = a[0].reshape(_mr._matlab_shape(a[0].shape))
                if arr.ndim <= 2 and not np.iscomplexobj(arr):
                    rows = [[float(x) * _UNIT_SECS[unit] / 86400.0
                             for x in row] for row in arr]
                    return make_dur(rows, _UNIT_LETTER[unit],
                                    ncols=arr.shape[1])
            return ORIG[unit](it, list(a))
        return run

    def caldiff_fn(it, a):
        name = "caldiff"
        if not 1 <= len(a) <= 3:
            err(name, "dt = caldiff(t[, components[, dim]])")
        t = as_dt_grid(name, a[0])
        comps = parse_components(
            name, a[1] if len(a) >= 2 else None)
        dim = None
        if len(a) == 3:
            g = num_grid(name, a[2])
            if g is None or g.size != 1 or g.flat[0] not in (1, 2):
                err(name, "dim یک یا دو است")
            dim = int(g.flat[0])
        if dim is None:
            dim = 1 if t.shape[0] != 1 else 2
        if dim == 1:
            rows = [[between_one(float(t.data[i][j]),
                                 float(t.data[i + 1][j]), comps)
                     for j in range(t.shape[1])]
                    for i in range(max(t.shape[0] - 1, 0))]
        else:
            rows = [[between_one(float(t.data[i][j]),
                                 float(t.data[i][j + 1]), comps)
                     for j in range(max(t.shape[1] - 1, 0))]
                    for i in range(t.shape[0])]
        letters = {"years": "y", "quarters": "q",
                   "months": "m", "weeks": "w", "days": "d",
                   "time": "t"}
        return make_cal(rows, False,
                        "".join(letters[c] for c in comps),
                        ncols=t.shape[1] if dim == 1
                        else max(t.shape[1] - 1, 0))

    # -------------------------------------------------- operators
    _orig_typed_binop = _mr._typed_binop
    _orig_duration_text = _mr._duration_text
    _mr._duration_text_orig = _orig_duration_text

    def grid_binop(op, lv, rv, fn):
        return _mr._grid_binop(op, lv, rv, fn)

    def bool_rows(shape, rows):
        return np.array(rows, dtype=bool).reshape(shape) \
            if rows and rows[0] else np.empty(
                (0, 0), dtype=bool)

    def compare(op, x, y):
        return {"==": x == y, "~=": x != y, "<": x < y,
                ">": x > y, "<=": x <= y, ">=": x >= y}[op]

    def typed_binop(op, lv, rv):
        ensure_display_patch()
        cmp_ops = ("==", "~=", "<", ">", "<=", ">=")
        # --- calendarDuration with datetime: wall-clock shift
        if isinstance(lv, CalDur) or isinstance(rv, CalDur):
            cal = lv if isinstance(lv, CalDur) else rv
            other = rv if cal is lv else lv
            if isinstance(other, DateTimeArray) and \
                    (op == "+" or (op == "-" and cal is rv)):
                sign = 1 if op == "+" else -1
                tz = tz_of(other)

                def shift(x, y):
                    serial, elem = (x, y) if cal is rv else (y, x)
                    if serial != serial:
                        return np.nan
                    if math.isinf(serial):
                        return serial
                    months, days, secs = elem
                    wall = cal_add_wall(
                        serial, sign * months, sign * days,
                        cal.eom)
                    if secs:
                        utc = to_utc(tz, wall) \
                            + sign * secs / 86400.0
                        wall = from_utc(tz, utc)
                    return snap_serial(wall)
                _s, rows = grid_binop(op, lv, rv, shift)
                return rewrap_dt(other, rows)
            if op == "*" and type(other) is np.ndarray:
                return cal_mtimes(cal, other, cal is lv)
            out = _orig_typed_binop(op, lv, rv)
            if isinstance(out, CalDur):
                return rewrap_cal(cal, out.data)
            if isinstance(out, DateTimeArray):
                return snap_dt(out)
            return out
        # --- datetime operands
        if isinstance(lv, DateTimeArray) or \
                isinstance(rv, DateTimeArray):
            if isinstance(lv, DateTimeArray) and \
                    isinstance(rv, DateTimeArray):
                ltz, rtz = tz_of(lv), tz_of(rv)
                if (ltz is None) != (rtz is None) and \
                        op in cmp_ops + ("-",):
                    raise EvalError(
                        "datetime منطقه‌دار با بی‌منطقه مقایسه و "
                        "تفاضل نمی‌شود؛ نخست هر دو را منطقه‌دار کن "
                        "یا منطقه را بردار (t.TimeZone = '')")
                if op == "-":
                    _s, rows = grid_binop(
                        op, lv, rv,
                        lambda x, y: to_utc(ltz, x)
                        - to_utc(rtz, y))
                    return make_dur(rows, "d", "hh:mm:ss")
                if op in cmp_ops:
                    def cmp_dt(x, y):
                        if x != x or y != y:
                            return op == "~="
                        return compare(op, to_utc(ltz, x),
                                       to_utc(rtz, y))
                    shape, rows = grid_binop(op, lv, rv, cmp_dt)
                    return bool_rows(shape, rows)
                return _orig_typed_binop(op, lv, rv)
            dt = lv if isinstance(lv, DateTimeArray) else rv
            other = rv if dt is lv else lv
            # datetime vs text comparison (D06)
            if op in cmp_ops and (isinstance(
                    other, (str, StringArray, CellArray))):
                tz = tz_of(dt)

                def cmp_text(x, y):
                    serial, text = (x, y) if dt is lv else (y, x)
                    if not isinstance(text, str):
                        raise EvalError(
                            "datetime فقط با متن تاریخ مقایسه "
                            "می‌شود")
                    got = parse_text(text)
                    want = got[0] if got else np.nan
                    if serial != serial or want != want:
                        return op == "~="
                    left = to_utc(tz, serial)
                    right = to_utc(tz, want)
                    if dt is lv:
                        return compare(op, left, right)
                    return compare(op, right, left)
                shape, rows = grid_binop(op, lv, rv, cmp_text)
                return bool_rows(shape, rows)
            # datetime +/- duration or numeric days: elapsed
            if op in ("+", "-") and isinstance(
                    other, DurationArray):
                if op == "-" and dt is rv:
                    raise EvalError(
                        "duration منهای datetime معنا ندارد")
                sign = 1.0 if op == "+" else -1.0
                tz = tz_of(dt)

                def shift_dur(x, y):
                    serial, dur = (x, y) if dt is lv else (y, x)
                    if serial != serial or dur != dur:
                        return np.nan
                    if math.isinf(serial) or math.isinf(dur):
                        return serial + sign * dur \
                            if math.isfinite(serial) else serial
                    utc = to_utc(tz, serial) + sign * dur
                    return snap_serial(from_utc(tz, utc))
                _s, rows = grid_binop(op, lv, rv, shift_dur)
                return rewrap_dt(dt, rows)
            if op in ("+", "-") and type(other) is np.ndarray:
                if op == "-" and dt is rv:
                    raise EvalError("عدد منهای datetime معنا ندارد")
                sign = 1.0 if op == "+" else -1.0
                tz = tz_of(dt)

                def shift_num(x, y):
                    serial, num = (x, float(y)) if dt is lv \
                        else (y, float(x))
                    if serial != serial or num != num:
                        return np.nan
                    if math.isinf(serial) or math.isinf(num):
                        return serial + sign * num \
                            if math.isfinite(serial) else serial
                    utc = to_utc(tz, serial) + sign * num
                    return snap_serial(from_utc(tz, utc))
                _s, rows = grid_binop(op, lv, rv, shift_num)
                return rewrap_dt(dt, rows)
            return _orig_typed_binop(op, lv, rv)
        # --- duration operands
        if isinstance(lv, DurationArray) or \
                isinstance(rv, DurationArray):
            dur = lv if isinstance(lv, DurationArray) else rv
            other = rv if dur is lv else lv
            if isinstance(other, DurationArray):
                if op in ("./", ".\\"):
                    def ratio(x, y):
                        num, den = (x, y) if op == "./" else (y, x)
                        if den == 0:
                            if num == 0 or num != num:
                                return np.nan
                            return math.copysign(np.inf, num * den) \
                                if den != 0 else \
                                math.copysign(np.inf, num)
                        return num / den
                    shape, rows = grid_binop(op, lv, rv, ratio)
                    return np.array(rows, dtype=float).reshape(
                        shape) if rows and rows[0] \
                        else np.empty((0, 0))
                out = _orig_typed_binop(op, lv, rv)
                if isinstance(out, DurationArray):
                    return rewrap_dur(lv, out.data)
                return out
            if op == "*" and type(other) is np.ndarray \
                    and other.size > 1 and dur.size > 1:
                return duration_mtimes(dur, other, dur is lv)
            if op in cmp_ops and type(other) is np.ndarray:
                # numeric counts as fixed 24-hour days (D06)
                def cmp_num(x, y):
                    dval, nval = (x, float(y)) if dur is lv \
                        else (float(x), y)
                    if dval != dval or nval != nval:
                        return op == "~="
                    if dur is lv:
                        return compare(op, dval, nval)
                    return compare(op, nval, dval)
                shape, rows = grid_binop(op, lv, rv, cmp_num)
                return bool_rows(shape, rows)
            out = _orig_typed_binop(op, lv, rv)
            if isinstance(out, DurationArray):
                return rewrap_dur(dur, out.data)
            return out
        return _orig_typed_binop(op, lv, rv)

    def duration_mtimes(dur, mat, dur_left):
        a = np.array([[float(x) for x in row]
                      for row in dur.data], dtype=float)
        b = np.asarray(mat, dtype=float)
        if b.ndim != 2 or np.iscomplexobj(mat):
            raise EvalError("mtimes duration ماتریس عددی حقیقی "
                            "می‌خواهد")
        if dur_left:
            if a.shape[1] != b.shape[0]:
                raise EvalError(
                    "ابعاد ضرب ماتریسی duration نمی‌خواند: "
                    f"{a.shape[0]}x{a.shape[1]} در "
                    f"{b.shape[0]}x{b.shape[1]}")
            out = a @ b
        else:
            if b.shape[1] != a.shape[0]:
                raise EvalError(
                    "ابعاد ضرب ماتریسی duration نمی‌خواند: "
                    f"{b.shape[0]}x{b.shape[1]} در "
                    f"{a.shape[0]}x{a.shape[1]}")
            out = b @ a
        return rewrap_dur(dur, out.tolist())

    def cal_mtimes(cal, mat, cal_left):
        b = np.asarray(mat, dtype=float)
        if b.ndim != 2 or np.iscomplexobj(mat):
            raise EvalError("mtimes calendarDuration ماتریس "
                            "عددی حقیقی می‌خواهد")
        months = np.array([[float(x[0]) for x in row]
                           for row in cal.data])
        days = np.array([[float(x[1]) for x in row]
                         for row in cal.data])
        secs = np.array([[float(x[2]) for x in row]
                         for row in cal.data])
        if cal_left:
            if months.shape[1] != b.shape[0]:
                raise EvalError(
                    "ابعاد ضرب ماتریسی calendarDuration "
                    "نمی‌خواند")
            mo, da, se = months @ b, days @ b, secs @ b
        else:
            if b.shape[1] != months.shape[0]:
                raise EvalError(
                    "ابعاد ضرب ماتریسی calendarDuration "
                    "نمی‌خواند")
            mo, da, se = b @ months, b @ days, b @ secs
        if not (np.all(mo == np.round(mo))
                and np.all(da == np.round(da))):
            raise EvalError(
                "ضرب calendarDuration باید ماه و روز را صحیح "
                "نگه دارد")
        rows = [[(int(mo[i, j]), int(da[i, j]), float(se[i, j]))
                 for j in range(mo.shape[1])]
                for i in range(mo.shape[0])]
        return rewrap_cal(cal, rows)

    # -------------------------------------------------- properties
    _orig_field_value = _mr.Interpreter._field_value
    _orig_assign_path = _mr.Interpreter._assign_path
    _orig_grid_iassign = _mr.Interpreter._exec_grid_iassign

    def field_value(self, base, name):
        if isinstance(base, DateTimeArray):
            if name == "TimeZone":
                return tz_name_of(base)
            if name == "Format":
                return base.fmt or "dd-MMM-yyyy HH:mm:ss"
            parts = {"Year": 0, "Month": 1, "Day": 2,
                     "Hour": 3, "Minute": 4, "Second": 5}
            if name in parts:
                idx = parts[name]
                rows = [[np.nan if x != x else
                         float(x) if math.isinf(x) else
                         float(components(x)[idx])
                         for x in row] for row in base.data]
                return np.array(rows, dtype=float).reshape(
                    base.shape) if base.size \
                    else np.empty(base.shape)
            raise EvalError(
                f"datetime ویژگی {name} ندارد؛ Year/Month/Day/"
                "Hour/Minute/Second/Format/TimeZone هست")
        if isinstance(base, DurationArray):
            if name == "Format":
                return getattr(base, "fmt", None) or base.unit
            raise EvalError(
                f"duration ویژگی {name} ندارد؛ فقط Format هست و "
                "days(d)/hours(d) عددش می‌کند")
        if isinstance(base, CalDur):
            if name == "Format":
                return getattr(base, "fmt", None) or "ymdt"
            raise EvalError(
                f"calendarDuration ویژگی {name} ندارد؛ فقط "
                "Format هست")
        return _orig_field_value(self, base, name)

    def assign_path(self, value, steps, val):
        if steps and steps[0][0] == "field" and len(steps) == 1:
            name = steps[0][1]
            if isinstance(value, DateTimeArray):
                return assign_datetime_prop(value, name, val)
            if isinstance(value, DurationArray):
                if name == "Format":
                    fmt = text_of(val)
                    if fmt is None or \
                            not valid_duration_format(fmt.strip()):
                        raise EvalError(
                            "Format duration یکی از y/d/h/m/s/ms "
                            "یا قالب تایمر مثل 'hh:mm:ss' و "
                            "'dd:hh:mm:ss' است (با .SSS اختیاری)")
                    fmt = fmt.strip()
                    unit = fmt if fmt in _DUR_UNITS else value.unit
                    return make_dur([list(r) for r in value.data],
                                    unit, fmt,
                                    ncols=value.shape[1])
                raise EvalError(
                    "روی duration فقط Format نوشته می‌شود")
            if isinstance(value, CalDur):
                if name == "Format":
                    fmt = text_of(val)
                    if fmt is None:
                        raise EvalError("Format رشته باشد")
                    validate_cal_format("calendarDuration",
                                        fmt.strip())
                    return make_cal([list(r) for r in value.data],
                                    value.eom, fmt.strip(),
                                    ncols=value.shape[1])
                raise EvalError(
                    "روی calendarDuration فقط Format نوشته "
                    "می‌شود")
        return _orig_assign_path(self, value, steps, val)

    def assign_datetime_prop(dt, name, val):
        if name == "Format":
            fmt = text_of(val)
            if fmt is None:
                raise EvalError("Format رشته باشد")
            return make_dt([list(r) for r in dt.data], fmt,
                           tz_of(dt), tz_name_of(dt) or None,
                           ncols=dt.shape[1])
        if name == "TimeZone":
            zt = text_of(val)
            if zt is None:
                raise EvalError("TimeZone رشته باشد")
            got = zone_of("datetime", zt)
            new_tz, new_name = got if got else (None, None)
            old_tz = tz_of(dt)
            if old_tz is None or new_tz is None:
                rows = [list(r) for r in dt.data]
            else:
                rows = [[from_utc(new_tz, to_utc(old_tz, x))
                         if math.isfinite(x) else x
                         for x in row] for row in dt.data]
            return make_dt(rows, dt.fmt, new_tz, new_name,
                           ncols=dt.shape[1])
        parts = {"Year": 0, "Month": 1, "Day": 2, "Hour": 3,
                 "Minute": 4, "Second": 5}
        if name in parts:
            g = num_grid("datetime", val)
            if g is None:
                raise EvalError(
                    f"t.{name} آرایهٔ عددی می‌خواهد")
            if g.size != 1 and g.shape != dt.shape:
                raise EvalError(
                    f"ابعاد t.{name} با datetime نمی‌خواند")
            idx = parts[name]
            rows = []
            for i, row in enumerate(dt.data):
                out = []
                for j, x in enumerate(row):
                    new = float(g[0, 0]) if g.size == 1 \
                        else float(g[i, j])
                    if x != x or new != new:
                        out.append(np.nan)
                        continue
                    if math.isinf(new):
                        out.append(new)
                        continue
                    if math.isinf(x):
                        out.append(x)
                        continue
                    comps = list(components(x))
                    comps[idx] = new
                    out.append(component_serial(
                        "datetime", comps))
                rows.append(out)
            return make_dt(rows, dt.fmt, tz_of(dt),
                           tz_name_of(dt) or None,
                           ncols=dt.shape[1])
        raise EvalError(
            f"روی datetime فقط Format و TimeZone و مؤلفه‌ها "
            f"(Year/Month/Day/Hour/Minute/Second) نوشته "
            f"می‌شود، نه {name}")

    def grid_iassign(self, name, existing, argnodes, raw_val):
        # subclass grids (zoned/formatted) fail the core kind
        # check against plain values; run the core assignment
        # on plain copies and rewrap with the attributes (D07)
        kinds = (DateTimeArray, DurationArray, CalDur)
        if not any(isinstance(v, kinds)
                   for v in (existing, raw_val)):
            return _orig_grid_iassign(self, name, existing,
                                      argnodes, raw_val)
        proto = existing if isinstance(existing, kinds) \
            else raw_val

        def plain(v):
            if isinstance(v, DateTimeArray):
                return DateTimeArray([list(r) for r in v.data],
                                     v.fmt, ncols=v.shape[1])
            if isinstance(v, DurationArray):
                return DurationArray([list(r) for r in v.data],
                                     v.unit, ncols=v.shape[1])
            if isinstance(v, CalDur):
                return CalDur([list(r) for r in v.data], v.eom,
                              ncols=v.shape[1])
            return v
        saved = self.env.get(name)
        had = name in self.env
        try:
            if existing is not None:
                self.env[name] = plain(existing)
            _orig_grid_iassign(self, name,
                               plain(existing)
                               if existing is not None else None,
                               argnodes, plain(raw_val))
            out = self.env[name]
        except Exception:
            if had:
                self.env[name] = saved
            else:
                self.env.pop(name, None)
            raise
        if isinstance(proto, DateTimeArray) and \
                isinstance(out, DateTimeArray):
            self.env[name] = make_dt(
                out.data, proto.fmt, tz_of(proto),
                tz_name_of(proto) or None, ncols=out.shape[1])
        elif isinstance(proto, DurationArray) and \
                isinstance(out, DurationArray):
            self.env[name] = make_dur(
                out.data, proto.unit,
                getattr(proto, "fmt", None),
                ncols=out.shape[1])
        elif isinstance(proto, CalDur) and \
                isinstance(out, CalDur):
            self.env[name] = make_cal(
                out.data, proto.eom,
                getattr(proto, "fmt", None),
                ncols=out.shape[1])
        else:
            self.env[name] = out

    # -------------------------------------------------- display
    # format_value is defined in mr.py after extensions load,
    # so its wrap installs lazily on first use (see below)
    _display_state = {}

    def format_value(v):
        if isinstance(v, (DateTimeArray, DurationArray, CalDur)) \
                and v.size:
            rows = grid_texts(v)
            if rows is not None:
                return "\n".join(
                    "    ".join(x if x is not None else
                                 "NaT" if isinstance(
                                     v, DateTimeArray)
                                 else "NaN" for x in row)
                    for row in rows)
        return _display_state["orig"](v)

    def ensure_display_patch():
        if "orig" in _display_state:
            return
        orig = getattr(_mr, "format_value", None)
        if orig is None or orig is format_value:
            return
        _display_state["orig"] = orig

    def install_patches():
        if getattr(_mr, "_compat1109_installed", False):
            return
        _mr._compat1109_installed = True
        _orig_call_named = _mr.Interpreter.call_named

        def call_named(self, name, args, requested=1):
            if name in _wrapped and name not in _active \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                return _wrapped[name](self, list(args))
            return _orig_call_named(self, name, args, requested)

        _mr.Interpreter.call_named = call_named
        _mr._typed_binop = typed_binop
        _mr._datetime_text = lambda num, fmt=None: \
            datetime_text(num, fmt)
        _mr._duration_text = lambda days, unit="d": \
            duration_text(days, unit)
        _mr._cal_text = lambda elem: cal_text(elem)
        _mr.Interpreter._field_value = field_value
        _mr.Interpreter._assign_path = assign_path
        _mr.Interpreter._exec_grid_iassign = grid_iassign
        # D07: growth fill for calendarDuration is the zero
        # element, not the float 0.0 the core grid filler uses
        orig_cal_init = CalDur.__init__

        def cal_init(self, rows, eom=False, ncols=None):
            fixed = [[(0, 0, 0.0) if isinstance(x, (int, float))
                      else x for x in row] for row in rows]
            orig_cal_init(self, fixed, eom, ncols=ncols)
        CalDur.__init__ = cal_init

    def entry(name, fn):
        return (fn, HELP.get(name, name), ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, CAT))

    _handlers = {
        "datetime": datetime_fn,
        "NaT": nat_fn,
        "calendarDuration": calendar_duration_fn,
        "string": string_fn,
        "char": char_fn,
        "cellstr": cellstr_fn,
        "year": part_fn(0),
        "hour": part_fn(3),
        "minute": part_fn(4),
        "second": second_fn,
        "ymd": ymd_fn,
        "hms": hms_fn,
        "isinf": isinf_fn,
        "isnan": isnan_fn,
        "isfinite": isfinite_fn,
        "years": unit_fn("years"),
        "days": unit_fn("days"),
        "hours": unit_fn("hours"),
        "minutes": unit_fn("minutes"),
        "seconds": unit_fn("seconds"),
        "milliseconds": unit_fn("milliseconds"),
        "between": between_fn,
        "caldiff": caldiff_fn,
    }

    def _wrap(name, fn):
        def run(it, a):
            if name in _active:
                pred = _predecessor(name)
                if pred is None:
                    err(name, f"{name} تعریف نشده است")
                return pred(it, list(a))
            _active.add(name)
            try:
                return fn(it, list(a))
            finally:
                _active.discard(name)
        return run

    for _name, _fn in _handlers.items():
        _wrapped[_name] = _wrap(_name, _fn)

    install_patches()

    return {name: entry(name, fn)
            for name, fn in _wrapped.items()}
