# گام ۸۶۷ — هستهٔ MATLAB Support Package for Android Sensors (لاین ۲، بازسازی)

## شاهد و گزینش جعبه‌ابزار

نسخهٔ پیشین این گام (Ryze Tello) به‌علت برخورد نام با
compat866 به‌تمامی جایگزین شد؛ هیچ نام ryze و moveback
و movedown و moveleft و moveright و moveup و snapshot
و closePreview و BatteryLevel در این گام ساخته
نمی‌شود. نامزدها صادقانه سنجیده شدند: نخستین نامزد،
MATLAB Support Package for Android Sensors، در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید، پس
نامزدهای بعدی لازم نشدند؛ از آن‌ها Database Toolbox و
Financial Toolbox و MATLAB Compiler و Embedded Coder و
HDL Coder و Fixed-Point Designer و Simulink Test و
Simulink Coverage و Requirements Toolbox و System
Composer و Simulink PLC Coder و MATLAB Report
Generator در PHASES-fa.md ذکر شده بودند و شرط صفرذکر
را نداشتند، و بقیهٔ نامزدهای صفرذکر (Apple iOS Sensors
و BeagleBone Black و LEGO MINDSTORMS NXT و Simulink
Support Package for Arduino Hardware و ARM Cortex-A و
Altera SoC و Xilinx Zynq و Simulink Coder و IEC
Certification Kit و DO Qualification Kit و Polyspace
Bug Finder و Simulink Report Generator) به پس از این
گام موکول شدند. بازشماری صفحهٔ رسمی MathWorks دوازده
نام سادهٔ مستند داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۶۶۹ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): ده نام غایب بودند و دو نام camera و snapshot از
پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و دو
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
readMobileSensorData و readAudio. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: mobiledev شیء دستگاه
همراه برای گرفتن دادهٔ حسگر می‌سازد؛ mobiledevlist
فهرست دستگاه‌های با دادهٔ حسگر دسترس‌پذیر است؛
accellog دادهٔ شتاب لاگ‌شده را برمی‌گرداند؛ angvellog
دادهٔ سرعت زاویه‌ای لاگ‌شده را برمی‌گرداند؛
magfieldlog دادهٔ میدان مغناطیسی لاگ‌شده را
برمی‌گرداند؛ orientlog دادهٔ جهت‌گیری لاگ‌شده را
برمی‌گرداند؛ poslog دادهٔ موقعیت لاگ‌شده را
برمی‌گرداند؛ و discardlogs همهٔ دادهٔ لاگ‌شدهٔ حسگرها
را دور می‌ریزد. موتور واقعی نیست: هیچ دستگاه
اندرویدی متصل نمی‌شود، هیچ حسگری خوانده نمی‌شود، هیچ
لاگی دور ریخته نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و NumModels
شمار رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها با
فرم بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز
در D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py
در mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

منابع رسمی MathWorks: صفحهٔ گردآوری دادهٔ حسگر
(mobiledev و mobiledevlist و accellog و angvellog و
magfieldlog و orientlog و poslog و discardlogs و
readMobileSensorData و readAudio و camera و snapshot)
در
https://in.mathworks.com/help/matlabmobile/sensor-data-collection.html
و صفحهٔ بستهٔ حسگر اندروید در
https://se.mathworks.com/hardware-support/android-sensor.html

فازینگ سه‌بذری (بذرهای ۸۶۷ و ۱۸۶۷ و ۲۸۶۷) در برابر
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

mobiledev، mobiledevlist، accellog، angvellog،
magfieldlog، orientlog، poslog، discardlogs.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

mobiledevs و mobiledevlists و accellogs و angvellogs و
magfieldlogs و orientlogs و poslogs و discardlogss و
Mobiledev و Accellog و Poslog و Discardlogs؛ غیبتشان در
تست نگهبان پین شده است. نام‌های مستند ساخته‌نشده (دو
نام readMobileSensorData و readAudio) در مانده
می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء دستگاه مستند
  برنمی‌گردد و Launched صفر است.
- D2: mobiledev و mobiledevlist فقط در رجیستری
  می‌نشینند و دستگاهی متصل یا فهرست نمی‌شود؛ Launched
  صفر است.
- D3: accellog و angvellog فقط در رجیستری می‌نشینند و
  دادهٔ لاگ‌شده‌ای برنمی‌گردد؛ Connected صفر است.
- D4: magfieldlog و orientlog فقط در رجیستری
  می‌نشینند و دادهٔ لاگ‌شده‌ای برنمی‌گردد؛ Connected
  صفر است.
- D5: poslog فقط در رجیستری می‌نشیند و موقعیت
  خوانده نمی‌شود؛ Connected صفر است.
- D6: discardlogs فقط در رجیستری می‌نشیند و لاگی دور
  ریخته نمی‌شود؛ Connected صفر است.
- D7: توابع مستند شیء mobiledev می‌گیرند، نه دو بُعد
  تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): دو نام مستند
  readMobileSensorData و readAudio ساخته نشدند و هیچ
  دستگاه یا حسگر واقعی‌ای شبیه‌سازی نمی‌شود؛ Launched
  صفر است و هیچ‌یک شبیه‌سازی نشدند و صادقانه غایب‌اند.
