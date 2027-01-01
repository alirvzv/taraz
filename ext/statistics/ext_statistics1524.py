# -*- coding: utf-8 -*-
# Gholam: boxcox مستند MATLAB (تبدیل باکس–کاکس) تعریف‌نشده بود؛
# این فایل هر سه صورت مستندش را می‌بندد: boxcox(y) و
# boxcox(lambda,y) و [transdat,lambda]=boxcox(y). تبدیل صورت سادهٔ
# (y.^lambda-1)/lambda است (lambda=0 یعنی log(y)) و لامبدای
# برآوردی بیشینه‌کنندهٔ سراسری لگاریتم درست‌نمایی پروفایل است، نه
# حدس محلی. رفتار ماتریس و NaN و دادهٔ نامثبت در سند چک نشده، پس
# خطای نام‌دار می‌دهند و حدس زده نمی‌شوند. معناشناسی از مستند
# MathWorks و فرمول درست‌نمایی است؛ هیچ کد MATLAB کپی نشده.
"""Step 1524 (Lane 2, vertical toolbox depth): documented MATLAB
``boxcox`` (Box-Cox transformation).

Probe witness before this module (mr.run_source, tree at step
1523): ``boxcox([1 2 3 4])``, ``[a,l]=boxcox([1 2 3 4])``,
``boxcox(0,[1 exp(1) exp(2)])`` and ``boxcox(2,[1 2 3])`` all
errored "undefined function: boxcox" (scout note
notes/statistics/step1524-lane2-fa.md).

Documented semantics (MathWorks boxcox reference page; no MATLAB
code copied):
- ``transdat = boxcox(y)`` transforms the positive data vector
  ``y`` with the lambda that maximises the profile log-likelihood
  ``ll(lambda) = -(n/2)*log(sum((t-mean(t)).^2)/n)
  + (lambda-1)*sum(log(y))`` where ``t`` is the transform below;
  ``[transdat, lambda] = boxcox(y)`` also returns that lambda.
- ``transdat = boxcox(lambda, y)`` applies the given scalar
  lambda: ``(y.^lambda - 1)./lambda`` for ``lambda ~= 0`` and
  ``log(y)`` for ``lambda == 0`` (the limit of the same formula).
- The estimate is the global maximiser of ``ll`` (coarse grid
  plus golden-section refinement on the geometric-mean-normalised
  data, which leaves the maximiser unchanged and zeroes the
  Jacobian term), never a local guess from one starting point.
- Vector orientation is preserved.

Hand oracle (guard test): boxcox(0,[1 e e^2])=[0 1 2];
boxcox(2,[1 2 3])=[0 1.5 4]; boxcox(0.5,[1 4 9])=[0 2 4];
boxcox(-1,[1 2])=[0 0.5].  For y=[1 2 4 8] the log-data are
symmetric about their mean, so ll is even and lambda=0 exactly,
with transdat=[0 log2 2log2 3log2].  For y=[1 2 3 4] maximising
ll independently gives lambda=0.66046335 (scout oracle; analytic-derivative
root 0.6604633697450342).

Honest remainder (MATLAB is not on this machine): matrix, NaN/Inf
and non-positive input behaviour and the exact MATLAB error texts
are undocumented here, so they raise named Taraz errors rather
than guessed MATLAB behaviour.  Estimating lambda from fewer than
two distinct values is degenerate (zero transformed variance for
every lambda) and is a named error; the fixed-lambda form still
transforms such data.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    CharArray = H["CharArray"]
    StringArray = H["StringArray"]
    CategoricalArray = H["CategoricalArray"]

    def err(msg):
        raise EvalError(f"boxcox: {msg}")

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, CharArray, StringArray,
                    CategoricalArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def data_vector(v):
        a = numeric(v)
        if a is None or a.size == 0 or 1 not in a.shape:
            err("y بردار عددی ناتهی باشد (ماتریس پشتیبانی نمی‌شود)")
        y = a.ravel(order="F")
        if not np.all(np.isfinite(y)):
            err("y مقدار NaN یا نامتناهی دارد")
        if np.any(y <= 0.0):
            err("y باید مثبت باشد؛ تبدیل باکس–کاکس برای دادهٔ "
                "نامثبت تعریف نشده است")
        return y, a.shape

    def transform(lam, y):
        # Gholam: expm1(lambda*log(y))/lambda همان (y^lambda-1)/lambda
        # است ولی نزدیک lambda=0 دقتش نمی‌ریزد و حدش log(y) است
        if lam == 0.0:
            return np.log(y)
        return np.expm1(lam * np.log(y)) / lam

    def estimate_lambda(y):
        # Gholam: برآورد نسبت به مقیاس ناورداست؛ با کم‌کردن میانگین
        # log(y) جملهٔ ژاکوبین صفر می‌شود و ll فقط ثابت جابه‌جا
        # می‌شود، پس بیشینه‌کننده روی دادهٔ نرمال‌شده همان است
        z = np.log(y)
        z = z - z.mean()
        if np.all(z == 0.0) or y.size < 2:
            err("برآورد لامبدا دست‌کم دو مقدار متفاوت می‌خواهد")
        n = y.size

        def ll(lam):
            # Gholam: سرریز expm1 یعنی ll در آن سمت عملاً منفیِ
            # بی‌نهایت است؛ مقدار بسیار منفی برگردان تا جست‌وجو
            # از آن ناحیه برگردد، نه اینکه NaN پخش شود
            with np.errstate(over="ignore", invalid="ignore"):
                t = np.expm1(lam * z) / lam if lam != 0.0 else z
            if not np.all(np.isfinite(t)):
                return -1e308
            var = float(np.mean((t - t.mean()) ** 2))
            if var <= 0.0 or not math.isfinite(var):
                return -1e308
            return -(n / 2.0) * math.log(var)

        # Gholam: شبکهٔ درشت روی بازهٔ پهن برای بیشینهٔ سراسری،
        # بعد پالایش مقطع طلایی در سلول برنده؛ اگر برنده روی مرز
        # نشست بازه دوبرابر می‌شود تا قله داخل بیفتد
        lo, hi = -5.0, 5.0
        for _ in range(12):
            grid = np.linspace(lo, hi, 401)
            vals = [ll(float(g)) for g in grid]
            k = int(np.argmax(vals))
            if 0 < k < len(grid) - 1:
                break
            width = hi - lo
            if k == 0:
                hi, lo = lo + width / 4.0, lo - width
            else:
                lo, hi = hi - width / 4.0, hi + width
        else:
            err("برآورد لامبدا به بیشینهٔ متناهی نرسید")
        a, b = float(grid[k - 1]), float(grid[k + 1])
        invphi = (math.sqrt(5.0) - 1.0) / 2.0
        c = b - invphi * (b - a)
        d = a + invphi * (b - a)
        fc, fd = ll(c), ll(d)
        for _ in range(200):
            if b - a < 1e-13:
                break
            if fc < fd:
                a, c, fc = c, d, fd
                d = a + invphi * (b - a)
                fd = ll(d)
            else:
                b, d, fd = d, c, fc
                c = b - invphi * (b - a)
                fc = ll(c)
        lam = (a + b) / 2.0

        def dll(lam):
            # Gholam: مشتق تحلیلی ll نرمال‌شده: با t تبدیل و dt
            # مشتقش نسبت به لامبدا، ll' = -n*cov(t,dt)/var(t) است؛
            # نزدیک قلهٔ تخت مقایسهٔ مقدار ll نویز float می‌گیرد
            # ولی ریشهٔ مشتق دقیق پیدا می‌شود. نزدیک صفر سری تیلور
            # جلوی حذف فاجعه‌بار را می‌گیرد
            if abs(lam) * float(np.max(np.abs(z))) < 1e-3:
                t = z + lam * z ** 2 / 2.0 + lam ** 2 * z ** 3 / 6.0
                dt = (z ** 2 / 2.0 + lam * z ** 3 / 3.0
                      + lam ** 2 * z ** 4 / 8.0)
            else:
                e = np.expm1(lam * z)
                t = e / lam
                dt = ((lam * z - 1.0) * e + lam * z) / lam ** 2
            if not (np.all(np.isfinite(t))
                    and np.all(np.isfinite(dt))):
                return float("nan")
            tc = t - t.mean()
            var = float(np.mean(tc ** 2))
            if var <= 0.0:
                return float("nan")
            return -n * float(np.mean(tc * (dt - dt.mean()))) / var

        # Gholam: دوسویه روی مشتق در سلول برندهٔ شبکه؛ اگر علامت
        # دو سر عوض نشد همان نتیجهٔ مقطع طلایی می‌ماند
        lo_d, hi_d = float(grid[k - 1]), float(grid[k + 1])
        flo, fhi = dll(lo_d), dll(hi_d)
        if math.isfinite(flo) and math.isfinite(fhi) \
                and flo > 0.0 > fhi:
            for _ in range(100):
                mid = (lo_d + hi_d) / 2.0
                if hi_d - lo_d < 1e-14:
                    break
                if dll(mid) > 0.0:
                    lo_d = mid
                else:
                    hi_d = mid
            lam = (lo_d + hi_d) / 2.0
        # Gholam: صفر دقیق (مثل دادهٔ متقارن [1 2 4 8]) با نویز
        # بهینه‌ساز گم نشود؛ فقط وقتی ll صفر واقعاً دست‌کم به
        # خوبی برنده است صفر برگردان
        if abs(lam) < 1e-9 and ll(0.0) >= ll(lam) - 1e-12:
            lam = 0.0
        return lam

    def boxcox(it, a):
        args = list(a)
        if len(args) == 1:
            y, shape = data_vector(args[0])
            lam = estimate_lambda(y)
        elif len(args) == 2:
            la = numeric(args[0])
            if la is None or la.size != 1:
                err("lambda اسکالر عددی باشد")
            lam = float(la.ravel()[0])
            if not math.isfinite(lam):
                err("lambda متناهی باشد")
            y, shape = data_vector(args[1])
        else:
            err("transdat = boxcox(y) یا boxcox(lambda, y) یا "
                "[transdat, lambda] = boxcox(y)")
        t = transform(lam, y).reshape(shape, order="F")
        return multi_out(it, [t, np.array([[lam]])])

    return {"boxcox": (
        boxcox,
        "transdat = boxcox(y) | transdat = boxcox(lambda, y) | "
        "[transdat, lambda] = boxcox(y)\n"
        "تبدیل باکس–کاکس دادهٔ مثبت y: برای lambda ناصفر "
        "(y.^lambda-1)./lambda و برای lambda=0 برابر log(y) است. "
        "در صورت یک‌ورودی لامبدا با بیشینه‌کردن لگاریتم درست‌نمایی "
        "پروفایل برآورد می‌شود و در صورت دوخروجی برگردانده هم "
        "می‌شود؛ در صورت دوورودی همان لامبدای داده‌شده اعمال "
        "می‌شود. جهت بردار حفظ می‌شود و دادهٔ نامثبت یا ماتریس یا "
        "NaN خطای نام‌دار می‌دهد.\n"
        "مثال: [t, l] = boxcox([1 2 4 8])  % l = 0, "
        "t = [0 log(2) 2*log(2) 3*log(2)]",
        (-1, 2), "آمار و احتمال")}
