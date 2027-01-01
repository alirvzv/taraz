# -*- coding: utf-8 -*-
# Gholam: این فایل شکاف مستند nlpredci را می‌بندد، هم‌خانوادهٔ
# nlinfit و nlparci موجود: بازهٔ پیش‌بینی مدل غیرخطی برازش‌شده.
# معناشناسی از مستند MathWorks بازسازی شده، بی‌کپی کد.
"""Step 1488 lane B (vertical toolbox depth): nlpredci.

Probe witness before this module (mr.run_source, tree at step
1487): [y,d]=nlpredci(@(b,x) b(1)+b(2)*x(:,1),[1;2],[1;2],
[0.1;-0.1;0.2;-0.2],'Covar',eye(2)) errored as an undefined
function, although nlinfit (which returns J, CovB and MSE)
and nlparci were already present.  Guard:
tests/statistics/test_vertical1488b.py.

Why the file name: ext modules load with ext_compat* last, in
basename order; _stats1488b sorts after _stats1487, so this
module's call_named wrapper is the outermost statistics
wrapper.  mr.py untouched; registry grows by the one new
name only.

Documented semantics (MathWorks nlpredci reference page; no
MATLAB code copied):
- [ypred,delta] = nlpredci(modelfun,X,beta,R,'Covar',CovB)
  or (..., 'Jacobian',J).  modelfun(beta,X) returns the
  fitted values, one per row of X; ypred and delta are
  column vectors with one entry per row of X, and the
  interval is ypred +/- delta.
- Name-values: 'Alpha' (default 0.05), 'PredOpt' 'curve'
  (default, confidence interval for the fitted curve) or
  'observation' (prediction interval for a new observation),
  'SimOpt' 'off' (default) or 'on' (simultaneous Scheffe
  bounds), 'MSE'.
- The gradient g of modelfun with respect to beta at each
  prediction row is taken by central finite differences.
  Curve variance is g' CovB g; 'observation' adds MSE.
  MSE comes from 'MSE' when given, else it is estimated as
  sum(R.^2)/(n-p) with n=length(R), p=length(beta) and
  df=n-p.  In the Jacobian form CovB = MSE*inv(J'J).
- delta = t_{1-alpha/2,df} * sqrt(var); with 'SimOpt','on'
  the multiplier is sqrt(p * F_{1-alpha,p,df}) instead.
- Legacy positional form nlpredci(modelfun,X,beta,R,J,
  alpha,simopt,predopt) is accepted too.

Honest remainder (MATLAB is not on this machine): the exact
finite-difference step (eps^(1/3) relative here), empty []
placeholders in the legacy positional form, rejecting both
'Covar' and 'Jacobian' together, and exact error texts are
stated assumptions, not verified facts.
"""
import math


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    TableArray = H["TableArray"]
    name_value = H["name_value"]

    import mr as _mr
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    def err(msg):
        raise EvalError(f"nlpredci: {msg}")

    def numeric(v):
        if text_of(v) is not None or isinstance(
                v, (StructArray, CellArray, TableArray)):
            return None
        try:
            a = np.asarray(H["as_array"](v))
        except EvalError:
            return None
        if a.ndim != 2 or np.iscomplexobj(a):
            return None
        return np.asarray(a, dtype=float)

    def finite_mat(v, what):
        a = numeric(v)
        if a is None or a.size == 0:
            err(f"{what} ماتریس عددی ناتهی است")
        if not np.all(np.isfinite(a)):
            err(f"{what} باید متناهی باشد")
        return a

    def finite_vec(v, what):
        a = finite_mat(v, what)
        if min(a.shape) != 1:
            err(f"{what} بردار است")
        return a.ravel(order="F")

    def scalar_of(v, what):
        a = finite_mat(v, what)
        if a.size != 1:
            err(f"{what} اسکالر است")
        return float(a.ravel()[0])

    def choice_of(v, what, allowed):
        # Gholam: گزینهٔ متنی؛ [] و '' در فرم قدیمی یعنی
        # پیش‌فرض، پس None برمی‌گردد.
        t = text_of(v)
        if t is None:
            a = numeric(v)
            if a is not None and a.size == 0:
                return None
            err(f"{what} یکی از {' و '.join(allowed)} است")
        t = t.strip().lower()
        if t == "":
            return None
        if t not in allowed:
            err(f"{what} یکی از {' و '.join(allowed)} است")
        return t

    def h_nlpredci(it, a, requested):
        if len(a) < 4:
            err("[ypred, delta] = nlpredci(modelfun, X, beta, "
                "R, 'Covar', CovB) می‌خواهد")
        fun = a[0]
        fun_name = text_of(fun)
        if fun_name is None and not isinstance(
                fun, _mr.FunctionHandle):
            err("modelfun دستگیرهٔ تابع است، مثل "
                "@(beta, X) beta(1)*exp(beta(2)*X(:,1))")
        X = finite_mat(a[1], "X")
        m = X.shape[0]
        beta = finite_vec(a[2], "beta")
        R = finite_vec(a[3], "R")
        p, n = len(beta), len(R)
        df = n - p
        if df <= 0:
            err("درجهٔ آزادی n-p باید مثبت باشد")

        # Gholam: بقیه یا جفت‌های نام-مقدار است یا فرم قدیمی
        # موقعیتی با J در جای پنجم؛ فرم قدیمی پس از J می‌تواند
        # alpha و simopt و predopt موقعیتی بگیرد یا جفت
        # نام-مقدار ادامه پیدا کند.
        rest = list(a[4:])
        opts = {}
        if rest and text_of(rest[0]) is None:
            opts["Jacobian"] = rest[0]
            tail = rest[1:]
            if tail and text_of(tail[0]) is not None and \
                    text_of(tail[0]).strip().lower() in (
                        "alpha", "predopt", "simopt", "mse"):
                opts.update(name_value(
                    "nlpredci", tail,
                    ["Alpha", "PredOpt", "SimOpt", "MSE"]))
            else:
                if len(tail) > 3:
                    err("فرم قدیمی حداکثر alpha و simopt و "
                        "predopt موقعیتی می‌گیرد")
                for key, val in zip(
                        ("Alpha", "SimOpt", "PredOpt"), tail):
                    if numeric(val) is not None \
                            and numeric(val).size == 0:
                        continue
                    opts[key] = val
        elif rest:
            opts = name_value(
                "nlpredci", rest,
                ["Covar", "Jacobian", "Alpha", "PredOpt",
                 "SimOpt", "MSE"])
        if ("Covar" in opts) == ("Jacobian" in opts):
            err("دقیقاً یکی از 'Covar' و CovB یا 'Jacobian' و "
                "J لازم است")

        alpha = 0.05
        if "Alpha" in opts:
            alpha = scalar_of(opts["Alpha"], "Alpha")
            if not 0 < alpha < 1:
                err("Alpha میان 0 و 1 است")
        predopt = "curve"
        if "PredOpt" in opts:
            predopt = choice_of(opts["PredOpt"], "PredOpt",
                                ("curve", "observation")) \
                or predopt
        simopt = "off"
        if "SimOpt" in opts:
            simopt = choice_of(opts["SimOpt"], "SimOpt",
                               ("off", "on")) or simopt
        if "MSE" in opts:
            mse = scalar_of(opts["MSE"], "MSE")
            if mse < 0:
                err("MSE نامنفی است")
        else:
            # Gholam: برآورد مستند MSE از باقیمانده‌ها.
            mse = float(R @ R) / df

        if "Covar" in opts:
            covb = finite_mat(opts["Covar"], "CovB")
            if covb.shape != (p, p):
                err(f"CovB باید {p}x{p} باشد")
            covb = (covb + covb.T) / 2.0
        else:
            J = finite_mat(opts["Jacobian"], "J")
            if J.shape != (n, p):
                err(f"J باید {n}x{p} باشد")
            if np.linalg.matrix_rank(J) < p:
                err("J کم‌رتبه است")
            try:
                covb = mse * np.linalg.inv(J.T @ J)
            except np.linalg.LinAlgError:
                err("J کم‌رتبه است")

        def model(b):
            # Gholam: beta ستونی می‌رود، همان قراردادی که
            # nlinfit موجود با آن مدل را صدا می‌زند.
            bv = np.asarray(b, dtype=float).reshape(-1, 1)
            if fun_name is not None:
                out = it.call_named(fun_name, [bv, X], 1)
            else:
                out = it.call_handle(fun, [bv, X], 1)
            oa = numeric(out)
            if oa is None or oa.size != m \
                    or min(oa.shape) != 1:
                err("خروجی modelfun باید برای هر سطر X یک "
                    f"مقدار باشد ({m} مقدار)")
            return oa.ravel(order="F")

        ypred = model(beta)
        # Gholam: گرادیان مدل نسبت به beta در هر سطر پیش‌بینی
        # با تفاضل محدود مرکزی؛ گام eps^(1/3) نسبی است.
        grad = np.empty((m, p))
        for j in range(p):
            h = (np.finfo(float).eps ** (1.0 / 3.0)) \
                * max(1.0, abs(beta[j]))
            bp = beta.copy(); bp[j] += h
            bm = beta.copy(); bm[j] -= h
            grad[:, j] = (model(bp) - model(bm)) / (2.0 * h)
        var = np.sum((grad @ covb) * grad, axis=1)
        if np.any(var < -1e-12 * np.maximum(1.0, np.abs(var))):
            err("CovB نیم‌معین مثبت نیست")
        var = np.maximum(var, 0.0)
        if predopt == "observation":
            # Gholam: بازهٔ مشاهدهٔ تازه واریانس خطای خود
            # مشاهده (MSE) را هم دارد، بازهٔ منحنی نه.
            var = var + mse
        from scipy import stats as _st
        if simopt == "on":
            # Gholam: کران هم‌زمان شفه: sqrt(p*F) به جای t.
            crit = math.sqrt(p * _st.f.ppf(1.0 - alpha, p, df))
        else:
            crit = _st.t.ppf(1.0 - alpha / 2.0, df)
        delta = crit * np.sqrt(var)
        return multi_out(it, [ypred.reshape(-1, 1),
                              delta.reshape(-1, 1)])

    HANDLERS = {"nlpredci": h_nlpredci}

    # -------------------------------------------------- wiring
    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1488b_installed", False):
        _mr._statistics1488b_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in HANDLERS and guarded(self, name):
                out = HANDLERS[name](self, list(args),
                                     requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    out = {}
    out["nlpredci"] = (
        lambda it, a: h_nlpredci(it, list(a), 1),
        "[ypred, delta] = nlpredci(modelfun, X, beta, R, "
        "'Covar', CovB)\n"
        "[ypred, delta] = nlpredci(modelfun, X, beta, R, "
        "'Jacobian', J, 'Alpha', alpha, 'PredOpt', "
        "'observation', 'SimOpt', 'on')\n"
        "بازهٔ اطمینان پیش‌بینی مدل غیرخطی برازش‌شده با "
        "nlinfit: ypred مقدار مدل در هر سطر X و delta "
        "نیم‌پهنای بازه است، یعنی بازه ypred به‌علاوه/منهای "
        "delta. واریانس منحنی g'CovB g است با g گرادیان مدل "
        "نسبت به beta (تفاضل محدود)؛ 'PredOpt','observation' "
        "MSE را هم می‌افزاید و 'SimOpt','on' کران هم‌زمان "
        "شفه می‌دهد. MSE اگر داده نشود sum(R.^2)/(n-p) است و "
        "در فرم Jacobian کوواریانس CovB = MSE*inv(J'J) "
        "می‌شود؛ Alpha پیش‌فرض 0.05 است و فرم قدیمی "
        "nlpredci(modelfun,X,beta,R,J,alpha,simopt,predopt) "
        "هم هست.\n"
        "مثال: x = [0; 1; 2; 3]; y = [1; 2.7; 7.4; 20.1]; "
        "[beta, R, J] = nlinfit(x, y, @(b, X) "
        "b(1)*exp(b(2)*X), [1; 0]); [yp, d] = nlpredci("
        "@(b, X) b(1)*exp(b(2)*X), [1; 2], beta, R, "
        "'Jacobian', J)",
        (-1, 2), CATEGORY.get("nlpredci", "Statistics"))
    return out
