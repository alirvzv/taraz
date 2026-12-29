# گام ۸۹۵ — هستهٔ AUTOSAR Blockset (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای تازه به ترتیب سنجیده شدند و پنج نامزد
صادقانه رد شدند: Simulink Test شش نام سادهٔ مستند
بررسی‌شده دارد (loadSystem و simulate و
createTemporaryFolder و createSimulationInput و disp
و getSummary) که دو نام حاضر و تنها چهار نام غایب
است و بقیهٔ API آن sltest.* نقطه‌دار است، پس شمار
غایبش چهار و زیر آستانهٔ شانزده است؛ Simulink Check
یک نام سادهٔ مستند بررسی‌شده دارد (modeladvisor) که
غایب است و بقیهٔ API آن Advisor.* و ModelAdvisor.*
نقطه‌دار است، پس شمار غایبش یک است؛ GPU Coder هشت
نام سادهٔ مستند دارد (half و selectdata و stencilfun
و analyzeNetworkForCodegen و cnncodegen و codegen و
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
createComponentAsModel نمایش سیمولینکی مؤلفهٔ
نرم‌افزاری اتمی AUTOSAR از ARXML می‌سازد؛
createCompositionAsModel نمایش سیمولینکی ترکیب
نرم‌افزاری AUTOSAR از ARXML می‌سازد؛ getComponentNames
نام مؤلفه‌های نرم‌افزاری AUTOSAR را از فایل‌های ARXML
می‌گیرد؛ importFromARXML ترکیب‌ها و مؤلفه‌ها را از
فایل‌های ARXML به مدل معماری AUTOSAR وارد می‌کند؛
updateAUTOSARProperties مدل را با تعریف‌های ARXML از
بسته‌های عنصر AUTOSAR به‌روز می‌کند؛ updateModel مدل
یا معماری AUTOSAR را با تغییرهای ARXML به‌روز
می‌کند؛ autosar_ui_launch جعبه‌دیالوگ فرهنگ AUTOSAR
را باز می‌کند؛ و autosar_ui_close آن را می‌بندد.
موتور واقعی نیست: هیچ فایل ARXML خوانده نمی‌شود،
هیچ مدل سیمولینکی ساخته یا به‌روز نمی‌شود، هیچ
دیالوگی باز نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی
با glob خودکار ext_*.py در mr.py است؛ mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: فهرست توابع AUTOSAR Blockset
در
https://au.mathworks.com/help/autosar/referencelist.html
و ساخت مؤلفهٔ AUTOSAR در
https://www.mathworks.com/help/releases/R2022b/autosar/autosar-component-creation.html?s_tid=CRUX_lftnav
و توابع مدل‌سازی معماری نرم‌افزار در
https://au.mathworks.com/help/autosar/referencelist.html?type=function&s_tid=CRUX_topnav&category=software-architecture-modeling
و اسکریپت‌های تست Simulink Test در
https://www.mathworks.com/help/releases/R2022a/sltest/automation.html?s_tid=CRUX_lftnav
و بررسی انطباق مدل Simulink Check در
https://www.mathworks.com/help/releases/R2023a/slcheck/check-model-compliance.html?s_tid=CRUX_topnav
و فهرست توابع GPU Coder در
https://WWW.mathworks.com/help/gpucoder/referencelist.html?type=function
و تولید کد HDL فیلتر در
https://www.mathworks.com/help/releases/R2021b/dsp/hdl-code-generation.html?s_tid=CRUX_lftnav
و افزونهٔ Vehicle Dynamics Blockset در
https://www.mathworks.com/add-ons/VE/

فازینگ سه‌بذری (بذرهای ۸۹۵ و ۱۸۹۵ و ۲۸۹۵) در برابر
مرجع مستقل در تست اجرا شد: در هر کیس جفت‌بُعد تازه و
بُعد دوم تصادفی ساخته شد و هر هشت نام با کد نوع و
بُعدها و TotalParams و چک‌سام و شمارهای رجیستری سنجیده
شد؛ مرجع فرم بستهٔ مستقل پایتون خالص است. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد. تست نگهبان ۱۳ تست دارد:
۵ سبز و ۸ expectedFailure برای D1 تا D8.

## نام‌های افزوده (۸)

createComponentAsModel، createCompositionAsModel،
getComponentNames، importFromARXML،
updateAUTOSARProperties، updateModel،
autosar_ui_launch، autosar_ui_close.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۳۱): updateArchitecturalData و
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
setPlatform و setXmlOptions.
از پیش حاضر (۱۷): find و add و addSignal و
getDataStore و getFunction و getInport و getOutport و
getSignal و getState و connect و layout و open و
close و export و save و get و set.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

createComponentAsModels و createCompositionAsModels و
getComponentName و importFromARXMLs و
CreateComponentAsModel و CreateCompositionAsModel و
GetComponentNames و ImportFromARXML و
UpdateAUTOSARProperties و UpdateModel و
Autosar_ui_launch و Autosar_ui_close؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مدل سیمولینکی
  مستند از ARXML برنمی‌گردد و Launched صفر است.
- D2: createComponentAsModel فقط در رجیستری می‌نشیند
  و نمایش سیمولینکی مؤلفه ساخته نمی‌شود؛ Launched
  صفر است.
- D3: createCompositionAsModel فقط در رجیستری
  می‌نشیند و نمایش سیمولینکی ترکیب ساخته نمی‌شود؛
  Launched صفر است.
- D4: getComponentNames و importFromARXML فقط در
  رجیستری می‌نشینند و فایل ARXML خوانده نمی‌شود؛
  Connected صفر است.
- D5: updateAUTOSARProperties و updateModel فقط در
  رجیستری می‌نشینند و مدلی به‌روز نمی‌شود؛ Connected
  صفر است.
- D6: autosar_ui_launch و autosar_ui_close فقط در
  رجیستری می‌نشینند و دیالوگ فرهنگ AUTOSAR باز یا
  بسته نمی‌شود؛ Connected صفر است.
- D7: توابع مستند فایل ARXML و نام مدل می‌گیرند، نه
  دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): سی‌ویک نام مستند
  updateArchitecturalData و getDataDefaults و
  getDataTransfer و getFunctionCaller و
  mapFunctionCaller و overflowed و
  addPackageableElement و getClassName و
  getClassNamespace و getInternalDataPackaging و
  getParameter و mapDataStore و mapDataTransfer و
  mapFunction و mapInport و mapOutport و mapParameter
  و setInternalDataPackaging و addBSWService و
  addComponent و addComposition و addPort و
  createModel و getXmlOptions و validate و destroy و
  exportDictionary و linkDictionary و linkToModel و
  setPlatform و setXmlOptions ساخته نشدند و هیچ ARXML
  یا مدلی شبیه‌سازی نمی‌شود؛ Launched صفر است و
  صادقانه غایب‌اند.
