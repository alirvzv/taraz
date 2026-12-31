# -*- coding: utf-8 -*-
"""Step 1420 (Lane 2, vertical toolbox depth): dwtest.

Before this module dwtest was an undefined function, although
regstats (step 1413) already carried the exact Durbin-Watson
core as its dwstat field; the 1413 note named dwtest as the next
gap of this family.  The other named candidates were probed in
the registry first and are all present with real depth
(stepwisefit, robustfit, glmfit, nlinfit, mvregress, fitlm);
dwtest was the missing one.  Witness:
tests/statistics/test_vertical1420.py, 52 cases, 14/52 before
(12 validation errors already raised by the undefined-function
path, 2 regression cases) and 52/52 after.  Oracles: Monte Carlo
simulation of the exact null distribution in the guard (errors
projected through the residual maker; the implementation uses
Imhof's integral), the MathWorks census example (d=0.1308,
both p=3.6190e-15, right p=1.8095e-15), and GNU Octave core
backslash OLS for dataset A's d (no statistics package there).

What is added, as one new builtin returned as a registry entry
(the ext_vertical1413 regstats pattern; auto-discovered from
ext/statistics/, no shared index edited, mr.py untouched):

- p = dwtest(r,x) and [p,d] = dwtest(r,x), the residual-input
  form: r is the residual vector (row or column), x the design
  matrix including a column of ones for a constant term, and
  d = sum(diff(r).^2)/sum(r.^2) from the raw r as given.
- Name-value pairs 'Method' and 'Tail', case-insensitive names
  and values, char or string.  'Method' is 'exact' (exact
  p-value; MATLAB uses Pan's algorithm, here Imhof's integral
  over the nonzero eigenvalues of M*A*M, the same exact null
  distribution) or 'approximate' (normal approximation with the
  exact null mean and variance of d, from the eigenvalues:
  mu = sum(lam)/m, var = 2*(m*sum(lam.^2)-sum(lam)^2) /
  (m^2*(m+2)), m = n-rank(x); both moments verified against
  Monte Carlo in this step).  The default is 'exact' when
  n<400 and 'approximate' when n>=400, as documented.
- 'Tail' is 'both' (default, autocorrelation ~= 0), 'right'
  (autocorrelation > 0) or 'left' (autocorrelation < 0).  The
  naming is the documented trap: positive autocorrelation
  pushes d towards 0, so 'right' is the lower tail P(D<=d),
  'left' is P(D>=d), and 'both' is twice the smaller tail,
  capped at 1 -- pinned by the census example, where the
  right-tail p is exactly half the both-tail p.
- Zero residuals return NaN p and NaN d (0/0), not an invented
  number.  An empty design zeros(n,0) is accepted (M = I).

Honest remainder, raised as named errors rather than invented
numbers: the LinearModel-object form dwtest(mdl[,method,tail])
needs the fitted design matrix, which Taraz fitlm objects do
not store yet (the InputData gap from step 1403), so it errors
and points at dwtest(r,x).  Rank-deficient x, n-rank(x)<2, and
NaN/Inf in r or x error by name.  Whether MATLAB's approximate
method uses exactly these moments is not verified against
MATLAB itself; they are the exact first two moments of the
null distribution, which is what the cited Durbin-Watson
normal approximation matches.

Semantics from the MathWorks documentation; no MATLAB code
copied.  No new dependency beyond numpy/scipy.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]
    multi_out = H["multi_out"]

    def err(msg):
        raise EvalError(f"dwtest: {msg}")

    def numeric(v, what):
        if isinstance(v, (StructArray, CellArray, StringArray)) \
                or text_of(v) is not None:
            err(f"{what} عددی باشد")
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            err(f"{what} عددی باشد")
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(f"{what} حقیقی باشد")
            a = a.real
        return np.asarray(a, dtype=float)

    def eigenvalues(x):
        """Nonzero eigenvalues of M*A*M, M the residual maker.

        غلام: توزیع تهی d نسبت دو فرم درجه‌دوست و مقادیر ویژهٔ
        M*A*M همه‌چیز را تعیین می‌کنند؛ هم انتگرال دقیق و هم
        گشتاورهای تقریب نرمال از همین‌ها می‌آیند.
        """
        n = x.shape[0]
        A = np.diag(np.r_[1.0, np.full(max(n - 2, 0), 2.0), 1.0]) \
            - np.diag(np.ones(n - 1), 1) \
            - np.diag(np.ones(n - 1), -1)
        if x.shape[1]:
            Q, _ = np.linalg.qr(x, mode="reduced")
            M = np.eye(n) - Q @ Q.T
        else:
            M = np.eye(n)
        lam = np.linalg.eigvalsh(M @ A @ M)
        return lam[lam > 1e-10]

    def exact_lower(lam, d):
        """Exact P(D<=d) by Imhof's integral (Pan-equivalent)."""
        from scipy.integrate import quad
        c = lam - d
        if np.all(c > 0):
            return 0.0
        if np.all(c < 0):
            return 1.0

        def integrand(u):
            if u == 0.0:
                return 0.5 * float(np.sum(c))
            theta = 0.5 * float(np.sum(np.arctan(c * u)))
            # غلام: rho به‌صورت لگاریتمی حساب می‌شود تا برای n
            # بزرگ (۴۰۰) حاصل‌ضرب مستقیم overflow نکند.
            log_rho = 0.25 * float(np.sum(np.log1p((c * u) ** 2)))
            return math.sin(theta) * math.exp(-log_rho) / u

        val, _ = quad(integrand, 0.0, np.inf, limit=400)
        return min(1.0, max(0.0, 1.0 - (0.5 + val / math.pi)))

    def approx_lower(lam, d):
        """Normal approximation with exact null mean/variance."""
        from scipy import stats as st
        m = lam.size
        s1 = float(np.sum(lam))
        s2 = float(np.sum(lam ** 2))
        mu = s1 / m
        var = 2.0 * (m * s2 - s1 ** 2) / (m * m * (m + 2))
        if var <= 0:
            return 1.0 if d >= mu else 0.0
        return float(st.norm.cdf((d - mu) / math.sqrt(var)))

    def dwtest(it, a):  # غلام: قرارداد رجیستری (it, args) است
        if len(a) < 2:
            # غلام: فرم شیء مدل خطی ماتریس طرح ذخیره‌شده می‌خواهد
            # که fitlm تراز هنوز ندارد (شکاف InputData گام ۱۴۰۳)؛
            # عدد ساخته نمی‌شود و راه مستند باقیمانده نشان داده
            # می‌شود.
            if a and isinstance(a[0], StructArray):
                err("فرم dwtest(mdl) ماتریس طرح برازش‌شده را "
                    "می‌خواهد که شیء fitlm تراز هنوز ذخیره "
                    "نمی‌کند؛ از dwtest(r,x) با باقیمانده و "
                    "ماتریس طرح استفاده کن")
            err("[p,d] = dwtest(r,x[,'Method',m,'Tail',t])")
        if isinstance(a[0], StructArray):
            err("فرم dwtest(mdl) ماتریس طرح برازش‌شده را "
                "می‌خواهد که شیء fitlm تراز هنوز ذخیره نمی‌کند؛ "
                "از dwtest(r,x) با باقیمانده و ماتریس طرح "
                "استفاده کن")
        r = numeric(a[0], "r")
        x = numeric(a[1], "x")
        if r.ndim != 2 or min(r.shape) != 1:
            err("r بردار باقیمانده باشد")
        r = r.ravel()
        n = r.size
        if x.ndim != 2 or x.shape[0] != n:
            err("x ماتریس طرح n-by-k با همان شمار سطر r باشد "
                "(ستون یک‌ها برای جملهٔ ثابت با خودت است)")
        if not np.all(np.isfinite(r)) \
                or not np.all(np.isfinite(x)):
            err("r و x متناهی باشند")
        if (len(a) - 2) % 2:
            err("گزینه‌ها جفت نام-مقدار باشند: 'Method' و 'Tail'")
        method = None
        tail = "both"
        for i in range(2, len(a), 2):
            name = a[i] if isinstance(a[i], str) else text_of(a[i])
            if name is None:
                err("نام گزینه رشته باشد: 'Method' یا 'Tail'")
            key = str(name).strip().lower()
            val = a[i + 1] if isinstance(a[i + 1], str) \
                else text_of(a[i + 1])
            if val is None:
                err(f"مقدار «{name}» رشته باشد")
            val = str(val).strip().lower()
            if key == "method":
                if val not in ("exact", "approximate"):
                    err("Method یکی از 'exact' و 'approximate' "
                        "باشد")
                method = val
            elif key == "tail":
                if val not in ("both", "right", "left"):
                    err("Tail یکی از 'both' و 'right' و 'left' "
                        "باشد")
                tail = val
            else:
                err(f"گزینهٔ «{name}» برای dwtest نیست؛ گزینه‌ها: "
                    "'Method' و 'Tail'")
        if method is None:
            # غلام: پیش‌فرض مستند متلب: زیر ۴۰۰ مشاهده دقیق،
            # از ۴۰۰ به بالا تقریب نرمال.
            method = "exact" if n < 400 else "approximate"
        k = x.shape[1]
        if k and np.linalg.matrix_rank(x) < k:
            err("ماتریس طرح x رتبهٔ کامل ندارد (هم‌خطی کامل)")
        if n - k < 2:
            err(f"درجهٔ آزادی باقیمانده ({n - k}) دست‌کم ۲ باشد")
        sse = float(r @ r)
        if sse == 0.0:
            p = d = math.nan
            return multi_out(it, [np.array([[p]]), np.array([[d]])])
        d = float(np.sum(np.diff(r) ** 2) / sse)
        lam = eigenvalues(x)
        lower = exact_lower(lam, d) if method == "exact" \
            else approx_lower(lam, d)
        # غلام: دام نام‌گذاری مستند است: خودهمبستگی مثبت d را
        # به صفر می‌برد، پس 'right' دم پایین P(D<=d) است و
        # 'left' دم بالا؛ مثال census متلب همین را سنجاق می‌کند.
        if tail == "right":
            p = lower
        elif tail == "left":
            p = 1.0 - lower
        else:
            p = min(1.0, 2.0 * min(lower, 1.0 - lower))
        return multi_out(it, [np.array([[float(p)]]),
                              np.array([[float(d)]])])

    return {
        "dwtest": (dwtest,
                   "[p,d] = dwtest(r,x[,'Method',m,'Tail',t])\n"
                   "آزمون دوربین-واتسون خودهمبستگی باقیمانده‌های "
                   "رگرسیون خطی: r بردار باقیمانده و x ماتریس طرح "
                   "(ستون یک‌ها برای ثابت با خودت است) و "
                   "d=sum(diff(r).^2)/sum(r.^2). Method یکی از "
                   "'exact' (پیش‌فرض زیر ۴۰۰ مشاهده) و "
                   "'approximate' (تقریب نرمال، پیش‌فرض از ۴۰۰) "
                   "و Tail یکی از 'both' (پیش‌فرض) و 'right' "
                   "(خودهمبستگی مثبت، دم پایین) و 'left' "
                   "(خودهمبستگی منفی) است.\n"
                   # غلام: مثال راهنما باید خودبسنده باشد (چک هسته)
                   "مثال: [p,d] = dwtest([1;-1;1;-1;1;-1],ones(6,1))",
                   (-1, 2), "Statistics"),
    }
