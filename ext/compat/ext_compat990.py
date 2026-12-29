# -*- coding: utf-8 -*-
"""گام ۹۹۰ — سازگاری QUBO از MATLAB Support Package
for Quantum Computing (لاین ۱): نقص‌های D1 تا D8
گام ۹۸۷ (fuzz987-fa.md). ثبت با glob خودکار
ext_compat* پس از ext_fuzz987_qubo؛ mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد (فقط کتابخانهٔ استاندارد
پایتون و numpy موجود). سبد فازینگ گام ۹۸۷ عیناً حفظ
می‌شود: هر مقدار آن سبد (کد نوع و شمار آرگومان و
Dim1 و Dim2 و TotalParams و چک‌سام و Stored و
NumModels و NumType و صفرهای Launched و Connected
و Simulated) بی‌تغییر ماند و فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد؛ شمار
آرگومان هر هشت override نیز عین گام ۹۸۷ ماند (دو
بُعد تحلیلی).
چهار نام مستند غایب ماندهٔ گام ۹۸۷ گرفته شد
(tsp2qubo و qubo2ising و quboResult2knapsack و
quboResult2tsp) و چهار نام مستند رسمی دیگر همان
بستهٔ Quantum Computing از صفحه‌های رسمی MathWorks
افزوده شد (quantumCircuit و querystates و hGate و
cxGate) تا هشت نام تازه کامل شود؛ غیبت هر هشت نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۷۱۵۴
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است. ده نام سادهٔ
مستند غایب دیگر همان بسته صادقانه مانده و
ساخته‌نشده می‌مانند (xGate و yGate و zGate و
compositeGate و qftGate و probability و observe و
plotBlochSphere و mapToBlochSphere و getMatrix) و
دو نام از پیش حاضر qaoa و solve بازسازی نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد
(نشانی‌ها در notes/compat/compat990-fa.md): qubo
مسئلهٔ بهینه‌سازی دودویی درجه‌دو بی‌قید است؛
quboResult نتیجهٔ حل مسئلهٔ QUBO است؛ tabuSearch
الگوریتم جست‌وجوی تابو برای حل QUBO است؛
tabuSearchResult نتیجهٔ حل با الگوریتم جست‌وجوی تابو
است؛ qaoaResult نتیجهٔ حل مسئلهٔ QUBO با QAOA است؛
evaluateObjective تابع هدف QUBO را ارزیابی می‌کند؛
maxcut2qubo مسئلهٔ برش بیشینه را به QUBO تبدیل
می‌کند؛ knapsack2qubo مسئلهٔ کوله‌پشتی را به QUBO
تبدیل می‌کند؛ tsp2qubo مسئلهٔ فروشندهٔ دوره‌گرد را
به QUBO تبدیل می‌کند؛ qubo2ising مسئلهٔ QUBO را به
مشاهده‌پذیر آیزینگ تبدیل می‌کند؛ quboResult2knapsack
نتیجهٔ QUBO را به جواب کوله‌پشتی تبدیل می‌کند؛
quboResult2tsp نتیجهٔ QUBO را به جواب فروشندهٔ
دوره‌گرد تبدیل می‌کند؛ quantumCircuit مدار کوانتومی
می‌سازد؛ querystates حالت‌های ممکن و احتمال
اندازه‌گیری هر حالت را برمی‌گرداند؛ hGate گیت هادامارد
است؛ cxGate گیت X کنترل‌شده است. بیش از این ادعایی
نیست.
overrideها ۸ تاست: هر ۸ نام گام ۹۸۷.
هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند و هیچ مسئلهٔ QUBO ساخته یا حل نمی‌شود، هیچ
جست‌وجوی تابو یا QAOA اجرا نمی‌شود، هیچ تبدیلی
انجام نمی‌شود، هیچ مدار کوانتومی ساخته نمی‌شود و
هیچ حالت کوانتومی پرسیده نمی‌شود و HasQuantumAccess
صفر است.
نشاندن‌ها واقعاً در رجیستری سازگاری این فرایند ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار
تنظیم‌های سازگاری همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.
D1 نیمه‌بسته: هر ۸ نام گام ۹۸۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مسئلهٔ QUBO مستند و Connected صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: quboResult میدان HasSolvedQuboProblem
صفرِ صادقانه و شمار واقعیِ ورودی NumQuboResultSets
و نشاندن سازگاری را دارد؛ هیچ مسئلهٔ QUBO حل
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: tabuSearch میدان HasRunTabuSearch
صفرِ صادقانه و شمار واقعیِ ورودی NumTabuSearchSets
و نشاندن سازگاری را دارد؛ هیچ جست‌وجوی تابو اجرا
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: tabuSearchResult میدان
HasSolvedTabuSearch صفرِ صادقانه و شمار واقعیِ
ورودی NumTabuSearchResultSets و نشاندن سازگاری را
دارد؛ هیچ حلی انجام نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: qaoaResult میدان HasRunQaoa صفرِ
صادقانه و شمار واقعیِ ورودی NumQaoaResultSets و
نشاندن سازگاری را دارد؛ هیچ QAOA اجرا نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: evaluateObjective میدان
HasEvaluatedObjective صفرِ صادقانه و شمار واقعیِ
ورودی NumEvaluateObjectiveSets و نشاندن سازگاری را
دارد؛ هیچ تابع هدفی ارزیابی نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: maxcut2qubo میدان HasConvertedMaxcut
صفرِ صادقانه و شمار واقعیِ ورودی NumMaxcut2quboSets
و نشاندن سازگاری را دارد؛ هیچ تبدیلی انجام نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: knapsack2qubo میدان
HasConvertedKnapsack صفرِ صادقانه و شمار واقعیِ
ورودی NumKnapsack2quboSets و نشاندن سازگاری را
دارد و هشت نام مستند تازهٔ خانواده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ ده نام سادهٔ مستند غایب
دیگر صادقانه مانده‌اند و دو نام از پیش حاضر
بازسازی نشدند و هیچ موتور کوانتومی یا آنیلینگی واقعی
در کار نیست و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (هر هشت نام فقط نام هدف و شمار رکورد
می‌گیرند؛ هیچ تبدیل TSP یا آیزینگ یا کوله‌پشتی و
هیچ ساخت مدار و پرسش حالت و ساخت گیت انجام
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasQuantumAccess و
HasBuiltQuboProblem و NumQuboSets و
HasSolvedQuboProblem و NumQuboResultSets و
HasRunTabuSearch و NumTabuSearchSets و
HasSolvedTabuSearch و NumTabuSearchResultSets و
HasRunQaoa و NumQaoaResultSets و
HasEvaluatedObjective و NumEvaluateObjectiveSets و
HasConvertedMaxcut و NumMaxcut2quboSets و
HasConvertedKnapsack و NumKnapsack2quboSets و
TargetNameLength و NumTsp2quboSets و
HasConvertedTsp و Tsp2quboSetsSet و
NumQubo2isingSets و HasConvertedQuboToIsing و
Qubo2isingSetsSet و NumQuboResult2knapsackSets و
HasConvertedQuboResultToKnapsack و
QuboResult2knapsackSetsSet و NumQuboResult2tspSets و
HasConvertedQuboResultToTsp و QuboResult2tspSetsSet و
NumQuantumCircuitSets و HasBuiltQuantumCircuit و
QuantumCircuitSetsSet و NumQuerystatesSets و
HasQueriedStates و QuerystatesSetsSet و
NumHGateSets و HasCreatedHGate و HGateSetsSet و
NumCxGateSets و HasCreatedCxGate و CxGateSetsSet و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.
"""


