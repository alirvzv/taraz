# -*- coding: utf-8 -*-
# Gholam: این فایل دو توزیع باقی‌ماندهٔ شکاف پایان گام ۱۴۷۰ را
# می‌بندد: Multinomial و Pearson. هر دو در MATLAB فقط با
# makedist ساخته می‌شوند و fitdist ندارند (جدول truncate
# مستندات)، پس fitdist برایشان خطای نام‌دار می‌دهد نه برازش
# ساختگی. Multinomial شیء تک‌سعی است: خروجی برچسب ۱..k با
# احتمال Probabilities (از مثال مستند random(pd,10,5) که هر
# درایه یک سعی است)؛ شمارش چندسعی کار mnpdf/mnrnd موجود است.
# Pearson با mu/sigma/gamma/kurt مشخص می‌شود و تایپ ۰ تا ۷ از
# گشتاورها مشتق می‌شود؛ هر تایپ به توزیع شناخته‌شده‌اش برگردانده
# شد و تایپ ۴ از معادلهٔ دیفرانسیل پیرسون انتگرال گرفته شد.
"""Step 1471 (Lane 2, vertical toolbox depth): Multinomial and
Pearson distributions -- the last two names of the gap named at
the end of step 1470.

Probe witness before this module (mr.run_source, tree at step
1470): 21/21 probes errored -- makedist for both names (default
and parameterised), object pdf/cdf/icdf/random/mean/var/median/
negloglik/truncate, generic pdf/cdf/icdf('Pearson',...), and
pearspdf/pearscdf/pearsinv/pearsrnd undefined.  Guard:
tests/statistics/test_vertical1471.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1471 sorts after _stats1470, so this
module's call_named wrapper is the outermost statistics wrapper
and can claim these names before step 1373 errors on them.
mr.py untouched.

Documented semantics added (MathWorks makedist /
MultinomialDistribution / PearsonDistribution / pearspdf /
pearscdf / pearsrnd pages; no MATLAB code copied):

- Multinomial: makedist('Multinomial','Probabilities',p),
  default [0.5 0.5]; p in [0,1], sum 1.  The object is a
  single trial: random(pd) is an outcome label in 1..k,
  random(pd,10,5) a 10-by-5 array of labels (documented
  example); pdf(pd,x) = p_x at integer labels, cdf the
  cumulative sum, mean/var of the label.  Count-vector
  probabilities stay with mnpdf/mnrnd (already in tree).
  No generic pdf('Multinomial',...) form is documented (the
  parameter is a vector), so none is added -- the
  PiecewiseLinear precedent of step 1470.
- Pearson: makedist('Pearson','mu',m,'sigma',s,'gamma',g,
  'kurt',k), defaults 0/1/0/3; sigma > 0 and kurt > gamma^2+1
  (documented constraint).  Type 0-7 is derived from the
  moments by the Pearson kappa classification: 0 Normal,
  1 four-parameter beta, 2 symmetric beta, 3 shifted gamma,
  4 Pearson-system density (log-density integrated from the
  Pearson ODE, normalising constant by quadrature), 5 inverse
  gamma, 6 beta-prime (F location-scale), 7 scaled Student t.
  Types 1 and 6 solve their two shape parameters from
  (gamma,kurt) numerically and the construction is rejected
  with a named error if the moment residual is not tiny, so
  wrong numbers are never returned silently.  Generic
  pdf/cdf/icdf/random('Pearson',...) forms and the documented
  pearspdf/pearscdf/pearsinv/pearsrnd (with [f,type,coefs]
  outputs) work; invalid generic parameters give NaN (tree
  convention), invalid pearspdf parameters give NaN with
  type NaN (documented).
- Both are makedist-only in MATLAB: fitdist, paramci and
  proflik error by name.  Methods on both objects: pdf/cdf/
  icdf/random/mean/var/std/median/iqr/negloglik/truncate.

Honest remainder (MATLAB is not on this machine): the exact
NumParameters of Multinomial (set to numel(Probabilities)),
whether PearsonDistribution exposes a type property (not
added; pearspdf returns the type), the coefs convention
(denominator of d(log p)/dx = -(a+x)/(c1+c2*x+c3*x^2) for the
raw variable, derived from the standardised Pearson
coefficients), Multinomial truncate renormalisation over the
labels inside [lower,upper], and the existence of the generic
'Pearson' form are stated assumptions, not verified facts.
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

    CANON = {"multinomial": "Multinomial", "pearson": "Pearson"}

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

    # -------------------------------------------------- Multinomial
    def check_probs(p, fname):
        p = np.asarray(p, dtype=float).ravel()
        if p.size == 0 or not np.all(np.isfinite(p)) \
                or np.any(p < 0) or np.any(p > 1):
            err(fname, "'Probabilities' برداری از مقادیر بازهٔ "
                "[0,1] باشد")
        if abs(float(np.sum(p)) - 1.0) > 1e-8:
            err(fname, "جمع 'Probabilities' باید 1 باشد")
        return p

    def mn_moments(p):
        labels = np.arange(1, len(p) + 1, dtype=float)
        mean = float(np.sum(labels * p))
        var = float(np.sum(labels ** 2 * p) - mean ** 2)
        return mean, max(var, 0.0)

    def build_multinomial(p):
        mean, var = mn_moments(p)
        prow = {"Probabilities": np.asarray([p], dtype=float)}
        fields = ["DistributionName", "Probabilities",
                  "ParameterNames", "ParameterValues", "Params",
                  "NumParameters", "IsTruncated", "Mean",
                  "Variance"]
        row = {"DistributionName": "Multinomial",
               "Probabilities": np.asarray([p], dtype=float),
               "ParameterNames": CellArray([["Probabilities"]]),
               "ParameterValues": np.asarray([p], dtype=float),
               "Params": StructArray(["Probabilities"], [[prow]]),
               "NumParameters": np.array([[float(len(p))]]),
               "IsTruncated": np.array([[0.0]]),
               "Mean": np.array([[mean]]),
               "Variance": np.array([[var]])}
        return StructArray(fields, [[row]])

    def mn_effective(fields):
        """(labels, probs) after truncation renormalisation."""
        p = np.asarray(fields["Probabilities"],
                       dtype=float).ravel()
        labels = np.arange(1, len(p) + 1, dtype=float)
        if "Truncation" in fields:
            a = np.asarray(fields["Truncation"],
                           dtype=float).ravel()
            if a.size == 2:
                keep = (labels >= a[0]) & (labels <= a[1])
                labels, p = labels[keep], p[keep]
                mass = float(np.sum(p))
                if mass <= 0:
                    err("truncate", "برش با تکیه‌گاه توزیع جرم "
                        "مشترک ندارد")
                p = p / mass
        return labels, p

    def mn_pdf(fields, xq):
        labels, p = mn_effective(fields)
        xq = np.asarray(xq, dtype=float)
        out = np.zeros(xq.shape)
        for lab, pv in zip(labels, p):
            out = np.where(xq == lab, pv, out)
        return out

    def mn_cdf(fields, xq):
        labels, p = mn_effective(fields)
        xq = np.asarray(xq, dtype=float)
        out = np.zeros(xq.shape)
        cum = np.cumsum(p)
        for lab, cv in zip(labels, cum):
            out = np.where(xq >= lab, cv, out)
        return np.clip(out, 0.0, 1.0)

    def mn_icdf(fields, pv):
        labels, p = mn_effective(fields)
        pv = np.asarray(pv, dtype=float)
        if np.any(~np.isfinite(pv)) or np.any(pv < 0) \
                or np.any(pv > 1):
            err("icdf", "p در بازهٔ [0,1] باشد")
        cum = np.cumsum(p)
        idx = np.searchsorted(cum, pv, side="left")
        idx = np.clip(idx, 0, len(labels) - 1)
        return labels[idx]

    # -------------------------------------------------- Pearson core
    def pearson_type(gamma, kurt):
        b1, b2 = gamma * gamma, kurt
        if gamma == 0.0:
            if b2 == 3.0:
                return 0
            return 2 if b2 < 3.0 else 7
        d = 2.0 * b2 - 3.0 * b1 - 6.0
        if abs(d) <= 1e-10 * max(1.0, b2):
            return 3
        kappa = b1 * (b2 + 3.0) ** 2 / (4.0 * (4.0 * b2 - 3.0 * b1) * d)
        if kappa < 0:
            return 1
        if abs(kappa - 1.0) <= 1e-10:
            return 5
        return 4 if kappa < 1.0 else 6

    def pearson_coefs_std(gamma, kurt):
        # Gholam: ضرایب استاندارد معادلهٔ پیرسون؛ برای نرمال
        # (1,0,0) و برای گامای تایپ ۳ با دست چک شد.
        b1, b2 = gamma * gamma, kurt
        a = 10.0 * b2 - 12.0 * b1 - 18.0
        return ((4.0 * b2 - 3.0 * b1) / a,
                gamma * (b2 + 3.0) / a,
                (2.0 * b2 - 3.0 * b1 - 6.0) / a)

    _kernel_cache = {}

    def pearson_kernel(gamma, kurt):
        """Standardised (mean 0, var 1) Pearson kernel.

        Returns dict with type, pdf/cdf/icdf on arrays, support,
        and a random sampler taking a uniform array.  Raises
        EvalError if a numeric construction cannot match the
        requested moments.
        """
        key = (float(gamma), float(kurt))
        if key in _kernel_cache:
            return _kernel_cache[key]
        from scipy import stats as st
        typ = pearson_type(gamma, kurt)
        g = abs(gamma)
        kern = {"type": typ}

        def wrap(pdf, cdf, ppf, sup):
            kern["pdf"], kern["cdf"], kern["icdf"] = pdf, cdf, ppf
            kern["support"] = sup
            return kern

        if typ == 0:
            d = st.norm()
            wrap(lambda z: d.pdf(z), lambda z: d.cdf(z),
                 lambda p: d.ppf(p), (-math.inf, math.inf))
        elif typ == 2:
            alpha = (6.0 / (3.0 - kurt) - 3.0) / 2.0
            if alpha > 1e5:
                # Gholam: کشیدگی چسبیده به ۳؛ بتای متقارن با
                # آلفای غول‌پیکر عددی می‌ترکد و حدش نرمال است.
                d = st.norm()
                wrap(lambda z: d.pdf(z), lambda z: d.cdf(z),
                     lambda p: d.ppf(p), (-math.inf, math.inf))
            else:
                half = math.sqrt(2.0 * alpha + 1.0)
                d = st.beta(alpha, alpha)
                wrap(lambda z: d.pdf((z / half + 1) / 2) / (2 * half),
                     lambda z: d.cdf((z / half + 1) / 2),
                     lambda p: half * (2 * d.ppf(p) - 1),
                     (-half, half))
        elif typ == 7:
            nu = 4.0 + 6.0 / (kurt - 3.0)
            if nu > 1e5:
                d = st.norm()
                wrap(lambda z: d.pdf(z), lambda z: d.cdf(z),
                     lambda p: d.ppf(p), (-math.inf, math.inf))
            else:
                sc = math.sqrt((nu - 2.0) / nu)
                d = st.t(nu)
                wrap(lambda z: d.pdf(z / sc) / sc,
                     lambda z: d.cdf(z / sc),
                     lambda p: sc * d.ppf(p),
                     (-math.inf, math.inf))
        elif typ == 3:
            alpha = 4.0 / (g * g)
            d = st.gamma(alpha, scale=1.0 / math.sqrt(alpha))
            sh = math.sqrt(alpha)
            wrap(lambda z: d.pdf(z + sh), lambda z: d.cdf(z + sh),
                 lambda p: d.ppf(p) - sh, (-sh, math.inf))
        elif typ in (1, 6):
            from scipy.optimize import least_squares
            dist = st.beta if typ == 1 else st.betaprime
            starts = [(2, 2), (0.5, 0.5), (5, 2), (2, 5),
                      (10, 10), (0.3, 2)] if typ == 1 else \
                [(6, 3), (10, 5), (5, 2), (20, 10), (8, 8),
                 (15, 3)]

            def resid(t):
                a, b = math.exp(t[0]), math.exp(t[1])
                try:
                    sk, ku = dist.stats(a, b, moments="sk")
                    sk, ku = float(sk), float(ku)
                except Exception:
                    return [1e6, 1e6]
                if not (math.isfinite(sk) and math.isfinite(ku)):
                    return [1e6, 1e6]
                return [sk - g, ku + 3.0 - kurt]

            best = None
            for a0, b0 in starts:
                r = least_squares(
                    resid, [math.log(a0), math.log(b0)],
                    xtol=1e-14, ftol=1e-14)
                cost = float(np.sum(np.asarray(r.fun) ** 2))
                if best is None or cost < best[0]:
                    best = (cost, math.exp(r.x[0]),
                            math.exp(r.x[1]))
            cost, a, b = best
            if cost > 1e-18:
                err("makedist", f"ساخت Pearson تایپ {typ} برای "
                    f"gamma={gamma} و kurt={kurt} به گشتاورهای "
                    "درخواستی نرسید؛ عدد ساختگی برنمی‌گردد")
            d = dist(a, b)
            m, v = d.stats(moments="mv")
            m, sd = float(m), math.sqrt(float(v))
            wrap(lambda z: d.pdf(m + sd * z) * sd,
                 lambda z: d.cdf(m + sd * z),
                 lambda p: (d.ppf(p) - m) / sd,
                 (-m / sd, (1.0 - m) / sd if typ == 1
                  else math.inf))
        elif typ == 5:
            # gamma = 4*sqrt(alpha-2)/(alpha-3), alpha > 4
            A = g * g
            B = -6.0 * g * g - 16.0
            C = 9.0 * g * g + 32.0
            disc = B * B - 4.0 * A * C
            roots = [(-B + math.sqrt(disc)) / (2.0 * A),
                     (-B - math.sqrt(disc)) / (2.0 * A)]
            cand = [r for r in roots if r > 4.0]
            if not cand:
                err("makedist", "ساخت Pearson تایپ 5 برای این "
                    "گشتاورها ممکن نشد")
            d = st.invgamma(max(cand))
            m, v = d.stats(moments="mv")
            m, sd = float(m), math.sqrt(float(v))
            wrap(lambda z: d.pdf(m + sd * z) * sd,
                 lambda z: d.cdf(m + sd * z),
                 lambda p: (d.ppf(p) - m) / sd,
                 (-m / sd, math.inf))
        else:  # type 4, from the Pearson ODE
            from scipy.integrate import quad
            from scipy.optimize import brentq
            c0, c1, c2 = pearson_coefs_std(g, kurt)
            disc = 4.0 * c0 * c2 - c1 * c1
            if c2 <= 0 or disc <= 0:
                err("makedist", "ساخت Pearson تایپ 4 برای این "
                    "گشتاورها ممکن نشد")
            big_d = math.sqrt(disc)
            lam = -c1 / (2.0 * c2)
            a_scale = big_d / (2.0 * c2)
            m_exp = 1.0 / (2.0 * c2)
            nu_c = (c1 - c1 / (2.0 * c2)) * 2.0 / big_d

            def logf(z):
                z = np.asarray(z, dtype=float)
                u = (z - lam) / a_scale
                return (-m_exp * np.log1p(u * u)
                        - nu_c * np.arctan(u))

            mx = float(logf(np.array([lam]))[0])
            total = quad(
                lambda z: math.exp(float(logf(np.array([z]))[0])
                                   - mx),
                -math.inf, math.inf, limit=300)[0]
            lognorm = mx + math.log(total)

            def pdf(z):
                return np.exp(logf(z) - lognorm)

            def cdf(z):
                z = np.asarray(z, dtype=float)
                out = np.empty(z.shape)
                for i, zv in enumerate(z.ravel()):
                    out.ravel()[i] = quad(
                        lambda t: float(pdf(np.array([t]))[0]),
                        -math.inf, float(zv), limit=300)[0]
                return np.clip(out, 0.0, 1.0)

            # Gholam: جدول وارون برای random؛ icdf دقیق با
            # brentq روی cdf انتگرالی صیقل می‌خورد.
            t_grid = np.linspace(-12.0, 12.0, 8001)
            z_grid = lam + a_scale * np.sinh(t_grid)
            dens_t = pdf(z_grid) * a_scale * np.cosh(t_grid)
            cum = np.concatenate(
                [[0.0], np.cumsum(0.5 * (dens_t[1:] + dens_t[:-1])
                                  * np.diff(t_grid))])
            cum = cum / cum[-1]

            def icdf(p):
                p = np.asarray(p, dtype=float)
                out = np.empty(p.shape)
                for i, pv in enumerate(p.ravel()):
                    if pv <= 0:
                        out.ravel()[i] = -math.inf
                    elif pv >= 1:
                        out.ravel()[i] = math.inf
                    else:
                        guess = float(np.interp(pv, cum, z_grid))
                        lo_b, hi_b = guess - 1.0, guess + 1.0
                        while float(cdf(np.array([lo_b]))[0]) > pv:
                            lo_b -= max(1.0, abs(lo_b))
                        while float(cdf(np.array([hi_b]))[0]) < pv:
                            hi_b += max(1.0, abs(hi_b))
                        out.ravel()[i] = brentq(
                            lambda z: float(
                                cdf(np.array([z]))[0]) - pv,
                            lo_b, hi_b, xtol=1e-12, rtol=1e-12)
                return out

            wrap(pdf, cdf, icdf, (-math.inf, math.inf))
            kern["quantile_grid"] = (cum, z_grid)

        if gamma < 0:
            # Gholam: بازتاب؛ چولگی علامتش را عوض می‌کند و بقیهٔ
            # گشتاورها می‌مانند.
            pdf0, cdf0, icdf0 = kern["pdf"], kern["cdf"], \
                kern["icdf"]
            lo, hi = kern["support"]
            kern["pdf"] = lambda z: pdf0(-np.asarray(z, dtype=float))
            kern["cdf"] = lambda z: 1.0 - cdf0(
                -np.asarray(z, dtype=float))
            kern["icdf"] = lambda p: -icdf0(
                1.0 - np.asarray(p, dtype=float))
            kern["support"] = (-hi, -lo)
            if "quantile_grid" in kern:
                cum, z_grid = kern["quantile_grid"]
                kern["quantile_grid"] = (1.0 - cum[::-1],
                                         -z_grid[::-1])
        _kernel_cache[key] = kern
        return kern

    def check_pearson(mu, sigma, gamma, kurt, fname):
        if not math.isfinite(mu):
            err(fname, "'mu' متناهی باشد")
        if not (sigma > 0 and math.isfinite(sigma)):
            err(fname, "'sigma' مثبت و متناهی باشد")
        if not math.isfinite(gamma):
            err(fname, "'gamma' متناهی باشد")
        if not math.isfinite(kurt) or kurt <= gamma * gamma + 1.0:
            err(fname, "'kurt' باید از gamma^2+1 بزرگ‌تر باشد")
        return mu, sigma, gamma, kurt

    def pearson_params_valid(mu, sigma, gamma, kurt):
        return (math.isfinite(mu) and sigma > 0
                and math.isfinite(sigma) and math.isfinite(gamma)
                and math.isfinite(kurt)
                and kurt > gamma * gamma + 1.0)

    def build_pearson(mu, sigma, gamma, kurt):
        names = ["mu", "sigma", "gamma", "kurt"]
        vals = [mu, sigma, gamma, kurt]
        prow = {k: np.array([[float(v)]])
                for k, v in zip(names, vals)}
        fields = ["DistributionName"] + names + [
            "ParameterNames", "ParameterValues", "Params",
            "NumParameters", "IsTruncated", "Mean", "Variance"]
        row = {"DistributionName": "Pearson",
               "ParameterNames": CellArray([list(names)]),
               "ParameterValues": np.array([vals], dtype=float),
               "Params": StructArray(list(names), [[prow]]),
               "NumParameters": np.array([[4.0]]),
               "IsTruncated": np.array([[0.0]]),
               "Mean": np.array([[mu]]),
               "Variance": np.array([[sigma * sigma]])}
        row.update(prow)
        return StructArray(fields, [[row]])

    def pearson_of(fields):
        return tuple(float(np.asarray(fields[k],
                                      dtype=float).ravel()[0])
                     for k in ("mu", "sigma", "gamma", "kurt"))

    def trunc_bounds(fields):
        if "Truncation" in fields:
            a = np.asarray(fields["Truncation"],
                           dtype=float).ravel()
            if a.size == 2:
                return float(a[0]), float(a[1])
        return None

    def pe_pdf(mu, sigma, gamma, kurt, xq, bounds=None):
        kern = pearson_kernel(gamma, kurt)
        xq = np.asarray(xq, dtype=float)
        dens = kern["pdf"]((xq - mu) / sigma) / sigma
        if bounds is not None:
            lo, hi = bounds
            mass = float((kern["cdf"](np.array([(hi - mu) / sigma]))
                          - kern["cdf"](np.array(
                              [(lo - mu) / sigma]))).ravel()[0])
            dens = np.where((xq >= lo) & (xq <= hi),
                            dens / mass, 0.0)
        return dens

    def pe_cdf(mu, sigma, gamma, kurt, xq, bounds=None):
        kern = pearson_kernel(gamma, kurt)
        xq = np.asarray(xq, dtype=float)
        out = kern["cdf"]((xq - mu) / sigma)
        if bounds is not None:
            lo, hi = bounds
            flo = float(kern["cdf"](np.array([(lo - mu) / sigma])).ravel()[0])
            fhi = float(kern["cdf"](np.array([(hi - mu) / sigma])).ravel()[0])
            out = np.clip((out - flo) / (fhi - flo), 0.0, 1.0)
            out = np.where(xq <= lo, 0.0,
                           np.where(xq >= hi, 1.0, out))
        return out

    def pe_icdf(mu, sigma, gamma, kurt, pv, bounds=None):
        pv = np.asarray(pv, dtype=float)
        if np.any(~np.isfinite(pv)) or np.any(pv < 0) \
                or np.any(pv > 1):
            err("icdf", "p در بازهٔ [0,1] باشد")
        kern = pearson_kernel(gamma, kurt)
        if bounds is not None:
            lo, hi = bounds
            flo = float(kern["cdf"](np.array([(lo - mu) / sigma])).ravel()[0])
            fhi = float(kern["cdf"](np.array([(hi - mu) / sigma])).ravel()[0])
            pv = flo + pv * (fhi - flo)
        return mu + sigma * kern["icdf"](pv)

    def pe_random(it, mu, sigma, gamma, kurt, shape, bounds=None):
        kern = pearson_kernel(gamma, kurt)
        u = it._rng.random(shape)
        if bounds is not None:
            lo, hi = bounds
            flo = float(kern["cdf"](np.array([(lo - mu) / sigma])).ravel()[0])
            fhi = float(kern["cdf"](np.array([(hi - mu) / sigma])).ravel()[0])
            u = flo + u * (fhi - flo)
        if "quantile_grid" in kern:
            cum, z_grid = kern["quantile_grid"]
            z = np.interp(u, cum, z_grid)
        else:
            z = kern["icdf"](u)
        return mu + sigma * z

    def pe_moments(mu, sigma, gamma, kurt, bounds):
        if bounds is None:
            return mu, sigma * sigma
        from scipy.integrate import quad
        lo, hi = bounds
        m1 = quad(lambda t: t * float(pe_pdf(
            mu, sigma, gamma, kurt, np.array([[t]]),
            bounds).ravel()[0]), lo, hi, limit=300)[0]
        m2 = quad(lambda t: t * t * float(pe_pdf(
            mu, sigma, gamma, kurt, np.array([[t]]),
            bounds).ravel()[0]), lo, hi, limit=300)[0]
        return m1, max(m2 - m1 * m1, 0.0)

    def pearson_coefs(mu, sigma, gamma, kurt):
        # Gholam: مخرج معادلهٔ مستند d(log p)/dx=-(a+x)/(c1+c2 x
        # +c3 x^2) برای متغیر خام؛ از ضرایب استاندارد با
        # جایگذاری z=(x-mu)/sigma درمی‌آید.
        b0, b1, b2 = pearson_coefs_std(gamma, kurt)
        return np.array([[
            sigma * sigma * b0 - sigma * b1 * mu + b2 * mu * mu,
            sigma * b1 - 2.0 * b2 * mu,
            b2]])

    # -------------------------------------------------- objects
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

    # -------------------------------------------------- handlers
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
        if canon == "Multinomial":
            p = np.array([0.5, 0.5])
            for key, val in omap.items():
                if key != "probabilities":
                    err("makedist", f"پارامتر «{key}» در "
                        "Multinomial نیست؛ پارامتر: Probabilities")
                va = numeric(val)
                if va is None or min(va.shape) != 1:
                    err("makedist", "'Probabilities' بردار باشد")
                p = va.ravel(order="F")
            return build_multinomial(check_probs(p, "makedist"))
        vals = {"mu": 0.0, "sigma": 1.0, "gamma": 0.0, "kurt": 3.0}
        for key, val in omap.items():
            if key not in vals:
                err("makedist", f"پارامتر «{key}» در Pearson "
                    "نیست؛ پارامترها: mu و sigma و gamma و kurt")
            v = scalar(val)
            if v is None:
                err("makedist", f"'{key}' اسکالر باشد")
            vals[key] = v
        mu, sigma, gamma, kurt = check_pearson(
            vals["mu"], vals["sigma"], vals["gamma"],
            vals["kurt"], "makedist")
        pearson_kernel(gamma, kurt)  # ساخت ناممکن همین‌جا خطا بدهد
        return build_pearson(mu, sigma, gamma, kurt)

    def h_fitdist(it, args, requested):
        if len(args) < 2:
            return None
        dist = text(args[1])
        if dist is None:
            return None
        canon = CANON.get(dist.lower())
        if canon is None:
            return None
        err("fitdist", f"{canon} با fitdist برازش نمی‌شود؛ "
            "در MATLAB فقط با makedist ساخته می‌شود")

    def generic_pearson(name, args):
        if len(args) < 2:
            return None
        dist = text(args[0])
        if dist is None or dist.lower() != "pearson":
            return None
        xq = numeric(args[1])
        if xq is None:
            err(name, "x عددی باشد")
        params = [0.0, 1.0, 0.0, 3.0]
        rest = list(args[2:])
        upper = False
        if rest and (text(rest[-1]) or "").lower() == "upper":
            upper = True
            rest = rest[:-1]
        if len(rest) > 4:
            err(name, "Pearson چهار پارامتر دارد: mu و sigma و "
                "gamma و kurt")
        for i, v in enumerate(rest):
            sv = scalar(v)
            if sv is None:
                err(name, "پارامترها اسکالر باشند")
            params[i] = sv
        # Gholam: صورت عمومی پارامتر نامعتبر را NaN می‌دهد،
        # همان قرارداد صورت عمومی بقیهٔ توزیع‌ها در این درخت.
        if not pearson_params_valid(*params):
            return np.full(xq.shape, np.nan)
        if name == "pdf":
            return pe_pdf(*params, xq)
        if name == "cdf":
            out = pe_cdf(*params, xq)
            return 1.0 - out if upper else out
        if name == "icdf":
            return pe_icdf(*params, xq)
        return None

    def h_random_generic(it, args):
        if not args:
            return None
        dist = text(args[0])
        if dist is None or dist.lower() != "pearson":
            return None
        params = [0.0, 1.0, 0.0, 3.0]
        rest = list(args[1:])
        if len(rest) >= 5:
            for i in range(4):
                v = scalar(rest[i])
                if v is None:
                    err("random", "پارامترها اسکالر باشند")
                params[i] = v
            rest = rest[4:]
        check_pearson(*params, "random")
        shape = shape_args(rest, "random")
        return pe_random(it, *params, shape)

    def h_method(it, name, args, requested):
        if not args:
            return None
        if name in ("pdf", "cdf", "icdf"):
            gen = generic_pearson(name, args)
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
        bounds = trunc_bounds(fields)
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
            if canon == "Multinomial":
                if name == "pdf":
                    return mn_pdf(fields, xq)
                if name == "cdf":
                    out = mn_cdf(fields, xq)
                    return 1.0 - out if upper else out
                return mn_icdf(fields, xq)
            params = pearson_of(fields)
            if name == "pdf":
                return pe_pdf(*params, xq, bounds)
            if name == "cdf":
                out = pe_cdf(*params, xq, bounds)
                return 1.0 - out if upper else out
            return pe_icdf(*params, xq, bounds)
        if name == "random":
            shape = shape_args(list(args[1:]), "random")
            if canon == "Multinomial":
                labels, p = mn_effective(fields)
                u = it._rng.random(shape)
                idx = np.searchsorted(np.cumsum(p), u,
                                      side="left")
                idx = np.clip(idx, 0, len(labels) - 1)
                return labels[idx]
            return pe_random(it, *pearson_of(fields), shape,
                             bounds)
        if name in ("mean", "var", "std", "median", "iqr"):
            if len(args) != 1:
                err(name, f"{name}(pd) یک آرگومان می‌گیرد")
            if canon == "Multinomial":
                labels, p = mn_effective(fields)
                mean = float(np.sum(labels * p))
                var = float(np.sum(labels ** 2 * p) - mean ** 2)
                if name == "mean":
                    return np.array([[mean]])
                if name == "var":
                    return np.array([[max(var, 0.0)]])
                if name == "std":
                    return np.array([[math.sqrt(max(var, 0.0))]])
                if name == "median":
                    return mn_icdf(fields, np.array([[0.5]]))
                q = mn_icdf(fields, np.array([[0.25, 0.75]]))
                return np.array([[float(q.ravel()[1]
                                        - q.ravel()[0])]])
            params = pearson_of(fields)
            if name in ("mean", "var", "std"):
                mean, var = pe_moments(*params, bounds)
                return np.array([[mean if name == "mean"
                                  else var if name == "var"
                                  else math.sqrt(var)]])
            if name == "median":
                return pe_icdf(*params, np.array([[0.5]]), bounds)
            q = pe_icdf(*params, np.array([[0.25, 0.75]]), bounds)
            return np.array([[float(q.ravel()[1] - q.ravel()[0])]])
        if name == "negloglik":
            if len(args) != 2:
                err(name, "negloglik(pd,x) دو آرگومان می‌گیرد")
            xq = numeric(args[1])
            if xq is None:
                err(name, "x عددی باشد")
            if canon == "Multinomial":
                dens = mn_pdf(fields, xq)
            else:
                dens = pe_pdf(*pearson_of(fields), xq, bounds)
            with np.errstate(divide="ignore"):
                return np.array([[float(-np.sum(np.log(dens)))]])
        if name == "truncate":
            if len(args) != 3:
                err(name, "truncate(pd,lo,hi) سه آرگومان می‌گیرد")
            lo, hi = scalar(args[1]), scalar(args[2])
            if lo is None or hi is None or not lo < hi:
                err(name, "در truncate باید lo<hi باشد")
            if bounds is not None:
                lo, hi = max(lo, bounds[0]), min(hi, bounds[1])
                if not lo < hi:
                    err(name, "برش تازه با برش قبلی اشتراک ندارد")
            new = dict(fields)
            new["Truncation"] = np.array([[lo, hi]], dtype=float)
            new["IsTruncated"] = np.array([[1.0]])
            if canon == "Multinomial":
                labels, p = mn_effective(new)  # جرم صفر خطا می‌دهد
                mean = float(np.sum(labels * p))
                var = float(np.sum(labels ** 2 * p) - mean ** 2)
            else:
                params = pearson_of(fields)
                mass = float((pe_cdf(*params, np.array([[hi]]))
                              - pe_cdf(*params,
                                       np.array([[lo]]))).ravel()[0])
                if mass <= 0:
                    err(name, "برش با تکیه‌گاه توزیع جرم مشترک "
                        "ندارد")
                mean, var = pe_moments(*params, (lo, hi))
            new["Mean"] = np.array([[mean]])
            new["Variance"] = np.array([[max(var, 0.0)]])
            order = [f for f in fields if f != "Truncation"] \
                + (["IsTruncated"] if "IsTruncated" not in fields
                   else []) + ["Truncation"]
            return StructArray(order, [[new]])
        if name in ("paramci", "proflik"):
            err(name, f"برای {canon} {name} تعریف نشده است؛ "
                "این توزیع با makedist ساخته می‌شود نه fitdist")
        return None

    # -------------------------------------------------- pearspdf kin
    def pearson_specific(it, name, args, requested):
        if len(args) < 5:
            err(name, f"{name}(x,mu,sigma,skew,kurt) پنج آرگومان "
                "می‌گیرد")
        # [] هم مجاز است (مستند: pearspdf([],...) برای تایپ)
        xq = numeric(args[0])
        if xq is None:
            err(name, "x عددی باشد")
        mu_a, sigma_a = numeric(args[1]), numeric(args[2])
        if mu_a is None or sigma_a is None:
            err(name, "mu و sigma عددی باشند")
        gamma, kurt = scalar(args[3]), scalar(args[4])
        if gamma is None or kurt is None:
            err(name, "skew و kurt اسکالر باشند")
        rest = list(args[5:])
        upper = False
        if rest:
            if name == "pearscdf" and len(rest) == 1 and (
                    text(rest[0]) or "").lower() == "upper":
                upper = True
            else:
                err(name, f"آرگومان اضافه برای {name} نیست")
        # پخش mu/sigma روی x (مستند: آرایه‌های هم‌اندازه با x)
        try:
            shape = np.broadcast_shapes(xq.shape, mu_a.shape,
                                        sigma_a.shape)
        except ValueError:
            err(name, "اندازهٔ x و mu و sigma سازگار نیست")
        mu_b = np.broadcast_to(mu_a, shape)
        sigma_b = np.broadcast_to(sigma_a, shape)
        x_b = np.broadcast_to(xq, shape)
        out = np.full(shape, np.nan)
        valid = np.array([
            pearson_params_valid(float(m), float(s), gamma, kurt)
            for m, s in zip(mu_b.ravel(), sigma_b.ravel())])
        if np.any(valid):
            kern = pearson_kernel(gamma, kurt)
            z = (x_b.ravel()[valid] - mu_b.ravel()[valid]) \
                / sigma_b.ravel()[valid]
            if name == "pearspdf":
                vals = kern["pdf"](z) / sigma_b.ravel()[valid]
            elif name == "pearscdf":
                vals = kern["cdf"](z)
                if upper:
                    vals = 1.0 - vals
            else:  # pearsinv: x ورودی احتمال است
                pv = x_b.ravel()[valid]
                vals = np.where(
                    (pv >= 0) & (pv <= 1),
                    mu_b.ravel()[valid]
                    + sigma_b.ravel()[valid]
                    * kern["icdf"](np.clip(pv, 0, 1)),
                    np.nan)
            out.ravel()[valid] = vals
        if requested <= 1:
            return out
        if pearson_params_valid(0.0, 1.0, gamma, kurt):
            typ = float(pearson_type(gamma, kurt))
        else:
            typ = math.nan
        if requested == 2:
            return multi_out(it, [out, np.array([[typ]])])
        if mu_a.size != 1 or sigma_a.size != 1:
            err(name, "coefs فقط با mu و sigma اسکالر داده می‌شود")
        if math.isnan(typ):
            coefs = np.full((1, 3), np.nan)
        else:
            coefs = pearson_coefs(float(mu_a.ravel()[0]),
                                  float(sigma_a.ravel()[0]),
                                  gamma, kurt)
        return multi_out(it, [out, np.array([[typ]]), coefs])

    def pearsrnd(it, args, requested):
        if len(args) < 4:
            err("pearsrnd", "pearsrnd(mu,sigma,skew,kurt[,sz...])")
        mu_a, sigma_a = numeric(args[0]), numeric(args[1])
        if mu_a is None or sigma_a is None:
            err("pearsrnd", "mu و sigma عددی باشند")
        gamma, kurt = scalar(args[2]), scalar(args[3])
        if gamma is None or kurt is None:
            err("pearsrnd", "skew و kurt اسکالر باشند")
        rest = list(args[4:])
        if rest:
            shape = shape_args(rest, "pearsrnd")
            if shape == (0, 0):
                shape = (0, 0)
        else:
            try:
                shape = np.broadcast_shapes(mu_a.shape,
                                            sigma_a.shape)
            except ValueError:
                err("pearsrnd", "اندازهٔ mu و sigma سازگار نیست")
        if not pearson_params_valid(0.0, 1.0, gamma, kurt) \
                or np.any(sigma_a <= 0) \
                or not np.all(np.isfinite(mu_a)):
            err("pearsrnd", "پارامترهای Pearson نامعتبرند: "
                "sigma>0 و kurt>skew^2+1")
        if 0 in shape:
            out = np.empty(shape)
        else:
            kern = pearson_kernel(gamma, kurt)
            u = it._rng.random(shape)
            if "quantile_grid" in kern:
                cum, z_grid = kern["quantile_grid"]
                z = np.interp(u, cum, z_grid)
            else:
                z = kern["icdf"](u)
            mu_b = np.broadcast_to(mu_a, shape) \
                if mu_a.size > 1 else float(mu_a.ravel()[0])
            sigma_b = np.broadcast_to(sigma_a, shape) \
                if sigma_a.size > 1 else float(sigma_a.ravel()[0])
            out = mu_b + sigma_b * z
        if requested <= 1:
            return out
        typ = float(pearson_type(gamma, kurt))
        if requested == 2:
            return multi_out(it, [out, np.array([[typ]])])
        if mu_a.size != 1 or sigma_a.size != 1:
            err("pearsrnd", "coefs فقط با mu و sigma اسکالر داده "
                "می‌شود")
        coefs = pearson_coefs(float(mu_a.ravel()[0]),
                              float(sigma_a.ravel()[0]),
                              gamma, kurt)
        return multi_out(it, [out, np.array([[typ]]), coefs])

    METHODS = ("pdf", "cdf", "icdf", "random", "mean", "var",
               "std", "median", "iqr", "negloglik", "truncate",
               "paramci", "proflik")
    SPECIFIC = ("pearspdf", "pearscdf", "pearsinv", "pearsrnd")

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1471_installed", False):
        _mr._statistics1471_installed = True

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
                elif name in SPECIFIC:
                    if name == "pearsrnd":
                        return pearsrnd(self, list(args), requested)
                    return pearson_specific(self, name,
                                            list(args), requested)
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
            elif name in SPECIFIC:
                if name == "pearsrnd":
                    return pearsrnd(it, list(a), 1)
                return pearson_specific(it, name, list(a), 1)
            else:
                out = h_method(it, name, list(a), 1)
            if out is not None:
                return out
            return ORIG[name](it, list(a))
        return fn

    out = {}
    notes = {
        "fitdist": "Multinomial و Pearson با fitdist برازش "
                   "نمی‌شوند؛ فقط makedist.",
        "makedist": "makedist('Multinomial','Probabilities',"
                    "[0.2 0.3 0.5]) و makedist('Pearson','mu',0,"
                    "'sigma',1,'gamma',0,'kurt',3) هم ساخته "
                    "می‌شوند.",
        "pdf": "روی شیء Multinomial و Pearson و صورت عمومی "
               "pdf('Pearson',x,mu,sigma,gamma,kurt) هم کار "
               "می‌کند.",
        "cdf": "روی شیء Multinomial و Pearson هم کار می‌کند.",
        "icdf": "روی شیء Multinomial و Pearson هم کار می‌کند.",
        "random": "روی شیء Multinomial (برچسب نتیجه) و Pearson "
                  "هم کار می‌کند: random(pd,10,1)",
        "paramci": "برای Multinomial و Pearson تعریف نشده است؛ "
                   "makedist-only‌اند.",
        "proflik": "برای Multinomial و Pearson تعریف نشده است؛ "
                   "makedist-only‌اند.",
    }
    for name in ("fitdist", "makedist") + METHODS:
        if name in ORIG:
            out[name] = entry(name, reg(name), notes.get(name))
    # Gholam: مثال‌های help برای چهار تابع Pearson (گام ۱۴۷۱ مثال نداشت و تست هسته قرمز شد)
    specific_help = {
        "pearspdf": "pearspdf(x,mu,sigma,skew,kurt): چگالی "
                    "خانوادهٔ Pearson؛ [f,type,coefs] هم می‌دهد."
                    "\nمثال: f = pearspdf(0,0,1,0,3);",
        "pearscdf": "pearscdf(x,mu,sigma,skew,kurt[,'upper']): "
                    "سی‌دی‌اف خانوادهٔ Pearson؛ [f,type,coefs] "
                    "هم می‌دهد."
                    "\nمثال: f = pearscdf(0,0,1,0,3);",
        "pearsinv": "pearsinv(p,mu,sigma,skew,kurt): وارون "
                    "سی‌دی‌اف خانوادهٔ Pearson؛ [x,type,coefs] "
                    "هم می‌دهد."
                    "\nمثال: x = pearsinv(0.5,0,1,0,3);",
        "pearsrnd": "pearsrnd(mu,sigma,skew,kurt[,sz...]): "
                    "نمونهٔ خانوادهٔ Pearson؛ [r,type,coefs] هم "
                    "می‌دهد."
                    "\nمثال: r = pearsrnd(0,1,0,3);",
    }
    for name in SPECIFIC:
        arity = (4, 3) if name == "pearsrnd" else (5, 3)
        out[name] = entry(name, reg(name), specific_help[name],
                          arity=arity)
    return out
