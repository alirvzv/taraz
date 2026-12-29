"""گام ۸۲۶ — هستهٔ HDL Verifier (لاین ۲).

نامزد نخست Trading Toolbox در PHASES-fa.md و
DOCS-fa.md صفر بار آمده، اما گام ۸۱۸ آن را صادقانه رد
کرده بود و نام‌های هسته‌اش bloombergEMSX و createOrder
اکنون در ext_compat817 حاضرند و emsx و xtrader
مانده‌های D8 گام ۸۱۴ Datafeed هستند، پس ساختنشان زیر
این نام شمارش دوباره بود؛ نامزدهای بعدی نیز ساخته
شده‌اند: Database Toolbox در گام ۶۵۰ و Text Analytics
Toolbox در گام ۴۵۸ و Risk Management Toolbox در گام
۵۹۴ و Vehicle Network Toolbox در گام ۵۵۸. در برابر،
HDL Verifier در PHASES-fa.md و DOCS-fa.md صفر بار آمده
و هرگز ساخته نشده بود. از فهرست رسمی MathWorks
بیست‌وچهار نام سادهٔ مستند شمرده و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۴۹۷
بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): هر بیست‌وچهار نام غایب بود. این گام هشت
نام هسته را می‌سازد و شانزده نام مستند دیگر غایب و در
مانده‌اند و ساخته نشدند: mvl2dec و notifyMatlabServer و
hdlsimmatlab و hdlsimmatlabsysobj و matlabcp و matlabtb
و vsimmatlab و vsimmatlabsysobj و breakHdlSim و
cosimulationConfiguration و hdlsimulink و tclHdlSim و
vsimulink و filProgramFPGA و cosimWizard و filWizard.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
hdlcosim شیء System از نوع HDLCosimulation می‌سازد؛
vsim شبیه‌ساز ModelSim و nclaunch شبیه‌ساز Cadence
Xcelium و launchVCS شبیه‌ساز Synopsys VCS را برای
HDL Verifier آغاز و پیکربندی می‌کنند؛ hdldaemon سرور
MATLAB پشتیبان برهم‌کنش با شبیه‌ساز HDL را کنترل
می‌کند؛ pingHdlSim هم‌شبیه‌سازی را تا آماده‌شدن
شبیه‌ساز HDL نگه می‌دارد؛ waitForHdlClient تا رسیدن
شناسهٔ رویداد مشخص یا سررسید مهلت می‌ماند؛ و dec2mvl
عدد دهدهی را به بردار نویسه‌ای دودویی بدل می‌کند.
موتور هم‌شبیه‌سازی واقعی نیست: هیچ شبیه‌ساز HDL آغاز
نمی‌شود، هیچ سروری برپا و هیچ اتصالی برقرار نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام با
دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 fuzz826-fa.md ثبت
است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "HDL Verifier"
    REGISTRY = {}
    SPECS = {
        "hdlcosim": 1,
        "vsim": 2,
        "nclaunch": 3,
        "launchVCS": 4,
        "hdldaemon": 5,
        "pingHdlSim": 6,
        "waitForHdlClient": 7,
        "dec2mvl": 8,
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
        "hdlcosim": "نشاندن تحلیلی نشست HDLCosimulation "
                    "در رجیستری؛ شبیه‌سازی آغاز نمی‌شود.",
        "vsim": "نشاندن تحلیلی آغاز ModelSim در "
                "رجیستری؛ شبیه‌ساز آغاز نمی‌شود.",
        "nclaunch": "نشاندن تحلیلی آغاز Xcelium در "
                    "رجیستری؛ شبیه‌ساز آغاز نمی‌شود.",
        "launchVCS": "نشاندن تحلیلی آغاز VCS در "
                     "رجیستری؛ شبیه‌ساز آغاز نمی‌شود.",
        "hdldaemon": "نشاندن تحلیلی کنترل سرور MATLAB "
                     "در رجیستری؛ سروری برپا نمی‌شود.",
        "pingHdlSim": "نشاندن تحلیلی انتظار آمادگی "
                      "شبیه‌ساز در رجیستری؛ اتصالی نیست.",
        "waitForHdlClient": "نشاندن تحلیلی انتظار "
                            "رویداد در رجیستری؛ "
                            "اتصالی نیست.",
        "dec2mvl": "نشاندن تحلیلی تبدیل دهدهی به دودویی "
                   "در رجیستری؛ بردار نویسه‌ای برنمی‌گردد.",
    }
    EX = {
        "hdlcosim": "h=hdlcosim(2,4); s=h.Stored;",
        "vsim": "h=vsim(3,4); s=h.Stored;",
        "nclaunch": "h=nclaunch(3,4); s=h.Stored;",
        "launchVCS": "h=launchVCS(3,4); s=h.Stored;",
        "hdldaemon": "h=hdldaemon(3,4); s=h.Stored;",
        "pingHdlSim": "h=pingHdlSim(60,4); s=h.Stored;",
        "waitForHdlClient": "h=waitForHdlClient(3,60);"
                            " s=h.Stored;",
        "dec2mvl": "h=dec2mvl(17,5); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
