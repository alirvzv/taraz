# گام ۹۶۷ — هستهٔ Computer Vision Toolbox Interface for OpenCV in MATLAB (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای تازهٔ این گام صادقانه سنجیده و رد شدند:
Text Analytics Toolbox در گام ۴۵۸ هسته شده بود (از
نام‌های تازه‌ترِ بررسی‌شده ده نام غایب بود، اما
خانواده پوشش یافته است)، MATLAB Support Package for
Apple iOS Sensors با دوازده نام سادهٔ مستند
(mobiledev و mobiledevlist و accellog و angvellog و
magfieldlog و orientlog و poslog و discardlogs و
readMobileSensorData و readAudio و camera و snapshot)
صفر نام غایب داشت، همان نام‌هایی که هستهٔ Android
Sensors گام ۸۶۷ ساخته بود، Communications Toolbox
Support Package for RTL-SDR Radio با دو نام سادهٔ
مستند (info و capture) صفر نام غایب داشت و بقیه
نقطه‌ای‌اند (comm.SDRRTLReceiver)، Aerospace
Blockset نام‌های سادهٔ یافت‌شده‌اش (ASim3dActor و
copyExampleSim3dProject و open) همگی حاضر بودند و
توابع مسیرش نقطه‌ای‌اند (Aero.trajectory.*)، Data
Acquisition Toolbox Support Package for Digilent
Analog Discovery نام سادهٔ خاص خودش ندارد و بر
نام‌های Data Acquisition سوار است (daqlist و daq و
addinput و addoutput)، Deep Learning Toolbox
Converter for TensorFlow Models با سه نام ساده
(importNetworkFromTensorFlow و
importNetworkFromKeras و exportNetworkToTensorFlow)
زیر آستانه بود و Communications Toolbox Support
Package for Xilinx Zynq-Based Radio تنها اشیای
نقطه‌ای comm.SDR* دارد. خانواده‌های هسته‌شده در
notes/fuzz/ و notes/compat/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Computer Vision Toolbox
Interface for OpenCV in MATLAB که هرگز به‌عنوان
هسته ساخته نشده بود؛ بازشماری صفحهٔ رسمی دستهٔ
OpenCV Support آن بیست مدخل تابع داد: OpenCV
Interface C++ API چهارده مدخل (هفت نام ساده و هفت
مدخل قالبی _{DataType} که از شمار ساده بیرون‌اند)
و Prebuilt MATLAB Interface to OpenCV شش نام ساده؛
در مجموع سیزده نام سادهٔ مستند یکتا، و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۷۰۶۰ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هر سیزده نام غایب
و صفر نام از پیش حاضر بود، پس از آستانهٔ هشت
گذشت. این گام هشت نام غایب را می‌سازد و پنج نام
سادهٔ مستند غایب دیگر صادقانه مانده و ساخته‌نشده
می‌مانند؛ نام حاضری نبود تا ساخته نشود. قرارداد
هر نام از مستندات رسمی MathWorks خوانده شد:
createMat شیء رابط متلب برای کلاس Mat در OpenCV
می‌سازد؛ createUMat همان را برای کلاس UMat می‌سازد؛
getBasePtr شیء رابط متلب برای کلاس پایهٔ OpenCV
می‌سازد؛ getImage تصویرهای ذخیره‌شده در شیء رابط
متلب کلاس OpenCV را می‌خواند؛ keyPointsToStruct
شیء KeyPoints در OpenCV را به ساختار متلب تبدیل
می‌کند؛ rectToBbox از خروجی‌های شیء رابط متلب کلاس
Rect در OpenCV جعبه‌های مرزی حساب می‌کند؛
ocvCheckFeaturePointsStruct وارسی می‌کند که ساختار
متلب نمایندهٔ نقاط ویژگی است؛ ocvStructToKeyPoints
ساختار نقاط ویژگی متلب را به بردار KeyPoint در
OpenCV تبدیل می‌کند.
موتور واقعی نیست: هیچ کتابخانهٔ OpenCV فراخوانده
نمی‌شود، هیچ شیء Mat یا UMat ساخته نمی‌شود، هیچ
تصویری خوانده نمی‌شود و هیچ تبدیلی انجام نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها
با فرم بسته بازمحاسبه می‌شوند، با Simulated یک.
این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده پنج
نام سادهٔ مستند غایب مانده است (فهرست زیر) و هفت
مدخل قالبی _{DataType} دستهٔ C++ API بیرون از شمار
ساده‌اند و نامزدهای ردشدهٔ این گام با شمارشان
ثبت‌اند تا بازشماری روش‌ها در آینده اصلاحشان کند:
Apple iOS Sensors با صفر نام غایب، RTL-SDR Radio با
صفر نام غایب، Aerospace Blockset با نام‌های سادهٔ
حاضر و مسیرهای نقطه‌ای، Digilent Analog Discovery
بی‌نام سادهٔ خاص، TensorFlow Converter با سه نام
ساده و Xilinx Zynq-Based Radio با اشیای نقطه‌ای.

