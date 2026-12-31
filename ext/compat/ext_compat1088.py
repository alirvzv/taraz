# -*- coding: utf-8 -*-
"""گام ۱۰۸۸ — موتور قالب sprintf/fprintf: بستن D02 تا D06 و
D16 و D19 فازینگ ۱۰۸۳ (لاین ۱ سازگاری، ۲۰۲۶-۱۲-۳۰).
mr.py دست نخورد (لاین ۳ این اجرا مالک آن است)؛ اصلاح به‌صورت
override در این فایل است و قالب‌بندی تک‌مشخصه همچنان به
mr._format_one هسته واگذار می‌شود، مگر همان‌جا که نقص است.

شاهد پیش از اصلاح (همان اسکریپت fuzz/fuzz1083.py، بذر
10831083، روی همین ماشین): اوراکل Octave روی این ماشین نیست
و بخش ۸۰۰ موردی‌اش رد شد؛ ۲۸۸ مورد ساخت‌یافته، ۶۶
ناهمخوانی. سنگین‌ترین D06 بود: sprintf('%%d',5) بیش از
۸ ثانیه آویزان می‌ماند. علت در هسته: specs با
_SPEC_RE.findall روی کل قالب گرفته می‌شود و در '%%d' از
نویسهٔ دوم '%d' خیالی می‌بیند، ولی حلقهٔ اصلی '%%' را
حرفی می‌خواند و هیچ مقداری مصرف نمی‌کند؛ شرط بازیافت
(pos < len(values)) هرگز برآورده نمی‌شود و حلقه بی‌پایان
'%' می‌افزاید. همین برای '100%% done' با آرگومان اضافه
('% d' خیالی با پرچم فاصله).

قرارداد مستند MATLAB که این‌جا پیاده شده است:
- D06: قالب نخست توکن‌بندی می‌شود ('%%' حرفی، گریزهای
  \\n \\t \\r \\\\ \\%) و فقط مشخصه‌های مصرف‌کننده شمرده
  می‌شوند. قالب بی‌مشخصهٔ مصرف‌کننده یک بار چاپ می‌شود و
  آرگومان اضافه نادیده گرفته می‌شود: sprintf('%%d',5) =
  '%d' و sprintf('100%% done',5) = '100% done'. هر گذر
  بازیافت نیز اگر چیزی مصرف نکرد متوقف می‌شود، پس آویزان
  از این مسیر ساختاری ناممکن است.
- D05: بازیافت ناقص پایانی قالب جزئی را چاپ و در مشخصهٔ
  بی‌مقدار متوقف می‌شود: sprintf('%d %d\\n',[1 2 3]) =
  '1 2\\n3 ' و sprintf('%d',[]) = '' و sprintf('%d %s',1)
  = '1 '. اما sprintf('%d') بی‌هیچ آرگومان همچنان خطای
  «ورودی کم» هسته است (تست هسته نگه داشته شد).
- D04: بردار نویسه عنصرعنصر مصرف می‌شود، مگر زیر %s که
  یکجا می‌نشیند: sprintf('%c','abc') = 'abc' و
  sprintf('%d ','ABC') = '65 66 67 ' و sprintf('%c|','xy')
  = 'x|y|'. رشتهٔ تهی عنصری ندارد و چون [] رفتار می‌کند.
- D02: تبدیل صحیح ناسازگار با داده با %e بازنویسی می‌شود
  (سند MathWorks): مقدار کسری زیر %d/%i/%u/%o/%x/%X،
  مقدار منفی زیر %u/%o/%x/%X و قدرمطلق فراتر از flintmax
  (2^53) زیر هر تبدیل صحیح. دقت مشخصه اگر داده شده باشد
  به %e می‌رود، وگرنه ۶. مقدار نامتناهی 'Inf'/'-Inf'/
  'NaN' است. پیچش ۳۲بیتی هسته برای مقدار مثبت بزرگ
  دست نخورد (در فازینگ سنجیده نشده بود).
- D03: زیرگونه‌های %b و %t پیش از تبدیل‌های صحیح
  d/i/o/u/x/X: %b بیت‌های double و %t بیت‌های single را
  چون عدد صحیح می‌خواند: sprintf('%bx',1.5) =
  '3ff8000000000000' و sprintf('%tx',1.5) = '3fc00000' و
  %bu/%tu دهدهی بی‌علامت و %bd/%td دهدهی علامت‌دار
  (مکمل دو) و %bo/%to هشت‌هشتی است. زیرگونه پیش از
  تبدیل شناور یا %s/%c خطای قالب نامعتبر است.
- D19: پرچم 0 هرگاه دقت برای تبدیل صحیح داده شده باشد
  نادیده گرفته می‌شود (قاعدهٔ C و سند MATLAB):
  sprintf('%010.1o',36268) = '     106654'. عددهای
  فازینگ ۱۰۸۳ (اوراکل Octave به ثبت لاین ۲) یک ظرافت
  دیگر هم دارند: هرگاه نویسهٔ علامت چاپ نشود، خروجی یک
  نویسه از پهنا بلندتر است ('%010.1o' یازده نویسه و
  '%#08.4X' نه نویسه)، ولی با علامت چاپ‌شده دقیقاً
  به‌پهناست ('%0+11.2d' از ‎-230 یازده و '% 08.6i' از
  206 هشت نویسه). همین قاعدهٔ سنجیده پیاده شد؛ سازوکار
  درونی‌اش حدس است و برچسب خورده.
- D16: خروجی fprintf شمار بایت‌های نوشته‌شده است، نه
  نویسه: fprintf(fid,'سلام') = 8. رفتار صفحه و فایل و
  شناسهٔ فایل عین هسته است؛ D01 (خط‌جدید صفحه) این‌جا
  بسته نشد و سنجاقش می‌ماند.

گام ۱۳۳۵ (لاین ۱، پیکره): پهنا و دقت ستاره‌ای مستند
(%*d و %.*f و %*.*f) به هر دو موتور این فایل و هستهٔ
mr.py افزوده شد؛ پهنا و دقت از فهرست ورودی پیش از مقدار
گرفته می‌شوند و در بازیافت روی آرایه جفت و سه‌تایی‌اند،
پهنای منفی چپ‌چین می‌کند و دقت منفی پیش‌فرض است. نقطهٔ
بی‌رقم (%.f) نیز دقت صفر است، نه شش. شاهد:
samples/external/ie/production_report_dynamic_format.m و
tests/compat/test_compat1335.py.

محدودیت صادقانه: mr._sprintf هسته برای فراخوان‌های درونی
(num2str با قالب، پیام خطا) سر جایش است و قالب '%%d' با
آرگومان از آن مسیر هنوز می‌تواند آویزان شود؛ بستن آن
اصلاح خود mr.py می‌خواهد و با مالک آن فایل است. شناسهٔ
ترتیبی (%2$s) چون هسته یک گذر است و مقدار نویسه‌ای را
یکجا می‌گیرد. وابستگی تازه‌ای نیست.
"""
import math
import re
import struct

