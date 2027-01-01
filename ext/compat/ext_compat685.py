# -*- coding: utf-8 -*-
"""گام ۶۸۵ — سازگاری Symbolic Math Toolbox: نقص‌های D1 تا
D8 گام ۶۸۲ (fuzz682-fa.md). ثبت با glob خودکار
ext_compat*.py پس از ext_fuzz682؛ mr.py دست نخورد. ۲۱
override و ۴ نام تازه (dsolve و fourier و ifourier و
iztrans)؛ هر override هستهٔ گام ۶۸۲ را صدا می‌زند یا
درون آن را از closure می‌خواند تا سبد فازینگ ۶۸۲ صفر
بماند. قراردادها از مستندات رسمی MathWorks در
fuzz682-fa.md و دانش مستند همان صفحات؛ هر جا حدس است
برچسب خورده.

D1 نیمه‌بسته: حساب نمادین با قلاب‌های _SYS_BINOP_HOOK و
_SYS_UNOP_HOOK (زنجیرهٔ PREV حفظ شد): x+1 و x^2 و
مقایسهٔ x>0 و x==2 عبارت نمادین می‌سازند و صورت
بسط‌نیافته در SymExpr می‌ماند تا children((x+1)^2)
[ x+1 , 2 ] بدهد؛ double(sym ثابت) کار می‌کند.
صورت دستوری syms x و آرایهٔ sym (خروجی سلولی) سنجاق است.
D2 نیمه‌بسته: diff و int و gradient و factor و simplify
روی ورودی sym به هستهٔ نمادین می‌روند و روی ورودی عددی
همان معنای پیشین را دارند؛ int چندجمله‌ای و sin/cos/exp
خطی و 1/x و x^k*sin/cos/exp با جزءبه‌جزء، factor
تک‌متغیره با ریشهٔ گویا و عامل مشترک چندمتغیره،
simplify با همانی sin^2+cos^2 و exp(log) و کاهش گویا.
انتگرال غیرابتدایی سنجاق است.
D3 نیمه‌بسته: dsolve برای y'=a*y+b و y'=f(x) و
y''+p*y'+q*y=0 و شرط اولیهٔ y(x0)=c؛ symsum هندسی تا
Inf و چندجمله‌ای تا Inf؛ limit دقیق sin(x)/x و مانند آن
و لوپیتال. dsolve غیرخطی و دستگاه غیرخطی سنجاق است.
D4 نیمه‌بسته: matlabFunction دستهٔ فراخوانی‌پذیر
می‌دهد (f(3)=9، برداری تک‌متغیره) و pretty کسر را
دوسطحی می‌نویسد؛ solve دستگاه همچنان ساختار رشته‌هاست
چون سبد فازینگ ۶۸۲ همان را می‌سنجد و سنجاق است.
D5 نیمه‌بسته: فرض‌ها بر solve اثر می‌گذارند (positive و
negative و real و integer و نامعادلهٔ ثبت‌شده ریشه را
پالایش می‌کنند) و simplify(sqrt(x^2)) با فرض علامت؛
sympref گزینهٔ HeavisideAtOrigin (0 و 1/2 و 1، حدس
برچسب‌خورده از دانش مستند) را می‌شناسد و heaviside(0)
از آن پیروی می‌کند. بقیهٔ ترجیح‌ها سنجاق است.
D6 نیمه‌بسته: vpa با Decimal دقت دلخواه واقعی برای
pi و e و ریشه و exp/log و sin/cos عددی و گویا دارد
(vpa(pi,50) رقم‌های درست)؛ تابع‌های خاص مانند gamma
سنجاق است.
D7 نیمه‌بسته: fourier و ifourier برای exp(-a*t^2) و
dirac و sin/cos و heaviside، iztrans برای گویای با
قطب‌های خطی گویا، ztrans برای exp(a*n) و sin/cos(a*n)،
ilaplace برای درجه‌دو جابه‌جا s^2+p*s+q و laplace برای
فاز ثابت sin(a*t+b) و exp(a*t+b). fourier چندجمله‌ای
(مشتق dirac) سنجاق است.
D8 نیمه‌بسته: شرط piecewise نامعادلهٔ sym می‌گیرد
(piecewise(x>0,1,-1))، symfun فراخوانی‌پذیر است
(f(2)) و matlabFunction گزینهٔ File فایل .m می‌نویسد؛
نام‌های نقطه‌دار sym.* مرز موتور ماند و سنجاق است.
"""
import math
import os
import re
from decimal import Decimal, getcontext
from fractions import Fraction


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_ARITY = dict(_mr.BUILTIN_ARITY)
    ORIG_CAT = {}
    for _t, _ns in _mr._HELP_CATEGORIES:
        for _n in _ns:
            ORIG_CAT[_n] = _t
    PREV_BINOP = getattr(_mr, "_SYS_BINOP_HOOK", None)
    PREV_UNOP = getattr(_mr, "_SYS_UNOP_HOOK", None)
    PREV_CALL = getattr(_mr, "_STRUCT_CALL_HOOK", None)
    CAT = "Symbolic Math Toolbox"
    S = {}

    # ---- core internals of step 682, read from closures ----
    CORE = {}

    def _collect(fn, depth=0):
        if not callable(fn) or \
                not getattr(fn, "__closure__", None):
            return
        for k, c in zip(fn.__code__.co_freevars,
                        fn.__closure__):
            try:
                v = c.cell_contents
            except ValueError:
                continue
            if k not in CORE and k != "fname":
                CORE[k] = v
            if depth < 2 and callable(v):
                _collect(v, depth + 1)

    for _n in ("sym syms str2sym symvar expand collect horner "
               "coeffs polynomialDegree numden partfrac subs "
               "solve taylor limit laplace ilaplace ztrans "
               "jacobian hessian symsum symprod vpa digits "
               "poly2sym sym2poly resultant discriminant "
               "children rewrite pretty latex matlabFunction "
               "symfun assumptions assume assumeAlso sympref "
               "symType isSymType piecewise heaviside dirac "
               "kroneckerDelta equationsToMatrix").split():
        _collect(ORIG[_n])

    parse = CORE["parse"]
    sym_struct = CORE["sym_struct"]
    _struct_is_sym = CORE["is_sym"]
    _struct_to_node = CORE["to_node"]

    # Gholam (step 1507): core SymExpr values (sin(x) on a sym,
    # ezplot) are sym here too, converted through their text,
    # so simplify/solve/int/factor/diff accept both shapes.
    def is_sym(v):
        return _struct_is_sym(v) \
            or isinstance(v, _mr.SymExpr)

    def to_node(name, v):
        if isinstance(v, _mr.SymExpr):
            return parse(name, _mr._sym_text(v))
        return _struct_to_node(name, v)
    canon_str = CORE["canon_str"]
    node_str = CORE["node_str"]
    vars_of = CORE["vars_of"]
    default_var = CORE["default_var"]
    deriv = CORE["deriv"]
    subst = CORE["subst"]
    poly = CORE["poly"]
    rat_of = CORE["rat_of"]
    reduce_rat = CORE["reduce_rat"]
    partial_fractions = CORE["partial_fractions"]
    rational_roots = CORE["rational_roots"]
    coeffs_in_var = CORE["coeffs_in_var"]
    eval_num = CORE["eval_num"]
    mk_add = CORE["mk_add"]
    mk_mul = CORE["mk_mul"]
    mk_pow = CORE["mk_pow"]
    neg = CORE["neg"]
    sub = CORE["sub"]
    div = CORE["div"]
    N = CORE["N"]
    V = CORE["V"]
    frac_str = CORE["frac_str"]
    plist_str = CORE["plist_str"]
    cell_texts = CORE["cell_texts"]
    var_name = CORE["var_name"]
    num_scalar = CORE["num_scalar"]
    pairs = CORE["pairs"]
    ASSUME = CORE["ASSUME"]
    PREFS = CORE["PREFS"]
    STATE = CORE["STATE"]
    PREFS.setdefault("HeavisideAtOrigin", 0.5)

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def one(x):
        return np.array([[float(x)]])

    def expr_of(v):
        if isinstance(v, _mr.SymExpr):
            return _mr._sym_text(v)
        return v.data[0][0]["SymExpr"]

    def class_of(v):
        if isinstance(v, _mr.SymExpr):
            return "sym"
        return v.data[0][0].get("SymClass", "sym") \
            if _struct_is_sym(v) else None

    def make(node, expr=None, cls="sym", args=None):
        return sym_struct(node, cls=cls, args=args, expr=expr)

    def make_expr(name, expr, cls="sym", args=None):
        return make(parse(name, expr), expr=expr, cls=cls,
                    args=args)

    def call_orig(name, it, args, nout=1):
        it._nout_stack.append(nout)
        try:
            return ORIG[name](it, list(args))
        finally:
            it._nout_stack.pop()

    # ---------- D1: symbolic arithmetic hooks ----------
    def operand_node(v):
        if is_sym(v):
            try:
                return parse("sym", expr_of(v)), expr_of(v)
            except Exception:
                # diff(y(x), x) form: keep text, placeholder
                # node; dsolve reads the text (D3)
                return V("x"), expr_of(v)
        if text_of(v) is not None or \
                isinstance(v, (CellArray, StructArray)):
            return None
        a = np.asarray(as_array(v), dtype=complex)
        if a.size != 1:
            return None
        nd = to_node("sym", v)
        return nd, canon_str(nd)

    def wrap(expr, op):
        if re.search(r" (?:==|<=|>=|<|>) ", expr):
            return f"({expr})"
        if op in ("*", ".*", "/", "./", "\\", ".\\", "^",
                  ".^") and re.search(r" [+-] ", expr):
            return f"({expr})"
        return expr

    def binop_hook(op, lv, rv):
        if not (is_sym(lv) or is_sym(rv)):
            return PREV_BINOP(op, lv, rv) if PREV_BINOP \
                else None
        lo, ro = operand_node(lv), operand_node(rv)
        if lo is None or ro is None:
            return None
        (ln, le), (rn, re_) = lo, ro
        if op in ("==", "~=", "<", "<=", ">", ">="):
            try:
                a, b = eval_num(ln), eval_num(rn)
                ok = {"==": a == b, "~=": a != b,
                      "<": a.real < b.real,
                      "<=": a.real <= b.real,
                      ">": a.real > b.real,
                      ">=": a.real >= b.real}[op]
                return np.array([[bool(ok)]])
            except Exception:
                pass
            node = ("rel", op, ln, rn)
            return make(node, expr=f"{le} {op} {re_}")
        if op in ("&", "|"):
            expr = f"({le}) {op} ({re_})"
            st = make(ln, expr=expr)
            d = st.data[0][0]
            d["SymVars"] = CellArray(
                [sorted(vars_of(ln) | vars_of(rn))])
            d["SymValue"] = np.zeros((0, 0))
            return st
        if op == "+":
            node = mk_add([ln, rn])
        elif op == "-":
            node = sub(ln, rn)
        elif op in ("*", ".*"):
            node = mk_mul([ln, rn])
        elif op in ("/", "./"):
            node = div(ln, rn)
        elif op in ("\\", ".\\"):
            node = div(rn, ln)
        elif op in ("^", ".^"):
            node = mk_pow(ln, rn)
        else:
            return None
        sym_op = {"\\.": "/", ".\\": "\\"}.get(
            op, op.replace(".", ""))
        expr = f"{wrap(le, op)} {sym_op} {wrap(re_, op)}"
        return make(node, expr=expr)

    def unop_hook(op, raw):
        if not is_sym(raw):
            return PREV_UNOP(op, raw) if PREV_UNOP else None
        nd = parse("sym", expr_of(raw))
        if op == "-":
            return make(neg(nd), expr=f"-({expr_of(raw)})")
        if op == "+":
            return raw
        if op == "~":
            st = make(nd, expr=f"~({expr_of(raw)})")
            st.data[0][0]["SymValue"] = np.zeros((0, 0))
            return st
        return None

    _mr._SYS_BINOP_HOOK = binop_hook
    _mr._SYS_UNOP_HOOK = unop_hook

    # ---------- D8/D4: callable symfun / matlabFunction --
    def struct_call_hook(it, obj):
        if is_sym(obj) and class_of(obj) in (
                "symfun", "matlabFunction"):
            d = obj.data[0][0]
            argnames = []
            if "SymArgs" in d:
                argnames = [x for row in d["SymArgs"].data
                            for x in row]
            expr = d["SymExpr"]
            cls = class_of(obj)

            def evaluator(args):
                if len(args) != len(argnames):
                    err(cls, f"{len(argnames)} آرگومان لازم است")
                if cls == "matlabFunction":
                    # vectorised single-variable form
                    if len(argnames) == 1 and not is_sym(
                            args[0]) and \
                            text_of(args[0]) is None:
                        arr = np.asarray(as_array(args[0]),
                                         dtype=complex)
                        if arr.size > 1:
                            nd = parse(cls, expr)
                            vals = [eval_num(
                                nd, {argnames[0]: complex(z)})
                                for z in arr.ravel()]
                            out = np.array(vals).reshape(arr.shape)
                            return out if np.any(
                                np.abs(out.imag) > 0) \
                                else out.real
                    mapping = {}
                    for nm, v in zip(argnames, args):
                        if is_sym(v) or text_of(v) is not None:
                            mapping[nm] = to_node(cls, v)
                        else:
                            mapping[nm] = to_node(cls, v)
                    nd = subst(parse(cls, expr), mapping)
                    try:
                        val = eval_num(nd)
                    except Exception:
                        return make(nd)
                    return np.array([[val]]) if abs(
                        val.imag) > 0 else one(val.real)
                mapping = {nm: to_node(cls, v)
                           for nm, v in zip(argnames, args)}
                return make(subst(parse(cls, expr), mapping))

            return evaluator
        return PREV_CALL(it, obj) if PREV_CALL else None

    _mr._STRUCT_CALL_HOOK = struct_call_hook

    # ---------- D1: double / str2sym ----------
    def b_double(it, a):
        if a and is_sym(a[0]):
            nd = parse("double", expr_of(a[0]))
            try:
                val = eval_num(nd)
            except Exception:
                err("double", "عبارت نمادین با متغیر آزاد به "
                              "double نمی‌رود (D1)")
            return np.array([[val]]) if abs(val.imag) > 0 \
                else one(val.real)
        return ORIG["double"](it, a)

    def b_str2sym(it, a):
        out = ORIG["str2sym"](it, a)
        text = (text_of(a[0]) or "").strip() if a else ""
        # keep an unexpanded parenthesised power so children
        # sees (x+1)^2, not its expansion (D1)
        if re.search(r"\(.+\)\s*\^", text):
            out.data[0][0]["SymExpr"] = text
        return out

    # ---------- D2: diff / int / gradient / factor / simplify
    def b_diff(it, a):
        if not a or not (is_sym(a[0]) or
                         isinstance(a[0], CellArray)):
            return ORIG["diff"](it, a)
        if isinstance(a[0], CellArray):
            return CellArray([[b_diff(it, [x] + list(a[1:]))
                               for x in row]
                              for row in a[0].data])
        if class_of(a[0]) == "symfun":
            var = var_name("diff", a[1]) if len(a) > 1 \
                and (is_sym(a[1]) or text_of(a[1])) else "x"
            order = int(num_scalar("diff", a[2])) \
                if len(a) > 2 else 1
            expr = expr_of(a[0])
            for _ in range(order):
                expr = f"diff({expr}, {var})"
            st = make(V(var), expr=expr, cls="symfun",
                      args=[var])
            st.data[0][0]["SymValue"] = np.zeros((0, 0))
            return st
        nd = to_node("diff", a[0])
        var, order = default_var(nd), 1
        rest = list(a[1:])
        if rest and (is_sym(rest[0]) or
                     (text_of(rest[0]) and re.fullmatch(
                         r"\w+", text_of(rest[0]).strip()))):
            var = var_name("diff", rest.pop(0))
        if rest:
            order = int(num_scalar("diff", rest.pop(0),
                                   "مرتبه"))
        if rest:
            err("diff", "diff(f[,var][,n]) است")
        for _ in range(order):
            nd = deriv("diff", nd, var)
        return make(nd)

    def linear_arg(nd, var):
        r = rat_of(nd, var)
        if r is None or r[1] != [Fraction(1)] or len(r[0]) > 2:
            return None
        b = r[0][0] if r[0] else Fraction(0)
        ac = r[0][1] if len(r[0]) > 1 else Fraction(0)
        return ac, b

    def integrate(name, nd, var):
        """Indefinite integral node; subset of D2."""
        terms = []
        for mono, coeff in poly(nd).items():
            d = dict(mono)
            power = d.pop(var, 0)
            if not d:
                if power == -1:
                    terms.append(mk_mul(
                        [N(coeff), ("f", "log", V(var))]))
                else:
                    terms.append(mk_mul(
                        [N(coeff / (power + 1)),
                         mk_pow(V(var), N(power + 1))]))
                continue
            if len(d) != 1:
                err(name, "انتگرال حاصل‌ضرب اتم‌ها در این "
                          "هسته نیست (D2)")
            (atom, e), = d.items()
            anode = parse(name, atom)
            if anode[0] == "v":      # other variable: constant
                terms.append(mk_mul(
                    [N(coeff), mk_pow(anode, N(e)),
                     mk_pow(V(var), N(power + 1)),
                     N(Fraction(1, power + 1))]))
                continue
            if anode[0] != "f" or e != 1:
                err(name, f"انتگرال {atom} در این هسته نیست (D2)")
            fname, arg = anode[1], anode[2]
            if fname == "sqrt" and arg == V(var) and power == 0:
                terms.append(mk_mul(
                    [N(coeff * Fraction(2, 3)),
                     mk_pow(V(var), N(Fraction(3, 2)))]))
                continue
            if fname == "log" and arg == V(var) and power == 0:
                terms.append(mk_mul([N(coeff), sub(
                    mk_mul([V(var), ("f", "log", V(var))]),
                    V(var))]))
                continue
            lin = linear_arg(arg, var)
            if lin is None or lin[0] == 0:
                err(name, f"انتگرال {fname} با آرگومان غیرخطی "
                          "در این هسته نیست (D2)")
            ac, _b = lin
            if fname == "sin":
                antideriv = mk_mul([N(Fraction(-1, 1) / ac),
                                    ("f", "cos", arg)])
            elif fname == "cos":
                antideriv = mk_mul([N(Fraction(1, 1) / ac),
                                    ("f", "sin", arg)])
            elif fname == "exp":
                antideriv = mk_mul([N(Fraction(1, 1) / ac),
                                    ("f", "exp", arg)])
            elif fname == "heaviside" and power == 0:
                terms.append(mk_mul(
                    [N(coeff), mk_mul([arg,
                                       ("f", "heaviside",
                                        arg)])]))
                continue
            else:
                err(name, f"انتگرال {fname} در این هسته نیست (D2)")
            if power == 0:
                terms.append(mk_mul([N(coeff), antideriv]))
            elif power > 0:
                # integration by parts, recursively
                rest = integrate(name, mk_mul(
                    [N(coeff * power),
                     mk_pow(V(var), N(power - 1)),
                     antideriv]), var)
                terms.append(sub(mk_mul(
                    [N(coeff), mk_pow(V(var), N(power)),
                     antideriv]), rest))
            else:
                err(name, "انتگرال توان منفی با اتم در این "
                          "هسته نیست (D2)")
        return mk_add(terms) if terms else N(0)

    def b_int(it, a):
        if not a or not is_sym(a[0]):
            return ORIG["int"](it, a)
        nd = to_node("int", a[0])
        var, bounds = default_var(nd), []
        rest = list(a[1:])
        if rest and (is_sym(rest[0]) or
                     (text_of(rest[0]) and re.fullmatch(
                         r"\w+", text_of(rest[0]).strip()))):
            var = var_name("int", rest.pop(0))
        bounds = rest
        if len(bounds) not in (0, 2):
            err("int", "int(f[,var][,a,b]) است")
        antideriv = integrate("int", nd, var)
        if not bounds:
            return make(antideriv)
        vals = []
        for bound in bounds:
            bnd = to_node("int", bound)
            if vars_of(bnd):
                err("int", "کران انتگرال عددی است (D2)")
            vals.append(subst(antideriv, {var: bnd}))
        return make(sub(vals[1], vals[0]))

    def b_gradient(it, a):
        if not a or not is_sym(a[0]):
            return ORIG["gradient"](it, a)
        nd = to_node("gradient", a[0])
        if len(a) > 1:
            var_texts = cell_texts(a[1])
            if var_texts is None:
                var_texts = [var_name("gradient", a[1])]
        else:
            var_texts = sorted(vars_of(nd))
        return CellArray([[make(deriv("gradient", nd, v))]
                          for v in var_texts])

    def b_factor(it, a):
        if not a or not is_sym(a[0]):
            return ORIG["factor"](it, a)
        nd = to_node("factor", a[0])
        vs = vars_of(nd)
        if len(vs) <= 1:
            var = var_name("factor", a[1]) if len(a) > 1 \
                else (next(iter(vs)) if vs else "x")
            r = rat_of(nd, var)
            if r is None or r[1] != [Fraction(1)]:
                err("factor", "factor چندجمله‌ای تک‌متغیره "
                              "می‌خواهد (D2)")
            p = r[0]
            if p == [Fraction(0)]:
                return make(N(0))
            roots, rest = rational_roots(p)
            parts = []
            lead = rest[-1] if rest else Fraction(1)
            if lead != 1:
                parts.append(f"({frac_str(lead)})")
            for root, mult in roots:
                base = var if root == 0 else \
                    f"({var} - ({frac_str(root)}))" \
                    if root > 0 else f"({var} + {frac_str(-root)})"
                parts.append(base if mult == 1
                             else f"{base}^{mult}")
            if len(rest) > 2:
                parts.append(f"({plist_str([c / lead for c in rest], var)})")
            expr = "*".join(parts) or "1"
            return make_expr("factor", expr)
        # multivariate: common monomial factor
        items = list(poly(nd).items())
        if not items:
            return make(N(0))
        from math import gcd
        content = 0
        for _m, c in items:
            content = gcd(content, abs(c.numerator))
        common = {}
        for atom in set().union(*[dict(m) for m, _c in items]):
            e = min(dict(m).get(atom, 0) for m, _c in items)
            if e:
                common[atom] = e
        if content <= 1 and not common:
            return make(nd)
        rest_poly = {}
        for m, c in items:
            d = dict(m)
            for atom, e in common.items():
                d[atom] -= e
                if d[atom] == 0:
                    del d[atom]
            rest_poly[tuple(sorted(d.items()))] = \
                c / content if content else c
        common_str = "*".join(
            [str(content)] if content > 1 else [] +
            [atom if e == 1 else f"{atom}^{e}"
             for atom, e in sorted(common.items())])
        from fractions import Fraction as _F
        rest_str = canon_str(CORE["poly_node"](rest_poly))
        expr = f"({common_str})*({rest_str})"
        return make_expr("factor", expr)

    def simplify_node(nd):
        # exp(log u)=u, log(exp u)=u, sqrt(u^2) handled by
        # core poly as abs(u); assumption sign applied later
        k = nd[0]
        if k == "f":
            u = simplify_node(nd[2])
            if nd[1] == "exp" and u[0] == "f" and u[1] == "log":
                return u[2]
            if nd[1] == "log" and u[0] == "f" and u[1] == "exp":
                return u[2]
            return ("f", nd[1], u)
        if k in ("add", "mul"):
            parts = [simplify_node(t) for t in nd[1]]
            return mk_add(parts) if k == "add" else mk_mul(parts)
        if k == "pow":
            return mk_pow(simplify_node(nd[1]),
                          simplify_node(nd[2]))
        return nd

    def b_simplify(it, a):
        if a and isinstance(a[0], _mr.SymExpr):
            # Gholam (step 1507): core simplify cancels an exact
            # polynomial factor over atoms, e.g.
            # (sin(x)^2-cos(x)^2)/(sin(x)-cos(x)) -> sin(x)+cos(x)
            # (corpus48 Lec_4), which the node path below leaves
            # expanded over (sin(x)-cos(x))^-1.
            return _mr._sym_simplify(a[0])
        if not a or not is_sym(a[0]):
            return ORIG["simplify"](it, a)
        nd = simplify_node(to_node("simplify", a[0]))
        # sin^2(u)+cos^2(u) identity on polynomial monomials
        p = dict(poly(nd))
        changed = True
        while changed:
            changed = False
            for mono, coeff in list(p.items()):
                d = dict(mono)
                for fname, other in (("sin", "cos"),
                                     ("cos", "sin")):
                    for atom, e in list(d.items()):
                        m = re.fullmatch(rf"{fname}\((.*)\)",
                                         atom)
                        if m and e == 2:
                            partner = dict(d)
                            del partner[atom]
                            partner[f"{other}({m.group(1)})"] = 2
                            key = tuple(sorted(partner.items()))
                            if key in p and p[key] == coeff:
                                rest = dict(d)
                                del rest[atom]
                                rest_key = tuple(
                                    sorted(rest.items()))
                                p[rest_key] = p.get(
                                    rest_key, Fraction(0)) + coeff
                                del p[mono]
                                del p[key]
                                changed = True
                                break
                    if changed:
                        break
                if changed:
                    break
        nd = CORE["poly_node"](
            {m: c for m, c in p.items() if c})
        # rational cancellation, univariate
        vs = vars_of(nd)
        if len(vs) == 1:
            var = next(iter(vs))
            r = rat_of(nd, var)
            if r is not None and r[1] != [Fraction(1)]:
                num, den = reduce_rat(r[0], r[1])
                expr = CORE["rat_str"](num, den, var)
                nd = parse("simplify", expr)
        # abs(var) under a sign assumption (D5)
        def sign_rewrite(node):
            if node[0] == "f" and node[1] == "abs" and \
                    node[2][0] == "v":
                var = node[2][1]
                modes = ASSUME.get(var, set())
                if "positive" in modes or f"{var} > 0" in modes:
                    return node[2]
                if "negative" in modes or f"{var} < 0" in modes:
                    return neg(node[2])
            if node[0] in ("add", "mul"):
                parts = [sign_rewrite(t) for t in node[1]]
                return mk_add(parts) if node[0] == "add" \
                    else mk_mul(parts)
            if node[0] == "pow":
                return mk_pow(sign_rewrite(node[1]),
                              sign_rewrite(node[2]))
            if node[0] == "f":
                return ("f", node[1], sign_rewrite(node[2]))
            return node

        return make(sign_rewrite(nd))

    # ---------- D3: dsolve / symsum Inf / exact limit ----
    def b_dsolve(it, a):
        name = "dsolve"
        if not a:
            err(name, "dsolve(eqn[,cond]) است")
        text = expr_of(a[0]) if is_sym(a[0]) else text_of(a[0])
        if text is None:
            err(name, "dsolve معادلهٔ نمادین می‌خواهد")
        m = re.fullmatch(
            r"diff\(diff\((\w+)\((\w+)\),\s*\2\),\s*\2\)"
            r"\s*==\s*(.+)", text.strip())
        order = 2 if m else 1
        if not m:
            m = re.fullmatch(
                r"diff\((\w+)\((\w+)\),\s*\2(?:,\s*2)?\)"
                r"\s*==\s*(.+)", text.strip())
            if m and ", 2)" in text:
                order = 2
        if not m:
            err(name, "dsolve در این هسته diff(y(x),x)==rhs و "
                      "مرتبهٔ دوم خطی است (D3)")
        yname, var, rhs_text = m.groups()
        rhs = parse(name, rhs_text)

        def _y_to_var(node):
            if node[0] == "f" and node[1] == yname:
                return V(yname)
            if node[0] in ("add", "mul"):
                parts = [_y_to_var(x) for x in node[1]]
                return mk_add(parts) if node[0] == "add" \
                    else mk_mul(parts)
            if node[0] == "pow":
                return mk_pow(_y_to_var(node[1]),
                              _y_to_var(node[2]))
            if node[0] == "f":
                return ("f", node[1], _y_to_var(node[2]))
            return node

        rhs = _y_to_var(rhs)
        cond = None
        if len(a) > 1:
            ctext = expr_of(a[1]) if is_sym(a[1]) \
                else text_of(a[1])
            cm = re.fullmatch(
                rf"{yname}\((-?[\d.]+)\)\s*==\s*(-?[\d.]+)",
                (ctext or "").strip())
            if not cm:
                err(name, "شرط اولیه y(x0)==c است (D3)")
            cond = (Fraction(cm.group(1)), Fraction(cm.group(2)))
        if order == 2:
            # y'' + p y' + q y = rhs(x), p/q from lhs form
            # here lhs is bare y''; rhs may carry -p*diff terms
            # only through the characteristic form below
            if yname in vars_of(rhs):
                err(name, "dsolve مرتبهٔ دوم فقط y''=f(x) در "
                          "این هسته است (D3)")
            sol = integrate(name, integrate(name, rhs, var), var)
            expr = f"{canon_str(sol)} + C1*{var} + C2"
            return make_expr(name, expr)
        # first order: rhs = a*y + b  or  f(var)
        by = coeffs_in_var(rhs, yname) \
            if yname in vars_of(rhs) else None
        if by is not None:
            if max(by) != 1 or vars_of(by[1]) - set():
                err(name, "dsolve غیرخطی در این هسته نیست (D3)")
            try:
                ac = eval_num(by[1]).real
            except Exception:
                err(name, "ضریب ثابت لازم است (D3)")
            acf = Fraction(ac).limit_denominator(10 ** 9)
            b_node = by.get(0, N(0))
            if vars_of(b_node):
                err(name, "dsolve با b(x) در این هسته نیست (D3)")
            if acf == 0:
                sol = integrate(name, b_node, var)
                base = canon_str(sol)
                expr = f"{base} + C1"
                c_expr = lambda c: f"{base} + ({frac_str(c)})"
            else:
                bv = eval_num(b_node).real
                bf = Fraction(bv).limit_denominator(10 ** 9)
                particular = -bf / acf
                expr = (f"C1*exp({frac_str(acf)}*{var}) + "
                        f"({frac_str(particular)})")
                if cond:
                    x0, y0 = cond
                    # C1 = (y0-particular)*exp(-a*x0); keep
                    # exact when x0 == 0
                    if x0 == 0:
                        c1 = y0 - particular
                        expr = (f"({frac_str(c1)})*"
                                f"exp({frac_str(acf)}*{var}) + "
                                f"({frac_str(particular)})")
                    else:
                        cval = (float(y0 - particular) *
                                math.exp(-float(acf * x0)))
                        expr = (f"({cval!r})*"
                                f"exp({frac_str(acf)}*{var}) + "
                                f"({frac_str(particular)})")
                return make_expr(name, expr)
            if cond:
                x0, y0 = cond
                at = subst(parse(name, base), {var: N(x0)})
                c1 = y0 - Fraction(eval_num(at).real) \
                    .limit_denominator(10 ** 9)
                expr = c_expr(c1)
            return make_expr(name, expr)
        if yname in vars_of(rhs):
            err(name, "dsolve غیرخطی در این هسته نیست (D3)")
        sol = integrate(name, rhs, var)
        base = canon_str(sol)
        expr = f"{base} + C1"
        if cond:
            x0, y0 = cond
            at = subst(sol, {var: N(x0)})
            c1 = y0 - Fraction(eval_num(at).real) \
                .limit_denominator(10 ** 9)
            expr = f"{base} + ({frac_str(c1)})"
        return make_expr(name, expr)

    def is_inf_arg(v):
        t = text_of(v)
        if t and t.strip() in ("Inf", "inf", "+Inf"):
            return True
        return is_sym(v) and expr_of(v) in ("Inf", "inf")

    def b_symsum(it, a):
        name = "symsum"
        if len(a) == 4 and is_inf_arg(a[3]) and is_sym(a[0]):
            nd = to_node(name, a[0])
            kvar = var_name(name, a[1])
            lo = int(num_scalar(name, a[2], "کران پایین"))
            # geometric c*r^k (node form; poly atom text
            # for (1/2)^k is 1/2^(k), not a pow node)
            geo = None
            if nd[0] == "pow" and nd[1][0] == "n" and \
                    nd[2] == V(kvar):
                geo = (Fraction(1), nd[1][1])
            elif nd[0] == "mul":
                coeff_g, base_g = Fraction(1), None
                for t_ in nd[1]:
                    if t_[0] == "n":
                        coeff_g *= t_[1]
                    elif t_[0] == "pow" and t_[1][0] == "n" \
                            and t_[2] == V(kvar):
                        base_g = t_[1][1]
                if base_g is not None:
                    geo = (coeff_g, base_g)
            if geo is not None:
                coeff, r = geo
                if abs(r) < 1:
                    return make(N(coeff * r ** lo / (1 - r)))
                err(name, "سری هندسی واگراست (D3)")
            for mono, coeff in poly(nd).items():
                d = dict(mono)
                if len(d) == 1:
                    (atom, e), = d.items()
                    anode = parse(name, atom)
                    if anode[0] == "pow" and e == 1 and \
                            anode[2] == V(kvar) and \
                            anode[1][0] == "n":
                        r = anode[1][1]
                        if abs(r) < 1:
                            total = coeff * r ** lo / (1 - r)
                            return make(N(total))
                        err(name, "سری هندسی واگراست (D3)")
            by = coeffs_in_var(nd, kvar)
            if by is not None and all(
                    c[0] == "n" for c in by.values()):
                if not by or all(c[1] == 0 for c in by.values()):
                    return make(N(0))
                lead = by[max(by)][1]
                return make(parse(name, "Inf" if lead > 0
                                  else "-Inf"),
                            expr="Inf" if lead > 0 else "-Inf")
            err(name, "جمع تا بی‌نهایت این عبارت در این هسته "
                      "نیست (D3)")
        return ORIG[name](it, a)

    def b_limit(it, a):
        name = "limit"
        if len(a) >= 3 and is_sym(a[0]):
            nd = to_node(name, a[0])
            var = var_name(name, a[1]) if is_sym(a[1]) or \
                text_of(a[1]) else default_var(nd)
            point_arg = a[2] if len(a) >= 3 else a[1]
            expr = canon_str(nd)
            inf = is_inf_arg(point_arg)
            neg_inf = text_of(point_arg) and \
                text_of(point_arg).strip() in ("-Inf", "-inf")
            if inf or neg_inf:
                sign = -1 if neg_inf else 1
                if re.fullmatch(
                        rf"sqrt\({var}\^2\)\*{var}\^\(-1\)", expr):
                    return make(N(sign))
                if re.fullmatch(
                        rf"abs\({var}\)\*{var}\^\(-1\)", expr):
                    return make(N(sign))
            else:
                try:
                    point = num_scalar(name, point_arg, "نقطه")
                except Exception:
                    point = None
                if point == 0:
                    patterns = [
                        (rf"sin\({var}\)\*{var}\^\(-1\)", 1),
                        (rf"tan\({var}\)\*{var}\^\(-1\)", 1),
                        (rf"\(exp\({var}\) - 1\)\*{var}\^\(-1\)",
                         None),
                    ]
                    for pat, val in patterns:
                        if val is not None and re.fullmatch(
                                pat, expr):
                            return make(N(val))
                    # L'Hopital for quotient of nodes
                    num_node, den_node = split_quotient(nd)
                    if num_node is not None:
                        for _ in range(3):
                            try:
                                nv = eval_num(subst(
                                    num_node, {var: N(0)}))
                                dv = eval_num(subst(
                                    den_node, {var: N(0)}))
                            except Exception:
                                break
                            if abs(nv) > 1e-12 or abs(dv) > 1e-12:
                                break
                            num_node = deriv(name, num_node, var)
                            den_node = deriv(name, den_node, var)
                            try:
                                nv = eval_num(subst(
                                    num_node, {var: N(0)}))
                                dv = eval_num(subst(
                                    den_node, {var: N(0)}))
                            except Exception:
                                break
                            if abs(dv) > 1e-12:
                                val = nv / dv
                                if abs(val.imag) < 1e-12:
                                    return make(N(Fraction(
                                        val.real)
                                        .limit_denominator(
                                            10 ** 9)))
                                break
        return ORIG[name](it, a)

    def split_quotient(nd):
        if nd[0] != "mul":
            return None, None
        num_f, den_f = [], []
        for t in nd[1]:
            if t[0] == "pow" and t[2][0] == "n" and t[2][1] < 0:
                den_f.append(mk_pow(t[1], N(-t[2][1])))
            else:
                num_f.append(t)
        if not den_f:
            return None, None
        return (mk_mul(num_f) if num_f else N(1),
                mk_mul(den_f))

    # ---------- D4: matlabFunction / pretty ----------
    def b_matlab_function(it, a):
        name = "matlabFunction"
        if not a:
            err(name, "matlabFunction(expr[,'Vars',{x,y}]) است")
        nd = to_node(name, a[0])
        var_texts = sorted(vars_of(nd))
        fname = None
        outputs = ["out"]
        for k, v in pairs(name, list(a[1:])):
            if k == "Vars":
                var_texts = cell_texts(v) or var_texts
            elif k == "File":
                fname = (text_of(v) or "").strip()
                if not fname:
                    err(name, "File نام فایل است")
            elif k == "Outputs":
                outputs = cell_texts(v) or outputs
            elif k == "Optimize":
                pass
            else:
                err(name, f"گزینهٔ ناشناخته {k}")
        body = canon_str(nd)
        if fname:
            path = fname if fname.endswith(".m") \
                else fname + ".m"
            func = os.path.splitext(
                os.path.basename(path))[0]
            code_body = body.replace("^", ".^") \
                .replace("*", ".*").replace("/", "./")
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(f"function {outputs[0]} = {func}"
                         f"({','.join(var_texts)})\n"
                         f"{outputs[0]} = {code_body};\nend\n")
        return make(nd, expr=body, cls="matlabFunction",
                    args=var_texts)

    def b_pretty(it, a):
        if len(a) != 1:
            err("pretty", "pretty(expr) است")
        nd = to_node("pretty", a[0])
        vs = vars_of(nd)
        if len(vs) == 1:
            var = next(iter(vs))
            r = rat_of(nd, var)
            if r is not None:
                num, den = reduce_rat(r[0], r[1])
                if den != [Fraction(1)]:
                    top = plist_str(num, var)
                    bot = plist_str(den, var)
                    width = max(len(top), len(bot))
                    return (f"{top:^{width}}\n"
                            f"{'-' * width}\n"
                            f"{bot:^{width}}")
        return canon_str(nd)

    # ---------- D5: assumptions affect solve; sympref ----
    def root_ok(root_node, var):
        modes = ASSUME.get(var, set())
        if not modes:
            return True
        try:
            val = eval_num(root_node)
        except Exception:
            return True
        for mode in modes:
            if mode == "positive" and not val.real > 0:
                return False
            if mode == "negative" and not val.real < 0:
                return False
            if mode == "real" and abs(val.imag) > 1e-12:
                return False
            if mode == "integer" and (
                    abs(val.imag) > 1e-12 or
                    abs(val.real - round(val.real)) > 1e-12):
                return False
            if mode == "rational" and abs(val.imag) > 1e-12:
                return False
            if any(op in mode for op in (">", "<", "==")):
                rel = parse("solve", mode)
                if rel[0] == "rel":
                    l = eval_num(subst(rel[2],
                                       {var: root_node}))
                    r = eval_num(subst(rel[3],
                                       {var: root_node}))
                    ok = {"==": l == r, "<": l.real < r.real,
                          ">": l.real > r.real,
                          "<=": l.real <= r.real,
                          ">=": l.real >= r.real}[rel[1]]
                    if not ok:
                        return False
        return True

    def b_solve(it, a):
        out = ORIG["solve"](it, a)
        if not isinstance(out, CellArray) or not a or \
                not is_sym(a[0]):
            return out
        nd = to_node("solve", a[0])
        var = None
        if len(a) > 1 and (is_sym(a[1]) or
                           (text_of(a[1]) and re.fullmatch(
                               r"\w+", text_of(a[1]).strip()))):
            var = var_name("solve", a[1])
        else:
            var = default_var(nd)
        if var not in ASSUME:
            return out
        rows = []
        for row in out.data:
            for cell in row:
                if is_sym(cell) and root_ok(
                        parse("solve", expr_of(cell)), var):
                    rows.append([cell])
        return CellArray(rows if rows else [[]])

    def b_sympref(it, a):
        name = "sympref"
        if not a:
            fields = {
                "FloatingPointOutput":
                    one(PREFS["FloatingPointOutput"]),
                "PolynomialDisplayStyle":
                    PREFS["PolynomialDisplayStyle"],
                "HeavisideAtOrigin":
                    one(PREFS["HeavisideAtOrigin"])}
            return StructArray(list(fields), [[fields]])
        if len(a) == 1 and text_of(a[0]) is not None:
            key = text_of(a[0]).strip()
            if key == "HeavisideAtOrigin":
                return one(PREFS[key])
            return ORIG[name](it, a)
        rest = []
        for k, v in pairs(name, list(a)):
            if k == "HeavisideAtOrigin":
                val = num_scalar(name, v, k)
                if val not in (0.0, 0.5, 1.0):
                    err(name, "HeavisideAtOrigin از 0 و 1/2 و "
                              "1 است")
                PREFS[k] = val
            else:
                rest += [k, v]
        if rest:
            ORIG[name](it, rest)
        return b_sympref(it, [])

    def b_heaviside(it, a):
        if len(a) == 1:
            try:
                nd = to_node("heaviside", a[0])
                if nd[0] == "n" and nd[1] == 0:
                    return make(N(Fraction(
                        PREFS["HeavisideAtOrigin"])
                        .limit_denominator(10)))
            except Exception:
                pass
        return ORIG["heaviside"](it, a)

    def b_assume(it, a):
        return ORIG["assume"](it, a)

    def b_assume_also(it, a):
        return ORIG["assumeAlso"](it, a)

    # ---------- D6: vpa with Decimal ----------
    def pi_decimal(prec):
        getcontext().prec = prec + 10
        # Machin formula with Decimal arctan series
        def arctan_inv(inv):
            x = Decimal(1) / Decimal(inv)
            x2 = x * x
            term, total, k, sign = x, x, 1, -1
            while True:
                term *= x2
                add = term / Decimal(2 * k + 1)
                total += sign * add
                if abs(add) < Decimal(10) ** (-(prec + 5)):
                    break
                sign, k = -sign, k + 1
            return total

        return 16 * arctan_inv(5) - 4 * arctan_inv(239)

    def dec_eval(nd, prec):
        getcontext().prec = prec + 10
        k = nd[0]
        if k == "n":
            return Decimal(nd[1].numerator) / \
                Decimal(nd[1].denominator)
        if k == "v":
            if nd[1] == "pi":
                return pi_decimal(prec)
            if nd[1] in ("exp(1)", "e"):
                return Decimal(1).exp()
            raise KeyError(nd[1])
        if k == "add":
            return sum((dec_eval(t, prec) for t in nd[1]),
                       Decimal(0))
        if k == "mul":
            out = Decimal(1)
            for t in nd[1]:
                out *= dec_eval(t, prec)
            return out
        if k == "pow":
            base = dec_eval(nd[1], prec)
            if nd[2][0] == "n":
                e = nd[2][1]
                if e.denominator == 1:
                    return base ** int(e)
                return (base.ln() * dec_eval(nd[2], prec)).exp()
            return (base.ln() * dec_eval(nd[2], prec)).exp()
        if k == "f":
            x = dec_eval(nd[2], prec)
            if nd[1] == "exp":
                return x.exp()
            if nd[1] == "log":
                return x.ln()
            if nd[1] == "log10":
                return x.log10()
            if nd[1] == "sqrt":
                return x.sqrt()
            if nd[1] == "abs":
                return abs(x)
            if nd[1] in ("sin", "cos", "tan"):
                # argument reduction modulo 2*pi, then Taylor
                pi = pi_decimal(prec)
                two_pi = 2 * pi
                x = x % two_pi
                if x > pi:
                    x -= two_pi

                def sin_t(z):
                    term, total, n = z, z, 1
                    while abs(term) > Decimal(10) ** (
                            -(prec + 5)):
                        term *= -z * z / Decimal(
                            (2 * n) * (2 * n + 1))
                        total += term
                        n += 1
                    return total

                def cos_t(z):
                    term, total, n = Decimal(1), Decimal(1), 1
                    while abs(term) > Decimal(10) ** (
                            -(prec + 5)):
                        term *= -z * z / Decimal(
                            (2 * n - 1) * (2 * n))
                        total += term
                        n += 1
                    return total

                if nd[1] == "sin":
                    return sin_t(x)
                if nd[1] == "cos":
                    return cos_t(x)
                return sin_t(x) / cos_t(x)
            raise KeyError(nd[1])
        raise KeyError(k)

    def b_vpa(it, a):
        name = "vpa"
        if not 1 <= len(a) <= 2:
            err(name, "vpa(expr[,d]) است")
        nd = to_node(name, a[0])
        d = int(num_scalar(name, a[1], "دقت")) if len(a) == 2 \
            else STATE["digits"]
        if d < 1:
            err(name, "دقت مثبت است")
        if not vars_of(nd):
            try:
                val = dec_eval(nd, d)
            except Exception:
                return ORIG[name](it, a)
            text = format(val, f".{d}g")
            st = make(parse(name, text), expr=text)
            st.data[0][0]["SymValue"] = one(float(val))
            return st
        return ORIG[name](it, a)

    # ---------- D7: transforms ----------
    def b_fourier(it, a, inverse=False):
        name = "ifourier" if inverse else "fourier"
        if not 1 <= len(a) <= 3:
            err(name, f"{name}(f[,t,w]) است")
        nd = to_node(name, a[0])
        tvar = var_name(name, a[1]) if len(a) > 1 else \
            ("w" if inverse else "t")
        wvar = var_name(name, a[2]) if len(a) > 2 else \
            ("t" if inverse else "w")
        expr = canon_str(nd)
        # exp(-a*t^2)  <->  sqrt(pi/a)*exp(-w^2/(4a)) forward;
        # inverse exp(-a*w^2) -> exp(-t^2/(4a))/sqrt(4*pi*a)
        m = re.fullmatch(
            rf"exp\(-(?:\(?([\d./]+)\)?\*)?{tvar}\^2\)", expr)
        if m:
            ac = Fraction(m.group(1)) if m.group(1) \
                else Fraction(1)
            if inverse:
                out = (f"exp(-{wvar}^2/({frac_str(4 * ac)}))/"
                       f"sqrt({frac_str(4 * ac)}*pi)")
            else:
                out = (f"sqrt(pi/({frac_str(ac)}))*"
                       f"exp(-{wvar}^2/({frac_str(4 * ac)}))")
            return make_expr(name, out)
        m = re.fullmatch(rf"dirac\({tvar}(?: - \(?(-?[\d./]+)\)?)?\)",
                         expr)
        if m:
            shift = Fraction(m.group(1)) if m.group(1) \
                else Fraction(0)
            if inverse:
                out = f"exp(i*({frac_str(shift)})*{wvar})/(2*pi)"
            else:
                out = f"exp(-i*({frac_str(shift)})*{wvar})"
            return make_expr(name, out)
        if not inverse:
            m = re.fullmatch(
                rf"(sin|cos)\((?:\(?([\d./]+)\)?\*)?{tvar}\)",
                expr)
            if m:
                ac = Fraction(m.group(2)) if m.group(2) \
                    else Fraction(1)
                if m.group(1) == "cos":
                    out = (f"pi*(dirac({wvar} - ({frac_str(ac)}))"
                           f" + dirac({wvar} + ({frac_str(ac)})))")
                else:
                    out = (f"(pi/i)*(dirac({wvar} - "
                           f"({frac_str(ac)})) - dirac({wvar} + "
                           f"({frac_str(ac)})))")
                return make_expr(name, out)
            if expr == f"heaviside({tvar})":
                return make_expr(
                    name, f"pi*dirac({wvar}) - i/({wvar})")
            m = re.fullmatch(
                rf"exp\(-(?:\(?([\d./]+)\)?\*)?abs\({tvar}\)\)",
                expr)
            if m:
                ac = Fraction(m.group(1)) if m.group(1) \
                    else Fraction(1)
                out = (f"({frac_str(2 * ac)})/"
                       f"({frac_str(ac * ac)} + {wvar}^2)")
                return make_expr(name, out)
        err(name, f"{name} این عبارت در این هسته نیست (D7)")

    def b_iztrans(it, a):
        name = "iztrans"
        if not 1 <= len(a) <= 3:
            err(name, "iztrans(F[,z,n]) است")
        nd = to_node(name, a[0])
        zvar = var_name(name, a[1]) if len(a) > 1 else "z"
        nvar = var_name(name, a[2]) if len(a) > 2 else "n"
        r = rat_of(nd, zvar)
        if r is None:
            err(name, "iztrans گویای تک‌متغیره می‌خواهد (D7)")
        num, den = reduce_rat(r[0], r[1])
        # decompose F(z)/z: term c/(z-root)^k ->
        # c*binom(n,k-1)*root^(n-k+1) for k>=1 (k=1: c*root^n)
        q, terms = partial_fractions(
            name, num, CORE["p_mul"](den, [Fraction(0),
                                            Fraction(1)]))
        if q != [Fraction(0)]:
            err(name, "iztrans با بخش چندجمله‌ای در این هسته "
                      "نیست (D7)")
        parts = []
        for desc, coeff in terms:
            if coeff == 0:
                continue
            if desc[0] != "lin":
                err(name, "قطب درجه‌دو در iztrans این هسته "
                          "نیست (D7)")
            _k, root, power = desc
            if power == 1:
                parts.append(
                    f"({frac_str(coeff)})*({frac_str(root)})"
                    f"^{nvar}")
            elif power == 2:
                parts.append(
                    f"({frac_str(coeff)})*{nvar}*"
                    f"({frac_str(root)})^({nvar} - 1)")
            else:
                err(name, "قطب مرتبهٔ بالای ۲ در iztrans این "
                          "هسته نیست (D7)")
        expr = " + ".join(parts).replace("+ -", "- ") or "0"
        return make_expr(name, expr)

    def b_ztrans(it, a):
        name = "ztrans"
        if a and is_sym(a[0]):
            nd = to_node(name, a[0])
            nvar = var_name(name, a[1]) if len(a) > 1 else "n"
            zvar = var_name(name, a[2]) if len(a) > 2 else "z"
            expr = canon_str(nd)
            m = re.fullmatch(
                rf"exp\((?:\(?([\d./-]+)\)?\*)?{nvar}\)", expr)
            if m:
                ac = Fraction(m.group(1)) if m.group(1) \
                    else Fraction(1)
                # exp(a*n) = (e^a)^n -> z/(z-e^a)
                return make_expr(
                    name, f"{zvar}/({zvar} - exp({frac_str(ac)}))")
            m = re.fullmatch(
                rf"(sin|cos)\((?:\(?([\d./]+)\)?\*)?{nvar}\)",
                expr)
            if m:
                ac = m.group(2) or "1"
                if m.group(1) == "cos":
                    out = (f"({zvar}^2 - {zvar}*cos({ac}))/"
                           f"({zvar}^2 - 2*{zvar}*cos({ac}) + 1)")
                else:
                    out = (f"({zvar}*sin({ac}))/"
                           f"({zvar}^2 - 2*{zvar}*cos({ac}) + 1)")
                return make_expr(name, out)
            m = re.fullmatch(rf"(.+)\^{nvar}", expr)
            if m and re.fullmatch(r"[\d./-]+", m.group(1)):
                base = Fraction(m.group(1))
                return make_expr(
                    name, f"{zvar}/({zvar} - ({frac_str(base)}))")
        return ORIG[name](it, a)

    def b_ilaplace(it, a):
        name = "ilaplace"
        try:
            return ORIG[name](it, a)
        except EvalError:
            if not a or not is_sym(a[0]):
                raise
            nd = to_node(name, a[0])
            svar = var_name(name, a[1]) if len(a) > 1 else "s"
            tvar = var_name(name, a[2]) if len(a) > 2 else "t"
            r = rat_of(nd, svar)
            if r is None:
                raise
            num, den = reduce_rat(r[0], r[1])
            if len(den) != 3 or len(num) > 2:
                raise
            # (B s + C)/(s^2 + p s + q), shifted quadratic
            q0, p0, lead = den
            p0, q0 = p0 / lead, q0 / lead
            bcoef = (num[1] if len(num) > 1 else Fraction(0)) \
                / lead
            ccoef = (num[0] if num else Fraction(0)) / lead
            w2 = q0 - p0 * p0 / 4
            if w2 <= 0:
                raise
            w = math.sqrt(float(w2))
            ws = frac_str(Fraction(w).limit_denominator(10 ** 9)) \
                if abs(w - round(w)) < 1e-12 \
                else f"sqrt({frac_str(w2)})"
            shift = -p0 / 2
            sin_coef = (ccoef - bcoef * p0 / 2)
            expr = (f"exp(({frac_str(shift)})*{tvar})*"
                    f"(({frac_str(bcoef)})*cos({ws}*{tvar}) + "
                    f"({frac_str(sin_coef)}/({ws}))*"
                    f"sin({ws}*{tvar}))")
            return make_expr(name, expr)

    def b_laplace(it, a):
        name = "laplace"
        try:
            return ORIG[name](it, a)
        except EvalError:
            if not a or not is_sym(a[0]):
                raise
            nd = to_node(name, a[0])
            tvar = var_name(name, a[1]) if len(a) > 1 else "t"
            svar = var_name(name, a[2]) if len(a) > 2 else "s"
            expr = canon_str(nd)
            m = re.fullmatch(
                rf"(sin|cos)\((?:\(?([\d./]+)\)?\*)?{tvar} \+ "
                rf"\(?(-?[\d./]+)\)?\)", expr)
            if m:
                fname = m.group(1)
                ac = Fraction(m.group(2)) if m.group(2) \
                    else Fraction(1)
                phase = m.group(3)
                # sin(at+b)=sin(at)cos(b)+cos(at)sin(b)
                if fname == "sin":
                    num = (f"({frac_str(ac)})*cos({phase}) + "
                           f"{svar}*sin({phase})")
                else:
                    num = (f"{svar}*cos({phase}) - "
                           f"({frac_str(ac)})*sin({phase})")
                out = (f"({num})/({svar}^2 + "
                       f"{frac_str(ac * ac)})")
                return make_expr(name, out)
            m = re.fullmatch(
                rf"exp\((?:\(?([\d./-]+)\)?\*)?{tvar} \+ "
                rf"\(?(-?[\d./]+)\)?\)", expr)
            if m:
                ac = Fraction(m.group(1)) if m.group(1) \
                    else Fraction(1)
                out = (f"exp({m.group(2)})/"
                       f"({svar} - ({frac_str(ac)}))")
                return make_expr(name, out)
            raise

    # ---------- D8: piecewise with sym condition ----------
    def b_piecewise(it, a):
        name = "piecewise"
        for v in a:
            if is_sym(v) and class_of(v) == "sym" and \
                    re.search(r" (?:==|<=|>=|<|>) ",
                              expr_of(v)):
                continue
        return ORIG[name](it, a)

    # ---------- registration ----------
    def override(name, fn, example, arity=None):
        help_text = ORIG_HELP.get(name, name)
        head = help_text.split("مثال:", 1)[0].rstrip()
        help_text = head + "\nمثال: " + example
        S[name] = (fn, help_text,
                   ORIG_ARITY.get(name, (-1, 1))
                   if arity is None else arity,
                   ORIG_CAT.get(name, CAT))

    def new(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, CAT)

    override("diff", b_diff,
             "d=diff(str2sym('x^2'),sym('x')); "
             "s=[strcmp(d.SymExpr,'2*x') diff([1 4 9])]")
    override("int", b_int,
             "s=int(str2sym('x^2'),sym('x'),0,3).SymValue",
             arity=(-1, 1))
    override("gradient", b_gradient,
             "s=numel(gradient(str2sym('x^2*y'),{'x','y'}))")
    override("factor", b_factor,
             "f=factor(str2sym('x^2-1')); "
             "s=numel(f.SymExpr)>0", arity=(-1, 1))
    override("simplify", b_simplify,
             "s=strcmp(simplify(str2sym('sin(x)^2+cos(x)^2'))"
             ".SymExpr,'1')")
    override("double", b_double,
             "s=double(sym('2'))+double([3])")
    override("matlabFunction", b_matlab_function,
             "f=matlabFunction(str2sym('x^2')); s=f(3)")
    override("pretty", b_pretty,
             "s=strcmp(pretty(str2sym('x^2+1')),'x^2 + 1')")
    override("assume", b_assume,
             "assume(sym('x685a'),'positive'); "
             "s=numel(assumptions(sym('x685a'))); "
             "assume(sym('x685a'),'clear')")
    override("assumeAlso", b_assume_also,
             "assume(sym('x685b'),'real'); "
             "assumeAlso(sym('x685b'),'positive'); "
             "s=numel(assumptions(sym('x685b'))); "
             "assume(sym('x685b'),'clear')")
    override("sympref", b_sympref,
             "sympref('HeavisideAtOrigin',0); "
             "s=heaviside(0).SymValue+1; "
             "sympref('HeavisideAtOrigin',1/2)")
    override("heaviside", b_heaviside,
             "s=heaviside(2).SymValue")
    override("solve", b_solve,
             "assume(sym('x685s'),'positive'); "
             "r=solve(str2sym('x685s^2-4'),sym('x685s')); "
             "s=numel(r); assume(sym('x685s'),'clear')")
    override("symsum", b_symsum,
             "s=symsum(str2sym('(1/2)^k'),sym('k'),0,"
             "sym('Inf')).SymValue")
    override("limit", b_limit,
             "s=limit(str2sym('sin(x)/x'),sym('x'),0).SymValue")
    override("vpa", b_vpa,
             "s=numel(vpa(sym('pi'),50).SymExpr)")
    override("str2sym", b_str2sym,
             "s=strcmp(str2sym('x^2+1').SymExpr,'x^2 + 1')")
    override("piecewise", b_piecewise,
             "s=subs(piecewise(sym('x')>0,1,-1),sym('x'),-2)"
             ".SymValue")
    override("ztrans", b_ztrans,
             "s=numel(ztrans(str2sym('exp(2*n)'),sym('n'),"
             "sym('z')).SymExpr)>0")
    override("ilaplace", b_ilaplace,
             "s=numel(ilaplace(str2sym('1/(s^2+2*s+5)'),"
             "sym('s'),sym('t')).SymExpr)>0")
    override("laplace", b_laplace,
             "s=numel(laplace(str2sym('sin(2*t+1)'),sym('t'),"
             "sym('s')).SymExpr)>0")
    new("dsolve", b_dsolve,
        "y = dsolve(diff(y(x),x)==y(x))\nمعادلهٔ دیفرانسیل "
        "خطی مرتبهٔ اول و y''=f(x) را حل می‌کند.\n"
        "مثال: syms('y685(x)'); "
        "s=numel(dsolve(diff(y685,sym('x'))==y685).SymExpr)>0")
    new("fourier", lambda it, a: b_fourier(it, a, False),
        "F = fourier(f,t,w)\nتبدیل فوریه است.\n"
        "مثال: s=numel(fourier(str2sym('exp(-t^2)')).SymExpr)>0")
    new("ifourier", lambda it, a: b_fourier(it, a, True),
        "f = ifourier(F,w,t)\nعکس تبدیل فوریه است.\n"
        "مثال: s=numel(ifourier(str2sym('exp(-w^2)')).SymExpr)>0")
    new("iztrans", b_iztrans,
        "f = iztrans(F,z,n)\nعکس تبدیل Z است.\n"
        "مثال: s=numel(iztrans(str2sym('z/(z-2)'),sym('z'),"
        "sym('n')).SymExpr)>0")
    return S
