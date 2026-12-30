# -*- coding: utf-8 -*-
"""ماندهٔ فازینگ ۱۱۴۷ (بهینه‌سازی): ۲۸ ناهمخوانی پس از گام
۱۱۵۲ — D07 با ۲۶ مورد و دو مورد exist در D11 — هر ۲۸
اوراکل‌غلط‌اند و با سند رسمی MathWorks رد می‌شوند، نه
بسته (اثبات موردبه‌مورد در
notes/compat/compat-opt1147r-fa.md):

- D07: معنای مستند secondordercone(A,b,d,gamma) برابر
  ||A*x-b|| <= d'*x-gamma است؛ در ۲۵ مورد صورت نرم خالص
  فاز d=0 و gamma میان ۰٫۸ و ۱٫۵ مثبت است، یعنی سمت راست
  منفی و مجموعهٔ شدنی تهی؛ مورد عمومی بیست‌وششم نیز
  نشدنی است (کمینهٔ نقض روی جعبهٔ کران‌ها مثبت). اوراکل
  شدنی‌بودن و موفقیت SLSQP خودش را نسنجیده و پاسخ آن را
  با exitflag=1 ثبت کرده بود. پاسخ مستند x=[] و fval=[]
  و exitflag=-2 است، همان که تراز می‌دهد.
- D11 exist: کد ۱ یعنی متغیر فضای کاری و کد تابع builtin
  پنج است؛ اوراکل برای نام تابع ۱ می‌خواست.

سنجش همین مانده یک شکاف واقعی مجاور را آشکار کرد که این
فایل می‌بندد: ساختار output در coneprog چهار میدان مستند
primalfeasibility و dualfeasibility و dualitygap و
linearsolver را نداشت و lambda هنگام exitflag=-2 ساختار
برمی‌گشت، حال آن‌که سند می‌گوید lambda در -2 و -3 و -10
خالی ([]) است و سه میدان شدنی‌بودن نیز در همان پرچم‌ها
خالی‌اند. مقدارها از خود مسئله و پاسخ و ضرایب لاگرانژ
حساب می‌شوند: primalfeasibility بیشینهٔ نقض قیدهاست،
dualfeasibility بیشینهٔ باقیماندهٔ ایستایی KKT و منفیِ
ضریب‌های نامنفی، و dualitygap جمع مکمل‌بودن
sum(lambda_i * -g_i(x)) است. میدان‌های پیشین
constrviolation و firstorderopt نگه داشته می‌شوند تا کد
موجود نشکند. mr.py دست نخورد؛ رهگیری
Interpreter.call_named است و این ماژول در ترتیب الفبایی
پس از ext_compat1152 می‌نشیند.
"""


