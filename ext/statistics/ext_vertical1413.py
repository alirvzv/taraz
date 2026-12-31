# -*- coding: utf-8 -*-
"""Step 1413 (Lane 2, vertical toolbox depth): regstats.

Before this module regstats was an undefined function, although
fitlm / regress / x2fx have existed for a long time; regression
diagnostics (leverage, Cook's distance, delete-1 statistics,
Durbin-Watson) had no documented entry point.  Witness:
tests/statistics/test_vertical1413.py, 73 cases, 15/73 before
(11 validation errors already raised by the undefined-function
path, 4 regression cases) and 73/73 after.  Oracles: delete-1
diagnostics recomputed in the guard by brute-force refitting with
each observation removed (the implementation uses closed-form
rank-1 updates), plus GNU Octave core OLS anchors (backslash; no
statistics package installed there) for beta / residuals /
leverage / mse / dw on dataset A.

What is added, as one new builtin returned as a registry entry
(the ext_statistics1403 paramci pattern); mr.py untouched:

- stats = regstats(y,X), regstats(y,X,modelspec) and
  regstats(y,X,modelspec,StatNames).  modelspec is 'linear'
  (default, alias 'additive'), 'interactions', 'quadratic',
  'purequadratic' (term order: constant, linear, interactions
  i<j, squares -- the same order Taraz x2fx already uses), or a
  numeric exponent matrix with one row per term and one column
  per predictor; a zero row is the constant term and may be
  omitted, i.e. no constant is added for you (eye(p) fits
  without an intercept).  Named models add the constant, so X
  must not carry a column of ones.  Empty X is constant-only.
- NaN rows in y or X are omitted, as documented; every returned
  vector then has the kept-observation length.
- The struct always carries source='regstats' plus the requested
  statistics, or all of them when StatNames is omitted or 'all':
  Q, R, beta, covb, yhat, r, mse, rsquare, adjrsquare, leverage,
  hatmat, s2_i, beta_i, standres, studres, dfbetas, dffit,
  dffits, covratio, cookd, tstat, fstat, dwstat.  StatNames is a
  char vector, a cell array of char vectors, or a string array;
  names match case-insensitively and fields keep canonical case.
  rsquare uses the mean-centred total sum of squares even without
  a constant term, so it can go negative there, as documented.
- tstat is a struct with beta/se/t/pval/dfe, fstat with
  f/pval/dfr/dfe (F against the constant model, as documented;
  NaN when there is no non-constant term), dwstat with dw/pval.
  The dw p-value is the exact lower tail P(D<=dw) by Imhof's
  integral over the eigenvalues of M*A*M (M the residual maker,
  A the Durbin-Watson differencing matrix); it was validated
  against 200k-rep Monte Carlo for four designs in this step.

Honest remainder: the MathWorks page documents tstat/fstat/dwstat
only as "statistic and p-value" structs, so the subfield names
above are this step's choice, not verified against MATLAB; the
dwstat tail (lower, i.e. positive autocorrelation) is likewise a
choice.  Q/R column signs follow LAPACK Householder QR and may
differ from MATLAB's per column (Q'*Q=I and Q*R=design hold).
Calling regstats with no output opens a dialog in MATLAB; here it
just returns the struct.  Rank-deficient designs and n<=k raise
named errors instead of returning a pivoted fit.  Numeric
modelspec exponents must be nonnegative integers.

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

    def err(msg):
        raise EvalError(f"regstats: {msg}")

    ALL = ["Q", "R", "beta", "covb", "yhat", "r", "mse",
           "rsquare", "adjrsquare", "leverage", "hatmat", "s2_i",
           "beta_i", "standres", "studres", "dfbetas", "dffit",
           "dffits", "covratio", "cookd", "tstat", "fstat",
           "dwstat"]
    CANON = {name.lower(): name for name in ALL}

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

    def design(X, modelspec):
        """Design matrix from a named model or exponent matrix."""
        n, p = X.shape
        if modelspec is None:
            modelspec = "linear"
        name = modelspec if isinstance(modelspec, str) \
            else text_of(modelspec)
        if name is not None:
            key = str(name).strip().lower()
            if key in ("linear", "additive"):
                cols = [np.ones(n)] + [X[:, j] for j in range(p)]
            elif key in ("interactions", "interaction",
                         "quadratic", "purequadratic"):
                cols = [np.ones(n)] + [X[:, j] for j in range(p)]
                if key != "purequadratic":
                    # غلام: ترتیب جمله‌ها مثل x2fx خود تراز است:
                    # ثابت، خطی، برهم‌کنش i<j، بعد مربع‌ها.
                    cols += [X[:, i] * X[:, j] for i in range(p)
                             for j in range(i + 1, p)]
                if key in ("quadratic", "purequadratic"):
                    cols += [X[:, j] ** 2 for j in range(p)]
            else:
                err(f"modelspec «{name}» شناخته نیست؛ یکی از "
                    "'linear' و 'interactions' و 'quadratic' و "
                    "'purequadratic' یا ماتریس توان‌ها باشد")
            return np.column_stack(cols)
        expo = numeric(modelspec, "modelspec")
        if expo.ndim != 2 or expo.shape[1] != p or expo.shape[0] < 1:
            err("ماتریس modelspec یک سطر برای هر جمله و یک ستون "
                "برای هر پیش‌بینی داشته باشد")
        if not np.all(np.isfinite(expo)) \
                or np.any(expo < 0) \
                or np.any(expo != np.floor(expo)):
            err("توان‌های modelspec عدد صحیح نامنفی باشند")
        cols = []
        for row in expo:
            # غلام: سطر صفر یعنی جملهٔ ثابت؛ ثابت خودکار اضافه
            # نمی‌شود، پس eye(p) برازش بی‌عرض‌از‌مبدأ است.
            term = np.ones(n)
            for j in range(p):
                if row[j]:
                    term = term * X[:, j] ** int(row[j])
            cols.append(term)
        return np.column_stack(cols)

    def stat_names(v):
        if v is None:
            return list(ALL)
        one = v if isinstance(v, str) else text_of(v)
        if one is not None:
            names = [str(one).strip()]
        elif isinstance(v, (CellArray, StringArray)):
            names = []
            for row in v.data:
                for item in row:
                    t = item if isinstance(item, str) \
                        else text_of(item)
                    if t is None:
                        err("StatNames نام‌های آماره باشد")
                    names.append(str(t).strip())
        else:
            err("StatNames رشته یا سل‌آرایه یا آرایهٔ رشته‌ای باشد")
        if not names or any(not t for t in names):
            err("StatNames خالی نباشد")
        out = []
        for t in names:
            if t.lower() == "all":
                for name in ALL:
                    if name not in out:
                        out.append(name)
            elif t.lower() in CANON:
                name = CANON[t.lower()]
                if name not in out:
                    out.append(name)
            else:
                err(f"آمارهٔ «{t}» برای regstats نیست؛ آماره‌ها: "
                    + " و ".join(ALL))
        return out

    def dw_pvalue(D, dw):
        """Exact lower-tail P(D<=dw) by Imhof's integral.

        غلام: p مقدار دم پایین است (خودهمبستگی مثبت)؛ انتگرال
        Imhof روی مقادیر ویژهٔ M*A*M دقیق است و با مونت‌کارلو
        ۲۰۰هزارتایی در همین گام وریفای شد.
        """
        from scipy.integrate import quad
        n = D.shape[0]
        A = np.diag(np.r_[1.0, np.full(max(n - 2, 0), 2.0), 1.0]) \
            - np.diag(np.ones(n - 1), 1) \
            - np.diag(np.ones(n - 1), -1)
        Q, _ = np.linalg.qr(D, mode="reduced")
        M = np.eye(n) - Q @ Q.T
        lam = np.linalg.eigvalsh(M @ A @ M)
        c = lam[lam > 1e-10] - dw
        if c.size == 0:
            return math.nan

        def integrand(u):
            if u == 0.0:
                return 0.5 * float(np.sum(c))
            theta = 0.5 * float(np.sum(np.arctan(c * u)))
            rho = float(np.prod((1.0 + (c * u) ** 2) ** 0.25))
            return math.sin(theta) / (u * rho)

        val, _ = quad(integrand, 0.0, np.inf, limit=400)
        p_gt = 0.5 + val / math.pi
        return min(1.0, max(0.0, 1.0 - p_gt))

    def regstats(it, a):  # غلام: قرارداد رجیستری (it, args) است
        if not 2 <= len(a) <= 4:
            err("stats = regstats(y,X[,modelspec,StatNames])")
        y = numeric(a[0], "y")
        X = numeric(a[1], "X")
        if y.ndim != 2 or min(y.shape) != 1:
            err("y بردار پاسخ n-by-1 باشد")
        y = y.ravel()
        n0 = y.size
        if X.size == 0:
            X = np.zeros((n0, 0))
        if X.ndim != 2 or X.shape[0] != n0:
            err("X ماتریس n-by-p با همان شمار سطر y باشد")
        if np.any(np.isinf(y)) or np.any(np.isinf(X)):
            err("y و X متناهی باشند (NaN حذف می‌شود، Inf نه)")
        # غلام: سطرهای NaN در y یا X طبق مستند حذف می‌شوند و
        # همهٔ خروجی‌ها طول مشاهدات مانده را دارند.
        keep = np.isfinite(y) & np.all(np.isfinite(X), axis=1)
        y, X = y[keep], X[keep]
        n = y.size
        if n == 0:
            err("پس از حذف NaN مشاهده‌ای نماند")
        D = design(X, a[2] if len(a) >= 3 else None)
        wanted = stat_names(a[3] if len(a) >= 4 else None)
        k = D.shape[1]
        if n <= k:
            err(f"مشاهده‌ها ({n}) باید از جمله‌های مدل ({k}) "
                "بیشتر باشند")
        if np.linalg.matrix_rank(D) < k:
            err("ماتریس طرح رتبهٔ کامل ندارد (هم‌خطی کامل)")

        Q, R = np.linalg.qr(D, mode="reduced")
        beta = np.linalg.solve(R, Q.T @ y)
        yhat = D @ beta
        r = y - yhat
        sse = float(r @ r)
        dfe = n - k
        mse = sse / dfe
        sst = float(np.sum((y - np.mean(y)) ** 2))
        xtx_inv = np.linalg.inv(D.T @ D)
        covb = mse * xtx_inv
        h = np.sum(Q ** 2, axis=1)  # leverage = diag(Q Q')
        with np.errstate(all="ignore"):
            # غلام: تشخیص‌های حذف‌یک‌تایی با فرم بستهٔ به‌روزرسانی
            # رتبه‌یک‌اند؛ نگهبان آن‌ها را با برازش دوبارهٔ واقعی
            # (حذف هر مشاهده) می‌سنجد، نه با همین فرمول‌ها.
            s2_i = (dfe * mse - r ** 2 / (1 - h)) / (dfe - 1) \
                if dfe > 1 else np.full(n, np.nan)
            gain = xtx_inv @ D.T  # k-by-n
            beta_i = beta[:, None] - gain * (r / (1 - h))[None, :]
            standres = r / (math.sqrt(mse) * np.sqrt(1 - h)) \
                if mse > 0 else np.full(n, np.nan)
            studres = r / (np.sqrt(s2_i) * np.sqrt(1 - h))
            dfbetas = (beta[:, None] - beta_i) / (
                np.sqrt(s2_i)[None, :]
                * np.sqrt(np.diag(xtx_inv))[:, None])
            dffit = h * r / (1 - h)
            dffits = dffit / (np.sqrt(s2_i) * np.sqrt(h))
            covratio = (s2_i / mse) ** k / (1 - h) \
                if mse > 0 else np.full(n, np.nan)
            cookd = (standres ** 2 / k) * (h / (1 - h))
            rsquare = 1 - sse / sst if sst > 0 else math.nan
            adjrsquare = 1 - (sse / dfe) / (sst / (n - 1)) \
                if sst > 0 and n > 1 else math.nan

        def col(v):
            return np.asarray(v, dtype=float).reshape(-1, 1)

        def scalar(v):
            return np.array([[float(v)]], dtype=float)

        values = {
            "Q": Q, "R": R, "beta": col(beta), "covb": covb,
            "yhat": col(yhat), "r": col(r), "mse": scalar(mse),
            "rsquare": scalar(rsquare),
            "adjrsquare": scalar(adjrsquare),
            "leverage": col(h), "s2_i": col(s2_i),
            "beta_i": beta_i, "standres": col(standres),
            "studres": col(studres), "dfbetas": dfbetas,
            "dffit": col(dffit), "dffits": col(dffits),
            "covratio": col(covratio), "cookd": col(cookd),
        }
        if "hatmat" in wanted:
            values["hatmat"] = Q @ Q.T
        if "tstat" in wanted or "fstat" in wanted:
            from scipy import stats as st
        if "tstat" in wanted:
            se = np.sqrt(np.diag(covb))
            with np.errstate(all="ignore"):
                t = beta / se
            pval = 2 * st.t.sf(np.abs(t), dfe)
            values["tstat"] = StructArray(
                ["beta", "se", "t", "pval", "dfe"],
                [[{"beta": col(beta), "se": col(se), "t": col(t),
                   "pval": col(pval), "dfe": scalar(dfe)}]])
        if "fstat" in wanted:
            dfr = k - 1
            if dfr > 0 and mse > 0 and sst > 0:
                f = ((sst - sse) / dfr) / mse
                pval = float(st.f.sf(f, dfr, dfe))
            else:
                f, pval = math.nan, math.nan
            values["fstat"] = StructArray(
                ["f", "pval", "dfr", "dfe"],
                [[{"f": scalar(f), "pval": scalar(pval),
                   "dfr": scalar(dfr), "dfe": scalar(dfe)}]])
        if "dwstat" in wanted:
            dw = float(np.sum(np.diff(r) ** 2) / sse) \
                if sse > 0 else math.nan
            pval = dw_pvalue(D, dw) if sse > 0 else math.nan
            values["dwstat"] = StructArray(
                ["dw", "pval"],
                [[{"dw": scalar(dw), "pval": scalar(pval)}]])

        fields = ["source"] + wanted
        row = {"source": "regstats"}
        row.update({name: values[name] for name in wanted})
        return StructArray(fields, [[row]])

    return {
        "regstats": (regstats,
                     "stats = regstats(y,X[,modelspec,StatNames])\n"
                     "تشخیص‌های رگرسیون خطی چندگانه: beta و covb و "
                     "yhat و r و mse و rsquare و leverage و hatmat و "
                     "آماره‌های حذف‌یک‌تایی (s2_i و beta_i و dfbetas "
                     "و dffit و dffits و covratio و cookd) و standres "
                     "و studres و tstat و fstat و dwstat. modelspec "
                     "یکی از 'linear' و 'interactions' و 'quadratic' "
                     "و 'purequadratic' یا ماتریس توان‌هاست؛ سطرهای "
                     "NaN حذف می‌شوند.\n"
                     "مثال: s = regstats([1;2;3;4],[1;2;3;4],'linear',{'beta','cookd'})",
                     (-1, 1), "Statistics"),
    }