_SPEC_RE = re.compile(
    r"%(?:(\d+)\$)?([-+ 0#]*)(\d*|\*)(?:\.(\d*|\*))?([bt])?"
    r"([diouxXeEfFgGcs])")
_ESCAPES = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\",
            "%": "%"}
_FLINTMAX = float(2 ** 53)
_MISSING = object()


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    scalar = H["scalar"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    TableArray = H["TableArray"]
    DateTimeArray = H["DateTimeArray"]
    DurationArray = H["DurationArray"]
    core_format_one = _mr._format_one
    CAT = "رشته و چاپ"

    def flatten(args):
        # عین پهن‌کردن هسته در mr._sprintf: ترتیب ستونی،
        # سلول‌رشته باز می‌شود، رشتهٔ نویسه‌ای یک مقدار
        # می‌ماند تا جریان مصرف عنصرعنصرش کند.
        values = []
        for a in args:
            if isinstance(a, _mr.CharArray):
                # Step 1341 (fuzz1320 D17): %s consumes each
                # row of a char matrix, padding trimmed.
                values.extend(row.rstrip() for row in a.rows)
            elif isinstance(a, str):
                values.append(a)
            elif isinstance(a, StringArray):
                values.extend(a.flat_column_major())
            elif isinstance(a, (DateTimeArray, DurationArray)):
                values.extend(
                    _mr._datetime_text(x, a.fmt)
                    if isinstance(a, DateTimeArray)
                    else _mr._duration_text(x, a.unit)
                    for x in a.flat_column_major())
            elif isinstance(a, TableArray):
                raise EvalError(
                    "sprintf: جدول قالب نمی‌گیرد؛ ستون را بده")
            elif isinstance(a, CellArray):
                for v in a.flat_column_major():
                    if isinstance(v, str):
                        values.append(v)
                    else:
                        values.extend(
                            np.array([[float(x)]])
                            for x in as_array(v).ravel(order="F"))
            else:
                values.extend(
                    np.array([[float(v)]])
                    for v in as_array(a).ravel(order="F"))
        return values

    def tokenize(fmt):
        tokens = []
        lit = []
        i = 0
        while i < len(fmt):
            ch = fmt[i]
            if ch == "\\" and i + 1 < len(fmt) \
                    and fmt[i + 1] in _ESCAPES:
                lit.append(_ESCAPES[fmt[i + 1]])
                i += 2
                continue
            if ch == "%":
                if fmt[i + 1:i + 2] == "%":
                    lit.append("%")
                    i += 2
                    continue
                m = _SPEC_RE.match(fmt, i)
                if not m or (m.group(5)
                             and m.group(6) not in "diouxX"):
                    raise EvalError(
                        "sprintf: قالب نامعتبر در "
                        f"{fmt[i:i + 4]!r}")
                if lit:
                    tokens.append(("lit", "".join(lit)))
                    lit = []
                tokens.append(("spec", m.groups()))
                i = m.end()
                continue
            lit.append(ch)
            i += 1
        if lit:
            tokens.append(("lit", "".join(lit)))
        return tokens

    def format_one(spec, value):
        ident, flags, width, prec, subtype, conv = spec
        if prec == "":
            # step 1335: a period with no digits is
            # precision zero ('%.f' of pi is '3').
            prec = "0"
            spec = (ident, flags, width, prec, subtype, conv)
        if subtype:
            return format_subtype(spec, value)
        if conv in "diouxX":
            x = numeric_of(value)
            if prec is not None and "0" in flags:
                # D19: پرچم 0 با دقت در تبدیل صحیح بی‌اثر است؛
                # و بی‌نویسهٔ علامت، خروجی سنجیدهٔ فازینگ
                # ۱۰۸۳ یک نویسه از پهنا بلندتر است.
                flags = flags.replace("0", "")
                sign = conv in "di" and x is not None and (
                    x < 0 or "+" in flags or " " in flags)
                if not sign and width:
                    width = str(int(width) + 1)
            if x is not None and (
                    not math.isfinite(x)
                    or x != int(x)
                    or (conv in "uoxX" and x < 0)
                    or abs(x) > _FLINTMAX):
                return format_override(flags, width, prec, x)
            spec = (ident, flags, width, prec, conv)
            return core_format_one(spec, value)
        return core_format_one(
            (ident, flags, width, prec, conv), value)

    def numeric_of(value):
        if isinstance(value, str):
            return float(ord(value)) if len(value) == 1 else None
        if value is None:
            return None
        return scalar(value)

    def format_override(flags, width, prec, x):
        # D02: بازنویسی با %e؛ نامتناهی چون هسته در تبدیل
        # شناور نوشته می‌شود و پرچم 0 آن را صفرپوش نمی‌کند.
        if not math.isfinite(x):
            core = "NaN" if math.isnan(x) else \
                "Inf" if x > 0 else "-Inf"
            if core == "Inf" and "+" in flags:
                core = "+" + core
            elif core == "Inf" and " " in flags:
                core = " " + core
            pad = max(0, int(width or 0) - len(core))
            return core + " " * pad if "-" in flags \
                else " " * pad + core
        fmt = "%" + flags + width + "." + (prec or "6") + "e"
        return fmt % x

    def format_subtype(spec, value):
        # D03: %b بیت double و %t بیت single چون عدد صحیح.
        _ident, flags, width, prec, subtype, conv = spec
        x = numeric_of(value)
        if x is None:
            raise EvalError(
                "sprintf: زیرگونهٔ %b/%t عدد می‌خواهد")
        if subtype == "b":
            bits = struct.unpack(
                ">Q", struct.pack(">d", x))[0]
            size = 64
        else:
            bits = struct.unpack(
                ">I", struct.pack(">f", x))[0]
            size = 32
        if conv in "di" and bits >= 2 ** (size - 1):
            n = bits - 2 ** size
        else:
            n = bits
        if prec is not None and "0" in flags:
            flags = flags.replace("0", "")
            sign = conv in "di" and (
                n < 0 or "+" in flags or " " in flags)
            if not sign and width:
                width = str(int(width) + 1)
        fmt = "%" + flags + width + \
            ("." + prec if prec else "") + conv
        return fmt % n

    def sprintf_engine(fmt, args):
        fmt = text_of(fmt)
        if fmt is None:
            raise EvalError("sprintf: قالب باید رشته باشد")
        tokens = tokenize(fmt)
        specs = [t for t in tokens if t[0] == "spec"]
        values = flatten(args)
        if not specs:
            # D06: هیچ مصرف‌کننده‌ای نیست؛ یک گذر و آرگومان
            # اضافه نادیده، هرچه باشد.
            return "".join(t[1] for t in tokens)
        if any(t[1][0] for t in specs):
            # شناسهٔ ترتیبی: یک گذر، چون هسته.
            out = []
            for kind, tok in tokens:
                if kind == "lit":
                    out.append(tok)
                    continue
                if "*" in (tok[2], tok[3]):
                    raise EvalError(
                        "sprintf: قالب نامعتبر است")
                idx = int(tok[0]) - 1 if tok[0] else None
                if idx is None or idx < 0 or idx >= len(values):
                    raise EvalError(
                        "sprintf: شناسهٔ ترتیبی بیرون از "
                        "ورودی‌هاست")
                out.append(format_one(tok, values[idx]))
            return "".join(out)
        if not args:
            raise EvalError("sprintf: برای قالب ورودی کم است")
        out = []
        pos = 0          # نمایهٔ مقدار جاری
        off = 0          # جابه‌جایی درون بردار نویسه‌ای جاری

        def take(conv):
            nonlocal pos, off
            while pos < len(values):
                v = values[pos]
                if isinstance(v, str) and conv != "s":
                    if off >= len(v):
                        pos += 1
                        off = 0
                        continue
                    ch = v[off]
                    off += 1
                    if off >= len(v):
                        pos += 1
                        off = 0
                    return ch
                pos += 1
                off = 0
                return v
            return _MISSING

        # گذر نخست همیشه هست (آرگومان داده شده ولی شاید
        # تهی باشد) و در مشخصهٔ بی‌مقدار بریده می‌شود (D05)؛
        # گذرهای بعد تا وقتی مقداری مانده است.
        first = True
        while first or pos < len(values):
            first = False
            consumed = False
            for kind, tok in tokens:
                if kind == "lit":
                    out.append(tok)
                    continue
                # step 1335: documented asterisk width /
                # precision -- %*d, %.*f and %*.*f take the
                # width and/or precision from the argument
                # list before the value, as pairs/triplets
                # when recycling over an array. A negative
                # width left-justifies; a negative precision
                # is the default. A missing star or value
                # ends a partial recycle (D05) as before.
                ident, flags, width, prec, subtype, conv = tok
                for star in ("width", "prec"):
                    if (width if star == "width"
                            else prec) != "*":
                        continue
                    raw = take("d")
                    if raw is _MISSING:
                        return "".join(out)
                    consumed = True
                    x = numeric_of(raw)
                    if x is None or not math.isfinite(x):
                        raise EvalError(
                            "sprintf: پهنا و دقت * عدد "
                            "متناهی می‌خواهد")
                    if star == "width":
                        if x < 0 and "-" not in flags:
                            flags += "-"
                        width = str(abs(int(x)))
                    else:
                        prec = None if x < 0 else str(int(x))
                tok = (ident, flags, width, prec, subtype,
                       conv)
                v = take(tok[5])
                if v is _MISSING:
                    return "".join(out)
                consumed = True
                out.append(format_one(tok, v))
            if not consumed:
                break
        return "".join(out)

    def sprintf1088(it, a):
        if not a:
            raise EvalError("sprintf: قالب می‌خواهد")
        return sprintf_engine(a[0], a[1:])

    def fprintf1088(it, a):
        # عین mr._fprintf هسته، با موتور تازه و شمار بایت
        # (D16) به‌جای شمار نویسه.
        if not a:
            raise EvalError("fprintf: قالب می‌خواهد")
        if text_of(a[0]) is None:
            fid = int(scalar(a[0]))
            if len(a) < 2:
                raise EvalError(
                    "fprintf: fprintf(fid, '...\\n')")
            text = sprintf_engine(a[1], a[2:])
            if fid in (1, 2):
                lines = text.split("\n")
                if lines and lines[-1] == "":
                    lines.pop()
                it.output.extend(lines if lines else [""])
            elif fid in it._files:
                it._files[fid].write(text.encode("utf-8"))
                it._files[fid].flush()
            else:
                raise EvalError(
                    f"fprintf: شناسهٔ فایل {fid} باز نیست")
            return np.array(
                [[float(len(text.encode("utf-8")))]])
        text = sprintf_engine(a[0], a[1:])
        lines = text.split("\n")
        if lines and lines[-1] == "":
            lines.pop()
        it.output.extend(lines if lines else [""])
        return np.array([[float(len(text.encode("utf-8")))]])

    return {
        "sprintf": (
            sprintf1088,
            "s = sprintf(fmt, ...)\n"
            "رشته را با قالب می‌سازد و برمی‌گرداند: %d %f %g "
            "%e %s %c و %%، زیرگونه‌های %bx/%tx، پهنا و پرچم "
            "مثل %05d و %-4s، پهنا و دقت ستاره‌ای %*.*f از "
            "ورودی‌ها، و \\n برای سطر تازه. قالب روی "
            "بردار تکرار می‌شود و بردار نویسه عنصرعنصر مصرف "
            "می‌گردد؛ تبدیل صحیح ناسازگار با داده با %e "
            "بازنویسی می‌شود.\n"
            "مثال: s = sprintf('Q = %.1f', 707.107)",
            (-1, 1), CAT),
        "fprintf": (
            fprintf1088,
            "n = fprintf(fmt, ...)\n"
            "مثل sprintf ولی چاپ می‌کند؛ خروجی‌اش شمار "
            "بایت‌های چاپ‌شده است. fprintf(fid, fmt, ...) در "
            "فایل می‌نویسد.\n"
            "مثال: fprintf('x = %d\\n', 42)",
            (-1, 1), CAT),
    }