def register(H):
    np = H["np"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    import mr as _mr

    _ORIG = {}

    def num_arr(v):
        if isinstance(v, np.ndarray) and v.dtype.kind in "fciub":
            if np.iscomplexobj(v) and np.any(v.imag != 0):
                return None
            return np.asarray(np.real(v), dtype=float)
        return None

    def is_empty(v):
        return isinstance(v, np.ndarray) and v.size == 0

    def empty():
        return np.empty((0, 0))

    def scalar_arr(x):
        return np.array([[float(x)]])

    def outs(requested, values):
        if requested <= 1:
            return values[0]
        return _mr.MultiOut(values[:requested])

    def delegate_nout(it, name, args, requested):
        stack = getattr(it, "_nout_stack", None)
        if stack is None:
            return _ORIG["call_named"](it, name, list(args),
                                        requested)
        stack.append(max(1, requested))
        try:
            return _ORIG["call_named"](it, name, list(args),
                                        requested)
        finally:
            stack.pop()

    def soc_list(v):
        if v is None or is_empty(v):
            return []
        if isinstance(v, StructArray):
            out = []
            for row in v.data:
                for cell in row:
                    if not {"A", "b", "d", "gamma"} <= set(cell):
                        return None
                    a = num_arr(cell["A"])
                    b = num_arr(cell["b"])
                    d = num_arr(cell["d"])
                    g = num_arr(cell["gamma"])
                    if a is None or b is None or d is None \
                            or g is None or g.size != 1:
                        return None
                    out.append((a, b.ravel(), d.ravel(),
                                float(g.ravel()[0])))
            return out
        if isinstance(v, CellArray):
            out = []
            for row in v.data:
                for cell in row:
                    sub = soc_list(cell)
                    if sub is None:
                        return None
                    out.extend(sub)
            return out
        return None

    def parse_problem(a):
        """(f, socs, A, b, Aeq, beq, lb, ub) or None when the
        call shape is not one this wrapper can measure; the
        delegated answer then keeps its own fields and only
        the documented empty-on-infeasible rule is applied."""
        if len(a) == 1 and isinstance(a[0], StructArray) \
                and a[0].data and a[0].data[0]:
            d = a[0].data[0][0]
            if "f" not in d or "socConstraints" not in d:
                return None
            a = [d.get("f"), d.get("socConstraints"),
                 d.get("Aineq"), d.get("bineq"), d.get("Aeq"),
                 d.get("beq"), d.get("lb"), d.get("ub")]
        if len(a) < 2:
            return None
        f = num_arr(a[0])
        socs = soc_list(a[1])
        if f is None or socs is None:
            return None
        rest = []
        for i in range(2, 8):
            v = a[i] if i < len(a) else None
            if v is None or is_empty(v):
                rest.append(None)
            else:
                m = num_arr(v)
                if m is None:
                    return None
                rest.append(m)
        return (f.ravel(), socs) + tuple(rest)

    def feasibility(parsed, x, lam):
        """(primal, dual, gap) from the problem, the point
        and the Lagrange multipliers; None when unmeasurable."""
        f, socs, aineq, bineq, aeq, beq, lb, ub = parsed
        n = x.size
        if f.size != n:
            return None
        viol = [0.0]
        gap_terms = []
        grad = f.astype(float).copy()

        def lam_vec(name, size):
            if not isinstance(lam, StructArray) or not lam.data \
                    or not lam.data[0]:
                return None
            v = num_arr(lam.data[0][0].get(name))
            if v is None or v.size != size:
                return None
            return v.ravel()

        neg_mult = [0.0]
        if aineq is not None and bineq is not None \
                and aineq.ndim == 2 and aineq.shape[1] == n:
            g = aineq @ x - bineq.ravel()
            viol.append(float(np.max(g)) if g.size else 0.0)
            mu = lam_vec("ineqlin", g.size)
            if mu is not None:
                grad = grad + aineq.T @ mu
                gap_terms.append(float(mu @ (-g)))
                if mu.size:
                    neg_mult.append(float(-np.min(mu)))
        if aeq is not None and beq is not None \
                and aeq.ndim == 2 and aeq.shape[1] == n:
            g = aeq @ x - beq.ravel()
            viol.append(float(np.max(np.abs(g))) if g.size
                        else 0.0)
            mu = lam_vec("eqlin", g.size)
            if mu is not None:
                grad = grad + aeq.T @ mu
                gap_terms.append(float(abs(mu @ g)))
        for bound, name, sign in ((lb, "lower", -1.0),
                                  (ub, "upper", 1.0)):
            if bound is None:
                continue
            bv = bound.ravel()
            if bv.size != n:
                continue
            g = sign * (x - bv)  # <= 0 when feasible
            finite = np.isfinite(bv)
            if np.any(finite):
                viol.append(float(np.max(g[finite])))
            mu = lam_vec(name, n)
            if mu is not None:
                grad = grad + sign * mu
                gap_terms.append(float(mu[finite] @ (-g[finite])))
                if mu.size:
                    neg_mult.append(float(-np.min(mu)))
        mu_soc = lam_vec("soc", len(socs))
        for i, (asc, bsc, dsc, gamma) in enumerate(socs):
            if asc.ndim != 2 or asc.shape[1] != n \
                    or bsc.size != asc.shape[0] \
                    or dsc.size != n:
                return None
            r = asc @ x - bsc
            nr = float(np.linalg.norm(r))
            g = nr - (float(dsc @ x) - gamma)
            viol.append(g)
            if mu_soc is not None:
                mu = float(mu_soc[i])
                neg_mult.append(-mu)
                gap_terms.append(mu * (-g))
                if nr > 0:
                    grad = grad + mu * (asc.T @ (r / nr) - dsc)
                else:
                    grad = grad - mu * dsc
        primal = max(viol)
        dual = max([float(np.max(np.abs(grad))) if grad.size
                    else 0.0] + neg_mult)
        gap = float(sum(gap_terms)) if gap_terms else 0.0
        return primal, dual, gap

    def h_coneprog(it, a, requested):
        if requested <= 3:
            return None  # x/fval/exitflag already documented
        out = delegate_nout(it, "coneprog", a, 5)
        if not isinstance(out, tuple) or len(out) < 5:
            return outs(requested, list(out)) \
                if isinstance(out, tuple) else out
        x, fval, eflag, output, lam = out[:5]
        ea = num_arr(eflag)
        ef = float(ea.ravel()[0]) if ea is not None \
            and ea.size == 1 else None
        if isinstance(output, StructArray) and output.data \
                and output.data[0]:
            d = dict(output.data[0][0])
            if ef in (-2.0, -3.0, -10.0):
                d["primalfeasibility"] = empty()
                d["dualfeasibility"] = empty()
                d["dualitygap"] = empty()
                lam = empty()
            else:
                xa = num_arr(x)
                parsed = parse_problem(a)
                meas = None
                if xa is not None and xa.size and parsed:
                    meas = feasibility(parsed, xa.ravel(), lam)
                if meas is not None:
                    primal, dual, gap = meas
                else:
                    cv = num_arr(d.get("constrviolation"))
                    fo = num_arr(d.get("firstorderopt"))
                    primal = float(cv.ravel()[0]) \
                        if cv is not None and cv.size == 1 else 0.0
                    dual = float(fo.ravel()[0]) \
                        if fo is not None and fo.size == 1 else 0.0
                    gap = primal + dual
                d.setdefault("primalfeasibility",
                             scalar_arr(primal))
                d.setdefault("dualfeasibility", scalar_arr(dual))
                d.setdefault("dualitygap", scalar_arr(gap))
            d.setdefault("linearsolver", "augmented")
            output = StructArray(list(d), [[d]])
        elif ef in (-2.0, -3.0, -10.0):
            lam = empty()
        return outs(requested, [x, fval, eflag, output, lam])

    def install_patches():
        if getattr(_mr, "_compat_opt1147r_installed", False):
            return
        _mr._compat_opt1147r_installed = True
        Interp = _mr.Interpreter
        orig_call_named = Interp.call_named
        _ORIG["call_named"] = orig_call_named

        def call_named(self, name, args, requested=1):
            if name == "coneprog" \
                    and name not in self.functions \
                    and name not in self.classes \
                    and self._find_nested(name) is None \
                    and self._find_plain_cached(name) is None:
                out = h_coneprog(self, list(args), requested)
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    install_patches()
    return {}
