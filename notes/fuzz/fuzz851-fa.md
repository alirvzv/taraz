# گام ۸۵۱ — هستهٔ Wireless Testbench (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صفرذکر صادقانه سنجیده و رد شدند: Global
Optimization Toolbox و Predictive Maintenance Toolbox
در PHASES-fa.md و DOCS-fa.md صفر بار آمده‌اند، اما
هسته‌شان در گام‌های ۵۰۲ و ۵۳۰ با نام کوتاه‌تر ساخته
شده و ga و particleswarm و diagnosticFeatureDesigner
حاضرند؛ OPC Toolbox صفر بار آمده، اما در گام ۷۳۰
ساخته شده و opcfind و opcda حاضرند؛ Motor Control
Blockset صفر بار آمده، اما API آن mcb.* نقطه‌دار و
بقیه بلاک سیمولینک است؛ Simscape Multibody و Simscape
Fluids و Simscape Driveline صفر بار آمده‌اند، اما
بلاک سیمولینک‌اند و نام سادهٔ مستندشان اندک است؛ SoC
Blockset صفر بار آمده، اما بلاک و soc.* نقطه‌دار است؛
Vehicle Dynamics Blockset صفر بار آمده، اما در گام
۸۴۲ کم‌نام و نقطه‌دار رد شد؛ Deep Learning HDL
Toolbox و Vision HDL Toolbox و Image Processing HDL
Toolbox صفر بار آمده‌اند، اما نقطه‌دار و بلاک‌اند و
در گام‌های ۸۳۴ و ۸۳۰ رد شدند؛ Polyspace Bug Finder
صفر بار آمده، اما polyspaceBugFinder حاضر است؛ MATLAB
Production Server صفر بار آمده، اما استقرار سروری و
کم‌نام ساده است؛ Simulink Compiler صفر بار آمده، اما
API آن compiler.* نقطه‌دار است؛ Simulink Report
Generator صفر بار آمده، اما کلاس‌هایش slreportgen.*
نقطه‌دارند؛ AUTOSAR Blockset و DDS Blockset صفر بار
آمده‌اند، اما در گام ۶۷۸ نقطه‌دار ثبت شدند؛ و MATLAB
Test صفر بار آمده، اما کلاس‌هایش matlabtest.*
نقطه‌دارند. در برابر، Wireless Testbench در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحات رسمی
MathWorks بیست‌وهفت نام سادهٔ مستند داد و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۶۰۴ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هشت نام هسته و هفده
نام مانده غایب بودند و دو نام capture و transmit از
پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و
هفده نام مستند دیگر غایب و در مانده‌اند و ساخته
نشدند: captureOutputs و isCapturing و getRadioTime و
referenceLockedStatus و hasGPSDO و gpsLockedStatus و
setTimeNextPPS و usrp و plotThreshold و
plotDetectionSignals و loLockedStatus و getTimeLastPPS
و getGPSTime و getGPSNMEA و setCommandTime و
getCommandTime و clearCommandTime. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: basebandTransceiver
رادیوی SDR را فرستنده‌گیرندهٔ باندپایه و
basebandTransmitter فرستنده و basebandReceiver گیرندهٔ
باندپایه پیکربندی می‌کند؛ preambleDetector با همبستگی
توالی پیش‌درآمد شناخته‌شده و energyDetector با افزایش
انرژی سیگنال، سیگنال موردنظر را آشکار و ضبط می‌کند؛
radioConfigurations پیکربندی‌های ذخیره‌شدهٔ رادیو را
فهرست می‌کند؛ و stopTransmission ارسال و stopCapture
ضبط در پس‌زمینه را متوقف می‌کند. موتور واقعی نیست:
هیچ رادیویی پیکربندی نمی‌شود، هیچ موج IQ ارسال یا
ضبط نمی‌شود، هیچ آشکارسازی رخ نمی‌دهد و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با
glob خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ برنامه‌های Wireless
Testbench روی رادیوهای NI USRP (basebandReceiver و
basebandTransceiver و basebandTransmitter و
preambleDetector و energyDetector) در
https://www.mathworks.com/help/wireless-testbench/gs/wireless-testbench-applications-on-ni-usrp-radios.html
و صفحهٔ ارسال و ضبط (capture و transmit و
stopTransmission) در
https://www.mathworks.com/help/releases/R2022a/wireless-testbench/transmit-and-capture-RF-signals.html?s_tid=CRUX_lftnav
و صفحهٔ basebandTransceiver (capture و isCapturing و
captureOutputs و stopCapture و transmit و
stopTransmission) در
https://fr.mathworks.com/help/wireless-testbench/ref/basebandtransceiver.html
و صفحهٔ preambleDetector (plotThreshold و
referenceLockedStatus و loLockedStatus و
gpsLockedStatus و getRadioTime و getTimeLastPPS و
setTimeNextPPS و getGPSTime و getGPSNMEA و
setCommandTime و getCommandTime و clearCommandTime)
در
https://uk.mathworks.com/help/wireless-testbench/ref/preambledetector.html
و صفحهٔ هم‌زمان‌سازی عملیات (radioConfigurations و
getRadioTime و referenceLockedStatus و hasGPSDO و
gpsLockedStatus و setTimeNextPPS و usrp) در
https://www.mathworks.com/help/wireless-testbench/ug/time-synchronize-operations.html

