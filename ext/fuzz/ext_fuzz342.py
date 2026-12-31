"""گام ۳۴۲ — خانواده‌های توزیعِ نبوده و صورت عمومی pdf/cdf/icdf/random.

شاهد (fuzz342_scratch.py، سه بذر 342342 و 2718 و 42): 5682 عنصر
در برابر scipy.stats و قرارداد مستند MathWorks؛ پیش از این ماژول
4869 ناهمخوانی. گام ۲۷۴ pdf/cdf/inv خانواده‌های ثبت‌شده و stat و
like را سنجیده بود؛ این گذر زمینِ پوشش‌نیافته است: چهار خانوادهٔ
rice و nakagami و logistic و tlocationscale که به‌کلی نبودند، صورت
عمومی pdf/cdf/icdf/random با نام توزیع، و chi2rnd و geofit و
gplike و mnstat. نقص ماندهٔ هسته (صورت نام‌مقدار fitها) در
fuzz342-fa.md فهرست است.

قراردادها: پارامتر بیرون بازه NaN عنصر‌به‌عنصر (نه خطا)، cdf با
'upper'، inv در p=0 و p=1 کران تکیه‌گاه، rnd از جریان rng مفسر با
صورت‌های اندازهٔ مستند، like با [nll, avar] و censoring و freq،
fit با [parmhat, parmci] و alpha اختیاری.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    cat = "آمار و احتمال"

    def err(msg):
        raise EvalError(msg)

    def arr(name, v):
        if H["text_of"](v) is not None:
            err(f"{name}: ورودی باید عددی باشد، نه رشته")
        try:
            a = H["as_array"](v)
        except EvalError:
            err(f"{name}: ورودی باید عددی باشد")
        a = np.asarray(a)
        if np.iscomplexobj(a):
            if np.any(a.imag != 0):
                err(f"{name}: ورودی باید حقیقی باشد")
            a = a.real
        return np.asarray(a, dtype=float)

    def bcast(name, args):
        xs = [arr(name, v) for v in args]
        try:
            return [np.array(x, dtype=float)
                    for x in np.broadcast_arrays(*xs)]
        except ValueError:
            err(f"{name}: اندازهٔ ورودی‌ها با هم نمی‌خواند")

    # ------------------------------------------------- dist definitions
    # each: (nparams, make(params)->scipy dist, valid(params)->mask)
    def _defs():
        from scipy import stats as st
        return {
            "rice": (2, lambda p: st.rice(p[0] / p[1], scale=p[1]),
                     lambda p: (p[0] >= 0) & (p[1] > 0)),
            "nakagami": (2,
                         lambda p: st.nakagami(p[0],
                                               scale=np.sqrt(p[1])),
                         lambda p: (p[0] > 0) & (p[1] > 0)),
            "logistic": (2, lambda p: st.logistic(p[0], p[1]),
                         lambda p: p[1] > 0),
            "tlocationscale": (3, lambda p: st.t(p[2], p[0], p[1]),
                               lambda p: (p[1] > 0) & (p[2] > 0)),
            "gp": (3, lambda p: st.genpareto(p[0], loc=p[2],
                                             scale=p[1]),
                   lambda p: p[1] > 0),
        }

    DEFS = _defs()

    def eval_dist(name, fam, kind, args, upper=False):
        npar, make, valid = DEFS[fam]
        if len(args) != npar + 1:
            err(f"{name}: {npar + 1} ورودی می‌خواهد")
        xs = bcast(name, args)
        x, par = xs[0], xs[1:]
        ok = valid(par)
        if kind == "inv":
            ok = ok & (x >= 0) & (x <= 1)
        out = np.full(x.shape, np.nan)
        if np.any(ok):
            # evaluate elementwise through scalar-param dists only
            # where params vary; fast path when params are scalar
            if all(p.size == 1 for p in par):
                d = make([float(p.ravel()[0]) for p in par])
                fn = {"pdf": d.pdf, "cdf": d.sf if upper else d.cdf,
                      "inv": d.ppf}[kind]
                with np.errstate(all="ignore"):
                    vals = np.asarray(fn(x), dtype=float)
                out = np.where(ok, vals, np.nan)
            else:
                for idx in np.ndindex(x.shape):
                    if not ok[idx]:
                        continue
                    d = make([float(p[idx]) for p in par])
                    fn = {"pdf": d.pdf,
                          "cdf": d.sf if upper else d.cdf,
                          "inv": d.ppf}[kind]
                    with np.errstate(all="ignore"):
                        out[idx] = float(fn(x[idx]))
        return multi_out_for(out)

    def multi_out_for(out):
        return np.asarray(out, dtype=float)

    def make_pdf_cdf_inv(fam, kind):
        name = fam + kind

        def f(it, a):
            upper = False
            if kind == "cdf" and a and H["text_of"](a[-1]) is not None:
                t = H["text_of"](a[-1]).strip().lower()
                if t != "upper":
                    err(f"{name}: گزینهٔ ناشناخته؛ فقط 'upper' است")
                upper = True
                a = a[:-1]
            return eval_dist(name, fam, kind, a, upper)
        return f

    # ------------------------------------------------------------ stat
    def stat_fn(fam):
        name = fam + "stat"

        def f(it, a):
            npar = DEFS[fam][0]
            if len(a) != npar:
                err(f"{name}: {npar} ورودی می‌خواهد")
            par = bcast(name, a)
            from scipy.special import gamma as Gamma
            from scipy.special import eval_genlaguerre
            nan = np.nan
            with np.errstate(all="ignore"):
                if fam == "rice":
                    s, sg = par
                    ok = (s >= 0) & (sg > 0)
                    m = sg * np.sqrt(np.pi / 2) * eval_genlaguerre(
                        0.5, 0, -s ** 2 / (2 * sg ** 2))
                    v = 2 * sg ** 2 + s ** 2 - m ** 2
                elif fam == "nakagami":
                    mu, om = par
                    ok = (mu > 0) & (om > 0)
                    m = Gamma(mu + 0.5) / Gamma(mu) * np.sqrt(om / mu)
                    v = om * (1 - m ** 2 / om)
                elif fam == "logistic":
                    mu, sg = par
                    ok = sg > 0
                    m = mu.copy()
                    v = np.pi ** 2 * sg ** 2 / 3
                else:  # tlocationscale
                    mu, sg, nu = par
                    ok = (sg > 0) & (nu > 0)
                    m = np.where(nu > 1, mu, nan)
                    v = np.where(nu > 2, sg ** 2 * nu / (nu - 2), nan)
            m = np.where(ok, m, nan)
            v = np.where(ok, v, nan)
            return multi_out(it, [np.asarray(m, float),
                                  np.asarray(v, float)])
        return f

    # ------------------------------------------------------------- rnd
    def parse_size(name, rest, par_shape):
        if not rest:
            return par_shape
        if len(rest) == 1 and arr(name, rest[0]).size > 1:
            size = [arr(name, rest[0]).ravel()]
            size = [float(v) for v in size[0]]
        else:
            size = [float(arr(name, v).ravel()[0]) for v in rest]
        if any(s < 0 or s != int(s) for s in size):
            err(f"{name}: اندازه عدد صحیح نامنفی است")
        size = [int(s) for s in size]
        if len(size) == 1:
            size = [size[0], size[0]]
        return tuple(size)

    def rnd_fn(fam):
        name = fam + "rnd"

        def f(it, a):
            npar = DEFS[fam][0]
            if len(a) < npar:
                err(f"{name}: دست‌کم {npar} ورودی پارامتر می‌خواهد")
            par = bcast(name, a[:npar])
            shape = parse_size(name, a[npar:], par[0].shape)
            try:
                par = [np.broadcast_to(p, shape) for p in par]
            except ValueError:
                err(f"{name}: پارامترها با اندازهٔ خواسته‌شده "
                    "نمی‌خوانند")
            rng = it._rng
            with np.errstate(all="ignore"):
                if fam == "rice":
                    s, sg = par
                    if np.any(s < 0) or np.any(sg <= 0):
                        err(f"{name}: s نامنفی و sigma مثبت است")
                    out = np.sqrt((s + sg * rng.standard_normal(shape))
                                  ** 2
                                  + (sg * rng.standard_normal(shape))
                                  ** 2)
                elif fam == "nakagami":
                    mu, om = par
                    if np.any(mu <= 0) or np.any(om <= 0):
                        err(f"{name}: mu و omega مثبت‌اند")
                    out = np.sqrt(rng.gamma(mu, om / mu))
                elif fam == "logistic":
                    mu, sg = par
                    if np.any(sg <= 0):
                        err(f"{name}: sigma مثبت است")
                    u = rng.random(shape)
                    out = mu + sg * np.log(u / (1 - u))
                else:
                    mu, sg, nu = par
                    if np.any(sg <= 0) or np.any(nu <= 0):
                        err(f"{name}: sigma و nu مثبت‌اند")
                    z = rng.standard_normal(shape)
                    chi = rng.chisquare(np.asarray(nu, float))
                    out = mu + sg * z / np.sqrt(chi / nu)
            return np.asarray(out, dtype=float)
        return f

    def chi2rnd(it, a):
        if not a:
            err("chi2rnd: R = chi2rnd(nu) یا chi2rnd(nu, m, n)")
        nu = arr("chi2rnd", a[0])
        if np.any(nu <= 0):
            err("chi2rnd: nu باید مثبت باشد")
        shape = parse_size("chi2rnd", a[1:], nu.shape)
        try:
            nu_b = np.broadcast_to(nu, shape)
        except ValueError:
            err("chi2rnd: nu با اندازهٔ خواسته‌شده نمی‌خواند")
        return np.asarray(it._rng.chisquare(np.asarray(nu_b, float)),
                          dtype=float)

    # ------------------------------------------------------------ like
    def like_fn(fam):
        name = fam + "like"
        npar, make, valid = DEFS[fam]

        def f(it, a):
            if not 2 <= len(a) <= 4:
                err(f"{name}: [nll, avar] = {name}(params, data"
                    "[, censoring, freq])")
            par = arr(name, a[0]).ravel()
            if len(par) != npar:
                err(f"{name}: params باید {npar} مؤلفه داشته باشد")
            if not bool(valid([np.array([v]) for v in par])[0]):
                err(f"{name}: پارامتر بیرون بازهٔ مجاز است")
            data = arr(name, a[1]).ravel()
            if data.size == 0:
                err(f"{name}: data تهی است")
            cens = np.zeros_like(data)
            freq = np.ones_like(data)
            if len(a) >= 3 and arr(name, a[2]).size:
                cens = arr(name, a[2]).ravel()
                if cens.shape != data.shape or not np.all(
                        np.isin(cens, [0.0, 1.0])):
                    err(f"{name}: censoring هم‌اندازهٔ data با "
                        "مقادیر 0/1 است")
            if len(a) >= 4 and arr(name, a[3]).size:
                freq = arr(name, a[3]).ravel()
                if freq.shape != data.shape or np.any(freq < 0):
                    err(f"{name}: freq هم‌اندازهٔ data و نامنفی است")
            d = make(list(par))
            with np.errstate(all="ignore"):
                ll = np.where(cens > 0, d.logsf(data), d.logpdf(data))
            nll = -float(np.sum(freq * ll))
            n = float(np.sum(freq))
            if fam == "nakagami":
                # analytic Fisher: diag(psi1(mu)-1/mu, mu/omega^2)
                from scipy.special import polygamma
                mu_, om_ = par
                av = np.diag([1.0 / (n * (polygamma(1, mu_)
                                          - 1.0 / mu_)),
                              om_ ** 2 / (n * mu_)])
                return multi_out(it, [np.array([[nll]]), av])
            if fam == "logistic":
                # analytic Fisher: diag(1/(3 sigma^2),
                # (pi^2+3)/(9 sigma^2)) per observation
                sg_ = par[1]
                av = np.diag([3 * sg_ ** 2 / n,
                              9 * sg_ ** 2 / ((np.pi ** 2 + 3) * n)])
                return multi_out(it, [np.array([[nll]]), av])
            # avar: inverse expected Fisher information by
            # quantile-grid quadrature (step 274 precedent)
            u = (np.arange(200001) + 0.5) / 200001
            xq = d.ppf(u)
            keep = np.isfinite(xq)
            xq = xq[keep]
            scores = np.zeros((len(xq), npar))
            for i in range(npar):
                h = 1e-6 * max(1.0, abs(par[i]))
                pp, pm = par.copy(), par.copy()
                pp[i] += h
                pm[i] -= h
                if not bool(valid([np.array([v]) for v in pm])[0]):
                    pm[i] = par[i]
                    pp[i] = par[i] + 2 * h
                with np.errstate(all="ignore"):
                    scores[:, i] = (make(list(pp)).logpdf(xq)
                                    - make(list(pm)).logpdf(xq)) \
                        / (pp[i] - pm[i])
            scores = np.where(np.isfinite(scores), scores, 0.0)
            info = n * (scores.T @ scores) / len(u)
            try:
                av = np.linalg.inv(info)
            except np.linalg.LinAlgError:
                av = np.full((npar, npar), np.nan)
            return multi_out(it, [np.array([[nll]]),
                                  np.asarray(av, float)])
        return f

    # ------------------------------------------------------------- fit
    def fit_fn(fam):
        name = fam + "fit"
        npar, make, valid = DEFS[fam]

        def f(it, a):
            if not 1 <= len(a) <= 2:
                err(f"{name}: [parmhat, parmci] = {name}(x[, alpha])")
            data = arr(name, a[0]).ravel()
            data = data[np.isfinite(data)]
            if data.size < npar + 1:
                err(f"{name}: دادهٔ کافی نیست")
            alpha = 0.05
            if len(a) == 2:
                alpha = float(arr(name, a[1]).ravel()[0])
                if not 0 < alpha < 1:
                    err(f"{name}: alpha در (0,1) است")
            if fam in ("rice", "nakagami") and np.any(data < 0):
                err(f"{name}: داده باید نامنفی باشد")
            m0, s0 = float(data.mean()), float(data.std()) or 1.0
            starts = {
                "rice": [max(m0 * 0.8, 1e-3), max(s0, 1e-3)],
                "nakagami": [max(m0 ** 2 / (2 * s0 ** 2), 0.1),
                             max(m0 ** 2 + s0 ** 2, 1e-3)],
                "logistic": [float(np.median(data)),
                             max(s0 * np.sqrt(3) / np.pi, 1e-3)],
                "tlocationscale": [float(np.median(data)),
                                   max(s0 * 0.7, 1e-3), 5.0],
            }[fam]
            # unconstrained reparam: log for positive params
            pos = {"rice": [True, True], "nakagami": [True, True],
                   "logistic": [False, True],
                   "tlocationscale": [False, True, True]}[fam]

            def unpack(q):
                return [math.exp(v) if p else v
                        for v, p in zip(q, pos)]

            def nll(q):
                par = unpack(q)
                if not bool(valid([np.array([v]) for v in par])[0]):
                    return 1e18
                with np.errstate(all="ignore"):
                    v = -float(np.sum(make(par).logpdf(data)))
                return v if np.isfinite(v) else 1e18

            from scipy.optimize import minimize
            q0 = [math.log(v) if p else v
                  for v, p in zip(starts, pos)]
            sol = minimize(nll, q0, method="Nelder-Mead",
                           options={"maxiter": 4000,
                                    "xatol": 1e-10, "fatol": 1e-10})
            par = np.array(unpack(sol.x), dtype=float)
            # parmci: normal approximation from Fisher avar at par
            # parmci from Fisher avar at the estimate
            d = make(list(par))
            u = (np.arange(8001) + 0.5) / 8001
            xq = d.ppf(u)
            xq = xq[np.isfinite(xq)]
            scores = np.zeros((len(xq), npar))
            for i in range(npar):
                h = 1e-6 * max(1.0, abs(par[i]))
                pp, pm = par.copy(), par.copy()
                pp[i] += h
                pm[i] -= h
                if not bool(valid([np.array([v]) for v in pm])[0]):
                    pm[i] = par[i]
                    pp[i] = par[i] + 2 * h
                with np.errstate(all="ignore"):
                    scores[:, i] = (make(list(pp)).logpdf(xq)
                                    - make(list(pm)).logpdf(xq)) \
                        / (pp[i] - pm[i])
            scores = np.where(np.isfinite(scores), scores, 0.0)
            info = len(data) * (scores.T @ scores) / len(u)
            try:
                av = np.linalg.inv(info)
                se = np.sqrt(np.maximum(np.diag(av), 0))
            except np.linalg.LinAlgError:
                se = np.full(npar, np.nan)
            from scipy.stats import norm as _norm
            z = float(_norm.ppf(1 - alpha / 2))
            ci = np.vstack([par - z * se, par + z * se])
            return multi_out(it, [par.reshape(1, -1), ci])
        return f

    def geofit(it, a):
        if not 1 <= len(a) <= 2:
            err("geofit: [phat, pci] = geofit(x[, alpha])")
        data = arr("geofit", a[0]).ravel()
        data = data[np.isfinite(data)]
        if data.size == 0 or np.any(data < 0) \
                or np.any(data != np.floor(data)):
            err("geofit: داده شمار شکست‌های نامنفی صحیح است")
        alpha = 0.05
        if len(a) == 2:
            alpha = float(arr("geofit", a[1]).ravel()[0])
            if not 0 < alpha < 1:
                err("geofit: alpha در (0,1) است")
        n = len(data)
        phat = 1.0 / (1.0 + float(data.mean()))
        # pci: normal approximation on logit scale (Fisher)
        from scipy.stats import norm as _norm
        z = float(_norm.ppf(1 - alpha / 2))
        se_logit = 1.0 / math.sqrt(n * phat) if phat > 0 else np.nan
        lo = 1.0 / (1.0 + math.exp(-(math.log(phat / (1 - phat))
                                     - z * se_logit))) \
            if 0 < phat < 1 else phat
        hi = 1.0 / (1.0 + math.exp(-(math.log(phat / (1 - phat))
                                     + z * se_logit))) \
            if 0 < phat < 1 else phat
        return multi_out(it, [np.array([[phat]]),
                              np.array([[lo, hi]])])

    def mnstat(it, a):
        if len(a) != 2:
            err("mnstat: [mean, var] = mnstat(n, p)")
        n = float(arr("mnstat", a[0]).ravel()[0])
        p = arr("mnstat", a[1]).ravel()
        if n < 0 or n != int(n) or p.size == 0 or np.any(p < 0) \
                or abs(p.sum() - 1) > 1e-9:
            err("mnstat: n صحیح نامنفی و p بردار احتمال با مجموع 1 است")
        return multi_out(it, [(n * p).reshape(1, -1),
                              (n * p * (1 - p)).reshape(1, -1)])

    # ------------------------------------------- generic pdf/cdf/icdf
    def generic_defs():
        from scipy import stats as st
        # name -> (nparams, make, valid, discrete)
        return {
            "beta": (2, lambda p: st.beta(p[0], p[1]),
                     lambda p: (p[0] > 0) & (p[1] > 0), False),
            "binomial": (2, lambda p: st.binom(p[0], p[1]),
                         lambda p: (p[0] >= 0) & (p[1] >= 0)
                         & (p[1] <= 1), True),
            "birnbaumsaunders": (
                2, lambda p: st.fatiguelife(p[1], scale=p[0]),
                lambda p: (p[0] > 0) & (p[1] > 0), False),
            "burr": (3, lambda p: st.burr12(p[1], p[2], scale=p[0]),
                     lambda p: (p[0] > 0) & (p[1] > 0) & (p[2] > 0),
                     False),
            "chisquare": (1, lambda p: st.chi2(p[0]),
                          lambda p: p[0] > 0, False),
            "exponential": (1, lambda p: st.expon(scale=p[0]),
                            lambda p: p[0] > 0, False),
            "extremevalue": (2, lambda p: st.gumbel_l(p[0], p[1]),
                             lambda p: p[1] > 0, False),
            "f": (2, lambda p: st.f(p[0], p[1]),
                  lambda p: (p[0] > 0) & (p[1] > 0), False),
            "gamma": (2, lambda p: st.gamma(p[0], scale=p[1]),
                      lambda p: (p[0] > 0) & (p[1] > 0), False),
            "generalizedextremevalue": (
                3, lambda p: st.genextreme(-p[0], loc=p[2],
                                           scale=p[1]),
                lambda p: p[1] > 0, False),
            "generalizedpareto": (
                3, lambda p: st.genpareto(p[0], loc=p[2], scale=p[1]),
                lambda p: p[1] > 0, False),
            "geometric": (1, lambda p: st.nbinom(1, p[0]),
                          lambda p: (p[0] > 0) & (p[0] <= 1), True),
            "halfnormal": (2, lambda p: st.halfnorm(p[0], p[1]),
                           lambda p: p[1] > 0, False),
            "hypergeometric": (
                3, lambda p: st.hypergeom(p[0], p[1], p[2]),
                lambda p: (p[0] >= 0) & (p[1] >= 0) & (p[1] <= p[0])
                & (p[2] >= 0) & (p[2] <= p[0]), True),
            "inversegaussian": (
                2, lambda p: st.invgauss(p[0] / p[1], scale=p[1]),
                lambda p: (p[0] > 0) & (p[1] > 0), False),
            "logistic": DEFS["logistic"] + (False,),
            "lognormal": (2, lambda p: st.lognorm(
                p[1], scale=np.exp(p[0])),
                lambda p: p[1] > 0, False),
            "nakagami": DEFS["nakagami"] + (False,),
            "negativebinomial": (2, lambda p: st.nbinom(p[0], p[1]),
                                 lambda p: (p[0] > 0) & (p[1] > 0)
                                 & (p[1] <= 1), True),
            "normal": (2, lambda p: st.norm(p[0], p[1]),
                       lambda p: p[1] > 0, False),
            "poisson": (1, lambda p: st.poisson(p[0]),
                        lambda p: p[0] >= 0, True),
            "rayleigh": (1, lambda p: st.rayleigh(scale=p[0]),
                         lambda p: p[0] > 0, False),
            "rician": DEFS["rice"] + (False,),
            "t": (1, lambda p: st.t(p[0]), lambda p: p[0] > 0, False),
            "tlocationscale": DEFS["tlocationscale"] + (False,),
            # غلام (گام ۱۴۶۷): ترتیب مستند پارامترها a و b و c
            # است (حد پایین، قله، حد بالا)؛ پیش از این b و c
            # جابه‌جا خوانده می‌شدند و pdf('Triangular',1,0,2,3)
            # به جای 1/3 مقدار NaN می‌داد.
            "triangular": (3, lambda p: st.triang(
                (p[1] - p[0]) / (p[2] - p[0]), loc=p[0],
                scale=p[2] - p[0]),
                lambda p: (p[2] > p[0]) & (p[1] >= p[0])
                & (p[1] <= p[2]), False),
            "uniform": (2, lambda p: st.uniform(p[0], p[1] - p[0]),
                        lambda p: p[1] > p[0], False),
            "weibull": (2, lambda p: st.weibull_min(p[1], scale=p[0]),
                        lambda p: (p[0] > 0) & (p[1] > 0), False),
            "discreteuniform": (1, lambda p: st.randint(1, p[0] + 1),
                                lambda p: p[0] >= 1, True),
        }

    GEN = generic_defs()
    ALIAS = {"norm": "normal", "exp": "exponential", "gam": "gamma",
             "logn": "lognormal", "wbl": "weibull", "rayl": "rayleigh",
             "ev": "extremevalue", "gev": "generalizedextremevalue",
             "gp": "generalizedpareto", "unif": "uniform",
             "bino": "binomial", "poiss": "poisson", "geo": "geometric",
             "nbin": "negativebinomial", "hyge": "hypergeometric",
             "unid": "discreteuniform", "rice": "rician",
             "chi2": "chisquare"}

    def gen_key(name, v):
        t = H["text_of"](v)
        if t is None:
            err(f"{name}: نام توزیع رشته است، مانند 'Normal'")
        k = t.strip().lower().replace(" ", "").replace("_", "")
        k = ALIAS.get(k, k)
        if k not in GEN:
            err(f"{name}: توزیع «{t}» شناخته نیست")
        return k

    def generic_eval(name, kind, a):
        if len(a) < 2:
            err(f"{name}: {name}(name, x, params...)")
        k = gen_key(name, a[0])
        npar, make, valid, disc = GEN[k]
        upper = False
        rest = list(a[1:])
        if kind == "cdf" and rest \
                and H["text_of"](rest[-1]) is not None:
            if H["text_of"](rest[-1]).strip().lower() != "upper":
                err(f"{name}: گزینهٔ ناشناخته؛ فقط 'upper' است")
            upper = True
            rest = rest[:-1]
        if len(rest) != npar + 1:
            err(f"{name}: توزیع {k} {npar} پارامتر می‌خواهد")
        xs = bcast(name, rest)
        x, par = xs[0], xs[1:]
        ok = valid(par)
        if kind == "icdf":
            ok = ok & (x >= 0) & (x <= 1)
        out = np.full(x.shape, np.nan)
        if np.any(ok):
            if all(p.size == 1 for p in par):
                d = make([float(p.ravel()[0]) for p in par])
                if kind == "pdf":
                    fn = d.pmf if disc else d.pdf
                elif kind == "cdf":
                    fn = d.sf if upper else d.cdf
                else:
                    fn = d.ppf
                with np.errstate(all="ignore"):
                    vals = np.asarray(fn(x), dtype=float)
                if kind == "icdf" and disc:
                    vals = np.where(x == 0, d.support()[0], vals)
                out = np.where(ok, vals, np.nan)
            else:
                for idx in np.ndindex(x.shape):
                    if not ok[idx]:
                        continue
                    d = make([float(p[idx]) for p in par])
                    if kind == "pdf":
                        fn = d.pmf if disc else d.pdf
                    elif kind == "cdf":
                        fn = d.sf if upper else d.cdf
                    else:
                        fn = d.ppf
                    with np.errstate(all="ignore"):
                        v = float(fn(x[idx]))
                    if kind == "icdf" and disc and x[idx] == 0:
                        v = float(d.support()[0])
                    out[idx] = v
        return out

    def generic_random(it, a):
        if len(a) < 1:
            err("random: random(name, params..., m, n)")
        k = gen_key("random", a[0])
        npar, make, valid, disc = GEN[k]
        rest = list(a[1:])
        if len(rest) < npar:
            err(f"random: توزیع {k} {npar} پارامتر می‌خواهد")
        par = bcast("random", rest[:npar])
        if not np.all(valid(par)):
            err("random: پارامتر بیرون بازهٔ مجاز است")
        shape = parse_size("random", rest[npar:], par[0].shape)
        try:
            par_b = [np.broadcast_to(p, shape) for p in par]
        except ValueError:
            err("random: پارامترها با اندازه نمی‌خوانند")
        u = it._rng.random(shape)
        out = np.empty(shape, dtype=float)
        for idx in np.ndindex(shape):
            d = make([float(p[idx]) for p in par_b])
            out[idx] = float(d.ppf(u[idx]))
        return out

    # --------------------------------------------------------- registry
    S = {}

    def add(name, fn, help_text, arity):
        S[name] = (fn, help_text, arity, cat)

    FAM_FA = {"rice": "رایس (s, sigma)",
              "nakagami": "ناکاگامی (mu, omega)",
              "logistic": "لجستیک (mu, sigma)",
              "tlocationscale": "t مکان–مقیاس (mu, sigma, nu)"}
    FAM_EX = {"rice": "2,1", "nakagami": "2,3", "logistic": "0,1",
              "tlocationscale": "0,1,5"}
    for fam in ("rice", "nakagami", "logistic", "tlocationscale"):
        ex = FAM_EX[fam]
        for kind, sig in (("pdf", "y"), ("cdf", "p"), ("inv", "x")):
            add(fam + kind, make_pdf_cdf_inv(fam, kind),
                f"{sig} = {fam}{kind}({'p' if kind == 'inv' else 'x'}"
                f", {ex.split(',')[0]}...) — توزیع {FAM_FA[fam]}\n"
                "پارامتر بیرون بازه NaN عنصر‌به‌عنصر می‌دهد"
                + ("؛ 'upper' دم بالاست." if kind == "cdf" else ".")
                + f"\nمثال: {sig} = {fam}{kind}"
                f"({0.5 if kind == 'inv' else 1},{ex})",
                (-1, 1))
        add(fam + "stat", stat_fn(fam),
            f"[m, v] = {fam}stat(...) — میانگین و واریانس توزیع "
            f"{FAM_FA[fam]}\nپارامتر بیرون بازه و گشتاور تعریف‌نشده "
            f"NaN است.\nمثال: [m, v] = {fam}stat({ex})",
            (-1, 2))
        add(fam + "rnd", rnd_fn(fam),
            f"R = {fam}rnd(..., m, n) — عدد تصادفی توزیع "
            f"{FAM_FA[fam]} از جریان rng مفسر\n"
            f"مثال: rng(7); R = {fam}rnd({ex},2,3)",
            (-1, 1))
        add(fam + "like", like_fn(fam),
            f"[nll, avar] = {fam}like(params, data) — منفی لگاریتم "
            f"درست‌نمایی توزیع {FAM_FA[fam]} و وارون اطلاعات فیشر\n"
            "censoring و freq اختیاری‌اند.\n"
            f"مثال: nll = {fam}like([{ex.replace(',', ' ')}],"
            "[0.5 1 1.5])",
            (-1, 2))
        add(fam + "fit", fit_fn(fam),
            f"[parmhat, parmci] = {fam}fit(x, alpha) — برآورد "
            f"درست‌نمایی بیشینهٔ توزیع {FAM_FA[fam]}\n"
            f"مثال: parmhat = {fam}fit([0.5 1 1.5 2 2.5])",
            (-1, 2))

    add("chi2rnd", chi2rnd,
        "R = chi2rnd(nu, m, n) — عدد تصادفی کای‌دو با nu درجهٔ "
        "آزادی از جریان rng مفسر\nمثال: rng(7); R = chi2rnd(5,2,3)",
        (-1, 1))
    add("geofit", geofit,
        "[phat, pci] = geofit(x, alpha) — برآورد درست‌نمایی بیشینهٔ "
        "پارامتر توزیع هندسی (شمار شکست‌ها پیش از نخستین موفقیت)\n"
        "مثال: phat = geofit([0 1 2 0 3])",
        (-1, 2))
    add("gplike", like_fn("gp"),
        "[nll, avar] = gplike([k sigma theta], data) — منفی "
        "لگاریتم درست‌نمایی پارتوی تعمیم‌یافته و وارون اطلاعات "
        "فیشر\ncensoring و freq اختیاری‌اند.\n"
        "مثال: nll = gplike([0.2 2 1],[1.5 2 2.5])",
        (-1, 2))
    add("mnstat", mnstat,
        "[mean, var] = mnstat(n, p) — میانگین و واریانس توزیع "
        "چندجمله‌ای با n آزمایش و بردار احتمال p\n"
        "مثال: [m, v] = mnstat(10,[0.2 0.3 0.5])",
        (2, 2))
    add("pdf", lambda it, a: generic_eval("pdf", "pdf", a),
        "y = pdf(name, x, params...) — چگالی توزیع نام‌برده، مانند "
        "'Normal' و 'Rician' و 'Logistic'\nپارامتر بیرون بازه NaN "
        "می‌دهد.\nمثال: y = pdf('Normal',0,0,1)",
        (-1, 1))
    add("cdf", lambda it, a: generic_eval("cdf", "cdf", a),
        "p = cdf(name, x, params...) — تابع توزیع تجمعی توزیع "
        "نام‌برده؛ 'upper' دم بالاست\n"
        "مثال: p = cdf('Normal',1,0,1,'upper')",
        (-1, 1))
    add("icdf", lambda it, a: generic_eval("icdf", "icdf", a),
        "x = icdf(name, p, params...) — وارون تابع توزیع تجمعی "
        "توزیع نام‌برده\nمثال: x = icdf('Normal',0.975,0,1)",
        (-1, 1))
    add("random", generic_random,
        "R = random(name, params..., m, n) — عدد تصادفی توزیع "
        "نام‌برده از جریان rng مفسر\n"
        "مثال: rng(7); R = random('Normal',0,1,2,3)",
        (-1, 1))
    return S
