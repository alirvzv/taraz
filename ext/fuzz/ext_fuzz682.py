"""گام ۶۸۲ — هستهٔ Symbolic Math Toolbox (لاین ۲).

نامزدها در PHASES-fa.md سنجیده شدند: RF و Antenna و Phased
Array و Radar و WLAN و 5G و Vehicle Network و UAV و Robotics
System و Navigation و Sensor Fusion و Medical Imaging و
Bioinformatics و Financial و Econometrics و Risk Management و
Wavelet و Curve Fitting و Global Optimization همگی در
PHASES هستند؛ Symbolic در PHASES صفر بار آمده و هستهٔ
فازینگ نشده بود و برداشته شد. در آغاز لاین شمار builtinها
۵۳۴۲ بود و غیبت هر ۴۵ نام زیر پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد؛ افزودهٔ این فایل دقیقاً ۴۵ است.
قراردادها از صفحات رسمی MathWorks خوانده شد: solve معادله
یا عبارت را می‌گیرد و عبارت یعنی برابر صفر
(https://au.mathworks.com/help/symbolic/sym.solve.html)؛
taylor(f,var) تا مرتبهٔ پنجم در صفر و پیش‌فرض Order برابر
۶ و ExpansionPoint نقطهٔ بسط است
(https://in.mathworks.com/help/symbolic/sym.taylor.html)؛
symsum(f,k,a,b) جمع سری و صورت برداری کران‌ها
(https://www.mathworks.com/help/releases/R2023a/symbolic/sym.symsum.html)؛
expand و collect و children و rewrite و partfrac و horner
و numden ابزار بازآرایی‌اند
(https://in.mathworks.com/help/symbolic/choose-function-to-rearrange-expression.html)؛
coeffs ضرایب را صعودی می‌دهد، برخلاف قرارداد نزولی
چندجمله‌ای‌های عددی. هستهٔ واقعی این فایل: تجزیه‌گر عبارت،
بسط دقیق چندجمله‌ای/گویا با کسر دقیق (Fraction)، مشتق
قاعده‌ای درونی، حل چندجمله‌ای و دستگاه خطی، تیلور، حد
گویا، لاپلاس و عکس آن و تبدیل Z چندجمله‌ای، جمع و ضرب
نمادین. عبارت نمادین ساختار با فیلدهای SymExpr و SymVars
و SymClass و SymValue است (D1). انحراف‌ها D1 تا D8 در
fuzz682-fa.md. ثبت با glob خودکار ext_*.py؛ mr.py دست
نخورد و هیچ نام موجودی override نمی‌شود (diff و int و
factor و simplify نام‌های عددی/گرافی موجودند، D2).
"""
import cmath
import math
import re
from fractions import Fraction

FUNCS = {"sin", "cos", "tan", "asin", "acos", "atan",
         "sinh", "cosh", "tanh", "exp", "log", "log10",
         "sqrt", "abs", "sign", "heaviside", "dirac",
         "factorial", "gamma"}
