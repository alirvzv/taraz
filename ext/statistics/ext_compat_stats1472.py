# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۷۱ را می‌بندد:
# صورت بی‌آرگومان makedist که فهرست توزیع‌ها را می‌دهد و
# makedist -reset. هنگام پروب معلوم شد سه نام جدول مستند
# makedist اصلاً ساخته نمی‌شدند: ShiftedExponential و
# ShiftedGamma و ShiftedWeibull (از R2026b) با نام‌های دوم
# Exponential2 و Gamma3 و Weibull3؛ فهرست بی‌آن‌ها دروغ بود،
# پس هر سه با makedist و fitdist و متدهای شیء ساخته شدند و
# فهرست دقیقاً همان ۳۲ نامی است که واقعاً ساخته می‌شوند.
"""Step 1472 (Lane 2, vertical toolbox depth): bare makedist
list form, makedist -reset, and the three Shifted distributions
that the documented makedist table lists but the tree could not
create at all.

Probe witness before this module (tree at step 1471):
y=makedist and makedist -reset errored (undefined variable),
y=makedist() errored (name required), and makedist for
ShiftedExponential/Exponential2, ShiftedGamma/Gamma3 and
ShiftedWeibull/Weibull3 all errored, while the other 29
documented names created objects.  Guard:
tests/statistics/test_vertical1472.py, which also checks that
every name in the returned list really creates an object, so
the list cannot drift from reality.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1472 sorts after _stats1471, so this
module's call_named wrapper is the outermost statistics wrapper.
mr.py untouched.  Bare `list = makedist` works because the
registered arity minimum is 0, which is the tree's existing
bare zero-input builtin rule; a user variable named makedist
still wins, as in MATLAB.

Documented semantics added (MathWorks makedist page, R2026b
table; no MATLAB code copied):

- list = makedist and makedist() return a cell array of the
  32 distribution names makedist can create, in the documented
  table order, canonical spelling.  makedist('-reset')
  returns the same list (there is no prob namespace to rescan
  here, so the list is rebuilt from the same table).  The
  command form `makedist -reset` still parses as subtraction:
  the command-syntax word list lives in mr.py, which only the
  compatibility lane touches, so that form is a named
  remainder for lane 1, not silently claimed here.
- ShiftedExponential / Exponential2: parameters mu (mean of
  the unshifted exponential, default 1) and theta (location,
  default 0); support x >= theta, mean mu+theta.
- ShiftedGamma / Gamma3: a, b, theta (defaults 1, 1, 0);
  x-theta is Gamma(a,b).
- ShiftedWeibull / Weibull3: A, B, theta (defaults 1, 1, 0);
  x-theta is Weibull(A,B) in the tree's A-scale/B-shape
  convention.
- Object methods pdf/cdf/icdf/random/mean/var/std/median/iqr/
  negloglik/truncate, generic pdf/cdf/icdf/random forms with
  'upper' for cdf, and fitdist by maximum likelihood with
  'Censoring', 'Frequency', 'By' and validated 'Options'.
  ShiftedExponential MLE is exact (theta = smallest uncensored
  observation, mu = weighted mean excess per uncensored
  observation).  ShiftedGamma/ShiftedWeibull MLE is numerical
  multi-start over (log positive params, theta) with theta
  held strictly below the smallest uncensored observation.
  paramci (Wald default, 'lr') and proflik work on fitted
  objects through the same profile machinery.

Honest remainder (MATLAB is not on this machine): the casing
and order of the bare list (canonical documented names here;
older MATLAB printed lowercase codes), the ShiftedWeibull
parameter names A/B/theta (inferred from the Weibull A/B
convention and the documented theta), the defaults (1/0
pattern of the unshifted families), and the exact fitdist
estimator for the three-parameter families, whose likelihood
is unbounded as theta approaches the sample minimum with
shape below 1 -- the numerical MLE here keeps theta strictly
below the minimum and reports the best interior optimum found,
which is stated, not hidden.  paramci for the
ShiftedExponential theta is a Wald interval from the observed
information even though theta sits on the boundary of the
support; treat that one interval with care.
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

    # Gholam: جدول مستند makedist به همان ترتیب؛ گارد هر نام را
    # واقعاً می‌سازد تا فهرست از واقعیت جدا نشود.
    DIST_LIST = [
        "Beta", "Binomial", "BirnbaumSaunders", "Burr",
        "Exponential", "ExtremeValue", "Gamma",
        "GeneralizedExtremeValue", "GeneralizedPareto",
        "HalfNormal", "InverseGaussian", "Logistic",
        "Loglogistic", "Lognormal", "Loguniform", "Multinomial",
        "Nakagami", "NegativeBinomial", "Normal", "Pearson",
        "PiecewiseLinear", "Poisson", "Rayleigh", "Rician",
        "ShiftedExponential", "ShiftedGamma", "ShiftedWeibull",
        "Stable", "tLocationScale", "Triangular", "Uniform",
        "Weibull",
    ]
    CANON = {"shiftedexponential": "ShiftedExponential",
             "exponential2": "ShiftedExponential",
             "shiftedgamma": "ShiftedGamma",
             "gamma3": "ShiftedGamma",
             "shiftedweibull": "ShiftedWeibull",
             "weibull3": "ShiftedWeibull"}
    PARAMS = {"ShiftedExponential": ["mu", "theta"],
              "ShiftedGamma": ["a", "b", "theta"],
              "ShiftedWeibull": ["A", "B", "theta"]}
    DEFAULTS = {"ShiftedExponential": [1.0, 0.0],
                "ShiftedGamma": [1.0, 1.0, 0.0],
                "ShiftedWeibull": [1.0, 1.0, 0.0]}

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

    def parse_options(value, fname="fitdist"):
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
    def check_params(canon, params, fname):
        names = PARAMS[canon]
        for nm, v in zip(names, params):
            if not math.isfinite(v):
                err(fname, f"'{nm}' متناهی باشد")
            if nm != "theta" and v <= 0:
                err(fname, f"'{nm}' مثبت باشد")

    def params_valid(canon, params):
        return all(math.isfinite(v) and (nm == "theta" or v > 0)
                   for nm, v in zip(PARAMS[canon], params))

    def scipy_dist(canon, params):
        from scipy import stats as st
        if canon == "ShiftedExponential":
            return st.expon(scale=params[0])
        if canon == "ShiftedGamma":
            return st.gamma(params[0], scale=params[1])
        return st.weibull_min(params[1], scale=params[0])

    def raw_pdf(canon, params, xq):
        xq = np.asarray(xq, dtype=float)
        return scipy_dist(canon, params).pdf(xq - params[-1])

    def raw_cdf(canon, params, xq):
        xq = np.asarray(xq, dtype=float)
        return scipy_dist(canon, params).cdf(xq - params[-1])

    def raw_icdf(canon, params, p):
        p = np.asarray(p, dtype=float)
        out = np.full(p.shape, np.nan)
        ok = (p >= 0) & (p <= 1)
        if np.any(ok):
            out[ok] = params[-1] + scipy_dist(
                canon, params).ppf(np.clip(p[ok], 0, 1))
        return out

    def raw_mean_var(canon, params):
        if canon == "ShiftedExponential":
            mu, theta = params
            return theta + mu, mu * mu
        if canon == "ShiftedGamma":
            a, b, theta = params
            return theta + a * b, a * b * b
        A, B, theta = params
        g1 = math.gamma(1.0 + 1.0 / B)
        g2 = math.gamma(1.0 + 2.0 / B)
        return theta + A * g1, A * A * (g2 - g1 * g1)

    def build(canon, params, x=None, cens=None, freq=None):
        names = PARAMS[canon]
        mean, var = raw_mean_var(canon, params)
        prow = {k: np.array([[float(v)]])
                for k, v in zip(names, params)}
        fields = ["DistributionName"] + names + [
            "ParameterNames", "ParameterValues", "Params",
            "NumParameters"]
        row = {"DistributionName": canon,
               "ParameterNames": CellArray([list(names)]),
               "ParameterValues": np.array([params], dtype=float),
               "Params": StructArray(list(names), [[prow]]),
               "NumParameters": np.array([[float(len(names))]])}
        row.update(prow)
        if x is not None:
            fields += ["NumObservations", "NLogL"]
            row["NumObservations"] = np.array(
                [[float(np.sum(freq))]])
            row["NLogL"] = np.array(
                [[nll(canon, params, x, cens, freq)]])
        fields += ["IsTruncated", "Mean", "Variance"]
        row["IsTruncated"] = np.array([[0.0]])
        row["Mean"] = np.array([[mean]])
        row["Variance"] = np.array([[var]])
        if x is not None:
            fields += ["InputData"]
            irow = {"data": np.asarray(x, dtype=float).reshape(-1, 1),
                    "cens": np.asarray(cens, dtype=float).reshape(-1, 1),
                    "freq": np.asarray(freq, dtype=float).reshape(-1, 1)}
            row["InputData"] = StructArray(
                ["data", "cens", "freq"], [[irow]])
        return StructArray(fields, [[row]])

    def params_of(canon, fields):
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
            mass = float((raw_cdf(canon, params, np.array([[hi]]))
                         - raw_cdf(canon, params,
                                   np.array([[lo]]))).ravel()[0])
            dens = np.where((xq >= lo) & (xq <= hi),
                            dens / mass, 0.0)
        return dens

    def eval_cdf(canon, fields, xq):
        params = params_of(canon, fields)
        out = raw_cdf(canon, params, xq)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            flo = float(raw_cdf(canon, params,
                            np.array([[lo]])).ravel()[0])
            fhi = float(raw_cdf(canon, params,
                            np.array([[hi]])).ravel()[0])
            out = np.clip((out - flo) / (fhi - flo), 0.0, 1.0)
            out = np.where(xq <= lo, 0.0,
                           np.where(xq >= hi, 1.0, out))
        return out

    def eval_icdf(canon, fields, p):
        if np.any(~np.isfinite(p)) or np.any(p < 0) \
                or np.any(p > 1):
            err("icdf", "p در بازهٔ [0,1] باشد")
        params = params_of(canon, fields)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            flo = float(raw_cdf(canon, params,
                            np.array([[lo]])).ravel()[0])
            fhi = float(raw_cdf(canon, params,
                            np.array([[hi]])).ravel()[0])
            p = flo + p * (fhi - flo)
        return raw_icdf(canon, params, p)

    def moments(canon, fields):
        bounds = trunc_bounds(fields)
        if bounds is None:
            return raw_mean_var(canon, params_of(canon, fields))
        from scipy.integrate import quad
        lo, hi = bounds
        m1 = quad(lambda t: t * float(eval_pdf(
            canon, fields, np.array([[t]])).ravel()[0]), lo, hi, limit=200)[0]
        m2 = quad(lambda t: t * t * float(eval_pdf(
            canon, fields, np.array([[t]])).ravel()[0]), lo, hi, limit=200)[0]
        return m1, max(m2 - m1 * m1, 0.0)

    # -------------------------------------------------- fitting
    def nll(canon, params, x, cens, freq):
        if not params_valid(canon, params):
            return math.inf
        d = scipy_dist(canon, params)
        y = x - params[-1]
        with np.errstate(divide="ignore", invalid="ignore"):
            ll = np.where(cens > 0, d.logsf(y), d.logpdf(y))
        if np.any(~np.isfinite(ll) & (freq > 0)):
            # Gholam: مشاهدهٔ بیرون تکیه‌گاه یعنی درست‌نمایی صفر؛
            # سانسورشدهٔ زیر theta هم همین‌طور.
            bad = ~np.isfinite(ll) & (freq > 0)
            if np.any(ll[bad] == math.inf):
                return -math.inf
            return math.inf
        return float(-np.sum(freq * ll))

    def to_trans(canon, params):
        return np.array([math.log(v) if nm != "theta" else v
                         for nm, v in zip(PARAMS[canon], params)],
                        dtype=float)

    def from_trans(canon, theta):
        return [float(math.exp(v)) if nm != "theta" else float(v)
                for nm, v in zip(PARAMS[canon], theta)]

    def fit_numeric(canon, x, cens, freq, opts):
        from scipy.optimize import minimize
        unc = (cens == 0) & (freq > 0)
        if not np.any(unc):
            err("fitdist", "دادهٔ سانسورنشده‌ای برای برازش نیست")
        xmin = float(np.min(x[unc]))
        wmean = float(np.sum(freq * x) / np.sum(freq))
        wsd = math.sqrt(max(float(
            np.sum(freq * (x - wmean) ** 2) / np.sum(freq)), 1e-12))
        starts = []
        for gap in (0.05, 0.5, 1.5):
            theta0 = xmin - gap * wsd
            excess = max(wmean - theta0, 1e-6)
            if canon == "ShiftedGamma":
                a0 = min(max((excess / wsd) ** 2, 0.1), 100.0)
                starts.append([a0, excess / a0, theta0])
            else:
                starts.append([excess / 0.886226925452758,
                               2.0, theta0])
                starts.append([excess, 1.0, theta0])
        maxiter = opts.get("maxiter", 4000)
        best = None
        for start in starts:
            theta = to_trans(canon, start)

            def objective(t):
                params = from_trans(canon, t)
                # Gholam: theta اکیداً زیر کمینهٔ سانسورنشده
                # می‌ماند؛ وگرنه چگالی روی تکیه‌گاه تعریف نیست.
                if params[-1] >= xmin:
                    return 1e100 + 1e6 * (params[-1] - xmin + 1)
                val = nll(canon, params, x, cens, freq)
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
                best = (val, from_trans(canon, theta))
        if best is None or not math.isfinite(best[0]) \
                or best[0] >= 1e99:
            err("fitdist", f"برازش {canon} همگرا نشد")
        return best[1]

    def fit_params(canon, x, cens, freq, opts):
        if canon == "ShiftedExponential":
            unc = (cens == 0) & (freq > 0)
            if not np.any(unc):
                err("fitdist", "دادهٔ سانسورنشده‌ای برای برازش نیست")
            theta = float(np.min(x[unc]))
            # Gholam: MLE دقیق نمایی جابه‌جاشده؛ سانسورشده‌ها در
            # صورت کسر می‌آیند و فقط سانسورنشده‌ها در مخرج.
            mu = float(np.sum(freq * (x - theta))
                       / np.sum(freq[unc]))
            if mu <= 0:
                err("fitdist", "همهٔ داده‌ها یک مقدارند؛ mu صفر "
                    "می‌شود و برازش معنا ندارد")
            return [mu, theta]
        return fit_numeric(canon, x, cens, freq, opts)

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
        if len(x2) == 0 or np.sum(freq2) == 0:
            err("fitdist", "داده‌ای برای برازش نماند")
        return x2, cens2, freq2, labels

    def h_fitdist(it, args, requested):
        if len(args) < 2:
            return None
        dist = text(args[1])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        xa = numeric(args[0])
        if xa is None or min(xa.shape) != 1:
            err("fitdist", "داده بردار ستونی باشد")
        x = xa.ravel(order="F")
        omap = parse_pairs(list(args[2:]), "fitdist")
        for key in omap:
            if key not in ("censoring", "frequency", "by",
                           "options"):
                err("fitdist", f"گزینهٔ «{key}» برای fitdist "
                    f"{canon} نیست")
        opts = parse_options(omap["options"]) \
            if "options" in omap else {}
        x2, cens, freq, labels = clean_xy(x, omap)

        def one(sel):
            params = fit_params(canon, x2[sel], cens[sel],
                                freq[sel], opts)
            if opts.get("display") in ("final", "iter"):
                it.output.append(
                    "fitdist %s: %s" % (canon, " ".join(
                        "%s=%.6g" % kv for kv in
                        zip(PARAMS[canon], params))))
            return build(canon, params, x2[sel], cens[sel],
                         freq[sel])

        if labels is None:
            return one(np.ones(len(x2), dtype=bool))
        objs = [one(np.array([t == lab for t in labels]))
                for lab in sorted(set(labels))]
        # Gholam: قرارداد گام ۱۴۷۰ برای By: آرایهٔ struct و
        # خروجی‌های اضافهٔ gn/gl را لایهٔ زیرین می‌دهد؛ این‌جا
        # فقط وقتی یک خروجی خواسته شده آرایه برمی‌گردد.
        if requested > 1:
            gn = CellArray([[lab] for lab in sorted(set(labels))]) \
                if labels and isinstance(labels[0], str) else \
                np.array(sorted(set(labels)), dtype=float) \
                .reshape(-1, 1)
            gl = gn
            return multi_out(it, [
                StructArray(list(objs[0].fields),
                            [[fields_dict(o) for o in objs]]),
                gn, gl][:requested])
        return StructArray(list(objs[0].fields),
                           [[fields_dict(o) for o in objs]])

    # -------------------------------------------------- paramci/proflik
    def input_data(fields):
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

    def cov_trans(canon, params, x, cens, freq):
        theta = to_trans(canon, params)
        k = len(theta)

        def f(t):
            val = nll(canon, from_trans(canon, t), x, cens, freq)
            return val if math.isfinite(val) else 1e100

        h = 4e-4 * np.maximum(1.0, np.abs(theta))
        f0 = f(theta)

        def second(i, j, scale):
            ei = np.zeros(k)
            ei[i] = h[i] * scale
            if i == j:
                return (f(theta + ei) - 2 * f0
                        + f(theta - ei)) / (h[i] * scale) ** 2
            ej = np.zeros(k)
            ej[j] = h[j] * scale
            return (f(theta + ei + ej) - f(theta + ei - ej)
                    - f(theta - ei + ej)
                    + f(theta - ei - ej)) \
                / (4 * h[i] * h[j] * scale ** 2)

        hess = np.empty((k, k))
        for i in range(k):
            for j in range(i, k):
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

    def profile_nll(canon, params, x, cens, freq, idx, value):
        from scipy.optimize import minimize
        base = list(params)
        base[idx] = value
        theta_full = to_trans(canon, base)
        theta0 = np.delete(theta_full, idx)

        def objective(theta):
            full = np.insert(theta, idx, theta_full[idx])
            val = nll(canon, from_trans(canon, full), x, cens, freq)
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

    def lr_pair(canon, params, x, cens, freq, idx, alpha, se_trans):
        from scipy import stats as st
        from scipy.optimize import brentq
        nll_min = nll(canon, params, x, cens, freq)
        crit = float(st.chi2.ppf(1 - alpha, 1))
        theta = to_trans(canon, params)

        def raw_of(theta_i):
            t = theta.copy()
            t[idx] = theta_i
            return from_trans(canon, t)[idx]

        def g_raw(v):
            return 2 * (profile_nll(canon, params, x, cens, freq,
                                    idx, v) - nll_min) - crit

        bounds = []
        for sign in (-1, 1):
            step = max(se_trans, 1e-3)
            hi_t = None
            width = step
            for _ in range(60):
                cand_t = theta[idx] + sign * width
                if g_raw(raw_of(cand_t)) > 0:
                    hi_t = cand_t
                    break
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
                    err("paramci", f"برای {canon} نوع 'Wald' "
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
            else:
                err("paramci", f"گزینهٔ «{key}» برای paramci نیست")
        data = input_data(fields)
        if data is None:
            err("paramci", "این شیء InputData ندارد؛ با fitdist "
                "بسازش")
        x, cens, freq = data
        params = params_of(canon, fields)
        theta = to_trans(canon, params)
        cov = cov_trans(canon, params, x, cens, freq)
        if cov is None:
            err("paramci", "ماتریس اطلاعات مشاهده‌شده تکین است")
        se = np.sqrt(np.diag(cov))
        k = len(params)
        if typ == "wald":
            from scipy import stats as st
            z = float(st.norm.ppf(1 - alpha / 2))
            pairs = []
            for i in range(k):
                lo_t = theta.copy()
                hi_t = theta.copy()
                lo_t[i] -= z * se[i]
                hi_t[i] += z * se[i]
                pairs.append((from_trans(canon, lo_t)[i],
                              from_trans(canon, hi_t)[i]))
        else:
            pairs = [lr_pair(canon, params, x, cens, freq, i,
                             alpha, se[i]) for i in range(k)]
        if wanted is not None:
            cols = []
            for wname in wanted:
                if wname not in PARAMS[canon]:
                    err("paramci", f"پارامتر «{wname}» در "
                        f"{canon} نیست؛ پارامترها: "
                        f"{PARAMS[canon]}")
                cols.append(PARAMS[canon].index(wname))
            pairs = [pairs[c] for c in cols]
        return np.array([[lo for lo, _ in pairs],
                         [hi for _, hi in pairs]], dtype=float)

    def proflik_own(it, canon, fields, rest):
        if not rest:
            err("proflik", "[nll,param] = proflik(pd,pnum[,values])")
        k = len(PARAMS[canon])
        pnum = scalar(rest[0])
        if pnum is None or pnum != int(pnum) \
                or not 1 <= int(pnum) <= k:
            err("proflik", f"pnum شمارهٔ پارامتر میان 1 و {k} باشد")
        idx = int(pnum) - 1
        data = input_data(fields)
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
        cov = cov_trans(canon, params, x, cens, freq)
        if values is None:
            if cov is None:
                err("proflik", "ماتریس اطلاعات مشاهده‌شده تکین است")
            se = math.sqrt(cov[idx, idx])
            theta = to_trans(canon, params)
            values = np.array([
                from_trans(canon, np.where(
                    np.arange(k) == idx,
                    theta[idx] + g * se, theta))[idx]
                for g in np.linspace(-4, 4, 41)])
        nlls = np.array([profile_nll(canon, params, x, cens, freq,
                                     idx, v) for v in values],
                        dtype=float)
        se = math.sqrt(cov[idx, idx]) if cov is not None else 0.1
        lo, hi = lr_pair(canon, params, x, cens, freq, idx, alpha,
                         se)
        return multi_out(it, [nlls.reshape(-1, 1),
                              np.asarray(values, dtype=float)
                              .reshape(-1, 1),
                              np.array([[lo], [hi]], dtype=float)])

    # -------------------------------------------------- handlers
    def dist_list():
        return CellArray([list(DIST_LIST)])

    def h_makedist(it, args, requested):
        if not args:
            return dist_list()
        dist = text(args[0])
        if dist is None:
            return None
        if dist.lower() == "-reset":
            if len(args) > 1:
                err("makedist", "makedist -reset آرگومان اضافه "
                    "نمی‌گیرد")
            return dist_list()
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        omap = parse_pairs(list(args[1:]), "makedist")
        names = PARAMS[canon]
        params = list(DEFAULTS[canon])
        lower = {nm.lower(): i for i, nm in enumerate(names)}
        for key, val in omap.items():
            if key not in lower:
                err("makedist", f"پارامتر «{key}» در {canon} "
                    f"نیست؛ پارامترها: {' و '.join(names)}")
            v = scalar(val)
            if v is None:
                err("makedist", f"'{key}' اسکالر باشد")
            params[lower[key]] = v
        check_params(canon, params, "makedist")
        return build(canon, params)

    def generic_own(name, args):
        if len(args) < 2:
            return None
        dist = text(args[0])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        xq = numeric(args[1])
        if xq is None:
            err(name, "x عددی باشد")
        params = list(DEFAULTS[canon])
        rest = list(args[2:])
        upper = False
        if rest and (text(rest[-1]) or "").lower() == "upper":
            upper = True
            rest = rest[:-1]
        if len(rest) > len(params):
            err(name, f"{canon} {len(params)} پارامتر دارد: "
                f"{' و '.join(PARAMS[canon])}")
        for i, v in enumerate(rest):
            sv = scalar(v)
            if sv is None:
                err(name, "پارامترها اسکالر باشند")
            params[i] = sv
        # Gholam: صورت عمومی پارامتر نامعتبر را NaN می‌دهد،
        # همان قرارداد صورت عمومی بقیهٔ توزیع‌ها در این درخت.
        if not params_valid(canon, params):
            return np.full(xq.shape, np.nan)
        if name == "pdf":
            return raw_pdf(canon, params, xq)
        if name == "cdf":
            out = raw_cdf(canon, params, xq)
            return 1.0 - out if upper else out
        if name == "icdf":
            return raw_icdf(canon, params, xq)
        return None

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

    def h_random_generic(it, args):
        if not args:
            return None
        dist = text(args[0])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        params = list(DEFAULTS[canon])
        rest = list(args[1:])
        if len(rest) > len(params):
            for i in range(len(params)):
                v = scalar(rest[i])
                if v is None:
                    err("random", "پارامترها اسکالر باشند")
                params[i] = v
            rest = rest[len(params):]
        check_params(canon, params, "random")
        shape = shape_args(rest, "random")
        return raw_icdf(canon, params, it._rng.random(shape))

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
            shape = shape_args(list(args[1:]), "random")
            return eval_icdf(canon, fields, it._rng.random(shape))
        if name in ("mean", "var", "std", "median", "iqr"):
            if len(args) != 1:
                err(name, f"{name}(pd) یک آرگومان می‌گیرد")
            if name in ("mean", "var", "std"):
                mean, var = moments(canon, fields)
                return np.array([[mean if name == "mean"
                                  else var if name == "var"
                                  else math.sqrt(var)]])
            if name == "median":
                return eval_icdf(canon, fields, np.array([[0.5]]))
            q = eval_icdf(canon, fields, np.array([[0.25, 0.75]]))
            return np.array([[float(q.ravel()[1] - q.ravel()[0])]])
        if name == "negloglik":
            if len(args) != 2:
                err(name, "negloglik(pd,x) دو آرگومان می‌گیرد")
            xq = numeric(args[1])
            if xq is None:
                err(name, "x عددی باشد")
            dens = eval_pdf(canon, fields, xq)
            with np.errstate(divide="ignore"):
                return np.array([[float(-np.sum(np.log(dens)))]])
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
            params = params_of(canon, fields)
            mass = float((raw_cdf(canon, params, np.array([[hi]]))
                         - raw_cdf(canon, params,
                                   np.array([[lo]]))).ravel()[0])
            if mass <= 0:
                err(name, "برش با تکیه‌گاه توزیع جرم مشترک ندارد")
            new = dict(fields)
            new["Truncation"] = np.array([[lo, hi]], dtype=float)
            new["IsTruncated"] = np.array([[1.0]])
            mean, var = moments(canon, new)
            new["Mean"] = np.array([[mean]])
            new["Variance"] = np.array([[var]])
            order = [f for f in fields if f != "Truncation"] \
                + (["IsTruncated"] if "IsTruncated" not in fields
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

    if not getattr(_mr, "_statistics1472_installed", False):
        _mr._statistics1472_installed = True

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
            else:
                out = h_method(it, name, list(a), 1)
            if out is not None:
                return out
            return ORIG[name](it, list(a))
        return fn

    out = {}
    notes = {
        "fitdist": "ShiftedExponential و ShiftedGamma و "
                   "ShiftedWeibull هم با fitdist برازش می‌شوند.",
        "makedist": "list = makedist فهرست ۳۲ توزیع را می‌دهد؛ "
                    "makedist('ShiftedGamma','a',2,'b',1,"
                    "'theta',0.5) و نام‌های دوم Exponential2 و "
                    "Gamma3 و Weibull3 هم ساخته می‌شوند.",
        "pdf": "روی شیء ShiftedExponential و ShiftedGamma و "
               "ShiftedWeibull و صورت عمومی pdf('Gamma3',x,a,b,"
               "theta) هم کار می‌کند.",
        "cdf": "روی شیء توزیع‌های Shifted هم کار می‌کند.",
        "icdf": "روی شیء توزیع‌های Shifted هم کار می‌کند.",
        "random": "روی شیء توزیع‌های Shifted هم کار می‌کند: "
                  "random(pd,10,1)",
        "paramci": "برای توزیع‌های Shifted برازش‌شده هم هست.",
        "proflik": "برای توزیع‌های Shifted برازش‌شده هم هست.",
    }
    for name in ("fitdist", "makedist") + METHODS:
        if name in ORIG:
            # Gholam: کمینهٔ صفر برای makedist همان قانون صورت
            # بی‌پرانتز درخت است؛ list = makedist با آن کار
            # می‌کند و متغیر هم‌نام کاربر همچنان جلو می‌افتد.
            arity = (0, 1) if name == "makedist" else None
            out[name] = entry(name, reg(name), notes.get(name),
                              arity=arity)
    return out
