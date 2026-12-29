"""نامزدهای تازه به ترتیب سنجیده شدند و پنج نامزد
صادقانه رد شدند: Simulink Test شش نام سادهٔ مستند
بررسی‌شده دارد (loadSystem و simulate و
createTemporaryFolder و createSimulationInput و disp
و getSummary) که دو نام حاضر و تنها چهار نام غایب
است و بقیهٔ API آن sltest.* نقطه‌دار است، پس شمار
غایبش چهار است؛ Simulink Check یک نام سادهٔ مستند
بررسی‌شده دارد (modeladvisor) که غایب است و بقیهٔ
API آن Advisor.* و ModelAdvisor.* نقطه‌دار است، پس
شمار غایبش یک است؛ GPU Coder هشت نام سادهٔ مستند
دارد (half و selectdata و stencilfun و
analyzeNetworkForCodegen و cnncodegen و codegen و
gpucoder و cudaMemoryManager) که هر هشت غایب‌اند و
بقیهٔ API آن gpucoder.* و coder.* نقطه‌دار است، پس
شمار غایبش هشت است؛ Filter Design HDL Coder یک نام
سادهٔ مستند دارد (generatehdl) که غایب است، پس شمار
غایبش یک است؛ و Vehicle Dynamics Blockset نه نام
سادهٔ مستند بررسی‌شده دارد (kncSuspension و compute
و convert و coordinateTransform و crop و diff و
ASim3dActor و ReadSimulation3DMessage و
Sim3dRelease) که یک نام حاضر و هشت نام غایب است، پس
شمار غایبش هشت است. نامزد بعدی، AUTOSAR Blockset،
در PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید.
بازشماری نام‌های سادهٔ مستند رسمی MathWorks
پنجاه‌وشش نام داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۷۷۲ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ
این فایل دقیقاً ۸ است): سی‌ونه نام غایب بودند و
هفده نام از پیش حاضر بودند. این گام هشت نام هسته
را می‌سازد و سی‌ویک نام مستند دیگر غایب و در مانده
است و ساخته نشد: updateArchitecturalData و
getDataDefaults و getDataTransfer و getFunctionCaller
و mapFunctionCaller و overflowed و
addPackageableElement و getClassName و
getClassNamespace و getInternalDataPackaging و
getParameter و mapDataStore و mapDataTransfer و
mapFunction و mapInport و mapOutport و mapParameter
و setInternalDataPackaging و addBSWService و
addComponent و addComposition و addPort و createModel
و getXmlOptions و validate و destroy و
exportDictionary و linkDictionary و linkToModel و
setPlatform و setXmlOptions. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد:
createComponentAsModel نمایش سیمولینکی مؤلفهٔ نرم‌افزاری
اتمی AUTOSAR از ARXML می‌سازد؛ createCompositionAsModel
نمایش سیمولینکی ترکیب نرم‌افزاری AUTOSAR از ARXML
می‌سازد؛ getComponentNames نام مؤلفه‌های نرم‌افزاری
AUTOSAR را از فایل‌های ARXML می‌گیرد؛ importFromARXML
ترکیب‌ها و مؤلفه‌ها را از فایل‌های ARXML به مدل
معماری AUTOSAR وارد می‌کند؛ updateAUTOSARProperties
مدل را با تعریف‌های ARXML از بسته‌های عنصر AUTOSAR
به‌روز می‌کند؛ updateModel مدل یا معماری AUTOSAR را
با تغییرهای ARXML به‌روز می‌کند؛ autosar_ui_launch
جعبه‌دیالوگ فرهنگ AUTOSAR را باز می‌کند؛ و
autosar_ui_close آن را می‌بندد. موتور واقعی نیست:
هیچ فایل ARXML خوانده نمی‌شود، هیچ مدل سیمولینکی
ساخته یا به‌روز نمی‌شود، هیچ دیالوگی باز نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام
با دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد
و NumType شمار همان نوع برای آن جفت) و TotalParams
و Checksum از ورودی‌ها با فرم بسته بازمحاسبه
می‌شوند، با Simulated یک. این مرز در D1 تا D8
fuzz895-fa.md ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "AUTOSAR Blockset"
    REGISTRY = {}
    SPECS = {
        "createComponentAsModel": 1,
        "createCompositionAsModel": 2,
        "getComponentNames": 3,
        "importFromARXML": 4,
        "updateAUTOSARProperties": 5,
        "updateModel": 6,
        "autosar_ui_launch": 7,
        "autosar_ui_close": 8,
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
        "createComponentAsModel":
            "نشاندن تحلیلی ساخت مؤلفه از ARXML در رجیستری؛ مدلی ساخته نمی‌شود.",
        "createCompositionAsModel":
            "نشاندن تحلیلی ساخت ترکیب از ARXML در رجیستری؛ مدلی ساخته نمی‌شود.",
        "getComponentNames":
            "نشاندن تحلیلی نام مؤلفه‌ها در رجیستری؛ فایل ARXML خوانده نمی‌شود.",
        "importFromARXML":
            "نشاندن تحلیلی واردکردن از ARXML در رجیستری؛ چیزی وارد نمی‌شود.",
        "updateAUTOSARProperties":
            "نشاندن تحلیلی به‌روزرسانی ویژگی‌ها در رجیستری؛ مدلی به‌روز نمی‌شود.",
        "updateModel":
            "نشاندن تحلیلی به‌روزرسانی مدل در رجیستری؛ مدلی به‌روز نمی‌شود.",
        "autosar_ui_launch":
            "نشاندن تحلیلی گشودن فرهنگ AUTOSAR در رجیستری؛ دیالوگی باز نمی‌شود.",
        "autosar_ui_close":
            "نشاندن تحلیلی بستن فرهنگ AUTOSAR در رجیستری؛ دیالوگی بسته نمی‌شود.",
    }
    EX = {
        "createComponentAsModel": "h=createComponentAsModel(2,4); s=h.Stored;",
        "createCompositionAsModel": "h=createCompositionAsModel(2,4); s=h.Stored;",
        "getComponentNames": "h=getComponentNames(2,4); s=h.Stored;",
        "importFromARXML": "h=importFromARXML(2,4); s=h.Stored;",
        "updateAUTOSARProperties": "h=updateAUTOSARProperties(2,4); s=h.Stored;",
        "updateModel": "h=updateModel(2,4); s=h.Stored;",
        "autosar_ui_launch": "h=autosar_ui_launch(2,4); s=h.Stored;",
        "autosar_ui_close": "h=autosar_ui_close(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
