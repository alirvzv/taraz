# -*- coding: utf-8 -*-
# Gholam: این فایل سه توزیع از شکاف نام‌بردهٔ پایان گام ۱۴۶۹ را
# می‌بندد: Loglogistic و Loguniform و PiecewiseLinear که نه
# makedist می‌ساختشان نه صورت عمومی pdf/cdf/icdf/random داشتند و
# fitdist هم Loglogistic را نمی‌شناخت. فرمول‌ها از مستند و
# تعریف ریاضی می‌آیند: لگاریتم Loglogistic توزیع Logistic است،
# چگالی Loguniform متناسب با 1/x است و PiecewiseLinear سی‌دی‌اف
# خطی‌تکه‌ای با چگالی ثابت‌تکه‌ای است.
"""Step 1470 (Lane 2, vertical toolbox depth): Loglogistic,
Loguniform and PiecewiseLinear distributions.

Probe witness before this module (mr.run_source, tree at step
1469): makedist for all five remaining names (Loglogistic,
Loguniform, Multinomial, PiecewiseLinear, Pearson) errored, as
did the generic pdf/cdf/icdf/random forms and
fitdist(x,'Loglogistic').  This step closes the first three;
Multinomial and Pearson remain the next named gap (Pearson
needs the type 0-7 classification, Multinomial a count-vector
object).  Guard: tests/statistics/test_vertical1470.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1470 sorts after _stats1469, so this
module's call_named wrapper is the outermost statistics wrapper
and can claim these names before step 1373 errors on them.
mr.py untouched.

Documented semantics added (MathWorks makedist /
LoglogisticDistribution / LoguniformDistribution /
PiecewiseLinearDistribution pages; no MATLAB code copied):

- Loglogistic: makedist('Loglogistic','mu',m,'sigma',s),
  defaults 0/1; log(x) is Logistic(mu,sigma), support x > 0.
  The docs print mu >= 0, but mu is the mean of log values and
  a fit to data with median below 1 needs mu < 0, so any real
  mu is accepted here (stated, not hidden).  Mean exists only
  for sigma < 1 (exp(mu)*pi*sigma/sin(pi*sigma), else Inf);
  variance only for sigma < 1/2 (else Inf while the mean
  exists, NaN when it does not).  fitdist by maximum
  likelihood with 'Censoring', 'Frequency', 'By' and validated
  'Options'; mle(x,'distribution','loglogistic') too.
  paramci (Wald default, 'lr') and proflik on the fitted
  object.  Generic pdf/cdf/icdf/random('Loglogistic',...)
  forms work, with 'upper' for cdf.
- Loguniform: makedist('Loguniform','Lower',a,'Upper',b),
  defaults 1/4, 0 < Lower < Upper; density proportional to
  1/x on [Lower,Upper].  makedist-only in MATLAB: fitdist
  errors by name.  Generic forms work; paramci/proflik are a
  named error (no fitted object exists).
- PiecewiseLinear: makedist('PiecewiseLinear','x',xs,'Fx',fs),
  default F(0)=0, F(1)=1; cdf linearly connects the knots,
  pdf is the piecewise-constant slope.  Fx(1) > 0 is an atom
  at x(1) and Fx(end) < 1 an atom at x(end) (the ecdf-shaped
  input the docs use); mean/variance include those atoms.
  No generic pdf('PiecewiseLinear',...) form exists in
  MATLAB, so none is added.  fitdist/paramci/proflik error
  by name.

Methods on all three objects: pdf/cdf/icdf/random/mean/var/
std/median/iqr/negloglik/truncate.  Honest remainder:
Multinomial and Pearson are still missing; the exact
mean/variance Inf-vs-NaN convention of MATLAB for
Loglogistic sigma >= 1/2 is unverified (MATLAB is not on this
machine) and follows the moment-existence rule above.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    CANON = {"loglogistic": "Loglogistic",
             "loguniform": "Loguniform",
             "piecewiselinear": "PiecewiseLinear"}
    PARAMS = {"Loglogistic": ["mu", "sigma"],
              "Loguniform": ["Lower", "Upper"],
              "PiecewiseLinear": ["x", "Fx"]}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def scalar(v):
        a = numeric(v)
        if a is None or a.size != 1:
            return None
        return float(a.ravel()[0])

    def fields_dict(s):
        if isinstance(s, StructArray) and s.size == 1:
            return dict(s.data[0][0])
        return {}

    def text(v):
        t = v if isinstance(v, str) else text_of(v)
        return str(t).strip() if t is not None else None

    def parse_pairs(rest, fname):
        if len(rest) % 2:
            err(fname, "گزینه‌های نام-مقدار جفت باشند")
        out = {}
        for i in range(0, len(rest), 2):
            key = text(rest[i])
            if key is None:
                err(fname, "نام گزینه رشته باشد")
            out[key.lower()] = rest[i + 1]
        return out

    # -------------------------------------------------- Options
    def parse_options(value, fname="fitdist"):
        # Gholam: همان قرارداد گام ۱۴۶۹؛ [] یعنی پیش‌فرض و هر
        # فیلد شناخته‌شده نوع‌سنجی می‌شود.
        a = numeric(value)
        if a is not None and a.size == 0:
            return {}
        fields = fields_dict(value)
        if not fields and not isinstance(value, StructArray):
            err(fname, "'Options' باید struct ساختهٔ statset "
                "باشد یا []")
        out = {}
        for key, val in fields.items():
            low = str(key).lower()
            va = numeric(val)
            if va is not None and va.size == 0:
                continue
            if low in ("maxiter", "maxfunevals"):
                v = scalar(val)
                if v is None or v != int(v) or v <= 0:
                    err(fname, f"'{key}' در Options صحیح مثبت باشد")
                out[low] = int(v)
            elif low in ("tolx", "tolfun", "tolbnd", "derivstep",
                         "tune"):
                v = scalar(val)
                if v is None or not math.isfinite(v) or v <= 0:
                    err(fname, f"'{key}' در Options مثبت باشد")
                out[low] = float(v)
            elif low == "display":
                t = text(val)
                if t is None or t.lower() not in (
                        "off", "final", "iter", "none"):
                    err(fname, "'Display' در Options باید 'off' یا "
                        "'final' یا 'iter' باشد")
                out[low] = t.lower()
            elif low in ("toltypefun", "toltypex", "funvalcheck",
                         "robust", "robustwgtfun", "wgtfun",
                         "gradobj", "jacobian", "useparallel",
                         "usesubstreams", "streams", "outputfcn"):
                out[low] = val
            else:
                err(fname, f"فیلد «{key}» در Options شناخته نیست؛ "
                    "با statset بسازش")
        return out

    # -------------------------------------------------- kernels
    def ll_pdf(mu, sigma, xq):
        xq = np.asarray(xq, dtype=float)
        out = np.zeros(xq.shape)
        pos = xq > 0
        if np.any(pos):
            z = (np.log(xq[pos]) - mu) / sigma
            # exp(-z)/(1+exp(-z))^2, overflow-safe
            ez = np.exp(-np.abs(z))
            dens = ez / (1.0 + ez) ** 2
            out[pos] = dens / (sigma * xq[pos])
        return out

    def ll_cdf(mu, sigma, xq):
        xq = np.asarray(xq, dtype=float)
        out = np.zeros(xq.shape)
        pos = xq > 0
        if np.any(pos):
            z = (np.log(xq[pos]) - mu) / sigma
            out[pos] = np.where(
                z >= 0, 1.0 / (1.0 + np.exp(-np.abs(z))),
                np.exp(-np.abs(z)) / (1.0 + np.exp(-np.abs(z))))
        return out

    def ll_icdf(mu, sigma, p):
        p = np.asarray(p, dtype=float)
        out = np.full(p.shape, np.nan)
        ok = (p >= 0) & (p <= 1)
        if np.any(ok):
            pv = p[ok]
            vals = np.empty(pv.shape)
            vals[pv == 0] = 0.0
            vals[pv == 1] = math.inf
            mid = (pv > 0) & (pv < 1)
            vals[mid] = np.exp(
                mu + sigma * np.log(pv[mid] / (1.0 - pv[mid])))
            out[ok] = vals
        return out

    def ll_mean_var(mu, sigma):
        if sigma >= 1.0:
            return math.inf, math.nan
        b = math.pi * sigma
        mean = math.exp(mu) * b / math.sin(b)
        if sigma >= 0.5:
            return mean, math.inf
        var = math.exp(2 * mu) * (2 * b / math.sin(2 * b)
                                  - (b / math.sin(b)) ** 2)
        return mean, var

    def lu_pdf(lo, hi, xq):
        xq = np.asarray(xq, dtype=float)
        return np.where((xq >= lo) & (xq <= hi),
                        1.0 / (np.where(xq > 0, xq, 1.0)
                               * math.log(hi / lo)), 0.0)

    def lu_cdf(lo, hi, xq):
        xq = np.asarray(xq, dtype=float)
        out = np.where(xq >= hi, 1.0, 0.0)
        mid = (xq > lo) & (xq < hi)
        out = np.where(mid, np.log(np.where(mid, xq, lo) / lo)
                       / math.log(hi / lo), out)
        return out

    def lu_icdf(lo, hi, p):
        p = np.asarray(p, dtype=float)
        return np.where((p >= 0) & (p <= 1),
                        lo * (hi / lo) ** np.clip(p, 0, 1), np.nan)

    def lu_mean_var(lo, hi):
        lg = math.log(hi / lo)
        mean = (hi - lo) / lg
        var = (hi * hi - lo * lo) / (2 * lg) - mean * mean
        return mean, var

    def pw_pdf(xs, fs, xq):
        xq = np.asarray(xq, dtype=float)
        slopes = np.diff(fs) / np.diff(xs)
        idx = np.searchsorted(xs, xq, side="right") - 1
        idx = np.clip(idx, 0, len(slopes) - 1)
        inside = (xq >= xs[0]) & (xq <= xs[-1])
        return np.where(inside, slopes[idx], 0.0)

    def pw_cdf(xs, fs, xq):
        xq = np.asarray(xq, dtype=float)
        out = np.interp(xq, xs, fs)
        out = np.where(xq < xs[0], 0.0, out)
        out = np.where(xq >= xs[-1], 1.0, out)
        return out

    def pw_icdf(xs, fs, p):
        p = np.asarray(p, dtype=float)
        out = np.full(p.shape, np.nan)
        ok = (p >= 0) & (p <= 1)
        if np.any(ok):
            pv = p[ok]
            vals = np.interp(pv, fs, xs)
            vals = np.where(pv <= fs[0], xs[0], vals)
            vals = np.where(pv >= fs[-1], xs[-1], vals)
            vals = np.where(pv == 0, xs[0], vals)
            out[ok] = vals
        return out

    def pw_mean_var(xs, fs):
        # Gholam: جرم هر قطعه یکنواخت روی همان قطعه است و جرم
        # دو سر (Fx(1)>0 یا Fx(end)<1) اتم روی گره سر است.
        w = np.diff(fs)
        a, b = xs[:-1], xs[1:]
        mean = float(np.sum(w * (a + b) / 2))
        m2 = float(np.sum(w * (a * a + a * b + b * b) / 3))
        if fs[0] > 0:
            mean += fs[0] * xs[0]
            m2 += fs[0] * xs[0] ** 2
        if fs[-1] < 1:
            mean += (1 - fs[-1]) * xs[-1]
            m2 += (1 - fs[-1]) * xs[-1] ** 2
        return mean, max(m2 - mean * mean, 0.0)

    def raw_pdf(canon, params, xq):
        if canon == "Loglogistic":
            return ll_pdf(params[0], params[1], xq)
        if canon == "Loguniform":
            return lu_pdf(params[0], params[1], xq)
        return pw_pdf(params[0], params[1], xq)

    def raw_cdf(canon, params, xq):
        if canon == "Loglogistic":
            return ll_cdf(params[0], params[1], xq)
        if canon == "Loguniform":
            return lu_cdf(params[0], params[1], xq)
        return pw_cdf(params[0], params[1], xq)

    def raw_icdf(canon, params, p):
        if canon == "Loglogistic":
            return ll_icdf(params[0], params[1], p)
        if canon == "Loguniform":
            return lu_icdf(params[0], params[1], p)
        return pw_icdf(params[0], params[1], p)

    def mean_var(canon, params):
        if canon == "Loglogistic":
            return ll_mean_var(params[0], params[1])
        if canon == "Loguniform":
            return lu_mean_var(params[0], params[1])
        return pw_mean_var(params[0], params[1])

    # -------------------------------------------------- objects
    def input_data_struct(x, cens, freq):
        row = {"data": np.asarray(x, dtype=float).reshape(-1, 1),
               "cens": np.asarray(cens > 0, dtype=bool).reshape(-1, 1),
               "freq": np.asarray(freq, dtype=float).reshape(-1, 1)}
        return StructArray(["data", "cens", "freq"], [[row]])

    def build(canon, params, x=None, cens=None, freq=None):
        mean, var = mean_var(canon, params)
        names = PARAMS[canon]
        if canon == "PiecewiseLinear":
            xs, fs = params
            prow = {"x": np.asarray([xs], dtype=float),
                    "Fx": np.asarray([fs], dtype=float)}
            pvals = np.asarray([np.concatenate([xs, fs])],
                               dtype=float)
            npar = 2.0
        else:
            prow = {k: np.array([[float(v)]])
                    for k, v in zip(names, params)}
            pvals = np.array([params], dtype=float)
            npar = 2.0
        fitted = x is not None
        fields = ["DistributionName"] + names + [
            "ParameterNames", "ParameterValues", "Params",
            "NumParameters"]
        row = {"DistributionName": canon,
               "ParameterNames": CellArray([list(names)]),
               "ParameterValues": pvals,
               "Params": StructArray(list(names), [[prow]]),
               "NumParameters": np.array([[npar]])}
        row.update(prow)
        if fitted:
            fields += ["NumObservations", "NLogL", "Mean",
                       "Variance", "InputData"]
            row["NumObservations"] = np.array(
                [[float(np.sum(freq))]])
            row["NLogL"] = np.array(
                [[float(ll_nll(params, x, cens, freq))]])
            row["Mean"] = np.array([[mean]])
            row["Variance"] = np.array([[var]])
            row["InputData"] = input_data_struct(x, cens, freq)
        else:
            fields += ["IsTruncated", "Mean", "Variance"]
            row["IsTruncated"] = np.array([[0.0]])
            row["Mean"] = np.array([[mean]])
            row["Variance"] = np.array([[var]])
        return StructArray(fields, [[row]])

    def own_pd(v):
        fields = fields_dict(v)
        if not fields or "DistributionName" not in fields:
            return None
        dist = text(fields["DistributionName"])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        return canon, fields

    def params_of(canon, fields):
        if canon == "PiecewiseLinear":
            xs = np.asarray(fields["x"], dtype=float).ravel()
            fs = np.asarray(fields["Fx"], dtype=float).ravel()
            return [xs, fs]
        return [float(np.asarray(fields[k], dtype=float).ravel()[0])
                for k in PARAMS[canon]]

    def trunc_bounds(fields):
        if "Truncation" in fields:
            a = np.asarray(fields["Truncation"], dtype=float).ravel()
            if a.size == 2:
                return float(a[0]), float(a[1])
        return None

    def eval_pdf(canon, fields, xq):
        params = params_of(canon, fields)
        dens = raw_pdf(canon, params, xq)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            mass = float(raw_cdf(canon, params, np.array([[hi]]))
                         - raw_cdf(canon, params, np.array([[lo]])))
            xq = np.asarray(xq, dtype=float)
            dens = np.where((xq >= lo) & (xq <= hi),
                            dens / mass, 0.0)
        return dens

    def eval_cdf(canon, fields, xq):
        params = params_of(canon, fields)
        cdf = raw_cdf(canon, params, xq)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            flo = float(raw_cdf(canon, params, np.array([[lo]])))
            fhi = float(raw_cdf(canon, params, np.array([[hi]])))
            xq = np.asarray(xq, dtype=float)
            cdf = np.clip((cdf - flo) / (fhi - flo), 0.0, 1.0)
            cdf = np.where(xq <= lo, 0.0,
                           np.where(xq >= hi, 1.0, cdf))
        return cdf

    def eval_icdf(canon, fields, p):
        p = np.asarray(p, dtype=float)
        if np.any(~np.isfinite(p)) or np.any(p < 0) \
                or np.any(p > 1):
            err("icdf", "p در بازهٔ [0,1] باشد")
        params = params_of(canon, fields)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            flo = float(raw_cdf(canon, params, np.array([[lo]])))
            fhi = float(raw_cdf(canon, params, np.array([[hi]])))
            return raw_icdf(canon, params, flo + p * (fhi - flo))
        return raw_icdf(canon, params, p)

    def shape_args(args, fname):
        if not args:
            return (1, 1)
        vals = []
        for a in args:
            va = numeric(a)
            if va is None or va.size == 0:
                err(fname, "اندازهٔ خروجی عددی باشد")
            vals.extend(float(v) for v in va.ravel(order="F"))
        if len(vals) == 1:
            vals = [vals[0], vals[0]]
        if any(v != int(v) or v < 0 for v in vals):
            err(fname, "اندازهٔ خروجی صحیح نامنفی باشد")
        return tuple(int(v) for v in vals)

    def eval_random(it, canon, fields, args):
        shape = shape_args(args, "random")
        u = it._rng.random(shape)
        return eval_icdf(canon, fields, u)

    def moments(canon, fields):
        bounds = trunc_bounds(fields)
        if bounds is None:
            return (float(np.asarray(fields["Mean"],
                                     dtype=float).ravel()[0]),
                    float(np.asarray(fields["Variance"],
                                     dtype=float).ravel()[0]))
        from scipy.integrate import quad
        lo, hi = bounds
        # Gholam: نقاط گره PiecewiseLinear شکست انتگرال‌اند؛
        # quad با points آن‌ها را می‌شناسد.
        pts = None
        if canon == "PiecewiseLinear":
            xs = params_of(canon, fields)[0]
            pts = [float(v) for v in xs if lo < v < hi] or None
        m1 = quad(lambda t: t * float(eval_pdf(
            canon, fields, np.array([[t]]))), lo, hi,
            points=pts, limit=200)[0]
        m2 = quad(lambda t: t * t * float(eval_pdf(
            canon, fields, np.array([[t]]))), lo, hi,
            points=pts, limit=200)[0]
        return m1, max(m2 - m1 * m1, 0.0)

    # -------------------------------------------------- Loglogistic fit
    def ll_nll(params, x, cens, freq):
        mu, sigma = params
        if sigma <= 0 or not math.isfinite(mu):
            return math.inf
        lx = np.log(x)
        z = (lx - mu) / sigma
        # log pdf and log survival, overflow-safe
        az = np.abs(z)
        log_dens = (-az - 2 * np.log1p(np.exp(-az))
                    - math.log(sigma) - lx)
        log_surv = np.where(z >= 0,
                            -z - np.log1p(np.exp(-az)),
                            -np.log1p(np.exp(-az)))
        ll = np.where(cens > 0, log_surv, log_dens)
        return float(-np.sum(freq * ll))

    def fit_ll(x, cens, freq, opts):
        from scipy.optimize import minimize
        if np.any(x <= 0):
            err("fitdist", "دادهٔ Loglogistic مثبت باشد")
        lx = np.log(x)
        w = freq
        mu0 = float(np.sum(w * lx) / np.sum(w))
        sd0 = math.sqrt(float(np.sum(w * (lx - mu0) ** 2)
                              / np.sum(w)))
        starts = [(mu0, max(sd0 * math.sqrt(3) / math.pi, 1e-3)),
                  (float(np.median(lx)), 0.5),
                  (mu0, 1.0)]
        maxiter = opts.get("maxiter", 4000)
        best = None
        for m0, s0 in starts:
            theta = np.array([m0, math.log(s0)])

            def objective(t):
                val = ll_nll([t[0], math.exp(t[1])], x, cens, freq)
                return val if math.isfinite(val) else 1e100

            for _ in range(3):
                res = minimize(
                    objective, theta, method="Nelder-Mead",
                    options={"xatol": opts.get("tolx", 1e-11),
                             "fatol": opts.get("tolfun", 1e-11),
                             "maxiter": maxiter,
                             "maxfev": opts.get("maxfunevals",
                                                4000)})
                if np.max(np.abs(res.x - theta)) < 1e-10:
                    theta = res.x
                    break
                theta = res.x
            val = objective(theta)
            if best is None or val < best[0]:
                best = (val, [float(theta[0]),
                              float(math.exp(theta[1]))])
        return best[1]

    def clean_xy(x, omap):
        n = len(x)
        cens = np.zeros(n)
        freq = np.ones(n)
        if "censoring" in omap:
            va = numeric(omap["censoring"])
            if va is None or va.size != n:
                err("fitdist", "'Censoring' برداری هم‌اندازهٔ "
                    "داده باشد")
            cens = va.ravel(order="F")
            if not np.all(np.isin(cens, [0.0, 1.0])):
                err("fitdist", "'Censoring' فقط صفر و یک باشد")
        if "frequency" in omap:
            va = numeric(omap["frequency"])
            if va is None or va.size != n:
                err("fitdist", "'Frequency' برداری هم‌اندازهٔ "
                    "داده باشد")
            freq = va.ravel(order="F")
            if np.any(~np.isfinite(freq)) or np.any(freq < 0) \
                    or np.any(freq != np.round(freq)):
                err("fitdist", "'Frequency' صحیح نامنفی باشد")
        keep = ~np.isnan(x)
        labels = None
        if "by" in omap:
            group = omap["by"]
            ga = numeric(group)
            if ga is not None:
                if ga.size != n:
                    err("fitdist", "'By' هم‌اندازهٔ داده باشد")
                gvals = ga.ravel(order="F")
                keep &= ~np.isnan(gvals)
                labels = [float(v) for v in gvals]
            elif isinstance(group, CellArray):
                cells = [text(c) for row in group.data for c in row]
                if len(cells) != n or any(c is None for c in cells):
                    err("fitdist", "'By' سل‌آرایهٔ رشته‌ها "
                        "هم‌اندازهٔ داده باشد")
                labels = cells
            else:
                err("fitdist", "'By' بردار عددی یا سل‌آرایهٔ "
                    "رشته‌ها باشد")
        x2, cens2, freq2 = x[keep], cens[keep], freq[keep]
        if labels is not None:
            labels = [labels[i] for i in range(n) if keep[i]]
        if len(x2) == 0:
            err("fitdist", "داده‌ای برای برازش نماند")
        return x2, cens2, freq2, labels

    def fit_loglogistic(it, x, rest):
        omap = parse_pairs(rest, "fitdist")
        for key in omap:
            if key not in ("censoring", "frequency", "by",
                           "options"):
                err("fitdist", f"گزینهٔ «{key}» برای fitdist "
                    "Loglogistic نیست")
        opts = parse_options(omap["options"]) \
            if "options" in omap else {}
        x2, cens, freq, labels = clean_xy(x, omap)

        def one(sel):
            params = fit_ll(x2[sel], cens[sel], freq[sel], opts)
            if opts.get("display") in ("final", "iter"):
                it.output.append(
                    "fitdist Loglogistic: mu=%.6g sigma=%.6g"
                    % tuple(params))
            return build("Loglogistic", params, x2[sel],
                         cens[sel], freq[sel])

        if labels is None:
            return one(np.ones(len(x2), dtype=bool))
        objs = [one(np.array([t == lab for t in labels]))
                for lab in sorted(set(labels))]
        return StructArray(list(objs[0].fields),
                           [[fields_dict(o) for o in objs]])

    # -------------------------------------------------- paramci/proflik
    def ll_data(fields):
        inp = fields.get("InputData")
        if not (isinstance(inp, StructArray) and inp.size == 1):
            return None
        row = inp.data[0][0]
        if "data" not in row:
            return None
        x = np.asarray(row["data"], dtype=float).ravel()
        cens = np.asarray(row.get("cens", np.zeros(len(x))),
                          dtype=float).ravel()
        freq = np.asarray(row.get("freq", np.ones(len(x))),
                          dtype=float).ravel()
        return x, cens, freq

    def ll_to_trans(params):
        return np.array([params[0], math.log(params[1])])

    def ll_from_trans(theta):
        return [float(theta[0]), float(math.exp(theta[1]))]

    def ll_cov(params, x, cens, freq):
        theta = ll_to_trans(params)

        def f(t):
            val = ll_nll(ll_from_trans(t), x, cens, freq)
            return val if math.isfinite(val) else 1e100

        h = 4e-4 * np.maximum(1.0, np.abs(theta))
        f0 = f(theta)

        def second(i, j, scale):
            ei = np.zeros(2)
            ei[i] = h[i] * scale
            if i == j:
                return (f(theta + ei) - 2 * f0
                        + f(theta - ei)) / (h[i] * scale) ** 2
            ej = np.zeros(2)
            ej[j] = h[j] * scale
            return (f(theta + ei + ej) - f(theta + ei - ej)
                    - f(theta - ei + ej)
                    + f(theta - ei - ej)) \
                / (4 * h[i] * h[j] * scale ** 2)

        hess = np.empty((2, 2))
        for i in range(2):
            for j in range(i, 2):
                hess[i, j] = hess[j, i] = (
                    4 * second(i, j, 0.5) - second(i, j, 1.0)) / 3
        try:
            cov = np.linalg.inv(hess)
        except np.linalg.LinAlgError:
            return None
        if not np.all(np.isfinite(cov)) \
                or np.any(np.diag(cov) <= 0):
            return None
        return cov

    def profile_nll_ll(params, x, cens, freq, idx, value):
        from scipy.optimize import minimize
        base = list(params)
        base[idx] = value
        theta_full = ll_to_trans(base)
        theta0 = np.delete(theta_full, idx)

        def objective(theta):
            full = np.insert(theta, idx, theta_full[idx])
            val = ll_nll(ll_from_trans(full), x, cens, freq)
            return val if math.isfinite(val) else 1e100

        theta = theta0
        for _ in range(3):
            res = minimize(objective, theta, method="Nelder-Mead",
                           options={"xatol": 1e-11,
                                    "fatol": 1e-11,
                                    "maxiter": 4000})
            if np.max(np.abs(res.x - theta)) < 1e-10:
                theta = res.x
                break
            theta = res.x
        return objective(theta)

    def lr_pair_ll(params, x, cens, freq, idx, alpha, se_trans):
        from scipy import stats as st
        from scipy.optimize import brentq
        nll_min = ll_nll(params, x, cens, freq)
        crit = float(st.chi2.ppf(1 - alpha, 1))
        theta = ll_to_trans(params)

        def g_raw(v):
            return 2 * (profile_nll_ll(params, x, cens, freq,
                                       idx, v) - nll_min) - crit

        def raw_of(theta_i):
            t = theta.copy()
            t[idx] = theta_i
            return ll_from_trans(t)[idx]

        bounds = []
        for sign in (-1, 1):
            step = max(se_trans, 1e-3)
            lo_t, hi_t = theta[idx], None
            width = step
            for _ in range(60):
                cand_t = theta[idx] + sign * width
                if g_raw(raw_of(cand_t)) > 0:
                    hi_t = cand_t
                    break
                lo_t = cand_t
                width *= 2
            if hi_t is None:
                err("paramci", "کران بازهٔ lr پیدا نشد")
            a, b = (hi_t, theta[idx]) if sign < 0 \
                else (theta[idx], hi_t)
            root_t = brentq(lambda t: g_raw(raw_of(t)), a, b,
                            xtol=1e-12, rtol=1e-12)
            bounds.append(raw_of(root_t))
        return bounds[0], bounds[1]

    def paramci_own(it, canon, fields, rest):
        if canon != "Loglogistic":
            err("paramci", f"برای {canon} paramci تعریف نشده "
                "است؛ این توزیع با makedist ساخته می‌شود نه "
                "fitdist")
        if len(rest) % 2:
            err("paramci", "گزینه‌های نام-مقدار جفت باشند")
        alpha, typ, wanted = 0.05, "wald", None
        for i in range(0, len(rest), 2):
            key = (text(rest[i]) or "").lower()
            if key == "alpha":
                alpha = scalar(rest[i + 1])
                if alpha is None or not 0 < alpha < 1:
                    err("paramci", "'Alpha' در بازهٔ (0,1) باشد")
            elif key == "type":
                typ = (text(rest[i + 1]) or "").lower()
                if typ not in ("wald", "lr"):
                    err("paramci", "برای Loglogistic نوع 'Wald' "
                        "یا 'lr' باشد")
            elif key == "parameter":
                one = text(rest[i + 1])
                if one is not None:
                    wanted = [one]
                elif isinstance(rest[i + 1], CellArray):
                    wanted = [text(c) for row in rest[i + 1].data
                              for c in row]
                else:
                    err("paramci", "'Parameter' نام یا سل‌آرایه باشد")
            elif key == "logflag":
                err("paramci", "'LogFlag' برای Loglogistic در این "
                    "لایه نیست؛ بازه روی مقیاس تبدیل‌یافته ساخته "
                    "می‌شود")
            else:
                err("paramci", f"گزینهٔ «{key}» برای paramci نیست")
        data = ll_data(fields)
        if data is None:
            err("paramci", "این شیء InputData ندارد؛ با fitdist "
                "بسازش")
        x, cens, freq = data
        params = params_of(canon, fields)
        theta = ll_to_trans(params)
        cov = ll_cov(params, x, cens, freq)
        if cov is None:
            err("paramci", "ماتریس اطلاعات مشاهده‌شده تکین است")
        se = np.sqrt(np.diag(cov))
        if typ == "wald":
            from scipy import stats as st
            z = float(st.norm.ppf(1 - alpha / 2))
            pairs = []
            for i in range(2):
                lo_t = theta.copy()
                hi_t = theta.copy()
                lo_t[i] -= z * se[i]
                hi_t[i] += z * se[i]
                pairs.append((ll_from_trans(lo_t)[i],
                              ll_from_trans(hi_t)[i]))
        else:
            pairs = [lr_pair_ll(params, x, cens, freq, i, alpha,
                                se[i]) for i in range(2)]
        if wanted is not None:
            cols = []
            for wname in wanted:
                if wname not in PARAMS[canon]:
                    err("paramci", f"پارامتر «{wname}» در "
                        f"Loglogistic نیست؛ پارامترها: "
                        f"{PARAMS[canon]}")
                cols.append(PARAMS[canon].index(wname))
            pairs = [pairs[c] for c in cols]
        return np.array([[lo for lo, _ in pairs],
                         [hi for _, hi in pairs]], dtype=float)

    def proflik_own(it, canon, fields, rest):
        if canon != "Loglogistic":
            err("proflik", f"برای {canon} proflik تعریف نشده "
                "است؛ این توزیع با makedist ساخته می‌شود نه "
                "fitdist")
        if not rest:
            err("proflik", "[nll,param] = proflik(pd,pnum[,values])")
        pnum = scalar(rest[0])
        if pnum is None or pnum != int(pnum) \
                or not 1 <= int(pnum) <= 2:
            err("proflik", "pnum شمارهٔ پارامتر میان 1 و 2 باشد")
        idx = int(pnum) - 1
        data = ll_data(fields)
        if data is None:
            err("proflik", "این شیء InputData ندارد؛ با fitdist "
                "بسازش")
        x, cens, freq = data
        params = params_of(canon, fields)
        rest = list(rest[1:])
        values = None
        if rest and text(rest[0]) is None:
            va = numeric(rest[0])
            if va is None or va.size == 0:
                err("proflik", "values بردار عددی باشد")
            values = va.ravel(order="F")
            rest = rest[1:]
        if len(rest) % 2:
            err("proflik", "گزینه‌های نام-مقدار جفت باشند")
        alpha = 0.05
        for i in range(0, len(rest), 2):
            if (text(rest[i]) or "").lower() != "alpha":
                err("proflik", "فقط 'Alpha' هست")
            alpha = scalar(rest[i + 1])
            if alpha is None or not 0 < alpha < 1:
                err("proflik", "'Alpha' در بازهٔ (0,1) باشد")
        cov = ll_cov(params, x, cens, freq)
        if values is None:
            if cov is None:
                err("proflik", "ماتریس اطلاعات مشاهده‌شده تکین است")
            se = math.sqrt(cov[idx, idx])
            theta = ll_to_trans(params)
            grid = np.linspace(-4, 4, 41)
            values = np.array([
                ll_from_trans(
                    np.where(np.arange(2) == idx,
                             theta[idx] + g * se, theta))[idx]
                for g in grid])
        nll = np.array([profile_nll_ll(params, x, cens, freq,
                                       idx, v)
                        for v in values], dtype=float)
        se = math.sqrt(cov[idx, idx]) if cov is not None else 0.1
        lo, hi = lr_pair_ll(params, x, cens, freq, idx, alpha, se)
        return multi_out(it, [nll.reshape(-1, 1),
                              np.asarray(values, dtype=float)
                              .reshape(-1, 1),
                              np.array([[lo], [hi]], dtype=float)])

    # -------------------------------------------------- handlers
    def check_params(canon, params, fname):
        if canon == "Loglogistic":
            mu, sigma = params
            if not math.isfinite(mu):
                err(fname, "'mu' متناهی باشد")
            if not (sigma > 0 and math.isfinite(sigma)):
                err(fname, "'sigma' مثبت و متناهی باشد")
        elif canon == "Loguniform":
            lo, hi = params
            if not (0 < lo < hi and math.isfinite(hi)):
                err(fname, "در Loguniform باید 0<Lower<Upper باشد")
        else:
            xs, fs = params
            if len(xs) < 2 or len(xs) != len(fs):
                err(fname, "'x' و 'Fx' بردار هم‌اندازه با دست‌کم "
                    "دو گره باشند")
            if not np.all(np.isfinite(xs)) \
                    or np.any(np.diff(xs) <= 0):
                err(fname, "'x' اکیداً صعودی و متناهی باشد")
            if not np.all(np.isfinite(fs)) \
                    or np.any(fs < 0) or np.any(fs > 1) \
                    or np.any(np.diff(fs) < 0):
                err(fname, "'Fx' نامنزولی و در بازهٔ [0,1] باشد")
            if fs[-1] <= 0 or fs[0] >= 1:
                err(fname, "'Fx' باید جرم مثبت داشته باشد")

    def h_makedist(it, args, requested):
        if not args:
            return None
        dist = text(args[0])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        omap = parse_pairs(list(args[1:]), "makedist")
        if canon == "Loglogistic":
            params = [0.0, 1.0]
            for key, val in omap.items():
                if key not in ("mu", "sigma"):
                    err("makedist", f"پارامتر «{key}» در "
                        "Loglogistic نیست؛ پارامترها: mu و sigma")
                v = scalar(val)
                if v is None:
                    err("makedist", f"'{key}' اسکالر باشد")
                params[PARAMS[canon].index(key)] = v
        elif canon == "Loguniform":
            params = [1.0, 4.0]
            for key, val in omap.items():
                if key not in ("lower", "upper"):
                    err("makedist", f"پارامتر «{key}» در "
                        "Loguniform نیست؛ پارامترها: Lower و Upper")
                v = scalar(val)
                if v is None:
                    err("makedist", f"'{key}' اسکالر باشد")
                params[0 if key == "lower" else 1] = v
        else:
            xs = np.array([0.0, 1.0])
            fs = np.array([0.0, 1.0])
            for key, val in omap.items():
                if key not in ("x", "fx"):
                    err("makedist", f"پارامتر «{key}» در "
                        "PiecewiseLinear نیست؛ پارامترها: x و Fx")
                va = numeric(val)
                if va is None or min(va.shape) != 1:
                    err("makedist", f"'{key}' بردار باشد")
                if key == "x":
                    xs = va.ravel(order="F")
                else:
                    fs = va.ravel(order="F")
            params = [xs, fs]
        check_params(canon, params, "makedist")
        return build(canon, params)

    def h_fitdist(it, args, requested):
        if len(args) < 2:
            return None
        dist = text(args[1])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        if canon != "Loglogistic":
            err("fitdist", f"{canon} با fitdist برازش نمی‌شود؛ "
                "با makedist ساخته می‌شود")
        xa = numeric(args[0])
        if xa is None or min(xa.shape) != 1:
            err("fitdist", "داده بردار باشد: "
                "pd = fitdist(x,'Loglogistic')")
        return fit_loglogistic(it, xa.ravel(order="F"),
                               list(args[2:]))

    def generic_own(name, args):
        """pdf('Loglogistic',x,mu,sigma) and kin (not PWLinear)."""
        if len(args) < 2:
            return None
        dist = text(args[0])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None or canon == "PiecewiseLinear":
            return None
        defaults = [0.0, 1.0] if canon == "Loglogistic" \
            else [1.0, 4.0]
        xq = numeric(args[1])
        if xq is None:
            err(name, "x عددی باشد")
        params = list(defaults)
        rest = list(args[2:])
        upper = False
        if rest and (text(rest[-1]) or "").lower() == "upper":
            upper = True
            rest = rest[:-1]
        if len(rest) > 2:
            err(name, f"{canon} دو پارامتر دارد: "
                f"{PARAMS[canon]}")
        for i, v in enumerate(rest):
            sv = scalar(v)
            if sv is None:
                err(name, "پارامترها اسکالر باشند")
            params[i] = sv
        # Gholam: صورت عمومی پارامتر نامعتبر را NaN می‌دهد،
        # همان قرارداد صورت عمومی بقیهٔ توزیع‌ها در این درخت.
        try:
            check_params(canon, params, name)
        except EvalError:
            return np.full(xq.shape, np.nan)
        if name == "pdf":
            return raw_pdf(canon, params, xq)
        if name == "cdf":
            out = raw_cdf(canon, params, xq)
            return 1.0 - out if upper else out
        if name == "icdf":
            return raw_icdf(canon, params, xq)
        return None

    def h_random_generic(it, args):
        if len(args) < 1:
            return None
        dist = text(args[0])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None or canon == "PiecewiseLinear":
            return None
        defaults = [0.0, 1.0] if canon == "Loglogistic" \
            else [1.0, 4.0]
        params = list(defaults)
        rest = list(args[1:])
        if len(rest) >= 3:
            for i in range(2):
                v = scalar(rest[i])
                if v is None:
                    err("random", "پارامترها اسکالر باشند")
                params[i] = v
            rest = rest[2:]
        check_params(canon, params, "random")
        shape = shape_args(rest, "random")
        return raw_icdf(canon, params, it._rng.random(shape))

    def h_mle(it, args, requested):
        if not args:
            return None
        omap = {}
        rest = list(args[1:])
        if len(rest) % 2:
            return None
        for i in range(0, len(rest), 2):
            key = text(rest[i])
            if key is None:
                return None
            omap[key.lower()] = rest[i + 1]
        dist = text(omap.get("distribution", ""))
        if dist is None or dist.lower() != "loglogistic":
            return None
        xa = numeric(args[0])
        if xa is None or min(xa.shape) != 1:
            err("mle", "داده بردار باشد")
        x = xa.ravel(order="F")
        sub = {}
        for key in ("censoring", "frequency"):
            if key in omap:
                sub[key] = omap[key]
        for key in omap:
            if key not in ("distribution", "censoring",
                           "frequency", "options", "start"):
                err("mle", f"گزینهٔ «{key}» برای mle "
                    "Loglogistic نیست")
        opts = parse_options(omap["options"], "mle") \
            if "options" in omap else {}
        x2, cens, freq, _labels = clean_xy(x, sub)
        params = fit_ll(x2, cens, freq, opts)
        return np.array([params], dtype=float)

    def h_method(it, name, args, requested):
        if not args:
            return None
        if name in ("pdf", "cdf", "icdf"):
            gen = generic_own(name, args)
            if gen is not None:
                return gen
        if name == "random":
            gen = h_random_generic(it, args)
            if gen is not None:
                return gen
        own = own_pd(args[0])
        if own is None:
            return None
        canon, fields = own
        if name in ("pdf", "cdf", "icdf"):
            if len(args) < 2:
                err(name, f"{name}(pd,x) مقدار می‌خواهد")
            xq = numeric(args[1])
            if xq is None:
                err(name, "x عددی باشد")
            rest = list(args[2:])
            upper = False
            if rest:
                if name == "cdf" and len(rest) == 1 and (
                        text(rest[0]) or "").lower() == "upper":
                    upper = True
                else:
                    err(name, f"آرگومان اضافه برای {name}(pd,x) نیست")
            if name == "pdf":
                return eval_pdf(canon, fields, xq)
            if name == "cdf":
                out = eval_cdf(canon, fields, xq)
                return 1.0 - out if upper else out
            return eval_icdf(canon, fields, xq)
        if name == "random":
            return eval_random(it, canon, fields, list(args[1:]))
        if name in ("mean", "var", "std", "median", "iqr"):
            if len(args) != 1:
                err(name, f"{name}(pd) یک آرگومان می‌گیرد")
            if name in ("mean", "var", "std"):
                mean, var = moments(canon, fields)
                return np.array([[mean if name == "mean"
                                  else var if name == "var"
                                  else math.sqrt(var)]])
            if name == "median":
                return eval_icdf(canon, fields,
                                 np.array([[0.5]]))
            q = eval_icdf(canon, fields,
                          np.array([[0.25, 0.75]]))
            return np.array([[float(q.ravel()[1] - q.ravel()[0])]])
        if name == "negloglik":
            if len(args) != 2:
                err(name, "negloglik(pd,x) دو آرگومان می‌گیرد")
            xq = numeric(args[1])
            if xq is None:
                err(name, "x عددی باشد")
            dens = eval_pdf(canon, fields, xq)
            with np.errstate(divide="ignore"):
                return np.array([[float(
                    -np.sum(np.log(dens)))]])
        if name == "truncate":
            if len(args) != 3:
                err(name, "truncate(pd,lo,hi) سه آرگومان می‌گیرد")
            lo, hi = scalar(args[1]), scalar(args[2])
            if lo is None or hi is None or not lo < hi:
                err(name, "در truncate باید lo<hi باشد")
            bounds = trunc_bounds(fields)
            if bounds is not None:
                lo, hi = max(lo, bounds[0]), min(hi, bounds[1])
                if not lo < hi:
                    err(name, "برش تازه با برش قبلی اشتراک ندارد")
            # Gholam: برش باید با تکیه‌گاه جرم مثبت داشته باشد،
            # وگرنه چگالی برش‌خورده تعریف نمی‌شود.
            params = params_of(canon, fields)
            mass = float(raw_cdf(canon, params, np.array([[hi]]))
                         - raw_cdf(canon, params, np.array([[lo]])))
            if mass <= 0:
                err(name, "برش با تکیه‌گاه توزیع جرم مشترک ندارد")
            new = dict(fields)
            new["Truncation"] = np.array([[lo, hi]], dtype=float)
            new["IsTruncated"] = np.array([[1.0]])
            mean, var = moments(canon, new)
            new["Mean"] = np.array([[mean]])
            new["Variance"] = np.array([[var]])
            order = [f for f in fields if f != "Truncation"] \
                + ([ "IsTruncated"] if "IsTruncated" not in fields
                   else []) + ["Truncation"]
            return StructArray(order, [[new]])
        if name == "paramci":
            return paramci_own(it, canon, fields, list(args[1:]))
        if name == "proflik":
            return proflik_own(it, canon, fields, list(args[1:]))
        return None

    METHODS = ("pdf", "cdf", "icdf", "random", "mean", "var",
               "std", "median", "iqr", "negloglik", "truncate",
               "paramci", "proflik")

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1470_installed", False):
        _mr._statistics1470_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if guarded(self, name):
                if name == "fitdist":
                    out = h_fitdist(self, list(args), requested)
                    if out is not None:
                        return out
                elif name == "makedist":
                    out = h_makedist(self, list(args), requested)
                    if out is not None:
                        return out
                elif name == "mle":
                    out = h_mle(self, list(args), requested)
                    if out is not None:
                        return out
                elif name in METHODS:
                    out = h_method(self, name, list(args), requested)
                    if out is not None:
                        return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    def entry(name, fn, note=None, arity=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "Statistics"))

    def reg(name):
        def fn(it, a):
            if name == "fitdist":
                out = h_fitdist(it, list(a), 1)
            elif name == "makedist":
                out = h_makedist(it, list(a), 1)
            elif name == "mle":
                out = h_mle(it, list(a), 1)
            else:
                out = h_method(it, name, list(a), 1)
            if out is not None:
                return out
            return ORIG[name](it, list(a))
        return fn

    out = {}
    notes = {
        "fitdist": "توزیع 'Loglogistic' هم برازش می‌شود: "
                   "pd = fitdist(x,'Loglogistic')",
        "makedist": "makedist('Loglogistic','mu',0,'sigma',1) و "
                    "makedist('Loguniform','Lower',1,'Upper',4) و "
                    "makedist('PiecewiseLinear','x',[0 1],'Fx',"
                    "[0 1]) هم ساخته می‌شوند.",
        "pdf": "روی شیء Loglogistic و Loguniform و "
               "PiecewiseLinear و صورت عمومی pdf('Loglogistic',"
               "x,mu,sigma) هم کار می‌کند.",
        "cdf": "روی شیء Loglogistic و Loguniform و "
               "PiecewiseLinear هم کار می‌کند.",
        "icdf": "روی شیء Loglogistic و Loguniform و "
                "PiecewiseLinear هم کار می‌کند.",
        "random": "روی شیء Loglogistic و Loguniform و "
                  "PiecewiseLinear هم کار می‌کند: random(pd,3,1)",
        "paramci": "برای Loglogistic برازش‌شده روش Wald و lr "
                   "هم هست.",
        "proflik": "برای Loglogistic برازش‌شده هم هست.",
        "mle": "mle(x,'distribution','loglogistic') هم هست.",
    }
    for name in ("fitdist", "makedist", "mle") + METHODS:
        if name in ORIG:
            out[name] = entry(name, reg(name), notes.get(name))
    return out
