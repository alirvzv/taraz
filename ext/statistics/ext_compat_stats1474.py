# -*- coding: utf-8 -*-
# Gholam: این فایل صورت عمومی سه خانوادهٔ noncentral را می‌بندد.
# جدول Supported Distributions متلب برای Noncentral chi-square و
# Noncentral F و Noncentral t شیء توزیع نمی‌دهد (—) ولی صورت
# عمومی pdf/cdf/icdf/random را مستند می‌کند؛ پس makedist برایشان
# ساخته نمی‌شود و فقط صورت عمومی اضافه شد. توابع اختصاصی
# ncx2*/ncf*/nct* از قبل عمیق بودند (پخش، 'upper'، پارامتر
# نامعتبر NaN، stat لبه‌ای) و دست نخوردند.
"""Step 1474 (Lane 2, vertical toolbox depth): generic
pdf/cdf/icdf/random for the three noncentral families
(NoncentralChiSquare, NoncentralF, NoncentralT).

Probe witness before this module (mr.run_source, tree at step
1473): every generic probe errored "distribution not known" --
pdf/cdf/icdf/random for all three names and for the documented
aliases ncx2/ncf/nct and 'Noncentral F'/'Noncentral t'/
'Noncentral Chi-square' (12/12 core probes).  The specific
functions ncx2pdf/ncfpdf/nctpdf kin were already deep
(broadcasting, 'upper', invalid parameters -> NaN, stat edge
cases NaN), so this step only adds the documented generic
forms.  MathWorks Supported Distributions gives these three
families no distribution object, so makedist correctly keeps
erroring for them (and for DiscreteUniform/Hypergeometric,
whose generic forms already work); no object is invented.
Guard: tests/statistics/test_vertical1474.py.

Semantics (MathWorks pdf/cdf/icdf/random generic pages and the
ncx2/ncf/nct specific pages; no MATLAB code copied):
- pdf/cdf/icdf(name,x,params...) with exact parameter counts
  (ncx2: nu,delta; ncf: nu1,nu2,delta; nct: nu,delta), x and
  parameters broadcast against each other like the specific
  functions, cdf(..., 'upper') for the survival function.
- Invalid parameters (nu<=0; delta<0 for ncx2/ncf; nct delta
  any real) and icdf p outside [0,1] give NaN elementwise,
  matching the specific functions and the tree's generic
  convention (pdf('Normal',0,0,-1) is NaN).
- random(name,params...,sz...) with scalar parameters and the
  same size forms as random('Normal',...): no size -> 1x1,
  one size -> square, [m n] or m,n.  Invalid parameters error
  by name, like random('Normal',0,-1,...) in this tree.
- Aliases ncx2/ncf/nct and the spaced/hyphenated long names
  resolve to the same families, as hyge/unid/chi2 already do.

Honest remainder (MATLAB is not on this machine): whether the
generic random accepts array parameters (rejected here, scalar
only, like the tree's other generic random forms), and the
exact error text for wrong parameter counts (tree convention
reused).  johnsrnd is the next named gap in this table
(Johnson system, quantile-based; undefined in tree).
"""


