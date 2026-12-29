# گام ۹۵۱ — هستهٔ MATLAB Production Server: پردازش جریان رویداد (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷).
خانواده‌های هسته‌شده در notes/fuzz/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Streaming Data Framework for
MATLAB Production Server، پردازش جریان رویداد (از
جمله Kafka) که هرگز به‌عنوان هسته ساخته نشده بود؛
تنها اشارهٔ پیشین در گام ۸۵۱ آن را «استقرار سروری و
کم‌نام ساده» رد کرده بود و بازشماری صفحهٔ رسمی
«Event Stream Processing» خلافش را ثابت کرد: صفحه
بیست‌ونه مدخل دارد که با حذف دو تکرار seek و stop،
بیست‌وهفت نام سادهٔ مستند یکتاست، و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۷۰۰۴ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌ویک نام غایب و
شش نام از پیش حاضر (preview و detectImportOptions و
flush و stop و execute و start) بود، پس از آستانهٔ
هشت گذشت. این گام هشت نام هسته را می‌سازد و سیزده
نام مستند دیگر غایب و در مانده است و ساخته نشد:
identifyingName و eventStreamImportOptions و
ImportOptions و getvartype و setvartype و
detectExportOptions و ExportOptions و readevents و
createTopic و deleteTopic و loggederror و startServer
و stopServer. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: kafkaStream اتصال به جریان
رویداد در تاپیک Kafka می‌سازد؛ inMemoryStream اتصال
به جریان رویداد میزبانی‌شده در متلب بدون پردازش
شِما می‌سازد؛ testStream همان اتصال را با پردازش
شِما می‌سازد؛ readtimetable جدول زمانی را از جریان
رویداد می‌خواند؛ writetimetable جدول زمانی را در
جریان رویداد می‌نویسد؛ seek موقعیت خواندن در جریان
رویداد را می‌نشاند؛ eventStreamProcessor تابع
تحلیلی جریان را بر جریان رویداد اعمال می‌کند؛ و
package تابع پردازش جریان را در آرشیو قابل استقرار
پیکربندی‌شده با EventStreamProcessor بسته‌بندی
می‌کند. موتور واقعی نیست: هیچ اتصالی به Kafka یا
سروری برقرار نمی‌شود، هیچ رویدادی خوانده یا نوشته
نمی‌شود، هیچ موقعیتی نشانده نمی‌شود، هیچ تابع
تحلیلی اعمال و هیچ آرشیوی بسته‌بندی نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درون‌حافظه‌ای است:
هر نام با دو بُعد تحلیلی در رجیستری این فرایند ذخیره
می‌شود (Stored یک و NumModels شمار رکوردهای همان
جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py
است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: مانده‌های همین
خانواده (سیزده نام بالا) برای نیمهٔ بعدی؛ و
نامزدهای ردشدهٔ صف با شمارشان ثبت‌اند تا بازشماری
روش‌ها در آینده اصلاحشان کند: Simulink Desktop
Real-Time و Vision HDL Toolbox با شش نام سادهٔ غایب
نزدیک‌ترین بی‌هسته‌ها هستند و Motor Control
Blockset با صفر نام سادهٔ مستند همچنان بی‌هسته است.

فازینگ سه‌بذری (بذرهای ۹۵۱ و ۱۹۵۱ و ۲۹۵۱) در
اسکریپت fuzz/fuzz951_mps_stream.py و در تست نگهبان
در برابر مرجع مستقل اجرا شد: در هر کیس جفت‌بُعد
تازه و بُعد دوم تصادفی ساخته شد و هر هشت نام با کد
نوع و بُعدها و TotalParams و چک‌سام و شمارهای
رجیستری سنجیده شد؛ مرجع فرم بستهٔ مستقل پایتون
خالص است و ماژول ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد. تست نگهبان ۱۳ تست دارد:
۵ سبز و ۸ expectedFailure برای D1 تا D8.

## نام‌های افزوده (۸)

kafkaStream، inMemoryStream، testStream، readtimetable، writetimetable، seek، eventStreamProcessor، package.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۳): identifyingName و eventStreamImportOptions و ImportOptions و getvartype و setvartype و detectExportOptions و ExportOptions و readevents و createTopic و deleteTopic و loggederror و startServer و stopServer.
از پیش حاضر (۶): preview و detectImportOptions و flush و stop و execute و start.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

kafkaStreams و inMemoryStreams و testStreams و readtimetables و writetimetables و seeks و eventStreamProcessors و packages و kafkaStreamm و inMemoryStreamm و testStreamm و seekk؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال
  جریان رویداد یا جدول زمانی مستند برنمی‌گردد و
  Connected صفر است.
- D2: inMemoryStream فقط در رجیستری می‌نشیند و هیچ
  اتصالی به جریان رویداد میزبانی‌شده در متلب بدون
  پردازش شِما ساخته نمی‌شود؛ Connected صفر است.
- D3: testStream فقط در رجیستری می‌نشیند و هیچ
  اتصالی با پردازش شِما ساخته نمی‌شود؛ Connected
  صفر است.
- D4: readtimetable فقط در رجیستری می‌نشیند و هیچ
  جدول زمانی از جریان رویداد خوانده نمی‌شود؛
  Connected صفر است.
- D5: writetimetable فقط در رجیستری می‌نشیند و هیچ
  جدول زمانی در جریان رویداد نوشته نمی‌شود؛
  Connected صفر است.
- D6: seek فقط در رجیستری می‌نشیند و هیچ موقعیت
  خواندنی در جریان رویداد نشانده نمی‌شود؛ Launched
  صفر است.
- D7: eventStreamProcessor فقط در رجیستری می‌نشیند
  و هیچ تابع تحلیلی بر جریان رویداد اعمال نمی‌شود؛
  توابع مستند شیء جریان و میزبان و تاپیک و تابع
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): package فقط در رجیستری
  می‌نشیند و هیچ آرشیو قابل استقراری بسته‌بندی
  نمی‌شود، سیزده نام مستند مانده ساخته نشدند و هیچ
  موتور MATLAB Production Server یا Kafka واقعی در
  کار نیست؛ Launched صفر است و صادقانه غایب است.
