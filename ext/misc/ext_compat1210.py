# -*- coding: utf-8 -*-
"""گام ۱۲۱۰ — بستن دو ردهٔ نقص اسپارس فازینگ ۱۲۰۵ (لاین ۱).

شاهد پیش از اصلاح، همان اسکریپت fuzz/fuzz1205.py با بذر
12051205 روی همین ماشین و پیش از این فایل: ۱٬۱۹۵ مورد،
۱۶٬۱۶۸ عنصر، ۶۵ ناهمخوانی — D09 کاهش‌های اسپارس (۳۵) و
D10 رد [] در sprandsym (۳۰).

D09: کاهش‌های sum و max و min و mean و prod و any و all روی
ماتریس اسپارس در MATLAB نتیجهٔ full می‌دهند، نه اسپارس
(فرض مستند یادداشت fuzz1205؛ Octave روی این ماشین نیست و
متلب زنده در دسترس نبود، پس این گزاره برچسب «فرض مستند»
دارد و عددی از رقیب ساخته نشد).

اصلاح گام ۱۵۱۳ (غلام): آن فرض نادرست بود. سند MathWorks
(Sparse Matrix Operations) صریح می‌گوید توابع ستونی مثل
max و sum بردار اسپارس برمی‌گردانند، و Octave 8.4 روی این
ماشین هر هفت کاهش را اسپارس می‌دهد؛ نگهبان fuzz1099 از
گام ۱۱۰۴ هم همین را سنجاق کرده بود و دو FAIL واقعی‌اش
(sum و isfinite) از همین densify و دورزدن رهگیر ۱۱۰۹
می‌آمد. پس densify حذف شد و فقط D10 ماند.

D10: sprandsym(n,density,[],kind) مقدار [] را برای rc
می‌پذیرد تا kind بی‌تعیین rc مشخص شود (همان فرض مستند
fuzz1205). [] یعنی «نامشخص» و به صورت پایهٔ
sprandsym(n,density) فروکاسته می‌شود: متقارن، اسپارس،
مقدارهای نرمال. ادعای مثبت‌معین بودن یا عدد شرط صورت
kind با rc خالی ساخته نمی‌شود، چون سند در دسترس آن را
نمی‌گوید؛ kind نامعتبر همچنان خطای مسیر اصلی را می‌دهد.
صورت sprandsym(S,~,[],3) به sprandsym(S) فرومی‌کاهد.

چرا رهگیر call_named و نه override بازگشتی: رهگیر باریک
است: فقط وقتی نام sprandsym است و rc خالی است و تابع
کاربر و کلاس و تابع تو در تو هم‌نام نیست دخالت می‌کند؛
بقیه عیناً به مسیر اصلی می‌رود.
ثبت خالی برمی‌گردد، پس ماژول side-effect است و در حالت
lazy نیز از آغاز بار می‌شود و رهگیر از نخستین فراخوانی
حاضر است. محدودیت صادقانه: فراخوانی مستقیم BUILTINS درون
هسته از رهگیر نمی‌گذرد. وابستگی تازه‌ای نیست.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    SparseArray = H["SparseArray"]

    if getattr(_mr, "_compat1210_installed", False):
        return {}
    _mr._compat1210_installed = True

    Interp = _mr.Interpreter
    _orig_call_named = Interp.call_named

    def is_empty(v):
        return type(v) is np.ndarray and v.size == 0

    def is_scalar(v):
        return type(v) is np.ndarray and v.size == 1

    def guarded(self, name):
        return name not in self.functions \
            and name not in self.classes \
            and self._find_nested(name) is None \
            and self._find_plain_cached(name) is None

    def sprandsym_args(args):
        """Rewritten args for an empty rc, or None to delegate
        the original call (and its error) unchanged."""
        if len(args) not in (3, 4) or not is_empty(args[2]):
            return None
        kind = None
        if len(args) == 4:
            if not is_scalar(args[3]) \
                    or np.iscomplexobj(args[3]) \
                    or int(args[3].ravel()[0]) not in (1, 2, 3) \
                    or float(args[3].ravel()[0]) \
                    != int(args[3].ravel()[0]):
                return None  # invalid kind: original errors
            kind = int(args[3].ravel()[0])
        first = args[0]
        if kind == 3 and (isinstance(first, SparseArray)
                          or (type(first) is np.ndarray
                              and first.size != 1)):
            return [first]
        if is_scalar(first):
            return list(args[:2])
        return None

    def call_named(self, name, args, requested=1):
        # غلام step1513: the REDUCE densify that lived here was
        # based on a wrong assumption; sparse reductions stay
        # sparse (see docstring). Only sprandsym D10 remains.
        if args and guarded(self, name):
            if name == "sprandsym":
                rewritten = sprandsym_args(args)
                if rewritten is not None:
                    return _orig_call_named(
                        self, name, rewritten, requested)
        return _orig_call_named(self, name, args, requested)

    Interp.call_named = call_named
    return {}
