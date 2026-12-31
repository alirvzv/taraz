# -*- coding: utf-8 -*-
"""Step 1373 (Lane 2, vertical toolbox depth): Statistics
distribution objects.  Before this module makedist built only
Normal and tLocationScale (ext_compat597, remainder D2), and the
documented ProbabilityDistribution methods mean/std/var/median/iqr
errored on every distribution object while truncate/negloglik did
not exist.  Witness: tests/statistics/test_vertical1373.py,
161 cases vs scipy.stats oracles, 16/161 before (13 validation
errors already raised by the old error path, 3 regression cases).

What is added, all as a call_named wrapper (the ext_statistics1312
pattern) plus two new registry entries; mr.py untouched:

- makedist for 20 further documented distributions (Exponential,
  Weibull, Gamma, Beta, Lognormal, Uniform, Poisson, Binomial,
  Rayleigh, Logistic, ExtremeValue, GeneralizedExtremeValue,
  GeneralizedPareto, NegativeBinomial, Rician, Nakagami,
  BirnbaumSaunders, InverseGaussian, HalfNormal, Burr) with
  documented parameter names, defaults and support validation.
  The object is the same scalar struct Normal/tLocationScale and
  fitdist already return (DistributionName, parameter fields,
  ParameterNames/Values, Params, NumParameters, IsTruncated,
  Mean, Variance), so pdf/cdf/icdf/random (ext_compat1177, via
  the generic name forms) work on it unchanged.
- mean/std/var/median/iqr(pd) for any such object, including
  Normal, tLocationScale and fitdist objects.
- truncate(pd, lower, upper): renormalised object with
  IsTruncated/Truncation and truncated Mean/Variance; its
  cdf/pdf/icdf/random are renormalised here.  Re-truncating
  intersects the bounds.
- negloglik(pd, x): -sum(log pdf(x)), Inf outside the support.

Semantics from the MathWorks documentation; no MATLAB code copied.
No new dependency beyond numpy/scipy (scipy.special only inside
the Rician mean, imported on use).  Still missing after this step:
makedist for Kernel/Stable/Loglogistic/Loguniform/
Multinomial/PiecewiseLinear/Pearson/shifted families, paramci,
(Triangular added step 1467: a/b/c defaults 0/0.5/1,
a<=b<=c with a<c, analytic mean/variance),
proflik, and fitdist beyond its current eight names.
"""