CONSTS = {"pi", "i"}


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    as_array = H["as_array"]
    text_of = H["text_of"]
    CellArray = H["CellArray"]
    StructArray = H["StructArray"]
    StringArray = H["StringArray"]
    multi_out = H["multi_out"]
    cat = "Symbolic Math Toolbox"

    ASSUME = {}          # var -> set of assumption strings
    PREFS = {"FloatingPointOutput": 0,
             "PolynomialDisplayStyle": "descend"}
    STATE = {"digits": 32}

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def one(x):
        return np.array([[float(x)]])

    # ---------- AST ----------
    # ('n',Fraction) ('v',name) ('add',tuple) ('mul',tuple)
    # ('pow',base,exp) ('f',name,arg) ('rel',op,l,r)
    # ('pw',((condstr,val),...)) condstr may be '' (otherwise)
    def N(x):
        return ("n", Fraction(x))

    def V(s):
        return ("v", s)

    def is_num(nd, val=None):
        return nd[0] == "n" and (val is None or nd[1] == val)

    def mk_add(terms):
        flat, const = [], Fraction(0)
        for t in terms:
            if t[0] == "add":
                flat.extend(t[1])
            elif t[0] == "n":
                const += t[1]
            else:
                flat.append(t)
        if const or not flat:
            flat.append(N(const))
        return flat[0] if len(flat) == 1 else ("add", tuple(flat))

    def mk_mul(factors):
        flat, const = [], Fraction(1)
        for t in factors:
            if t[0] == "mul":
                flat.extend(t[1])
            elif t[0] == "n":
                const *= t[1]
            else:
                flat.append(t)
        if const == 0:
            return N(0)
        if const != 1 or not flat:
            flat.insert(0, N(const))
        return flat[0] if len(flat) == 1 else ("mul", tuple(flat))

    def mk_pow(base, ex):
        if is_num(ex, 0):
            return N(1)
        if is_num(ex, 1):
            return base
        if base[0] == "n" and ex[0] == "n" \
                and ex[1].denominator == 1 and abs(ex[1]) <= 64:
            return N(base[1] ** int(ex[1]))
        if base[0] == "pow" and base[2][0] == "n" \
                and ex[0] == "n":
            return mk_pow(base[1], N(base[2][1] * ex[1]))
        return ("pow", base, ex)

    def neg(nd):
        return mk_mul([N(-1), nd])

    def sub(a, b):
        return mk_add([a, neg(b)])

    def div(a, b):
        return mk_mul([a, mk_pow(b, N(-1))])

    # ---------- parser ----------
    TOK = re.compile(
        r"\s*(?:(\d+\.\d*(?:[eE][+-]?\d+)?|\.\d+(?:[eE][+-]?\d+)?"
        r"|\d+(?:[eE][+-]?\d+)?)|([A-Za-z]\w*)|"
        r"(==|<=|>=|\.\^|\.\*|\./|[-+*/^(),<>]))")

    def parse(name, text):
        toks, pos = [], 0
        text = text.strip()
        while pos < len(text):
            m = TOK.match(text, pos)
            if not m:
                err(name, f"عبارت خوانده نشد: {text[pos:pos+12]}")
            pos = m.end()
            if m.group(1):
                toks.append(("num", m.group(1)))
            elif m.group(2):
                toks.append(("id", m.group(2)))
            else:
                toks.append(("op", m.group(3)))
        toks.append(("end", ""))
        idx = [0]

        def peek():
            return toks[idx[0]]

        def take():
            t = toks[idx[0]]
            idx[0] += 1
            return t

        def expect(op):
            if take() != ("op", op):
                err(name, f"در عبارت {op} انتظار می‌رفت")

        def p_rel():
            left = p_add()
            if peek()[0] == "op" and peek()[1] in (
                    "==", "<=", ">=", "<", ">"):
                op = take()[1]
                return ("rel", op, left, p_add())
            return left

        def p_add():
            terms = [p_mul()]
            while peek() in (("op", "+"), ("op", "-")):
                op = take()[1]
                t = p_mul()
                terms.append(t if op == "+" else neg(t))
            return mk_add(terms)

        def p_mul():
            factors = [p_pow()]
            while True:
                if peek() in (("op", "*"), ("op", ".*")):
                    take()
                    factors.append(p_pow())
                elif peek() in (("op", "/"), ("op", "./")):
                    take()
                    factors.append(mk_pow(p_pow(), N(-1)))
                elif peek()[0] in ("num", "id") or \
                        peek() == ("op", "("):
                    factors.append(p_pow())   # implicit product
                else:
                    break
            return mk_mul(factors)

        def p_pow():
            if peek() == ("op", "-"):
                take()
                return neg(p_pow())
            if peek() == ("op", "+"):
                take()
                return p_pow()
            base = p_atom()
            if peek() in (("op", "^"), ("op", ".^")):
                take()
                return mk_pow(base, p_pow())
            return base

        def p_atom():
            kind, val = take()
            if kind == "num":
                return N(Fraction(val).limit_denominator(10 ** 12)
                         if any(c in val for c in ".eE")
                         else Fraction(int(val)))
            if kind == "id":
                if peek() == ("op", "("):
                    take()
                    args = []
                    if peek() != ("op", ")"):
                        args.append(p_rel())
                        while peek() == ("op", ","):
                            take()
                            args.append(p_rel())
                    expect(")")
                    if val == "piecewise":
                        return pw_node(name, args)
                    if val == "kroneckerDelta":
                        if len(args) == 1:
                            args = [args[0], N(0)]
                        return ("f", "kroneckerDelta",
                                mk_add([args[0], neg(args[1])]))
                    if len(args) != 1:
                        err(name, f"{val} یک آرگومان می‌گیرد")
                    return ("f", val, args[0])
                return V(val)
            if (kind, val) == ("op", "("):
                nd = p_rel()
                expect(")")
                return nd
            err(name, "عبارت ناقص است")

        nd = p_rel()
        if peek()[0] != "end":
            err(name, "پس از عبارت نویسهٔ اضافی هست")
        return nd

    def pw_node(name, args):
        pairs = []
        i = 0
        while i < len(args):
            if args[i][0] == "rel" and i + 1 < len(args):
                pairs.append((node_str(args[i]), args[i + 1]))
                i += 2
            elif i == len(args) - 1:
                pairs.append(("", args[i]))
                i += 1
            else:
                err(name, "piecewise(cond,val,...) است")
        return ("pw", tuple(pairs))

    # ---------- canonical polynomial expansion ----------
    def atom_str(nd):
        if nd[0] == "v":
            return nd[1]
        if nd[0] == "f":
            return f"{nd[1]}({canon_str(nd[2])})"
        if nd[0] == "pow":
            b, e = nd[1], nd[2]
            bs = canon_str(b)
            if b[0] in ("add", "mul", "rel"):
                bs = f"({bs})"
            es = canon_str(e)
            return f"{bs}^({es})" if e[0] != "n" or \
                e[1].denominator != 1 else f"{bs}^{int(e[1])}"
        return f"({canon_str(nd)})"

    def poly(nd):
        """dict monomial->Fraction; monomial=tuple((atom,exp))"""
        k = nd[0]
        if k == "n":
            return {(): nd[1]} if nd[1] else {}
        if k == "v":
            return {((nd[1], 1),): Fraction(1)}
        if k == "add":
            out = {}
            for t in nd[1]:
                for m, c in poly(t).items():
                    out[m] = out.get(m, Fraction(0)) + c
            return {m: c for m, c in out.items() if c}
        if k == "mul":
            out = {(): Fraction(1)}
            for t in nd[1]:
                tp, new = poly(t), {}
                for m1, c1 in out.items():
                    for m2, c2 in tp.items():
                        d = dict(m1)
                        for a, e in m2:
                            d[a] = d.get(a, 0) + e
                            if d[a] == 0:
                                del d[a]
                        m = tuple(sorted(d.items()))
                        new[m] = new.get(m, Fraction(0)) + c1 * c2
                out = {m: c for m, c in new.items() if c}
                if not out:
                    break
            return out
        if k == "pow":
            base, ex = nd[1], nd[2]
            if ex[0] == "n" and ex[1].denominator == 1:
                e = int(ex[1])
                bp = poly(base)
                if e >= 0:
                    out = {(): Fraction(1)}
                    for _ in range(e):
                        out = _poly_mul(out, bp)
                    return out
                if len(bp) == 1:
                    (m, c), = bp.items()
                    inv = tuple(sorted((a, e2 * e) for a, e2 in m))
                    return {inv: c ** e}
            if ex[0] == "n" and ex[1] == Fraction(1, 2):
                return poly(("f", "sqrt", base))
            return {((atom_str(nd), 1),): Fraction(1)}
        if k == "f":
            fname, arg = nd[1], nd[2]
            if arg[0] == "n":
                v = arg[1]
                if fname == "exp" and v == 0:
                    return {(): Fraction(1)}
                if fname == "sin" and v == 0:
                    return {}
                if fname == "cos" and v == 0:
                    return {(): Fraction(1)}
                if fname == "log" and v == 1:
                    return {}
                if fname == "sqrt" and v >= 0:
                    r = int(math.isqrt(v.numerator))
                    s = int(math.isqrt(v.denominator))
                    if r * r == v.numerator and \
                            s * s == v.denominator:
                        return {(): Fraction(r, s)}
                if fname == "abs":
                    return {(): abs(v)}
                if fname == "heaviside":
                    return {(): Fraction(1) if v > 0 else
                            Fraction(0) if v < 0 else Fraction(1, 2)}
                if fname == "dirac" and v != 0:
                    return {}
                if fname == "kroneckerDelta":
                    return {(): Fraction(1) if v == 0
                            else Fraction(0)}
                if fname == "factorial" and v.denominator == 1 \
                        and 0 <= v <= 20:
                    return {(): Fraction(math.factorial(int(v)))}
            if fname == "sqrt" and arg[0] == "pow" \
                    and arg[2] == N(2):
                return poly(("f", "abs", arg[1]))
            return {((atom_str(nd), 1),): Fraction(1)}
        if k == "rel":
            return {((atom_str(nd), 1),): Fraction(1)}
        if k == "pw":
            return {((atom_str(nd), 1),): Fraction(1)}
        return {((atom_str(nd), 1),): Fraction(1)}

    def _poly_mul(p1, p2):
        new = {}
        for m1, c1 in p1.items():
            for m2, c2 in p2.items():
                d = dict(m1)
                for a, e in m2:
                    d[a] = d.get(a, 0) + e
                    if d[a] == 0:
                        del d[a]
                m = tuple(sorted(d.items()))
                new[m] = new.get(m, Fraction(0)) + c1 * c2
        return {m: c for m, c in new.items() if c}

    def poly_node(p):
        terms = []
        for m, c in p.items():
            factors = [N(c)]
            for a, e in m:
                factors.append(mk_pow(parse("sym", a), N(e)))
            terms.append(mk_mul(factors))
        return mk_add(terms) if terms else N(0)

    def frac_str(c):
        return str(c.numerator) if c.denominator == 1 else \
            f"{c.numerator}/{c.denominator}"

    def term_str(m, c, first):
        negt = c < 0
        ac = abs(c)
        atoms = []
        for a, e in m:
            atoms.append(a if e == 1 else f"{a}^{e}" if e > 0
                         else f"{a}^({e})")
        if not atoms:
            body = frac_str(ac)
        elif ac == 1:
            body = "*".join(atoms)
        elif ac.denominator == 1:
            body = f"{ac.numerator}*" + "*".join(atoms)
        else:
            body = f"({frac_str(ac)})*" + "*".join(atoms)
        if first:
            return ("-" if negt else "") + body
        return (" - " if negt else " + ") + body

    def poly_str(p):
        if not p:
            return "0"
        ascend = PREFS["PolynomialDisplayStyle"] == "ascend"
        items = sorted(
            p.items(),
            key=lambda kv: (sum(e for _, e in kv[0]),
                             tuple(a for a, _ in kv[0])),
            reverse=not ascend)
        return "".join(term_str(m, c, i == 0)
                       for i, (m, c) in enumerate(items))

    def canon_str(nd):
        if nd[0] == "rel":
            return f"{canon_str(nd[2])} {nd[1]} {canon_str(nd[3])}"
        if nd[0] == "pw":
            parts = []
            for cond, val in nd[1]:
                if cond:
                    parts += [cond, canon_str(val)]
                else:
                    parts.append(canon_str(val))
            return "piecewise(" + ", ".join(parts) + ")"
        return poly_str(poly(nd))

    def node_str(nd):
        k = nd[0]
        if k == "n":
            return frac_str(nd[1])
        if k == "v":
            return nd[1]
        if k == "add":
            return canon_str(nd)
        if k == "mul":
            parts = []
            for t in nd[1]:
                s = node_str(t)
                if t[0] == "add":
                    s = f"({s})"
                parts.append(s)
            return "*".join(parts)
        if k == "pow":
            return atom_str(nd)
        if k == "f":
            return f"{nd[1]}({canon_str(nd[2])})"
        return canon_str(nd)

    def vars_of(nd):
        out = set()
        k = nd[0]
        if k == "v":
            if nd[1] not in CONSTS:
                out.add(nd[1])
        elif k in ("add", "mul"):
            for t in nd[1]:
                out |= vars_of(t)
        elif k == "pow":
            out |= vars_of(nd[1]) | vars_of(nd[2])
        elif k == "f":
            out |= vars_of(nd[2])
        elif k == "rel":
            out |= vars_of(nd[2]) | vars_of(nd[3])
        elif k == "pw":
            for cond, val in nd[1]:
                if cond:
                    out |= vars_of(parse("sym", cond))
                out |= vars_of(val)
        return out

    def default_var(nd):
        vs = vars_of(nd)
        if not vs:
            return "x"
        for pref in "xyzwtsnk":
            if pref in vs:
                return pref
        return sorted(vs)[0]

    # ---------- numeric evaluation ----------
    def eval_num(nd, env=None):
        env = env or {}
        k = nd[0]
        if k == "n":
            return complex(nd[1])
        if k == "v":
            if nd[1] == "pi":
                return complex(math.pi)
            if nd[1] == "i":
                return 1j
            if nd[1] in env:
                return complex(env[nd[1]])
            raise KeyError(nd[1])
        if k == "add":
            return sum(eval_num(t, env) for t in nd[1])
        if k == "mul":
            out = 1 + 0j
            for t in nd[1]:
                out *= eval_num(t, env)
            return out
        if k == "pow":
            return eval_num(nd[1], env) ** eval_num(nd[2], env)
        if k == "f":
            x = eval_num(nd[2], env)
            fn = {"sin": cmath.sin, "cos": cmath.cos,
                  "tan": cmath.tan, "asin": cmath.asin,
                  "acos": cmath.acos, "atan": cmath.atan,
                  "sinh": cmath.sinh, "cosh": cmath.cosh,
                  "tanh": cmath.tanh, "exp": cmath.exp,
                  "log": cmath.log, "sqrt": cmath.sqrt,
                  "abs": lambda z: complex(abs(z)),
                  "sign": lambda z: complex(
                      (z.real > 0) - (z.real < 0)),
                  "heaviside": lambda z: complex(
                      1 if z.real > 0 else 0 if z.real < 0
                      else 0.5),
                  "dirac": lambda z: complex(
                      math.inf if z == 0 else 0),
                  "kroneckerDelta": lambda z: complex(
                      1 if z == 0 else 0),
                  "factorial": lambda z: complex(
                      math.gamma(z.real + 1)),
                  "gamma": lambda z: complex(
                      math.gamma(z.real)),
                  "log10": cmath.log10}.get(nd[1])
            if fn is None:
                raise KeyError(nd[1])
            return fn(x)
        if k == "pw":
            for cond, val in nd[1]:
                if not cond:
                    return eval_num(val, env)
                c = parse("sym", cond)
                l, r = eval_num(c[2], env), eval_num(c[3], env)
                ok = {"==": l == r, "<": l.real < r.real,
                      ">": l.real > r.real,
                      "<=": l.real <= r.real,
                      ">=": l.real >= r.real}[c[1]]
                if ok:
                    return eval_num(val, env)
            raise KeyError("piecewise")
        raise KeyError(k)

    # ---------- struct wrapper ----------
    def sym_struct(nd, cls="sym", args=None, expr=None):
        fields = {"SymExpr": expr if expr is not None
                  else canon_str(nd),
                  "SymVars": CellArray(
                      [sorted(vars_of(nd))] if vars_of(nd)
                      else [[]]),
                  "SymClass": cls,
                  "SymValue": np.zeros((0, 0))}
        try:
            v = eval_num(nd)
            fields["SymValue"] = np.array(
                [[v.real]]) if abs(v.imag) < 1e-15 else \
                np.array([[v]])
        except Exception:
            pass
        if args is not None:
            fields["SymArgs"] = CellArray([list(args)])
        return StructArray(list(fields), [[fields]])

    def is_sym(v):
        return isinstance(v, StructArray) and v.data and \
            v.data[0] and isinstance(v.data[0][0], dict) and \
            "SymExpr" in v.data[0][0]

    def to_node(name, v):
        # Gholam (step 1507): core SymExpr (elementary dispatch
        # on sym, ezplot) converts through its text, the same
        # bridge the struct representation already used.
        _SymExpr = H.get("SymExpr")
        if _SymExpr is not None and isinstance(v, _SymExpr):
            return parse(name, H["sym_text"](v))
        t = text_of(v)
        if t is not None:
            return parse(name, t)
        if is_sym(v):
            return parse(name, v.data[0][0]["SymExpr"])
        if isinstance(v, (CellArray, StringArray)):
            err(name, "سلول در این‌جا عبارت نیست")
        a = np.asarray(as_array(v), dtype=complex).ravel()
        if a.size != 1:
            err(name, "اسکالر یا عبارت نمادین لازم است")
        if abs(a[0].imag) > 0:
            return mk_add([N(Fraction(a[0].real)
                               .limit_denominator(10 ** 9)),
                           mk_mul([N(Fraction(a[0].imag)
                                       .limit_denominator(10 ** 9)),
                                   V("i")])])
        return N(Fraction(a[0].real).limit_denominator(10 ** 9))

    def var_name(name, v):
        nd = to_node(name, v)
        if nd[0] != "v":
            err(name, "متغیر نمادین لازم است")
        return nd[1]

    def cell_texts(v):
        t = text_of(v)
        if t is not None:
            return [t.strip()]
        if is_sym(v):
            return [v.data[0][0]["SymExpr"]]
        if isinstance(v, (CellArray, StringArray)):
            out = []
            for row in v.data:
                for x in row:
                    tx = text_of(x)
                    if tx is None and is_sym(x):
                        tx = x.data[0][0]["SymExpr"]
                    if tx is None:
                        return None
                    out.append(tx.strip())
            return out
        return None

    def num_scalar(name, v, what="ورودی"):
        if text_of(v) is not None or is_sym(v):
            nd = to_node(name, v)
            try:
                return eval_num(nd).real
            except Exception:
                err(name, f"{what} عددی است")
        a = np.asarray(as_array(v), dtype=float).ravel()
        if a.size != 1:
            err(name, f"{what} اسکالر است")
        return float(a[0])

    def pairs(name, args):
        if len(args) % 2:
            err(name, "Name,Value جفت است")
        return [(text_of(args[i]).strip()
                 if text_of(args[i]) else err(name, "Name رشته است"),
                 args[i + 1]) for i in range(0, len(args), 2)]

    # ---------- derivative (internal; diff name is numeric) --
    def deriv(name, nd, var):
        k = nd[0]
        if k == "n":
            return N(0)
        if k == "v":
            return N(1) if nd[1] == var else N(0)
        if k == "add":
            return mk_add([deriv(name, t, var) for t in nd[1]])
        if k == "mul":
            terms = []
            for i, t in enumerate(nd[1]):
                factors = [deriv(name, t, var)] + \
                    [u for j, u in enumerate(nd[1]) if j != i]
                terms.append(mk_mul(factors))
            return mk_add(terms)
        if k == "pow":
            base, ex = nd[1], nd[2]
            if ex[0] == "n":
                return mk_mul([N(ex[1]),
                               mk_pow(base, N(ex[1] - 1)),
                               deriv(name, base, var)])
            if base[0] == "n":
                return mk_mul([nd, ("f", "log", base),
                               deriv(name, ex, var)])
            err(name, "مشتق توان کلی در این هسته نیست (D3)")
        if k == "f":
            f, u = nd[1], nd[2]
            du = deriv(name, u, var)
            rules = {
                "sin": lambda: ("f", "cos", u),
                "cos": lambda: neg(("f", "sin", u)),
                "tan": lambda: div(N(1),
                                   mk_pow(("f", "cos", u), N(2))),
                "exp": lambda: ("f", "exp", u),
                "log": lambda: div(N(1), u),
                "sqrt": lambda: div(N(1), mk_mul(
                    [N(2), ("f", "sqrt", u)])),
                "asin": lambda: div(N(1), ("f", "sqrt",
                    sub(N(1), mk_pow(u, N(2))))),
                "acos": lambda: neg(div(N(1), ("f", "sqrt",
                    sub(N(1), mk_pow(u, N(2)))))),
                "atan": lambda: div(N(1), mk_add(
                    [N(1), mk_pow(u, N(2))])),
                "sinh": lambda: ("f", "cosh", u),
                "cosh": lambda: ("f", "sinh", u),
                "tanh": lambda: div(N(1), mk_pow(
                    ("f", "cosh", u), N(2))),
                "abs": lambda: ("f", "sign", u),
                "heaviside": lambda: ("f", "dirac", u),
            }
            if f not in rules:
                err(name, f"مشتق {f} در این هسته نیست (D3)")
            return mk_mul([rules[f](), du])
        err(name, "مشتق این عبارت در این هسته نیست (D3)")

    def subst(nd, mapping):
        k = nd[0]
        if k == "v":
            return mapping.get(nd[1], nd)
        if k in ("add", "mul"):
            parts = [subst(t, mapping) for t in nd[1]]
            return mk_add(parts) if k == "add" else mk_mul(parts)
        if k == "pow":
            return mk_pow(subst(nd[1], mapping),
                          subst(nd[2], mapping))
        if k == "f":
            return ("f", nd[1], subst(nd[2], mapping))
        if k == "rel":
            return ("rel", nd[1], subst(nd[2], mapping),
                    subst(nd[3], mapping))
        if k == "pw":
            return ("pw", tuple(
                (canon_str(subst(parse("sym", c), mapping))
                 if c else "", subst(v, mapping))
                for c, v in nd[1]))
        return nd

    # ---------- univariate rational helpers ----------
    def p_trim(p):
        p = list(p)
        while len(p) > 1 and p[-1] == 0:
            p.pop()
        return p or [Fraction(0)]

    def p_add(a, b, s=1):
        n = max(len(a), len(b))
        return p_trim([(a[i] if i < len(a) else 0) +
                       s * (b[i] if i < len(b) else 0)
                       for i in range(n)])

    def p_mul(a, b):
        out = [Fraction(0)] * (len(a) + len(b) - 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                out[i + j] += x * y
        return p_trim(out)

    def p_divmod(a, b):
        a, b = p_trim(a[:]), p_trim(b)
        if b == [Fraction(0)]:
            raise ZeroDivisionError
        q = [Fraction(0)] * max(1, len(a) - len(b) + 1)
        while len(a) >= len(b) and a != [Fraction(0)]:
            k = len(a) - len(b)
            c = a[-1] / b[-1]
            q[k] = c
            subp = [Fraction(0)] * k + [c * x for x in b]
            a = p_add(a, subp, -1)
            if len(a) < len(b):
                break
        return p_trim(q), p_trim(a)

    def p_eval(p, x):
        out = Fraction(0)
        for c in reversed(p):
            out = out * x + c
        return out

    def p_deriv(p):
        return p_trim([i * p[i] for i in range(1, len(p))]
                      or [Fraction(0)])

    def p_gcd(a, b):
        a, b = p_trim(a[:]), p_trim(b[:])
        while b != [Fraction(0)]:
            _q, r = p_divmod(a, b)
            a, b = b, r
        if a[-1] != 0:
            a = [x / a[-1] for x in a]
        return a

    def reduce_rat(num, den):
        if num == [Fraction(0)]:
            return num, [Fraction(1)]
        g = p_gcd(num, den)
        if len(g) > 1:
            num, _ = p_divmod(num, g)
            den, _ = p_divmod(den, g)
        if den[-1] < 0:
            num = [-x for x in num]
            den = [-x for x in den]
        return p_trim(num), p_trim(den)

    def rat_of(nd, var):
        """(num,den) ascending Fraction lists or None"""
        k = nd[0]
        if k == "n":
            return [nd[1]], [Fraction(1)]
        if k == "v":
            if nd[1] == var:
                return [Fraction(0), Fraction(1)], [Fraction(1)]
            return None
        if k == "add":
            num, den = [Fraction(0)], [Fraction(1)]
            for t in nd[1]:
                r = rat_of(t, var)
                if r is None:
                    return None
                num = p_add(p_mul(num, r[1]), p_mul(r[0], den))
                den = p_mul(den, r[1])
            return num, den
        if k == "mul":
            num, den = [Fraction(1)], [Fraction(1)]
            for t in nd[1]:
                r = rat_of(t, var)
                if r is None:
                    return None
                num, den = p_mul(num, r[0]), p_mul(den, r[1])
            return num, den
        if k == "pow" and nd[2][0] == "n" \
                and nd[2][1].denominator == 1:
            r = rat_of(nd[1], var)
            if r is None:
                return None
            e = int(nd[2][1])
            num, den = [Fraction(1)], [Fraction(1)]
            for _ in range(abs(e)):
                num, den = p_mul(num, r[0]), p_mul(den, r[1])
            return (num, den) if e >= 0 else (den, num)
        if k == "f" and not vars_of(nd):
            try:
                v = eval_num(nd)
            except Exception:
                return None
            if abs(v.imag) > 1e-12:
                return None
            return [Fraction(v.real).limit_denominator(10 ** 9)], \
                [Fraction(1)]
        return None

    def plist_str(p, var):
        return poly_str({((var, i),) if i else (): c
                         for i, c in enumerate(p) if c})

    def rat_str(num, den, var):
        if den == [Fraction(1)]:
            return plist_str(num, var)
        return f"({plist_str(num, var)})/({plist_str(den, var)})"

    def divisors(n):
        n = abs(int(n))
        return [d for d in range(1, n + 1) if n % d == 0] or [1]

    def rational_roots(p):
        """[(root,mult)], remaining poly"""
        p = p_trim(p[:])
        roots = []
        while len(p) > 1:
            if p[0] == 0:
                r = Fraction(0)
            else:
                r = None
                for pn in divisors(p[0].numerator):
                    for qd in divisors(p[-1].denominator *
                                       p[0].denominator):
                        for s in (1, -1):
                            cand = Fraction(s * pn, qd)
                            if p_eval(p, cand) == 0:
                                r = cand
                                break
                        if r is not None:
                            break
                    if r is not None:
                        break
                if r is None:
                    break
            q, rem = p_divmod(p, [-r, Fraction(1)])
            if rem != [Fraction(0)]:
                break
            p = q
            if roots and roots[-1][0] == r:
                roots[-1] = (r, roots[-1][1] + 1)
            else:
                roots.append((r, 1))
        return roots, p

    def solve_linear(rows, rhs):
        """Fraction Gaussian elimination; None if singular"""
        n = len(rhs)
        M = [list(rows[i]) + [rhs[i]] for i in range(n)]
        for col in range(n):
            piv = next((r for r in range(col, n)
                        if M[r][col] != 0), None)
            if piv is None:
                return None
            M[col], M[piv] = M[piv], M[col]
            pv = M[col][col]
            M[col] = [x / pv for x in M[col]]
            for r in range(n):
                if r != col and M[r][col]:
                    f = M[r][col]
                    M[r] = [x - f * y for x, y in zip(M[r], M[col])]
        return [M[i][n] for i in range(n)]

    def partial_fractions(name, num, den):
        """-> (poly_part, [(kind,root_or_quad,power,coeffs)])"""
        q, rem = p_divmod(num, den)
        roots, rest = rational_roots(den)
        # rest: constant, or one irreducible quadratic (maybe ^1)
        quad = None
        if len(rest) == 3:
            quad = rest
        elif len(rest) > 1:
            err(name, "مخرج با عامل درجه‌بالای تحویل‌ناپذیر "
                      "در این هسته نیست (D3)")
        unknowns = []   # (basis_num_poly, descriptor)
        for r, mult in roots:
            for k in range(1, mult + 1):
                factor = [Fraction(1)]
                for _ in range(k):
                    factor = p_mul(factor, [-r, Fraction(1)])
                basis, rr = p_divmod(den, factor)
                unknowns.append((basis, ("lin", r, k)))
        if quad is not None:
            basis, rr = p_divmod(den, quad)
            unknowns.append((p_mul(basis, [Fraction(0),
                                           Fraction(1)]),
                             ("quadB", quad, 1)))
            unknowns.append((basis, ("quadC", quad, 1)))
        if not unknowns:
            return q, []
        deg = len(den) - 1
        rows = [[(b[i] if i < len(b) else Fraction(0))
                 for b, _ in unknowns] for i in range(deg)]
        rhs = [(rem[i] if i < len(rem) else Fraction(0))
               for i in range(deg)]
        sol = solve_linear(rows, rhs)
        if sol is None:
            err(name, "تجزیهٔ کسر جزئی حل نشد")
        return q, [(desc, sol[i])
                   for i, (_b, desc) in enumerate(unknowns)]

    # ---------- sym / syms / str2sym ----------
    def b_sym(it, a):
        name = "sym"
        if not 1 <= len(a) <= 2:
            err(name, "sym(x) یا sym('x') یا sym('x','real')")
        t = text_of(a[0])
        if t is not None:
            t = t.strip()
            if len(a) == 2 and text_of(a[1]) is None:
                # sym('x',[1 3]) -> cell of x1..xn
                dims = np.asarray(as_array(a[1]),
                                  dtype=float).ravel()
                if dims.size != 2 or not re.fullmatch(r"\w+", t):
                    err(name, "sym('x',[m n]) است")
                rows = []
                for i in range(1, int(dims[0]) + 1):
                    row = []
                    for j in range(1, int(dims[1]) + 1):
                        suffix = str(j) if dims[0] == 1 else \
                            f"{i}_{j}"
                        row.append(sym_struct(V(t + suffix)))
                    rows.append(row)
                return CellArray(rows)
            if len(a) == 2:
                mode = text_of(a[1]).strip()
                if mode not in ("real", "positive", "integer",
                                "rational", "clear"):
                    err(name, "فرض sym از real/positive/integer/"
                              "rational/clear است")
                if re.fullmatch(r"\w+", t):
                    if mode == "clear":
                        ASSUME.pop(t, None)
                    else:
                        ASSUME[t] = {mode}
            return sym_struct(parse(name, t))
        if is_sym(a[0]):
            return a[0]
        arr = np.asarray(as_array(a[0]), dtype=complex)
        if arr.size == 1:
            return sym_struct(to_node(name, a[0]))
        rows = [[sym_struct(to_node(name, one(v.real)))
                 for v in row] for row in arr]
        return CellArray(rows)

    def b_syms(it, a):
        name = "syms"
        if not a:
            err(name, "syms('x','y') است (صورت دستوری D1)")
        texts = []
        for v in a:
            tx = cell_texts(v)
            if tx is None:
                err(name, "نام‌ها رشته‌اند")
            texts.extend(tx)
        mode = None
        if texts and texts[-1] in ("real", "positive",
                                   "integer", "rational",
                                   "clear"):
            mode = texts.pop()
        out = []
        for t in texts:
            for piece in t.replace(",", " ").split():
                m = re.fullmatch(r"(\w+)\(([\w,]+)\)", piece)
                if m:
                    args = m.group(2).split(",")
                    nd = ("f", m.group(1),
                          V(args[0]) if len(args) == 1
                          else mk_add([V(x) for x in args]))
                    st = sym_struct(nd, cls="symfun", args=args,
                                    expr=f"{m.group(1)}"
                                         f"({','.join(args)})")
                    it.env[m.group(1)] = st
                    out.append(st)
                    continue
                if not re.fullmatch(r"\w+", piece):
                    err(name, f"نام نامعتبر {piece}")
                if mode == "clear":
                    ASSUME.pop(piece, None)
                elif mode:
                    ASSUME[piece] = {mode}
                st = sym_struct(V(piece))
                it.env[piece] = st
                out.append(st)
        return CellArray([out])

    def b_str2sym(it, a):
        if len(a) != 1 or text_of(a[0]) is None:
            err("str2sym", "str2sym('x^2 + 1') است")
        return sym_struct(parse("str2sym", text_of(a[0])))

    def b_symvar(it, a):
        name = "symvar"
        if not 1 <= len(a) <= 2:
            err(name, "symvar(expr[,n]) است")
        nd = to_node(name, a[0])
        vs = sorted(vars_of(nd))
        if len(a) == 2:
            n = int(num_scalar(name, a[1], "n"))
            if n == 1:
                vs = [default_var(nd)] if vs else []
            else:
                vs = vs[:n]
        return CellArray([vs] if vs else [[]])

    # ---------- rearrangement ----------
    def b_expand(it, a):
        if len(a) != 1:
            err("expand", "expand(expr) است")
        nd = to_node("expand", a[0])
        # trig/exp of sums expand first
        def ex(node):
            if node[0] == "f" and node[2][0] == "add" and \
                    len(node[2][1]) == 2:
                u, v = node[2][1]
                if node[1] == "sin":
                    return mk_add([mk_mul([("f", "sin", u),
                                           ("f", "cos", v)]),
                                   mk_mul([("f", "cos", u),
                                           ("f", "sin", v)])])
                if node[1] == "cos":
                    return mk_add([mk_mul([("f", "cos", u),
                                           ("f", "cos", v)]),
                                   neg(mk_mul([("f", "sin", u),
                                               ("f", "sin", v)]))])
                if node[1] == "exp":
                    return mk_mul([("f", "exp", u),
                                   ("f", "exp", v)])
            if node[0] in ("add", "mul"):
                parts = [ex(t) for t in node[1]]
                return mk_add(parts) if node[0] == "add" \
                    else mk_mul(parts)
            if node[0] == "pow":
                return mk_pow(ex(node[1]), ex(node[2]))
            return node
        return sym_struct(ex(nd))

    def coeffs_in_var(nd, var):
        """dict power -> node (coefficient in other vars/atoms)"""
        out = {}
        for m, c in poly(nd).items():
            d = dict(m)
            power = d.pop(var, 0)
            if power < 0:
                return None
            rest = tuple(sorted(d.items()))
            out.setdefault(power, {})[rest] = \
                out.setdefault(power, {}).get(rest, Fraction(0)) + c
        return {k: poly_node(v) for k, v in out.items()}

    def b_collect(it, a):
        name = "collect"
        if not 1 <= len(a) <= 2:
            err(name, "collect(expr[,var]) است")
        nd = to_node(name, a[0])
        var = var_name(name, a[1]) if len(a) == 2 \
            else default_var(nd)
        by = coeffs_in_var(nd, var)
        if by is None:
            err(name, "توان منفی collect نمی‌شود")
        parts = []
        for power in sorted(by, reverse=True):
            c = canon_str(by[power])
            if power == 0:
                parts.append(c)
            elif power == 1:
                parts.append(f"({c})*{var}" if c not in ("1", "-1")
                             else f"{var}" if c == "1"
                             else f"-{var}")
            else:
                parts.append(f"({c})*{var}^{power}"
                             if c not in ("1", "-1")
                             else f"{var}^{power}" if c == "1"
                             else f"-{var}^{power}")
        expr = " + ".join(parts).replace("+ -", "- ") or "0"
        return sym_struct(parse(name, expr), expr=expr)

    def b_horner(it, a):
        name = "horner"
        if not 1 <= len(a) <= 2:
            err(name, "horner(expr[,var]) است")
        nd = to_node(name, a[0])
        var = var_name(name, a[1]) if len(a) == 2 \
            else default_var(nd)
        by = coeffs_in_var(nd, var)
        if by is None or not by:
            err(name, "horner چندجمله‌ای می‌خواهد")
        deg = max(by)
        expr = canon_str(by.get(deg, N(0)))
        for power in range(deg - 1, -1, -1):
            c = canon_str(by.get(power, N(0)))
            expr = f"{var}*({expr}) + ({c})"
        return sym_struct(parse(name, expr), expr=expr)

    def b_coeffs(it, a):
        name = "coeffs"
        if not 1 <= len(a) <= 2:
            err(name, "coeffs(p[,var]) است")
        nd = to_node(name, a[0])
        if len(a) == 2:
            var = var_name(name, a[1])
            by = coeffs_in_var(nd, var)
            if by is None:
                err(name, "coeffs چندجمله‌ای می‌خواهد")
            deg = max(by) if by else 0
            coeffs = [by.get(i, N(0)) for i in range(deg + 1)]
            terms = [mk_pow(V(var), N(i)) for i in range(deg + 1)]
        else:
            items = sorted(poly(nd).items(),
                           key=lambda kv: (sum(e for _, e in kv[0]),
                                           kv[0]))
            coeffs = [N(c) for _m, c in items]
            terms = [poly_node({m: Fraction(1)})
                     for m, _c in items]
        if all(c[0] == "n" for c in coeffs):
            carr = np.array([[float(c[1]) for c in coeffs]])
        else:
            carr = CellArray([[sym_struct(c) for c in coeffs]])
        tarr = CellArray([[sym_struct(t) for t in terms]])
        return multi_out(it, [carr, tarr])

    def b_polydeg(it, a):
        name = "polynomialDegree"
        if not 1 <= len(a) <= 2:
            err(name, "polynomialDegree(p[,var]) است")
        nd = to_node(name, a[0])
        p = poly(nd)
        if not p:
            return one(-math.inf)
        if len(a) == 2:
            var = var_name(name, a[1])
            deg = max(dict(m).get(var, 0) for m in p)
        else:
            deg = max(sum(e for _x, e in m) for m in p)
        return one(deg)

    def b_numden(it, a):
        name = "numden"
        if len(a) != 1:
            err(name, "[n,d] = numden(expr) است")
        nd = to_node(name, a[0])
        var = default_var(nd)
        r = rat_of(nd, var) if len(vars_of(nd)) <= 1 else None
        if r is not None:
            r = reduce_rat(r[0], r[1])
            num = parse(name, plist_str(r[0], var))
            den = parse(name, plist_str(r[1], var))
        elif nd[0] == "mul":
            num_f = [t for t in nd[1]
                     if not (t[0] == "pow" and t[2][0] == "n"
                             and t[2][1] < 0)]
            den_f = [mk_pow(t[1], N(-t[2][1])) for t in nd[1]
                     if t[0] == "pow" and t[2][0] == "n"
                     and t[2][1] < 0]
            num = mk_mul(num_f) if num_f else N(1)
            den = mk_mul(den_f) if den_f else N(1)
        else:
            num, den = nd, N(1)
        return multi_out(it, [sym_struct(num), sym_struct(den)])

    def b_partfrac(it, a):
        name = "partfrac"
        if not 1 <= len(a) <= 2:
            err(name, "partfrac(expr[,var]) است")
        nd = to_node(name, a[0])
        var = var_name(name, a[1]) if len(a) == 2 \
            else default_var(nd)
        r = rat_of(nd, var)
        if r is None:
            err(name, "partfrac عبارت گویای تک‌متغیره می‌خواهد")
        r = reduce_rat(r[0], r[1])
        q, terms = partial_fractions(name, r[0], r[1])
        parts = []
        if q != [Fraction(0)]:
            parts.append(plist_str(q, var))
        quad_terms = {}
        for desc, coeff in terms:
            if coeff == 0:
                continue
            if desc[0] == "lin":
                _k, root, power = desc
                base = var if root == 0 else \
                    f"({var} - ({frac_str(root)}))" \
                    if root > 0 else f"({var} + {frac_str(-root)})"
                den = base if power == 1 else f"{base}^{power}"
                parts.append(f"({frac_str(coeff)})/{den}")
            else:
                quad_terms.setdefault(tuple(desc[1]), {})[
                    desc[0]] = coeff
        for quad, bc in quad_terms.items():
            b = bc.get("quadB", Fraction(0))
            c = bc.get("quadC", Fraction(0))
            num = plist_str([c, b], var)
            parts.append(f"({num})/({plist_str(list(quad), var)})")
        expr = " + ".join(parts).replace("+ -", "- ") or "0"
        return sym_struct(parse(name, expr), expr=expr)

    def b_children(it, a):
        name = "children"
        if len(a) != 1:
            err(name, "children(expr) است")
        nd = to_node(name, a[0])
        if nd[0] in ("add", "mul"):
            kids = list(nd[1])
        elif nd[0] == "pow":
            kids = [nd[1], nd[2]]
        elif nd[0] == "f":
            kids = [nd[2]]
        elif nd[0] == "rel":
            kids = [nd[2], nd[3]]
        else:
            kids = [nd]
        return CellArray([[sym_struct(k) for k in kids]])

    def b_rewrite(it, a):
        name = "rewrite"
        if len(a) != 2 or text_of(a[1]) is None:
            err(name, "rewrite(expr,'exp'|'sincos') است")
        nd = to_node(name, a[0])
        target = text_of(a[1]).strip().lower()

        def rw(node):
            if node[0] == "f":
                u = rw(node[2])
                if target == "exp" and node[1] == "sin":
                    return div(sub(("f", "exp",
                                    mk_mul([V("i"), u])),
                                   ("f", "exp",
                                    neg(mk_mul([V("i"), u])))),
                               mk_mul([N(2), V("i")]))
                if target == "exp" and node[1] == "cos":
                    return div(mk_add([("f", "exp",
                                        mk_mul([V("i"), u])),
                                       ("f", "exp",
                                        neg(mk_mul([V("i"), u])))]),
                               N(2))
                if target == "sincos" and node[1] == "tan":
                    return div(("f", "sin", u), ("f", "cos", u))
                if target == "sincos" and node[1] == "sinh":
                    return div(sub(("f", "exp", u),
                                   ("f", "exp", neg(u))), N(2))
                if target == "sincos" and node[1] == "cosh":
                    return div(mk_add([("f", "exp", u),
                                       ("f", "exp", neg(u))]), N(2))
                return ("f", node[1], u)
            if node[0] in ("add", "mul"):
                parts = [rw(t) for t in node[1]]
                return mk_add(parts) if node[0] == "add" \
                    else mk_mul(parts)
            if node[0] == "pow":
                return mk_pow(rw(node[1]), rw(node[2]))
            return node

        if target not in ("exp", "sincos"):
            err(name, "هدف rewrite در این هسته exp/sincos است (D3)")
        out = rw(nd)
        return sym_struct(out, expr=node_str(out))

    # ---------- subs / solve ----------
    def b_subs(it, a):
        name = "subs"
        if len(a) == 2:
            nd = to_node(name, a[0])
            if isinstance(a[1], StructArray) and not is_sym(a[1]):
                mapping = {k: to_node(name, v) for k, v in
                           a[1].data[0][0].items()}
                return sym_struct(subst(nd, mapping))
            err(name, "subs(expr,old,new) است")
        if len(a) != 3:
            err(name, "subs(expr,old,new) است")
        nd = to_node(name, a[0])
        olds = cell_texts(a[1])
        if olds is None:
            olds = [var_name(name, a[1])]
        if isinstance(a[2], (CellArray, StringArray)):
            flat = [x for row in a[2].data for x in row]
            if len(flat) != len(olds):
                err(name, "old و new هم‌اندازه‌اند")
            mapping = {o: to_node(name, n)
                       for o, n in zip(olds, flat)}
        elif text_of(a[2]) is not None or is_sym(a[2]):
            if len(olds) != 1:
                err(name, "old و new هم‌اندازه‌اند")
            mapping = {olds[0]: to_node(name, a[2])}
        else:
            arr = np.asarray(as_array(a[2]), dtype=float).ravel()
            if arr.size != len(olds):
                err(name, "old و new هم‌اندازه‌اند")
            mapping = {o: N(Fraction(v).limit_denominator(10 ** 9))
                       for o, v in zip(olds, arr)}
        return sym_struct(subst(nd, mapping))

    def solve_univariate(name, nd, var):
        r = rat_of(nd, var)
        if r is None:
            err(name, "solve در این هسته چندجمله‌ای/گویا یا "
                      "دستگاه خطی است (D3)")
        p = p_trim(r[0])
        if p == [Fraction(0)]:
            err(name, "معادله همانی است؛ بی‌نهایت جواب")
        roots, rest = rational_roots(p)
        sols = []
        for root, mult in roots:
            sols.extend([N(root)] * mult)
        if len(rest) == 2:      # linear remainder
            sols.append(N(-rest[0] / rest[1]))
        elif len(rest) == 3:    # quadratic remainder
            c0, c1, c2 = rest
            disc = c1 * c1 - 4 * c2 * c0
            for s in (1, -1):
                sols.append(div(
                    mk_add([N(-c1), mk_mul(
                        [N(s), ("f", "sqrt", N(disc))])]),
                    N(2 * c2)))
        elif len(rest) > 3:
            coeffs = [float(c) for c in reversed(rest)]
            for z in np.roots(coeffs):
                sols.append(parse(name, repr(complex(z))
                                  .replace("j", "*i")
                                  .replace("(", "").replace(")", "")))
        return sols

    def b_solve(it, a):
        name = "solve"
        if not a:
            err(name, "solve(eqn[,var]) است")
        # name-value tail
        nv = {}
        args = list(a)
        while len(args) >= 2 and text_of(args[-2]) in (
                "Real", "IgnoreAnalyticConstraints",
                "ReturnConditions"):
            nv[text_of(args[-2]).strip()] = args[-1]
            args = args[:-2]
        # system form: solve({eqs},{vars}) or solve(eq1,eq2,...)
        eq_texts = cell_texts(args[0]) if isinstance(
            args[0], (CellArray, StringArray)) else None
        if eq_texts is not None or len(args) > 2:
            if eq_texts is None:
                eq_texts = [canon_str(to_node(name, x))
                            for x in args]
                var_texts = None
            else:
                var_texts = cell_texts(args[1]) \
                    if len(args) > 1 else None
            eqs = [parse(name, t) for t in eq_texts]
            eqs = [sub(e[2], e[3]) if e[0] == "rel" else e
                   for e in eqs]
            if var_texts is None:
                vs = set()
                for e in eqs:
                    vs |= vars_of(e)
                var_texts = sorted(vs)
            if len(var_texts) != len(eqs):
                err(name, "شمار معادله و متغیر برابر است")
            rows, rhs = [], []
            for e in eqs:
                by = {}
                const = Fraction(0)
                for m, c in poly(e).items():
                    if not m:
                        const += c
                    elif len(m) == 1 and m[0][1] == 1 and \
                            m[0][0] in var_texts:
                        by[m[0][0]] = by.get(m[0][0],
                                             Fraction(0)) + c
                    else:
                        err(name, "دستگاه غیرخطی در این هسته "
                                  "نیست (D3)")
                rows.append([by.get(v, Fraction(0))
                             for v in var_texts])
                rhs.append(-const)
            sol = solve_linear(rows, rhs)
            if sol is None:
                err(name, "دستگاه جواب یکتا ندارد")
            fields = {v: frac_str(s)
                      for v, s in zip(var_texts, sol)}
            return StructArray(list(fields), [[fields]])
        nd = to_node(name, args[0])
        if nd[0] == "rel":
            if nd[1] != "==":
                err(name, "solve نامعادله در این هسته نیست (D3)")
            nd = sub(nd[2], nd[3])
        var = var_name(name, args[1]) if len(args) > 1 \
            else default_var(nd)
        # multivariate linear in var: isolate
        if len(vars_of(nd) - {var}) > 0:
            by = coeffs_in_var(nd, var)
            if by is None or max(by, default=0) != 1:
                err(name, "solve چندمتغیره فقط خطی در متغیر "
                          "هدف است (D3)")
            sol = div(neg(by.get(0, N(0))), by[1])
            return CellArray([[sym_struct(sol,
                                          expr=node_str(sol))]])
        sols = solve_univariate(name, nd, var)
        if "Real" in nv and num_scalar(name, nv["Real"]) != 0:
            sols = [s for s in sols
                    if abs(eval_num(s).imag) < 1e-12]
        return CellArray([[sym_struct(s, expr=node_str(s))]
                          for s in sols] or [[]])

    def b_equations(it, a):
        name = "equationsToMatrix"
        if not 1 <= len(a) <= 2:
            err(name, "[A,b] = equationsToMatrix(eqns[,vars]) است")
        texts = cell_texts(a[0])
        if texts is None:
            texts = [canon_str(to_node(name, a[0]))]
        eqs = [parse(name, t) for t in texts]
        eqs = [sub(e[2], e[3]) if e[0] == "rel" else e
               for e in eqs]
        if len(a) == 2:
            var_texts = cell_texts(a[1])
        else:
            vs = set()
            for e in eqs:
                vs |= vars_of(e)
            var_texts = sorted(vs)
        A, b = [], []
        for e in eqs:
            row = [Fraction(0)] * len(var_texts)
            const = Fraction(0)
            for m, c in poly(e).items():
                if not m:
                    const += c
                elif len(m) == 1 and m[0][1] == 1 and \
                        m[0][0] in var_texts:
                    row[var_texts.index(m[0][0])] += c
                else:
                    err(name, "معادله خطی لازم است")
            A.append(row)
            b.append(-const)
        return multi_out(it, [
            np.array([[float(x) for x in row] for row in A]),
            np.array([[float(x)] for x in b])])

    # ---------- calculus ----------
    def b_taylor(it, a):
        name = "taylor"
        if not a:
            err(name, "taylor(f[,var][,a][,'Order',n]) است")
        nd = to_node(name, a[0])
        var, point, order = default_var(nd), Fraction(0), 6
        rest = list(a[1:])
        if rest and (is_sym(rest[0]) or
                     (text_of(rest[0]) and
                      re.fullmatch(r"\w+", text_of(rest[0]).strip())
                      and text_of(rest[0]).strip() not in
                      ("Order", "ExpansionPoint", "OrderMode"))):
            var = var_name(name, rest.pop(0))
        if rest and text_of(rest[0]) is None and not is_sym(rest[0]):
            point = Fraction(num_scalar(name, rest.pop(0))) \
                .limit_denominator(10 ** 9)
        for k, v in pairs(name, rest):
            if k == "Order":
                order = int(num_scalar(name, v, "Order"))
            elif k == "ExpansionPoint":
                point = Fraction(num_scalar(name, v,
                                            "ExpansionPoint")) \
                    .limit_denominator(10 ** 9)
            elif k == "OrderMode":
                if text_of(v).strip() != "absolute":
                    err(name, "OrderMode نسبی در این هسته نیست (D3)")
            else:
                err(name, f"گزینهٔ ناشناخته {k}")
        if order < 1:
            err(name, "Order مثبت است")
        terms, cur = [], nd
        for k in range(order):
            coeff = subst(cur, {var: N(point)})
            coeff = mk_mul([coeff, N(Fraction(1,
                                              math.factorial(k)))])
            cs = canon_str(coeff)
            if cs != "0":
                base = var if point == 0 else \
                    f"({var} - ({frac_str(point)}))" \
                    if point > 0 else f"({var} + {frac_str(-point)})"
                if k == 0:
                    terms.append(f"({cs})")
                elif k == 1:
                    terms.append(f"({cs})*{base}")
                else:
                    terms.append(f"({cs})*{base}^{k}")
            cur = deriv(name, cur, var)
        expr = " + ".join(terms).replace("+ -", "- ") or "0"
        return sym_struct(parse(name, expr), expr=expr)

    def b_limit(it, a):
        name = "limit"
        if not 2 <= len(a) <= 4:
            err(name, "limit(f,var,a[,'left'|'right']) است")
        nd = to_node(name, a[0])
        var = var_name(name, a[1]) if len(a) >= 3 and \
            (is_sym(a[1]) or (text_of(a[1]) and
                              re.fullmatch(r"\w+",
                                           text_of(a[1]).strip()))) \
            else default_var(nd)
        point_arg = a[2] if len(a) >= 3 else a[1]
        side = text_of(a[3]).strip() if len(a) == 4 else ""
        if side not in ("", "left", "right"):
            err(name, "جهت limit left/right است")
        pt = text_of(point_arg)
        if pt and pt.strip() in ("Inf", "inf", "+Inf"):
            point = math.inf
        elif pt and pt.strip() in ("-Inf", "-inf"):
            point = -math.inf
        elif is_sym(point_arg) and \
                point_arg.data[0][0]["SymExpr"] in ("Inf", "inf"):
            point = math.inf
        else:
            point = num_scalar(name, point_arg, "نقطه")
        r = rat_of(nd, var)
        if r is not None:
            num, den = reduce_rat(r[0], r[1])
            if math.isinf(point):
                dn, dd = len(num) - 1, len(den) - 1
                if dn < dd:
                    return sym_struct(N(0))
                if dn > dd:
                    sign = (num[-1] / den[-1] > 0) == \
                        (point > 0 or (dn - dd) % 2 == 0)
                    return sym_struct(parse(
                        name, "Inf" if sign else "-Inf"),
                        expr="Inf" if sign else "-Inf")
                return sym_struct(N(num[-1] / den[-1]))
            x0 = Fraction(point).limit_denominator(10 ** 9)
            # cancel (x-x0) multiplicities
            def mult(p):
                m = 0
                while len(p) > 1 and p_eval(p, x0) == 0:
                    p, _rem = p_divmod(p, [-x0, Fraction(1)])
                    m += 1
                return m, p
            mn, num2 = mult(num)
            md, den2 = mult(den)
            if mn > md:
                return sym_struct(N(0))
            if mn < md:
                return sym_struct(parse(name, "Inf"), expr="Inf")
            return sym_struct(N(p_eval(num2, x0) /
                                p_eval(den2, x0)))
        # non-rational: numeric sequence (labelled D3)
        if math.isinf(point):
            vals = []
            for k in (2, 3, 4, 5):
                vals.append(eval_num(nd, {var: point / abs(point)
                                          * 10.0 ** k}))
            v = vals[-1]
        else:
            h = 1e-6 if side != "left" else -1e-6
            if side == "right":
                h = abs(h)
            v = eval_num(nd, {var: point + h})
            v2 = eval_num(nd, {var: point + h / 10})
            v = v2 + (v2 - v) / 9
        if abs(v.imag) > 1e-9:
            err(name, "حد مختلط در این هسته نیست")
        return sym_struct(N(Fraction(v.real)
                            .limit_denominator(10 ** 9)))

    def b_jacobian(it, a):
        name = "jacobian"
        if len(a) != 2:
            err(name, "jacobian(F,vars) است")
        ftexts = cell_texts(a[0])
        if ftexts is None:
            ftexts = [canon_str(to_node(name, a[0]))]
        var_texts = cell_texts(a[1])
        if var_texts is None:
            err(name, "vars سلول متغیرهاست")
        rows = []
        for t in ftexts:
            nd = parse(name, t)
            rows.append([sym_struct(deriv(name, nd, v))
                         for v in var_texts])
        return CellArray(rows)

    def b_hessian(it, a):
        name = "hessian"
        if len(a) != 2:
            err(name, "hessian(f,vars) است")
        nd = to_node(name, a[0])
        var_texts = cell_texts(a[1])
        if var_texts is None:
            err(name, "vars سلول متغیرهاست")
        rows = [[sym_struct(deriv(name, deriv(name, nd, v1), v2))
                 for v2 in var_texts] for v1 in var_texts]
        return CellArray(rows)

    # ---------- transforms ----------
    def linear_arg(nd, var):
        """a*var+b as (a,b) Fractions or None"""
        r = rat_of(nd, var)
        if r is None or r[1] != [Fraction(1)] or len(r[0]) > 2:
            return None
        b = r[0][0] if r[0] else Fraction(0)
        acoef = r[0][1] if len(r[0]) > 1 else Fraction(0)
        return acoef, b

    def b_laplace(it, a):
        name = "laplace"
        if not 1 <= len(a) <= 3:
            err(name, "laplace(f[,t,s]) است")
        nd = to_node(name, a[0])
        tvar = var_name(name, a[1]) if len(a) > 1 else \
            (default_var(nd) if vars_of(nd) else "t")
        svar = var_name(name, a[2]) if len(a) > 2 else "s"
        terms = []
        for m, c in sorted(poly(nd).items()):
            d = dict(m)
            power = d.pop(tvar, 0)
            if power < 0:
                err(name, "توان منفی لاپلاس در این هسته نیست (D7)")
            if not d:
                num = c * math.factorial(power)
                terms.append(rat_str([num],
                                     [Fraction(0)] * (power + 1) +
                                     [Fraction(1)], svar))
                continue
            if len(d) != 1:
                err(name, "حاصل‌ضرب اتم‌ها در لاپلاس این هسته "
                          "نیست (D7)")
            (atom, e), = d.items()
            if e != 1:
                err(name, "توان اتم در لاپلاس این هسته نیست (D7)")
            anode = parse(name, atom)
            if anode[0] != "f":
                err(name, f"اتم {atom} در لاپلاس این هسته نیست (D7)")
            fname, arg = anode[1], anode[2]
            lin = linear_arg(arg, tvar)
            if fname == "heaviside" and lin and power == 0:
                ac, b = lin
                if ac != 1:
                    err(name, "heaviside(at) در این هسته نیست (D7)")
                terms.append(f"({frac_str(c)}*exp({frac_str(b)}"
                             f"*{svar}))/({svar})" if b else
                             f"({frac_str(c)})/({svar})")
                continue
            if fname == "dirac" and lin and power == 0:
                ac, b = lin
                terms.append(f"{frac_str(c)}*exp({frac_str(b)}"
                             f"*{svar})" if b else frac_str(c))
                continue
            if lin is None:
                err(name, f"آرگومان {fname} خطی لازم است (D7)")
            ac, b = lin
            if b != 0:
                err(name, "فاز ثابت در لاپلاس این هسته نیست (D7)")
            if fname == "exp":
                # c*t^power*exp(ac*t)
                num = c * math.factorial(power)
                den = [Fraction(1)]
                for _ in range(power + 1):
                    den = p_mul(den, [-ac, Fraction(1)])
                terms.append(rat_str([num], den, svar))
            elif fname in ("sin", "cos"):
                if fname == "sin":
                    num, den = [c * ac], [ac * ac, Fraction(0),
                                          Fraction(1)]
                else:
                    num, den = [Fraction(0), c], \
                        [ac * ac, Fraction(0), Fraction(1)]
                for _ in range(power):
                    # multiply by t  <->  -d/ds
                    dn = p_deriv(num)
                    dd = p_deriv(den)
                    num = p_add(p_mul(dn, den), p_mul(num, dd), -1)
                    num = [-x for x in num]
                    den = p_mul(den, den)
                terms.append(rat_str(p_trim(num), p_trim(den),
                                     svar))
            else:
                err(name, f"لاپلاس {fname} در این هسته نیست (D7)")
        expr = " + ".join(terms).replace("+ -", "- ") or "0"
        return sym_struct(parse(name, expr), expr=expr)

    def b_ilaplace(it, a):
        name = "ilaplace"
        if not 1 <= len(a) <= 3:
            err(name, "ilaplace(F[,s,t]) است")
        nd = to_node(name, a[0])
        svar = var_name(name, a[1]) if len(a) > 1 else \
            (default_var(nd) if vars_of(nd) else "s")
        tvar = var_name(name, a[2]) if len(a) > 2 else "t"
        r = rat_of(nd, svar)
        if r is None:
            err(name, "ilaplace گویای تک‌متغیره می‌خواهد (D7)")
        r = reduce_rat(r[0], r[1])
        q, terms = partial_fractions(name, r[0], r[1])
        parts = []
        if q != [Fraction(0)]:
            if len(q) > 1:
                err(name, "مشتق دیrac در این هسته نیست (D7)")
            parts.append(f"({frac_str(q[0])})*dirac({tvar})")
        quad_terms = {}
        for desc, coeff in terms:
            if coeff == 0:
                continue
            if desc[0] == "lin":
                _k, root, power = desc
                c = coeff / math.factorial(power - 1)
                tpart = "" if power == 1 else \
                    f"{tvar}^{power - 1}*" if power > 2 else \
                    f"{tvar}*"
                epart = "" if root == 0 else \
                    f"exp({frac_str(root)}*{tvar})"
                body = tpart + epart or "1"
                parts.append(f"({frac_str(c)})*{body}")
            else:
                quad_terms.setdefault(tuple(desc[1]), {})[
                    desc[0]] = coeff
        for quad, bc in quad_terms.items():
            # (B s + C)/(s^2 + p s + q): only p=0 in this core
            if quad[1] != 0:
                err(name, "قطب مختلط جابه‌جا در این هسته نیست (D7)")
            w2 = quad[0] / quad[2]
            if w2 <= 0:
                err(name, "مربع فرکانس مثبت لازم است (D7)")
            w = math.sqrt(float(w2))
            ws = frac_str(Fraction(w).limit_denominator(10 ** 9)) \
                if abs(w - round(w)) < 1e-12 else f"sqrt({frac_str(w2)})"
            bcoef = bc.get("quadB", Fraction(0)) / quad[2]
            ccoef = bc.get("quadC", Fraction(0)) / quad[2]
            if bcoef:
                parts.append(f"({frac_str(bcoef)})*cos({ws}*{tvar})")
            if ccoef:
                parts.append(f"({frac_str(ccoef)}/({ws}))*"
                             f"sin({ws}*{tvar})")
        expr = " + ".join(parts).replace("+ -", "- ") or "0"
        return sym_struct(parse(name, expr), expr=expr)

    def b_ztrans(it, a):
        name = "ztrans"
        if not 1 <= len(a) <= 3:
            err(name, "ztrans(f[,n,z]) است")
        nd = to_node(name, a[0])
        nvar = var_name(name, a[1]) if len(a) > 1 else \
            (default_var(nd) if vars_of(nd) else "n")
        zvar = var_name(name, a[2]) if len(a) > 2 else "z"
        # polynomial in n: apply -z d/dz repeatedly to z/(z-1)
        by = coeffs_in_var(nd, nvar)
        if by is None or any(c[0] != "n" for c in by.values()):
            err(name, "ztrans در این هسته چندجمله‌ای در n است (D7)")
        total_num, total_den = [Fraction(0)], [Fraction(1)]
        for power, coeff in by.items():
            num = [Fraction(0), Fraction(1)]        # z
            den = [Fraction(-1), Fraction(1)]       # z-1
            for _ in range(power):
                dn, dd = p_deriv(num), p_deriv(den)
                new_num = p_add(p_mul(dn, den), p_mul(num, dd), -1)
                new_num = p_mul([-x for x in new_num],
                                [Fraction(0), Fraction(1)])
                num, den = p_trim(new_num), p_mul(den, den)
            num = [coeff[1] * x for x in num]
            total_num = p_add(p_mul(total_num, den),
                              p_mul(num, total_den))
            total_den = p_mul(total_den, den)
        total_num, total_den = reduce_rat(p_trim(total_num),
                                          p_trim(total_den))
        expr = rat_str(total_num, total_den, zvar)
        return sym_struct(parse(name, expr), expr=expr)

    # ---------- sums ----------
    def interp_poly(xs, ys):
        """Fraction coefficients ascending through points"""
        n = len(xs)
        rows = [[Fraction(x) ** k for k in range(n)] for x in xs]
        return solve_linear(rows, list(ys))

    def b_symsum(it, a):
        name = "symsum"
        if not 1 <= len(a) <= 4:
            err(name, "symsum(f,k,a,b) است")
        nd = to_node(name, a[0])
        kvar = var_name(name, a[1]) if len(a) > 1 and \
            (is_sym(a[1]) or (text_of(a[1]) and
                              re.fullmatch(r"\w+",
                                           text_of(a[1]).strip()))) \
            else default_var(nd)
        bounds = list(a[2:]) if len(a) > 2 else []
        if len(bounds) == 1:
            arr = np.asarray(as_array(bounds[0]),
                             dtype=float).ravel()
            if arr.size != 2:
                err(name, "کران‌ها [a b] است")
            bounds = [one(arr[0]), one(arr[1])]
        by = coeffs_in_var(nd, kvar)
        if by is None or any(c[0] != "n" for c in by.values()):
            # geometric r^k with numeric r
            err(name, "symsum در این هسته چندجمله‌ای در شاخص "
                      "است (D3)")
        deg = max(by) if by else 0

        def term(k):
            return sum(c[1] * Fraction(k) ** p
                       for p, c in by.items())

        if not bounds:
            # indefinite antidifference polynomial in k
            xs = list(range(deg + 2))
            ys, acc = [], Fraction(0)
            for x in xs:
                ys.append(acc)
                acc += term(x)
            coeffs = interp_poly(xs, ys)
            expr = plist_str(coeffs, kvar)
            return sym_struct(parse(name, expr), expr=expr)
        lo = num_scalar(name, bounds[0], "کران پایین")
        hi_text = text_of(bounds[1])
        if hi_text and hi_text.strip() in ("Inf", "inf"):
            err(name, "جمع تا بی‌نهایت در این هسته نیست (D3)")
        if is_sym(bounds[1]) and \
                bounds[1].data[0][0]["SymExpr"] in ("Inf", "inf"):
            err(name, "جمع تا بی‌نهایت در این هسته نیست (D3)")
        try:
            hi = num_scalar(name, bounds[1], "کران بالا")
            symbolic_hi = False
        except Exception:
            symbolic_hi = True
        if symbolic_hi:
            hiv = var_name(name, bounds[1])
            xs = list(range(int(lo), int(lo) + deg + 2))
            ys, acc = [], Fraction(0)
            for x in xs:
                acc += term(x)
                ys.append(acc)
            # polynomial in (hi) through points xs
            coeffs = interp_poly(xs, ys)
            expr = plist_str(coeffs, hiv)
            return sym_struct(parse(name, expr), expr=expr)
        total = sum(term(k) for k in range(int(lo), int(hi) + 1))
        return sym_struct(N(total))

    def b_symprod(it, a):
        name = "symprod"
        if len(a) != 4:
            err(name, "symprod(f,k,a,b) است")
        nd = to_node(name, a[0])
        kvar = var_name(name, a[1])
        lo = int(num_scalar(name, a[2], "کران پایین"))
        try:
            hi = int(num_scalar(name, a[3], "کران بالا"))
        except Exception:
            hiv = var_name(name, a[3])
            if nd == V(kvar):
                expr = f"factorial({hiv})/factorial({lo - 1})"
                return sym_struct(parse(name, expr), expr=expr)
            err(name, "symprod نمادین فقط f=k در این هسته است (D3)")
        if hi - lo > 10000:
            err(name, "بازهٔ symprod بزرگ است")
        out = N(1)
        for k in range(lo, hi + 1):
            out = mk_mul([out, subst(nd, {kvar: N(k)})])
        return sym_struct(out)

    # ---------- numeric / conversion ----------
    def b_vpa(it, a):
        name = "vpa"
        if not 1 <= len(a) <= 2:
            err(name, "vpa(expr[,d]) است")
        nd = to_node(name, a[0])
        d = int(num_scalar(name, a[1], "دقت")) if len(a) == 2 \
            else STATE["digits"]
        if d < 1:
            err(name, "دقت مثبت است")
        try:
            v = eval_num(nd)
            text = format(v.real, f".{d}g")
            if abs(v.imag) > 1e-15:
                text += format(v.imag, f"+.{d}g") + "i"
            return sym_struct(parse(name, text), expr=text)
        except Exception:
            pass
        # approximate polynomial coefficients
        parts = []
        for m, c in sorted(poly(nd).items(),
                           key=lambda kv: -sum(e for _, e in kv[0])):
            atoms = "*".join(x if e == 1 else f"{x}^{e}"
                             for x, e in m)
            coef = format(float(c), f".{d}g")
            parts.append(f"({coef})*{atoms}" if atoms
                         else f"({coef})")
        expr = " + ".join(parts) or "0"
        return sym_struct(parse(name, expr), expr=expr)

    def b_digits(it, a):
        name = "digits"
        if len(a) > 1:
            err(name, "digits([d]) است")
        old = STATE["digits"]
        if a:
            d = int(num_scalar(name, a[0], "دقت"))
            if d < 1:
                err(name, "دقت مثبت است")
            STATE["digits"] = d
            return one(old)
        return one(old)

    def b_poly2sym(it, a):
        name = "poly2sym"
        if not 1 <= len(a) <= 2:
            err(name, "poly2sym(c[,var]) است")
        var = var_name(name, a[1]) if len(a) == 2 else "x"
        arr = np.asarray(as_array(a[0]), dtype=float).ravel()
        coeffs = [Fraction(v).limit_denominator(10 ** 9)
                  for v in reversed(arr)]   # ascending
        expr = plist_str(coeffs, var)
        return sym_struct(parse(name, expr), expr=expr)

    def b_sym2poly(it, a):
        name = "sym2poly"
        if len(a) != 1:
            err(name, "sym2poly(p) است")
        nd = to_node(name, a[0])
        vs = vars_of(nd)
        if len(vs) > 1:
            err(name, "sym2poly تک‌متغیره است")
        var = next(iter(vs), "x")
        by = coeffs_in_var(nd, var)
        if by is None or any(c[0] != "n" for c in by.values()):
            err(name, "ضرایب عددی لازم است")
        deg = max(by) if by else 0
        return np.array([[float(by.get(i, N(0))[1])
                          for i in range(deg, -1, -1)]])

    def b_resultant(it, a):
        name = "resultant"
        if not 2 <= len(a) <= 3:
            err(name, "resultant(p,q[,var]) است")
        p_nd, q_nd = to_node(name, a[0]), to_node(name, a[1])
        var = var_name(name, a[2]) if len(a) == 3 \
            else default_var(mk_add([p_nd, q_nd]))
        rp, rq = rat_of(p_nd, var), rat_of(q_nd, var)
        if rp is None or rq is None:
            err(name, "resultant چندجمله‌ای تک‌متغیره است")
        p, q = rp[0], rq[0]
        n, m = len(p) - 1, len(q) - 1
        if n < 0 or m < 0:
            return sym_struct(N(0))
        size = n + m
        if size == 0:
            return sym_struct(N(1))
        rows = []
        for i in range(m):
            row = [Fraction(0)] * size
            for j, c in enumerate(reversed(p)):
                row[i + j] = c
            rows.append(row)
        for i in range(n):
            row = [Fraction(0)] * size
            for j, c in enumerate(reversed(q)):
                row[i + j] = c
            rows.append(row)
        # Bareiss determinant
        M = [r[:] for r in rows]
        det_sign, prev = 1, Fraction(1)
        for k in range(size - 1):
            if M[k][k] == 0:
                piv = next((r for r in range(k + 1, size)
                            if M[r][k] != 0), None)
                if piv is None:
                    return sym_struct(N(0))
                M[k], M[piv] = M[piv], M[k]
                det_sign = -det_sign
            for i in range(k + 1, size):
                for j in range(k + 1, size):
                    M[i][j] = (M[i][j] * M[k][k] -
                               M[i][k] * M[k][j]) / prev
            prev = M[k][k]
            for i in range(k + 1, size):
                M[i][k] = Fraction(0)
        return sym_struct(N(det_sign * M[size - 1][size - 1]))

    def b_discriminant(it, a):
        name = "discriminant"
        if not 1 <= len(a) <= 2:
            err(name, "discriminant(p[,var]) است")
        nd = to_node(name, a[0])
        var = var_name(name, a[1]) if len(a) == 2 \
            else default_var(nd)
        r = rat_of(nd, var)
        if r is None:
            err(name, "discriminant چندجمله‌ای است")
        p = r[0]
        n = len(p) - 1
        if n < 1:
            err(name, "درجهٔ مثبت لازم است")
        res = b_resultant(it, [a[0],
                               sym_struct(deriv(name, nd, var)),
                               var])
        val = Fraction(res.data[0][0]["SymExpr"])
        sign = -1 if (n * (n - 1) // 2) % 2 else 1
        return sym_struct(N(sign * val / p[-1]))

    # ---------- display / codegen ----------
    def b_pretty(it, a):
        if len(a) != 1:
            err("pretty", "pretty(expr) است")
        return canon_str(to_node("pretty", a[0]))

    def latex_of(nd):
        p = poly(nd)
        if not p:
            return "0"
        parts = []
        for m, c in sorted(p.items(),
                           key=lambda kv: -sum(e for _, e in kv[0])):
            atoms = []
            for atom, e in m:
                am = re.fullmatch(r"(\w+)\((.*)\)", atom)
                if am and am.group(1) in FUNCS:
                    base = f"\\{am.group(1)}\\left(" \
                           f"{latex_of(parse('latex', am.group(2)))}" \
                           "\\right)"
                else:
                    base = atom
                atoms.append(base if e == 1 else
                             f"{base}^{{{e}}}")
            if c.denominator != 1:
                coef = f"\\frac{{{abs(c.numerator)}}}" \
                       f"{{{c.denominator}}}"
            else:
                coef = str(abs(c.numerator))
            body = coef if not atoms else \
                ("" if abs(c) == 1 else coef + " ") + \
                " ".join(atoms)
            if not parts:
                parts.append(("-" if c < 0 else "") + body)
            else:
                parts.append((" - " if c < 0 else " + ") + body)
        return "".join(parts)

    def b_latex(it, a):
        if len(a) != 1:
            err("latex", "latex(expr) است")
        return latex_of(to_node("latex", a[0]))

    def b_matlab_function(it, a):
        name = "matlabFunction"
        if not a:
            err(name, "matlabFunction(expr[,'Vars',{x,y}]) است")
        nd = to_node(name, a[0])
        var_texts = sorted(vars_of(nd))
        rest = list(a[1:])
        for k, v in pairs(name, rest):
            if k == "Vars":
                var_texts = cell_texts(v) or var_texts
            elif k in ("File", "Outputs", "Optimize"):
                err(name, f"گزینهٔ {k} در این هسته نیست (D8)")
            else:
                err(name, f"گزینهٔ ناشناخته {k}")
        body = canon_str(nd).replace("^", ".^")
        return f"@({','.join(var_texts)}) {body}"

    def b_symfun(it, a):
        name = "symfun"
        if len(a) != 2:
            err(name, "symfun(expr,vars) است")
        nd = to_node(name, a[0])
        var_texts = cell_texts(a[1])
        if var_texts is None:
            err(name, "vars سلول متغیرهاست")
        return sym_struct(nd, cls="symfun", args=var_texts)

    # ---------- assumptions / prefs / type ----------
    def assume_impl(name, a, replace):
        if not a:
            err(name, f"{name}(var,'real') یا {name}('x > 0') است")
        t = text_of(a[0])
        if t is not None and any(op in t for op in
                                 (">", "<", "==")):
            nd = parse(name, t)
            vs = vars_of(nd)
            if len(vs) != 1:
                err(name, "فرض تک‌متغیره است")
            var = next(iter(vs))
            cond = canon_str(nd)
            if replace:
                ASSUME[var] = {cond}
            else:
                ASSUME.setdefault(var, set()).add(cond)
            return CellArray([sorted(ASSUME[var])])
        var = var_name(name, a[0])
        modes = []
        for v in a[1:]:
            tx = cell_texts(v)
            if tx is None:
                err(name, "فرض رشته است")
            modes.extend(tx)
        if not modes:
            err(name, "فرض لازم است")
        for mode in modes:
            if mode not in ("real", "positive", "negative",
                            "integer", "rational", "clear"):
                err(name, f"فرض ناشناخته {mode}")
        if "clear" in modes:
            ASSUME.pop(var, None)
            return CellArray([[]])
        if replace:
            ASSUME[var] = set(modes)
        else:
            ASSUME.setdefault(var, set()).update(modes)
        return CellArray([sorted(ASSUME[var])])

    def b_assumptions(it, a):
        if len(a) > 1:
            err("assumptions", "assumptions([var]) است")
        if a:
            var = var_name("assumptions", a[0])
            return CellArray([sorted(ASSUME.get(var, []))]
                             if ASSUME.get(var) else [[]])
        out = [f"{v}: {m}" for v in sorted(ASSUME)
               for m in sorted(ASSUME[v])]
        return CellArray([out] if out else [[]])

    def b_sympref(it, a):
        name = "sympref"
        if not a:
            fields = {"FloatingPointOutput":
                      one(PREFS["FloatingPointOutput"]),
                      "PolynomialDisplayStyle":
                      PREFS["PolynomialDisplayStyle"]}
            return StructArray(list(fields), [[fields]])
        if len(a) == 1 and text_of(a[0]) is not None:
            key = text_of(a[0]).strip()
            if key not in PREFS:
                err(name, f"ترجیح ناشناخته {key} (D5)")
            v = PREFS[key]
            return one(v) if isinstance(v, (int, float)) else v
        for k, v in pairs(name, a):
            if k == "FloatingPointOutput":
                PREFS[k] = 1 if num_scalar(name, v) else 0
            elif k == "PolynomialDisplayStyle":
                mode = text_of(v).strip()
                if mode not in ("ascend", "descend"):
                    err(name, "سبک ascend/descend است")
                PREFS[k] = mode
            else:
                err(name, f"ترجیح ناشناخته {k} (D5)")
        return b_sympref(it, [])

    def sym_type(v):
        if is_sym(v) and v.data[0][0].get("SymClass") == "symfun":
            return "function"
        nd = to_node("symType", v)
        if nd[0] == "rel":
            return "equation" if nd[1] == "==" else "inequality"
        if nd[0] == "v" and nd[1] not in CONSTS:
            return "variable"
        if not vars_of(nd):
            return "constant"
        return "expression"

    def b_symtype(it, a):
        if len(a) != 1:
            err("symType", "symType(expr) است")
        return sym_type(a[0])

    def b_is_symtype(it, a):
        if len(a) != 2 or text_of(a[1]) is None:
            err("isSymType", "isSymType(expr,'variable') است")
        return one(1 if sym_type(a[0]) ==
                   text_of(a[1]).strip() else 0)

    # ---------- special functions ----------
    def b_piecewise(it, a):
        name = "piecewise"
        if not a:
            err(name, "piecewise(cond,val,...) است")
        args = []
        for v in a:
            t = text_of(v)
            args.append(parse(name, t) if t is not None
                        else to_node(name, v))
        nd = pw_node(name, args)
        return sym_struct(nd, cls="piecewise")

    def special(fname):
        def fn(it, a):
            if len(a) != 1:
                err(fname, f"{fname}(x) است")
            return sym_struct(("f", fname, to_node(fname, a[0])))
        return fn

    def b_kronecker(it, a):
        name = "kroneckerDelta"
        if not 1 <= len(a) <= 2:
            err(name, "kroneckerDelta(m[,n]) است")
        m = to_node(name, a[0])
        n = to_node(name, a[1]) if len(a) == 2 else N(0)
        return sym_struct(("f", "kroneckerDelta", sub(m, n)))

    S = {}

    def reg(name, fn, help_text, arity=(-1, 1)):
        S[name] = (fn, help_text, arity, cat)

    reg("sym", b_sym,
        "x = sym('x')\nمتغیر یا عبارت نمادین می‌سازد.\n"
        "مثال: s=strcmp(sym('x').SymExpr,'x')", (-1, 1))
    reg("syms", b_syms,
        "syms('x','y')\nمتغیرهای نمادین را در محیط می‌نشاند.\n"
        "مثال: syms('x682'); s=strcmp(x682.SymExpr,'x682')",
        (-1, 1))
    reg("str2sym", b_str2sym,
        "e = str2sym('x^2 + 1')\nرشته را عبارت نمادین می‌کند.\n"
        "مثال: s=strcmp(str2sym('x^2+1').SymExpr,'x^2 + 1')",
        (1, 1))
    reg("symvar", b_symvar,
        "v = symvar(expr)\nمتغیرهای عبارت را می‌دهد.\n"
        "مثال: v=symvar(str2sym('a*x+y')); s=numel(v)", (-1, 1))
    reg("expand", b_expand,
        "e = expand(expr)\nعبارت را بسط می‌دهد.\n"
        "مثال: s=strcmp(expand(str2sym('(x+1)^2')).SymExpr,"
        "'x^2 + 2*x + 1')", (1, 1))
    reg("collect", b_collect,
        "e = collect(expr,var)\nضرایب توان‌های var را گرد می‌آورد.\n"
        "مثال: s=numel(collect(str2sym('x^2*y+x^2'),"
        "sym('x')).SymExpr)>0", (-1, 1))
    reg("horner", b_horner,
        "e = horner(expr,var)\nصورت تو در توی هورنر را می‌سازد.\n"
        "مثال: s=numel(horner(str2sym('x^2+2*x+1'),"
        "sym('x')).SymExpr)>0", (-1, 1))
    reg("coeffs", b_coeffs,
        "[C,T] = coeffs(p,var)\nضرایب صعودی چندجمله‌ای را می‌دهد.\n"
        "مثال: c=coeffs(str2sym('x^2+2*x+1'),sym('x')); "
        "s=c(3)", (-1, 2))
    reg("polynomialDegree", b_polydeg,
        "d = polynomialDegree(p[,var])\nدرجهٔ چندجمله‌ای است.\n"
        "مثال: s=polynomialDegree(str2sym('x^3+x'))", (-1, 1))
    reg("numden", b_numden,
        "[n,d] = numden(expr)\nصورت و مخرج عبارت گویاست.\n"
        "مثال: [n,d]=numden(str2sym('(x+1)/(x+2)')); "
        "s=strcmp(d.SymExpr,'x + 2')", (1, 2))
    reg("partfrac", b_partfrac,
        "e = partfrac(expr,var)\nتجزیهٔ کسر جزئی است.\n"
        "مثال: s=numel(partfrac(str2sym('1/((x+1)*(x+2))'),"
        "sym('x')).SymExpr)>0", (-1, 1))
    reg("subs", b_subs,
        "e = subs(expr,old,new)\nجایگزینی نمادین یا عددی است.\n"
        "مثال: s=subs(str2sym('x^2+1'),sym('x'),3).SymValue",
        (3, 1))
    reg("solve", b_solve,
        "S = solve(eqn,var)\nمعادله یا دستگاه خطی را حل می‌کند.\n"
        "مثال: r=solve(str2sym('x^2-4'),sym('x')); "
        "s=numel(r)", (-1, 1))
    reg("taylor", b_taylor,
        "T = taylor(f,var)\nبسط تیلور تا مرتبهٔ پنجم در صفر است.\n"
        "مثال: s=numel(taylor(str2sym('exp(x)'),sym('x'),"
        "'Order',4).SymExpr)>0", (-1, 1))
    reg("limit", b_limit,
        "L = limit(f,var,a)\nحد عبارت در نقطهٔ a است.\n"
        "مثال: s=limit(str2sym('(x^2-1)/(x-1)'),sym('x'),"
        "1).SymValue", (-1, 1))
    reg("laplace", b_laplace,
        "F = laplace(f,t,s)\nتبدیل لاپلاس است.\n"
        "مثال: s=strcmp(laplace(str2sym('t^2'),sym('t'),"
        "sym('s')).SymExpr,'(2)/(s^3)')", (-1, 1))
    reg("ilaplace", b_ilaplace,
        "f = ilaplace(F,s,t)\nعکس تبدیل لاپلاس است.\n"
        "مثال: s=numel(ilaplace(str2sym('1/(s+1)'),sym('s'),"
        "sym('t')).SymExpr)>0", (-1, 1))
    reg("ztrans", b_ztrans,
        "F = ztrans(f,n,z)\nتبدیل Z است.\n"
        "مثال: s=numel(ztrans(str2sym('n'),sym('n'),"
        "sym('z')).SymExpr)>0", (-1, 1))
    reg("jacobian", b_jacobian,
        "J = jacobian(F,vars)\nماتریس ژاکوبی است.\n"
        "مثال: J=jacobian({'x*y','x+y'},{'x','y'}); "
        "s=numel(J)", (2, 1))
    reg("hessian", b_hessian,
        "H = hessian(f,vars)\nماتریس هسین است.\n"
        "مثال: H=hessian(str2sym('x^2*y'),{'x','y'}); "
        "s=numel(H)", (2, 1))
    reg("symsum", b_symsum,
        "F = symsum(f,k,a,b)\nجمع نمادین سری است.\n"
        "مثال: s=symsum(str2sym('k^2'),sym('k'),0,10).SymValue",
        (-1, 1))
    reg("symprod", b_symprod,
        "F = symprod(f,k,a,b)\nضرب نمادین سری است.\n"
        "مثال: s=symprod(str2sym('k'),sym('k'),1,5).SymValue",
        (4, 1))
    reg("vpa", b_vpa,
        "y = vpa(expr,d)\nتقریب عددی با d رقم معنادار است.\n"
        "مثال: s=numel(vpa(sym('pi'),10).SymExpr)>0", (-1, 1))
    reg("digits", b_digits,
        "d = digits([n])\nدقت پیش‌فرض vpa را می‌خواند یا می‌نشاند.\n"
        "مثال: s=digits()", (-1, 1))
    reg("poly2sym", b_poly2sym,
        "p = poly2sym(c,var)\nبردار ضرایب نزولی را چندجمله‌ای می‌کند.\n"
        "مثال: s=strcmp(poly2sym([1 2 1],sym('x')).SymExpr,"
        "'x^2 + 2*x + 1')", (-1, 1))
    reg("sym2poly", b_sym2poly,
        "c = sym2poly(p)\nضرایب نزولی چندجمله‌ای را می‌دهد.\n"
        "مثال: c=sym2poly(str2sym('x^2+2*x+1')); s=c(1)", (1, 1))
    reg("resultant", b_resultant,
        "r = resultant(p,q,var)\nریزالتنت دو چندجمله‌ای است.\n"
        "مثال: s=resultant(str2sym('x^2-1'),str2sym('x-1'),"
        "sym('x')).SymValue", (-1, 1))
    reg("discriminant", b_discriminant,
        "d = discriminant(p,var)\nمميز چندجمله‌ای است.\n"
        "مثال: s=discriminant(str2sym('x^2-4'),"
        "sym('x')).SymValue", (-1, 1))
    reg("children", b_children,
        "c = children(expr)\nزیرعبارت‌های سطح بالا را می‌دهد.\n"
        "مثال: c=children(str2sym('x^2+x')); s=numel(c)", (1, 1))
    reg("rewrite", b_rewrite,
        "e = rewrite(expr,'exp')\nبازنویسی برحسب تابع هدف است.\n"
        "مثال: s=numel(rewrite(str2sym('sin(x)'),"
        "'exp').SymExpr)>0", (2, 1))
    reg("pretty", b_pretty,
        "pretty(expr)\nصورت خوانای عبارت را می‌دهد.\n"
        "مثال: s=strcmp(pretty(str2sym('x^2+1')),'x^2 + 1')",
        (1, 1))
    reg("latex", b_latex,
        "s = latex(expr)\nصورت LaTeX عبارت است.\n"
        "مثال: s=numel(latex(str2sym('x^2+1')))>0", (1, 1))
    reg("matlabFunction", b_matlab_function,
        "f = matlabFunction(expr)\nتابع عددی متناظر را می‌سازد.\n"
        "مثال: s=numel(matlabFunction(str2sym('x^2')))>0",
        (-1, 1))
    reg("symfun", b_symfun,
        "f = symfun(expr,vars)\nتابع نمادین می‌سازد.\n"
        "مثال: f=symfun(str2sym('x^2'),{'x'}); "
        "s=strcmp(f.SymClass,'symfun')", (2, 1))
    reg("assumptions", b_assumptions,
        "a = assumptions([var])\nفرض‌های نشسته را می‌دهد.\n"
        "مثال: a=assumptions(); s=numel(a)>=0", (-1, 1))
    reg("assume", lambda it, a: assume_impl("assume", a, True),
        "assume(var,'real')\nفرض متغیر را می‌نشاند (جایگزین).\n"
        "مثال: assume(sym('x682a'),'real'); "
        "s=numel(assumptions(sym('x682a')))", (-1, 1))
    reg("assumeAlso",
        lambda it, a: assume_impl("assumeAlso", a, False),
        "assumeAlso(var,'positive')\nفرض را به فرض‌های پیشین می‌افزاید.\n"
        "مثال: assumeAlso(sym('x682a'),'positive'); "
        "s=numel(assumptions(sym('x682a')))", (-1, 1))
    reg("sympref", b_sympref,
        "sympref('PolynomialDisplayStyle','ascend')\n"
        "ترجیح نمایش نمادین را می‌نشاند.\n"
        "مثال: s=isstruct(sympref())", (-1, 1))
    reg("symType", b_symtype,
        "t = symType(expr)\nگونهٔ عبارت نمادین است.\n"
        "مثال: s=strcmp(symType(sym('x')),'variable')", (1, 1))
    reg("isSymType", b_is_symtype,
        "tf = isSymType(expr,'variable')\nگونهٔ عبارت را می‌سنجد.\n"
        "مثال: s=isSymType(sym('x'),'variable')", (2, 1))
    reg("piecewise", b_piecewise,
        "e = piecewise(cond,val,...)\nتابع تکه‌ای می‌سازد.\n"
        "مثال: s=numel(piecewise('x>0',1,-1).SymExpr)>0",
        (-1, 1))
    reg("heaviside", special("heaviside"),
        "y = heaviside(x)\nتابع پلهٔ هویساید است.\n"
        "مثال: s=heaviside(2).SymValue", (1, 1))
    reg("dirac", special("dirac"),
        "y = dirac(x)\nدلتای دیراک است.\n"
        "مثال: s=dirac(2).SymValue+1", (1, 1))
    reg("kroneckerDelta", b_kronecker,
        "y = kroneckerDelta(m,n)\nدلتای کرونکر است.\n"
        "مثال: s=kroneckerDelta(2,2).SymValue", (-1, 1))
    reg("equationsToMatrix", b_equations,
        "[A,b] = equationsToMatrix(eqns,vars)\n"
        "دستگاه خطی را به ماتریس می‌برد.\n"
        "مثال: [A,b]=equationsToMatrix({'x+y==1','x-y==3'},"
        "{'x','y'}); s=A(1,1)", (-1, 2))
    return S
