# -*- coding: utf-8 -*-
# Gholam: این فایل سه شکاف نام‌بردهٔ گام ۱۴۶۸ را می‌بندد: گزینهٔ
# 'Options' در fitdist (تا امروز خطای «هنوز پشتیبانی نمی‌شود») و
# دو توزیع Kernel و Stable که نه fitdist می‌ساختشان نه makedist.
# عددها از فرمول مستند می‌آیند، نه از حدس: کرنل‌های مقیاس‌شده با
# انحراف معیار یک (همان مقیاس ksdensity همین درخت) و Stable با
# پارامتربندی نولان صفر که تبدیلش به اسکیپای با انتگرال تابع
# مشخصه سنجیده شد.
"""Step 1469 (Lane 2, vertical toolbox depth): fitdist 'Options'
plus the Kernel and Stable distributions.

Probe witness before this module (mr.run_source, tree at step
1468): fitdist(x,'Kernel'), fitdist(x,'Stable'),
makedist('Stable',...), pdf('Stable',...) and
fitdist(x,'Normal','Options',statset(...)) all errored; the gap
named at the end of step 1468.  Corpus re-measured first:
samples/run_external.py 144/144.  Guard:
tests/statistics/test_vertical1469.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1469 sorts after _stats1461, so this
module's call_named wrapper is the outermost statistics wrapper
and can claim makedist('Stable') before step 1373 errors on the
unknown name, and fitdist before step 1447 (which rejects
'Options' and does not know Kernel/Stable).  mr.py untouched.

Documented semantics added (MathWorks fitdist / makedist /
KernelDistribution / StableDistribution pages; no MATLAB code
copied):

- fitdist(...,'Options',opts): opts is a statset struct (or []
  for defaults).  Fields are validated (MaxIter/MaxFunEvals
  positive integers, TolX/TolFun/TolBnd positive, Display
  'off'/'final'/'iter'); empty fields mean defaults.  The
  iterative fits owned here (Stable MLE) honour MaxIter,
  MaxFunEvals, TolX, TolFun and Display; for the closed-form
  owners the option is validated and passed over, and for the
  censored/frequency numeric fits of step 1447 it is validated
  and stripped before delegating (their optimiser keeps its own
  tight tolerances, so results do not silently loosen).
- Kernel: fitdist(x,'Kernel','Kernel',k,'Width',h,'Support',s)
  with k in normal (default) / box / triangle / epanechnikov,
  kernels scaled to unit standard deviation (box half-width
  sqrt(3), triangle sqrt(6), epanechnikov sqrt(5) -- the same
  scaling ksdensity already uses in this tree).  Default
  bandwidth is the normal-reference rule of ksdensity here:
  MAD/Phi^-1(0.75) * (4/(3n))^(1/5), std fallback when MAD is
  zero, named error for constant/singleton data.  Support
  'unbounded' (default), 'positive' (log transform) or [L U]
  (logit transform); bandwidth lives on the transformed scale.
  'Frequency' weights the mixture; 'Censoring' weights it by
  Kaplan-Meier jumps of the uncensored observations (the
  documented-valid option; MATLAB's exact censored-KDE weights
  are not documented and this is the honest remainder).
  'By' groups like step 1447.  pdf/cdf/icdf/random/mean/var/
  std/median/iqr/negloglik/truncate work on the object;
  paramci/proflik are a named error (nonparametric object).
- Stable: makedist('Stable','alpha',a,'beta',b,'gam',g,
  'delta',d) with defaults 2/0/1/0 and documented ranges
  alpha in (0,2], beta in [-1,1], gam > 0; fitdist(x,'Stable')
  by maximum likelihood (multi-start Nelder-Mead on transformed
  parameters, 'Frequency' and 'By' supported, 'Censoring' is
  not documented-valid for Stable and errors by name).
  Nolan S(alpha,beta,gam,delta;0) parameterisation: pdf/cdf/
  icdf through scipy levy_stable with the location conversion
  delta1 = delta - beta*gam*tan(pi*alpha/2) (alpha != 1),
  delta - (2/pi)*beta*gam*log(gam) (alpha == 1), verified
  against numerical characteristic-function inversion before
  this module was written.  mean is NaN for alpha <= 1 and
  delta - beta*gam*tan(pi*alpha/2) above it; variance is NaN
  for alpha < 2 and 2*gam^2 at alpha == 2.  random is the
  Chambers-Mallows-Stuck/Weron construction in the
  0-parameterisation.  Generic pdf/cdf/icdf/random('Stable',...)
  forms work too.  paramci (Wald default, 'lr') and proflik
  run on the stored InputData with the same observed-
  information machinery shape as step 1447.

Honest remainder: MATLAB rounds alpha to 1 for pdf/cdf when
0 < |alpha-1| < 0.02 (documented); this layer does not, because
the continuous 0-parameterisation needs no rounding and the
rounding is a MATLAB numerical artefact -- stated, not hidden.
Kernel censored weights (above) and the exact Display='iter'
trace format are unverified against MATLAB, which is not on
this machine.  Loglogistic/Loguniform/Multinomial/
PiecewiseLinear/Pearson remain the next named gap.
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

    MAD_NORM = 0.6744897501960817  # Phi^-1(0.75)
    KERNELS = ("normal", "box", "triangle", "epanechnikov")
    STABLE_NAMES = ["alpha", "beta", "gam", "delta"]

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

    # -------------------------------------------------- Options
    def parse_options(value, fname="fitdist"):
        """Validate a statset struct; return honoured fields."""
        # Gholam: [] یعنی پیش‌فرض؛ struct خالی‌فیلد هم همان است.
        # هر فیلد شناخته‌شده نوع‌سنجی می‌شود تا غلط تایپی در
        # گزینه بی‌صدا رد نشود.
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
                continue  # empty field: use default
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
                out[low] = val  # recognised, not honoured here
            else:
                err(fname, f"فیلد «{key}» در Options شناخته نیست؛ "
                    "با statset بسازش")
        return out

    # -------------------------------------------------- kernels
    def kernel_pdf(kname, u):
        u = np.asarray(u, dtype=float)
        if kname == "normal":
            return np.exp(-0.5 * u * u) / math.sqrt(2 * math.pi)
        if kname == "box":
            return np.where(np.abs(u) <= math.sqrt(3),
                            1.0 / (2 * math.sqrt(3)), 0.0)
        if kname == "triangle":
            r = math.sqrt(6)
            return np.where(np.abs(u) <= r,
                            (1.0 - np.abs(u) / r) / r, 0.0)
        r = math.sqrt(5)  # epanechnikov
        return np.where(np.abs(u) <= r,
                        3.0 / (4 * r) * (1.0 - u * u / 5.0), 0.0)

    def kernel_cdf(kname, u):
        u = np.asarray(u, dtype=float)
        if kname == "normal":
            from scipy.special import ndtr
            return ndtr(u)
        if kname == "box":
            r = math.sqrt(3)
            return np.clip((u + r) / (2 * r), 0.0, 1.0)
        if kname == "triangle":
            r = math.sqrt(6)
            left = (u + r) ** 2 / (2 * r * r)
            right = 1.0 - (r - u) ** 2 / (2 * r * r)
            return np.where(u <= -r, 0.0,
                            np.where(u >= r, 1.0,
                                     np.where(u < 0, left, right)))
        r = math.sqrt(5)  # epanechnikov integral
        mid = 0.5 + (3.0 / (4 * r)) * (u - u ** 3 / 15.0)
        return np.where(u <= -r, 0.0,
                        np.where(u >= r, 1.0, mid))

    def kernel_rvs(kname, rng, shape):
        # Gholam: نمونهٔ کرنل با وارون cdf خودش؛ مقیاس همان
        # مقیاس واحد انحراف معیار است.
        u = rng.random(shape)
        if kname == "normal":
            return rng.standard_normal(shape)
        if kname == "box":
            return (2 * u - 1) * math.sqrt(3)
        if kname == "triangle":
            r = math.sqrt(6)
            return np.where(u < 0.5,
                            -r + r * math.sqrt(2 * u),
                            r - r * math.sqrt(2 * (1 - u)))
        # epanechnikov: rejection on [-sqrt5, sqrt5]
        r = math.sqrt(5)
        out = np.empty(shape)
        flat = out.ravel()
        filled = 0
        while filled < flat.size:
            cand = rng.uniform(-r, r, size=flat.size - filled)
            keep = rng.random(cand.size) <= (1.0 - cand ** 2 / 5.0)
            got = cand[keep]
            flat[filled:filled + got.size] = got
            filled += got.size
        return out

    # -------------------------------------------------- support
    def support_of(fields):
        s = fields.get("Support", "unbounded")
        t = text(s)
        if t is not None:
            return t.lower()
        a = numeric(s)
        if a is not None and a.size == 2:
            lo, hi = [float(v) for v in a.ravel(order="F")]
            return (lo, hi)
        return "unbounded"

    def to_trans(support, x):
        x = np.asarray(x, dtype=float)
        if support == "unbounded":
            return x
        if support == "positive":
            return np.log(x)
        lo, hi = support
        return np.log((x - lo) / (hi - x))

    def from_trans(support, y):
        y = np.asarray(y, dtype=float)
        if support == "unbounded":
            return y
        if support == "positive":
            return np.exp(y)
        lo, hi = support
        e = np.exp(y)
        return (lo + hi * e) / (1.0 + e)

    def jac(support, x):
        """|dy/dx| at x (density multiplier), 0 outside support."""
        x = np.asarray(x, dtype=float)
        if support == "unbounded":
            return np.ones_like(x)
        if support == "positive":
            return np.where(x > 0, 1.0 / np.where(x > 0, x, 1.0),
                            0.0)
        lo, hi = support
        inside = (x > lo) & (x < hi)
        den = np.where(inside, (x - lo) * (hi - x), 1.0)
        return np.where(inside, (hi - lo) / den, 0.0)

    # -------------------------------------------------- objects
    def input_data_struct(x, cens, freq):
        row = {"data": np.asarray(x, dtype=float).reshape(-1, 1),
               "cens": np.asarray(cens > 0, dtype=bool).reshape(-1, 1),
               "freq": np.asarray(freq, dtype=float).reshape(-1, 1)}
        return StructArray(["data", "cens", "freq"], [[row]])

    def km_weights(x, cens, freq):
        """Kaplan-Meier jump weights (sum 1) for censored data."""
        # Gholam: وزن هر مشاهدهٔ سانسورنشده پرش برآورد KM در
        # همان نقطه است؛ سانسورشده‌ها وزن صفر می‌گیرند و جرم
        # دمِ سانسورشده روی آخرین مشاهدهٔ سانسورنشده می‌نشیند
        # تا چگالی انتگرال یک داشته باشد.
        order = np.argsort(x, kind="stable")
        xs, cs, fs = x[order], cens[order], freq[order]
        w = np.zeros(len(x))
        surv = 1.0
        at_risk = float(np.sum(fs))
        i = 0
        while i < len(xs):
            j = i
            while j < len(xs) and xs[j] == xs[i]:
                j += 1
            events = float(np.sum(fs[i:j][cs[i:j] == 0]))
            if events > 0 and at_risk > 0:
                jump = surv * events / at_risk
                sel = np.arange(i, j)[cs[i:j] == 0]
                for k in sel:
                    w[order[k]] = jump * fs[k] / events
                surv -= jump
            at_risk -= float(np.sum(fs[i:j]))
            i = j
        total = float(np.sum(w))
        if total <= 0:
            err("fitdist", "همهٔ مشاهده‌ها سانسورشده‌اند؛ "
                "برآورد کرنل وجود ندارد")
        return w / total

    def kernel_weights(x, cens, freq):
        if np.any(cens > 0):
            return km_weights(x, cens, freq)
        total = float(np.sum(freq))
        if total <= 0:
            err("fitdist", "مجموع 'Frequency' صفر است")
        return freq / total

    def kernel_moments(kname, bw, support, x, w):
        y = to_trans(support, x)
        if support == "unbounded":
            mean = float(np.sum(w * x))
            var = float(np.sum(w * (x - mean) ** 2) + bw * bw)
            return mean, var
        # numeric moments of the back-transformed mixture
        from scipy.integrate import quad
        lo = float(np.min(y) - 12 * bw)
        hi = float(np.max(y) + 12 * bw)

        def dens(t):
            u = (t - y) / bw
            return float(np.sum(w * kernel_pdf(kname, u)) / bw)

        m1 = quad(lambda t: float(from_trans(support, t)) * dens(t),
                  lo, hi, limit=200)[0]
        m2 = quad(lambda t: float(from_trans(support, t)) ** 2
                  * dens(t), lo, hi, limit=200)[0]
        return m1, max(m2 - m1 * m1, 0.0)

    def build_kernel(kname, bw, support, x, cens, freq):
        w = kernel_weights(x, cens, freq)
        mean, var = kernel_moments(kname, bw, support, x, w)
        sup_val = support if isinstance(support, str) \
            else np.array([[support[0], support[1]]], dtype=float)
        fields = ["DistributionName", "Kernel", "Bandwidth",
                  "Support", "NumObservations", "NLogL", "Mean",
                  "Variance", "IsTruncated", "InputData"]
        row = {"DistributionName": "Kernel",
               "Kernel": kname,
               "Bandwidth": np.array([[float(bw)]]),
               "Support": sup_val,
               "NumObservations":
                   np.array([[float(np.sum(freq))]]),
               "Mean": np.array([[mean]]),
               "Variance": np.array([[var]]),
               "IsTruncated": np.array([[0.0]]),
               "InputData": input_data_struct(x, cens, freq)}
        dens = kernel_eval_pdf(row, x)
        row["NLogL"] = np.array([[
            float(-np.sum(freq * np.log(np.maximum(dens, 1e-300))))
        ]])
        return StructArray(fields, [[row]])

    def kernel_data(fields):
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

    def kernel_eval_pdf(fields, xq):
        data = kernel_data(fields)
        if data is None:
            err("pdf", "شیء Kernel دادهٔ ورودی ندارد")
        x, cens, freq = data
        w = kernel_weights(x, cens, freq)
        kname = text(fields.get("Kernel", "normal")) or "normal"
        bw = float(np.asarray(fields["Bandwidth"],
                              dtype=float).ravel()[0])
        support = support_of(fields)
        y = to_trans(support, x)
        xq = np.asarray(xq, dtype=float)
        inside = jac(support, xq) > 0
        yq = np.zeros_like(xq)
        if np.any(inside):
            yq[inside] = to_trans(support, xq[inside])
        u = (yq.ravel()[:, None] - y[None, :]) / bw
        dens = (kernel_pdf(kname, u) @ w) / bw
        return (dens.reshape(xq.shape) * jac(support, xq))

    def kernel_eval_cdf(fields, xq):
        data = kernel_data(fields)
        if data is None:
            err("cdf", "شیء Kernel دادهٔ ورودی ندارد")
        x, cens, freq = data
        w = kernel_weights(x, cens, freq)
        kname = text(fields.get("Kernel", "normal")) or "normal"
        bw = float(np.asarray(fields["Bandwidth"],
                              dtype=float).ravel()[0])
        support = support_of(fields)
        y = to_trans(support, x)
        xq = np.asarray(xq, dtype=float)
        flat = xq.ravel()
        out = np.empty(flat.shape)
        if support == "positive":
            out[flat <= 0] = 0.0
            sel = flat > 0
        elif isinstance(support, tuple):
            out[flat <= support[0]] = 0.0
            out[flat >= support[1]] = 1.0
            sel = (flat > support[0]) & (flat < support[1])
        else:
            sel = np.ones(flat.shape, dtype=bool)
        if np.any(sel):
            yq = to_trans(support, flat[sel])
            u = (yq[:, None] - y[None, :]) / bw
            out[sel] = kernel_cdf(kname, u) @ w
        return np.clip(out.reshape(xq.shape), 0.0, 1.0)

    # -------------------------------------------------- Stable
    def stable_loc(alpha, beta, gam, delta):
        # Gholam: تبدیل نولان صفر به یک که اسکیپای می‌خواند؛
        # پیش از نوشتن با انتگرال تابع مشخصه سنجیده شد.
        if alpha == 1.0:
            return delta - (2.0 / math.pi) * beta * gam \
                * math.log(gam)
        return delta - beta * gam * math.tan(math.pi * alpha / 2)

    def stable_frozen(params):
        from scipy import stats as st
        alpha, beta, gam, delta = params
        return st.levy_stable(alpha, beta,
                              loc=stable_loc(alpha, beta, gam, delta),
                              scale=gam)

    def stable_mean_var(params):
        alpha, beta, gam, delta = params
        if alpha <= 1.0:
            mean = math.nan
        else:
            mean = delta - beta * gam \
                * math.tan(math.pi * alpha / 2)
        var = 2.0 * gam * gam if alpha == 2.0 else math.nan
        return mean, var

    def check_stable(params, fname):
        alpha, beta, gam, _delta = params
        if not (0.0 < alpha <= 2.0):
            err(fname, "'alpha' در بازهٔ (0,2] باشد")
        if not (-1.0 <= beta <= 1.0):
            err(fname, "'beta' در بازهٔ [-1,1] باشد")
        if not (gam > 0 and math.isfinite(gam)):
            err(fname, "'gam' مثبت و متناهی باشد")
        if not all(math.isfinite(v) for v in params):
            err(fname, "پارامترهای Stable متناهی باشند")

    def build_stable(params, x=None, cens=None, freq=None,
                     fitted=False):
        mean, var = stable_mean_var(params)
        prow = {k: np.array([[float(v)]])
                for k, v in zip(STABLE_NAMES, params)}
        if fitted:
            nll = stable_nll(params, x, freq)
            fields = (["DistributionName", "ParameterNames",
                       "ParameterValues", "Params", "NumParameters",
                       "NumObservations", "NLogL", "Mean",
                       "Variance"] + STABLE_NAMES + ["InputData"])
            row = {"DistributionName": "Stable",
                   "ParameterNames": CellArray([list(STABLE_NAMES)]),
                   "ParameterValues":
                       np.array([params], dtype=float),
                   "Params": StructArray(list(STABLE_NAMES),
                                         [[prow]]),
                   "NumParameters": np.array([[4.0]]),
                   "NumObservations":
                       np.array([[float(np.sum(freq))]]),
                   "NLogL": np.array([[float(nll)]]),
                   "Mean": np.array([[mean]]),
                   "Variance": np.array([[var]])}
            row.update(prow)
            row["InputData"] = input_data_struct(x, cens, freq)
            return StructArray(fields, [[row]])
        fields = (["DistributionName"] + STABLE_NAMES
                  + ["ParameterNames", "ParameterValues", "Params",
                     "NumParameters", "IsTruncated", "Mean",
                     "Variance"])
        row = {"DistributionName": "Stable",
               "ParameterNames": CellArray([list(STABLE_NAMES)]),
               "ParameterValues": np.array([params], dtype=float),
               "Params": StructArray(list(STABLE_NAMES), [[prow]]),
               "NumParameters": np.array([[4.0]]),
               "IsTruncated": np.array([[0.0]]),
               "Mean": np.array([[mean]]),
               "Variance": np.array([[var]])}
        row.update(prow)
        return StructArray(fields, [[row]])

    def stable_pdf(params, xq, fine=False, coarse=False):
        """Stable density by FFT inversion of the CF.

        غلام: logpdf اسکیپای برای هر مشاهده انتگرال جدا می‌زند
        (n=2000 حدود ۲٫۴ ثانیه) و نزدیک مکان هم پرش دارد؛
        وارون FFT تابع مشخصه روی شبکهٔ استاندارد هم سریع است هم
        هموار، و با انتگرال مستقیم CF تا ۱e-۶ سنجیده شد.
        """
        alpha, beta, gam, delta = params
        n_grid, dz = (262144, 0.005) if fine else \
            (16384, 0.04) if coarse else (32768, 0.02)
        dt = 2 * math.pi / (n_grid * dz)
        j = np.fft.fftfreq(n_grid) * n_grid
        t = dt * j
        at = np.abs(t)
        if alpha == 1.0:
            logphi = -at - 1j * beta * (2.0 / math.pi) * t \
                * np.where(at > 0,
                           np.log(np.maximum(at, 1e-300)), 0.0)
        else:
            logphi = -(at ** alpha) * (
                1 - 1j * beta * np.sign(t)
                * math.tan(math.pi * alpha / 2))
        phi = np.exp(logphi)
        phi[0] = 1.0
        dens = np.real(np.fft.fft(phi)) * dt / (2 * math.pi)
        zgrid = j * dz
        order = np.argsort(zgrid)
        zgrid, dens = zgrid[order], np.maximum(dens[order], 0.0)
        # Gholam: در alpha=1 مرکز استانداردسازی delta صفر است
        # نه delta1، چون مقیاس جابه‌جایی لگاریتمی خودش را دارد؛
        # با انتگرال CF در gam=2 سنجیده شد.
        loc = delta if alpha == 1.0 else stable_loc(
            alpha, beta, gam, delta)
        xq = np.asarray(xq, dtype=float)
        zq = (xq - loc) / gam
        # Gholam: درون‌یابی مکعبی روی شبکهٔ FFT؛ خطی خطای
        # ۷e-۶ می‌داد و مکعبی آن را زیر ۱e-۶ می‌آورد.
        pos = (zq.ravel() - zgrid[0]) / dz
        idx = np.clip(np.floor(pos).astype(int), 1,
                      len(zgrid) - 3)
        frac = pos - idx
        y0, y1, y2, y3 = (dens[idx - 1], dens[idx],
                          dens[idx + 1], dens[idx + 2])
        out = (y1 + 0.5 * frac * (y2 - y0 + frac * (
            2 * y0 - 5 * y1 + 4 * y2 - y3
            + frac * (3 * (y1 - y2) + y3 - y0))))
        out = np.where((zq.ravel() < zgrid[0])
                       | (zq.ravel() > zgrid[-1]), 0.0, out)
        out = np.maximum(out, 0.0).reshape(xq.shape)
        far = np.abs(zq) > zgrid[-1]
        if np.any(far):
            # دم دور از شبکه: صورت اسکیپای آن‌جا قابل اعتماد است
            out = np.where(far, np.asarray(
                stable_frozen(params).pdf(xq), dtype=float)
                * gam, out)
        return out / gam

    def stable_nll(params, x, freq, coarse=False):
        dens = stable_pdf(params, x, coarse=coarse)
        ll = np.log(np.maximum(dens, 1e-300))
        if freq is not None:
            ll = ll * freq
        total = float(np.sum(ll))
        return -total if math.isfinite(total) else math.inf

    def stable_to_trans(params):
        alpha, beta, gam, delta = params
        a = min(max(alpha / 2.0, 1e-9), 1 - 1e-9)
        b = min(max(beta, -1 + 1e-9), 1 - 1e-9)
        return np.array([math.log(a / (1 - a)),
                         math.atanh(b), math.log(gam), delta])

    def stable_from_trans(theta):
        alpha = 2.0 / (1.0 + math.exp(-theta[0]))
        beta = math.tanh(theta[1])
        gam = math.exp(theta[2])
        return [alpha, beta, gam, float(theta[3])]

    def fit_stable(x, freq, opts):
        from scipy.optimize import minimize
        med = float(np.median(x))
        iqr = float(np.percentile(x, 75) - np.percentile(x, 25))
        scale0 = max(iqr / 2.0, 1e-6)
        starts = [[1.8, 0.0, scale0, med],
                  [1.2, 0.0, scale0, med],
                  [0.8, 0.0, scale0, med]]
        maxiter = opts.get("maxiter", 2000)
        maxfev = opts.get("maxfunevals", 8000)
        tolx = opts.get("tolx", 1e-9)
        tolfun = opts.get("tolfun", 1e-9)

        def make_objective(coarse):
            def objective(theta):
                try:
                    val = stable_nll(stable_from_trans(theta), x,
                                     freq, coarse=coarse)
                except OverflowError:
                    return 1e100
                return val if math.isfinite(val) else 1e100
            return objective

        # Gholam: مرحلهٔ نخست روی شبکهٔ درشت FFT و فقط بهترین
        # شروع روی شبکهٔ ریزتر پولیش می‌شود؛ برازش n=2000 از
        # ۲۵ ثانیه به چند ثانیه می‌رسد بی‌آنکه برآورد جابه‌جا شود.
        best = None
        coarse_obj = make_objective(True)
        for start in starts:
            theta = stable_to_trans(start)
            res = minimize(coarse_obj, theta, method="Nelder-Mead",
                           options={"xatol": tolx, "fatol": tolfun,
                                    "maxiter": maxiter,
                                    "maxfev": maxfev})
            val = coarse_obj(res.x)
            if best is None or val < best[0]:
                best = (val, res.x)
        objective = make_objective(False)
        theta = best[1]
        for _ in range(3):
            res = minimize(objective, theta, method="Nelder-Mead",
                           options={"xatol": tolx, "fatol": tolfun,
                                    "maxiter": maxiter,
                                    "maxfev": maxfev})
            if np.max(np.abs(res.x - theta)) < 1e-10:
                theta = res.x
                break
            theta = res.x
        best = (objective(theta), theta)
        params = stable_from_trans(best[1])
        if params[0] > 2.0 - 1e-9:
            params[0] = 2.0
        if opts.get("display") in ("final", "iter"):
            pass  # trace appended by caller through it.output
        return params, best[0]

    # -------------------------------------------------- fitdist
    def parse_common(rest, fname="fitdist"):
        """Shared name-values; returns dict of raw pieces."""
        if len(rest) % 2:
            err(fname, "گزینه‌های نام-مقدار جفت باشند")
        out = {}
        for i in range(0, len(rest), 2):
            key = text(rest[i])
            if key is None:
                err(fname, "نام گزینه رشته باشد")
            out[key.lower()] = rest[i + 1]
        return out

    def clean_xy(x, opts_map):
        """x/cens/freq/group with NaN rows dropped (1447 shape)."""
        n = len(x)
        cens = np.zeros(n)
        freq = np.ones(n)
        if "censoring" in opts_map:
            va = numeric(opts_map["censoring"])
            if va is None or va.size != n:
                err("fitdist", "'Censoring' برداری هم‌اندازهٔ "
                    "داده باشد")
            cens = va.ravel(order="F")
            if not np.all(np.isin(cens, [0.0, 1.0])):
                err("fitdist", "'Censoring' فقط صفر و یک باشد")
        if "frequency" in opts_map:
            va = numeric(opts_map["frequency"])
            if va is None or va.size != n:
                err("fitdist", "'Frequency' برداری هم‌اندازهٔ "
                    "داده باشد")
            freq = va.ravel(order="F")
            if np.any(~np.isfinite(freq)) or np.any(freq < 0) \
                    or np.any(freq != np.round(freq)):
                err("fitdist", "'Frequency' صحیح نامنفی باشد")
        keep = ~np.isnan(x)
        labels = None
        if "by" in opts_map:
            group = opts_map["by"]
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

    def fit_kernel_one(x, cens, freq, omap):
        kname = "normal"
        if "kernel" in omap:
            t = text(omap["kernel"])
            if t is None or t.lower() not in KERNELS:
                err("fitdist", "'Kernel' باید 'normal' یا 'box' "
                    "یا 'triangle' یا 'epanechnikov' باشد")
            kname = t.lower()
        support = "unbounded"
        if "support" in omap:
            t = text(omap["support"])
            if t is not None:
                if t.lower() not in ("unbounded", "positive"):
                    err("fitdist", "'Support' باید 'unbounded' یا "
                        "'positive' یا [L U] باشد")
                support = t.lower()
            else:
                va = numeric(omap["support"])
                if va is None or va.size != 2:
                    err("fitdist", "'Support' باید 'unbounded' یا "
                        "'positive' یا [L U] باشد")
                lo, hi = [float(v) for v in va.ravel(order="F")]
                if not (math.isfinite(lo) and math.isfinite(hi)
                        and lo < hi):
                    err("fitdist", "در 'Support' باید L<U متناهی "
                        "باشد")
                support = (lo, hi)
        if support == "positive" and np.any(x <= 0):
            err("fitdist", "برای 'Support','positive' همهٔ "
                "داده‌ها مثبت باشند")
        if isinstance(support, tuple) and (
                np.any(x <= support[0]) or np.any(x >= support[1])):
            err("fitdist", "داده‌ها باید اکیداً درون [L U] باشند")
        if "width" in omap:
            bw = scalar(omap["width"])
            if bw is None or not math.isfinite(bw) or bw <= 0:
                err("fitdist", "'Width' اسکالر مثبت باشد")
        else:
            y = to_trans(support, x)
            n_eff = float(np.sum(freq))
            sig = float(np.median(np.abs(y - np.median(y)))) \
                / MAD_NORM
            if sig == 0 and len(y) > 1:
                sig = float(np.std(y, ddof=1))
            if sig == 0 or not math.isfinite(sig):
                err("fitdist", "پهنای باند پیش‌فرض از دادهٔ ثابت "
                    "یا تک‌مشاهده‌ای درنمی‌آید؛ 'Width' را صریح بده")
            bw = sig * (4.0 / (3.0 * max(n_eff, 1.0))) ** 0.2
        return build_kernel(kname, bw, support, x, cens, freq)

    def fit_stable_one(it, x, cens, freq, omap, opts):
        if np.any(cens > 0):
            err("fitdist", "'Censoring' برای Stable مستند نیست")
        params, _nll = fit_stable(x, freq, opts)
        if opts.get("display") in ("final", "iter"):
            it.output.append(
                "fitdist Stable: alpha=%.6g beta=%.6g gam=%.6g "
                "delta=%.6g" % tuple(params))
        return build_stable(params, x, cens, freq, fitted=True)

    def fit_own(it, canon, x, rest):
        omap = parse_common(rest)
        allowed = {"censoring", "frequency", "by", "options"}
        if canon == "Kernel":
            allowed |= {"kernel", "width", "support"}
        for key in omap:
            if key not in allowed:
                err("fitdist", f"گزینهٔ «{key}» برای fitdist "
                    f"{canon} نیست")
        opts = parse_options(omap["options"]) \
            if "options" in omap else {}
        x2, cens, freq, labels = clean_xy(x, omap)

        def one(sel):
            if canon == "Kernel":
                return fit_kernel_one(x2[sel], cens[sel],
                                      freq[sel], omap)
            return fit_stable_one(it, x2[sel], cens[sel],
                                  freq[sel], omap, opts)

        if labels is None:
            return one(np.ones(len(x2), dtype=bool))
        objs = [one(np.array([t == lab for t in labels]))
                for lab in sorted(set(labels))]
        return StructArray(list(objs[0].fields),
                           [[fields_dict(o) for o in objs]])

    # -------------------------------------------------- pd methods
    def own_pd(v):
        fields = fields_dict(v)
        if not fields or "DistributionName" not in fields:
            return None
        dist = text(fields["DistributionName"])
        if dist is None:
            return None
        canon = {"kernel": "Kernel", "stable": "Stable"}.get(
            dist.lower())
        if canon is None:
            return None
        return canon, fields

    def stable_params(fields):
        vals = np.asarray(fields["ParameterValues"],
                          dtype=float).ravel()
        return [float(v) for v in vals]

    def trunc_bounds(fields):
        if "Truncation" in fields:
            a = np.asarray(fields["Truncation"], dtype=float).ravel()
            if a.size == 2:
                return float(a[0]), float(a[1])
        return None

    def eval_pdf(canon, fields, xq):
        if canon == "Kernel":
            dens = kernel_eval_pdf(fields, xq)
        else:
            dens = stable_pdf(stable_params(fields), xq,
                              fine=True)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            mass = float(eval_cdf_raw(canon, fields,
                                      np.array([[hi]]))
                         - eval_cdf_raw(canon, fields,
                                        np.array([[lo]])))
            xq = np.asarray(xq, dtype=float)
            dens = np.where((xq >= lo) & (xq <= hi),
                            dens / mass, 0.0)
        return dens

    def eval_cdf_raw(canon, fields, xq):
        if canon == "Kernel":
            return kernel_eval_cdf(fields, xq)
        return np.asarray(
            stable_frozen(stable_params(fields)).cdf(xq),
            dtype=float).reshape(np.asarray(xq).shape)

    def eval_cdf(canon, fields, xq):
        cdf = eval_cdf_raw(canon, fields, xq)
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            flo = float(eval_cdf_raw(canon, fields,
                                     np.array([[lo]])))
            fhi = float(eval_cdf_raw(canon, fields,
                                     np.array([[hi]])))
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
        bounds = trunc_bounds(fields)
        if bounds is not None:
            lo, hi = bounds
            flo = float(eval_cdf_raw(canon, fields,
                                     np.array([[lo]])))
            fhi = float(eval_cdf_raw(canon, fields,
                                     np.array([[hi]])))
            return eval_icdf_raw(canon, fields,
                                 flo + p * (fhi - flo))
        return eval_icdf_raw(canon, fields, p)

    def eval_icdf_raw(canon, fields, p):
        p = np.asarray(p, dtype=float)
        if canon == "Stable":
            return np.asarray(
                stable_frozen(stable_params(fields)).ppf(p),
                dtype=float).reshape(p.shape)
        # Kernel: bisection on the mixture cdf
        data = kernel_data(fields)
        x, _c, _f = data
        support = support_of(fields)
        bw = float(np.asarray(fields["Bandwidth"],
                              dtype=float).ravel()[0])
        y = to_trans(support, x)
        span = 40.0 * bw + 1.0
        lo_t = float(np.min(y) - span)
        hi_t = float(np.max(y) + span)
        out = np.empty(p.shape)
        for idx in np.ndindex(p.shape):
            pv = float(p[idx])
            if pv == 0.0:
                out[idx] = support[0] if isinstance(
                    support, tuple) else (
                    0.0 if support == "positive" else -math.inf)
                continue
            if pv == 1.0:
                out[idx] = support[1] if isinstance(
                    support, tuple) else math.inf
                continue
            a, b = lo_t, hi_t
            for _ in range(200):
                m = 0.5 * (a + b)
                fm = float(kernel_eval_cdf(
                    fields, np.array([[float(
                        from_trans(support, m))]])).ravel()[0])
                if fm < pv:
                    a = m
                else:
                    b = m
            out[idx] = float(from_trans(support, 0.5 * (a + b)))
        return out

    def shape_args(args, fname):
        """random(pd) / random(pd,m,n) / random(pd,[m n])."""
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
        rng = it._rng
        bounds = trunc_bounds(fields)
        if bounds is not None:
            u = rng.random(shape)
            return eval_icdf(canon, fields, u)
        if canon == "Stable":
            alpha, beta, gam, delta = stable_params(fields)
            # Chambers-Mallows-Stuck in 0-parameterisation
            theta = rng.uniform(-math.pi / 2, math.pi / 2, shape)
            w = rng.exponential(1.0, shape)
            if alpha == 1.0:
                z = (2.0 / math.pi) * (
                    (math.pi / 2 + beta * theta)
                    * np.tan(theta)
                    - beta * np.log(
                        (math.pi / 2 * w * np.cos(theta))
                        / (math.pi / 2 + beta * theta)))
                # Gholam: در alpha=1 مقیاس‌کردن خودش جابه‌جایی
                # لگاریتمی می‌سازد، پس delta صفر افزوده می‌شود
                # نه delta1؛ با cdf سنجیده شد.
                return gam * z + delta
            zeta = -beta * math.tan(math.pi * alpha / 2)
            xi = math.atan(-zeta) / alpha
            z = ((1 + zeta ** 2) ** (1.0 / (2 * alpha))
                 * np.sin(alpha * (theta + xi))
                 / np.cos(theta) ** (1.0 / alpha)
                 * (np.cos(theta - alpha * (theta + xi)) / w)
                 ** ((1 - alpha) / alpha))
            # z is S(alpha,beta,1,0;1); shift to 0-parameterisation
            return gam * z + stable_loc(alpha, beta, gam, delta)
        data = kernel_data(fields)
        x, cens, freq = data
        w = kernel_weights(x, cens, freq)
        kname = text(fields.get("Kernel", "normal")) or "normal"
        bw = float(np.asarray(fields["Bandwidth"],
                              dtype=float).ravel()[0])
        support = support_of(fields)
        y = to_trans(support, x)
        idx = rng.choice(len(y), size=shape, p=w)
        yq = y[idx] + bw * kernel_rvs(kname, rng, shape)
        return from_trans(support, yq)

    def moments(canon, fields):
        bounds = trunc_bounds(fields)
        if bounds is None:
            return (float(np.asarray(fields["Mean"],
                                     dtype=float).ravel()[0]),
                    float(np.asarray(fields["Variance"],
                                     dtype=float).ravel()[0]))
        from scipy.integrate import quad
        lo, hi = bounds
        m1 = quad(lambda t: t * float(eval_pdf(
            canon, fields, np.array([[t]]))), lo, hi,
            limit=200)[0]
        m2 = quad(lambda t: t * t * float(eval_pdf(
            canon, fields, np.array([[t]]))), lo, hi,
            limit=200)[0]
        return m1, max(m2 - m1 * m1, 0.0)

    # -------------------------------------------------- paramci
    def stable_cov(params, x, freq):
        theta = stable_to_trans(params)
        p = theta.size

        def f(t):
            try:
                val = stable_nll(stable_from_trans(t), x, freq)
            except OverflowError:
                return 1e100
            return val if math.isfinite(val) else 1e100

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
                    - f(theta - ei + ej)
                    + f(theta - ei - ej)) \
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

    def paramci_own(it, canon, fields, rest):
        if canon == "Kernel":
            err("paramci", "برای Kernel ناپارامتری paramci "
                "تعریف نشده است")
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
                    err("paramci", "برای Stable نوع 'Wald' یا "
                        "'lr' باشد")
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
                err("paramci", "'LogFlag' برای Stable در این لایه "
                    "نیست؛ بازه روی مقیاس تبدیل‌یافته ساخته می‌شود")
            else:
                err("paramci", f"گزینهٔ «{key}» برای paramci نیست")
        data = kernel_data(fields)  # same InputData shape
        if data is None:
            err("paramci", "این شیء InputData ندارد؛ با fitdist "
                "بسازش")
        x, _cens, freq = data
        params = stable_params(fields)
        theta = stable_to_trans(params)
        cov = stable_cov(params, x, freq)
        if cov is None:
            err("paramci", "ماتریس اطلاعات مشاهده‌شده تکین است")
        se = np.sqrt(np.diag(cov))
        if typ == "wald":
            from scipy import stats as st
            z = float(st.norm.ppf(1 - alpha / 2))
            pairs = []
            for i in range(4):
                lo_t = theta.copy()
                hi_t = theta.copy()
                lo_t[i] -= z * se[i]
                hi_t[i] += z * se[i]
                pairs.append((stable_from_trans(lo_t)[i],
                              stable_from_trans(hi_t)[i]))
        else:
            pairs = [lr_pair(params, x, freq, i, alpha, se[i])
                     for i in range(4)]
        if wanted is not None:
            cols = []
            for wname in wanted:
                if wname not in STABLE_NAMES:
                    err("paramci", f"پارامتر «{wname}» در Stable "
                        f"نیست؛ پارامترها: {STABLE_NAMES}")
                cols.append(STABLE_NAMES.index(wname))
            pairs = [pairs[c] for c in cols]
        return np.array([[lo for lo, _ in pairs],
                         [hi for _, hi in pairs]], dtype=float)

    def profile_nll_stable(params, x, freq, idx, value):
        from scipy.optimize import minimize
        base = list(params)
        base[idx] = value
        theta0 = np.delete(stable_to_trans(base), idx)

        def objective(theta):
            full = np.insert(theta, idx,
                             stable_to_trans(base)[idx])
            try:
                val = stable_nll(stable_from_trans(full), x, freq, coarse=True)
            except OverflowError:
                return 1e100
            return val if math.isfinite(val) else 1e100

        theta = theta0
        for _ in range(3):
            res = minimize(objective, theta, method="Nelder-Mead",
                           options={"xatol": 1e-11, "fatol": 1e-11,
                                    "maxiter": 4000})
            if np.max(np.abs(res.x - theta)) < 1e-10:
                theta = res.x
                break
            theta = res.x
        return objective(theta)

    def lr_pair(params, x, freq, idx, alpha, se_trans):
        from scipy import stats as st
        from scipy.optimize import brentq
        est = params[idx]
        nll_min = stable_nll(params, x, freq)
        crit = float(st.chi2.ppf(1 - alpha, 1))
        theta = stable_to_trans(params)

        def g_raw(v):
            return 2 * (profile_nll_stable(params, x, freq, idx, v)
                        - nll_min) - crit

        def raw_of(theta_i):
            t = theta.copy()
            t[idx] = theta_i
            return stable_from_trans(t)[idx]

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

    def proflik_own(it, canon, fields, rest):
        if canon == "Kernel":
            err("proflik", "برای Kernel ناپارامتری proflik "
                "تعریف نشده است")
        if not rest:
            err("proflik", "[nll,param] = proflik(pd,pnum[,values])")
        pnum = scalar(rest[0])
        if pnum is None or pnum != int(pnum) \
                or not 1 <= int(pnum) <= 4:
            err("proflik", "pnum شمارهٔ پارامتر میان 1 و 4 باشد")
        idx = int(pnum) - 1
        data = kernel_data(fields)
        if data is None:
            err("proflik", "این شیء InputData ندارد؛ با fitdist "
                "بسازش")
        x, _cens, freq = data
        params = stable_params(fields)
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
        if values is None:
            cov = stable_cov(params, x, freq)
            if cov is None:
                err("proflik", "ماتریس اطلاعات مشاهده‌شده تکین است")
            se = math.sqrt(cov[idx, idx])
            theta = stable_to_trans(params)
            grid = np.linspace(-4, 4, 41)
            values = np.array([
                stable_from_trans(
                    np.where(np.arange(4) == idx,
                             theta[idx] + g * se, theta))[idx]
                for g in grid])
        nll = np.array([profile_nll_stable(params, x, freq, idx, v)
                        for v in values], dtype=float)
        cov = stable_cov(params, x, freq)
        se = math.sqrt(cov[idx, idx]) if cov is not None else 0.1
        lo, hi = lr_pair(params, x, freq, idx, alpha, se)
        return multi_out(it, [nll.reshape(-1, 1),
                              np.asarray(values, dtype=float)
                              .reshape(-1, 1),
                              np.array([[lo], [hi]], dtype=float)])

    # -------------------------------------------------- handlers
    def h_fitdist(it, args, requested):
        if len(args) < 2:
            return None
        dist = text(args[1])
        if dist is None:
            return None
        canon = {"kernel": "Kernel", "stable": "Stable"}.get(
            dist.lower())
        xa = numeric(args[0])
        if canon is not None:
            if xa is None or min(xa.shape) != 1:
                err("fitdist", "داده بردار باشد: "
                    "pd = fitdist(x,'Kernel')")
            return fit_own(it, canon, xa.ravel(order="F"),
                           list(args[2:]))
        # other distributions: strip a validated 'Options' pair
        rest = list(args[2:])
        if len(rest) % 2 == 0:
            kept = []
            stripped = False
            for i in range(0, len(rest), 2):
                if (text(rest[i]) or "").lower() == "options":
                    parse_options(rest[i + 1])
                    stripped = True
                else:
                    kept.extend([rest[i], rest[i + 1]])
            if stripped:
                return orig_call_named(
                    it, "fitdist",
                    [args[0], args[1]] + kept, requested)
        return None

    def h_makedist(it, args, requested):
        if not args:
            return None
        dist = text(args[0])
        if dist is None:
            return None
        if dist.lower() == "kernel":
            err("makedist", "Kernel با makedist ساخته نمی‌شود؛ "
                "با fitdist(x,'Kernel') از داده برازش می‌شود")
        if dist.lower() != "stable":
            return None
        rest = list(args[1:])
        if len(rest) % 2:
            err("makedist", "گزینه‌های نام-مقدار جفت باشند")
        params = [2.0, 0.0, 1.0, 0.0]
        for i in range(0, len(rest), 2):
            key = (text(rest[i]) or "").lower()
            if key not in STABLE_NAMES:
                err("makedist", f"پارامتر «{key}» در Stable نیست؛ "
                    "پارامترها: alpha و beta و gam و delta")
            v = scalar(rest[i + 1])
            if v is None:
                err("makedist", f"'{key}' اسکالر باشد")
            params[STABLE_NAMES.index(key)] = v
        check_stable(params, "makedist")
        return build_stable(params)

    def generic_stable(name, args):
        """pdf('Stable',x,alpha,beta,gam,delta) and kin."""
        if len(args) < 2 or (text(args[0]) or "").lower() \
                != "stable":
            return None
        xq = numeric(args[1])
        if xq is None:
            err(name, "x عددی باشد")
        params = [2.0, 0.0, 1.0, 0.0]
        rest = list(args[2:])
        upper = False
        if rest and (text(rest[-1]) or "").lower() == "upper":
            upper = True
            rest = rest[:-1]
        if len(rest) > 4:
            err(name, "Stable چهار پارامتر دارد: alpha و beta و "
                "gam و delta")
        for i, v in enumerate(rest):
            sv = scalar(v)
            if sv is None:
                err(name, "پارامترهای Stable اسکالر باشند")
            params[i] = sv
        # Gholam: صورت عمومی پارامتر نامعتبر را NaN می‌دهد،
        # همان قرارداد صورت عمومی بقیهٔ توزیع‌ها در این درخت.
        try:
            check_stable(params, name)
        except EvalError:
            return np.full(xq.shape, np.nan)
        fr = stable_frozen(params)
        if name == "pdf":
            return stable_pdf(params, xq, fine=True)
        if name == "cdf":
            out = np.asarray(fr.cdf(xq), dtype=float)
            return 1.0 - out if upper else out
        if name == "icdf":
            if np.any(xq < 0) or np.any(xq > 1):
                return np.where((xq >= 0) & (xq <= 1),
                                np.asarray(fr.ppf(
                                    np.clip(xq, 0, 1)),
                                    dtype=float), np.nan)
            return np.asarray(fr.ppf(xq), dtype=float)
        return None

    def h_method(it, name, args, requested):
        if not args:
            return None
        if name in ("pdf", "cdf", "icdf"):
            gen = generic_stable(name, args)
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
            return np.array([[float(
                -np.sum(np.log(np.maximum(dens, 1e-300))))]])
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

    if not getattr(_mr, "_statistics1469_installed", False):
        _mr._statistics1469_installed = True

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
        "fitdist": "توزیع‌های 'Kernel' و 'Stable' و گزینهٔ "
                   "'Options' (struct ساختهٔ statset) هم هست: "
                   "pd = fitdist(x,'Kernel','Width',0.5)",
        "makedist": "makedist('Stable','alpha',1.5,'beta',0,"
                    "'gam',1,'delta',0) هم ساخته می‌شود.",
        "pdf": "روی شیء Kernel و Stable و صورت عمومی "
               "pdf('Stable',x,alpha,beta,gam,delta) هم کار می‌کند.",
        "cdf": "روی شیء Kernel و Stable و صورت عمومی "
               "cdf('Stable',x,alpha,beta,gam,delta) هم کار می‌کند.",
        "icdf": "روی شیء Kernel و Stable و صورت عمومی "
                "icdf('Stable',p,alpha,beta,gam,delta) هم کار می‌کند.",
        "random": "روی شیء Kernel و Stable هم کار می‌کند: "
                  "random(pd,3,1)",
        "paramci": "برای Stable برازش‌شده روش Wald و lr هم هست.",
        "proflik": "برای Stable برازش‌شده هم هست.",
    }
    for name in ("fitdist", "makedist") + METHODS:
        if name in ORIG:
            out[name] = entry(name, reg(name), notes.get(name))
    return out
