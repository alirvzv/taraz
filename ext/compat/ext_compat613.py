# -*- coding: utf-8 -*-
"""گام ۶۱۳ — سازگاری System Identification: نقص‌های D1 تا D7
گام ۶۱۰ (fuzz610-fa.md).

overrideها: class (نام کلاس مستند شیءهای شناسایی سیستم)،
idgrey و nlgreyest و findstates (حل نام فایل مدل از مسیر
جست‌وجو)، idnlhw و nlhw (غیرخطی‌سازهای شبکه‌ای)، merge
(ادغام مدل‌های برآوردشده)، procest (پارامتربندی آغازین
idproc با قیود Free و Minimum و Maximum) و init
(تصادفی‌سازی تازه از جریان rng مفسر). نام‌های تازهٔ ماندهٔ
D5 و سازنده‌های غیرخطی‌ساز شبکه‌ای D3 نیز این‌جا ساخته
می‌شوند. هرجا ورودی در قلمرو گام ۶۱۰ باشد کار عیناً به
نسخهٔ پیشین (ORIG) سپرده می‌شود تا شاهد فازینگ آن گام
دست‌نخورده بماند. باقی‌مانده‌ها در compat613-fa.md ثبت‌اند.
"""
import copy
import math
import re


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    as_array = H["as_array"]
    multi_out = H["multi_out"]
    StructArray = H["StructArray"]
    CellArray = H["CellArray"]
    StringArray = H["StringArray"]

    import mr as _mr

    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t
    CAT = "شناسایی سیستم"
    S = {}

    def override(name, fn, note, arity=None):
        help_text = ORIG_HELP.get(name, name)
        if "مثال:" in help_text:
            head, tail = help_text.split("مثال:", 1)
            help_text = (head.rstrip() + "\nگام ۶۱۳: " + note +
                         "\nمثال:" + tail)
        else:
            help_text = help_text + "\nگام ۶۱۳: " + note
        S[name] = (fn, help_text,
                   ORIG_ARITY.get(name, (-1, 1))
                   if arity is None else arity,
                   ORIG_CAT.get(name, CAT))

    def new(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, CAT)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def call_orig(name, it, args, nout=1):
        it._nout_stack.append(max(nout, 1))
        try:
            out = ORIG[name](it, list(args))
        finally:
            it._nout_stack.pop()
        if nout <= 1:
            return out
        return list(out)

    def delegate(name, it, args):
        stack = getattr(it, "_nout_stack", None)
        n = stack[-1] if stack else 1
        if n <= 1:
            return call_orig(name, it, args, 1)
        return multi_out(it, call_orig(name, it, args, n))

    def struct(d):
        return StructArray(list(d.keys()), [[dict(d)]])

    def is_empty(v):
        return isinstance(v, np.ndarray) and v.size == 0

    def mat(name, v, what="ورودی", finite=True):
        if text_of(v) is not None or isinstance(
                v, (CellArray, StructArray, StringArray)):
            err(name, f"{what} ماتریس عددی حقیقی است")
        try:
            a = np.asarray(as_array(v), dtype=float)
        except Exception:
            err(name, f"{what} ماتریس عددی حقیقی است")
        if a.ndim == 0:
            a = a.reshape(1, 1)
        if a.ndim != 2 or (finite
                           and not np.all(np.isfinite(a))):
            err(name, f"{what} ماتریس عددی حقیقی متناهی است")
        return a

    def scalar(name, v, what="ورودی"):
        a = mat(name, v, what)
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        return float(a.ravel()[0])

    def cell_items(v):
        if isinstance(v, CellArray):
            return [x for row in v.data for x in row]
        return None

    def nv_pairs(name, args, allowed):
        out = {}
        if len(args) % 2:
            err(name, "جفت‌های نام-مقدار لازم است")
        for i in range(0, len(args), 2):
            k = text_of(args[i])
            if k is None:
                err(name, "نام گزینه رشته است")
            match = [x for x in allowed
                     if x.lower() == k.lower()]
            if not match:
                err(name, f"گزینهٔ ناشناخته {k}")
            out[match[0]] = args[i + 1]
        return out

    def type_of(v):
        if isinstance(v, StructArray) and v.shape == (1, 1):
            return v.data[0][0].get("Type")
        return None

    def fields(name, v, *types):
        if type_of(v) not in types:
            err(name, "شیء " + " یا ".join(types) + " لازم است")
        return v.data[0][0]

    def fnum(d, key, default=0.0):
        if key not in d:
            return default
        return float(np.asarray(d[key], dtype=float).ravel()[0])

    def parse_data(name, v):
        d = fields(name, v, "iddata")
        y = mat(name, d["y"], "OutputData")
        u = mat(name, d["u"], "InputData") \
            if not is_empty(d.get("u", np.zeros((0, 0)))) \
            else np.zeros((len(y), 0))
        if len(u) != len(y):
            err(name, "طول ورودی و خروجی برابر است")
        return d, y, u, fnum(d, "Ts", 1.0)

    def param_struct(values, names=None, fixed=None,
                     minimum=None, maximum=None):
        vals = np.asarray(values, dtype=float).ravel()
        n = len(vals)
        if names is None:
            names = [f"p{i + 1}" for i in range(n)]
        return struct({
            "Value": vals.reshape(-1, 1),
            "Name": CellArray([[str(x) for x in names]]),
            "Fixed": (np.zeros((n, 1)) if fixed is None
                      else np.asarray(fixed, float)
                      .ravel().reshape(-1, 1)),
            "Minimum": (np.full((n, 1), -np.inf)
                        if minimum is None
                        else np.asarray(minimum, float)
                        .ravel().reshape(-1, 1)),
            "Maximum": (np.full((n, 1), np.inf)
                        if maximum is None
                        else np.asarray(maximum, float)
                        .ravel().reshape(-1, 1))})

    def parse_params(name, v, what="Parameters"):
        if isinstance(v, StructArray):
            if v.shape == (1, 1) and "Value" in v.data[0][0]:
                d = v.data[0][0]
                vals = mat(name, d["Value"], what).ravel()
                names = cell_items(d["Name"]) \
                    if "Name" in d else None
                fixed = mat(name, d["Fixed"], what).ravel() \
                    if "Fixed" in d else None
                return vals, names, fixed
            vals, names, fixed = [], [], []
            for row in v.data:
                for d in row:
                    vals.append(scalar(name, d["Value"], what))
                    names.append(str(d.get("Name", "")))
                    fixed.append(fnum(d, "Fixed", 0.0))
            return np.array(vals), names, np.array(fixed)
        items = cell_items(v)
        if items is not None:
            vals = [scalar(name, x, what) for x in items]
            return np.array(vals), None, None
        return mat(name, v, what).ravel(), None, None

    def least_squares(resid, x0, bounds=None):
        from scipy.optimize import least_squares as ls
        x0 = np.asarray(x0, dtype=float)
        if len(x0) == 0:
            r = resid(x0)
            return x0, float(r @ r)
        lo = np.full(len(x0), -np.inf)
        hi = np.full(len(x0), np.inf)
        if bounds is not None:
            lo, hi = bounds
            x0 = np.where(np.isfinite(lo),
                          np.maximum(x0, lo + 1e-12), x0)
            x0 = np.where(np.isfinite(hi),
                          np.minimum(x0, hi - 1e-12), x0)
        res = ls(resid, x0, bounds=(lo, hi), method="trf",
                 xtol=1e-14, ftol=1e-14, gtol=1e-14,
                 max_nfev=4000)
        return res.x, float(res.fun @ res.fun)

    # ---------- D1: class of SysID objects ----------
    SYSID_TYPES = {
        "iddata", "idpoly", "idss", "idtf", "idfrd", "idproc",
        "idgrey", "idnlgrey", "idnlhw", "idnlarx", "idpar",
        "idUnitGain", "idSaturation", "idDeadZone",
        "idPiecewiseLinear", "idWaveletNetwork",
        "idSigmoidNetwork", "idGaussianProcess",
        "idTreePartition", "idCustomNetwork"}

    def b_class(it, a):
        if len(a) == 1:
            t = type_of(a[0])
            if t in SYSID_TYPES or (isinstance(t, str)
                                    and t.endswith("Options")):
                return t
        return delegate("class", it, a)

    override("class", b_class,
             "class شیءهای شناسایی سیستم و مجموعه‌گزینه‌ها نام "
             "کلاس مستند را می‌دهد؛ دیگر ورودی‌ها رفتار پیشین.")

    # ---------- D2: model file by name ----------
    def resolve_model_fcn(it, name, fname):
        """Function handle for an .m model file on the search
        path (current folder first, then addpath order)."""
        base = fname[:-2] if fname.lower().endswith(".m") \
            else fname
        if not re.fullmatch(r"[A-Za-z]\w*(\.[A-Za-z]\w*)*",
                            base):
            err(name, f"نام فایل مدل معتبر نیست: {fname}")
        if not it._ensure_qualified(base):
            err(name, f"فایل مدل {base}.m در مسیر جست‌وجو نیست")
        return _mr.FunctionHandle(name=base)

    def with_resolved_fcn(it, name, sysv):
        d = dict(sysv.data[0][0])
        if text_of(d.get("OdeFcn")) is not None:
            d["OdeFcn"] = resolve_model_fcn(
                it, name, text_of(d["OdeFcn"]))
            return struct(d)
        return sysv

    def b_idgrey(it, a):
        if a and text_of(a[0]) is not None:
            a = [resolve_model_fcn(it, "idgrey",
                                   text_of(a[0]))] + list(a[1:])
        return delegate("idgrey", it, a)

    override("idgrey", b_idgrey,
             "odefun با نام فایل مدل روی مسیر جست‌وجو حل "
             "می‌شود؛ handle رفتار پیشین.")

    def b_nlgreyest(it, a):
        if len(a) >= 2 and type_of(a[1]) == "idnlgrey":
            a = [a[0], with_resolved_fcn(it, "nlgreyest", a[1])] \
                + list(a[2:])
        return delegate("nlgreyest", it, a)

    override("nlgreyest", b_nlgreyest,
             "مدل idnlgrey با نام فایل (FileName) از مسیر "
             "جست‌وجو اجرا می‌شود؛ handle رفتار پیشین.")

    def b_findstates(it, a):
        if a and type_of(a[0]) in ("idnlgrey", "idgrey"):
            a = [with_resolved_fcn(it, "findstates", a[0])] \
                + list(a[1:])
        return delegate("findstates", it, a)

    override("findstates", b_findstates,
             "مدل خاکستری با نام فایل از مسیر جست‌وجو حل "
             "می‌شود و findstatesOptions پذیرفته است.")

    # ---------- D3: network nonlinearities ----------
    NET_ALIASES = {
        "waveletnetwork": "idWaveletNetwork",
        "idwaveletnetwork": "idWaveletNetwork",
        "wavenet": "idWaveletNetwork",
        "sigmoidnetwork": "idSigmoidNetwork",
        "idsigmoidnetwork": "idSigmoidNetwork",
        "sigmoidnet": "idSigmoidNetwork",
        "gaussianprocess": "idGaussianProcess",
        "idgaussianprocess": "idGaussianProcess",
        "treepartition": "idTreePartition",
        "idtreepartition": "idTreePartition",
        "customnetwork": "idCustomNetwork",
        "idcustomnetwork": "idCustomNetwork",
    }
    PLAIN_ALIASES = {
        "": "idUnitGain", "unitgain": "idUnitGain",
        "idunitgain": "idUnitGain",
        "saturation": "idSaturation",
        "idsaturation": "idSaturation",
        "deadzone": "idDeadZone", "iddeadzone": "idDeadZone",
        "piecewiselinear": "idPiecewiseLinear",
        "idpiecewiselinear": "idPiecewiseLinear",
        "pwlinear": "idPiecewiseLinear",
    }

    def net_spec(kind, units=10, centers=None, weights=None,
                 fcn=None):
        d = {"Type": kind,
             "NumberOfUnits": np.array([[float(units)]]),
             "Centers": (np.zeros((0, 0)) if centers is None
                         else np.asarray(centers, float)
                         .reshape(1, -1)),
             "Weights": (np.zeros((0, 0)) if weights is None
                         else np.asarray(weights, float)
                         .reshape(1, -1)),
             "LinearCoefficient": np.array([[1.0]]),
             "Offset": np.array([[0.0]])}
        if fcn is not None:
            d["Function"] = fcn
        return struct(d)

    def is_network(v):
        t = text_of(v)
        if t is not None:
            return t.strip().lower() in NET_ALIASES
        return type_of(v) in NET_ALIASES.values()

    def nl_spec613(name, v):
        if v is None or is_empty(v):
            return struct({"Type": "idUnitGain"})
        t = text_of(v)
        if t is not None:
            key = t.strip().lower()
            if key in NET_ALIASES:
                return net_spec(NET_ALIASES[key])
            if key not in PLAIN_ALIASES:
                err(name, f"غیرخطی‌ساز ناشناخته {t}")
            kind = PLAIN_ALIASES[key]
            if kind == "idSaturation":
                return struct({"Type": kind,
                               "LinearInterval":
                               np.array([[-1.0, 1.0]])})
            if kind == "idDeadZone":
                return struct({"Type": kind,
                               "ZeroInterval":
                               np.array([[-1.0, 1.0]])})
            if kind == "idPiecewiseLinear":
                return struct({"Type": kind,
                               "BreakPoints":
                               np.array([[-1.0, 0.0, 1.0]]),
                               "Values":
                               np.array([[-1.0, 0.0, 1.0]])})
            return struct({"Type": kind})
        if isinstance(v, StructArray) and v.shape == (1, 1):
            d = dict(v.data[0][0])
            kind = d.get("Type")
            if kind in NET_ALIASES.values():
                base = net_spec(kind).data[0][0]
                base.update(d)
                return struct(base)
            kind2 = PLAIN_ALIASES.get(
                str(kind).strip().lower())
            if kind2 is None:
                err(name, "ساختار غیرخطی‌ساز Type معتبر می‌خواهد")
            d["Type"] = kind2
            return struct(d)
        err(name, "غیرخطی‌ساز رشته یا ساختار یا [] است")

    def basis(kind, z):
        z = np.asarray(z, float)
        if kind == "idSigmoidNetwork":
            return 1.0 / (1.0 + np.exp(-np.clip(z, -60, 60)))
        if kind == "idWaveletNetwork":
            return (1.0 - z ** 2) * np.exp(-0.5 * z ** 2)
        if kind == "idGaussianProcess":
            return np.exp(-0.5 * z ** 2)
        if kind == "idTreePartition":
            return (np.abs(z) <= 0.5).astype(float)
        err("nlhw", f"غیرخطی‌ساز {kind} اجرا نمی‌شود")

    def net_centers(spec_d, x):
        c = np.asarray(spec_d.get("Centers", np.zeros((0, 0))),
                       float).ravel()
        if len(c):
            return c
        units = int(fnum(spec_d, "NumberOfUnits", 10))
        lo, hi = np.quantile(x, [0.02, 0.98])
        if hi <= lo:
            lo, hi = float(np.min(x)), float(np.max(x))
        if hi <= lo:
            hi = lo + 1.0
        return np.linspace(lo, hi, units)

    def net_design(kind, x, centers):
        x = np.asarray(x, float).ravel()
        if len(centers) > 1:
            h = float(np.median(np.diff(np.sort(centers))))
        else:
            h = 1.0
        h = h if h > 0 else 1.0
        z = (x[:, None] - centers[None, :]) / h
        return basis(kind, z)

    def net_params0(spec_d, centers):
        """Parameters [linear, weights..., offset] of the spec,
        identity-fitted when weights are not yet estimated."""
        w = np.asarray(spec_d.get("Weights", np.zeros((0, 0))),
                       float).ravel()
        if len(w) == len(centers):
            return np.r_[fnum(spec_d, "LinearCoefficient", 1.0),
                         w, fnum(spec_d, "Offset", 0.0)]
        grid = np.linspace(centers[0] - 1.0, centers[-1] + 1.0,
                           200)
        phi = np.c_[grid,
                    net_design(spec_d["Type"], grid, centers),
                    np.ones(len(grid))]
        sol, *_ = np.linalg.lstsq(phi, grid, rcond=None)
        return sol

    def nl_apply613(it, spec, x, params=None, centers=None):
        d = spec.data[0][0]
        kind = d["Type"]
        x = np.asarray(x, float).ravel()
        if kind == "idUnitGain":
            return x
        if kind == "idSaturation":
            lo, hi = (params if params is not None else
                      np.asarray(d["LinearInterval"],
                                 float).ravel())
            return np.clip(x, min(lo, hi), max(lo, hi))
        if kind == "idDeadZone":
            lo, hi = (params if params is not None else
                      np.asarray(d["ZeroInterval"],
                                 float).ravel())
            lo, hi = min(lo, hi), max(lo, hi)
            return np.where(x < lo, x - lo,
                            np.where(x > hi, x - hi, 0.0))
        if kind == "idPiecewiseLinear":
            bp = np.asarray(d["BreakPoints"], float).ravel()
            vals = (params if params is not None else
                    np.asarray(d["Values"], float).ravel())
            return np.interp(x, bp, vals)
        if kind == "idCustomNetwork":
            fcn = d.get("Function")
            if fcn is None:
                err("nlhw", "idCustomNetwork تابع می‌خواهد")
            out = it.call_handle(
                fcn, [x.reshape(1, -1)], 1)
            return np.asarray(as_array(out), float).ravel()
        if kind in NET_ALIASES.values():
            if centers is None:
                centers = net_centers(d, x)
            if params is None:
                params = net_params0(d, centers)
            phi = net_design(kind, x, centers)
            return params[0] * x + phi @ params[1:-1] \
                + params[-1]
        err("nlhw", f"غیرخطی‌ساز {kind} اجرا نمی‌شود")

    def nl_count613(spec, centers=None):
        d = spec.data[0][0]
        kind = d["Type"]
        if kind in ("idSaturation", "idDeadZone"):
            return 2
        if kind == "idPiecewiseLinear":
            return len(np.asarray(d["Values"], float).ravel())
        if kind in NET_ALIASES.values() \
                and kind != "idCustomNetwork":
            n = len(centers) if centers is not None else \
                int(fnum(d, "NumberOfUnits", 10))
            return n + 2
        return 0

    def make_idnlhw(it, name, a):
        if not a:
            err(name, "sys = idnlhw([nb nf nk],InputNL,OutputNL)")
        orders = mat(name, a[0], "Orders").ravel()
        if len(orders) != 3 or np.any(orders < 0) \
                or np.any(orders != np.round(orders)) \
                or orders[0] < 1:
            err(name, "Orders بردار [nb nf nk] با nb>=1 است")
        nb, nf, nk = (int(x) for x in orders)
        rest = list(a[1:])
        in_nl = out_nl = None
        for slot in ("in", "out"):
            if rest and text_of(rest[0]) not in \
                    ("B", "F", "Ts", "Name"):
                if slot == "in":
                    in_nl = rest.pop(0)
                else:
                    out_nl = rest.pop(0)
        opts = nv_pairs(name, rest, ["B", "F", "Ts", "Name"])

        def bf(key, default):
            if key not in opts:
                return default
            v = opts[key]
            items = cell_items(v)
            if items:
                v = items[0]
            return mat(name, v, key).ravel()
        B = bf("B", np.zeros(nb))
        F = bf("F", np.r_[1.0, np.zeros(nf)])
        if len(B) != nb or len(F) != nf + 1 or F[0] == 0:
            err(name, "طول B برابر nb و F برابر nf+1 با F(1)~=0")
        ts = scalar(name, opts["Ts"], "Ts") if "Ts" in opts \
            else 1.0
        if ts <= 0:
            err(name, "idnlhw گسسته است؛ Ts مثبت")
        return struct({
            "Type": "idnlhw",
            "Orders": np.array([[nb, nf, nk]], float),
            "B": CellArray([[B.reshape(1, -1)]]),
            "F": CellArray([[F.reshape(1, -1)]]),
            "InputNonlinearity": nl_spec613(name, in_nl),
            "OutputNonlinearity": nl_spec613(name, out_nl),
            "Ts": np.array([[ts]]),
            "NoiseVariance": np.array([[1.0]]),
            "Name": text_of(opts.get("Name")) or ""})

    def b_idnlhw(it, a):
        rest = list(a[1:])
        slots = []
        for _ in range(2):
            if rest and text_of(rest[0]) not in \
                    ("B", "F", "Ts", "Name"):
                slots.append(rest.pop(0))
        if any(is_network(v) for v in slots):
            return make_idnlhw(it, "idnlhw", a)
        return delegate("idnlhw", it, a)

    override("idnlhw", b_idnlhw,
             "غیرخطی‌سازهای شبکه‌ای idWaveletNetwork و "
             "idSigmoidNetwork و idGaussianProcess و "
             "idTreePartition و idCustomNetwork پذیرفته‌اند؛ "
             "بقیه رفتار پیشین.")

    def hw_sim613(it, d, theta, u, centers_in, centers_out):
        nb, nf, nk = (int(x) for x in
                      np.asarray(d["Orders"], float).ravel())
        B = theta[:nb]
        F = np.r_[1.0, theta[nb:nb + nf]]
        rest = theta[nb + nf:]
        nin = nl_count613(d["InputNonlinearity"], centers_in)
        in_p = rest[:nin] if nin else None
        out_p = rest[nin:] if len(rest) > nin else None
        w = nl_apply613(it, d["InputNonlinearity"],
                        u.ravel(), in_p, centers_in)
        x = np.zeros(len(w))
        for k in range(len(w)):
            acc = 0.0
            for j in range(nb):
                src = k - nk - j
                if src >= 0:
                    acc += B[j] * w[src]
            for j in range(1, nf + 1):
                if k - j >= 0:
                    acc -= F[j] * x[k - j]
            x[k] = acc
        return nl_apply613(it, d["OutputNonlinearity"], x,
                           out_p, centers_out)

    def nl_theta0(it, d, y, u, centers_in, centers_out):
        nb, nf, nk = (int(x) for x in
                      np.asarray(d["Orders"], float).ravel())
        B0 = np.asarray(cell_items(d["B"])[0], float).ravel()
        F0 = np.asarray(cell_items(d["F"])[0], float).ravel()
        in_spec = d["InputNonlinearity"].data[0][0]
        out_spec = d["OutputNonlinearity"].data[0][0]
        if not np.any(B0):
            w = nl_apply613(it, d["InputNonlinearity"],
                            u.ravel(), None, centers_in)
            rows, rhs = [], []
            for k in range(len(y)):
                row = [w[k - nk - j] if k - nk - j >= 0 else 0.0
                       for j in range(nb)] + \
                    [-y[k - j, 0] if k - j >= 0 else 0.0
                     for j in range(1, nf + 1)]
                rows.append(row)
                rhs.append(y[k, 0])
            sol, *_ = np.linalg.lstsq(np.array(rows),
                                      np.array(rhs),
                                      rcond=None)
            B0, F0 = sol[:nb], np.r_[1.0, sol[nb:]]
        theta0 = list(B0) + list(F0[1:])
        for spec_d, centers in ((in_spec, centers_in),
                                (out_spec, centers_out)):
            kind = spec_d["Type"]
            if kind in ("idSaturation", "idDeadZone"):
                key = "LinearInterval" if kind == \
                    "idSaturation" else "ZeroInterval"
                theta0 += list(np.asarray(spec_d[key],
                                          float).ravel())
            elif kind == "idPiecewiseLinear":
                theta0 += list(np.asarray(spec_d["Values"],
                                          float).ravel())
            elif kind in NET_ALIASES.values() \
                    and kind != "idCustomNetwork":
                theta0 += list(net_params0(spec_d, centers))
        return np.array(theta0, float)

    def estimate_nlhw(it, a):
        name = "nlhw"
        _dd, y, u, ts_data = parse_data(name, a[0])
        if y.shape[1] != 1 or u.shape[1] != 1:
            err(name, "nlhw این‌جا SISO است")
        rest = list(a[2:])
        if type_of(a[1]) == "idnlhw":
            sys0 = a[1]
            # re-spec through 613 so network specs normalize
            d0 = sys0.data[0][0]
            sys0 = make_idnlhw(it, name, [
                d0["Orders"], d0["InputNonlinearity"],
                d0["OutputNonlinearity"],
                "B", cell_items(d0["B"])[0],
                "F", cell_items(d0["F"])[0],
                "Ts", fnum(d0, "Ts", ts_data)])
        else:
            def _is_nl(v):
                return text_of(v) is not None or type_of(v) in \
                    SYSID_TYPES
            in_nl = rest.pop(0) if rest and _is_nl(rest[0]) \
                else None
            out_nl = rest.pop(0) if rest and _is_nl(rest[0]) \
                else None
            sys0 = make_idnlhw(it, name,
                               [a[1], in_nl, out_nl,
                                "Ts", ts_data])
        d = dict(sys0.data[0][0])
        nb, nf, nk = (int(x) for x in
                      np.asarray(d["Orders"], float).ravel())
        centers_in = net_centers(
            d["InputNonlinearity"].data[0][0], u.ravel()) \
            if d["InputNonlinearity"].data[0][0]["Type"] \
            in NET_ALIASES.values() else None
        centers_out = net_centers(
            d["OutputNonlinearity"].data[0][0], y.ravel()) \
            if d["OutputNonlinearity"].data[0][0]["Type"] \
            in NET_ALIASES.values() else None
        theta0 = nl_theta0(it, d, y, u, centers_in, centers_out)

        def resid(theta):
            try:
                yh = hw_sim613(it, d, theta, u,
                               centers_in, centers_out)
            except Exception:
                return np.full(len(y), 1e6)
            if not np.all(np.isfinite(yh)):
                return np.full(len(y), 1e6)
            return y.ravel() - yh

        best = None
        for scale in (1.0, 0.5):
            th, cost = least_squares(resid, theta0 * scale)
            if best is None or cost < best[1]:
                best = (th, cost)
        theta, cost = best
        d["B"] = CellArray([[theta[:nb].reshape(1, -1)]])
        d["F"] = CellArray(
            [[np.r_[1.0, theta[nb:nb + nf]].reshape(1, -1)]])
        pos = nb + nf
        for field, centers in (
                ("InputNonlinearity", centers_in),
                ("OutputNonlinearity", centers_out)):
            sd = dict(d[field].data[0][0])
            cnt = nl_count613(d[field], centers)
            if cnt:
                vals = theta[pos:pos + cnt]
                pos += cnt
                if sd["Type"] == "idSaturation":
                    sd["LinearInterval"] = np.sort(
                        vals).reshape(1, -1)
                elif sd["Type"] == "idDeadZone":
                    sd["ZeroInterval"] = np.sort(
                        vals).reshape(1, -1)
                elif sd["Type"] == "idPiecewiseLinear":
                    sd["Values"] = vals.reshape(1, -1)
                else:
                    sd["Centers"] = np.asarray(
                        centers, float).reshape(1, -1)
                    sd["LinearCoefficient"] = np.array(
                        [[vals[0]]])
                    sd["Weights"] = vals[1:-1].reshape(1, -1)
                    sd["Offset"] = np.array([[vals[-1]]])
                d[field] = struct(sd)
        d["NoiseVariance"] = np.array([[cost / len(y)]])
        return struct(d)

    def b_nlhw(it, a):
        if len(a) >= 2:
            if type_of(a[1]) == "idnlhw":
                d = a[1].data[0][0]
                if is_network(d.get("InputNonlinearity")) \
                        or is_network(
                            d.get("OutputNonlinearity")):
                    return estimate_nlhw(it, a)
            elif any(is_network(v) for v in a[2:4]):
                return estimate_nlhw(it, a)
        return delegate("nlhw", it, a)

    override("nlhw", b_nlhw,
             "برآورد با غیرخطی‌ساز شبکه‌ای (پایهٔ موجک/سیگموید/"
             "گاوسی/درختی با مرکزهای ثابت از داده و وزن‌های "
             "برآوردشونده)؛ بقیه رفتار پیشین.")

    def net_ctor(kind):
        def fn(it, a):
            units, centers, weights, fcn = 10, None, None, None
            rest = list(a)
            if rest and text_of(rest[0]) is None \
                    and not isinstance(rest[0], StructArray) \
                    and kind == "idCustomNetwork":
                fcn = rest.pop(0)
            opts = nv_pairs(kind, rest,
                            ["NumberOfUnits", "Centers",
                             "Weights", "Function"])
            if "NumberOfUnits" in opts:
                units = int(scalar(kind, opts["NumberOfUnits"],
                                   "NumberOfUnits"))
                if units < 1:
                    err(kind, "NumberOfUnits مثبت است")
            if "Centers" in opts:
                centers = mat(kind, opts["Centers"],
                              "Centers").ravel()
                units = len(centers)
            if "Weights" in opts:
                weights = mat(kind, opts["Weights"],
                              "Weights").ravel()
            if "Function" in opts:
                fcn = opts["Function"]
            if kind == "idCustomNetwork" and fcn is None:
                err(kind, "idCustomNetwork(fcn) تابع می‌خواهد")
            return net_spec(kind, units, centers, weights, fcn)
        return fn

    for _kind in ("idWaveletNetwork", "idSigmoidNetwork",
                  "idGaussianProcess", "idTreePartition",
                  "idCustomNetwork"):
        new(_kind, net_ctor(_kind),
            f"nl = {_kind}('NumberOfUnits',10)\n"
            "غیرخطی‌ساز شبکه‌ای هامرشتاین-وینر/ARX غیرخطی؛ "
            "مرکزها هنگام برآورد از داده نشانده می‌شوند.\n"
            f"مثال: m=idnlhw([1 1 1],'{_kind}',[]);"
            " s=m.Orders(1)"
            if _kind != "idCustomNetwork" else
            "nl = idCustomNetwork(@(x) tanh(x))\n"
            "غیرخطی‌ساز سفارشی هامرشتاین-وینر با تابع کاربر.\n"
            "مثال: m=idnlhw([1 1 1],"
            "idCustomNetwork(@(x) tanh(x)),[]); s=m.Orders(1)",
            (0, 1) if _kind != "idCustomNetwork" else (-1, 1))

    # ---------- D4: merge of estimated models ----------
    MERGE_TYPES = ("idtf", "idpoly", "idss", "idproc",
                   "idgrey", "idnlgrey", "idnlhw", "idnlarx")

    def merge_weights(dicts):
        nv = np.array([fnum(d, "NoiseVariance", np.nan)
                       for d in dicts])
        if np.all(np.isfinite(nv)) and np.all(nv > 0):
            w = 1.0 / nv
        else:
            w = np.ones(len(dicts))
        return w / w.sum()

    def merge_value(name, vals, w):
        first = vals[0]
        if isinstance(first, np.ndarray) \
                and first.dtype != object:
            arrs = [np.asarray(v, float) for v in vals]
            if any(x.shape != arrs[0].shape for x in arrs):
                err(name, "ابعاد پارامتر مدل‌ها برابر است")
            if np.all(np.isfinite(np.concatenate(
                    [x.ravel() for x in arrs]))):
                return sum(wi * x for wi, x in zip(w, arrs))
            return first.copy()
        if isinstance(first, CellArray):
            items = [cell_items(v) for v in vals]
            if any(len(x) != len(items[0]) for x in items):
                err(name, "ابعاد سلول مدل‌ها برابر است")
            return CellArray([[
                merge_value(name, [x[j] for x in items], w)
                for j in range(len(items[0]))]])
        if isinstance(first, StructArray) \
                and first.shape == (1, 1):
            dicts = [v.data[0][0] for v in vals]
            out = {}
            for k in dicts[0]:
                if k in ("Type", "Name", "FileName",
                         "FunctionType", "Structure"):
                    out[k] = dicts[0][k]
                elif all(k in d for d in dicts):
                    out[k] = merge_value(
                        name, [d[k] for d in dicts], w)
                else:
                    out[k] = dicts[0][k]
            return struct(out)
        return first

    def b_merge(it, a):
        name = "merge"
        if a and type_of(a[0]) in MERGE_TYPES:
            if len(a) < 2:
                err(name, "merge(sys1,sys2,...) دست‌کم دو مدل")
            types = [type_of(v) for v in a]
            if len(set(types)) != 1:
                err(name, "مدل‌های ادغام هم‌نوع هستند")
            dicts = [v.data[0][0] for v in a]
            for key in ("Ts", "Structure", "Orders", "Order"):
                if key in dicts[0]:
                    ref = dicts[0][key]
                    for d in dicts[1:]:
                        cur = d.get(key)
                        same = (cur == ref) if isinstance(
                            ref, str) else (
                            isinstance(cur, np.ndarray)
                            and np.array_equal(
                                np.asarray(cur, float),
                                np.asarray(ref, float)))
                        if not same:
                            err(name, f"{key} مدل‌ها برابر است")
            w = merge_weights(dicts)
            out = {}
            for k in dicts[0]:
                if k in ("Type", "Name", "Structure", "Ts",
                         "Orders", "Order", "FileName",
                         "FunctionType", "OdeFcn", "ExtraArgs",
                         "Integrator"):
                    out[k] = dicts[0][k]
                elif k == "NoiseVariance":
                    out[k] = np.array([[1.0 / np.sum(
                        1.0 / np.array(
                            [fnum(d, k, np.nan)
                             for d in dicts]))]]) \
                        if np.all(np.isfinite(
                            [fnum(d, k, np.nan)
                             for d in dicts])) and np.all(
                            np.array([fnum(d, k, np.nan)
                                      for d in dicts]) > 0) \
                        else dicts[0][k]
                elif all(k in d for d in dicts):
                    out[k] = merge_value(
                        name, [d[k] for d in dicts], w)
                else:
                    out[k] = dicts[0][k]
            return struct(out)
        return delegate("merge", it, a)

    override("merge", b_merge,
             "ادغام مدل‌های برآوردشدهٔ هم‌نوع با میانگین "
             "وزن‌دار پارامترها (وزن وارون NoiseVariance)؛ "
             "ادغام iddata رفتار پیشین.")

    # ---------- D6: procest from idproc ----------
    PROC_RE = re.compile(r"^P([0-3])([ZDU I]*)$")

    def proc_names(structure):
        m = PROC_RE.match(structure)
        k, flags = int(m.group(1)), m.group(2).replace(" ", "")
        names = ["Kp"]
        if "U" in flags:
            names += ["Tw", "Zeta"] + \
                [f"Tp{j + 1}" for j in range(k - 2)]
        else:
            names += [f"Tp{j + 1}" for j in range(k)]
        if "Z" in flags:
            names.append("Tz")
        if "D" in flags:
            names.append("Td")
        return k, flags, names

    def proc_tf_coeffs(structure, vals):
        """Numerator/denominator polynomials in s (descending)
        and delay, for the process structure."""
        k, flags, names = proc_names(structure)
        p = dict(zip(names, vals))
        den = np.array([1.0])
        if "U" in flags:
            den = np.convolve(
                den, [p["Tw"] ** 2, 2 * p["Zeta"] * p["Tw"], 1])
            for j in range(k - 2):
                den = np.convolve(den, [p[f"Tp{j + 1}"], 1])
        else:
            for j in range(k):
                den = np.convolve(den, [p[f"Tp{j + 1}"], 1])
        if "I" in flags:
            den = np.convolve(den, [1.0, 0.0])
        num = np.array([p["Kp"]])
        if "Z" in flags:
            num = np.convolve(num, [p["Tz"], 1.0])
        td = p.get("Td", 0.0)
        return num, den, td

    def proc_sim(structure, vals, u, ts):
        num, den, td = proc_tf_coeffs(structure, vals)
        n = len(den) - 1
        if n == 0:
            # static gain with delay only
            ud = delayed_input(u, td, ts)
            return (num[-1] / den[-1]) * ud
        # controllable canonical form, RK4 substeps, ZOH input
        # with exact delay lookup
        a = den / den[0]
        b = np.zeros(n + 1)
        b[n + 1 - len(num):] = num / den[0]
        A = np.zeros((n, n))
        A[0] = -a[1:]
        if n > 1:
            A[1:, :-1] = np.eye(n - 1)
        B = np.zeros(n)
        B[0] = 1.0
        C = b[1:] - b[0] * a[1:]
        D = b[0]
        x = np.zeros(n)
        ys = np.zeros(len(u))
        sub = 20
        h = ts / sub
        for k in range(len(u)):
            uk = delayed_at(u, k * ts - td, ts)
            ys[k] = C @ x + D * uk
            for s in range(sub):
                t0 = k * ts + s * h

                def f(xx, tt):
                    return A @ xx + B * delayed_at(
                        u, tt - td, ts)
                k1 = f(x, t0)
                k2 = f(x + h / 2 * k1, t0 + h / 2)
                k3 = f(x + h / 2 * k2, t0 + h / 2)
                k4 = f(x + h * k3, t0 + h)
                x = x + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        return ys

    def delayed_at(u, t, ts):
        if t < 0:
            return 0.0
        idx = int(math.floor(t / ts + 1e-12))
        if idx >= len(u):
            return float(u[-1]) if len(u) else 0.0
        return float(u[idx])

    def delayed_input(u, td, ts):
        return np.array([delayed_at(u, k * ts - td, ts)
                         for k in range(len(u))])

    def proc_constraint(d, pname, suffix, default):
        # flat field KpFree / Structure struct subfield
        key = pname + suffix
        if key in d:
            return fnum(d, key, default)
        st = d.get("Structure")
        if isinstance(st, StructArray) and st.shape == (1, 1):
            sub = st.data[0][0].get(pname)
            if isinstance(sub, StructArray) \
                    and sub.shape == (1, 1):
                return fnum(sub.data[0][0], suffix, default)
        return default

    def estimate_procest(it, a):
        name = "procest"
        _dd, y, u, ts = parse_data(name, a[0])
        if y.shape[1] != 1 or u.shape[1] != 1:
            err(name, "procest این‌جا SISO است")
        if ts <= 0:
            err(name, "دادهٔ زمان‌دامنه با Ts مثبت لازم است")
        init_d = dict(fields(name, a[1], "idproc"))
        structure = init_d.get("Structure")
        if isinstance(structure, StructArray):
            structure = structure.data[0][0].get("Type", "")
        if not isinstance(structure, str) \
                or not PROC_RE.match(structure):
            err(name, "Structure مدل idproc معتبر نیست")
        _k, flags, names = proc_names(structure)
        vals0 = np.array([fnum(init_d, n, np.nan)
                          for n in names])
        free = np.array([proc_constraint(
            init_d, n, "Free", 1.0) != 0 for n in names])
        lo = np.array([proc_constraint(
            init_d, n, "Minimum", -np.inf) for n in names])
        hi = np.array([proc_constraint(
            init_d, n, "Maximum", np.inf) for n in names])
        defaults = {"Kp": 1.0, "Tp1": 1.0, "Tp2": 0.5,
                    "Tp3": 0.25, "Tw": 1.0, "Zeta": 0.7,
                    "Tz": 0.5, "Td": 0.0}
        base = np.where(np.isfinite(vals0), vals0,
                        [defaults[n] for n in names])
        # time constants and delay stay positive when free
        for i, n in enumerate(names):
            if n.startswith(("Tp", "Tw", "Td")) \
                    and not np.isfinite(lo[i]):
                lo[i] = 0.0
        idx = np.where(free)[0]

        def resid(theta):
            vals = base.copy()
            vals[idx] = theta
            try:
                yh = proc_sim(structure, vals, u.ravel(), ts)
            except Exception:
                return np.full(len(y), 1e6)
            if not np.all(np.isfinite(yh)):
                return np.full(len(y), 1e6)
            return y.ravel() - yh

        best = None
        for scale in (1.0, 0.3, 3.0):
            start = base[idx].copy()
            start = np.where(start == 0, 0.1, start * scale) \
                if scale != 1.0 else start
            th, cost = least_squares(
                resid, start, (lo[idx], hi[idx]))
            if best is None or cost < best[1]:
                best = (th, cost)
        theta, cost = best
        vals = base.copy()
        vals[idx] = theta
        out = {"Type": "idproc", "Structure": structure,
               "Ts": np.array([[0.0]]),
               "NoiseVariance": np.array(
                   [[cost / max(len(y), 1)]]),
               "Integrator": np.array(
                   [[1.0 if "I" in flags else 0.0]]),
               "Name": init_d.get("Name", "")}
        for n, v in zip(names, vals):
            out[n] = np.array([[float(v)]])
        return struct(out)

    def b_procest(it, a):
        if len(a) >= 2 and type_of(a[1]) == "idproc":
            return estimate_procest(it, a)
        return delegate("procest", it, a)

    override("procest", b_procest,
             "پارامتربندی آغازین idproc با مقادیر آغازین و "
             "قیود Free و Minimum و Maximum هر پارامتر؛ صورت "
             "رشتهٔ ساختار رفتار پیشین.")

    # ---------- D7: init from the interpreter rng stream ----
    def model_param_vector(name, d):
        t = d.get("Type")
        if t in ("idgrey", "idnlgrey"):
            vals, names, _f = parse_params(name, d["Parameters"])
            return vals, names
        if t == "idproc":
            _k, _fl, names = proc_names(d["Structure"])
            return np.array([fnum(d, n, np.nan)
                             for n in names]), names
        if t == "idnlhw":
            B = np.asarray(cell_items(d["B"])[0], float).ravel()
            F = np.asarray(cell_items(d["F"])[0], float).ravel()
            return np.r_[B, F[1:]], None
        if t == "idss":
            return np.r_[
                np.asarray(d["A"], float).ravel(order="F"),
                np.asarray(d["B"], float).ravel(order="F"),
                np.asarray(d["C"], float).ravel(order="F"),
                np.asarray(d["D"], float).ravel(order="F")], None
        if t == "idpoly":
            return np.r_[[np.asarray(d[k], float).ravel()
                          for k in ("A", "B", "C", "D", "F")]], \
                None
        if t == "idtf":
            return np.r_[np.asarray(d["Numerator"],
                                    float).ravel(),
                         np.asarray(d["Denominator"],
                                    float).ravel()], None
        err(name, "مدل شناسایی سیستم لازم است")

    def set_model_params(name, d, vals):
        d = dict(d)
        t = d.get("Type")
        if t in ("idgrey", "idnlgrey"):
            _v, names, fixed = parse_params(name, d["Parameters"])
            pd = d["Parameters"].data[0][0]
            d["Parameters"] = param_struct(
                vals, names, fixed,
                np.asarray(pd["Minimum"], float).ravel(),
                np.asarray(pd["Maximum"], float).ravel())
        elif t == "idproc":
            _k, _fl, names = proc_names(d["Structure"])
            for n, v in zip(names, vals):
                d[n] = np.array([[float(v)]])
        elif t == "idnlhw":
            nb, nf, _nk = (int(x) for x in
                           np.asarray(d["Orders"],
                                      float).ravel())
            d["B"] = CellArray([[vals[:nb].reshape(1, -1)]])
            d["F"] = CellArray(
                [[np.r_[1.0, vals[nb:nb + nf]].reshape(1, -1)]])
        elif t == "idss":
            pos = 0
            for k in ("A", "B", "C", "D"):
                shape = np.asarray(d[k], float).shape
                cnt = int(np.prod(shape))
                d[k] = vals[pos:pos + cnt].reshape(
                    shape, order="F")
                pos += cnt
        elif t == "idpoly":
            pos = 0
            for k in ("A", "B", "C", "D", "F"):
                shape = np.asarray(d[k], float).shape
                cnt = int(np.prod(shape))
                d[k] = vals[pos:pos + cnt].reshape(shape)
                pos += cnt
        elif t == "idtf":
            n1 = np.asarray(d["Numerator"], float).size
            d["Numerator"] = vals[:n1].reshape(1, -1)
            d["Denominator"] = vals[n1:].reshape(1, -1)
        else:
            err(name, "مدل شناسایی سیستم لازم است")
        return d

    def b_init(it, a):
        name = "init"
        if not a or type_of(a[0]) not in (
                "idgrey", "idnlgrey", "idproc", "idnlhw",
                "idss", "idpoly", "idtf"):
            return delegate("init", it, a)
        d = a[0].data[0][0]
        vals, _names = model_param_vector(name, d)
        if len(a) == 1:
            base = np.where(np.isfinite(vals), vals, 1.0)
            new = base + it._rng.standard_normal(len(vals)) * \
                np.maximum(np.abs(base), 1.0) * 0.1
        else:
            R = mat(name, a[1], "R").ravel()
            pars = mat(name, a[2], "pars").ravel() \
                if len(a) > 2 else vals
            if len(R) == 1:
                R = np.full(len(vals), R[0])
            if len(R) != len(vals) or len(pars) != len(vals):
                err(name, "R و pars هم‌طول پارامترها هستند")
            if np.all(R == 0):
                return delegate("init", it, a)
            if np.any(R < 0):
                err(name, "R واریانس نامنفی است")
            new = pars + it._rng.standard_normal(len(vals)) * \
                np.sqrt(R)
        return struct(set_model_params(name, d, new))

    override("init", b_init,
             "تصادفی‌سازی از جریان rng مفسر: فراخوانی‌های پیاپی "
             "تازه‌اند و rng(seed) بازتولیدپذیرشان می‌کند؛ "
             "R صفر رفتار پیشین.")

    # ---------- D5: documented remainder ----------
    SEARCH_OPTIONS = {
        "MaxIterations": np.array([[20.0]]),
        "Tolerance": np.array([[1e-5]]),
        "AutoInitThreshold": np.array([[1.05]])}
    OPTION_SPECS613 = {
        "findstatesOptions": {
            "InitialState": "auto", "Display": "off",
            "SearchMethod": "auto"},
        "compareOptions": {
            "InitialCondition": "auto",
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
        "predictOptions": {
            "InitialCondition": "auto",
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
        "residOptions": {
            "InitialCondition": "auto",
            "MaxLag": np.array([[25.0]]),
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
        "simOptions": {
            "InitialCondition": "auto",
            "AddNoise": np.array([[0.0]]),
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
        "armaxOptions": {
            "InitialCondition": "auto", "Focus": "prediction",
            "Display": "off", "SearchMethod": "auto",
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
        "ssregestOptions": {
            "InitialState": "auto", "Display": "off",
            "Focus": "prediction",
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
        "nlarxOptions": {
            "InitialCondition": "auto", "Focus": "prediction",
            "Display": "off", "SearchMethod": "auto",
            "InputOffset": np.zeros((0, 0)),
            "OutputOffset": np.zeros((0, 0))},
    }

    def options_fn613(opt_name):
        def fn(it, a):
            spec = copy.deepcopy(OPTION_SPECS613[opt_name])
            if "SearchMethod" in spec:
                spec["SearchOptions"] = struct(
                    copy.deepcopy(SEARCH_OPTIONS))
            if opt_name == "armaxOptions":
                spec["Regularization"] = struct({
                    "Lambda": np.array([[0.0]]),
                    "R": np.zeros((0, 0))})
            allowed = list(spec.keys())
            opts = nv_pairs(opt_name, a, allowed)
            for k, v in opts.items():
                cur = spec[k]
                if isinstance(cur, str):
                    t = text_of(v)
                    if t is None and k in (
                            "InitialCondition", "InitialState"):
                        spec[k] = v
                    elif t is None:
                        err(opt_name, f"{k} رشته است")
                    else:
                        spec[k] = t
                elif isinstance(cur, StructArray):
                    if not isinstance(v, StructArray):
                        err(opt_name, f"{k} ساختار است")
                    spec[k] = v
                else:
                    spec[k] = mat(opt_name, v, k, finite=False)
            if spec.get("Focus") not in (None, "prediction",
                                         "simulation"):
                err(opt_name, "Focus prediction یا simulation")
            if spec.get("Display") not in (None, "off", "on"):
                err(opt_name, "Display off یا on")
            if spec.get("SearchMethod") not in (
                    None, "auto", "lm", "gn", "gna", "grad",
                    "lsqnonlin", "fmincon"):
                err(opt_name, "SearchMethod ناشناخته")
            d = {"Type": opt_name}
            d.update(spec)
            return struct(d)
        return fn

    for _opt in OPTION_SPECS613:
        new(_opt, options_fn613(_opt),
            f"opt = {_opt}(Name,Value)\n"
            "مجموعه‌گزینهٔ متناظر شناسایی سیستم.\n"
            f"مثال: o={_opt}; s=1", (0, 1))

    def b_idpar(it, a):
        name = "idpar"
        vals = np.zeros(0)
        rest = list(a)
        if rest and text_of(rest[0]) is None:
            v = rest.pop(0)
            if type_of(v) == "idpar":
                return v
            vals = mat(name, v, "Value").ravel()
        opts = nv_pairs(name, rest,
                        ["Value", "Name", "Fixed", "Minimum",
                         "Maximum", "Unit"])
        if "Value" in opts:
            vals = mat(name, opts["Value"], "Value").ravel()
        n = len(vals)
        names = None
        if "Name" in opts:
            items = cell_items(opts["Name"])
            names = [str(x) for x in items] if items else \
                [text_of(opts["Name"]) or ""]

        def vec(key, default):
            if key not in opts:
                return np.full(n, default)
            arr = mat(name, opts[key], key,
                      finite=False).ravel()
            if len(arr) == 1:
                arr = np.full(n, arr[0])
            if len(arr) != n:
                err(name, f"{key} هم‌طول Value است")
            return arr
        d = param_struct(vals, names, vec("Fixed", 0.0),
                         vec("Minimum", -np.inf),
                         vec("Maximum", np.inf)).data[0][0]
        out = {"Type": "idpar"}
        out.update(d)
        out["Unit"] = text_of(opts.get("Unit")) or ""
        return struct(out)

    new("idpar", b_idpar,
        "p = idpar(value,'Name',names,'Fixed',fixed)\n"
        "شیء پارامتر با Value و Name و Fixed و Minimum و "
        "Maximum.\n"
        "مثال: p=idpar([0.5;1]); s=p.Value(2)")

    def initial_states_of(name, d):
        t = d.get("Type")
        if t in ("idgrey", "idnlgrey"):
            return d["InitialStates"]
        if t == "idss":
            x0 = np.asarray(d.get("X0", np.zeros((0, 1))),
                            float).ravel()
            return param_struct(
                x0, [f"x{i + 1}" for i in range(len(x0))],
                fixed=np.ones(len(x0)))
        if "InitialStates" in d:
            return d["InitialStates"]
        err(name, "مدل حالت آغازین ندارد")

    def b_getinit(it, a):
        if len(a) != 1:
            err("getinit", "x0 = getinit(sys)")
        d = fields("getinit", a[0], "idgrey", "idnlgrey",
                   "idss", "idnlhw", "idnlarx", "idpoly",
                   "idtf", "idproc")
        return initial_states_of("getinit", d)

    new("getinit", b_getinit,
        "x0 = getinit(sys)\n"
        "حالت‌های آغازین مدل با Value و Fixed.\n"
        "مثال: s=getinit(idnlgrey(@(t,x,u,p) deal(-p*x+u,x),"
        "[1 1 1],[0.5],[2],0)).Value")

    def b_setinit(it, a):
        name = "setinit"
        if len(a) < 2:
            err(name, "sys = setinit(sys,x0)")
        d = dict(fields(name, a[0], "idgrey", "idnlgrey",
                        "idss", "idnlhw", "idnlarx", "idpoly",
                        "idtf", "idproc"))
        cur = initial_states_of(name, d) \
            if d.get("Type") in ("idgrey", "idnlgrey", "idss") \
            else param_struct(np.zeros(0))
        vals, _n, fixed = parse_params(name, cur,
                                       "InitialStates")
        if text_of(a[1]) is not None:
            opts = nv_pairs(name, a[1:],
                            ["Value", "Fixed", "Minimum",
                             "Maximum"])
            if "Value" in opts:
                vals = mat(name, opts["Value"],
                           "Value").ravel()
            if "Fixed" in opts:
                fixed = mat(name, opts["Fixed"],
                            "Fixed").ravel()
        elif type_of(a[1]) == "idpar":
            vals, _n, fixed = parse_params(name, a[1],
                                           "InitialStates")
        else:
            vals = mat(name, a[1], "Value").ravel()
        if d.get("Type") == "idss":
            if len(vals) != len(np.asarray(d["X0"]).ravel()):
                err(name, "x0 هم‌طول حالت‌هاست")
            d["X0"] = vals.reshape(-1, 1)
        d["InitialStates"] = param_struct(
            vals, [f"x{i + 1}" for i in range(len(vals))],
            fixed=fixed)
        return struct(d)

    new("setinit", b_setinit,
        "sys = setinit(sys,x0) | setinit(sys,'Fixed',fixed)\n"
        "نشاندن حالت‌های آغازین و پرچم Fixed آن‌ها.\n"
        "مثال: m=setinit(idnlgrey(@(t,x,u,p) deal(-p*x+u,x),"
        "[1 1 1],[0.5],[0],0),[2]); s=getinit(m).Value")

    # ---------- idnlarx / nlarx ----------
    def nlarx_orders(name, v):
        if type_of(v) == "idnlarx":
            return tuple(int(x) for x in np.asarray(
                v.data[0][0]["Orders"], float).ravel())
        if type_of(v) in ("idpoly", "idtf", "idss", "idproc"):
            d = v.data[0][0]
            if type_of(v) == "idpoly":
                na = len(np.asarray(d["A"]).ravel()) - 1
                B = np.asarray(d["B"], float).ravel()
            elif type_of(v) == "idtf":
                na = len(np.asarray(
                    d["Denominator"]).ravel()) - 1
                B = np.asarray(d["Numerator"], float).ravel()
            else:
                err(name, "مدل خطی idpoly یا idtf لازم است")
            nk = 0
            while len(B) > 1 and B[0] == 0:
                B = B[1:]
                nk += 1
            return na, len(B), nk
        orders = mat(name, v, "Orders").ravel()
        if len(orders) != 3 or np.any(orders < 0) \
                or np.any(orders != np.round(orders)) \
                or orders[0] + orders[1] < 1:
            err(name, "Orders بردار [na nb nk] است")
        return tuple(int(x) for x in orders)

    def make_idnlarx(name, orders, out_spec, ts=1.0):
        na, nb, nk = orders
        return struct({
            "Type": "idnlarx",
            "Orders": np.array([[na, nb, nk]], float),
            "OutputFunction": out_spec,
            "LinearWeights": np.zeros((0, 0)),
            "Weights": np.zeros((0, 0)),
            "Centers": np.zeros((0, 0)),
            "Offset": np.array([[0.0]]),
            "Ts": np.array([[float(ts)]]),
            "NoiseVariance": np.array([[1.0]]),
            "Name": ""})

    def b_idnlarx(it, a):
        name = "idnlarx"
        if not a:
            err(name, "sys = idnlarx([na nb nk],output_fcn)")
        orders = nlarx_orders(name, a[0])
        rest = list(a[1:])
        out_spec = net_spec("idWaveletNetwork")
        if rest and text_of(rest[0]) not in ("Ts", "Name"):
            out_spec = nl_spec613(name, rest.pop(0))
        opts = nv_pairs(name, rest, ["Ts", "Name"])
        ts = scalar(name, opts["Ts"], "Ts") \
            if "Ts" in opts else 1.0
        if ts <= 0:
            err(name, "idnlarx گسسته است؛ Ts مثبت")
        m = make_idnlarx(name, orders, out_spec, ts)
        if "Name" in opts:
            d = dict(m.data[0][0])
            d["Name"] = text_of(opts["Name"]) or ""
            m = struct(d)
        return m

    new("idnlarx", b_idnlarx,
        "sys = idnlarx([na nb nk],output_fcn)\n"
        "مدل ARX غیرخطی؛ تابع خروجی پیش‌فرض idWaveletNetwork "
        "است.\n"
        "مثال: m=idnlarx([2 2 1]); s=m.Orders(1)")

    def regressors(y, u, na, nb, nk):
        n = len(y)
        start = max(na, nk + nb - 1 if nb else 0)
        rows, rhs, idx = [], [], []
        for k in range(start, n):
            row = [y[k - j] for j in range(1, na + 1)] + \
                [u[k - nk - j] for j in range(nb)]
            rows.append(row)
            rhs.append(y[k])
            idx.append(k)
        return np.array(rows), np.array(rhs), np.array(idx)

    def b_nlarx(it, a):
        name = "nlarx"
        if len(a) < 2:
            err(name, "sys = nlarx(data,[na nb nk],output_fcn)")
        _dd, y, u, ts = parse_data(name, a[0])
        if y.shape[1] != 1 or u.shape[1] != 1:
            err(name, "nlarx این‌جا SISO است")
        orders = nlarx_orders(name, a[1])
        rest = list(a[2:])
        if type_of(a[1]) == "idnlarx":
            out_spec = a[1].data[0][0]["OutputFunction"]
        else:
            out_spec = net_spec("idWaveletNetwork")
        if rest and (text_of(rest[0]) is not None
                     or type_of(rest[0]) in SYSID_TYPES):
            out_spec = nl_spec613(name, rest.pop(0))
        na, nb, nk = orders
        R, rhs, _idx = regressors(y.ravel(), u.ravel(),
                                  na, nb, nk)
        if len(rhs) < R.shape[1] + 2:
            err(name, "داده برای رگرسورها کافی نیست")
        spec_d = out_spec.data[0][0]
        kind = spec_d["Type"]
        centers = np.zeros((0, R.shape[1]))
        if kind in NET_ALIASES.values() \
                and kind != "idCustomNetwork":
            units = int(fnum(spec_d, "NumberOfUnits", 10))
            # deterministic farthest-point centers for coverage
            mu = R.mean(axis=0)
            pick = [int(np.argmin(np.sum((R - mu) ** 2,
                                         axis=1)))]
            dmin = np.sum((R - R[pick[0]]) ** 2, axis=1)
            while len(pick) < min(units, len(R)):
                nxt = int(np.argmax(dmin))
                pick.append(nxt)
                dmin = np.minimum(
                    dmin, np.sum((R - R[nxt]) ** 2, axis=1))
            centers = R[pick]
            scale = np.std(R, axis=0)
            scale = np.where(scale > 0, scale, 1.0)
            z = (R[:, None, :] - centers[None, :, :]) / scale
            dist = np.sqrt(np.mean(z ** 2, axis=2))
            phi_net = basis(kind, dist)
            phi = np.c_[R, phi_net, np.ones(len(R))]
        elif kind == "idCustomNetwork":
            err(name, "nlarx با idCustomNetwork این‌جا نیست")
        else:
            phi = np.c_[R, np.ones(len(R))]
        lam = 1e-10 * max(1.0, float(np.mean(phi ** 2)))
        sol = np.linalg.solve(
            phi.T @ phi + lam * np.eye(phi.shape[1]),
            phi.T @ rhs)
        resid = rhs - phi @ sol
        d = dict(make_idnlarx(name, orders, out_spec,
                              ts).data[0][0])
        d["LinearWeights"] = sol[:R.shape[1]].reshape(1, -1)
        if len(centers):
            d["Weights"] = sol[R.shape[1]:-1].reshape(1, -1)
            d["Centers"] = centers
            d["Scales"] = scale.reshape(1, -1)
        d["Offset"] = np.array([[sol[-1]]])
        d["NoiseVariance"] = np.array(
            [[float(resid @ resid) / len(rhs)]])
        return struct(d)

    new("nlarx", b_nlarx,
        "sys = nlarx(data,[na nb nk],output_fcn,opt)\n"
        "برآورد ARX غیرخطی؛ تابع خروجی پیش‌فرض "
        "idWaveletNetwork و برآورد خطی‌درپارامتر روی پایهٔ "
        "ثابت است.\n"
        "مثال: z=iddata([0;0.5;0.75;0.875;0.9375;0.96875;"
        "0.984375;0.9921875],ones(8,1),1);"
        " m=nlarx(z,[1 1 1]); s=m.Orders(1)")

    # ---------- ssregest / absorbDelay / compreal ----------
    def b_ssregest(it, a):
        name = "ssregest"
        if len(a) < 2:
            err(name, "sys = ssregest(data,nx)")
        _dd, y, u, ts = parse_data(name, a[0])
        if y.shape[1] != 1 or u.shape[1] != 1:
            err(name, "ssregest این‌جا SISO است")
        nx = int(scalar(name, a[1], "nx"))
        if nx < 1:
            err(name, "nx مثبت است")
        rest = list(a[2:])
        if rest and str(type_of(rest[0])).endswith("Options"):
            rest.pop(0)
        opts = nv_pairs(name, rest, ["Ts", "InputDelay"])
        nk = int(scalar(name, opts["InputDelay"],
                        "InputDelay")) \
            if "InputDelay" in opts else 1
        # regularized high-order ARX (decaying ridge kernel),
        # then ERA realization of its impulse response
        na = nb = min(max(12, 4 * nx),
                      max(2, (len(y) - 2) // 2))
        R, rhs, _idx = regressors(y.ravel(), u.ravel(),
                                  na, nb, nk)
        if len(rhs) < 3:
            err(name, "داده برای ssregest کافی نیست")
        decay = np.exp(-0.15 * np.arange(na + nb))
        lam = 1e-6 * len(rhs) * max(
            1.0, float(np.mean(rhs ** 2)))
        sol = np.linalg.solve(
            R.T @ R + lam * np.diag(1.0 / np.maximum(
                decay, 1e-12)),
            R.T @ rhs)
        ar, br = sol[:na], sol[na:]
        horizon = max(60, 10 * nx)
        g = np.zeros(horizon)
        for k in range(horizon):
            acc = br[k - nk] if nk <= k < nk + nb else 0.0
            for j in range(na):
                if k - j - 1 >= 0:
                    acc += ar[j] * g[k - j - 1]
            g[k] = acc
        m = (horizon - 2) // 2
        H0 = np.array([[g[i + j + 1] for j in range(m)]
                       for i in range(m)])
        H1 = np.array([[g[i + j + 2] for j in range(m)]
                       for i in range(m)])
        U, sv, Vt = np.linalg.svd(H0, full_matrices=False)
        nx_eff = min(nx, int(np.sum(sv > 1e-12 * sv[0])))
        if nx_eff < 1:
            err(name, "پاسخ ضربه برای تحقق کافی نیست")
        sq = np.sqrt(sv[:nx_eff])
        A = np.diag(1 / sq) @ U[:, :nx_eff].T @ H1 \
            @ Vt[:nx_eff].T @ np.diag(1 / sq)
        # ERA: B from first column of V, C from first row of U
        B = (np.diag(sq) @ Vt[:nx_eff, 0]).reshape(-1, 1)
        C = (U[0, :nx_eff] * sq).reshape(1, -1)
        # simulate for noise variance / x0 by least squares
        n = len(y)
        base = np.zeros(n)
        cols = []
        x = np.zeros(nx_eff)
        states = []
        for k in range(n):
            states.append(x.copy())
            base[k] = (C @ x)[0] + g[0] * u[k, 0]
            x = A @ x + B.ravel() * u[k, 0]
        Phi = np.array(states) @ C.T
        x0, *_ = np.linalg.lstsq(Phi, y.ravel() - base,
                                 rcond=None)
        resid = y.ravel() - base - Phi @ x0
        out_ts = scalar(name, opts["Ts"], "Ts") \
            if "Ts" in opts else ts
        return struct({
            "Type": "idss", "A": A, "B": B, "C": C,
            "D": np.array([[g[0]]]),
            "K": np.zeros((nx_eff, 1)),
            "X0": x0.reshape(-1, 1),
            "Ts": np.array([[out_ts]]),
            "NoiseVariance": np.array(
                [[float(resid @ resid) / n]])})

    new("ssregest", b_ssregest,
        "sys = ssregest(data,nx,opt)\n"
        "برآورد فضای حالت با ARX مرتبه‌بالای منظم‌شده و تحقق "
        "ERA پاسخ ضربه؛ گسستهٔ پیش‌فرض.\n"
        "مثال: z=iddata([0;0.5;0.75;0.875;0.9375],"
        "ones(5,1),1); m=ssregest(z,1); s=size(m.A,1)")

    def b_absorb_delay(it, a):
        name = "absorbDelay"
        if len(a) != 1:
            err(name, "sys = absorbDelay(sys)")
        t = type_of(a[0])
        d = dict(fields(name, a[0], "idtf", "idpoly", "idss"))
        delay = int(round(fnum(d, "InputDelay", 0.0)))
        if delay < 0:
            err(name, "InputDelay نامنفی است")
        if t == "idtf":
            num = np.asarray(d["Numerator"], float).ravel()
            d["Numerator"] = np.r_[np.zeros(delay),
                                   num].reshape(1, -1)
            d["InputDelay"] = np.array([[0.0]])
        elif t == "idpoly":
            B = np.asarray(d["B"], float).ravel()
            d["B"] = np.r_[np.zeros(delay), B].reshape(1, -1)
            if "InputDelay" in d:
                d["InputDelay"] = np.array([[0.0]])
        else:
            A = np.asarray(d["A"], float)
            B = np.asarray(d["B"], float)
            C = np.asarray(d["C"], float)
            D = np.asarray(d["D"], float)
            nx, nu = B.shape
            ny = C.shape[0]
            if delay:
                if nu != 1 or ny != 1:
                    err(name, "absorbDelay فضای حالت این‌جا "
                              "SISO است")
                n2 = nx + delay
                A2 = np.zeros((n2, n2))
                A2[:nx, :nx] = A
                A2[:nx, nx + delay - 1] = B.ravel()
                for j in range(delay - 1):
                    A2[nx + j + 1, nx + j] = 1.0
                B2 = np.zeros((n2, 1))
                B2[nx, 0] = 1.0
                C2 = np.zeros((1, n2))
                C2[0, :nx] = C.ravel()
                C2[0, nx + delay - 1] += D[0, 0]
                d.update({"A": A2, "B": B2, "C": C2,
                          "D": np.zeros((1, 1)),
                          "K": np.zeros((n2, 1)),
                          "X0": np.zeros((n2, 1))})
            if "InputDelay" in d:
                d["InputDelay"] = np.array([[0.0]])
        return struct(d)

    new("absorbDelay", b_absorb_delay,
        "sys = absorbDelay(sys)\n"
        "جذب تأخیر ورودی در صورت کسر یا حالت‌های افزوده؛ "
        "InputDelay صفر می‌شود.\n"
        "مثال: m=idtf([1],[1 -0.5],1); m.InputDelay=2;"
        " s=absorbDelay(m).Numerator(3)")

    def ss_matrices(name, v):
        t = type_of(v)
        d = v.data[0][0] if isinstance(v, StructArray) \
            and v.shape == (1, 1) else {}
        if t in ("idss", "idgrey"):
            return (np.asarray(d["A"], float),
                    np.asarray(d["B"], float),
                    np.asarray(d["C"], float),
                    np.asarray(d["D"], float),
                    fnum(d, "Ts", 0.0), t, d)
        if t in ("idtf", "idpoly"):
            if t == "idtf":
                num = np.asarray(d["Numerator"], float).ravel()
                den = np.asarray(d["Denominator"],
                                 float).ravel()
            else:
                num = np.asarray(d["B"], float).ravel()
                den = np.convolve(
                    np.asarray(d["A"], float).ravel(),
                    np.asarray(d["F"], float).ravel())
            num = num / den[0]
            den = den / den[0]
            n = len(den) - 1
            b = np.zeros(n + 1)
            b[:min(len(num), n + 1)] = num[:n + 1]
            A = np.zeros((n, n))
            if n:
                A[0] = -den[1:]
                if n > 1:
                    A[1:, :-1] = np.eye(n - 1)
            B = np.zeros((n, 1))
            if n:
                B[0, 0] = 1.0
            C = (b[1:] - b[0] * den[1:]).reshape(1, -1) \
                if n else np.zeros((1, 0))
            return A, B, C, np.array([[b[0]]]), \
                fnum(d, "Ts", 0.0), t, d
        err(name, "مدل idss یا idtf یا idpoly یا idgrey لازم است")

    def b_compreal(it, a):
        name = "compreal"
        if not a:
            err(name, "csys = compreal(sys) یا compreal(sys,'o')")
        kind = "c"
        if len(a) > 1:
            kind = (text_of(a[1]) or "").strip().lower()
            if kind in ("controllable", "c"):
                kind = "c"
            elif kind in ("observable", "o"):
                kind = "o"
            else:
                err(name, "type یکی از 'c' و 'o' است")
        A, B, C, D, ts, _t, _d = ss_matrices(name, a[0])
        n = A.shape[0]
        if B.shape[1] != 1:
            err(name, "compreal این‌جا تک‌ورودی است")
        if n == 0:
            err(name, "compreal مرتبهٔ مثبت می‌خواهد")
        # char poly s^n + a1 s^(n-1) + ... + an by the
        # Faddeeva-LeVerrier recursion (exact for small n)
        coeff = np.zeros(n + 1)
        coeff[0] = 1.0
        Mk = np.zeros((n, n))
        for k in range(1, n + 1):
            Mk = A @ (Mk + coeff[k - 1] * np.eye(n))
            coeff[k] = -np.trace(Mk) / k
        markov = np.array([
            float(np.asarray(C @ np.linalg.matrix_power(A, j) @ B).ravel()[0])
            for j in range(n)])
        if kind == "c":
            # rightmost column carries the char poly
            Ac = np.zeros((n, n))
            if n > 1:
                Ac[1:, :-1] = np.eye(n - 1)
            Ac[:, -1] = -coeff[1:][::-1]
            Bc = np.zeros((n, 1))
            Bc[0, 0] = 1.0
            ctrb_c = np.hstack([
                np.linalg.matrix_power(Ac, j) @ Bc
                for j in range(n)])
            Cc = np.linalg.solve(ctrb_c.T, markov).reshape(1, -1)
            ctrb_a = np.hstack([
                np.linalg.matrix_power(A, j) @ B
                for j in range(n)])
            if np.linalg.matrix_rank(ctrb_a) < n:
                err(name, "سیستم از ورودی نخست کنترل‌پذیر نیست")
            T_out = ctrb_a @ np.linalg.inv(ctrb_c)
        else:
            # last row carries the char poly
            Ac = np.zeros((n, n))
            if n > 1:
                Ac[:-1, 1:] = np.eye(n - 1)
            Ac[-1, :] = -coeff[1:][::-1]
            Cc = np.zeros((1, n))
            Cc[0, -1] = 1.0
            obsv_o = np.vstack([
                Cc @ np.linalg.matrix_power(Ac, j)
                for j in range(n)])
            Bc = np.linalg.solve(obsv_o, markov).reshape(-1, 1)
            obsv_a = np.vstack([
                C @ np.linalg.matrix_power(A, j)
                for j in range(n)])
            if np.linalg.matrix_rank(obsv_a) < n:
                err(name, "سیستم مشاهده‌پذیر نیست")
            T_out = np.linalg.inv(obsv_o) @ obsv_a
        out = struct({
            "Type": "idss", "A": Ac, "B": Bc, "C": Cc,
            "D": D, "K": np.zeros((n, C.shape[0])),
            "X0": np.zeros((n, 1)),
            "Ts": np.array([[ts]]),
            "NoiseVariance": np.array([[1.0]])})
        stack = getattr(it, "_nout_stack", None)
        if stack and stack[-1] > 1:
            return multi_out(it, [out, T_out])
        return out

    new("compreal", b_compreal,
        "[csys,T] = compreal(sys) | compreal(sys,'o')\n"
        "تحقق همراه کنترل‌پذیر (پیش‌فرض) یا مشاهده‌پذیر؛ "
        "چندجمله‌ای مشخصه در ستون راست یا سطر آخر A است.\n"
        "مثال: m=compreal(idss([0 1;-2 -3],[0;1],[1 0],0));"
        " s=m.A(1,2)", (-1, 2))

    # ---------- idplot / identpref ----------
    def b_idplot(it, a):
        name = "idplot"
        if not a:
            err(name, "idplot(data) یا idplot(data,sys)")
        _dd, y, u, ts = parse_data(name, a[0])
        t = np.arange(len(y)) * ts
        series = [y[:, j] for j in range(y.shape[1])]
        labels = [f"y{j + 1}" for j in range(y.shape[1])]
        if len(a) > 1 and type_of(a[1]) is not None:
            labels.append("model")
        # ASCII plot through the existing plot builtin
        try:
            call_orig("plot", it,
                      [t.reshape(1, -1)] +
                      [s.reshape(1, -1) for s in series], 1)
        except Exception:
            pass
        return struct({
            "Type": "idplot",
            "Time": t.reshape(-1, 1),
            "OutputData": y, "InputData": u,
            "Ts": np.array([[ts]]),
            "Channels": CellArray([[labels]])})

    new("idplot", b_idplot,
        "h = idplot(data) | idplot(data,sys)\n"
        "نمودار دادهٔ شناسایی (خروجی برحسب زمان) و ساختار "
        "دادهٔ رسم‌شده.\n"
        "مثال: h=idplot(iddata([1;2;3],[1;1;1],0.1));"
        " s=h.Ts")

    PREFS = {"Functionality": "on", "Display": "off",
             "MaxIterations": 20.0}

    def b_identpref(it, a):
        name = "identpref"
        if a:
            opts = nv_pairs(name, a, list(PREFS.keys()))
            for k, v in opts.items():
                if isinstance(PREFS[k], str):
                    t = text_of(v)
                    if t is None:
                        err(name, f"{k} رشته است")
                    PREFS[k] = t
                else:
                    PREFS[k] = scalar(name, v, k)
        return struct({
            "Type": "identpref",
            "Functionality": PREFS["Functionality"],
            "Display": PREFS["Display"],
            "MaxIterations": np.array(
                [[float(PREFS["MaxIterations"])]])})

    new("identpref", b_identpref,
        "p = identpref | identpref('Display','on')\n"
        "ترجیح‌های شناسایی سیستم در این نشست.\n"
        "مثال: p=identpref(); s=strcmp(p.Functionality,'on')",
        (0, 1))

    return S