def register(H):
    import math

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]

    import mr as _mr
    ORIG = dict(_mr.BUILTINS)
    HELP = dict(_mr.BUILTIN_HELP)
    ARITY = dict(_mr.BUILTIN_ARITY)
    CATEGORY = {}
    for title, names in _mr._HELP_CATEGORIES:
        for name in names:
            CATEGORY[name] = title

    # Gholam: نام نرمال‌شده (بی فاصله و خط تیره) به خانواده
    FAMILIES = {
        "ncx2": ("NoncentralChiSquare", 2),
        "noncentralchisquare": ("NoncentralChiSquare", 2),
        "ncf": ("NoncentralF", 3),
        "noncentralf": ("NoncentralF", 3),
        "nct": ("NoncentralT", 2),
        "noncentralt": ("NoncentralT", 2),
    }

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def numeric(v):
        if text_of(v) is not None:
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

    def text(v):
        t = v if isinstance(v, str) else text_of(v)
        return str(t).strip() if t is not None else None

    def family_of(v):
        t = text(v)
        if t is None:
            return None
        key = "".join(c for c in t.lower()
                      if c not in " -_")
        return FAMILIES.get(key)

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

    def dist(canon, params):
        # Gholam: پارامترهای پخش‌شده اسکالرند؛ scipy همان
        # مرجع تفاضلی تست نگهبان است ولی ساخت این‌جا مستقل
        # از مسیر توابع اختصاصی درخت است.
        from scipy import stats as st
        if canon == "NoncentralChiSquare":
            return st.ncx2(params[0], params[1])
        if canon == "NoncentralF":
            return st.ncf(params[0], params[1], params[2])
        return st.nct(params[0], params[1])

    def params_valid(canon, params):
        if canon == "NoncentralChiSquare":
            nu, delta = params
            return nu > 0 and delta >= 0
        if canon == "NoncentralF":
            nu1, nu2, delta = params
            return nu1 > 0 and nu2 > 0 and delta >= 0
        nu, delta = params
        return nu > 0 and math.isfinite(delta)

    def eval_generic(name, canon, xq, param_arrays, upper):
        # Gholam: پخش x و پارامترها روی هم؛ هر خانهٔ نامعتبر
        # NaN می‌شود و بقیه حساب می‌شوند.
        try:
            shape = np.broadcast_shapes(
                xq.shape, *[p.shape for p in param_arrays])
        except ValueError:
            err(name, "اندازهٔ x و پارامترها سازگار نیست")
        xs = np.broadcast_to(xq, shape).ravel()
        ps = [np.broadcast_to(p, shape).ravel()
              for p in param_arrays]
        out = np.full(xs.shape, np.nan)
        for i in range(xs.size):
            params = [float(p[i]) for p in ps]
            if not all(math.isfinite(v) for v in params) \
                    or not params_valid(canon, params):
                continue
            d = dist(canon, params)
            xv = float(xs[i])
            if name == "pdf":
                out[i] = d.pdf(xv)
            elif name == "cdf":
                out[i] = d.sf(xv) if upper else d.cdf(xv)
            else:  # icdf
                if 0.0 <= xv <= 1.0:
                    out[i] = d.ppf(xv)
        return out.reshape(shape)

    def h_generic(it, name, args):
        if len(args) < 2:
            return None
        fam = family_of(args[0])
        if fam is None:
            return None
        canon, npar = fam
        if name == "random":
            rest = list(args[1:])
            if len(rest) < npar:
                err(name, f"توزیع {canon} {npar} پارامتر "
                    "می‌خواهد")
            params = []
            for v in rest[:npar]:
                sv = scalar(v)
                if sv is None:
                    err(name, "پارامترها اسکالر باشند")
                params.append(sv)
            if not all(math.isfinite(v) for v in params) \
                    or not params_valid(canon, params):
                err(name, "پارامتر بیرون بازهٔ مجاز است")
            shape = shape_args(rest[npar:], name)
            if 0 in shape:
                return np.empty(shape)
            # Gholam: نمونه از وارون سی‌دی‌اف روی یکنواخت
            # rng خود مفسر؛ لبه‌های ۰ و ۱ بریده می‌شوند تا
            # ppf بی‌نهایت برنگرداند.
            u = it._rng.random(shape)
            u = np.clip(u, 1e-15, 1.0 - 1e-15)
            return dist(canon, params).ppf(u)
        xq = numeric(args[1])
        if xq is None:
            err(name, "x عددی باشد")
        rest = list(args[2:])
        upper = False
        if rest and (text(rest[-1]) or "").lower() == "upper":
            if name != "cdf":
                err(name, f"توزیع {canon} {npar} پارامتر "
                    "می‌خواهد")
            upper = True
            rest = rest[:-1]
        if len(rest) != npar:
            err(name, f"توزیع {canon} {npar} پارامتر می‌خواهد")
        param_arrays = []
        for v in rest:
            va = numeric(v)
            if va is None:
                err(name, "پارامترها عددی باشند")
            param_arrays.append(va)
        return eval_generic(name, canon, xq, param_arrays, upper)

    METHODS = ("pdf", "cdf", "icdf", "random")

    Interp = _mr.Interpreter
    orig_call_named = Interp.call_named

    if not getattr(_mr, "_statistics1474_installed", False):
        _mr._statistics1474_installed = True

        def guarded(self, name):
            return name not in self.env \
                and name not in self.functions \
                and name not in self.classes \
                and self._find_nested(name) is None \
                and self._find_plain_cached(name) is None

        def call_named(self, name, args, requested=1):
            if name in METHODS and guarded(self, name):
                out = h_generic(self, name, list(args))
                if out is not None:
                    return out
            return orig_call_named(self, name, args, requested)

        Interp.call_named = call_named

    def entry(name, fn, note=None):
        help_text = HELP.get(name, name)
        if note:
            help_text = help_text + "\n" + note
        return (fn, help_text, ARITY.get(name, (-1, 1)),
                CATEGORY.get(name, "Statistics"))

    def reg(name):
        def fn(it, a):
            out = h_generic(it, name, list(a))
            if out is not None:
                return out
            return ORIG[name](it, list(a))
        return fn

    notes = {
        "pdf": "صورت عمومی NoncentralChiSquare و NoncentralF "
               "و NoncentralT (و ncx2/ncf/nct) هم کار می‌کند: "
               "pdf('NoncentralF',x,nu1,nu2,delta)",
        "cdf": "صورت عمومی NoncentralChiSquare و NoncentralF "
               "و NoncentralT با 'upper' هم کار می‌کند.",
        "icdf": "صورت عمومی NoncentralChiSquare و NoncentralF "
                "و NoncentralT هم کار می‌کند.",
        "random": "صورت عمومی NoncentralChiSquare و "
                  "NoncentralF و NoncentralT هم کار می‌کند: "
                  "random('NoncentralT',nu,delta,m,n)",
    }
    out = {}
    for name in METHODS:
        if name in ORIG:
            out[name] = entry(name, reg(name), notes.get(name))
    return out
