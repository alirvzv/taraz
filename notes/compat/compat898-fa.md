# گام ۸۹۸ — سازگاری AUTOSAR Blockset (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz895-fa.md در
ext_compat898.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ سی‌ویک‌نامی گام ۸۹۵
(updateArchitecturalData و getDataDefaults و
getDataTransfer و getFunctionCaller و mapFunctionCaller
و overflowed و addPackageableElement و getClassName؛
غیبت هر سی‌ویک نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۷۸۸ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و جمع پس از آن ۶۷۹۶ شد و بیست‌وسه نام
getClassNamespace و getInternalDataPackaging و
getParameter و mapDataStore و mapDataTransfer و
mapFunction و mapInport و mapOutport و mapParameter و
setInternalDataPackaging و addBSWService و addComponent
و addComposition و addPort و createModel و
getXmlOptions و validate و destroy و exportDictionary و
linkDictionary و linkToModel و setPlatform و
setXmlOptions از ماندهٔ گام ۸۹۵ صادقانه غایب ماندند و
ساخته نشدند) و ۸ override (هر ۸ نام گام ۸۹۵)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz895، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منبع رسمی نام‌ها
(خوانده‌شده در گام ۸۹۵): فهرست توابع AUTOSAR Blockset
در
https://au.mathworks.com/help/autosar/referencelist.html
سبد فازینگ گام ۸۹۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۹۵ ماند. هیچ فایل
ARXML خوانده نشد، هیچ مدل سیمولینکی مؤلفه یا ترکیب
ساخته یا به‌روز نشد، هیچ دیالوگ فرهنگ AUTOSAR باز یا
بسته نشد و هیچ موفقیتی جعل نشد: Launched و Connected
و HasArxmlAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۹۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل سیمولینکی مستند از ARXML و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: createComponentAsModel میدان
HasComponentModel صفرِ صادقانه و شمار واقعیِ ورودی
NumComponentModels و نشاندن سازگاری را دارد؛ نمایش
سیمولینکی مؤلفه ساخته نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: createCompositionAsModel
میدان HasCompositionModel صفرِ صادقانه و شمار واقعیِ
ورودی NumCompositionModels و نشاندن سازگاری را دارد؛
نمایش سیمولینکی ترکیب ساخته نمی‌شود و Launched صفر
ماند و سنجاق ماند. D4 نیمه‌بسته: getComponentNames و
importFromARXML میدان HasComponentNames و
HasArxmlImport صفرِ صادقانه و شمار واقعیِ ورودی
NumComponentNames و NumArxmlImports و نشاندن سازگاری
را دارند؛ فایل ARXML خوانده نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D5 نیمه‌بسته: updateAUTOSARProperties و updateModel
میدان HasUpdatedProperties و HasUpdatedModel صفرِ
صادقانه و شمار واقعیِ ورودی NumPropertyUpdates و
NumModelUpdates و نشاندن سازگاری را دارند؛ مدلی
به‌روز نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: autosar_ui_launch و autosar_ui_close
میدان HasDictionaryDialog و HasDictionaryDialogClose
صفرِ صادقانه و شمار واقعیِ ورودی NumDialogLaunches و
NumDialogCloses و نشاندن سازگاری را دارند؛ دیالوگ
فرهنگ AUTOSAR باز یا بسته نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ فایل ARXML و
نام مدل مستند را نمی‌گیرند و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ بیست‌وسه نام
getClassNamespace و getInternalDataPackaging و
getParameter و mapDataStore و mapDataTransfer و
mapFunction و mapInport و mapOutport و mapParameter و
setInternalDataPackaging و addBSWService و addComponent
و addComposition و addPort و createModel و
getXmlOptions و validate و destroy و exportDictionary و
linkDictionary و linkToModel و setPlatform و
setXmlOptions صادقانه غایب ماندند و هیچ ARXML یا مدلی
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ دادهٔ معماری به‌روز
نمی‌شود و پیش‌فرض یا انتقال داده یا فراخوان تابع یا
نام کلاسی خوانده نمی‌شود و نگاشتی انجام نمی‌شود و
سرریزی بررسی نمی‌شود و عنصر بسته‌بندی‌پذیری افزوده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind و
Mode و Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasArxmlAccess و
HasComponentModel و NumComponentModels و
HasCompositionModel و NumCompositionModels و
HasComponentNames و NumComponentNames و
HasArxmlImport و NumArxmlImports و
HasUpdatedProperties و NumPropertyUpdates و
HasUpdatedModel و NumModelUpdates و HasDictionaryDialog
و NumDialogLaunches و HasDictionaryDialogClose و
NumDialogCloses و TargetNameLength و
NumArchitecturalDataUpdates و
HasArchitecturalDataUpdate و
ArchitecturalDataUpdatesPerformed و NumDataDefaults و
HasDataDefaults و DataDefaultsRead و NumDataTransfers و
HasDataTransfer و DataTransfersRead و
NumFunctionCallers و HasFunctionCaller و
FunctionCallersRead و NumFunctionCallerMappings و
HasFunctionCallerMapping و
FunctionCallerMappingsPerformed و NumOverflowChecks و
HasOverflowCheck و OverflowChecksPerformed و
NumPackageableElements و HasPackageableElement و
PackageableElementsAdded و NumClassNames و HasClassName
و ClassNamesRead و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر
هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz895 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۹۵ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۹۸ و ۱۸۹۸ و
۲۸۹۸، در برابر مرجع تحلیلی مستقل سبد گام ۸۹۵ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۸۹۵: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat898: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، ساخت مؤلفه، ساخت ترکیب، خواندن
ARXML، به‌روزرسانی، دیالوگ فرهنگ، نحو مستند، مانده و
مرز موتور) و test_fuzz895: ۱۳ تست (۵ سبز و ۸ سنجاق)؛
مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