def register(H):
    import mr as _mr

    np = H["np"]
    EvalError = H["EvalError"]
    text_of = H["text_of"]
    StructArray = H["StructArray"]
    cat = "QuantumQUBO"
    ORIG = dict(_mr.BUILTINS)
    ORIG_HELP = dict(_mr.BUILTIN_HELP)
    ORIG_CAT = {}
    for _t, _n in _mr._HELP_CATEGORIES:
        for _x in _n:
            ORIG_CAT.setdefault(_x, _t)
    REGISTRY = {}

    NO_ENGINE = ("no Quantum Computing engine is "
                 "available; no QUBO problem was "
                 "built or solved, no tabu search "
                 "or QAOA was run, no conversion "
                 "was performed, no quantum "
                 "circuit was built and no "
                 "quantum state was queried")

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def augment(obj, extra):
        d = obj.data[0][0]
        for k, v in extra.items():
            d[k] = v
            if k not in obj.fields:
                obj.fields.append(k)
        return obj

    def text(name, v, what="متن"):
        t = text_of(v)
        if t is None or not t:
            err(name, f"{what} متن لازم است")
        return t

    def scalar(name, v, what):
        try:
            arr = np.asarray(v, dtype=float)
        except (TypeError, ValueError):
            err(name, f"{what} اسکالر متناهی لازم است")
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        return float(arr.ravel()[0])

    def posint(name, v, what, lo):
        x = scalar(name, v, what)
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} "
                      "لازم است")
        return int(x)

    def csum(s):
        return sum(ord(c) for c in s)

    def store(dim1, dim2, setting):
        entry = REGISTRY.setdefault((dim1, dim2), {})
        entry[setting] = 1
        return len(entry)

    # ---------- overrides (D1-D8) ----------
    KIND = {
        "qubo": "qubo",
        "quboResult": "quboResult",
        "tabuSearch": "tabuSearch",
        "tabuSearchResult": "tabuSearchResult",
        "qaoaResult": "qaoaResult",
        "evaluateObjective": "evaluateObjective",
        "maxcut2qubo": "maxcut2qubo",
        "knapsack2qubo": "knapsack2qubo",
    }
    MODE = {
        "qubo": "Qubo",
        "quboResult": "QuboResult",
        "tabuSearch": "TabuSearch",
        "tabuSearchResult": "TabuSearchResult",
        "qaoaResult": "QaoaResult",
        "evaluateObjective": "EvaluateObjective",
        "maxcut2qubo": "Maxcut2qubo",
        "knapsack2qubo": "Knapsack2qubo",
    }
    ENGINE = {nm: "QuantumQUBO" for nm in KIND}
    SPECIFIC = {
        "qubo": ("HasBuiltQuboProblem", "NumQuboSets"),
        "quboResult": (
            "HasSolvedQuboProblem",
            "NumQuboResultSets"),
        "tabuSearch": (
            "HasRunTabuSearch", "NumTabuSearchSets"),
        "tabuSearchResult": (
            "HasSolvedTabuSearch",
            "NumTabuSearchResultSets"),
        "qaoaResult": (
            "HasRunQaoa", "NumQaoaResultSets"),
        "evaluateObjective": (
            "HasEvaluatedObjective",
            "NumEvaluateObjectiveSets"),
        "maxcut2qubo": (
            "HasConvertedMaxcut",
            "NumMaxcut2quboSets"),
        "knapsack2qubo": (
            "HasConvertedKnapsack",
            "NumKnapsack2quboSets"),
    }

    def _override(name):
        def fn(it, a):
            obj = ORIG[name](it, a)
            d = obj.data[0][0]
            dim1 = float(np.asarray(
                d["Dim1"], dtype=float).ravel()[0])
            dim2 = float(np.asarray(
                d["Dim2"], dtype=float).ravel()[0])
            base = float(np.asarray(
                d["NumModels"], dtype=float).ravel()[0])
            n_compat = store(dim1, dim2,
                             "model:" + name)
            has_f, num_f = SPECIFIC[name]
            extra = {
                "Message": NO_ENGINE,
                "Kind": KIND[name],
                "Mode": MODE[name],
                "Engine": ENGINE[name],
                "HasCompatStreaming": sc(1),
                "NumCompatSettings": sc(n_compat),
                "TotalNumModels": sc(base + n_compat),
                "NumNameValuePairs": sc(0),
                "HasQuantumAccess": sc(0),
                has_f: sc(0),
                num_f: sc(dim1)}
            return augment(obj, extra)
        return fn

    OVERRIDE_FNS = {nm: _override(nm) for nm in KIND}

    # ---------- new plain names (D8) ----------
    def _new(name, code, kind, dim1, dim2, total, nargs,
             texts, extra_sum, specific):
        n_compat = store(dim1, dim2, "new:" + name)
        d = {
            "Type": name, "Kind": kind,
            "Engine": "QuantumQUBO",
            "TypeCode": sc(code), "NumArgs": sc(nargs),
            "Dim1": sc(dim1), "Dim2": sc(dim2),
            "TotalParams": sc(total),
            "Checksum": sc(
                code * 100000 + dim1 * 1000
                + dim2 * 10 + total
                + sum(csum(t) for t in texts)
                + extra_sum),
            "Stored": sc(1),
            "HasCompatStreaming": sc(1),
            "NumCompatSettings": sc(n_compat),
            "Launched": sc(0), "Connected": sc(0),
            "NumNameValuePairs": sc(0),
            "HasQuantumAccess": sc(0),
            "Message": NO_ENGINE,
            "Simulated": sc(1)}
        d.update(specific)
        return struct(d)

    def _prop(name, code, num_f, has_f, done_f):
        def fn(it, a):
            if len(a) != 2:
                err(name, f"targetName و {num_f} لازم است")
            target = text(name, a[0], "targetName")
            count = posint(name, a[1], num_f, 0)
            return _new(
                name, code, name, len(target), count,
                len(a), len(a), [target], 0,
                {"TargetNameLength": sc(len(target)),
                 num_f: sc(count),
                 has_f: sc(0),
                 done_f: sc(0)})
        return fn

    tsp2qubo = _prop(
        "tsp2qubo", 9, "NumTsp2quboSets",
        "HasConvertedTsp", "Tsp2quboSetsSet")
    qubo2ising = _prop(
        "qubo2ising", 10, "NumQubo2isingSets",
        "HasConvertedQuboToIsing",
        "Qubo2isingSetsSet")
    quboResult2knapsack = _prop(
        "quboResult2knapsack", 11,
        "NumQuboResult2knapsackSets",
        "HasConvertedQuboResultToKnapsack",
        "QuboResult2knapsackSetsSet")
    quboResult2tsp = _prop(
        "quboResult2tsp", 12,
        "NumQuboResult2tspSets",
        "HasConvertedQuboResultToTsp",
        "QuboResult2tspSetsSet")
    quantumCircuit = _prop(
        "quantumCircuit", 13,
        "NumQuantumCircuitSets",
        "HasBuiltQuantumCircuit",
        "QuantumCircuitSetsSet")
    querystates = _prop(
        "querystates", 14, "NumQuerystatesSets",
        "HasQueriedStates", "QuerystatesSetsSet")
    hGate = _prop(
        "hGate", 15, "NumHGateSets",
        "HasCreatedHGate", "HGateSetsSet")
    cxGate = _prop(
        "cxGate", 16, "NumCxGateSets",
        "HasCreatedCxGate", "CxGateSetsSet")

    OVERRIDES = {nm: (2, 1) for nm in KIND}
    NEW = {
        "tsp2qubo": (
            tsp2qubo,
            "tsp2qubo\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تبدیلی به QUBO انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=tsp2qubo('tgt990a',2);"
            " s=h.NumTsp2quboSets;", (2, 1)),
        "qubo2ising": (
            qubo2ising,
            "qubo2ising\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تبدیلی به آیزینگ انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=qubo2ising('tgt990bb',2);"
            " s=h.NumQubo2isingSets;", (2, 1)),
        "quboResult2knapsack": (
            quboResult2knapsack,
            "quboResult2knapsack\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تبدیلی به جواب کوله‌پشتی انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=quboResult2knapsack('tgt990ccc',2);"
            " s=h.NumQuboResult2knapsackSets;", (2, 1)),
        "quboResult2tsp": (
            quboResult2tsp,
            "quboResult2tsp\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ تبدیلی به جواب فروشندهٔ دوره‌گرد انجام نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=quboResult2tsp('tgt990dddd',2);"
            " s=h.NumQuboResult2tspSets;", (2, 1)),
        "quantumCircuit": (
            quantumCircuit,
            "quantumCircuit\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ مدار کوانتومی ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=quantumCircuit('tgt990eeeee',2);"
            " s=h.NumQuantumCircuitSets;", (2, 1)),
        "querystates": (
            querystates,
            "querystates\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ حالت کوانتومی پرسیده نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=querystates('tgt990ffffff',2);"
            " s=h.NumQuerystatesSets;", (2, 1)),
        "hGate": (
            hGate,
            "hGate\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گیت هادامارد ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=hGate('tgt990ggggggg',2);"
            " s=h.NumHGateSets;", (2, 1)),
        "cxGate": (
            cxGate,
            "cxGate\nنشاندن تحلیلی نام هدف در رجیستری سازگاری؛ گیت X کنترل‌شده ساخته نمی‌شود و Launched و Connected صفرند.\n"
            "مثال: h=cxGate('tgt990hhhhhhhh',2);"
            " s=h.NumCxGateSets;", (2, 1)),
    }

    out = {}
    for nm, arity in OVERRIDES.items():
        out[nm] = (OVERRIDE_FNS[nm], ORIG_HELP[nm],
                   arity, ORIG_CAT.get(nm, cat))
    for nm, (fn, help_text, arity) in NEW.items():
        out[nm] = (fn, help_text, arity, cat)
    return out
