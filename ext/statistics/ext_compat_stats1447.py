# -*- coding: utf-8 -*-
"""Step 1447 (Lane 2, vertical toolbox depth): fitdist InputData
storage + paramci Wald/lr + proflik + fitdist Censoring /
Frequency / By options.

Before this module fitdist objects stored no input data at all
(the gap named in the step-1403 and step-1441 notes), so paramci
'Type','Wald' and 'Type','lr' raised a named not-built error,
proflik was an undefined function, and the documented fitdist
name-values 'Censoring', 'Frequency' and 'By' errored in the core
and step-1380 owners.  Guard: tests/statistics/
test_vertical1447.py, 80 cases, 23/80 before (error and
regression cases only) and 80/80 after.

Why the file name: ext modules load with ext_compat* last, in
basename order inside each group (mr._ext_module_paths).  The
_stats suffix sorts this module after the numbered ext_compat
modules and after ext_compat_stats1441, so it sits on top of
ext_statistics1380 (fitdist for fourteen distributions, via a
call_named wrapper), ext_statistics1312 (fitdist parameter
fields, also call_named) and ext_statistics1403 (paramci exact).
Like steps 1312/1380 it patches Interpreter.call_named (only
fitdist is intercepted, everything else delegates) because the
step-1380 names never reach the BUILTINS registry entry; it also
registers fitdist/paramci/proflik entries, capturing the
predecessors as ORIG.  No shared index edited; mr.py untouched.

Documented semantics added (MathWorks fitdist / paramci /
proflik pages; no MATLAB code copied):

- fitdist stores InputData on the object: a struct with fields
  data (column vector of the observations used; NaN rows are
  dropped, as in the fit itself), cens (logical right-censoring
  flags) and freq (observation frequencies).  Plain fits are
  delegated unchanged to the existing owners and only enriched.
- 'Frequency',f: nonnegative integer weights, exactly repeated
  observations (fitted by expansion through the existing owners,
  so parameter conventions match plain fitdist; a weighted
  numeric fit only when the expansion would exceed five million
  rows).  NumObservations is sum(freq); InputData keeps the
  original x and f.
- 'Censoring',c: logical vector, 1 marks a right-censored
  observation.  Fitted by maximising the exact censored
  loglikelihood sum(freq * ((1-c)*logpdf + c*logsf)) over the
  free parameters (positive parameters in log space), starting
  from the plain fit.  Continuous distributions only; discrete
  ones (Binomial, Poisson, NegativeBinomial) and Uniform (whose
  MLE sits on the support boundary) raise a named error.
- 'By',g: one fitted object per group, returned as a 1-by-G
  struct array in sorted group order; g numeric or cellstr.
  Combines with Censoring/Frequency/NTrials.
- paramci(pd,...) 'Type','Wald': estimate +- z*SE with SE from
  the inverse observed information of the stored data
  (censoring/frequency included); parameters restricted to be
  positive get the interval on the log scale by default, as
  documented, and 'LogFlag' (scalar or per-parameter logical)
  overrides.  'Type','lr': profile-likelihood interval,
  {v : 2*(profile NLL(v) - NLL at MLE) <= chi2inv(1-Alpha,1)},
  profiling the remaining free parameters numerically.  Type
  defaults to 'exact' for the six step-1403 distributions
  (delegated unchanged) and to 'Wald' for the others, as
  documented.  Fixed parameters (Binomial N, GeneralizedPareto
  theta, HalfNormal mu) get NaN columns.  Wald/lr on an object
  without InputData (makedist, pre-1447) raise a named error.
- [nll,param,ci] = proflik(pd,pnum[,values][,'Alpha',a]):
  negative profile loglikelihood at the given parameter values
  (default grid: 41 points spanning estimate +- 4 SE, log-spaced
  for positive parameters); ci is the lr interval at Alpha
  (default 0.05).  pnum is the documented parameter number;
  fixed parameters and out-of-range pnum raise named errors.

Oracles in the guard, independent of this path: hand-written
Normal/Exponential/Weibull logpdf/logsf formulas profiled and
root-found in the test, closed-form censored Exponential,
expanded-sample equivalence for Frequency, and Monte Carlo
coverage of the Wald interval for a Weibull shape.

Honest remainder: the exact default proflik grid and whether ci
is returned without 'Alpha' are unverified against MATLAB (not
on this machine); the grid choice is stated above and the
profile values themselves are exact.  Whether MATLAB drops
NaN-group rows under 'By' is likewise unverified; rows with NaN
x or NaN group are dropped here.  'Options' (statset) is not
supported and raises a named error.  Uniform Wald/lr/proflik
raise a named error (boundary MLE, no regular information).
Core fitdist stores the MLE sigma for Normal/Lognormal where
documented MATLAB stores the unbiased s for uncensored data
(step-1403 note); Wald/lr here use the stored estimate with the
stored data, so they are internally consistent either way.
No new dependency beyond numpy/scipy.
"""

