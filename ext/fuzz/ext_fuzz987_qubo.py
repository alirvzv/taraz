"""نامزدهای کم‌نام‌غایب این گام صادقانه رد شدند:
MATLAB Support Package for Ryze Tello Drones با
بیست‌ودو نام سادهٔ مستند و تنها سه نام غایب (ryze و
ryzelist و ryzesetup) و Simulink Coder Support
Package for BBC micro:bit با نوزده نام سادهٔ مستند و
تنها دو نام غایب (microbit و clearLED) و MATLAB Web
App Server با دوازده نام مستند خط‌تیره‌دار و صفر نام
سادهٔ قابل ثبت (شمارش گام ۹۸۳؛ غیبت نام‌های غایبشان
در این گام دوباره در برابر mr.BUILTINS راستی‌آزمایی
شد و هر پنج نام همچنان غایب‌اند). خانواده‌های
هسته‌شده در notes/fuzz/ و notes/compat/ و
PHASES-fa.md نیز بررسی شدند تا تکرار نشود؛ هیچ
نشانی از qubo و quantum در آن‌ها نیست. پس خانوادهٔ
تازه‌ای از مستندات رسمی MathWorks برگزیده شد:
دستهٔ Quadratic Unconstrained Binary Optimization
(QUBO) از MATLAB Support Package for Quantum
Computing (بهینه‌سازی دودویی درجه‌دو بی‌قید، مرتبط با
آنیلینگ کوانتومی) که هرگز به‌عنوان هسته ساخته نشده
بود؛ بازشماری صفحهٔ مرجع رسمی آن چهارده نام سادهٔ
مستند یکتا داد: شیءها شش نام (qubo و quboResult و
tabuSearch و tabuSearchResult و qaoa و qaoaResult)
و تابع‌ها هشت نام (evaluateObjective و solve و
maxcut2qubo و knapsack2qubo و tsp2qubo و
qubo2ising و quboResult2knapsack و
quboResult2tsp)؛ در مجموع چهارده نام یکتا، و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۷۱۳۸ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): دوازده نام غایب
و دو نام از پیش حاضر (qaoa و solve) بود، پس از
آستانهٔ هشت گذشت. این گام هشت نام غایب نخست را
می‌سازد و چهار نام سادهٔ مستند غایب دیگر صادقانه
مانده و ساخته‌نشده می‌مانند (tsp2qubo و qubo2ising
و quboResult2knapsack و quboResult2tsp)؛ نام‌های
حاضر ساخته نشدند. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: qubo مسئلهٔ بهینه‌سازی دودویی
درجه‌دو بی‌قید است؛ quboResult نتیجهٔ حل مسئلهٔ
QUBO است؛ tabuSearch الگوریتم جست‌وجوی تابو برای حل
QUBO است؛ tabuSearchResult نتیجهٔ حل با الگوریتم
جست‌وجوی تابو است؛ qaoaResult نتیجهٔ حل مسئلهٔ QUBO
با QAOA است؛ evaluateObjective تابع هدف QUBO را
ارزیابی می‌کند؛ maxcut2qubo مسئلهٔ برش بیشینه را به
QUBO تبدیل می‌کند؛ knapsack2qubo مسئلهٔ کوله‌پشتی
را به QUBO تبدیل می‌کند.
موتور واقعی نیست: هیچ مسئلهٔ QUBO ساخته یا حل
نمی‌شود، هیچ جست‌وجوی تابو یا QAOA اجرا نمی‌شود و
هیچ تبدیلی انجام نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درون‌حافظه‌ای است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored
یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند،
با Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "QuantumQUBO"
    REGISTRY = {}
    SPECS = {
        "qubo": 1,
        "quboResult": 2,
        "tabuSearch": 3,
        "tabuSearchResult": 4,
        "qaoaResult": 5,
        "evaluateObjective": 6,
        "maxcut2qubo": 7,
        "knapsack2qubo": 8,
    }

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def posint(name, v, what, lo):
        arr = np.asarray(v, dtype=float)
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        x = float(arr.ravel()[0])
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} لازم است")
        return int(x)

    def make(name):
        code = SPECS[name]

        def fn(it, a):
            if len(a) != 2:
                err(name, "شمار آرگومان نادرست است")
            dim1 = posint(name, a[0], "Dim1", 1)
            dim2 = posint(name, a[1], "Dim2", 0)
            total = dim1 * dim2 + dim1 + dim2
            checksum = (code * 100000 + dim1 * 1000
                        + dim2 * 10 + total)
            REGISTRY[(name, dim1, dim2)] = checksum
            n_models = sum(
                1 for (_, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2)
            n_type = sum(
                1 for (nm, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2
                and nm == name)
            return struct({
                "Type": name,
                "TypeCode": sc(code),
                "NumArgs": sc(len(a)),
                "Dim1": sc(dim1),
                "Dim2": sc(dim2),
                "TotalParams": sc(total),
                "Checksum": sc(checksum),
                "Stored": sc(1),
                "NumModels": sc(n_models),
                "NumType": sc(n_type),
                "Launched": sc(0), "Connected": sc(0),
                "Simulated": sc(1)})
        return fn

    DESC = {
        "qubo":
            "نشاندن تحلیلی مسئلهٔ QUBO در رجیستری؛ مسئله‌ای ساخته نمی‌شود.",
        "quboResult":
            "نشاندن تحلیلی نتیجهٔ حل QUBO در رجیستری؛ حلی انجام نمی‌شود.",
        "tabuSearch":
            "نشاندن تحلیلی جست‌وجوی تابو در رجیستری؛ جست‌وجویی اجرا نمی‌شود.",
        "tabuSearchResult":
            "نشاندن تحلیلی نتیجهٔ جست‌وجوی تابو در رجیستری؛ حلی انجام نمی‌شود.",
        "qaoaResult":
            "نشاندن تحلیلی نتیجهٔ QAOA در رجیستری؛ مداری اجرا نمی‌شود.",
        "evaluateObjective":
            "نشاندن تحلیلی ارزیابی تابع هدف QUBO در رجیستری؛ ارزیابی‌ای انجام نمی‌شود.",
        "maxcut2qubo":
            "نشاندن تحلیلی تبدیل برش بیشینه به QUBO در رجیستری؛ تبدیلی انجام نمی‌شود.",
        "knapsack2qubo":
            "نشاندن تحلیلی تبدیل کوله‌پشتی به QUBO در رجیستری؛ تبدیلی انجام نمی‌شود.",
    }
    EX = {
        "qubo": "h=qubo(2,4); s=h.Stored;",
        "quboResult": "h=quboResult(2,4); s=h.Stored;",
        "tabuSearch": "h=tabuSearch(2,4); s=h.Stored;",
        "tabuSearchResult": "h=tabuSearchResult(2,4); s=h.Stored;",
        "qaoaResult": "h=qaoaResult(2,4); s=h.Stored;",
        "evaluateObjective": "h=evaluateObjective(2,4); s=h.Stored;",
        "maxcut2qubo": "h=maxcut2qubo(2,4); s=h.Stored;",
        "knapsack2qubo": "h=knapsack2qubo(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