فازینگ سه‌بذری (بذرهای ۸۵۱ و ۱۸۵۱ و ۲۸۵۱) در برابر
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

basebandTransceiver، basebandTransmitter،
basebandReceiver، preambleDetector، energyDetector،
radioConfigurations، stopTransmission، stopCapture.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

basebandTransceivers و basebandTransmitters و
basebandReceivers و preambleDetectors و
energyDetectors و radioConfiguration و
stopTransmissions و stopCaptures و
BasebandTransceiver و PreambleDetector و
RadioConfigurations و StopCapture؛ غیبتشان در تست
نگهبان پین شده است. نام‌های مستند ساخته‌نشده (هفده
نام captureOutputs و isCapturing و getRadioTime و
referenceLockedStatus و hasGPSDO و gpsLockedStatus و
setTimeNextPPS و usrp و plotThreshold و
plotDetectionSignals و loLockedStatus و getTimeLastPPS
و getGPSTime و getGPSNMEA و setCommandTime و
getCommandTime و clearCommandTime) در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء برنامهٔ
  پیکربندی‌کنندهٔ رادیوی SDR مستند برنمی‌گردد و
  Launched صفر است.
- D2: basebandTransceiver فقط در رجیستری می‌نشیند و
  رادیویی فرستنده‌گیرندهٔ باندپایه پیکربندی نمی‌شود؛
  Launched صفر است.
- D3: basebandTransmitter و basebandReceiver فقط در
  رجیستری می‌نشینند و موج IQ ارسال یا ضبط نمی‌شود؛
  Connected صفر است.
- D4: preambleDetector و energyDetector فقط در
  رجیستری می‌نشینند و آشکارسازی و ضبط سیگنالی رخ
  نمی‌دهد؛ Connected صفر است.
- D5: radioConfigurations فقط در رجیستری می‌نشیند و
  پیکربندی ذخیره‌شدهٔ رادیویی فهرست نمی‌شود؛
  Connected صفر است.
- D6: stopTransmission و stopCapture فقط در رجیستری
  می‌نشینند و ارسال یا ضبط واقعی‌ای متوقف نمی‌شود؛
  Connected صفر است.
- D7: اشیای مستند نام پیکربندی رادیو و ویژگی‌های
  نام‌ـ‌مقدار می‌گیرند، نه دو بُعد تحلیلی؛ Launched
  صفر است.
- D8 (مرز واقعی موتور): هفده نام مستند
  captureOutputs و isCapturing و getRadioTime و
  referenceLockedStatus و hasGPSDO و gpsLockedStatus
  و setTimeNextPPS و usrp و plotThreshold و
  plotDetectionSignals و loLockedStatus و
  getTimeLastPPS و getGPSTime و getGPSNMEA و
  setCommandTime و getCommandTime و clearCommandTime
  ساخته نشدند و کلاس‌های wt.radio.* نیز ساخته نشدند
  و هیچ رادیو یا موج یا آشکارسازی واقعی‌ای
  شبیه‌سازی نمی‌شود؛ Launched صفر است و هیچ‌یک
  شبیه‌سازی نشدند و صادقانه غایب‌اند.