import math


def register(H):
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

    # canon -> (parameter names, positive indices, fixed indices,
    #           discrete, censorable)
    SPEC = {
        "Normal": (["mu", "sigma"], {1}, set(), False, True),
        "Exponential": (["mu"], {0}, set(), False, True),
        "Weibull": (["a", "b"], {0, 1}, set(), False, True),
        "Gamma": (["a", "b"], {0, 1}, set(), False, True),
        "Lognormal": (["mu", "sigma"], {1}, set(), False, True),
        "Beta": (["a", "b"], {0, 1}, set(), False, True),
        "Poisson": (["lambda"], {0}, set(), True, False),
        "Uniform": (["lower", "upper"], set(), set(), False, False),
        "Rayleigh": (["B"], {0}, set(), False, True),
        "Logistic": (["mu", "sigma"], {1}, set(), False, True),
        "ExtremeValue": (["mu", "sigma"], {1}, set(), False, True),
        "GeneralizedExtremeValue": (["k", "sigma", "mu"], {1},
                                    set(), False, True),
        "GeneralizedPareto": (["k", "sigma", "theta"], {1}, {2},
                              False, True),
        "NegativeBinomial": (["R", "p"], {0, 1}, set(), True, False),
        "Rician": (["s", "sigma"], {0, 1}, set(), False, True),
        "Nakagami": (["mu", "omega"], {0, 1}, set(), False, True),
        "BirnbaumSaunders": (["beta", "gamma"], {0, 1}, set(),
                             False, True),
        "InverseGaussian": (["mu", "lambda"], {0, 1}, set(),
                            False, True),
        "HalfNormal": (["mu", "sigma"], {1}, {0}, False, True),
        "Burr": (["alpha", "c", "k"], {0, 1, 2}, set(), False, True),
        "tLocationScale": (["mu", "sigma", "nu"], {1, 2}, set(),
                           False, True),
        "Binomial": (["N", "p"], {0, 1}, {0}, True, False),
    }
    BY_KEY = {name.lower(): name for name in SPEC}
    CORE8 = ("Normal", "Exponential", "Weibull", "Gamma",
             "Lognormal", "Beta", "Poisson", "Uniform")
    EXACT6 = ("Binomial", "Exponential", "Normal", "Lognormal",
              "Poisson", "Rayleigh")
    # parameters bounded above by 1 (lr bracket cap)
    UNIT = {("Binomial", 1), ("NegativeBinomial", 1)}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def frozen(st, canon, v):
        """scipy frozen distribution for documented-order params."""
        if canon == "Normal":
            return st.norm(loc=v[0], scale=v[1])
        if canon == "Exponential":
            return st.expon(scale=v[0])
        if canon == "Weibull":
            return st.weibull_min(c=v[1], scale=v[0])
        if canon == "Gamma":
            return st.gamma(a=v[0], scale=v[1])
        if canon == "Lognormal":
            return st.lognorm(s=v[1], scale=math.exp(v[0]))
        if canon == "Beta":
            return st.beta(a=v[0], b=v[1])
        if canon == "Poisson":
            return st.poisson(mu=v[0])
        if canon == "Uniform":
            return st.uniform(loc=v[0], scale=v[1] - v[0])
        if canon == "Rayleigh":
            return st.rayleigh(scale=v[0])
        if canon == "Logistic":
            return st.logistic(loc=v[0], scale=v[1])
        if canon == "ExtremeValue":
            return st.gumbel_l(loc=v[0], scale=v[1])
        if canon == "GeneralizedExtremeValue":
            return st.genextreme(c=-v[0], loc=v[2], scale=v[1])
        if canon == "GeneralizedPareto":
            return st.genpareto(c=v[0], loc=v[2], scale=v[1])
        if canon == "NegativeBinomial":
            return st.nbinom(n=v[0], p=v[1])
        if canon == "Rician":
            return st.rice(b=v[0] / v[1], scale=v[1])
        if canon == "Nakagami":
            return st.nakagami(nu=v[0], scale=math.sqrt(v[1]))
        if canon == "BirnbaumSaunders":
            return st.fatiguelife(c=v[1], scale=v[0])
        if canon == "InverseGaussian":
            return st.invgauss(mu=v[0] / v[1], scale=v[1])
        if canon == "HalfNormal":
            return st.halfnorm(loc=v[0], scale=v[1])
        if canon == "Burr":
            return st.burr12(c=v[1], d=v[2], scale=v[0])
        if canon == "tLocationScale":
            return st.t(df=v[2], loc=v[0], scale=v[1])
        return st.binom(n=v[0], p=v[1])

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

    # ------------------------------------------------ likelihood core
    def nll_of(canon, params, x, cens, freq):
        """Exact negative loglikelihood of the stored data.

        غلام: قلب مشترک هر سه کار است؛ سانسور راست با logsf و
        فرکانس با وزن وارد می‌شود تا fit و paramci و proflik
        دقیقاً یک تعریف درست‌نمایی داشته باشند.
        """
        from scipy import stats as st
        names, positive, fixed, discrete, _c = SPEC[canon]
        if any(params[i] <= 0 for i in positive):
            return math.inf
        try:
            fr = frozen(st, canon, params)
            if discrete:
                ll = fr.logpmf(x)
            elif cens is not None and np.any(cens > 0):
                ll = np.where(cens > 0, fr.logsf(x), fr.logpdf(x))
            else:
                ll = fr.logpdf(x)
        except (ValueError, OverflowError):
            return math.inf
        ll = np.asarray(ll, dtype=float)
        if freq is not None:
            ll = ll * freq
        total = float(np.sum(ll))
        return -total if math.isfinite(total) else math.inf

    def free_idx(canon):
        names, positive, fixed, discrete, _c = SPEC[canon]
        return [i for i in range(len(names)) if i not in fixed]

    def to_trans(canon, params):
        """Free parameters in unconstrained space (log if positive)."""
        _n, positive, _f, _d, _c = SPEC[canon]
        return np.array([math.log(params[i]) if i in positive
                         else params[i] for i in free_idx(canon)],
                        dtype=float)

    def from_trans(canon, base, theta, fixed_at=None):
        """Full parameter list from unconstrained free values.

        fixed_at: optional (index, value) held at a raw value and
        removed from theta (profile likelihood).
        """
        _n, positive, _f, _d, _c = SPEC[canon]
        params = list(base)
        k = 0
        for i in free_idx(canon):
            if fixed_at is not None and i == fixed_at[0]:
                params[i] = fixed_at[1]
                continue
            params[i] = math.exp(theta[k]) if i in positive \
                else theta[k]
            k += 1
        return params

    def optimise(canon, base, x, cens, freq, fixed_at=None):
        """Minimise NLL over free params (minus any profiled one)."""
        from scipy.optimize import minimize
        theta0 = to_trans(canon, base)
        if fixed_at is not None:
            drop = free_idx(canon).index(fixed_at[0])
            theta0 = np.delete(theta0, drop)
        if theta0.size == 0:
            return list(from_trans(canon, base, theta0, fixed_at)), \
                nll_of(canon, from_trans(canon, base, theta0,
                                         fixed_at), x, cens, freq)

        def objective(theta):
            try:
                params = from_trans(canon, base, theta, fixed_at)
            except OverflowError:
                return 1e100
            val = nll_of(canon, params, x, cens, freq)
            return val if math.isfinite(val) else 1e100

        theta = theta0
        for _ in range(3):  # restart Nelder-Mead at its optimum
            # غلام: تلرانس سفت است چون برآورد سانسورشده با فرم
            # بستهٔ نمایی تا ۱e-۸ سنجیده می‌شود و fatol شل‌تر
            # زودتر از رسیدن به بهینه می‌ایستد.
            res = minimize(objective, theta, method="Nelder-Mead",
                           options={"xatol": 1e-13, "fatol": 1e-13,
                                    "maxiter": 8000})
            if np.max(np.abs(res.x - theta)) < 1e-10:
                theta = res.x
                break
            theta = res.x
        # غلام: پولیش سهمی مختصاتی؛ Nelder-Mead گاه با سیمپلکس
        # خوابیده کمی پیش از بهینهٔ واقعی می‌ایستد (نمایی
        # سانسورشده ۳e-۸ دور از فرم بسته بود) و رأس سهمی هر
        # مختصات آن را می‌بندد.
        for scale in (1e-4, 1e-5, 1e-6):
            for i in range(theta.size):
                d = scale * max(1.0, abs(theta[i]))
                step = np.zeros(theta.size)
                step[i] = d
                fm, f0, fp = (objective(theta - step),
                              objective(theta),
                              objective(theta + step))
                denom = fm - 2 * f0 + fp
                if denom > 0:
                    offset = d * (fm - fp) / (2 * denom)
                    if abs(offset) <= d:
                        theta = theta + np.eye(theta.size)[i] \
                            * offset
        params = from_trans(canon, base, theta, fixed_at)
        return params, nll_of(canon, params, x, cens, freq)

    def covariance(canon, params, x, cens, freq):
        """Inverse observed information in unconstrained space."""
        theta = to_trans(canon, params)
        p = theta.size

        def f(t):
            try:
                val = nll_of(canon, from_trans(canon, params, t),
                             x, cens, freq)
            except OverflowError:
                return 1e100
            return val if math.isfinite(val) else 1e100

        # غلام: هسین با برون‌یابی ریچاردسون (h و h/2) حساب
        # می‌شود؛ تفاضل مرکزی ساده با h کوچک خطای حذف رقمش از
        # تلرانس بازهٔ Wald بزرگ‌تر بود.
        h = 4e-4 * np.maximum(1.0, np.abs(theta))
        f0 = f(theta)

        def second(i, j, scale):
            ei = np.zeros(p)
            ei[i] = h[i] * scale
            if i == j:
                return (f(theta + ei) - 2 * f0
                        + f(theta - ei)) / (h[i] * scale) ** 2
            ej = np.zeros(p)
            ej[j] = h[j] * scale
            return (f(theta + ei + ej) - f(theta + ei - ej)
                    - f(theta - ei + ej) + f(theta - ei - ej)) \
                / (4 * h[i] * h[j] * scale ** 2)

        hess = np.empty((p, p))
        for i in range(p):
            for j in range(i, p):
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

    # ------------------------------------------------ fitdist
    def input_data_struct(x, cens, freq):
        # غلام: شکل مستند InputData همین struct سه‌فیلدی است؛
        # data ستونی، cens منطقی، freq شمار تکرار هر مشاهده.
        row = {"data": np.asarray(x, dtype=float).reshape(-1, 1),
               "cens": np.asarray(cens > 0, dtype=bool).reshape(-1, 1),
               "freq": np.asarray(freq, dtype=float).reshape(-1, 1)}
        return StructArray(["data", "cens", "freq"], [[row]])

    def enrich(obj, x, cens, freq):
        fields = fields_dict(obj)
        if not fields:
            return obj
        fields["InputData"] = input_data_struct(x, cens, freq)
        order = [f for f in obj.fields if f != "InputData"] \
            + ["InputData"]
        return StructArray(order, [[fields]])

    def build_object(canon, params, x, cens, freq, nll):
        from scipy import stats as st
        names = SPEC[canon][0]
        fr = frozen(st, canon, params)
        prow = {k: np.array([[float(v)]])
                for k, v in zip(names, params)}
        fields = (["DistributionName", "ParameterNames",
                   "ParameterValues", "Params", "NumParameters",
                   "NumObservations", "NLogL", "Mean", "Variance"]
                  + list(names) + ["InputData"])
        row = {"DistributionName": canon,
               "ParameterNames": CellArray([list(names)]),
               "ParameterValues": np.array([params], dtype=float),
               "Params": StructArray(list(names), [[prow]]),
               "NumParameters": np.array([[float(len(names))]]),
               "NumObservations":
                   np.array([[float(np.sum(freq))]]),
               "NLogL": np.array([[float(nll)]]),
               "Mean": np.array([[float(fr.mean())]]),
               "Variance": np.array([[float(fr.var())]])}
        row.update(prow)
        row["InputData"] = input_data_struct(x, cens, freq)
        return StructArray(fields, [[row]])

    def parse_fitdist(args):
        """(canon, x, opts) or None to delegate to the owners."""
        if len(args) < 2:
            return None
        dist = args[1] if isinstance(args[1], str) \
            else text_of(args[1])
        if dist is None:
            return None
        canon = BY_KEY.get(str(dist).strip().lower())
        if canon is None:
            return None
        xa = numeric(args[0])
        if xa is None or min(xa.shape) != 1:
            return None
        return canon, xa.ravel(order="F"), list(args[2:])

    def fit_one(it, canon, x, cens, freq, ntrials, delegate_plain):
        """Fit one group; x/cens/freq already NaN-cleaned."""
        names, positive, fixed, discrete, censorable = SPEC[canon]
        plain_args = [x.reshape(-1, 1), canon]
        if ntrials is not None:
            plain_args += ["NTrials", np.array([[float(ntrials)]])]
        if np.any(cens > 0):
            if not censorable:
                err("fitdist", f"'Censoring' برای {canon} در این "
                    "لایه پشتیبانی نمی‌شود (فقط توزیع‌های پیوسته)")
            if np.sum(freq[cens == 0]) < 1:
                err("fitdist", "همهٔ مشاهده‌ها سانسورشده‌اند؛ "
                    "برآورد درست‌نمایی بیشینه وجود ندارد")
            # غلام: شروع از برازش سادهٔ همان داده است تا بهینه‌ساز
            # از نقطهٔ معقول راه بیفتد، نه از حدس.
            start_obj = delegate_plain(it, plain_args)
            start = [float(v) for v in np.asarray(
                fields_dict(start_obj)["ParameterValues"],
                dtype=float).ravel()]
            params, nll = optimise(canon, start, x, cens, freq)
            if not math.isfinite(nll):
                err("fitdist", "برازش سانسورشده همگرا نشد")
            return build_object(canon, params, x, cens, freq, nll)
        if np.any(freq != 1):
            total = float(np.sum(freq))
            if total > 5_000_000:
                # غلام: بسط فرکانس غول‌پیکر حافظه می‌خورد؛ همان
                # درست‌نمایی وزن‌دار عددی حل می‌شود.
                start_obj = delegate_plain(it, plain_args)
                start = [float(v) for v in np.asarray(
                    fields_dict(start_obj)["ParameterValues"],
                    dtype=float).ravel()]
                params, nll = optimise(canon, start, x, cens, freq)
                return build_object(canon, params, x, cens, freq,
                                    nll)
            expanded = np.repeat(x, freq.astype(int))
            args = [expanded.reshape(-1, 1), canon]
            if ntrials is not None:
                args += ["NTrials", np.array([[float(ntrials)]])]
            obj = delegate_plain(it, args)
            return enrich(obj, x, cens, freq)
        obj = delegate_plain(it, plain_args)
        return enrich(obj, x, cens, freq)

    def fitdist_impl(it, args, delegate_plain):
        parsed = parse_fitdist(args)
        if parsed is None:
            return None
        canon, x, rest = parsed
        if len(rest) % 2:
            err("fitdist", "گزینه‌های نام-مقدار جفت باشند")
        cens = np.zeros(len(x))
        freq = np.ones(len(x))
        group = None
        ntrials = None
        for i in range(0, len(rest), 2):
            key = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            key = str(key).strip().lower() if key else ""
            value = rest[i + 1]
            if key == "censoring":
                va = numeric(value)
                if va is None or va.size != len(x):
                    err("fitdist", "'Censoring' برداری هم‌اندازهٔ "
                        "داده باشد")
                cens = va.ravel(order="F")
                if not np.all(np.isin(cens, [0.0, 1.0])):
                    err("fitdist", "'Censoring' فقط صفر و یک باشد "
                        "(یک یعنی سانسور راست)")
            elif key == "frequency":
                va = numeric(value)
                if va is None or va.size != len(x):
                    err("fitdist", "'Frequency' برداری هم‌اندازهٔ "
                        "داده باشد")
                freq = va.ravel(order="F")
                if np.any(~np.isfinite(freq)) or np.any(freq < 0) \
                        or np.any(freq != np.round(freq)):
                    err("fitdist", "'Frequency' صحیح نامنفی باشد")
            elif key == "by":
                group = value
            elif key == "ntrials":
                v = scalar(value)
                if v is None or v != int(v) or v <= 0:
                    err("fitdist", "'NTrials' صحیح مثبت باشد")
                ntrials = int(v)
            elif key == "options":
                err("fitdist", "'Options' هنوز پشتیبانی نمی‌شود")
            else:
                err("fitdist", f"گزینهٔ «{key}» برای fitdist نیست؛ "
                    "گزینه‌ها: 'Censoring' و 'Frequency' و 'By' و "
                    "'NTrials'")
        if canon == "Binomial" and ntrials is None:
            err("fitdist", "برای Binomial گزینهٔ 'NTrials' لازم است")
        if ntrials is not None and canon != "Binomial":
            err("fitdist", "'NTrials' فقط برای Binomial است")
        # غلام: سطر NaN در داده یا گروه حذف می‌شود، همان‌طور که
        # برازش ساده NaN را حذف می‌کند؛ InputData فقط سطرهای
        # استفاده‌شده را نگه می‌دارد.
        keep = ~np.isnan(x)
        labels = None
        if group is not None:
            ga = numeric(group)
            if ga is not None:
                if ga.size != len(x):
                    err("fitdist", "'By' هم‌اندازهٔ داده باشد")
                gvals = ga.ravel(order="F")
                keep &= ~np.isnan(gvals)
                labels = [float(v) for v in gvals]
            elif isinstance(group, CellArray):
                cells = [text_of(c) for row in group.data
                         for c in row]
                if len(cells) != len(x) \
                        or any(c is None for c in cells):
                    err("fitdist", "'By' سل‌آرایهٔ رشته‌ها "
                        "هم‌اندازهٔ داده باشد")
                labels = cells
            else:
                err("fitdist", "'By' بردار عددی یا سل‌آرایهٔ "
                    "رشته‌ها باشد")
        x, cens, freq = x[keep], cens[keep], freq[keep]
        if labels is not None:
            labels = [labels[i] for i in range(len(keep)) if keep[i]]
        if len(x) == 0:
            err("fitdist", "داده‌ای برای برازش نماند")
        if labels is None:
            return fit_one(it, canon, x, cens, freq, ntrials,
                           delegate_plain)
        objs = []
        for lab in sorted(set(labels)):
            sel = np.array([t == lab for t in labels])
            objs.append(fit_one(it, canon, x[sel], cens[sel],
                                freq[sel], ntrials, delegate_plain))
        fields = objs[0].fields
        return StructArray(list(fields),
                           [[fields_dict(o) for o in objs]])

    # ------------------------------------------------ pd object
    def pdobj_of(v, fname):
        fields = fields_dict(v)
        if not fields or "DistributionName" not in fields \
                or "ParameterValues" not in fields:
            err(fname, "آرگومان نخست شیء توزیع برازش‌شده باشد")
        dist = fields["DistributionName"]
        dist = dist if isinstance(dist, str) else text_of(dist)
        canon = BY_KEY.get(str(dist).strip().lower()) if dist \
            else None
        if canon is None:
            err(fname, f"توزیع «{dist}» در این لایه شناخته نیست")
        params = [float(t) for t in np.asarray(
            fields["ParameterValues"], dtype=float).ravel()]
        names = list(SPEC[canon][0])
        cell = fields.get("ParameterNames")
        if isinstance(cell, CellArray) and cell.data \
                and cell.data[0]:
            names = [str(t) for t in cell.data[0]]
        data = cens = freq = None
        inp = fields.get("InputData")
        if isinstance(inp, StructArray) and inp.size == 1:
            row = inp.data[0][0]
            if "data" in row:
                data = np.asarray(row["data"], dtype=float).ravel()
                cens = np.asarray(row.get("cens", np.zeros(
                    len(data))), dtype=float).ravel()
                freq = np.asarray(row.get("freq", np.ones(
                    len(data))), dtype=float).ravel()
        return {"canon": canon, "params": params, "names": names,
                "x": data, "cens": cens, "freq": freq,
                "fields": fields}

    def require_data(pd, fname):
        if pd["x"] is None:
            err(fname, "این شیء InputData ندارد (برازش نشده یا "
                "پیش از گام ۱۴۴۷ ساخته شده)؛ با fitdist بسازش")
        if pd["canon"] == "Uniform":
            err(fname, "برای Uniform برآورد روی مرز تکیه‌گاه است "
                "و اطلاعات منظمی ندارد؛ بازهٔ Wald/lr ساخته "
                "نمی‌شود")

    def wald_se(pd, fname):
        """(se in unconstrained space per free param, cov)."""
        cov = covariance(pd["canon"], pd["params"], pd["x"],
                         pd["cens"], pd["freq"])
        if cov is None:
            err(fname, "ماتریس اطلاعات مشاهده‌شده تکین است؛ "
                "خطای استاندارد ساخته نمی‌شود")
        return np.sqrt(np.diag(cov)), cov

    def profile_nll(pd, idx, value):
        _params, nll = optimise(pd["canon"], pd["params"], pd["x"],
                                pd["cens"], pd["freq"],
                                fixed_at=(idx, float(value)))
        return nll

    def lr_interval(pd, idx, alpha, fname):
        from scipy import stats as st
        from scipy.optimize import brentq
        canon, params = pd["canon"], pd["params"]
        _n, positive, _f, _d, _c = SPEC[canon]
        est = params[idx]
        nll_min = nll_of(canon, params, pd["x"], pd["cens"],
                         pd["freq"])
        crit = float(st.chi2.ppf(1 - alpha, 1))

        def g(v):
            return 2 * (profile_nll(pd, idx, v) - nll_min) - crit

        se_trans, _cov = wald_se(pd, fname)
        k = free_idx(canon).index(idx)
        step = se_trans[k] * (est if idx in positive else 1.0)
        if not math.isfinite(step) or step <= 0:
            step = 0.1 * max(1.0, abs(est))
        bounds = []
        for sign in (-1, 1):
            lo_v, hi_v = est, None
            width = step
            for _ in range(80):
                cand = est + sign * width
                if idx in positive and cand <= 0:
                    cand = est * 1e-10
                    if g(cand) <= 0:
                        hi_v = 0.0
                    break
                if (canon, idx) in UNIT and cand >= 1:
                    cand = 1 - 1e-10
                    if g(cand) <= 0:
                        hi_v = 1.0
                    break
                if g(cand) > 0:
                    hi_v = cand
                    break
                lo_v = cand
                width *= 2
            if hi_v is None:
                err(fname, "کران بازهٔ lr پیدا نشد")
            if hi_v in (0.0, 1.0) and sign * (hi_v - est) > 0:
                bounds.append(hi_v)
            else:
                a, b = (hi_v, est) if sign < 0 else (est, hi_v)
                bounds.append(float(brentq(g, a, b, xtol=1e-12,
                                           rtol=1e-12)))
        return bounds[0], bounds[1]

    # ------------------------------------------------ paramci
    def paramci(it, a):
        if not a:
            err("paramci", "شیء توزیع برازش‌شده می‌خواهد: "
                "ci = paramci(pd)")
        rest = list(a[1:])
        if len(rest) % 2:
            err("paramci", "گزینه‌های نام-مقدار جفت باشند")
        alpha, wanted, typ, logflag = 0.05, None, None, None
        for i in range(0, len(rest), 2):
            key = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            key = str(key).strip().lower() if key else ""
            value = rest[i + 1]
            if key == "alpha":
                alpha = scalar(value)
                if alpha is None or not 0.0 < alpha < 1.0:
                    err("paramci", "'Alpha' در بازهٔ (0,1) باشد")
            elif key == "parameter":
                one = value if isinstance(value, str) \
                    else text_of(value)
                if one is not None:
                    wanted = [str(one).strip()]
                elif isinstance(value, CellArray):
                    wanted = [str(t).strip()
                              for row in value.data for t in row]
                else:
                    err("paramci", "'Parameter' نام پارامتر یا "
                        "سل‌آرایهٔ نام‌ها باشد")
                if not wanted:
                    err("paramci", "'Parameter' خالی نباشد")
            elif key == "type":
                t = value if isinstance(value, str) \
                    else text_of(value)
                typ = str(t).strip().lower() if t else ""
                if typ not in ("exact", "wald", "lr"):
                    err("paramci", "'Type' باید 'exact' یا 'Wald' "
                        "یا 'lr' باشد")
            elif key == "logflag":
                va = numeric(value)
                if va is None or va.size == 0:
                    err("paramci", "'LogFlag' منطقی باشد")
                logflag = [bool(v) for v in va.ravel(order="F")]
            else:
                err("paramci", f"گزینهٔ «{key}» برای paramci نیست")
        pd = pdobj_of(a[0], "paramci")
        if typ is None:
            typ = "exact" if pd["canon"] in EXACT6 else "wald"
        if typ == "exact":
            # غلام: روش دقیق گام ۱۴۰۳ دست‌نخورده می‌ماند.
            return ORIG["paramci"](it, list(a))
        if typ == "lr" and logflag is not None:
            err("paramci", "'LogFlag' فقط برای روش Wald است")
        require_data(pd, "paramci")
        canon, params, names = pd["canon"], pd["params"], pd["names"]
        _n, positive, fixed, _d, _c = SPEC[canon]
        if logflag is not None and len(logflag) not in (1, len(names)):
            err("paramci", "'LogFlag' اسکالر یا به شمار پارامترها "
                "باشد")
        pairs = []
        if typ == "wald":
            from scipy import stats as st
            z = float(st.norm.ppf(1 - alpha / 2))
            se_trans, _cov = wald_se(pd, "paramci")
            for idx in range(len(names)):
                if idx in fixed:
                    pairs.append((math.nan, math.nan))
                    continue
                use_log = (logflag[0] if logflag and len(logflag) == 1
                           else logflag[idx] if logflag
                           else idx in positive)
                k = free_idx(canon).index(idx)
                est = params[idx]
                if use_log:
                    if est <= 0:
                        err("paramci", f"پارامتر «{names[idx]}» مثبت "
                            "نیست؛ LogFlag برایش معنا ندارد")
                    # غلام: در فضای لگاریتمی SE همان se_trans است
                    # چون پارامتر مثبت در همان فضا بهینه شده.
                    se_log = se_trans[k] if idx in positive \
                        else se_trans[k] / est
                    pairs.append((est * math.exp(-z * se_log),
                                  est * math.exp(z * se_log)))
                else:
                    se_raw = se_trans[k] * est if idx in positive \
                        else se_trans[k]
                    pairs.append((est - z * se_raw,
                                  est + z * se_raw))
        else:  # lr
            for idx in range(len(names)):
                if idx in fixed:
                    pairs.append((math.nan, math.nan))
                else:
                    pairs.append(lr_interval(pd, idx, alpha,
                                             "paramci"))
        if wanted is not None:
            cols = []
            for w in wanted:
                if w not in names:
                    err("paramci", f"پارامتر «{w}» در {canon} نیست؛ "
                        f"پارامترها: {names}")
                cols.append(names.index(w))
            pairs = [pairs[c] for c in cols]
        return np.array([[lo for lo, _ in pairs],
                         [hi for _, hi in pairs]], dtype=float)

    # ------------------------------------------------ proflik
    def proflik(it, a):
        if len(a) < 2:
            err("proflik", "[nll,param] = proflik(pd,pnum[,values])")
        pd = pdobj_of(a[0], "proflik")
        pnum = scalar(a[1])
        names = pd["names"]
        if pnum is None or pnum != int(pnum) \
                or not 1 <= int(pnum) <= len(names):
            err("proflik", f"pnum شمارهٔ پارامتر میان 1 و "
                f"{len(names)} باشد")
        idx = int(pnum) - 1
        if idx in SPEC[pd["canon"]][2]:
            err("proflik", f"پارامتر «{names[idx]}» ثابت است و "
                "برآورد نمی‌شود؛ پروفایل ندارد")
        require_data(pd, "proflik")
        rest = list(a[2:])
        values = None
        if rest and text_of(rest[0]) is None \
                and not isinstance(rest[0], str):
            va = numeric(rest[0])
            if va is None or va.size == 0:
                err("proflik", "values بردار عددی باشد")
            values = va.ravel(order="F")
            rest = rest[1:]
        if len(rest) % 2:
            err("proflik", "گزینه‌های نام-مقدار جفت باشند")
        alpha = 0.05
        for i in range(0, len(rest), 2):
            key = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            key = str(key).strip().lower() if key else ""
            if key != "alpha":
                err("proflik", f"گزینهٔ «{key}» برای proflik نیست؛ "
                    "فقط 'Alpha' هست")
            alpha = scalar(rest[i + 1])
            if alpha is None or not 0.0 < alpha < 1.0:
                err("proflik", "'Alpha' در بازهٔ (0,1) باشد")
        canon, params = pd["canon"], pd["params"]
        _n, positive, _f, _d, _c = SPEC[canon]
        if values is None:
            # غلام: شبکهٔ پیش‌فرض ۴۱ نقطه‌ای حول برآورد با پهنای
            # ۴ خطای استاندارد است؛ مقدارهای پروفایل دقیق‌اند و
            # خود شبکه انتخاب این لایه است (در یادداشت آمده).
            se_trans, _cov = wald_se(pd, "proflik")
            k = free_idx(canon).index(idx)
            est = params[idx]
            grid = np.linspace(-4, 4, 41)
            if idx in positive:
                values = est * np.exp(grid * se_trans[k])
            else:
                values = est + grid * se_trans[k]
        nll = np.array([profile_nll(pd, idx, v) for v in values],
                       dtype=float)
        lo, hi = lr_interval(pd, idx, alpha, "proflik")
        return multi_out(it, [nll.reshape(-1, 1),
                              np.asarray(values, dtype=float)
                              .reshape(-1, 1),
                              np.array([[lo], [hi]], dtype=float)])

    # ------------------------------------------------ wiring
    # غلام: نام‌های گام ۱۳۸۰ از call_named می‌آیند و به رجیستری
    # نمی‌رسند؛ پس مثل خود ۱۳۸۰ این‌جا هم call_named پیچیده
    # می‌شود و فقط fitdist گرفته می‌شود.
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    def delegate_plain(it, args):
        return orig_call_named(it, "fitdist", list(args), 1)

    def h_fitdist(it, args, requested):
        out = fitdist_impl(it, list(args), delegate_plain)
        return out  # None delegates to the owners below

    if not getattr(_mr, "_statistics1447_installed", False):
        _mr._statistics1447_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name == "fitdist" and guarded(self, name):
                out = h_fitdist(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    def fitdist_reg(it, a):
        # غلام: مسیر رجیستری (فراخوانی مستقیم BUILTINS)؛ فرم سادهٔ
        # هشت نام هسته از ORIG می‌آید تا حلقه ساخته نشود و بقیه
        # از همان مسیر call_named می‌روند.
        parsed = parse_fitdist(list(a))
        if parsed is not None and (len(a) > 2
                                   or parsed[0] not in CORE8):
            return fitdist_impl(it, list(a), delegate_plain)
        out = ORIG["fitdist"](it, list(a))
        if parsed is not None and isinstance(out, StructArray) \
                and out.size == 1:
            canon, x, _rest = parsed
            fields = fields_dict(out)
            for pname in SPEC[canon][0]:
                if pname not in fields and "Params" in fields:
                    prow = fields_dict(fields["Params"])
                    if pname in prow:
                        fields[pname] = prow[pname]
            out = StructArray(list(fields), [[fields]])
            keep = ~np.isnan(x)
            out = enrich(out, x[keep], np.zeros(int(np.sum(keep))),
                         np.ones(int(np.sum(keep))))
        return out

    def entry(name, fn, note=None, arity=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text,
                arity if arity is not None
                else ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "Statistics"))

    return {
        "fitdist": entry(
            "fitdist", fitdist_reg,
            "شیء InputData را هم نگه می‌دارد (struct با data و "
            "cens و freq) و گزینه‌های 'Censoring' و 'Frequency' و "
            "'By' را دارد: pd = fitdist(x,'Weibull','Censoring',c)"),
        "paramci": entry(
            "paramci", paramci,
            "روش‌های 'Wald' و 'lr' هم هست (پیش‌فرض برای توزیع‌های "
            "بدون روش دقیق Wald است) و 'LogFlag' برای Wald: "
            "ci = paramci(pd,'Type','lr')"),
        "proflik": entry(
            "proflik", proflik,
            "[nll,param,ci] = proflik(pd,pnum[,values][,'Alpha',a])"
            " درست‌نمایی پروفایل منفی پارامتر pnum؛ ci بازهٔ lr "
            "در سطح Alpha است."
            "\nمثال: pd=fitdist([1 2 3 4 5],'Normal'); "
            "[nll,param,ci]=proflik(pd,1)",
            arity=(2, 3)),
    }