import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]

    import mr as _mr

    _ORIG = {}

    def delegate(it, name, args, requested=1):
        return _ORIG["call_named"](it, name, args, requested)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    # name -> (canonical, [(param, default, rule)], discrete)
    # rules: pos >0, nonneg >=0, prob [0,1], probpos (0,1],
    # intpos positive integer, any finite scalar.
    SPECS = {
        "exponential": ("Exponential", [("mu", 1.0, "pos")], False),
        "weibull": ("Weibull", [("A", 1.0, "pos"),
                                ("B", 1.0, "pos")], False),
        "gamma": ("Gamma", [("a", 1.0, "pos"),
                            ("b", 1.0, "pos")], False),
        "beta": ("Beta", [("a", 1.0, "pos"),
                          ("b", 1.0, "pos")], False),
        "lognormal": ("Lognormal", [("mu", 0.0, "any"),
                                    ("sigma", 1.0, "pos")], False),
        "uniform": ("Uniform", [("Lower", 0.0, "any"),
                                ("Upper", 1.0, "any")], False),
        "poisson": ("Poisson", [("lambda", 1.0, "nonneg")], True),
        "binomial": ("Binomial", [("N", 1.0, "intpos"),
                                  ("p", 0.5, "prob")], True),
        "rayleigh": ("Rayleigh", [("B", 1.0, "pos")], False),
        "logistic": ("Logistic", [("mu", 0.0, "any"),
                                  ("sigma", 1.0, "pos")], False),
        "extremevalue": ("ExtremeValue", [("mu", 0.0, "any"),
                                          ("sigma", 1.0, "pos")],
                         False),
        "generalizedextremevalue": (
            "GeneralizedExtremeValue",
            [("k", 0.0, "any"), ("sigma", 1.0, "pos"),
             ("mu", 0.0, "any")], False),
        "generalizedpareto": (
            "GeneralizedPareto",
            [("k", 1.0, "any"), ("sigma", 1.0, "pos"),
             ("theta", 1.0, "any")], False),
        "negativebinomial": ("NegativeBinomial",
                             [("R", 1.0, "pos"),
                              ("p", 0.5, "probpos")], True),
        "rician": ("Rician", [("s", 1.0, "nonneg"),
                              ("sigma", 1.0, "pos")], False),
        "nakagami": ("Nakagami", [("mu", 1.0, "pos"),
                                  ("omega", 1.0, "pos")], False),
        "birnbaumsaunders": ("BirnbaumSaunders",
                             [("beta", 1.0, "pos"),
                              ("gamma", 1.0, "pos")], False),
        "inversegaussian": ("InverseGaussian",
                            [("mu", 1.0, "pos"),
                             ("lambda", 1.0, "pos")], False),
        "halfnormal": ("HalfNormal", [("mu", 0.0, "any"),
                                      ("sigma", 1.0, "pos")],
                       False),
        "burr": ("Burr", [("alpha", 1.0, "pos"), ("c", 1.0, "pos"),
                          ("k", 1.0, "pos")], False),
        # غلام (گام ۱۴۶۷): Triangular با a حد پایین، b قله و
        # c حد بالا؛ پیش‌فرض مستند 0 و 0.5 و 1 است.
        "triangular": ("Triangular", [("a", 0.0, "any"),
                                      ("b", 0.5, "any"),
                                      ("c", 1.0, "any")], False),
    }
    DISCRETE = {spec[0] for spec in SPECS.values() if spec[2]}

    def mean_var(canon, v):
        """Documented mean/variance; Inf where not finite."""
        g = math.gamma
        if canon == "Exponential":
            return v[0], v[0] ** 2
        if canon == "Weibull":
            a, b = v
            m = a * g(1 + 1 / b)
            return m, a ** 2 * g(1 + 2 / b) - m ** 2
        if canon == "Gamma":
            return v[0] * v[1], v[0] * v[1] ** 2
        if canon == "Beta":
            a, b = v
            return (a / (a + b),
                    a * b / ((a + b) ** 2 * (a + b + 1)))
        if canon == "Lognormal":
            mu, s = v
            return (math.exp(mu + s * s / 2),
                    (math.exp(s * s) - 1) * math.exp(2 * mu + s * s))
        if canon == "Uniform":
            return (v[0] + v[1]) / 2, (v[1] - v[0]) ** 2 / 12
        if canon == "Poisson":
            return v[0], v[0]
        if canon == "Binomial":
            return v[0] * v[1], v[0] * v[1] * (1 - v[1])
        if canon == "Rayleigh":
            return (v[0] * math.sqrt(math.pi / 2),
                    (4 - math.pi) / 2 * v[0] ** 2)
        if canon == "Logistic":
            return v[0], math.pi ** 2 * v[1] ** 2 / 3
        if canon == "ExtremeValue":
            return (v[0] - 0.5772156649015329 * v[1],
                    math.pi ** 2 * v[1] ** 2 / 6)
        if canon == "GeneralizedExtremeValue":
            k, s, mu = v
            if k == 0:
                return (mu + 0.5772156649015329 * s,
                        math.pi ** 2 * s * s / 6)
            mean = (mu + s * (g(1 - k) - 1) / k if k < 1
                    else math.inf)
            var = (s * s * (g(1 - 2 * k) - g(1 - k) ** 2) / k ** 2
                   if k < 0.5 else math.inf)
            return mean, var
        if canon == "GeneralizedPareto":
            k, s, theta = v
            mean = theta + s / (1 - k) if k < 1 else math.inf
            var = (s * s / ((1 - k) ** 2 * (1 - 2 * k))
                   if k < 0.5 else math.inf)
            return mean, var
        if canon == "NegativeBinomial":
            r, p = v
            return r * (1 - p) / p, r * (1 - p) / p ** 2
        if canon == "Rician":
            from scipy import special as _sp
            s, sig = v
            nu = s * s / (2 * sig * sig)
            mean = (sig * math.sqrt(math.pi / 2)
                    * float(_sp.hyp1f1(-0.5, 1.0, -nu)))
            return mean, 2 * sig * sig + s * s - mean ** 2
        if canon == "Nakagami":
            mu, om = v
            ratio = g(mu + 0.5) / g(mu)
            mean = ratio * math.sqrt(om / mu)
            return mean, om * (1 - ratio ** 2 / mu)
        if canon == "BirnbaumSaunders":
            beta, gam = v
            return (beta * (1 + gam * gam / 2),
                    (beta * gam) ** 2 * (1 + 5 * gam * gam / 4))
        if canon == "InverseGaussian":
            return v[0], v[0] ** 3 / v[1]
        if canon == "HalfNormal":
            return (v[0] + v[1] * math.sqrt(2 / math.pi),
                    v[1] ** 2 * (1 - 2 / math.pi))
        if canon == "Triangular":
            # غلام (گام ۱۴۶۷): میانگین (a+b+c)/3 و واریانس
            # (a^2+b^2+c^2-ab-ac-bc)/18 از فرمول مستند.
            a, b, c = v
            return ((a + b + c) / 3,
                    (a * a + b * b + c * c
                     - a * b - a * c - b * c) / 18)
        if canon == "Burr":
            alpha, c, k = v
            mean = (alpha * g(k - 1 / c) * g(1 + 1 / c) / g(k)
                    if c * k > 1 else math.inf)
            if c * k <= 2:
                return mean, math.inf
            ex2 = alpha ** 2 * g(k - 2 / c) * g(1 + 2 / c) / g(k)
            return mean, ex2 - mean ** 2
        return math.nan, math.nan

    def scalar(name, v, what):
        if isinstance(v, (StructArray, CellArray)) \
                or text_of(v) is not None:
            err(name, f"{what} اسکالر عددی باشد")
        a = np.asarray(getattr(v, "data", v), dtype=float)
        if a.size != 1 or np.iscomplexobj(np.asarray(v)):
            err(name, f"{what} اسکالر عددی باشد")
        return float(a.ravel()[0])

    def pdobj_of(v):
        """Dict for a distribution-object struct, else None."""
        if not isinstance(v, StructArray) or v.size != 1 \
                or "DistributionName" not in v.fields \
                or "ParameterValues" not in v.fields:
            return None
        row = v.data[0][0]
        dist = row["DistributionName"]
        dist = dist if isinstance(dist, str) else text_of(dist)
        if dist is None or not str(dist).strip():
            return None
        try:
            vals = np.asarray(row["ParameterValues"],
                              dtype=float).ravel()
        except (TypeError, ValueError):
            return None
        if vals.size == 0:
            return None
        trunc = None
        if "Truncation" in row:
            t = np.asarray(row["Truncation"], dtype=float).ravel()
            if t.size == 2:
                trunc = (float(t[0]), float(t[1]))
        return {"dist": str(dist).strip(),
                "params": [float(t) for t in vals],
                "row": row, "fields": list(v.fields),
                "trunc": trunc}

    def build_object(canon, names, vals):
        mean, var = mean_var(canon, vals)
        prow = {k: np.array([[x]]) for k, x in zip(names, vals)}
        fields = (["DistributionName"] + list(names) +
                  ["ParameterNames", "ParameterValues", "Params",
                   "NumParameters", "IsTruncated", "Mean",
                   "Variance"])
        row = {"DistributionName": canon,
               "ParameterNames": CellArray([list(names)]),
               "ParameterValues": np.array([vals], dtype=float),
               "Params": StructArray(list(names), [[prow]]),
               "NumParameters": np.array([[float(len(names))]]),
               "IsTruncated": np.array([[0.0]]),
               "Mean": np.array([[mean]]),
               "Variance": np.array([[var]])}
        row.update(prow)
        return StructArray(fields, [[row]])

    # ---- makedist ---------------------------------------------
    def h_makedist(it, args, requested):
        if not args:
            return None
        dist = args[0] if isinstance(args[0], str) \
            else text_of(args[0])
        if dist is None:
            return None
        key = str(dist).strip().lower()
        if key in ("normal", "tlocationscale"):
            return None  # owner: ext_compat597
        spec = SPECS.get(key)
        if spec is None:
            err("makedist",
                f"توزیع «{dist}» ساخته نمی‌شود؛ Normal و "
                "tLocationScale و " +
                " و ".join(sorted(s[0] for s in SPECS.values())) +
                " هست")
        canon, params, _disc = spec
        rest = list(args[1:])
        if len(rest) % 2:
            err("makedist", "گزینه‌های نام-مقدار جفت باشند")
        vals = {p: d for p, d, _r in params}
        for i in range(0, len(rest), 2):
            name = rest[i] if isinstance(rest[i], str) \
                else text_of(rest[i])
            match = [p for p, _d, _r in params
                     if name is not None
                     and p.lower() == str(name).strip().lower()]
            if not match:
                err("makedist",
                    f"پارامتر «{name}» برای {canon} نیست؛ "
                    + " و ".join(p for p, _d, _r in params)
                    + " هست")
            vals[match[0]] = scalar("makedist", rest[i + 1],
                                    match[0])
        out = []
        for p, _d, rule in params:
            x = vals[p]
            if not math.isfinite(x):
                err("makedist", f"{p} متناهی باشد")
            if rule == "pos" and x <= 0:
                err("makedist", f"{p} مثبت باشد")
            if rule == "nonneg" and x < 0:
                err("makedist", f"{p} نامنفی باشد")
            if rule == "prob" and not 0 <= x <= 1:
                err("makedist", f"{p} میان 0 و 1 باشد")
            if rule == "probpos" and not 0 < x <= 1:
                err("makedist", f"{p} میان 0 (باز) و 1 باشد")
            if rule == "intpos" and (x <= 0 or x != int(x)):
                err("makedist", f"{p} صحیح مثبت باشد")
            out.append(x)
        if canon == "Uniform" and not out[0] < out[1]:
            err("makedist", "Lower از Upper کوچک‌تر باشد")
        # غلام (گام ۱۴۶۷): قله میان دو سر باشد و دو سر یکی
        # نباشند، وگرنه چگالی مثلثی تعریف نمی‌شود.
        if canon == "Triangular" and not (
                out[0] <= out[1] <= out[2] and out[0] < out[2]):
            err("makedist", "برای Triangular باید a<=b<=c و a<c باشد")
        return build_object(canon, [p for p, _d, _r in params], out)

    # ---- generic evaluation through the previous chain --------
    def base_eval(it, name, pd, x):
        out = delegate(it, name,
                       [pd["dist"], np.asarray(x, dtype=float)]
                       + [np.array([[p]]) for p in pd["params"]], 1)
        return np.asarray(getattr(out, "data", out), dtype=float)

    def trunc_bounds(it, pd):
        lo, hi = pd["trunc"]
        flo = float(base_eval(it, "cdf", pd, [[lo]]).ravel()[0]) \
            if math.isfinite(lo) else 0.0
        if math.isfinite(lo) and pd["dist"] in DISCRETE \
                and lo == int(lo):
            # F(lo) already includes pmf(lo); the truncated mass
            # starts at lo, so renormalise from F(lo-).
            flo -= float(base_eval(it, "pdf", pd,
                                   [[lo]]).ravel()[0])
        fhi = float(base_eval(it, "cdf", pd, [[hi]]).ravel()[0]) \
            if math.isfinite(hi) else 1.0
        return lo, hi, flo, fhi

    def eval_cdf(it, pd, x, upper=False):
        x = np.asarray(x, dtype=float)
        if pd["trunc"] is None:
            f = base_eval(it, "cdf", pd, x)
        else:
            lo, hi, flo, fhi = trunc_bounds(it, pd)
            f = np.clip((base_eval(it, "cdf", pd, x) - flo)
                        / (fhi - flo), 0.0, 1.0)
        return 1.0 - f if upper else f

    def eval_pdf(it, pd, x):
        x = np.asarray(x, dtype=float)
        f = base_eval(it, "pdf", pd, x)
        if pd["trunc"] is None:
            return f
        lo, hi, flo, fhi = trunc_bounds(it, pd)
        return np.where((x >= lo) & (x <= hi), f / (fhi - flo), 0.0)

    def eval_icdf(it, pd, p):
        p = np.asarray(p, dtype=float)
        if np.any((p < 0) | (p > 1)):
            err("icdf", "احتمال میان 0 و 1 باشد")
        if pd["trunc"] is None:
            return base_eval(it, "icdf", pd, p)
        lo, hi, flo, fhi = trunc_bounds(it, pd)
        q = flo + p * (fhi - flo)
        x = base_eval(it, "icdf", pd, q)
        x = np.clip(x, lo, hi)
        if math.isfinite(lo):
            x = np.where(p == 0, lo, x)
        if math.isfinite(hi):
            x = np.where(p == 1, hi, x)
        return x

    # ---- summary methods --------------------------------------
    def make_summary(name):
        def h(it, args, requested):
            if not args:
                return None
            pd = pdobj_of(args[0])
            if pd is None:
                return None
            if len(args) != 1:
                err(name, f"{name}(pd) یک آرگومان می‌خواهد")
            row = pd["row"]
            if name in ("mean", "var"):
                field = "Mean" if name == "mean" else "Variance"
                if field in row:
                    return np.asarray(row[field], dtype=float)
                spec = SPECS.get(pd["dist"].lower())
                if spec is None:
                    err(name, f"توزیع «{pd['dist']}» شناخته نیست")
                m, v = mean_var(spec[0], pd["params"])
                return np.array([[m if name == "mean" else v]])
            if name == "std":
                var = h_var(it, args, requested)
                return np.sqrt(np.asarray(var, dtype=float))
            if name == "median":
                return eval_icdf(it, pd, np.array([[0.5]]))
            q = eval_icdf(it, pd, np.array([[0.25, 0.75]]))
            return np.array([[q.ravel()[1] - q.ravel()[0]]])
        return h

    h_var = make_summary("var")

    # ---- truncated cdf/pdf/icdf/random ------------------------
    def h_cdf(it, args, requested):
        if not args:
            return None
        pd = pdobj_of(args[0])
        if pd is None or pd["trunc"] is None:
            return None
        rest = list(args[1:])
        upper = False
        if len(rest) == 2:
            t = rest[1] if isinstance(rest[1], str) \
                else text_of(rest[1])
            if t is None or str(t).strip().lower() != "upper":
                err("cdf", "گزینهٔ شیء فقط 'upper' است")
            upper = True
            rest = rest[:1]
        if len(rest) != 1:
            err("cdf", "cdf(pd,x) یا cdf(pd,x,'upper')")
        x = np.asarray(getattr(rest[0], "data", rest[0]),
                       dtype=float)
        return eval_cdf(it, pd, x, upper)

    def h_pdf(it, args, requested):
        if not args:
            return None
        pd = pdobj_of(args[0])
        if pd is None or pd["trunc"] is None:
            return None
        if len(args) != 2:
            err("pdf", "pdf(pd,x) یک آرگومان پس از شیء می‌خواهد")
        x = np.asarray(getattr(args[1], "data", args[1]),
                       dtype=float)
        return eval_pdf(it, pd, x)

    def h_icdf(it, args, requested):
        if not args:
            return None
        pd = pdobj_of(args[0])
        if pd is None or pd["trunc"] is None:
            return None
        if len(args) != 2:
            err("icdf", "icdf(pd,p) یک آرگومان پس از شیء می‌خواهد")
        p = np.asarray(getattr(args[1], "data", args[1]),
                       dtype=float)
        return eval_icdf(it, pd, p)

    def h_random(it, args, requested):
        if not args:
            return None
        pd = pdobj_of(args[0])
        if pd is None or pd["trunc"] is None:
            return None
        u = delegate(it, "rand", list(args[1:]), 1)
        u = np.asarray(getattr(u, "data", u), dtype=float)
        return eval_icdf(it, pd, u)

    HANDLERS = {
        "makedist": h_makedist,
        "mean": make_summary("mean"),
        "std": make_summary("std"),
        "var": h_var,
        "median": make_summary("median"),
        "iqr": make_summary("iqr"),
        "cdf": h_cdf,
        "pdf": h_pdf,
        "icdf": h_icdf,
        "random": h_random,
    }

    if not getattr(_mr, "_statistics1373_installed", False):
        _mr._statistics1373_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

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

    # ---- truncate / negloglik (new names) ---------------------
    def truncated_moments(it, pd):
        lo, hi, flo, fhi = trunc_bounds(it, pd)
        delta = fhi - flo
        if pd["dist"] in DISCRETE:
            k_lo = math.ceil(lo) if math.isfinite(lo) else int(
                math.floor(float(base_eval(
                    it, "icdf", pd, [[1e-12]]).ravel()[0])))
            k_hi = math.floor(hi) if math.isfinite(hi) else int(
                math.ceil(float(base_eval(
                    it, "icdf", pd, [[1 - 1e-12]]).ravel()[0])))
            if k_hi - k_lo > 1000000:
                err("truncate", "بازهٔ گسسته بیش از حد بزرگ است")
            ks = np.arange(k_lo, k_hi + 1, dtype=float)
            pmf = base_eval(it, "pdf", pd, ks.reshape(1, -1)).ravel()
            pmf = pmf / pmf.sum()
            mean = float((ks * pmf).sum())
            return mean, float((ks ** 2 * pmf).sum()) - mean ** 2
        nodes, weights = np.polynomial.legendre.leggauss(256)
        u = 0.5 * (nodes + 1)
        x = base_eval(it, "icdf", pd,
                      (flo + u * delta).reshape(1, -1)).ravel()
        mean = float((weights * x).sum() / 2)
        ex2 = float((weights * x ** 2).sum() / 2)
        return mean, ex2 - mean ** 2

    def b_truncate(it, a):
        if len(a) != 3:
            err("truncate", "truncate(pd,lower,upper) می‌خواهد")
        pd = pdobj_of(a[0])
        if pd is None:
            err("truncate", "آرگومان نخست شیء توزیع باشد")
        lo = scalar("truncate", a[1], "lower")
        hi = scalar("truncate", a[2], "upper")
        if pd["trunc"] is not None:
            lo = max(lo, pd["trunc"][0])
            hi = min(hi, pd["trunc"][1])
        if not lo < hi:
            err("truncate", "lower از upper کوچک‌تر باشد")
        pd = dict(pd, trunc=(lo, hi))
        _lo, _hi, flo, fhi = trunc_bounds(it, pd)
        if not fhi > flo:
            err("truncate", "در این بازه جرم احتمالی نیست")
        mean, var = truncated_moments(it, pd)
        fields = list(pd["fields"])
        row = dict(pd["row"])
        row["IsTruncated"] = np.array([[1.0]])
        if "IsTruncated" not in fields:
            fields.append("IsTruncated")
        row["Truncation"] = np.array([[lo, hi]], dtype=float)
        if "Truncation" not in fields:
            fields.append("Truncation")
        row["Mean"] = np.array([[mean]])
        row["Variance"] = np.array([[var]])
        for f in ("Mean", "Variance"):
            if f not in fields:
                fields.append(f)
        return StructArray(fields, [[row]])

    def b_negloglik(it, a):
        if len(a) != 2:
            err("negloglik", "negloglik(pd,x) می‌خواهد")
        pd = pdobj_of(a[0])
        if pd is None:
            err("negloglik", "آرگومان نخست شیء توزیع باشد")
        if isinstance(a[1], (StructArray, CellArray)) \
                or text_of(a[1]) is not None:
            err("negloglik", "x بردار عددی باشد")
        x = np.asarray(getattr(a[1], "data", a[1]), dtype=float)
        f = eval_pdf(it, pd, x)
        with np.errstate(divide="ignore", invalid="ignore"):
            return np.array([[-float(np.log(f).sum())]])

    return {
        "truncate": (b_truncate,
                     "truncate(pd,lower,upper) truncated "
                     "probability distribution object"
                     "\nمثال: y = truncate(makedist('Normal'),-1,1)",
                     (3, 1), "Statistics"),
        "negloglik": (b_negloglik,
                      "negloglik(pd,x) negative log likelihood "
                      "of data x under distribution pd"
                      "\nمثال: y = negloglik(makedist('Normal'),"
                      "[0 1])",
                      (2, 1), "Statistics"),
    }
