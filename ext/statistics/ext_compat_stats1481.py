# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف نام‌بردهٔ پایان گام ۱۴۸۰ را می‌بندد:
# عمق coxphfit. پروب روی درخت ۱۴۸۰ نشان داد هسته فقط
# Censoring و Alpha می‌شناسد و گزینه‌های مستند Baseline و
# Frequency و Init و Options و Strata و Ties همه خطای
# «شناخته نیست» می‌دهند؛ H هم در مبدأ صفر حساب می‌شود نه
# در Baseline پیش‌فرض mean(X) و stats فیلدهای رزیدوال
# مستند و LikelihoodRatioTestP را ندارد.
"""Step 1481 (Lane 2, vertical toolbox depth): coxphfit depth.

Probe witness before this module (mr.run_source, tree at step
1480): 'Baseline', 'Frequency', 'Init', 'Options', 'Strata'
and 'Ties' all errored as unknown options (only 'Censoring'
and 'Alpha' were known); H was the cumulative hazard at the
origin instead of the documented default baseline mean(X);
stats carried no residuals (csres/devres/martres/schres/
sschres/scores/sscores) and no LikelihoodRatioTestP; NaN rows
errored instead of dropping; a two-column counting-process
time matrix was not accepted.  The default Breslow fit itself
already matched the GNU Octave statistics example
(b = [-1.0423; 3.3745], logl = -7.6974) and is preserved.
The fixed corpus was re-measured first on the same tree:
144/144.  Guard: tests/statistics/test_vertical1481.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1481 sorts after _stats1480, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched.

Documented semantics (MathWorks coxphfit reference and the
GNU Octave statistics coxphfit page, which states agreement
with R2024a; no MATLAB or Octave code copied):
- [b, logl, H, stats] = coxphfit(X, T, Name, Value); T is a
  vector of event times or an n-by-2 [start stop] counting
  process matrix (an observation joins the risk set only
  after its start time).
- 'Censoring' 0 event / 1 right-censored; 'Frequency'
  nonnegative weights (fractional allowed); 'Ties' 'breslow'
  (default) or 'efron'; 'Strata' labels giving each stratum
  its own risk sets and baseline hazard with shared
  coefficients; 'Baseline' scalar or 1-by-p X values for H
  (default the frequency-weighted mean of X within each
  stratum, 0 for the origin); 'Init' (alias 'B0') starting
  coefficients; 'Options' a statset struct (MaxIter, TolX,
  Display used); 'Alpha' kept from the core for the HR
  interval fields.
- H is [event times, cumulative baseline hazard] with a
  leading row [first event time, 0]; stratified H gains a
  third stratum column, blocks in ascending stratum order,
  a stratum with no event contributing one NaN row.
- stats fields covb, beta, se, z, p, csres, devres, martres,
  schres, sschres, scores, sscores, LikelihoodRatioTestP,
  then the core's HR/HRLower/HRUpper kept for compatibility.
  csres + martres is the event indicator by construction;
  schres is NaN for censored rows; under Breslow ties the
  frequency-weighted score residuals sum to the gradient
  (zero at the maximum).
- Rows with NaN in X, T, 'Frequency', 'Censoring' or
  'Strata' drop out.  A predictor constant within every
  stratum is unidentifiable: held at zero with zero
  covariance row/column (documented warning behaviour; no
  warning channel here).

Honest remainder (MATLAB is not on this machine): the exact
scaling of sschres/sscores (covb times the residual here),
the Efron baseline-hazard increment (Breslow increment
here), Efron with fractional frequencies (sub-risk steps
rounded to the total event weight), 'Display' printing
(validated, nothing printed), and exact error texts are
stated assumptions, not verified facts.
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    name_value = H["name_value"]

    import mr as _mr
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def err(msg):
        raise EvalError(f"coxphfit: {msg}")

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

    def col(v):
        return np.asarray(v, dtype=float).reshape(-1, 1)

    def gammaincc(a, x):
        # Gholam: گامای ناقص بالایی منظم‌شده با سری و کسر
        # ادامه‌دار استاندارد؛ برای p آزمون نسبت درست‌نمایی.
        if x <= 0:
            return 1.0
        if x < a + 1.0:
            term = 1.0 / a
            total = term
            n = 1
            while n < 10000:
                term *= x / (a + n)
                total += term
                if abs(term) < abs(total) * 1e-15:
                    break
                n += 1
            return 1.0 - total * math.exp(
                -x + a * math.log(x) - math.lgamma(a))
        tiny = 1e-300
        b = x + 1.0 - a
        c = 1.0 / tiny
        d = 1.0 / b
        h = d
        for i in range(1, 10000):
            an = -i * (i - a)
            b += 2.0
            d = an * d + b
            if abs(d) < tiny:
                d = tiny
            c = b + an / c
            if abs(c) < tiny:
                c = tiny
            d = 1.0 / d
            delta = d * c
            h *= delta
            if abs(delta - 1.0) < 1e-15:
                break
        return math.exp(-x + a * math.log(x)
                        - math.lgamma(a)) * h

    def h_coxphfit(it, a, requested):
        if len(a) < 2:
            err("ماتریس هم‌پراش و زمان می‌خواهد: "
                "[b, logl, H, stats] = coxphfit(X, t, "
                "'Censoring', c)")
        opts = name_value(
            "coxphfit", list(a[2:]),
            ["Alpha", "Baseline", "B0", "Censoring",
             "Frequency", "Init", "Options", "Strata", "Ties"])
        alpha = scalar(opts["Alpha"]) if "Alpha" in opts else 0.05
        if alpha is None or not 0 < alpha < 1:
            err("Alpha میان 0 و 1 است")
        ties = "breslow"
        if "Ties" in opts:
            tval = text_of(opts["Ties"])
            if tval is None or tval.strip().lower() not in (
                    "breslow", "efron"):
                err("Ties یکی از 'breslow' و 'efron' است")
            ties = tval.strip().lower()
        max_iter, tol_x = 100, 1e-10
        if "Options" in opts:
            oval = opts["Options"]
            if not isinstance(oval, StructArray) \
                    or oval.size != 1:
                err("Options ساختار statset است")
            fields = oval.data[0][0]
            if "MaxIter" in fields:
                mv = scalar(fields["MaxIter"])
                if mv is None or mv < 1 or mv != int(mv):
                    err("Options.MaxIter عدد صحیح مثبت است")
                max_iter = int(mv)
            if "TolX" in fields:
                tv = scalar(fields["TolX"])
                if tv is None or tv <= 0:
                    err("Options.TolX عدد مثبت است")
                tol_x = tv
            if "Display" in fields:
                dv = text_of(fields["Display"])
                if dv is None or dv.strip().lower() not in (
                        "off", "on", "iter", "final"):
                    err("Options.Display یکی از 'off' و 'on' "
                        "و 'iter' است")
        # ---- data
        t_arr = numeric(a[1])
        if t_arr is None or t_arr.size == 0:
            err("زمان‌ها بردار متناهی نامنفی‌اند")
        if min(t_arr.shape) == 1:
            stop = t_arr.ravel(order="F")
            start = np.zeros(len(stop))
        elif t_arr.shape[1] == 2:
            start = t_arr[:, 0].copy()
            stop = t_arr[:, 1].copy()
        else:
            err("زمان‌ها بردار یا ماتریس دو ستونهٔ "
                "[start stop]‌اند")
        n_obs = len(stop)
        X = numeric(a[0])
        if X is None or X.size == 0:
            err("X ماتریس هم‌پراش حقیقی متناهی است")
        if X.shape[0] == 1 and X.shape[1] == n_obs and n_obs > 1:
            X = X.T
        if X.shape[0] != n_obs or X.shape[1] == 0:
            err("هر سطر X یک مشاهده است و شمار سطرها با "
                "زمان‌ها یکی است")
        p = X.shape[1]

        def vec_opt(key, default):
            if key not in opts:
                return default.copy()
            arr = numeric(opts[key])
            if arr is None or arr.size != n_obs:
                err(f"{key} برداری هم‌طول داده است")
            return arr.ravel(order="F")

        cens = vec_opt("Censoring", np.zeros(n_obs))
        freq = vec_opt("Frequency", np.ones(n_obs))
        strata = vec_opt("Strata", np.ones(n_obs))
        keep = ~(np.isnan(X).any(axis=1) | np.isnan(start)
                 | np.isnan(stop) | np.isnan(cens)
                 | np.isnan(freq) | np.isnan(strata))
        X, start, stop = X[keep], start[keep], stop[keep]
        cens, freq, strata = cens[keep], freq[keep], strata[keep]
        if len(stop) == 0:
            err("مشاهده‌ای نمانده است")
        if not (np.all(np.isfinite(X))
                and np.all(np.isfinite(start))
                and np.all(np.isfinite(stop))):
            err("X و زمان‌ها حقیقی متناهی‌اند")
        if np.any(start < 0) or np.any(stop < 0) \
                or np.any(stop <= start):
            err("زمان‌ها نامنفی‌اند و stop از start بزرگ‌تر است")
        if not np.all(np.isin(cens, [0.0, 1.0])):
            err("Censoring برای هر مشاهده 0 (رویداد) یا 1 "
                "(سانسورشده) است")
        if np.any(freq < 0) or not np.all(np.isfinite(freq)):
            err("Frequency وزن نامنفی متناهی است")
        pos = freq > 0
        X, start, stop = X[pos], start[pos], stop[pos]
        cens, freq, strata = cens[pos], freq[pos], strata[pos]
        n = len(stop)
        if n == 0 or np.sum(freq[cens == 0]) == 0:
            err("هیچ رویدادی نیست؛ همه سانسورشده‌اند")
        if not np.all(np.isfinite(strata)):
            err("Strata برچسب متناهی است")
        stratum_labels = np.unique(strata)
        # ---- baseline
        baseline_given = None
        if "Baseline" in opts:
            barr = numeric(opts["Baseline"])
            if barr is None or barr.size not in (1, p) \
                    or not np.all(np.isfinite(barr)):
                err("Baseline اسکالر یا بردار سطری هم‌طول "
                    "ستون‌های X است")
            baseline_given = np.full(p, float(barr.ravel()[0])) \
                if barr.size == 1 else barr.ravel(order="F")
        # ---- unidentifiable columns: constant in every stratum
        active = np.ones(p, dtype=bool)
        for j in range(p):
            if all(np.all(X[strata == s, j]
                          == X[strata == s, j][0])
                   for s in stratum_labels):
                active[j] = False
        Xa = X[:, active]
        pa = int(active.sum())
        # ---- slices per stratum/event time
        slices = []  # (stratum, time, event idx, risk idx)
        for s in stratum_labels:
            in_s = strata == s
            for time in np.unique(stop[in_s & (cens == 0)]):
                ev = np.nonzero(in_s & (stop == time)
                                & (cens == 0))[0]
                risk = np.nonzero(in_s & (start < time)
                                  & (stop >= time))[0]
                slices.append((s, float(time), ev, risk))

        def loglike_grad_info(beta):
            eta = Xa @ beta if pa else np.zeros(n)
            if pa and np.max(np.abs(eta)) > 500:
                return -np.inf, None, None
            w = freq * np.exp(eta)
            logl = 0.0
            grad = np.zeros(pa)
            info = np.zeros((pa, pa))
            for _s, _time, ev, risk in slices:
                d_w = float(freq[ev].sum())
                s0 = float(w[risk].sum())
                s1 = Xa[risk].T @ w[risk] if pa else np.zeros(0)
                s2 = (Xa[risk] * w[risk][:, None]).T @ Xa[risk] \
                    if pa else np.zeros((0, 0))
                logl += float(freq[ev] @ eta[ev])
                if ties == "efron" and len(ev) > 0:
                    steps = max(1, int(round(d_w)))
                    e0 = float(w[ev].sum())
                    e1 = Xa[ev].T @ w[ev] if pa else np.zeros(0)
                    e2 = (Xa[ev] * w[ev][:, None]).T @ Xa[ev] \
                        if pa else np.zeros((0, 0))
                    for step in range(steps):
                        frac = step / steps
                        d0 = s0 - frac * e0
                        mean = (s1 - frac * e1) / d0
                        logl -= (d_w / steps) * math.log(d0)
                        grad -= (d_w / steps) * mean
                        info += (d_w / steps) * (
                            (s2 - frac * e2) / d0
                            - np.outer(mean, mean))
                else:
                    mean = s1 / s0
                    logl -= d_w * math.log(s0)
                    grad -= d_w * mean
                    info += d_w * (s2 / s0 - np.outer(mean, mean))
                if pa:
                    grad += (Xa[ev] * freq[ev][:, None]).sum(axis=0)
            return logl, grad, info

        beta_a = np.zeros(pa)
        init = opts.get("Init", opts.get("B0"))
        if init is not None:
            iarr = numeric(init)
            if iarr is None or iarr.size != p \
                    or not np.all(np.isfinite(iarr)):
                err("Init بردار هم‌طول ستون‌های X است")
            beta_a = iarr.ravel(order="F")[active].copy()
        logl, grad, info = loglike_grad_info(beta_a)
        if not np.isfinite(logl):
            err("Init به درست‌نمایی متناهی نمی‌رسد")
        converged = pa == 0
        for _step in range(max_iter):
            if pa == 0 or np.max(np.abs(grad)) < 1e-10:
                converged = True
                break
            try:
                step = np.linalg.solve(info, grad)
            except np.linalg.LinAlgError:
                err("ماتریس اطلاعات تکین است؛ هم‌پراش ثابت یا "
                    "هم‌خط داری")
            scale = 1.0
            while scale > 1e-12:
                trial = beta_a + scale * step
                t_logl, t_grad, t_info = loglike_grad_info(trial)
                if np.isfinite(t_logl) and t_logl >= logl:
                    break
                scale /= 2.0
            else:
                err("نیوتن همگرا نشد؛ داده را وارسی کن")
            moved = np.max(np.abs(scale * step))
            beta_a, logl, grad, info = trial, t_logl, t_grad, t_info
            if np.max(np.abs(beta_a)) > 50:
                err("جدایی کامل است و ضریب به بی‌نهایت می‌رود؛ "
                    "برآورد متناهی نیست")
            if moved < tol_x and np.max(np.abs(grad)) < 1e-8:
                converged = True
                break
        if not converged and pa \
                and np.max(np.abs(grad)) >= 1e-8:
            err("در MaxIter همگرا نشد؛ MaxIter را بیشتر کنید")
        beta = np.zeros(p)
        beta[active] = beta_a
        covb = np.zeros((p, p))
        if pa:
            try:
                covb[np.ix_(active, active)] = np.linalg.inv(info)
            except np.linalg.LinAlgError:
                err("ماتریس اطلاعات تکین است؛ هم‌پراش ثابت یا "
                    "هم‌خط داری")
        se = np.sqrt(np.maximum(np.diag(covb), 0.0))
        z_stat = np.where(se > 0,
                          beta / np.where(se > 0, se, 1.0), np.nan)
        from statistics import NormalDist
        nd = NormalDist()
        p_value = np.array([
            2.0 * (1.0 - nd.cdf(abs(z))) if np.isfinite(z)
            else np.nan for z in z_stat])
        z_crit = nd.inv_cdf(1.0 - alpha / 2.0)
        # ---- baseline cumulative hazard H and residuals
        eta = X @ beta
        w_exp = np.exp(eta)
        w = freq * w_exp
        h_rows = []
        # per-stratum Breslow increments at origin baseline
        incr = {}   # (stratum, time) -> d_w / S0(origin)
        risk_mean = {}  # (stratum, time) -> weighted mean of X
        for s, time, ev, risk in slices:
            d_w = float(freq[ev].sum())
            s0 = float(w[risk].sum())
            incr[(s, time)] = d_w / s0
            if ties == "efron":
                steps = max(1, int(round(d_w)))
                e0 = float(w[ev].sum())
                s1 = X[risk].T @ w[risk]
                e1 = X[ev].T @ w[ev]
                means = [(s1 - (step / steps) * e1)
                         / (s0 - (step / steps) * e0)
                         for step in range(steps)]
                risk_mean[(s, time)] = np.mean(means, axis=0)
            else:
                risk_mean[(s, time)] = (X[risk].T @ w[risk]) / s0
        stratified = "Strata" in opts
        for s in stratum_labels:
            times_s = sorted(t for (ss, t) in incr if ss == s)
            if not times_s:
                h_rows.append([np.nan, np.nan, float(s)]
                              if stratified else [np.nan, np.nan])
                continue
            if baseline_given is not None:
                base = baseline_given
            else:
                in_s = strata == s
                base = (X[in_s] * freq[in_s][:, None]).sum(axis=0) \
                    / freq[in_s].sum()
            shift = math.exp(float(base @ beta))
            cum = 0.0
            h_rows.append([times_s[0], 0.0, float(s)]
                          if stratified else [times_s[0], 0.0])
            for time in times_s:
                cum += incr[(s, time)] * shift
                h_rows.append([time, cum, float(s)]
                              if stratified else [time, cum])
        hazard = np.array(h_rows, dtype=float)
        # cumulative origin-baseline hazard experienced per row
        csres = np.zeros(n)
        for s in stratum_labels:
            times_s = sorted(t for (ss, t) in incr if ss == s)
            cum_at = {}
            cum = 0.0
            for time in times_s:
                cum += incr[(s, time)]
                cum_at[time] = cum

            def cum_before(bound, inclusive, _times=times_s,
                           _cum=cum_at):
                val = 0.0
                for time in _times:
                    if time < bound or (inclusive
                                        and time == bound):
                        val = _cum[time]
                return val

            for i in np.nonzero(strata == s)[0]:
                csres[i] = w_exp[i] * (
                    cum_before(stop[i], True)
                    - cum_before(start[i], True))
        event = 1.0 - cens
        martres = event - csres
        devres = np.sign(martres) * np.sqrt(np.maximum(
            -2.0 * (martres + event * np.log(
                np.maximum(csres, 1e-300))), 0.0))
        devres = np.where((event == 0) & (csres == 0), 0.0,
                          devres)
        schres = np.full((n, p), np.nan)
        for i in range(n):
            if cens[i] == 0:
                schres[i] = X[i] - risk_mean[(strata[i], stop[i])]
        sschres = schres @ covb.T
        scores = np.zeros((n, p))
        for s, time, ev, risk in slices:
            d_w = float(freq[ev].sum())
            s0 = float(w[risk].sum())
            mean = risk_mean[(s, time)]
            for i in ev:
                scores[i] += X[i] - mean
            coef = d_w / s0
            scores[risk] -= (w_exp[risk] * coef)[:, None] \
                * (X[risk] - mean)
        sscores = scores @ covb.T
        logl0, _g0, _i0 = loglike_grad_info(np.zeros(pa))
        lr = max(0.0, 2.0 * (logl - logl0))
        lr_p = gammaincc(pa / 2.0, lr / 2.0) if pa else 1.0
        fields = ["covb", "beta", "se", "z", "p", "csres",
                  "devres", "martres", "schres", "sschres",
                  "scores", "sscores", "LikelihoodRatioTestP",
                  "HR", "HRLower", "HRUpper"]
        stats = StructArray(fields, [[{
            "covb": covb,
            "beta": col(beta),
            "se": col(se),
            "z": col(z_stat),
            "p": col(p_value),
            "csres": col(csres),
            "devres": col(devres),
            "martres": col(martres),
            "schres": schres,
            "sschres": sschres,
            "scores": scores,
            "sscores": sscores,
            "LikelihoodRatioTestP": np.array([[lr_p]]),
            "HR": col(np.exp(beta)),
            "HRLower": col(np.exp(beta - z_crit * se)),
            "HRUpper": col(np.exp(beta + z_crit * se))}]])
        return multi_out(it, [col(beta),
                              np.array([[float(logl)]]),
                              hazard, stats])

    HANDLERS = {"coxphfit": h_coxphfit}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1481_installed", False):
        _mr._statistics1481_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name):
                out = HANDLERS[name](self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["coxphfit"] = (
        lambda it, a: h_coxphfit(it, list(a), 4),
        "[b, logl, H, stats] = coxphfit(X, t, 'Censoring', c)\n"
        "رگرسیون خطرات متناسب Cox: X هم‌پراش‌ها و t زمان "
        "رویداد یا ماتریس دو ستونهٔ [start stop] شمارشی؛ "
        "گزینه‌ها 'Censoring' (1 سانسور راست)، 'Frequency' "
        "وزن نامنفی، 'Ties' ‏'breslow' (پیش‌فرض) یا 'efron'، "
        "'Strata' برچسب طبقه با خطر پایهٔ جدا و ضریب مشترک، "
        "'Baseline' مقادیر X برای H (پیش‌فرض میانگین X، صفر "
        "یعنی مبدأ)، 'Init' ضرایب آغازین، 'Options' ساختار "
        "statset و 'Alpha' برای بازهٔ HR. H خطر تجمعی پایه و "
        "stats با covb و beta و se و z و p و رزیدوال‌های "
        "csres و devres و martres و schres و sschres و scores "
        "و sscores و LikelihoodRatioTestP و HR است. سطر NaN "
        "حذف می‌شود و ستون ثابت ضریب صفر می‌گیرد.\n"
        "مثال: [b, logl, H, stats] = coxphfit([0; 1; 0; 1], "
        "[1; 2; 3; 4])",
        (-1, 4), CATEGORY.get("coxphfit", "Statistics"))
    return out
