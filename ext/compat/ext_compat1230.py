# -*- coding: utf-8 -*-
"""گام ۱۲۳۰ — بستن رده‌های آمار توصیفی fuzz1224 (لاین ۱ سازگاری).

شاهد پیش از اصلاح (همان اسکریپت fuzz/fuzz1224.py، بذر
12241224، روی همین ماشین): ۱٬۵۳۶ مورد، ۵٬۲۸۹ عنصر، ۱۵۶
ناهمخوانی در پنج ردهٔ D01 تا D05 (۳۰ و ۳۰ و ۳۶ و ۳۰ و ۳۰).
mr.py دست نخورد؛ هر تابع موجود به پیاده‌سازی پیشین خود
تفویض می‌شود و فقط نقطهٔ نقص اصلاح می‌گردد. معناشناسی از
مستندات رسمی متلب است؛ اکتاو ۸٫۴ روی این ماشین بستهٔ آمار
ندارد (nanmean در آن نصب نیست) و برای این رده‌ها مرجع
زنده‌ای نیست.

- D01: صورت [M,I] = max(A,[],'all','linear') و min و صورت
  vecdim با 'linear' پذیرفته می‌شود و I اندیس خطی ستون‌محور
  است. اصلاح گام ۱۵۱۰: پیش‌فرض نخست این‌که 'linear' با dim
  اسکالر خطاست غلط بود؛ سند رسمی متلب مثال
  [M,I] = max(A,[],2,"linear") را دارد و برای vecdim جزئی
  نیز I به‌ازای هر برش اندیس خطی همان برش است، نه یک اندیس
  سراسری. از گام ۱۵۱۰ هسته (mr.py) خودش 'linear' را در همهٔ
  صورت‌ها حساب می‌کند و این لایه فقط تفویض می‌کند.
- D02: آرگومان outtype در sum و prod و cumsum (و cumprod،
  همان صورت مستند) پذیرفته می‌شود: 'double' خروجی را
  double می‌کند، 'native' کلاس ورودی را نگه می‌دارد (عدد
  صحیح با اشباع روی نتیجهٔ نهایی) و 'default' برای ورودی
  single همان single و در غیر این صورت double است. بدون
  outtype رفتار پیشین دست‌نخورده می‌ماند. محدودیت صریح:
  اشباع گام‌به‌گام حین انباشت در حالت native عدد صحیح و
  گردکردن انباشت single بازتولید نمی‌شود؛ محاسبه با هسته
  و تبدیل روی نتیجه است.
- D03: خانوادهٔ nan* جعبه‌ابزار آمار افزوده شد: nanmean و
  nanmedian و nanstd و nanvar و nansum و nanmin و nanmax و
  nanquantile و nancov. همه NaN را حذف می‌کنند؛ به‌جز
  nancov به تابع اصلی متناظر با 'omitnan' تفویض می‌شوند تا
  معناشناسی بعد و vecdim و 'all' و اندیس همان هسته بماند.
  nanstd و nanvar صورت (X,w) و (X,w,dim) دارند و nanmin و
  nanmax صورت دوآرایه‌ای و [y,i] نیز. nancov سطرهای
  دارای NaN را حذف می‌کند (حذف سطری، نه زوجی) و nancov(X,Y)
  جفت‌های دارای NaN را.
- D04: tiedrank افزوده شد: رتبهٔ میانگین گره‌ها، پیش‌فرض
  روی نخستین بعد ناتک‌عضوی (ماتریس ستون‌به‌ستون) و صورت
  tiedrank(x,dim). NaN رتبهٔ NaN می‌گیرد و در رتبه‌بندی
  دیگران شمرده نمی‌شود. ورودی مختلط خطاست.
- D05: 'omitmissing' در mean و median و std و var و sum و
  prod پذیرفته می‌شود و برای ورودی عددی هم‌معنای
  'omitnan' است. به توابع دیگر گسترش داده نشد، چون فازر
  فقط همین شش را سنجیده است.

وابستگی تازه‌ای نیست.
"""
import mr as _mr


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(v):
        a = H["as_array"](v)
        if isinstance(a, np.ndarray) and a.dtype.kind in "biufc":
            return a
        return None

    def help_plus(name, note):
        base = ORIG_HELP.get(name, name)
        return base + "\n" + note

    # ------------------------------------------------ D05 helper
    def omitmissing_to_omitnan(a):
        out = list(a)
        changed = False
        for i in range(1, len(out)):
            if text_of(out[i]) == "omitmissing":
                out[i] = "omitnan"
                changed = True
        return out, changed

    # ------------------------------------------------ D01 max/min
    def minmax1230(name):
        # غلام step1510: core _minmax_builtin now owns the
        # documented 'linear' index for scalar dim, vecdim
        # (per-slice) and 'all'; this wrapper only delegates,
        # it no longer rejects scalar-dim 'linear' or
        # recomputes a single global index for partial
        # vecdim (both were wrong against the MathWorks
        # reference, e.g. [M,I] = max(A,[],2,"linear")).
        def run(it, a):
            return ORIG[name](it, list(a))
        return run

    # ------------------------------------------------ D02 + D05
    def cast_outtype(name, a0, out, outtype):
        if not isinstance(out, np.ndarray) \
                or out.dtype.kind not in "biufc":
            return out
        A = numeric(a0)
        in_dtype = A.dtype if A is not None else None
        complex_out = np.iscomplexobj(out) or (
            in_dtype is not None and in_dtype.kind == "c")
        if outtype == "double":
            target = np.complex128 if complex_out else np.float64
        elif outtype == "native":
            if in_dtype is not None and in_dtype.kind in "iufc":
                target = in_dtype
            else:
                # logical/char input: double, as documented.
                target = np.complex128 if complex_out \
                    else np.float64
        else:  # default
            if in_dtype is not None and in_dtype == np.float32:
                target = np.float32
            elif in_dtype is not None \
                    and in_dtype == np.complex64:
                target = np.complex64
            else:
                target = np.complex128 if complex_out \
                    else np.float64
        if np.dtype(target).kind in "iu":
            info = np.iinfo(target)
            out = np.clip(np.rint(out.astype(np.float64)),
                          info.min, info.max)
        return out.astype(target)

    def reduce1230(name, allow_outtype):
        def run(it, a):
            args, _ = omitmissing_to_omitnan(a)
            outtype = None
            if allow_outtype:
                hits = [i for i in range(1, len(args))
                        if text_of(args[i]) in
                        ("double", "native", "default")]
                if len(hits) > 1:
                    err(name, "outtype فقط یک بار می‌آید")
                if hits:
                    outtype = text_of(args[hits[0]])
                    args = [v for i, v in enumerate(args)
                            if i != hits[0]]
            out = ORIG[name](it, args)
            if outtype is not None:
                out = cast_outtype(name, a[0], out, outtype)
            return out
        return run

    # ------------------------------------------------ D03 nan*
    def check_dim_args(name, rest):
        if len(rest) > 1:
            err(name, "فقط یک آرگومان dim یا 'all' می‌گیرد")
        if rest:
            v = rest[0]
            if text_of(v) == "all":
                return
            d = numeric(v)
            if d is None or d.size == 0 \
                    or not np.all(np.isfinite(d.real)) \
                    or not np.all(d.real == np.rint(d.real)) \
                    or np.any(d.real < 1):
                err(name, "dim بردار عددهای صحیح مثبت یا "
                          "'all' است")

    def nan_reduce(name, base):
        def run(it, a):
            if not 1 <= len(a) <= 2:
                err(name, f"صورت: y = {name}(X) یا "
                          f"y = {name}(X,dim)")
            check_dim_args(name, list(a[1:]))
            return _mr.BUILTINS[base](
                it, [a[0], *a[1:], "omitnan"])
        return run

    def nan_stdvar(name, base):
        def run(it, a):
            if not 1 <= len(a) <= 3:
                err(name, f"صورت: y = {name}(X) یا "
                          f"y = {name}(X,w) یا "
                          f"y = {name}(X,w,dim)")
            w = a[1] if len(a) >= 2 else np.array([[0.0]])
            check_dim_args(name, list(a[2:]))
            return _mr.BUILTINS[base](
                it, [a[0], w, *a[2:], "omitnan"])
        return run

    def nan_minmax(name, base):
        def run(it, a):
            if not 1 <= len(a) <= 3:
                err(name, f"صورت: y = {name}(X) یا "
                          f"y = {name}(X,dim) یا "
                          f"y = {name}(X,Y)")
            if len(a) == 2:
                second = numeric(a[1])
                X = numeric(a[0])
                # A non-scalar second array (or one shaped
                # like X) is the elementwise two-array form;
                # a scalar is dim.
                if second is not None and second.size > 1:
                    return _mr.BUILTINS[base](
                        it, [a[0], a[1], "omitnan"])
                check_dim_args(name, [a[1]])
                return _mr.BUILTINS[base](
                    it, [a[0], np.zeros((0, 0)), a[1],
                         "omitnan"])
            if len(a) == 3:
                second = numeric(a[1])
                if second is None or second.size != 0:
                    err(name, f"صورت سه‌ورودی: "
                              f"y = {name}(X,[],dim)")
                check_dim_args(name, [a[2]])
                return _mr.BUILTINS[base](
                    it, [a[0], a[1], a[2], "omitnan"])
            return _mr.BUILTINS[base](
                it, [a[0], np.zeros((0, 0)), "omitnan"])
        return run

    def nanquantile1230(it, a):
        if not 2 <= len(a) <= 3:
            err("nanquantile",
                "صورت: y = nanquantile(X,p) یا "
                "y = nanquantile(X,p,dim)")
        check_dim_args("nanquantile", list(a[2:]))
        # Core quantile already omits NaN (fuzz1224 S04).
        return _mr.BUILTINS["quantile"](it, list(a))

    def nancov1230(it, a):
        if not 1 <= len(a) <= 2:
            err("nancov", "صورت: C = nancov(X) یا "
                          "C = nancov(X,Y)")
        X = numeric(a[0])
        if X is None:
            err("nancov", "X عددی است")
        if len(a) == 2:
            Y = numeric(a[1])
            if Y is None or min(X.shape) != 1 \
                    or min(Y.shape) != 1 \
                    or X.size != Y.size:
                err("nancov", "در صورت دوورودی X و Y بردار "
                              "هم‌اندازه‌اند")
            M = np.column_stack([X.ravel(), Y.ravel()])
        elif min(X.shape) == 1:
            M = X.reshape(-1, 1)
        else:
            M = X
        if np.iscomplexobj(M):
            bad = np.isnan(M.real) | np.isnan(M.imag)
        elif M.dtype.kind == "f":
            bad = np.isnan(M)
        else:
            bad = np.zeros(M.shape, dtype=bool)
        M = M[~np.any(bad, axis=1)].astype(
            np.complex128 if np.iscomplexobj(M) else np.float64)
        p = M.shape[1]
        if M.shape[0] == 0:
            return np.full((p, p), np.nan)
        if M.shape[0] == 1:
            return np.zeros((p, p))
        C = np.cov(M, rowvar=False, ddof=1)
        return np.atleast_2d(C)

    # ------------------------------------------------ D04 tiedrank
    def tiedrank1230(it, a):
        if not 1 <= len(a) <= 2:
            err("tiedrank", "صورت: r = tiedrank(x) یا "
                            "r = tiedrank(x,dim)")
        X = numeric(a[0])
        if X is None:
            err("tiedrank", "x عددی است")
        if np.iscomplexobj(X):
            err("tiedrank", "x حقیقی است")
        X = X.astype(np.float64)
        if len(a) == 2:
            d = numeric(a[1])
            if d is None or d.size != 1 \
                    or d.ravel()[0] != int(d.ravel()[0]) \
                    or d.ravel()[0] < 1:
                err("tiedrank", "dim عدد صحیح مثبت است")
            dim = int(d.ravel()[0])
        else:
            dim = 1 if X.shape[0] > 1 else 2
        if X.size == 0:
            return X.copy()
        if dim > 2:
            out = np.ones(X.shape)
            out[np.isnan(X)] = np.nan
            return out
        axis = dim - 1
        moved = np.moveaxis(X, axis, 0)
        flat = moved.reshape(moved.shape[0], -1)
        ranked = np.empty_like(flat)
        for j in range(flat.shape[1]):
            v = flat[:, j]
            r = np.full(v.shape, np.nan)
            ok = ~np.isnan(v)
            if np.any(ok):
                vals, inverse, counts = np.unique(
                    v[ok], return_inverse=True,
                    return_counts=True)
                ends = np.cumsum(counts)
                starts = ends - counts
                # Average rank of a tie group occupying
                # ranks starts+1 .. ends.
                avg = starts + (counts + 1) / 2.0
                r[ok] = avg[inverse]
            ranked[:, j] = r
        return np.moveaxis(
            ranked.reshape(moved.shape), 0, axis)

    CAT_STAT = "آمار و احتمال"
    entries = {}
    for name in ("max", "min"):
        entries[name] = (
            minmax1230(name),
            help_plus(name, "صورت [M,I] = " + name +
                      "(A,[],dim,'linear') اندیس خطی "
                      "ستون‌محور M را در I می‌دهد؛ با vecdim "
                      "و 'all' نیز 'linear' می‌آید."),
            ORIG_ARITY.get(name, (-1, 2)),
            "ماتریس و عدد")
    for name in ("sum", "prod", "cumsum", "cumprod"):
        entries[name] = (
            reduce1230(name, allow_outtype=True),
            help_plus(name, "آرگومان outtype ('double' یا "
                      "'native' یا 'default') پس از dim یا "
                      "'all' کلاس خروجی را تعیین می‌کند و "
                      "'omitmissing' هم‌معنای 'omitnan' است."),
            ORIG_ARITY.get(name, (-1, 1)),
            "ماتریس و عدد")
    for name in ("mean", "median", "std", "var"):
        entries[name] = (
            reduce1230(name, allow_outtype=False),
            help_plus(name, "گزینهٔ 'omitmissing' نیز "
                      "پذیرفته می‌شود و برای ورودی عددی "
                      "هم‌معنای 'omitnan' است."),
            ORIG_ARITY.get(name, (-1, 1)),
            CAT_STAT if name != "mean" else "ماتریس و عدد")

    nan_help = {
        "nanmean": ("y = nanmean(X)  یا  y = nanmean(X,dim)\n"
                    "میانگین با حذف NaN؛ dim یا 'all' بعد "
                    "کاهش است.\nمثال: y = nanmean([1 NaN 3])",
                    nan_reduce("nanmean", "mean"), 1),
        "nanmedian": ("y = nanmedian(X)  یا  "
                      "y = nanmedian(X,dim)\n"
                      "میانه با حذف NaN.\n"
                      "مثال: y = nanmedian([1 NaN 3])",
                      nan_reduce("nanmedian", "median"), 1),
        "nansum": ("y = nansum(X)  یا  y = nansum(X,dim)\n"
                   "مجموع با حذف NaN؛ همه NaN باشد صفر است.\n"
                   "مثال: y = nansum([1 NaN 3])",
                   nan_reduce("nansum", "sum"), 1),
        "nanstd": ("y = nanstd(X)  یا  y = nanstd(X,w)  یا  "
                   "y = nanstd(X,w,dim)\n"
                   "انحراف معیار با حذف NaN؛ w پرچم "
                   "نرمال‌سازی یا بردار وزن است.\n"
                   "مثال: y = nanstd([1 NaN 3])",
                   nan_stdvar("nanstd", "std"), 1),
        "nanvar": ("y = nanvar(X)  یا  y = nanvar(X,w)  یا  "
                   "y = nanvar(X,w,dim)\n"
                   "واریانس با حذف NaN؛ w پرچم نرمال‌سازی "
                   "یا بردار وزن است.\n"
                   "مثال: y = nanvar([1 NaN 3])",
                   nan_stdvar("nanvar", "var"), 1),
        "nanmin": ("y = nanmin(X)  یا  y = nanmin(X,dim)  یا  "
                   "[y,i] = nanmin(X,dim)  یا  y = nanmin(X,Y)\n"
                   "کمینه با حذف NaN؛ در صورت دوآرایه‌ای "
                   "عنصرعنصر و NaN یک سو با مقدار سوی دیگر "
                   "جایگزین می‌شود.\n"
                   "مثال: y = nanmin([1 NaN 3])",
                   nan_minmax("nanmin", "min"), 2),
        "nanmax": ("y = nanmax(X)  یا  y = nanmax(X,dim)  یا  "
                   "[y,i] = nanmax(X,dim)  یا  y = nanmax(X,Y)\n"
                   "بیشینه با حذف NaN؛ در صورت دوآرایه‌ای "
                   "عنصرعنصر و NaN یک سو با مقدار سوی دیگر "
                   "جایگزین می‌شود.\n"
                   "مثال: y = nanmax([1 NaN 3])",
                   nan_minmax("nanmax", "max"), 2),
        "nanquantile": ("y = nanquantile(X,p)  یا  "
                        "y = nanquantile(X,p,dim)\n"
                        "چندک p با حذف NaN، همان قرارداد "
                        "quantile.\n"
                        "مثال: y = nanquantile([1 NaN 3],0.5)",
                        nanquantile1230, 1),
        "nancov": ("C = nancov(X)  یا  C = nancov(X,Y)\n"
                   "ماتریس کوواریانس پس از حذف سطرهای دارای "
                   "NaN؛ ستون‌های X متغیرها و سطرها مشاهده‌ها "
                   "هستند و در صورت دوورودی جفت‌های دارای "
                   "NaN حذف می‌شوند.\n"
                   "مثال: C = nancov([1 2; NaN 3; 4 5])",
                   nancov1230, 1),
        "tiedrank": ("r = tiedrank(x)  یا  r = tiedrank(x,dim)\n"
                     "رتبهٔ هر مقدار با رتبهٔ میانگین برای "
                     "گره‌ها؛ ماتریس ستون‌به‌ستون رتبه می‌گیرد "
                     "و NaN رتبهٔ NaN می‌گیرد.\n"
                     "مثال: r = tiedrank([10 20 20 30])",
                     tiedrank1230, 1),
    }
    for name, (help_text, fn, nout) in nan_help.items():
        entries[name] = (fn, help_text, (-1, nout), CAT_STAT)
    return entries
