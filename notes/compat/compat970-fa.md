# گام ۹۷۰ — سازگاری OpenCV Interface (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz967-fa.md در
ext_compat970.py نیمه‌بسته شدند. پنج نام مستند غایب
ماندهٔ گام ۹۶۷ همه گرفته شد
(ocvKeyPointsToStruct و ocvMxArrayToCvRect و
ocvCvRectToMxArray و ocvCvBox2DToMxArray و
ocvMxArrayFromPoints2f) و برای رسیدن به هشت نام
تازه، سه نام مستند دیگر همان خانواده از صفحه‌های
رسمی MathWorks «Use Prebuilt MATLAB Interface to
OpenCV» و «Install and Use Computer Vision Toolbox
Interface for OpenCV in MATLAB» افزوده شد
(clibArray و underlyingValue و mexOpenCV؛ غیبت هر
هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۷۰۷۶ راستی‌آزمایی شد و جمع با لاین‌های موازی در
حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است و جمع پس از
ساخت ۷۰۸۴ شد و یک نام مستند دیگر همان خانواده —
visionSupportPackages — و هفت مدخل قالبی
_{DataType} صادقانه غایب ماندند و ساخته نشدند) و ۸
override (هر ۸ نام گام ۹۶۷)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz967، mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد. منبع رسمی نام‌ها و
قراردادها (خوانده‌شده در این گام): فهرست نام‌های
مانده از notes/fuzz/fuzz967-fa.md و صفحهٔ رسمی
MathWorks «Use Prebuilt MATLAB Interface to OpenCV»
که createMat و createUMat و clibArray و getBasePtr و
getImage و keyPointsToStruct و rectToBbox و
underlyingValue را مستند می‌کند در
https://au.mathworks.com/help/vision/ug/clib-interface-for-opencv.html
و صفحهٔ رسمی «Install and Use Computer Vision
Toolbox Interface for OpenCV in MATLAB» که
mexOpenCV و visionSupportPackages را مستند می‌کند در
https://www.mathworks.com/help/vision/ug/install-and-use-computer-vision-toolbox-opencv-interface.html
قراردادها: createMat شیء رابط متلب برای کلاس Mat در
OpenCV می‌سازد؛ createUMat همان را برای کلاس UMat
می‌سازد؛ getBasePtr شیء رابط متلب برای کلاس پایهٔ
OpenCV می‌سازد؛ getImage تصویرهای ذخیره‌شده در شیء
رابط متلب کلاس OpenCV را می‌خواند؛ keyPointsToStruct
شیء KeyPoints در OpenCV را به ساختار متلب تبدیل
می‌کند؛ rectToBbox از خروجی‌های شیء رابط متلب کلاس
Rect در OpenCV جعبه‌های مرزی حساب می‌کند؛
ocvCheckFeaturePointsStruct وارسی می‌کند که ساختار
متلب نمایندهٔ نقاط ویژگی است؛ ocvStructToKeyPoints
ساختار نقاط ویژگی متلب را به بردار KeyPoint در
OpenCV تبدیل می‌کند؛ ocvKeyPointsToStruct
KeyPointهای OpenCV را به ساختار متلب تبدیل می‌کند؛
ocvMxArrayToCvRect mxArray را به Rect در OpenCV
تبدیل می‌کند؛ ocvCvRectToMxArray Rect در OpenCV را
به mxArray تبدیل می‌کند؛ ocvCvBox2DToMxArray Box2D
در OpenCV را به mxArray تبدیل می‌کند؛
ocvMxArrayFromPoints2f از نقاط دوبعدی شناور mxArray
می‌سازد؛ clibArray شیئی نمایندهٔ آرایه‌های بومی
OpenCV یا انواع std::vector برمی‌گرداند؛
underlyingValue مقادیر عددی زیرین اشیای شمارشی
OpenCV را برمی‌گرداند؛ mexOpenCV از کد C++ مربوط به
OpenCV فایل MEX می‌سازد.
سبد فازینگ گام ۹۶۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۶۷ ماند. هیچ
کتابخانهٔ OpenCV فراخوانده نشد، هیچ شیء Mat یا UMat
یا کلاس پایه ساخته نشد، هیچ تصویری خوانده نشد، هیچ
تبدیلی انجام نشد، هیچ ساختار نقاط ویژگی وارسی نشد و
هیچ فایل MEXای ساخته نشد و هیچ موفقیتی جعل نشد:
Launched و Connected و HasOpenCVAccess همیشه
صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و
TotalNumModels جمع NumModels اصلی و آن شمار) و
نام‌های تازه واقعاً روی ورودی حساب می‌شوند (شمارهای
طول نام هدف و رکورد از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۶۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء رابط Mat مستند و Connected صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: createUMat میدان HasCreatedUMatObject
صفرِ صادقانه و شمار واقعیِ ورودی NumUMatObjectSets و
نشاندن سازگاری را دارد؛ هیچ شیء رابط UMat ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: getBasePtr میدان
HasCreatedBasePtrObject صفرِ صادقانه و شمار واقعیِ
ورودی NumBasePtrSets و نشاندن سازگاری را دارد؛ هیچ
شیء رابط کلاس پایه‌ای ساخته نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D4 نیمه‌بسته: getImage میدان HasReadOpenCVImage
صفرِ صادقانه و شمار واقعیِ ورودی NumImageReadSets و
نشاندن سازگاری را دارد؛ هیچ تصویری از شیء رابط
OpenCV خوانده نمی‌شود و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: keyPointsToStruct میدان
HasConvertedKeyPointsToStruct صفرِ صادقانه و شمار
واقعیِ ورودی NumKeyPointsToStructSets و نشاندن
سازگاری را دارد؛ هیچ KeyPoints به ساختار تبدیل
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: rectToBbox میدان HasComputedRectBbox
صفرِ صادقانه و شمار واقعیِ ورودی NumRectBboxSets و
نشاندن سازگاری را دارد؛ هیچ جعبهٔ مرزی از Rect حساب
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: ocvCheckFeaturePointsStruct میدان
HasCheckedFeaturePointsStruct صفرِ صادقانه و شمار
واقعیِ ورودی NumFeaturePointsCheckSets و نشاندن
سازگاری را دارد؛ هیچ ساختار نقاط ویژگی وارسی نمی‌شود
و آرگومان‌های مستند شیء و ساختار گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: ocvStructToKeyPoints میدان
HasConvertedStructToKeyPoints صفرِ صادقانه و شمار
واقعیِ ورودی NumStructToKeyPointsSets و نشاندن
سازگاری را دارد و هشت نام مستند تازهٔ خانواده ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ یک نام مستند دیگر
و هفت مدخل قالبی صادقانه غایب ماندند و هیچ کتابخانهٔ
OpenCV واقعی در کار نیست و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ هیچ تبدیلی انجام، هیچ شیئی
ساخته و هیچ فایل MEXای ساخته نمی‌شود)، تفسیر Dim1 در
هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasOpenCVAccess
و HasCreatedMatObject و NumMatObjectSets و
HasCreatedUMatObject و NumUMatObjectSets و
HasCreatedBasePtrObject و NumBasePtrSets و
HasReadOpenCVImage و NumImageReadSets و
HasConvertedKeyPointsToStruct و
NumKeyPointsToStructSets و HasComputedRectBbox و
NumRectBboxSets و HasCheckedFeaturePointsStruct و
NumFeaturePointsCheckSets و
HasConvertedStructToKeyPoints و
NumStructToKeyPointsSets و TargetNameLength و
NumOcvKeyPointsToStructSets و
HasConvertedOcvKeyPointsToStruct و
OcvKeyPointsToStructSetsSet و NumMxArrayToCvRectSets
و HasConvertedMxArrayToCvRect و
MxArrayToCvRectSetsSet و NumCvRectToMxArraySets و
HasConvertedCvRectToMxArray و CvRectToMxArraySetsSet
و NumCvBox2DToMxArraySets و
HasConvertedCvBox2DToMxArray و
CvBox2DToMxArraySetsSet و NumMxArrayFromPoints2fSets
و HasCreatedMxArrayFromPoints2f و
MxArrayFromPoints2fSetsSet و NumClibArraySets و
HasCreatedClibArray و ClibArraySetsSet و
NumUnderlyingValueSets و HasReturnedUnderlyingValue و
UnderlyingValueSetsSet و NumMexOpenCVSets و
HasBuiltMexOpenCVFile و MexOpenCVSetsSet و TotalParams
نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

برای گام ۹۶۷ نگهبان test_fuzz967 در tests/fuzz/
نیست (فقط اسکریپت سبد fuzz967_opencv_interface.py
هست) و هیچ پینی برداشته نشد، چون هیچ‌یک موفقیت
غیرمنتظره نداد و صفرهای صادقانهٔ گام ۹۶۷ دست‌نخورده
ماندند. فازینگ خود گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر،
ناهمخوانی ۰، سه بذر ۹۷۰ و ۱۹۷۰ و ۲۹۷۰، در برابر
مرجع تحلیلی مستقل سبد گام ۹۶۷ و متن‌های واقعی نوع و
شیوه و موتور و شمارهای رجیستری سازگاری و حساب واقعی
نام‌های تازه و چک‌سام و صفرهای Launched و Connected؛
بازاجرای سبد ۹۶۷: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی
۰.
نگهبان test_compat970: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، ساخت شیء UMat، ساخت شیء کلاس
پایه، خواندن تصویر، تبدیل KeyPoints به ساختار،
محاسبهٔ جعبهٔ مرزی Rect، وارسی ساختار نقاط ویژگی،
مانده و مرز موتور).
