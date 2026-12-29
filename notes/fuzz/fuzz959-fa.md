# گام ۹۵۹ — هستهٔ Visual Inspection Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷).
نامزدهای تازهٔ این گام نیز صادقانه سنجیده و رد شدند:
Communications Toolbox Support Package for USRP
Radio با چهارده نام سادهٔ مستند یکتا تنها شش نام
غایب داشت، Simulink Coder Support Package for BBC
micro:bit با نوزده نام تنها دو نام غایب (microbit و
clearLED)، Instrument Control Toolbox Support
Package for IVI and VXIplug&play Drivers با هشت نام
چهار نام غایب و Image Acquisition Toolbox Support
Package for Kinect for Windows Sensor با پنج نام
صفر نام غایب داشت. خانواده‌های هسته‌شده در
notes/fuzz/ نیز بررسی شدند تا تکرار نشود. پس
خانوادهٔ تازه‌ای از مستندات رسمی MathWorks برگزیده
شد: Visual Inspection Toolbox که هرگز به‌عنوان هسته
ساخته نشده بود؛ بازشماری صفحات رسمی دسته‌های آن
(Anomaly and Defect Detection چهارده نام،
Measurement هشت نام و Shape Matching چهار نام؛
دسته‌های Object Detection and Counting و
Deployment فهرست تابع ندارند) بیست‌وشش نام سادهٔ
مستند یکتا داد، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۷۰۳۶ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): بیست‌ودو نام غایب و چهار نام از پیش حاضر
(predict و classify و normalize و show) بود، پس از
آستانهٔ هشت گذشت. این گام هشت نام غایب را می‌سازد و
چهارده نام مستند غایب دیگر صادقانه مانده و
ساخته‌نشده می‌مانند؛ چهار نام حاضر ساخته نشدند.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
studentTeacherAnomalyDetector با شبکهٔ
Student-Teacher ناهنجاری را آشکار می‌کند؛
fastFlowAnomalyDetector با شبکهٔ FastFlow ناهنجاری
را آشکار می‌کند؛ patchCoreAnomalyDetector با شبکهٔ
PatchCore ناهنجاری را آشکار می‌کند؛
fcddAnomalyDetector با شبکهٔ FCDD ناهنجاری را آشکار
می‌کند؛ caliper فاصله را در دادهٔ تصویر با ابزار
کولیس می‌سنجد؛ fitcircle دایره را در تصویر با ابزار
دایره می‌سنجد؛ shapemodel مدل شکل‌مبنا برای
مکان‌یابی شیء و هم‌ترازی تصویر است؛ matchshape
نمونه‌های مدل شکل را در تصویر می‌یابد و مکان‌یابی
می‌کند.
موتور واقعی نیست: هیچ شبکهٔ یادگیری عمیقی ساخته یا
آموزش داده نمی‌شود، هیچ ناهنجاری‌ای آشکار نمی‌شود،
هیچ فاصله یا دایره‌ای در تصویری سنجیده نمی‌شود و
هیچ مدل شکلی ساخته و هیچ نمونه‌ای مکان‌یابی نمی‌شود
و Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای
است: هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1
تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده
چهارده نام مستند غایب مانده است (فهرست زیر) و
نامزدهای ردشدهٔ این گام با شمارشان ثبت‌اند تا
بازشماری روش‌ها در آینده اصلاحشان کند: USRP Radio
با شش نام غایب، IVI and VXIplug&play با چهار نام
غایب، BBC micro:bit با دو نام غایب و Kinect با صفر
نام غایب؛ و نامزدهای ردشدهٔ صف (Simulink Desktop
Real-Time و Vision HDL Toolbox با شش نام سادهٔ غایب
نزدیک‌ترین بی‌هسته‌ها و Motor Control Blockset با
صفر نام سادهٔ مستند) همچنان بی‌هسته‌اند.

فازینگ سه‌بذری (بذرهای ۹۵۹ و ۱۹۵۹ و ۲۹۵۹) در
اسکریپت fuzz/fuzz959_visual_inspection.py و در تست
نگهبان در برابر مرجع مستقل اجرا شد: در هر کیس
جفت‌بُعد تازه و بُعد دوم تصادفی ساخته شد و هر هشت
نام با کد نوع و بُعدها و TotalParams و چک‌سام و
شمارهای رجیستری سنجیده شد؛ مرجع فرم بستهٔ مستقل
پایتون خالص است و ماژول ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد. تست نگهبان ۱۳ تست دارد:
۵ سبز و ۸ expectedFailure برای D1 تا D8.

## نام‌های افزوده (۸)

studentTeacherAnomalyDetector، fastFlowAnomalyDetector، patchCoreAnomalyDetector، fcddAnomalyDetector، caliper، fitcircle، shapemodel، matchshape.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۴): anomalyMap و percentileNormalizer و anomalyMapOverlay و viewAnomalyDetectionResults و anomalyThreshold و evaluateAnomalyDetection و anomalyDetectionMetrics و uicaliper و fitangle و uitsquare و uifitangle و uifitcircle و snap و showmatches.
از پیش حاضر (۴): predict و classify و normalize و show.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

studentTeacherAnomalyDetectors و fastFlowAnomalyDetectors و patchCoreAnomalyDetectors و fcddAnomalyDetectors و calipers و fitcircles و shapemodels و matchshapes و caliperx و fitcirclex و shapemodelx و matchshapex؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ آشکارساز ناهنجاری Student-Teacher مستند ساخته نمی‌شود و Connected صفر است.
- D2: fastFlowAnomalyDetector فقط در رجیستری می‌نشیند و هیچ شبکهٔ FastFlow ساخته یا آموزش داده نمی‌شود؛ Connected صفر است.
- D3: patchCoreAnomalyDetector فقط در رجیستری می‌نشیند و هیچ شبکهٔ PatchCore ساخته یا آموزش داده نمی‌شود؛ Connected صفر است.
- D4: fcddAnomalyDetector فقط در رجیستری می‌نشیند و هیچ شبکهٔ FCDD ساخته یا آموزش داده نمی‌شود؛ Connected صفر است.
- D5: caliper فقط در رجیستری می‌نشیند و هیچ فاصله‌ای در دادهٔ تصویر سنجیده نمی‌شود؛ Launched صفر است.
- D6: fitcircle فقط در رجیستری می‌نشیند و هیچ دایره‌ای در تصویری سنجیده نمی‌شود؛ Launched صفر است.
- D7: shapemodel فقط در رجیستری می‌نشیند و هیچ مدل شکل‌مبنایی برای مکان‌یابی شیء ساخته نمی‌شود؛ توابع مستند تصویر و گزینه می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8: (مرز واقعی موتور): matchshape فقط در رجیستری می‌نشیند و هیچ نمونهٔ مدل شکلی در تصویری یافته و مکان‌یابی نمی‌شود، چهارده نام مستند غایب دیگر صادقانه مانده‌اند و هیچ موتور بازرسی بصری واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
