# گام ۸۵۴ — سازگاری Wireless Testbench (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz851-fa.md در
ext_compat854.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks، هشت‌تای نخست از هفده نام ماندهٔ گام ۸۵۱
(captureOutputs و isCapturing و getRadioTime و
referenceLockedStatus و hasGPSDO و gpsLockedStatus و
setTimeNextPPS و usrp؛ غیبت هر هفده نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۶۱۲ راستی‌آزمایی شد
و جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است) و ۸ override (هر ۸ نام گام ۸۵۱)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz851، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منابع رسمی
نام‌های تازه (از کاتالوگ گام ۸۵۱، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ basebandTransceiver در
https://fr.mathworks.com/help/wireless-testbench/ref/basebandtransceiver.html
و صفحهٔ preambleDetector در
https://uk.mathworks.com/help/wireless-testbench/ref/preambledetector.html
و صفحهٔ هم‌زمان‌سازی عملیات در
https://www.mathworks.com/help/wireless-testbench/ug/time-synchronize-operations.html
سبد فازینگ گام ۸۵۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۵۱ ماند. هیچ رادیویی
پیکربندی نشد، هیچ موج IQ ارسال یا ضبط نشد، هیچ
آشکارسازی رخ نداد، هیچ شیء wt.radio.* ساخته نشد و
هیچ سخت‌افزاری در کار نبود و هیچ موفقیتی جعل نشد:
Launched و Connected و HasRadio و HasIQStream همیشه
صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (PPSOffset و شمارهای طول نام
و رکورد از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۵۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء برنامهٔ پیکربندی‌کنندهٔ رادیوی SDR مستند و
Launched صفر ماند و سنجاق ماند. D2 نیمه‌بسته:
basebandTransceiver میدان HasTransceiver صفرِ صادقانه
و شمار واقعیِ ورودی NumRadios و نشاندن سازگاری را
دارد؛ رادیویی فرستنده‌گیرندهٔ باندپایه پیکربندی
نمی‌شود و Launched صفر ماند و سنجاق ماند. D3
نیمه‌بسته: basebandTransmitter و basebandReceiver
میدان‌های HasTransmitter و HasReceiver صفرِ صادقانه و
شمار واقعیِ ورودی NumSamples و نشاندن سازگاری را
دارند؛ موج IQ ارسال یا ضبط نمی‌شود و Connected صفر
ماند و سنجاق ماند. D4 نیمه‌بسته: preambleDetector و
energyDetector میدان‌های HasPreambleDetector و
HasEnergyDetector صفرِ صادقانه و شمار واقعیِ ورودی
NumSamples و نشاندن سازگاری را دارند؛ آشکارسازی و
ضبط سیگنالی رخ نمی‌دهد و Connected صفر ماند و سنجاق
ماند. D5 نیمه‌بسته: radioConfigurations میدان
HasRadioConfig صفرِ صادقانه و شمار واقعیِ ورودی
NumConfigurations و نشاندن سازگاری را دارد؛ پیکربندی
ذخیره‌شدهٔ رادیویی فهرست نمی‌شود و Connected صفر ماند
و سنجاق ماند. D6 نیمه‌بسته: stopTransmission و
stopCapture میدان‌های HasTransmission و HasCapture
صفرِ صادقانه و شمار واقعیِ ورودی NumStops و نشاندن
سازگاری را دارند؛ ارسال یا ضبط واقعی‌ای متوقف نمی‌شود
و Connected صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸
نام میدان NumNameValuePairs صفرِ صادقانه و نشاندن
سازگاری را دارند؛ اشیای مستند نام پیکربندی رادیو و
ویژگی‌های نام‌ـ‌مقدار نمی‌گیرند و Launched صفر ماند و
سنجاق ماند. D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ نه نام مستند دیگر
(plotThreshold و plotDetectionSignals و
loLockedStatus و getTimeLastPPS و getGPSTime و
getGPSNMEA و setCommandTime و getCommandTime و
clearCommandTime) و کلاس‌های wt.radio.* در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ رادیو یا موج
یا آشکارسازی واقعی‌ای شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند. حدس‌های برچسب‌خورده
در docstring فایل‌اند: قرارداد آرگومان ساده‌شدهٔ
نام‌های تازه (captureOutputs فقط نام رادیو و شمار
خروجی می‌گیرد و خروجی‌ای برگردانده نمی‌شود؛
isCapturing فقط نام رادیو و شمار کانال می‌گیرد و
وضعیت ضبطی برگردانده نمی‌شود؛ getRadioTime فقط نام
رادیو و شمار نمونه می‌گیرد و زمان رادیویی برگردانده
نمی‌شود؛ referenceLockedStatus فقط نام رادیو و شمار
بررسی می‌گیرد و وضعیت قفل مرجعی برگردانده نمی‌شود؛
hasGPSDO فقط نام رادیو و شمار دستگاه می‌گیرد و حضور
GPSDO برگردانده نمی‌شود؛ gpsLockedStatus فقط نام
رادیو و شمار بررسی می‌گیرد و وضعیت قفل GPS برگردانده
نمی‌شود؛ setTimeNextPPS فقط نام رادیو و آفست PPS
می‌گیرد و زمانی ست نمی‌شود؛ usrp فقط نام رادیو و
شمار رادیو می‌گیرد و دستگاهی برگردانده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای ورودی،
و میدان‌های شبیه‌سازی Message و Kind و Mode و Engine
و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasRadio و
HasIQStream و HasTransceiver و NumRadios و
HasTransmitter و HasReceiver و NumSamples و
HasPreambleDetector و HasEnergyDetector و
HasRadioConfig و NumConfigurations و HasTransmission
و HasCapture و NumStops و RadioNameLength و
NumOutputs و HasCaptureOutputs و OutputsReturned و
NumChannels و IsCapturing و HasCaptureState و
RadioTimeSeconds و HasRadioTime و NumChecks و
ReferenceLocked و HasReferenceLock و NumDevices و
GPSDOAvailable و HasGPSDOCheck و GPSLocked و
HasGPSLock و PPSOffset و TimeSet و HasPPSTime و
HasUSRPDevice و DevicesReturned و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz851 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۵۱ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۶٬۲۴۰ عنصر، ناهمخوانی ۰، سه بذر ۸۵۴
و ۱۸۵۴ و ۲۸۵۴، در برابر مرجع تحلیلی مستقل سبد گام
۸۵۱ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۵۱: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat854: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، شیء فرستنده‌گیرنده، ارسال و
ضبط، آشکارسازها، پیکربندی‌های رادیو، توقف‌ها، نحو
مستند، مانده و مرز موتور) و test_fuzz851: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
