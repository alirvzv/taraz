"""گام ۵۱۰ — ماندهٔ Fuzzy Logic Toolbox (لاین ۲).

هستهٔ خانواده در گام ۴۱۰ ساخته شد و هر پانزده نام نامزد این گام
(trimf تا gensurf) از پیش موجود بود؛ ده نام مستند غایب این گام
ساخته شد: linsmf و linzmf (اشباع خطی S و Z، از R2022a)،
removeInput و removeOutput و removeMF (حذف با پاک‌سازی خودکار
قاعده‌ها)، صورت‌های قدیمی rmmf و rmvar، convertToSugeno
(پیامد constant برابر مرکز ثقل MF خروجی ممدانی)، و سازنده‌های
fismf (پیش‌فرض trimf و [0 0.5 1] و نام mf) و fisvar.
قرارداد هر نام از صفحه‌های رسمی MathWorks خوانده شد؛ شاهد
فازینگ بذردار در برابر هویت‌های تحلیلی است (گزارش fuzz510-fa.md).
FIS همان struct گام ۴۱۰ است و هیچ نام موجودی override نمی‌شود.
"""


def register(H):
    import copy

    np = H["np"]
    EvalError = H["EvalError"]
    multi_out = H["multi_out"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "کنترل و سیستم"

    def err(msg):
        raise EvalError(msg)

    VAR_FIELDS = ["Name", "Range", "MembershipFunctions"]
    MF_FIELDS = ["Name", "Type", "Parameters"]
    RULE_FIELDS = ["Antecedent", "Consequent", "Weight",
                   "Connection"]
    FIS_FIELDS = ["Name", "Type", "AndMethod", "OrMethod",
                  "ImpMethod", "AggMethod",
                  "DefuzzificationMethod", "Inputs", "Outputs",
                  "Rules"]
    MF_NPARAM = {"trimf": 3, "trapmf": 4, "gaussmf": 2,
                 "gauss2mf": 4, "gbellmf": 3, "sigmf": 2,
                 "dsigmf": 4, "psigmf": 4, "pimf": 4, "smf": 2,
                 "zmf": 2, "linsmf": 2, "linzmf": 2,
                 "constant": 1}

    def num_vec(v, name, what):
        if isinstance(v, np.ndarray) and v.dtype != object \
                and not np.iscomplexobj(v):
            a = np.asarray(v, dtype=float)
            if a.ndim <= 2 and min(a.shape + (1,)) == 1 \
                    and a.size and np.all(np.isfinite(a)):
                return a.ravel()
        err(f"{name}: {what} بردار عددی متناهی باشد")

    def struct_list(sa):
        return [d for row in sa.data for d in row]

    def make_structs(fields, dicts):
        if not dicts:
            return StructArray(fields, [[]])
        return StructArray(fields, [[d for d in dicts]])

    def is_fis(v):
        return isinstance(v, StructArray) \
            and set(FIS_FIELDS) <= set(v.fields) and v.size == 1

    def need_fis(v, name):
        if not is_fis(v):
            err(f"{name}: ورودی نخست FIS باشد (mamfis یا sugfis)")
        return copy.deepcopy(v)

    def fis_dict(f):
        return f.data[0][0]

    # ---------- linsmf / linzmf ----------
    def lin_mf(kind):
        def fn(it, a):
            if len(a) != 2:
                err(f"{kind}: دو ورودی می‌خواهد: {kind}(x,[a b])")
            if not (isinstance(a[0], np.ndarray)
                    and a[0].dtype != object
                    and not np.iscomplexobj(a[0])):
                err(f"{kind}: x آرایهٔ عددی باشد")
            p = num_vec(a[1], kind, "params")
            if len(p) != 2 or p[0] > p[1]:
                err(f"{kind}: params [a b] با a<=b باشد")
            x = np.asarray(a[0], dtype=float)
            lo, hi = p
            if lo == hi:  # crisp step at a == b (documented)
                y = (x >= hi).astype(float)
            else:
                y = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
            return y if kind == "linsmf" else 1.0 - y
        return fn

    # ---------- rule cleanup helpers ----------
    def rules_of(d):
        return struct_list(d["Rules"])

    def store_rules(d, rules):
        d["Rules"] = make_structs(RULE_FIELDS, rules)

    def drop_rule_column(d, field, idx):
        """removeInput/removeOutput: variable leaves the rule set."""
        keep = []
        for r in rules_of(d):
            col = np.asarray(r[field], dtype=float).ravel()
            if len(col) > idx:
                col = np.delete(col, idx)
            r[field] = col.reshape(1, -1)
            keep.append(r)
        store_rules(d, keep)

    def purge_mf_refs(d, field, var_idx, mf_idx):
        """removeMF: references vanish; a rule whose antecedent
        held only this MF is removed (documented); indices above
        the removed MF shift down by one."""
        keep = []
        for r in rules_of(d):
            col = np.asarray(r[field], dtype=float).ravel().copy()
            if len(col) > var_idx:
                ref = col[var_idx]
                if abs(ref) == mf_idx + 1:
                    col[var_idx] = 0.0
                elif abs(ref) > mf_idx + 1:
                    col[var_idx] = np.sign(ref) * (abs(ref) - 1)
            r[field] = col.reshape(1, -1)
            ant = np.asarray(r["Antecedent"], dtype=float)
            if field == "Antecedent" and not np.any(ant != 0):
                continue  # antecedent emptied: rule removed
            keep.append(r)
        store_rules(d, keep)

    def find_var(d, var_name, name, var_type=None):
        kinds = (("input", "Inputs"), ("output", "Outputs"))
        if var_type is not None:
            kinds = tuple(k for k in kinds if k[0] == var_type)
        hits = []
        for kind, key in kinds:
            for i, v in enumerate(struct_list(d[key])):
                if v["Name"] == var_name:
                    hits.append((kind, key, i, v))
        if not hits:
            err(f"{name}: متغیر '{var_name}' در FIS نیست")
        if len(hits) > 1:
            err(f"{name}: نام '{var_name}' هم ورودی است هم خروجی؛"
                " 'VariableType' را مشخص کنید")
        return hits[0]

    def remove_var(kind, name):
        def fn(it, a):
            if len(a) != 2:
                err(f"{name}: {name}(fis,varName) می‌خواهد")
            f = need_fis(a[0], name)
            d = fis_dict(f)
            nm = text_of(a[1])
            if nm is None:
                err(f"{name}: نام متغیر رشته باشد")
            key = "Inputs" if kind == "input" else "Outputs"
            vars_ = struct_list(d[key])
            idx = next((i for i, v in enumerate(vars_)
                        if v["Name"] == nm), None)
            if idx is None:
                err(f"{name}: متغیر '{nm}' یافت نشد")
            del vars_[idx]
            d[key] = make_structs(VAR_FIELDS, vars_)
            drop_rule_column(
                d, "Antecedent" if kind == "input"
                else "Consequent", idx)
            return f
        return fn

    def remove_mf(it, a):
        name = "removeMF"
        if len(a) not in (3, 5):
            err("removeMF: removeMF(fis,varName,mfName) می‌خواهد")
        var_type = None
        if len(a) == 5:
            key = text_of(a[3])
            val = text_of(a[4])
            if key is None or key.strip().lower() != "variabletype" \
                    or val is None or val.strip().lower() not in (
                        "input", "output"):
                err("removeMF: گزینه فقط 'VariableType',"
                    "'input'|'output' است")
            var_type = val.strip().lower()
        var_nm, mf_nm = text_of(a[1]), text_of(a[2])
        if var_nm is None or mf_nm is None:
            err("removeMF: نام متغیر و MF رشته باشند")
        if not is_fis(a[0]):
            # varOut = removeMF(varIn,varName,mfName)
            v = a[0]
            if isinstance(v, StructArray) \
                    and set(VAR_FIELDS) <= set(v.fields) \
                    and v.size == 1:
                out = copy.deepcopy(v)
                vd = out.data[0][0]
                mfs = struct_list(vd["MembershipFunctions"])
                j = next((k for k, m in enumerate(mfs)
                          if m["Name"] == mf_nm), None)
                if j is None:
                    err(f"removeMF: MF '{mf_nm}' نیست")
                del mfs[j]
                vd["MembershipFunctions"] = make_structs(
                    MF_FIELDS, mfs)
                return out
            err("removeMF: ورودی نخست FIS یا fisvar باشد")
        f = need_fis(a[0], name)
        d = fis_dict(f)
        kind, key, idx, v = find_var(d, var_nm, name, var_type)
        vars_ = struct_list(d[key])
        mfs = struct_list(v["MembershipFunctions"])
        j = next((k for k, m in enumerate(mfs)
                  if m["Name"] == mf_nm), None)
        if j is None:
            err(f"removeMF: MF '{mf_nm}' نیست")
        del mfs[j]
        vars_[idx]["MembershipFunctions"] = make_structs(
            MF_FIELDS, mfs)
        d[key] = make_structs(VAR_FIELDS, vars_)
        purge_mf_refs(d, "Antecedent" if kind == "input"
                      else "Consequent", idx, j)
        return f

    # ---------- legacy rmmf / rmvar ----------
    def var_index(d, var_type, idx_val, name):
        if var_type not in ("input", "output"):
            err(f"{name}: varType 'input' یا 'output' باشد")
        key = "Inputs" if var_type == "input" else "Outputs"
        arr = num_vec(idx_val, name, "varIndex")
        if len(arr) != 1 or arr[0] != int(arr[0]) \
                or not 1 <= arr[0] <= len(struct_list(d[key])):
            err(f"{name}: شاخص متغیر بیرون بازه است")
        return key, int(arr[0]) - 1

    def rmmf(it, a):
        name = "rmmf"
        if len(a) != 5:
            err("rmmf: rmmf(fis,varType,varIndex,'mf',mfIndex)"
                " می‌خواهد")
        f = need_fis(a[0], name)
        d = fis_dict(f)
        vt = text_of(a[1])
        lit = text_of(a[3])
        if vt is None or lit is None \
                or lit.strip().lower() != "mf":
            err("rmmf: صورت rmmf(fis,'input'|'output',index,"
                "'mf',mfIndex) است")
        kind = vt.strip().lower()
        key, idx = var_index(d, kind, a[2], name)
        vars_ = struct_list(d[key])
        mfs = struct_list(vars_[idx]["MembershipFunctions"])
        arr = num_vec(a[4], name, "mfIndex")
        if len(arr) != 1 or arr[0] != int(arr[0]) \
                or not 1 <= arr[0] <= len(mfs):
            err("rmmf: شاخص MF بیرون بازه است")
        j = int(arr[0]) - 1
        del mfs[j]
        vars_[idx]["MembershipFunctions"] = make_structs(
            MF_FIELDS, mfs)
        d[key] = make_structs(VAR_FIELDS, vars_)
        purge_mf_refs(d, "Antecedent" if kind == "input"
                      else "Consequent", idx, j)
        return f

    def rmvar(it, a):
        name = "rmvar"
        if len(a) != 3:
            err("rmvar: rmvar(fis,varType,varIndex) می‌خواهد")
        f = need_fis(a[0], name)
        d = fis_dict(f)
        vt = text_of(a[1])
        if vt is None:
            err("rmvar: varType رشته باشد")
        kind = vt.strip().lower()
        key, idx = var_index(d, kind, a[2], name)
        field = "Antecedent" if kind == "input" else "Consequent"
        in_use = any(
            len(np.asarray(r[field], dtype=float).ravel()) > idx
            and np.asarray(r[field], dtype=float).ravel()[idx] != 0
            for r in rules_of(d))
        if in_use:
            # documented: a variable in use in the rule list
            # cannot be removed; errorStr carries the message
            msg = ("rmvar: متغیر در فهرست قاعده‌ها به کار رفته"
                   " است؛ نخست قاعده‌هایش را بردارید")
            if it._nout_stack[-1] >= 2:
                return multi_out(it, [f, msg])
            err(msg)
        vars_ = struct_list(d[key])
        del vars_[idx]
        d[key] = make_structs(VAR_FIELDS, vars_)
        drop_rule_column(d, field, idx)
        return multi_out(it, [f, ""])

    # ---------- convertToSugeno ----------
    def mf_values(kind, x, p):
        # closed forms needed for output-MF centroids
        if kind == "trimf":
            a_, b_, c_ = p
            left = np.ones_like(x) if a_ == b_ else np.clip(
                (x - a_) / (b_ - a_), 0, 1)
            right = np.ones_like(x) if b_ == c_ else np.clip(
                (c_ - x) / (c_ - b_), 0, 1)
            return np.minimum(left, right) * (x >= a_) * (x <= c_)
        if kind == "trapmf":
            a_, b_, c_, d_ = p
            left = np.ones_like(x) if a_ == b_ else np.clip(
                (x - a_) / (b_ - a_), 0, 1)
            right = np.ones_like(x) if c_ == d_ else np.clip(
                (d_ - x) / (d_ - c_), 0, 1)
            return np.minimum(left, right) * (x >= a_) * (x <= d_)
        if kind == "gaussmf":
            return np.exp(-0.5 * ((x - p[1]) / p[0]) ** 2)
        if kind == "gauss2mf":
            s1, c1, s2, c2 = p
            return np.where(
                x < c1, np.exp(-0.5 * ((x - c1) / s1) ** 2),
                np.where(x > c2,
                         np.exp(-0.5 * ((x - c2) / s2) ** 2), 1.0))
        if kind == "gbellmf":
            return 1.0 / (1.0 + np.abs((x - p[2]) / p[0])
                          ** (2 * p[1]))
        if kind == "sigmf":
            z = p[0] * (x - p[1])
            return np.where(z >= 0, 1 / (1 + np.exp(-z)),
                            np.exp(z) / (1 + np.exp(z)))
        if kind == "dsigmf":
            return mf_values("sigmf", x, p[:2]) \
                - mf_values("sigmf", x, p[2:])
        if kind == "psigmf":
            return mf_values("sigmf", x, p[:2]) \
                * mf_values("sigmf", x, p[2:])
        if kind in ("smf", "zmf", "linsmf", "linzmf"):
            a_, b_ = p
            if kind == "linsmf":
                return np.clip((x - a_) / (b_ - a_), 0, 1) \
                    if a_ < b_ else (x >= b_).astype(float)
            if kind == "linzmf":
                return 1.0 - mf_values("linsmf", x, p)
            t = np.clip((x - a_) / (b_ - a_), 0, 1)
            s = np.where(t <= 0.5, 2 * t ** 2,
                         1 - 2 * (1 - t) ** 2)
            return s if kind == "smf" else 1.0 - s
        if kind == "pimf":
            return mf_values("smf", x, p[:2]) \
                * mf_values("zmf", x, p[2:])
        err(f"convertToSugeno: نوع MF خروجی '{kind}' شناخته نیست")

    def convert_to_sugeno(it, a):
        name = "convertToSugeno"
        if len(a) != 1:
            err("convertToSugeno: convertToSugeno(fis) می‌خواهد")
        f = need_fis(a[0], name)
        d = fis_dict(f)
        if d["Type"] != "mamdani":
            err("convertToSugeno: ورودی FIS ممدانی باشد")
        outputs = struct_list(d["Outputs"])
        for v in outputs:
            lo, hi = np.asarray(v["Range"], dtype=float).ravel()
            x = np.linspace(lo, hi, 20001)
            mfs = struct_list(v["MembershipFunctions"])
            for m in mfs:
                p = np.asarray(m["Parameters"],
                               dtype=float).ravel()
                mu = mf_values(m["Type"].strip().lower(), x, p)
                area = (getattr(np, "trapezoid", None) or np.trapz)(mu, x)
                if area <= 0:
                    err("convertToSugeno: MF خروجی مساحت صفر دارد")
                centroid = (getattr(np, "trapezoid", None) or np.trapz)(x * mu, x) / area
                m["Type"] = "constant"
                m["Parameters"] = np.array([[centroid]])
            v["MembershipFunctions"] = make_structs(MF_FIELDS, mfs)
        d["Outputs"] = make_structs(VAR_FIELDS, outputs)
        d["Type"] = "sugeno"
        d["ImpMethod"] = "prod"
        d["AggMethod"] = "sum"
        d["DefuzzificationMethod"] = "wtaver"
        return f

    # ---------- fismf / fisvar constructors ----------
    def check_mf(kind, p, name):
        if kind not in MF_NPARAM and kind != "linear":
            err(f"{name}: نوع تابع عضویت '{kind}' شناخته نیست")
        if kind == "linear":
            if len(p) < 2:
                err(f"{name}: پارامتر linear دست‌کم دو عدد است")
        elif len(p) != MF_NPARAM[kind]:
            err(f"{name}: {kind} {MF_NPARAM[kind]} پارامتر"
                f" می‌خواهد، {len(p)} آمد")
        return p

    def fismf(it, a):
        name = "fismf"
        mf_name, mf_type, params = "mf", "trimf", [0.0, 0.5, 1.0]
        rest = list(a)
        if rest and text_of(rest[0]) is not None \
                and text_of(rest[0]).strip().lower() != "name":
            mf_type = text_of(rest[0]).strip().lower()
            if len(rest) < 2:
                err("fismf: fismf(type,parameters) می‌خواهد")
            params = num_vec(rest[1], name, "parameters")
            rest = rest[2:]
        while rest:
            key = text_of(rest[0]) if rest else None
            if key is None or key.strip().lower() != "name" \
                    or len(rest) < 2:
                err("fismf: گزینه فقط 'Name',name است")
            nm = text_of(rest[1])
            if nm is None:
                err("fismf: Name رشته باشد")
            mf_name = nm
            rest = rest[2:]
        p = check_mf(mf_type, np.asarray(params, dtype=float),
                     name)
        return StructArray(MF_FIELDS, [[{
            "Name": mf_name, "Type": mf_type,
            "Parameters": p.reshape(1, -1)}]])

    def fisvar(it, a):
        name = "fisvar"
        rng, var_name = [0.0, 1.0], ""
        rest = list(a)
        if rest and isinstance(rest[0], np.ndarray):
            rng = num_vec(rest[0], name, "range")
            rest = rest[1:]
        while rest:
            key = text_of(rest[0])
            if key is None or key.strip().lower() != "name" \
                    or len(rest) < 2:
                err("fisvar: گزینه فقط 'Name',name است")
            nm = text_of(rest[1])
            if nm is None:
                err("fisvar: Name رشته باشد")
            var_name = nm
            rest = rest[2:]
        rng = np.asarray(rng, dtype=float).ravel()
        if len(rng) != 2 or not rng[0] < rng[1]:
            err("fisvar: range [min max] با min<max باشد")
        return StructArray(VAR_FIELDS, [[{
            "Name": var_name, "Range": rng.reshape(1, 2),
            "MembershipFunctions": make_structs(MF_FIELDS, [])}]])

    S = {}

    def add(name, fn, help_text, arity):
        S[name] = (fn, help_text, arity, cat)

    add("linsmf", lin_mf("linsmf"),
        "y = linsmf(x,[a b])\nتابع عضویت اشباع خطی S: صفر تا a،"
        " خطی تا ۱ در b، و ۱ پس از آن؛ a=b گام تیز است.\n"
        "مثال: y = linsmf([0 5 10],[0 10])", (2, 1))
    add("linzmf", lin_mf("linzmf"),
        "y = linzmf(x,[a b])\nتابع عضویت اشباع خطی Z: یک تا a،"
        " خطی تا ۰ در b، و ۰ پس از آن؛ a=b گام تیز است.\n"
        "مثال: y = linzmf([0 5 10],[0 10])", (2, 1))
    add("removeInput", remove_var("input", "removeInput"),
        "fis = removeInput(fis,varName)\nورودی نام‌برده را"
        " برمی‌دارد و از مجموعهٔ قاعده‌ها نیز حذفش می‌کند.\n"
        "مثال: fis = removeInput(addInput(mamfis(),[0 10],"
        "'Name','s'),'s')", (2, 1))
    add("removeOutput", remove_var("output", "removeOutput"),
        "fis = removeOutput(fis,varName)\nخروجی نام‌برده را"
        " برمی‌دارد و از مجموعهٔ قاعده‌ها نیز حذفش می‌کند.\n"
        "مثال: fis = removeOutput(addOutput(mamfis(),[0 30],"
        "'Name','tip'),'tip')", (2, 1))
    add("removeMF", remove_mf,
        "fis = removeMF(fis,varName,mfName)\nتابع عضویت نام‌برده"
        " را برمی‌دارد و ارجاع‌هایش را از قاعده‌ها پاک می‌کند؛"
        " قاعده‌ای که پیش‌فرضش تنها همان MF بود حذف می‌شود.\n"
        "مثال: fis = addInput(mamfis(),[0 10],'Name','s'); "
        "fis = addMF(fis,'s','trimf',[0 0 5],'Name','poor'); "
        "fis = removeMF(fis,'s','poor')", (5, 1))
    add("rmmf", rmmf,
        "fis = rmmf(fis,'input'|'output',varIndex,'mf',mfIndex)\n"
        "صورت قدیمی برداشتن تابع عضویت با شاخص.\n"
        "مثال: fis = addvar(mamfis(),'input','s',[0 10]); "
        "fis = addmf(fis,'input',1,'poor','trimf',[0 0 5]); "
        "fis = rmmf(fis,'input',1,'mf',1)", (5, 1))
    add("rmvar", rmvar,
        "[fis,errorStr] = rmvar(fis,'input'|'output',varIndex)\n"
        "صورت قدیمی برداشتن متغیر با شاخص؛ متغیر به‌کاررفته در"
        " قاعده‌ها برداشته نمی‌شود و errorStr پیام را می‌برد.\n"
        "مثال: fis = addvar(mamfis(),'input','s',[0 10]); "
        "fis = rmvar(fis,'input',1)", (3, 2))
    add("convertToSugeno", convert_to_sugeno,
        "fis2 = convertToSugeno(fis1)\nFIS ممدانی را به سوگنو"
        " بدل می‌کند؛ هر MF خروجی constant برابر مرکز ثقل MF"
        " ممدانی متناظر می‌شود.\n"
        "مثال: fis = mamfis(); fis = addvar(fis,'input','s',"
        "[0 10]); fis = addmf(fis,'input',1,'poor','trimf',"
        "[0 0 5]); fis = addvar(fis,'output','tip',[0 30]); "
        "fis = addmf(fis,'output',1,'cheap','trimf',[0 5 10]); "
        "fis = addrule(fis,[1 1 1 1]); "
        "fis2 = convertToSugeno(fis)", (1, 1))
    add("fismf", fismf,
        "mf = fismf(type,parameters,'Name',name)\nتابع عضویت"
        " فازی؛ پیش‌فرض trimf با [0 0.5 1] و نام mf.\n"
        "مثال: mf = fismf('trapmf',[10 15 20 25])", (4, 1))
    add("fisvar", fisvar,
        "var = fisvar(range,'Name',name)\nمتغیر فازی با بازهٔ"
        " [min max] و بی تابع عضویت.\n"
        "مثال: var = fisvar([0 10],'Name','service')", (3, 1))
    return S
