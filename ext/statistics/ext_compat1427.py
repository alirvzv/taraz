# -*- coding: utf-8 -*-
"""Step 1427 (Lane 2, vertical toolbox depth): runstest.

All 14 named candidates exist (exist()=5: lillietest, jbtest,
kstest, kstest2, adtest, chi2gof, runstest, signtest, signrank,
ranksum, friedman, kruskalwallis, anova2, manova1); runstest
was the shallow/wrong one against its documented semantics
(MathWorks runstest page).  Before this module the core builtin
used the median as the default reference (documented: the mean),
rejected the 'ud' runs-up/down form, rejected the 'Method'
name-value pair and always returned the normal-approximation p
(documented default: 'exact' for runs above/below, and for 'ud'
when length(x)<=50, with 'exact' unavailable for 'ud' above
50), and stats carried n2 where the documented field is n0.
That is the older Octave contract (its published runstest doc:
median default, normal approximation, nruns/n1/n0/z); Octave
itself is not installed on this machine (which octave fails),
so no Octave differential was possible.  Witness:
tests/statistics/test_vertical1427.py, 50 cases, 15/50 before
and 50/50 after.  Oracles: enumeration of every sign sequence
(exact above/below) and of every permutation for n<=8 plus
seeded Monte Carlo at n=20 (exact 'ud'), all inside the guard;
the implementation uses the Swed-Eisenhart pmf and a
relative-rank DP respectively.

What is added, as an override of the core builtin through the
ext_compat mechanism (a plain ext_vertical module redefining a
core name is a loader error; ext_compat* modules load last and
may override; auto-discovered from ext/statistics/, no shared
index edited by hand, mr.py untouched):

- [h,p,stats] = runstest(x) about the mean of x, runstest(x,v)
  about v (values equal to v discarded), runstest(x,'ud') for
  runs up/down (values equal to the preceding value discarded).
  NaN in x is ignored, as documented.
- Name-value pairs 'Alpha' (default 0.05), 'Tail' ('both'
  default, 'right' = too many runs, 'left' = too few) and
  'Method' ('exact'/'approximate', defaults as documented
  above), case-insensitive names and values, char or string.
- Exact above/below p from the Swed-Eisenhart distribution of
  the run count given n1 above and n0 below; exact 'ud' p from
  the exact up/down-run distribution by DP over the relative
  rank of the last observation (the next relative rank is
  uniform on 1..i+1, so direction and run increments are
  Markov in (rank, last direction, runs)).
- Approximate p is the normal approximation on
  z=(nruns-mu)/sd with the exact null moments: above/below
  mu=2*n1*n0/n+1, var=2*n1*n0*(2*n1*n0-n)/(n^2*(n-1)); 'ud'
  mu=(2n-1)/3, var=(16n-29)/90.  stats.z is that z under both
  methods.  Two-sided exact p is twice the smaller tail,
  capped at 1.
- stats fields nruns, n1, n0, z as documented, plus n2 as a
  compatibility alias of n0 (the pre-1427 core field name, so
  existing Taraz code reading stats.n2 keeps working).  For
  'ud', n1/n0 count up/down steps.

Honest remainder: whether MATLAB's two-sided exact p is exactly
twice the smaller tail, what n1/n0 hold for 'ud', and whether
its approximate 'ud' variance is exactly (16n-29)/90 (exact for
n>=4; at n=3 the true variance is 2/9 against the formula's
19/90) are not verified against MATLAB itself, which is not on
this machine; the choices above are the standard published
forms.  All-one-side data, a constant series, Inf in x, a
matrix x and bad option values error by name instead of
inventing a number.  Semantics from the MathWorks
documentation; no MATLAB code copied.  No new dependency
beyond numpy/scipy.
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
    logical_scalar = H["logical_scalar"]

    def err(msg):
        raise EvalError(f"runstest: {msg}")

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

    def exact_above_below(n1, n0, r_obs):
        """(P(R<=r), P(R>=r)) from the Swed-Eisenhart pmf.

        غلام: شمارش دقیق آرایش‌های علامت با n1 بالا و n0 پایین؛
        لگاریتمی حساب می‌شود تا n بزرگ overflow نکند و نگهبان
        همین را با شمارش مستقیم همهٔ دنباله‌ها می‌سنجد.
        """
        n = n1 + n0

        def logc(a, b):
            if b < 0 or b > a:
                return -math.inf
            return (math.lgamma(a + 1) - math.lgamma(b + 1)
                    - math.lgamma(a - b + 1))

        log_tot = logc(n, n1)
        le = ge = 0.0
        for r in range(2, 2 * min(n1, n0) + 2):
            if r % 2 == 0:
                k = r // 2
                lp = (math.log(2.0) + logc(n1 - 1, k - 1)
                      + logc(n0 - 1, k - 1) - log_tot)
            else:
                k = r // 2
                t1 = logc(n1 - 1, k) + logc(n0 - 1, k - 1)
                t2 = logc(n1 - 1, k - 1) + logc(n0 - 1, k)
                m = max(t1, t2)
                if m == -math.inf:
                    continue
                lp = m + math.log(math.exp(t1 - m)
                                  + math.exp(t2 - m)) - log_tot
            p_r = math.exp(lp)
            if r <= r_obs:
                le += p_r
            if r >= r_obs:
                ge += p_r
        return min(1.0, le), min(1.0, ge)

    def exact_ud(n, r_obs):
        """(P(R<=r), P(R>=r)) for up/down runs in a random
        permutation of n distinct values, by relative-rank DP.

        غلام: رتبهٔ نسبی مشاهدهٔ بعدی میان i+1 تای نخست یکنواخت
        است، پس (رتبهٔ آخری، جهت آخری، شمار ران) مارکوف است؛
        نگهبان همین توزیع را با شمارش همهٔ جایگشت‌ها (n<=8) و
        مونت‌کارلو (n=20) مستقل می‌سنجد.
        """
        # dp[rank, dir, runs]: dir 0=down, 1=up; rank 0-based
        # among the i placed values; runs 1-based index r-1.
        dp = np.zeros((n, 2, n))
        # i=2: ranks (0,1) up and (1,0) down, one run each
        dp[1, 1, 0] = 0.5
        dp[0, 0, 0] = 0.5
        for i in range(2, n):
            ndp = np.zeros_like(dp)
            # next relative rank k' uniform on 0..i; up iff
            # k' > current rank k, down iff k' <= k.
            for k in range(i):
                p_up = (i - k) / (i + 1)
                p_down = (k + 1) / (i + 1)
                for d in (0, 1):
                    row = dp[k, d]
                    if not row.any():
                        continue
                    # غلام: مقصدهای بالا رتبه‌های k+1..i و
                    # پایین‌ها 0..k‌اند و هر مقصد هم‌احتمال است؛
                    # جرم روی مقصدها یکنواخت پخش می‌شود.
                    up_mass = row * (p_up / max(i - k, 1)) \
                        if i > k else row * 0.0
                    down_mass = row * (p_down / (k + 1))
                    if d == 1:  # continuing up keeps the run
                        ndp[k + 1:i + 1, 1, :] += up_mass
                        ndp[0:k + 1, 0, 1:] += down_mass[:-1]
                    else:
                        ndp[k + 1:i + 1, 1, 1:] += up_mass[:-1]
                        ndp[0:k + 1, 0, :] += down_mass
            dp = ndp
        pmf = dp.sum(axis=(0, 1))
        le = float(pmf[:r_obs].sum())
        ge = float(pmf[r_obs - 1:].sum())
        return min(1.0, le), min(1.0, ge)

    def runstest(it, a):  # غلام: قرارداد رجیستری (it, args) است
        if not a:
            err("[h,p,stats] = runstest(x[,v|'ud'])")
        x = numeric(a[0], "x")
        if x.ndim != 2 or min(x.shape) != 1:
            err("x بردار داده باشد")
        x = x.ravel()
        raw_len = x.size
        if np.any(np.isinf(x)):
            err("x متناهی باشد (NaN نادیده گرفته می‌شود)")
        x = x[~np.isnan(x)]
        if x.size < 2:
            err("دست‌کم دو مشاهدهٔ غیر NaN لازم است")
        rest = list(a[1:])
        mode = "ab"  # above/below
        centre = None
        if rest:
            t = rest[0] if isinstance(rest[0], str) \
                else text_of(rest[0])
            if t is not None:
                if str(t).strip().lower() == "ud":
                    mode = "ud"
                    rest.pop(0)
                elif str(t).strip().lower() in (
                        "alpha", "tail", "method"):
                    pass  # name-value pairs follow
                else:
                    err("آرگومان دوم یا مقدار مرجع v باشد یا 'ud'")
            else:
                v = numeric(rest.pop(0), "v")
                if v.size != 1:
                    err("v اسکالر باشد")
                centre = float(v.ravel()[0])
                if not math.isfinite(centre):
                    err("v متناهی باشد")
        if len(rest) % 2:
            err("گزینه‌ها جفت نام-مقدار باشند: 'Alpha' و 'Tail' "
                "و 'Method'")
        alpha, tail, method = 0.05, "both", None
        for i in range(0, len(rest), 2):
            name = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            if name is None:
                err("نام گزینه رشته باشد: 'Alpha' یا 'Tail' یا "
                    "'Method'")
            key = str(name).strip().lower()
            if key == "alpha":
                val = numeric(rest[i + 1], "Alpha")
                if val.size != 1:
                    err("Alpha اسکالر باشد")
                alpha = float(val.ravel()[0])
                if not 0.0 < alpha < 1.0:
                    err("Alpha در بازهٔ (0,1) باشد")
            elif key in ("tail", "method"):
                val = rest[i + 1] if isinstance(rest[i + 1], str) \
                    else text_of(rest[i + 1])
                if val is None:
                    err(f"مقدار «{name}» رشته باشد")
                val = str(val).strip().lower()
                if key == "tail":
                    if val not in ("both", "right", "left"):
                        err("Tail یکی از 'both' و 'right' و "
                            "'left' باشد")
                    tail = val
                else:
                    if val not in ("exact", "approximate"):
                        err("Method یکی از 'exact' و "
                            "'approximate' باشد")
                    method = val
            else:
                err(f"گزینهٔ «{name}» برای runstest نیست؛ "
                    "گزینه‌ها: 'Alpha' و 'Tail' و 'Method'")
        if mode == "ud":
            # غلام: مقادیر برابر با قبلی حذف می‌شوند (مستند)؛
            # پیش‌فرض Method تا طول ۵۰ دقیق است و بالاتر از آن
            # exact اصلاً در دسترس نیست.
            keep = np.r_[True, x[1:] != x[:-1]]
            xu = x[keep]
            if xu.size < 2:
                err("همهٔ داده برابر است، آزمونی در کار نیست")
            d = np.sign(np.diff(xu))
            nruns = 1 + int(np.sum(d[1:] != d[:-1]))
            n1 = int(np.sum(d > 0))
            n0 = int(np.sum(d < 0))
            n = xu.size
            mu = (2 * n - 1) / 3
            var = (16 * n - 29) / 90
            if method is None:
                method = "exact" if raw_len <= 50 \
                    else "approximate"
            if method == "exact" and raw_len > 50:
                err("Method 'exact' برای ران بالا/پایین با طول "
                    "بیش از ۵۰ در دسترس نیست؛ 'approximate' "
                    "به کار ببر")
            exact = (lambda: exact_ud(n, nruns)) \
                if method == "exact" else None
        else:
            if centre is None:
                # غلام: مرجع پیش‌فرض مستند میانگین است، نه
                # میانه (میانه قرارداد قدیمی Octave بود).
                centre = float(np.mean(x))
            signs = np.sign(x - centre)
            signs = signs[signs != 0]
            n1 = int(np.sum(signs > 0))
            n0 = int(np.sum(signs < 0))
            if n1 == 0 or n0 == 0:
                err("همهٔ داده یک سوی مرجع است، آزمونی در کار "
                    "نیست")
            nruns = 1 + int(np.sum(signs[1:] != signs[:-1]))
            n = n1 + n0
            mu = 2 * n1 * n0 / n + 1
            var = (2 * n1 * n0 * (2 * n1 * n0 - n)
                   / (n ** 2 * (n - 1)))
            if method is None:
                method = "exact"
            exact = (lambda: exact_above_below(n1, n0, nruns)) \
                if method == "exact" else None
        z = (nruns - mu) / math.sqrt(var) if var > 0 else 0.0
        if exact is not None:
            p_le, p_ge = exact()
        else:
            from scipy import stats as _st
            p_le = float(_st.norm.cdf(z))
            p_ge = float(_st.norm.sf(z))
        # غلام: 'right' رانِ بیش‌ازحد (دم بالا P(R>=r)) و
        # 'left' رانِ کم (دم پایین) است؛ 'both' دو برابر دم
        # کوچک‌تر با سقف ۱.
        if tail == "right":
            p = p_ge
        elif tail == "left":
            p = p_le
        else:
            p = min(1.0, 2.0 * min(p_le, p_ge))
        stats = StructArray(
            ["nruns", "n1", "n0", "z", "n2"], [[{
                "nruns": np.array([[float(nruns)]]),
                "n1": np.array([[float(n1)]]),
                "n0": np.array([[float(n0)]]),
                "z": np.array([[float(z)]]),
                # غلام: n2 نام فیلد هستهٔ پیش از این گام است و
                # برای سازگاری کد موجود تراز alias می‌ماند.
                "n2": np.array([[float(n0)]])}]])
        return multi_out(it, [logical_scalar(p < alpha),
                              np.array([[float(p)]]), stats])

    return {
        "runstest": (runstest,
                     "[h,p,stats] = runstest(x[,v|'ud']"
                     "[,'Alpha',a,'Tail',t,'Method',m])\n"
                     "آزمون ران تصادفی‌بودن ترتیب داده: پیرامون "
                     "میانگین x (یا مرجع v؛ مقادیر برابر v حذف "
                     "می‌شوند) یا با 'ud' ران‌های بالا/پایین "
                     "(مقادیر برابر قبلی حذف می‌شوند)؛ NaN "
                     "نادیده گرفته می‌شود. Method یکی از 'exact' "
                     "(پیش‌فرض بالا/پایین و 'ud' تا طول ۵۰) و "
                     "'approximate' (تقریب نرمال؛ پیش‌فرض 'ud' "
                     "بالای ۵۰) و Tail یکی از 'both' (پیش‌فرض) و "
                     "'right' (ران زیاد) و 'left' (ران کم) است؛ "
                     "stats.nruns و n1 و n0 و z دارد.\n"
                     # غلام: مثال راهنما باید خودبسنده باشد
                     "مثال: [h,p] = runstest([1 10 2 9 3 8 4 7])",
                     (-1, 3), "Statistics"),
    }
