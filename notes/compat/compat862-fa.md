# گام ۸۶۲ — سازگاری MATLAB Support Package for LEGO MINDSTORMS EV3 Hardware (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz859-fa.md در
ext_compat862.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks، هشت‌تای نخست از سیزده نام ماندهٔ گام ۸۵۹
(writeLCD و clearLCD و readButton و writeStatusLight
و readColor و readLightIntensity و readRotationAngle
و readRotationRate؛ غیبت هر سیزده نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۶۶۴۴ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است) و ۸ override (هر ۸ نام گام ۸۵۹)؛ ثبت
با glob خودکار ext_compat* پس از ext_fuzz859، mr.py
دست نخورد و وابستگی تازه‌ای افزوده نشد. منابع رسمی
نام‌های تازه (از کاتالوگ گام ۸۵۹، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ legoev3 در
https://uk.mathworks.com/help/matlab/supportpkg/legoev3.html
و صفحهٔ نمای کلی بسته در
https://www.mathworks.com/help/matlab/legomindstormsev3io.html
و صفحهٔ حسگر رنگ در
https://www.mathworks.com/help/matlab/legomindstormsev3io-color-sensors.html
و صفحهٔ حسگر ژیروسکوپی در
https://www.mathworks.com/help/matlab/legomindstormsev3io-touch-sensors-1.html
سبد فازینگ گام ۸۵۹ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۵۹ ماند. هیچ آجری
متصل نشد، هیچ موتوری نچرخید، هیچ حسگری خوانده نشد،
هیچ مقدار حسگر تماسی خوانده نشد، هیچ نوشته‌ای روی
LCD نوشته یا پاک نشد، هیچ دکمه‌ای خوانده نشد، هیچ
چراغ وضعیتی نوشته نشد و هیچ رنگ و شدت نور و زاویه و
نرخ چرخشی خوانده نشد و هیچ سخت‌افزاری در کار نبود و
هیچ موفقیتی جعل نشد: Launched و Connected و
HasHardware همیشه صفرند. هستهٔ واقعی رجیستری
سازگاری درحافظه است: نشاندن‌ها واقعاً در آن ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار همان جفت
بُعد و TotalNumModels جمع NumModels اصلی و آن شمار)
و نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(LightValue و شمارهای طول نام و رکورد از خود داده)،
با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۵۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال آجر مستند و Launched صفر ماند و سنجاق
ماند. D2 نیمه‌بسته: legoev3 میدان HasBrick صفرِ
صادقانه و شمار واقعیِ ورودی NumBricks و نشاندن
سازگاری را دارد؛ آجری متصل نمی‌شود و Launched صفر
ماند و سنجاق ماند. D3 نیمه‌بسته: motor میدان
HasMotor صفرِ صادقانه و شمار واقعیِ ورودی NumMotors
و نشاندن سازگاری را دارد؛ موتوری نمی‌چرخد و
Connected صفر ماند و سنجاق ماند. D4 نیمه‌بسته:
touchSensor و irSensor و gyroSensor و colorSensor و
sonicSensor میدان‌های HasTouchSensor و HasIRSensor و
HasGyroSensor و HasColorSensor و HasSonicSensor
صفرِ صادقانه و شمار واقعیِ ورودی NumSensors و
نشاندن سازگاری را دارند؛ حسگری خوانده نمی‌شود و
Connected صفر ماند و سنجاق ماند. D5 نیمه‌بسته:
readTouch میدان HasTouchValue صفرِ صادقانه و شمار
واقعیِ ورودی NumReads و نشاندن سازگاری را دارد؛
مقدار حسگر تماس خوانده نمی‌شود و Connected صفر ماند
و سنجاق ماند. D6 نیمه‌بسته: اشیای حسگر میدان‌های
Has*Sensor صفرِ صادقانه و شمار واقعیِ ورودی
NumSensors و نشاندن سازگاری را دارند؛ مقدار واقعی‌ای
برنمی‌گردانند و Connected صفر ماند و سنجاق ماند. D7
نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs صفرِ
صادقانه و نشاندن سازگاری را دارند؛ اشیای مستند نوع
اتصال یا شیء آجر و درگاه نمی‌گیرند و Launched صفر
ماند و سنجاق ماند. D8 نیمه‌بسته: هشت نام سادهٔ مستند
ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ پنج نام
مستند دیگر (resetRotationAngle و readBeaconProximity
و readBeaconButton و readRotation و resetRotation)
در ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ
آجر یا موتور یا حسگر واقعی‌ای شبیه‌سازی نمی‌شود و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (writeLCD فقط نام آجر
و شمار خط می‌گیرد و نوشته‌ای روی LCD نوشته نمی‌شود؛
clearLCD فقط نام آجر و شمار پاک‌کردن می‌گیرد و LCDای
پاک نمی‌شود؛ readButton فقط نام آجر و شمار دکمه
می‌گیرد و دکمه‌ای خوانده نمی‌شود؛ writeStatusLight
فقط نام آجر و مقدار چراغ می‌گیرد و چراغی نوشته
نمی‌شود؛ readColor فقط نام آجر و شمار خوانش می‌گیرد
و رنگی خوانده نمی‌شود؛ readLightIntensity فقط نام
آجر و شمار خوانش می‌گیرد و شدت نوری خوانده نمی‌شود؛
readRotationAngle فقط نام آجر و شمار خوانش می‌گیرد و
زاویه‌ای خوانده نمی‌شود؛ readRotationRate فقط نام
آجر و شمار خوانش می‌گیرد و نرخی خوانده نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode و
Engine و HasCompatModel و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasHardware و
HasBrick و NumBricks و HasMotor و NumMotors و
HasTouchSensor و HasIRSensor و HasGyroSensor و
HasColorSensor و HasSonicSensor و NumSensors و
HasTouchValue و NumReads و BrickNameLength و
NumLines و HasLCD و LCDWritten و LCDCleared و
NumClears و NumButtons و HasButton و ButtonsRead و
LightValue و HasStatusLight و StatusLightWritten و
HasColorValue و ColorsRead و HasLightIntensity و
IntensitiesRead و HasRotationAngle و AnglesRead و
HasRotationRate و RatesRead و TotalParams نام‌های
تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz859 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۵۹ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۶۲
و ۱۸۶۲ و ۲۸۶۲، در برابر مرجع تحلیلی مستقل سبد گام
۸۵۹ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۵۹: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat862: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال آجر، موتور، حسگرها،
خوانش تماس، مقدارهای حسگر، نحو مستند، مانده و مرز
موتور) و test_fuzz859: ۱۳ تست (۵ سبز و ۸ سنجاق)؛
مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