فازینگ سه‌بذری (بذرهای ۹۶۷ و ۱۹۶۷ و ۲۹۶۷) در
اسکریپت fuzz/fuzz967_opencv_interface.py در برابر
مرجع مستقل اجرا شد: در هر کیس جفت‌بُعد تازه و بُعد
دوم تصادفی ساخته شد و هر هشت نام با کد نوع و
بُعدها و TotalParams و چک‌سام و شمارهای رجیستری
سنجیده شد؛ مرجع فرم بستهٔ مستقل پایتون خالص است و
ماژول ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد.

## نام‌های افزوده (۸)

createMat، createUMat، getBasePtr، getImage، keyPointsToStruct، rectToBbox، ocvCheckFeaturePointsStruct، ocvStructToKeyPoints.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۵): ocvKeyPointsToStruct و ocvMxArrayToCvRect و ocvCvRectToMxArray و ocvCvBox2DToMxArray و ocvMxArrayFromPoints2f.
از پیش حاضر (۰): هیچ‌کدام؛ هر سیزده نام سادهٔ مستند غایب بود.
بیرون از شمار ساده: هفت مدخل قالبی _{DataType} دستهٔ OpenCV Interface C++ API.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در بررسی)

createMats و createUMats و getBasePtrs و getImages و keyPointsToStructs و rectToBboxs و ocvCheckFeaturePointsStructs و ocvStructToKeyPointss و createMatx و createUMatx و getBasePtrx و getImagex؛ غیبتشان در بررسی این گام پین شد.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء رابط Mat مستند ساخته نمی‌شود و Connected صفر است.
- D2: createUMat فقط در رجیستری می‌نشیند و هیچ شیء رابط UMat ساخته نمی‌شود؛ Connected صفر است.
- D3: getBasePtr فقط در رجیستری می‌نشیند و هیچ شیء رابط کلاس پایه‌ای ساخته نمی‌شود؛ Connected صفر است.
- D4: getImage فقط در رجیستری می‌نشیند و هیچ تصویری از شیء رابط OpenCV خوانده نمی‌شود؛ Connected صفر است.
- D5: keyPointsToStruct فقط در رجیستری می‌نشیند و هیچ KeyPoints به ساختار تبدیل نمی‌شود؛ Launched صفر است.
- D6: rectToBbox فقط در رجیستری می‌نشیند و هیچ جعبهٔ مرزی از Rect حساب نمی‌شود؛ Launched صفر است.
- D7: ocvCheckFeaturePointsStruct فقط در رجیستری می‌نشیند و هیچ ساختار نقاط ویژگی وارسی نمی‌شود؛ توابع مستند شیء و ساختار می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8: (مرز واقعی موتور): ocvStructToKeyPoints فقط در رجیستری می‌نشیند و هیچ ساختاری به بردار KeyPoint تبدیل نمی‌شود، پنج نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و هیچ کتابخانهٔ OpenCV واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
