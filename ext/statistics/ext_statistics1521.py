# -*- coding: utf-8 -*-
# Gholam: cusum مستند MATLAB (نمودار کنترل CUSUM) تعریف‌نشده بود؛
# این فایل فقط همان را می‌بندد و به cusum2 جدولی و mcusum
# چندمتغیرهٔ موجود دست نمی‌زند. معناشناسی از مستند MathWorks
# است و هیچ کد MATLAB کپی نشده.
"""Step 1521 (Lane 1, toolbox depth): documented MATLAB ``cusum``
(cumulative-sum control chart; Signal Processing Toolbox SPC
surface, also the classic SPC chart name).

Probe witness before this module (mr.run_source, tree at step
1520): ``[iu,il,us,ls]=cusum([0 0 0 2 2 2 2],5,1,0,1)`` errored
"undefined function: cusum".  ``cusum2`` (phase 517, tabular
CUSUM with ARL/V-mask) and ``mcusum`` (phase 323, Crosier) already
exist under their own names and are untouched.

Documented semantics (MathWorks reference page; no MATLAB code
copied):
- ``[iupper,ilower] = cusum(x)`` and
  ``[iupper,ilower,uppersum,lowersum] = cusum(x,climit,mshift,
  tmean,tdev)``; trailing arguments may be omitted one by one.
- Defaults: ``climit = 5`` (control limit, in standard
  deviations), ``mshift = 1`` (minimum mean shift to detect, in
  standard deviations), ``tmean = mean(x(1:25))`` and
  ``tdev = std(x(1:25))`` (sample std, ddof=1) estimated from
  the first 25 samples.
- Two-sided tabular recursion in data units, with reference
  allowance k = mshift*tdev/2 (half the shift to detect, the
  standard tabular/likelihood-ratio choice):
      U_j = max(0, U_{j-1} + x_j - tmean - k)
      L_j = min(0, L_{j-1} + x_j - tmean + k)
  starting at 0.  The process violates the CUSUM criterion at
  sample j when U_j > climit*tdev or L_j < -climit*tdev.
- ``iupper``/``ilower`` are the first violating indices, or
  empty ``[]`` when no sample violates.  A trailing ``"all"``
  flag returns every violating index instead of only the first.
- ``uppersum``/``lowersum`` are the full U/L sequences, in the
  same orientation as ``x``.
- With no output arguments MATLAB plots the sums; Taraz has no
  graphics handle to return, so (the qqplot/boxplot precedent in
  this tree) the data outputs above are returned instead.

Honest remainder (MATLAB is not on this machine): the exact
reference-allowance factor (mshift/2, implemented here as the
standard tabular choice) and the ``"all"`` flag could not be
re-verified against a live MATLAB; the documented defaults,
argument order and violation condition are as published.  When
fewer than 25 samples are given and tmean/tdev must be
estimated, the estimate uses all available samples (MATLAB's
``x(1:25)`` wording assumes at least 25).  ``[]`` placeholders
for omitted optional arguments are accepted as defaults.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(f"cusum: {msg}")

    def numeric(v):
        if text_of(v) is not None:
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def opt_scalar(args, pos, name):
        # Gholam: آرگومان اختیاری غایب یا [] یعنی پیش‌فرض مستند
        if pos >= len(args):
            return None
        a = numeric(args[pos])
        if a is not None and a.size == 0:
            return None
        if a is None or a.size != 1:
            err(f"{name} اسکالر عددی باشد")
        return float(a.ravel()[0])

    def cusum(it, a):
        args = list(a)
        # Gholam: پرچم پایانی "all" یعنی همهٔ شاخص‌های ناقض،
        # نه فقط نخستین
        want_all = False
        if args:
            tail = text_of(args[-1])
            if tail is not None:
                if tail.strip().lower() != "all":
                    err("آرگومان متنی فقط \"all\" می‌تواند باشد")
                want_all = True
                args = args[:-1]
        if not 1 <= len(args) <= 5:
            err("[iupper,ilower,uppersum,lowersum] = "
                "cusum(x[,climit,mshift,tmean,tdev][,\"all\"])")
        X = numeric(args[0])
        if X is None or X.size == 0 or 1 not in X.shape:
            err("x بردار عددی ناتهی باشد")
        row = X.shape[0] == 1 and X.shape[1] > 1
        x = X.ravel(order="F")
        if np.any(np.isinf(x)):
            err("x مقدار نامتناهی دارد")

        climit = opt_scalar(args, 1, "climit")
        mshift = opt_scalar(args, 2, "mshift")
        tmean = opt_scalar(args, 3, "tmean")
        tdev = opt_scalar(args, 4, "tdev")
        if climit is None:
            climit = 5.0
        if mshift is None:
            mshift = 1.0
        # Gholam: برآورد مستند از ۲۵ نمونهٔ نخست؛ کمتر از ۲۵ تا
        # بود از همهٔ نمونه‌های موجود (برچسب عدم‌قطعیت در سربرگ)
        head = x[:25]
        head = head[np.isfinite(head)]
        if tmean is None:
            if head.size == 0:
                err("برای برآورد tmean نمونهٔ متناهی نیست")
            tmean = float(head.mean())
        if tdev is None:
            if head.size == 0:
                err("برای برآورد tdev نمونهٔ متناهی نیست")
            tdev = float(head.std(ddof=1)) if head.size > 1 else 0.0
        if not math.isfinite(climit) or climit <= 0:
            err("climit حد کنترل مثبت و متناهی (واحد انحراف "
                "معیار) باشد")
        if not math.isfinite(mshift) or mshift < 0:
            err("mshift کمینهٔ شیفت قابل‌تشخیص و نامنفی (واحد "
                "انحراف معیار) باشد")
        if not math.isfinite(tmean):
            err("tmean متناهی باشد")
        if not math.isfinite(tdev) or tdev < 0:
            err("tdev انحراف معیار هدف و نامنفی باشد")

        # Gholam: بازگشت جدولی دوسویه؛ k نصف شیفت هدف است و
        # lowersum منفی نگه داشته می‌شود تا شرط مستند
        # L_j < -climit*tdev عیناً خوانده شود. NaN در x از همان
        # نمونه به بعد هر دو مجموع را NaN می‌کند.
        k = 0.5 * mshift * tdev
        upper = np.empty(x.size)
        lower = np.empty(x.size)
        u = lo = 0.0
        for j, xj in enumerate(x):
            u = max(0.0, u + xj - tmean - k) \
                if math.isfinite(u + xj) else float("nan")
            lo = min(0.0, lo + xj - tmean + k) \
                if math.isfinite(lo + xj) else float("nan")
            upper[j], lower[j] = u, lo
        bound = climit * tdev
        iu = np.nonzero(upper > bound)[0].astype(float) + 1
        il = np.nonzero(lower < -bound)[0].astype(float) + 1

        def idx_out(idxs):
            if idxs.size == 0:
                return np.empty((0, 0))
            if want_all:
                return idxs.reshape(-1, 1)
            return np.array([[idxs[0]]])

        shape = (1, -1) if row else (-1, 1)
        return multi_out(it, [idx_out(iu), idx_out(il),
                              upper.reshape(shape),
                              lower.reshape(shape)])

    return {"cusum": (
        cusum,
        "[iupper, ilower, uppersum, lowersum] = cusum(x "
        "[, climit, mshift, tmean, tdev] [, \"all\"])\n"
        "نمودار کنترل CUSUM برای تشخیص شیفت کوچک میانگین: "
        "climit حد کنترل (پیش‌فرض 5) و mshift کمینهٔ شیفت "
        "قابل‌تشخیص (پیش‌فرض 1) هر دو به واحد انحراف معیارند و "
        "tmean و tdev پیش‌فرض از 25 نمونهٔ نخست x برآورد "
        "می‌شوند. مجموع بالا U=max(0,U+x-tmean-mshift*tdev/2) و "
        "مجموع پایین L=min(0,L+x-tmean+mshift*tdev/2) است؛ "
        "iupper و ilower نخستین نمونه‌ای‌اند که U از "
        "climit*tdev می‌گذرد یا L از -climit*tdev کمتر می‌شود "
        "(خالی اگر هیچ‌کدام؛ با \"all\" همهٔ نمونه‌های ناقض). "
        "uppersum و lowersum کل دنبالهٔ U و L با همان جهت x "
        "است. بی‌خروجی در MATLAB نمودار می‌کشد؛ اینجا داده "
        "برمی‌گردد.\n"
        "مثال: [iu, il, us, ls] = cusum([0 0 0 2 2 2 2 2], 5, 1, 0, 1)",
        (-1, 4), "کنترل کیفیت آماری")}
