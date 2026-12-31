# -*- coding: utf-8 -*-
"""Step 1380 (Lane 2, vertical toolbox depth): fitdist coverage.
Before this module fitdist fitted only the eight core names
(Normal, Exponential, Weibull, Gamma, Lognormal, Beta, Poisson,
Uniform); the fourteen further distributions makedist builds
since step 1373 could not be fitted.  Witness:
tests/statistics/test_vertical1380.py, 134 cases vs scipy.stats
oracles, 19/134 before (16 validation errors already raised by
the old error path, 3 regression cases).

What is added, as a call_named wrapper (the ext_statistics1373
pattern) intercepting only the new names; mr.py untouched and
the eight core names delegate unchanged:

- fitdist(x, name) maximum-likelihood fits for Rayleigh (B),
  Logistic (mu, sigma), ExtremeValue (mu, sigma),
  GeneralizedExtremeValue (k, sigma, mu), GeneralizedPareto
  (k, sigma, theta), NegativeBinomial (R, p), Rician (s, sigma),
  Nakagami (mu, omega), BirnbaumSaunders (beta, gamma),
  InverseGaussian (mu, lambda), HalfNormal (mu, sigma),
  Burr (alpha, c, k), tLocationScale (mu, sigma, nu) and
  Binomial (N, p).  Parameter names/order are the documented
  ones, matching the makedist objects of step 1373, so
  pdf/cdf/icdf/random/mean/std/median/iqr/truncate/negloglik
  work on the fitted object unchanged.
- Documented fixed parameters are not estimated: Binomial N
  comes from the required 'NTrials' name-value (p = mean/N),
  GeneralizedPareto theta = 0 (data must exceed it),
  HalfNormal mu = 0.
- Closed-form MLEs where they exist (Rayleigh, HalfNormal,
  InverseGaussian, Binomial); the rest minimise the exact
  negative log-likelihood (scipy.stats logpdf/logpmf) over
  log-transformed positive parameters from moment starts.
- The object has the core fitdist shape (DistributionName,
  ParameterNames, ParameterValues, Params, NumParameters,
  NumObservations, NLogL, Mean, Variance) plus one field per
  parameter, as ext_statistics1312 appends for the core names.
  NaN observations are dropped, as in the core.

Semantics from the MathWorks documentation; no MATLAB code
copied.  No new dependency beyond numpy/scipy.  Still missing
after this step: paramci/proflik, fitdist options (Censoring,
Frequency, By), fitdist/makedist for Kernel/Stable/Loglogistic/
Loguniform/Triangular/Multinomial/PiecewiseLinear/Pearson.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

    import mr as _mr

    def err(msg):
        raise EvalError(f"fitdist: {msg}")

    # canonical -> documented parameter names, in order
    PARAMS = {
        "Rayleigh": ["B"],
        "Logistic": ["mu", "sigma"],
        "ExtremeValue": ["mu", "sigma"],
        "GeneralizedExtremeValue": ["k", "sigma", "mu"],
        "GeneralizedPareto": ["k", "sigma", "theta"],
        "NegativeBinomial": ["R", "p"],
        "Rician": ["s", "sigma"],
        "Nakagami": ["mu", "omega"],
        "BirnbaumSaunders": ["beta", "gamma"],
        "InverseGaussian": ["mu", "lambda"],
        "HalfNormal": ["mu", "sigma"],
        "Burr": ["alpha", "c", "k"],
        "tLocationScale": ["mu", "sigma", "nu"],
        "Binomial": ["N", "p"],
    }
    BY_KEY = {name.lower(): name for name in PARAMS}
    # data support: "nonneg" x>=0, "pos" x>0, "count" nonneg
    # integers, "real" any finite
    SUPPORT = {
        "Rayleigh": "nonneg", "Logistic": "real",
        "ExtremeValue": "real", "GeneralizedExtremeValue": "real",
        "GeneralizedPareto": "pos", "NegativeBinomial": "count",
        "Rician": "nonneg", "Nakagami": "pos",
        "BirnbaumSaunders": "pos", "InverseGaussian": "pos",
        "HalfNormal": "nonneg", "Burr": "pos",
        "tLocationScale": "real", "Binomial": "count",
    }

    def frozen(st, canon, v):
        """scipy frozen distribution for documented-order params."""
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

    def numeric_fit(canon, x, unpack, start):
        """Minimise exact NLL over unconstrained theta; unpack
        maps theta to documented-order parameter values."""
        from scipy import stats as st
        from scipy.optimize import minimize

        discrete = canon in ("NegativeBinomial",)

        def nll(theta):
            try:
                v = unpack(theta)
            except (OverflowError, ValueError):
                return 1e100
            if not all(math.isfinite(t) for t in v):
                return 1e100
            fr = frozen(st, canon, v)
            ll = fr.logpmf(x) if discrete else fr.logpdf(x)
            total = float(np.sum(ll))
            return -total if math.isfinite(total) else 1e100

        theta = np.asarray(start, dtype=float)
        for _ in range(3):  # restart Nelder-Mead at its optimum
            res = minimize(nll, theta, method="Nelder-Mead",
                           options={"xatol": 1e-11, "fatol": 1e-11,
                                    "maxiter": 4000})
            if np.max(np.abs(res.x - theta)) < 1e-10:
                theta = res.x
                break
            theta = res.x
        return unpack(theta)

    def fit_values(canon, x, ntrials):
        m = float(np.mean(x))
        sd = float(np.std(x))
        med = float(np.median(x))
        if canon == "Rayleigh":
            if m == 0:
                err("داده همه صفر است")
            return [math.sqrt(float(np.mean(x ** 2)) / 2)]
        if canon == "HalfNormal":
            if m == 0:
                err("داده همه صفر است")
            return [0.0, math.sqrt(float(np.mean(x ** 2)))]
        if canon == "InverseGaussian":
            spread = float(np.mean(1.0 / x)) - 1.0 / m
            if spread <= 0:
                err("داده ثابت است؛ lambda بی‌نهایت می‌شود")
            return [m, 1.0 / spread]
        if canon == "Binomial":
            return [float(ntrials), m / ntrials]
        if sd == 0:
            err("داده ثابت است؛ مقیاس صفر می‌شود")
        if canon == "Logistic":
            return numeric_fit(
                canon, x, lambda t: [t[0], math.exp(t[1])],
                [med, math.log(max(sd * math.sqrt(3) / math.pi,
                                   1e-12))])
        if canon == "ExtremeValue":
            sigma0 = sd * math.sqrt(6) / math.pi
            return numeric_fit(
                canon, x, lambda t: [t[0], math.exp(t[1])],
                [m + 0.5772156649015329 * sigma0, math.log(sigma0)])
        if canon == "GeneralizedExtremeValue":
            return numeric_fit(
                canon, x,
                lambda t: [t[0], math.exp(t[1]), t[2]],
                [0.1, math.log(max(sd * 0.8, 1e-12)), med])
        if canon == "GeneralizedPareto":
            return numeric_fit(
                canon, x,
                lambda t: [t[0], math.exp(t[1]), 0.0],
                [0.1, math.log(max(m, 1e-12))])
        if canon == "NegativeBinomial":
            if m == 0:
                err("داده همه صفر است")
            var = float(np.var(x))
            r0 = m * m / (var - m) if var > m else 50.0
            # theta = log R; p profiled by its score equation
            # mean = R(1-p)/p, exact at the joint optimum
            return numeric_fit(
                canon, x,
                lambda t: [math.exp(t[0]),
                           math.exp(t[0]) / (math.exp(t[0]) + m)],
                [math.log(max(r0, 1e-6))])
        if canon == "Rician":
            return numeric_fit(
                canon, x,
                lambda t: [math.exp(t[0]), math.exp(t[1])],
                [math.log(max(m * 0.8, 1e-12)),
                 math.log(max(sd, 1e-12))])
        if canon == "Nakagami":
            omega0 = float(np.mean(x ** 2))
            var2 = float(np.var(x ** 2))
            mu0 = omega0 ** 2 / var2 if var2 > 0 else 1.0
            return numeric_fit(
                canon, x,
                lambda t: [math.exp(t[0]), math.exp(t[1])],
                [math.log(max(mu0, 1e-6)), math.log(omega0)])
        if canon == "BirnbaumSaunders":
            return numeric_fit(
                canon, x,
                lambda t: [math.exp(t[0]), math.exp(t[1])],
                [math.log(max(med, 1e-12)),
                 math.log(max(sd / m, 1e-6))])
        if canon == "Burr":
            return numeric_fit(
                canon, x,
                lambda t: [math.exp(t[0]), math.exp(t[1]),
                           math.exp(t[2])],
                [math.log(max(med, 1e-12)), math.log(2.0),
                 math.log(2.0)])
        # tLocationScale
        iqr = float(np.quantile(x, 0.75) - np.quantile(x, 0.25))
        return numeric_fit(
            canon, x,
            lambda t: [t[0], math.exp(t[1]), math.exp(t[2])],
            [med, math.log(max(iqr / 2, 1e-12)), math.log(5.0)])

    def h_fitdist(it, args, requested):
        if len(args) < 2:
            return None
        dist = args[0 + 1] if isinstance(args[1], str) \
            else text_of(args[1])
        if dist is None:
            return None
        canon = BY_KEY.get(str(dist).strip().lower())
        if canon is None:
            return None  # core eight and unknown names delegate
        rest = list(args[2:])
        if len(rest) % 2:
            err("گزینه‌های نام-مقدار جفت باشند")
        ntrials = None
        for i in range(0, len(rest), 2):
            name = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            if name is None or str(name).strip().lower() != "ntrials":
                err(f"گزینهٔ «{name}» برای fitdist این توزیع نیست؛ "
                    "فقط 'NTrials' برای Binomial هست")
            if canon != "Binomial":
                err("'NTrials' فقط برای Binomial است")
            v = np.asarray(getattr(rest[i + 1], "data", rest[i + 1]),
                           dtype=float)
            if v.size != 1 or v.ravel()[0] != int(v.ravel()[0]) \
                    or v.ravel()[0] <= 0:
                err("'NTrials' صحیح مثبت باشد")
            ntrials = int(v.ravel()[0])
        if canon == "Binomial" and ntrials is None:
            err("برای Binomial گزینهٔ 'NTrials' لازم است")
        if isinstance(args[0], (StructArray, CellArray)) \
                or text_of(args[0]) is not None:
            err("داده بردار عددی باشد")
        x = np.asarray(getattr(args[0], "data", args[0]), dtype=float)
        if np.iscomplexobj(np.asarray(args[0])):
            err("داده حقیقی است")
        x = x.ravel(order="F")
        x = x[~np.isnan(x)]
        # غلام (گام ۱۴۰۳): یک شمارش Binomial تنها هم برازش می‌شود
        # (مثال مستند fitdist(85,'Binomial','NTrials',100))؛ بقیه
        # هنوز دست‌کم دو مشاهده می‌خواهند.
        if len(x) == 0 or (len(x) < 2 and canon != "Binomial"):
            err("دست‌کم دو مشاهده لازم است")
        if not np.all(np.isfinite(x)):
            err("داده متناهی باشد")
        support = SUPPORT[canon]
        if support == "nonneg" and np.any(x < 0):
            err(f"دادهٔ {canon} نامنفی است")
        if support == "pos" and np.any(x <= 0):
            err(f"دادهٔ {canon} باید مثبت باشد")
        if support == "count" and (np.any(x < 0)
                                   or np.any(x != np.floor(x))):
            err(f"دادهٔ {canon} عدد صحیح نامنفی است")
        if canon == "Binomial" and np.any(x > ntrials):
            err("دادهٔ Binomial از NTrials بزرگ‌تر نمی‌شود")
        vals = [float(v) for v in fit_values(canon, x, ntrials)]
        from scipy import stats as st
        fr = frozen(st, canon, vals)
        ll = fr.logpmf(x) if canon in ("NegativeBinomial",
                                       "Binomial") else fr.logpdf(x)
        nll = -float(np.sum(ll))
        names = PARAMS[canon]
        prow = {k: np.array([[v]]) for k, v in zip(names, vals)}
        fields = (["DistributionName", "ParameterNames",
                   "ParameterValues", "Params", "NumParameters",
                   "NumObservations", "NLogL", "Mean", "Variance"]
                  + list(names))
        row = {"DistributionName": canon,
               "ParameterNames": CellArray([list(names)]),
               "ParameterValues": np.array([vals], dtype=float),
               "Params": StructArray(list(names), [[prow]]),
               "NumParameters": np.array([[float(len(names))]]),
               "NumObservations": np.array([[float(len(x))]]),
               "NLogL": np.array([[nll]]),
               "Mean": np.array([[float(fr.mean())]]),
               "Variance": np.array([[float(fr.var())]])}
        row.update(prow)
        return StructArray(fields, [[row]])

    HANDLERS = {"fitdist": h_fitdist}

    if not getattr(_mr, "_statistics1380_installed", False):
        _mr._statistics1380_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            handler = HANDLERS.get(name)
            if handler is not None and guarded(self, name):
                out = handler(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    return {}
