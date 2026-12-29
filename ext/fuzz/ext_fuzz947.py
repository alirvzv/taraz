"""نامزدهای نزدیک صف بازشماری شدند و هیچ‌یک از آستانهٔ
هشت نگذشت: Simulink Check یک، Wireless HDL Toolbox
دو، MATLAB Coder سه، Motor Control Blockset صفر و
Simulink Desktop Real-Time و Vision HDL Toolbox هر
یک شش نام سادهٔ مستند غایب (بازشماری گام ۹۴۳؛ نام‌های
دو تای آخر پیش از ساخت دوباره در برابر mr.BUILTINS
سنجیده شد: هر شش نام هر یک غایب و stop و wait حاضر).
نامزدهای تازهٔ پیشنهادی نیز پیش‌تر هسته شده بودند:
Simulink Coverage گام ۷۳۴، Simulink Report Generator
گام ۸۷۹، Stateflow گام ۶۶۶، Simulink Real-Time گام
۷۹۸، HDL Verifier گام ۸۲۶، Fixed-Point Designer
گام‌های ۴۹۴ و ۶۷۴، Simulink PLC Coder گام ۷۹۴ و
Simulink Code Inspector گام ۸۰۶. پس جعبه‌ابزار تازه‌ای
از مستندات رسمی متلب برگزیده شد: RoadRunner، ویرایشگر
صحنه‌های سه‌بعدی رانندگی خودکار که هرگز به‌عنوان هسته
ساخته نشده بود (در PHASES-fa.md و DOCS-fa.md نشانی از
آن نیست). صفحهٔ رسمی MathWorks «MATLAB Functions for
Scene and Scenario Management» بیست‌وشش مدخل دارد:
یک نام نقطه‌دار (roadrunner.connect) و بیست‌وچهار نام
سادهٔ مستند، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۸۰ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): بیست‌وسه نام غایب و یک نام از پیش حاضر (close)
بود، پس از آستانهٔ هشت گذشت. این گام هشت نام هسته را
می‌سازد و پانزده نام مستند دیگر غایب و در مانده است و
ساخته نشد: status و getAPIPort و getCoSimPort و
changeWorldSettings و openScenario و saveScenario و
exportCustomFormat و importScenario و exportScenario
و exportActorTrajectoryToCSV و setCameraMode و
prepareSimulation و createSimulation و
simulateScenario و exportVideo. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: roadrunner برنامهٔ
RoadRunner را آغاز می‌کند؛ roadrunnerSetup آن را به
صورت تعاملی با متلب آغاز می‌کند؛ newScene صحنهٔ تازهٔ
RoadRunner می‌سازد؛ openScene صحنه را می‌گشاید؛
saveScene صحنه را ذخیره می‌کند؛ importScene صحنه را
به RoadRunner وارد می‌کند؛ exportScene صحنه را از
RoadRunner صادر می‌کند؛ و newScenario سناریوی تازه در
RoadRunner Scenario می‌سازد. موتور واقعی نیست: هیچ
برنامه‌ای آغاز نمی‌شود، هیچ صحنه‌ای ساخته یا گشوده یا
ذخیره یا وارد یا صادر نمی‌شود، هیچ سناریویی ساخته
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا D8
ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "RoadRunner"
    REGISTRY = {}
    SPECS = {
        "roadrunner": 1,
        "roadrunnerSetup": 2,
        "newScene": 3,
        "openScene": 4,
        "saveScene": 5,
        "importScene": 6,
        "exportScene": 7,
        "newScenario": 8,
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
        "roadrunner":
            "نشاندن تحلیلی آغاز برنامهٔ RoadRunner در رجیستری؛ برنامه‌ای آغاز نمی‌شود.",
        "roadrunnerSetup":
            "نشاندن تحلیلی آغاز تعاملی RoadRunner با متلب در رجیستری؛ برنامه‌ای آغاز نمی‌شود.",
        "newScene":
            "نشاندن تحلیلی ساخت صحنهٔ تازهٔ RoadRunner در رجیستری؛ صحنه‌ای ساخته نمی‌شود.",
        "openScene":
            "نشاندن تحلیلی گشودن صحنهٔ RoadRunner در رجیستری؛ صحنه‌ای گشوده نمی‌شود.",
        "saveScene":
            "نشاندن تحلیلی ذخیرهٔ صحنهٔ RoadRunner در رجیستری؛ صحنه‌ای ذخیره نمی‌شود.",
        "importScene":
            "نشاندن تحلیلی وارد کردن صحنه به RoadRunner در رجیستری؛ صحنه‌ای وارد نمی‌شود.",
        "exportScene":
            "نشاندن تحلیلی صادر کردن صحنه از RoadRunner در رجیستری؛ صحنه‌ای صادر نمی‌شود.",
        "newScenario":
            "نشاندن تحلیلی ساخت سناریوی تازه در RoadRunner Scenario در رجیستری؛ سناریویی ساخته نمی‌شود.",
    }
    EX = {
        "roadrunner": "h=roadrunner(2,4); s=h.Stored;",
        "roadrunnerSetup": "h=roadrunnerSetup(2,4); s=h.Stored;",
        "newScene": "h=newScene(2,4); s=h.Stored;",
        "openScene": "h=openScene(2,4); s=h.Stored;",
        "saveScene": "h=saveScene(2,4); s=h.Stored;",
        "importScene": "h=importScene(2,4); s=h.Stored;",
        "exportScene": "h=exportScene(2,4); s=h.Stored;",
        "newScenario": "h=newScenario(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
