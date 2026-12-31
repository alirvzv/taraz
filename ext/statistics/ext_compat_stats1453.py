# -*- coding: utf-8 -*-
# Gholam: این فایل bootci را کامل می‌کند؛ نوع‌های مستند norm و
# student و خروجی دوم bootstat و گزینه‌های Weights و Options و
# Nbootstd که هسته نداشت، تا اسکریپت واقعی متلب روی آن‌ها نمیرد.
"""Step 1453 (Lane 2, vertical toolbox depth): bootci completed.

Before this module bootci accepted only Type 'bca'/'per'/'cper',
returned a single output, and rejected the documented 'Weights',
'Options' and 'Nbootstd' name-values (the gap named in the
step-1413/1441/1447 notes; fitdist 'Options' was the other named
gap, but that surface is thin -- statset tolerances only bite
iterative fits -- so this step closes the bigger bootci gap).
Guard: tests/statistics/test_vertical1453.py, 52 cases, 18/52
before (error/regression and the formula-coverage case) and
52/52 after.  Builtin count unchanged: bootci is an override.

Why the file name: ext modules load with ext_compat* last, in
basename order inside each group (mr._ext_module_paths).  The
_stats suffix sorts this module after the numbered ext_compat
modules and after ext_compat_stats1447, so it sits on top of the
core bootci (step 57) and captures it as ORIG; no shared index
edited, mr.py untouched.  Unweighted bca/per/cper draws keep the
core draw order exactly, so seeded results for those types are
unchanged; the new surface is layered on the same resamples.

Documented semantics added (MathWorks bootci / perfcurve pages;
no MATLAB code copied):

- Type 'norm'/'normal': normal approximation with bootstrapped
  bias and standard error, ci = (theta - bias) +- z*SE where
  bias = mean(bootstat) - theta and SE = std(bootstat).
- Type 'stud'/'student': studentized bootstrap.  Each outer
  resample gets a standard error from an inner bootstrap of
  'Nbootstd' resamples (documented default 100); the pivot
  t = (theta* - theta)/SE* quantiles scale the outer bootstrap
  SE: ci = theta - [q(1-alpha/2), q(alpha/2)] * SE.
- Type aliases 'percentile' and 'corrected percentile' for the
  existing 'per'/'cper'; names and values case-insensitive.
- [ci,bootstat] = bootci(...) also returns the nboot-by-p
  bootstrap statistics, for every Type.
- 'Weights',w: nonnegative observation weights, used as
  resampling probabilities proportional to w (inner student
  resamples use the weights of the rows drawn).  Uniform weights
  take the exact unweighted draw path.
- 'Options',opt: a statset structure.  Its documented fields
  govern parallel execution only, so it is validated as a struct
  and does not change the interval (serial computation).
- 'Nbootstd',k: positive integer inner-bootstrap size for the
  studentized interval.

Oracles in the guard, independent of this path: exact
recomputation of norm/per/cper from the returned bootstat,
analytic z/t intervals for a mean, Monte Carlo coverage of the
norm interval through the implementation and of the studentized
pivot formula in vectorised numpy, degenerate weights and
constant data exactness.

Honest remainder: the exact inner/outer standard-error
convention of MATLAB's studentized interval is unverified
against MATLAB (not on this machine); the pivot above is the
textbook studentized bootstrap and its coverage is measured in
the guard.  BCa acceleration under nonuniform Weights still
uses the ordinary delete-one jackknife.  An Options struct with
unknown fields is accepted (statset itself validates fields at
creation).  No new dependency beyond numpy/scipy.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    scalar = H["scalar"]
    text_of = H["text_of"]
    name_value = H["name_value"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    as_array = H["as_array"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    CATEGORY = "Statistics"
    for title, names in _mr._HELP_CATEGORIES:
        if "bootci" in names:
            CATEGORY = title

    TYPES = {
        "bca": "bca",
        "per": "per", "percentile": "per",
        "cper": "cper", "corrected percentile": "cper",
        "norm": "norm", "normal": "norm",
        "stud": "student", "student": "student",
    }

    def datasets_of(fun, datasets):
        # Gholam: همان قرارداد هسته — سطر هر مجموعه‌داده یک مشاهده
        # است و همه با هم بازنمونه می‌شوند؛ بردار ستونی خوانده می‌شود.
        if not datasets:
            raise EvalError("bootci: دست‌کم یک مجموعه‌داده لازم است")
        mats = []
        for d in datasets:
            mat = as_array(d)
            if not isinstance(mat, np.ndarray) or mat.ndim != 2 \
                    or np.iscomplexobj(mat) \
                    or not np.all(np.isfinite(mat)):
                raise EvalError(
                    "bootci: داده ماتریس عددی حقیقی متناهی است")
            if min(mat.shape) == 1 and mat.size > 1:
                mat = mat.reshape(-1, 1)
            mats.append(mat.astype(float))
        n = mats[0].shape[0]
        if n < 2 or any(m.shape[0] != n for m in mats):
            raise EvalError(
                "bootci: همهٔ داده‌ها شمار سطر برابر و دست‌کم 2 دارند")
        return mats

    def call_stat(it, fun, mats):
        if isinstance(fun, _mr.FunctionHandle):
            out = it.call_handle(fun, list(mats), 1)
        elif isinstance(fun, str):
            out = it.call_named(fun, list(mats), 1)
        else:
            raise EvalError(
                "bootci: تابع دستگیرهٔ تابع (@f) یا نام تابع است")
        if isinstance(out, _mr.MultiOut):
            # Gholam: آماره‌ای مثل @std دوخروجی است و وقتی bootci
            # خودش دو خروجی خواسته MultiOut برمی‌گرداند؛ آماره
            # همیشه خروجی نخست تابع است.
            out = out[0]
        arr = as_array(out)
        if not isinstance(arr, np.ndarray) or arr.size == 0 \
                or np.iscomplexobj(arr) \
                or not np.all(np.isfinite(arr)):
            raise EvalError("bootci: تابع عدد حقیقی متناهی برمی‌گرداند")
        return arr.ravel().astype(float)

    def quantile(sorted_col, q):
        # Gholam: چندک خطی دستی تا مقدار بی‌نهایتِ پیوت student
        # (خطای معیار درونی صفر) به NaN بدل نشود.
        m = len(sorted_col)
        if m == 1:
            return float(sorted_col[0])
        pos = min(max(q, 0.0), 1.0) * (m - 1)
        lo = int(math.floor(pos))
        hi = min(lo + 1, m - 1)
        frac = pos - lo
        a, b = float(sorted_col[lo]), float(sorted_col[hi])
        if frac == 0.0 or a == b:
            return a
        if not (math.isfinite(a) and math.isfinite(b)):
            return b if frac > 0 else a
        return a + frac * (b - a)

    def bootci(it, a):
        if len(a) < 2:
            raise EvalError(
                "bootci شمار بازنمونه و تابع و داده می‌خواهد: "
                "ci = bootci(1000, {@mean, x})")
        nboot_v = scalar(a[0])
        if nboot_v != int(nboot_v) or nboot_v < 10:
            raise EvalError("bootci: nboot عدد صحیح دست‌کم 10 است")
        nboot = int(nboot_v)
        rest = list(a[1:])
        if isinstance(rest[0], CellArray):
            cell = rest.pop(0)
            items = [cell.data[i][j]
                     for j in range(cell.shape[1])
                     for i in range(cell.shape[0])]
            if len(items) < 2:
                raise EvalError(
                    "bootci: سلول {bootfun, d1, ...} لازم است")
            fun, datasets = items[0], items[1:]
        else:
            fun = rest.pop(0)
            datasets = []
            while rest and text_of(rest[0]) is None:
                datasets.append(rest.pop(0))
        opts = name_value(
            "bootci", rest,
            ["Alpha", "Type", "Nbootstd", "Weights", "Options"])
        alpha = scalar(opts["Alpha"]) if "Alpha" in opts else 0.05
        if not 0 < alpha < 1:
            raise EvalError("bootci: Alpha میان 0 و 1 است")
        typ_raw = opts.get("Type", "bca")
        if not isinstance(typ_raw, str) \
                or typ_raw.strip().lower() not in TYPES:
            raise EvalError(
                "bootci: Type یکی از 'bca' و 'norm' و 'per' و "
                "'cper' و 'student' است")
        typ = TYPES[typ_raw.strip().lower()]
        nbootstd = 100
        if "Nbootstd" in opts:
            v = scalar(opts["Nbootstd"])
            if v != int(v) or v < 1:
                raise EvalError(
                    "bootci: Nbootstd عدد صحیح مثبت است")
            nbootstd = int(v)
        if "Options" in opts:
            opt = opts["Options"]
            empty = isinstance(opt, np.ndarray) and opt.size == 0
            if not isinstance(opt, StructArray) and not empty:
                raise EvalError(
                    "bootci: Options ساختار statset است")
        mats = datasets_of(fun, datasets)
        n = mats[0].shape[0]
        weights = None
        if "Weights" in opts:
            w = as_array(opts["Weights"])
            if not isinstance(w, np.ndarray) or w.size != n \
                    or np.iscomplexobj(w) \
                    or not np.all(np.isfinite(w)) \
                    or np.any(w < 0) or float(np.sum(w)) <= 0:
                raise EvalError(
                    "bootci: Weights بردار نامنفی هم‌طول داده با "
                    "مجموع مثبت است")
            w = w.ravel().astype(float)
            if not np.all(w == w[0]):
                weights = w
        theta = call_stat(it, fun, mats)
        p = len(theta)
        if weights is None:
            idx = it._rng.integers(0, n, size=(n, nboot))
        else:
            idx = it._rng.choice(
                n, size=(n, nboot), p=weights / np.sum(weights))
        boot = np.empty((nboot, p))
        for j in range(nboot):
            boot[j] = call_stat(it, fun, [m[idx[:, j]] for m in mats])
        nd, ndtri = _mr._special().ndtr, _mr._special().ndtri
        ci = np.empty((2, p))
        if typ == "norm":
            # Gholam: تقریب نرمال مستند — مرکز با اریبی بوت‌استرپ
            # تصحیح می‌شود و نیم‌پهنا z برابر خطای معیار بوت‌استرپ.
            bias = np.mean(boot, axis=0) - theta
            se = np.std(boot, axis=0, ddof=1)
            z = float(ndtri(1 - alpha / 2))
            centre = theta - bias
            ci[0] = centre - z * se
            ci[1] = centre + z * se
        elif typ == "student":
            # Gholam: بوت‌استرپ studentized — برای هر بازنمونهٔ
            # بیرونی خطای معیار با بوت‌استرپ درونی Nbootstdتایی
            # سنجیده و چندک پیوت t در خطای معیار بیرونی ضرب می‌شود.
            se_hat = np.std(boot, axis=0, ddof=1)
            tstat = np.empty((nboot, p))
            for j in range(nboot):
                outer = [m[idx[:, j]] for m in mats]
                if weights is None:
                    jdx = it._rng.integers(0, n, size=(n, nbootstd))
                else:
                    wj = weights[idx[:, j]]
                    jdx = it._rng.choice(
                        n, size=(n, nbootstd), p=wj / np.sum(wj))
                inner = np.empty((nbootstd, p))
                for k in range(nbootstd):
                    inner[k] = call_stat(
                        it, fun, [m[jdx[:, k]] for m in outer])
                se_b = np.std(inner, axis=0, ddof=1) \
                    if nbootstd > 1 else np.zeros(p)
                diff = boot[j] - theta
                row = np.zeros(p)
                nz = se_b > 0
                row[nz] = diff[nz] / se_b[nz]
                row[~nz & (diff != 0)] = np.sign(
                    diff[~nz & (diff != 0)]) * np.inf
                tstat[j] = row
            for k in range(p):
                if se_hat[k] == 0:
                    ci[0, k] = ci[1, k] = theta[k]
                    continue
                col = np.sort(tstat[:, k])
                qlo = quantile(col, alpha / 2)
                qhi = quantile(col, 1 - alpha / 2)
                ci[0, k] = theta[k] - qhi * se_hat[k]
                ci[1, k] = theta[k] - qlo * se_hat[k]
        elif typ == "bca":
            jack = np.empty((n, p))
            for i in range(n):
                keep = [r for r in range(n) if r != i]
                jack[i] = call_stat(it, fun, [m[keep] for m in mats])
            for k in range(p):
                col = np.sort(boot[:, k])
                prop = float(np.mean(boot[:, k] < theta[k]))
                if prop in (0.0, 1.0):
                    ci[0, k] = ci[1, k] = theta[k]
                    continue
                z0 = float(ndtri(prop))
                jm = float(np.mean(jack[:, k]))
                diff = jm - jack[:, k]
                denom = float(np.sum(diff ** 2))
                acc = float(np.sum(diff ** 3)) / (6 * denom ** 1.5) \
                    if denom > 0 else 0.0
                qs = []
                for z in (float(ndtri(alpha / 2)),
                          float(ndtri(1 - alpha / 2))):
                    qs.append(float(nd(
                        z0 + (z0 + z) / (1 - acc * (z0 + z)))))
                ci[0, k] = quantile(col, qs[0])
                ci[1, k] = quantile(col, qs[1])
        elif typ == "per":
            for k in range(p):
                col = np.sort(boot[:, k])
                ci[0, k] = quantile(col, alpha / 2)
                ci[1, k] = quantile(col, 1 - alpha / 2)
        else:  # cper: reflect percentiles about theta-hat
            for k in range(p):
                col = np.sort(boot[:, k])
                ci[0, k] = 2 * theta[k] - quantile(col, 1 - alpha / 2)
                ci[1, k] = 2 * theta[k] - quantile(col, alpha / 2)
        return multi_out(it, [ci, boot])

    help_text = HELP.get("bootci", "bootci") + (
        "\nنوع‌های 'norm' و 'student' (با 'Nbootstd'، پیش‌فرض 100) "
        "و aliasهای percentile و corrected percentile و normal و "
        "stud هم هست؛ [ci,bootstat] آمار بوت‌استرپ را هم می‌دهد و "
        "'Weights' وزن مشاهده و 'Options' ساختار statset است: "
        "ci = bootci(1000,{@mean,x},'type','student')")
    return {
        "bootci": (bootci, help_text, (-1, 2), CATEGORY),
    }
