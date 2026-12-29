# گام ۹۵۴ — سازگاری Streaming Data Framework for MATLAB Production Server (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz951-fa.md در
ext_compat954.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از مانده‌های خانوادهٔ Streaming Data
Framework گام ۹۵۱ (identifyingName و
eventStreamImportOptions و ImportOptions و getvartype
و setvartype و detectExportOptions و ExportOptions و
readevents؛ غیبت هر هشت نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۷۰۱۲ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و جمع پس از ساخت ۷۰۲۰ شد و پنج نام مستند دیگر
همان خانواده — createTopic و deleteTopic و
loggederror و startServer و stopServer — صادقانه غایب
ماندند و ساخته نشدند) و ۸ override (هر ۸ نام گام
۹۵۱)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz951، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منبع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): صفحهٔ رسمی MathWorks «MATLAB Production Server
— Functions» بخش Event Stream Processing که نام‌ها را
مستند می‌کند در
https://ch.mathworks.com/help/mps/referencelist.html?type=function&s_tid=CRUX_topnav&category=index
و صفحه‌های رسمی هر نام، از جمله
https://de.mathworks.com/help/mps/ml_code/eventstreamimportoptions.html
و
https://www.mathworks.com/help/mps/ml_code/matlab.io.stream.event.importoptions.setvartype.html
و
https://de.mathworks.com/help/mps/ml_code/matlab.io.stream.event.kafkastream.detectexportoptions.html
و
https://wwW.mathworks.com/help/mps/ml_code/matlab.io.stream.event.kafkastream.readevents.html
قراردادها: identifyingName نام جریان رویداد است؛
eventStreamImportOptions گزینه‌های وارد کردن رویدادها
از جریان به متلب را می‌سازد؛ ImportOptions گزینه‌های
وارد کردن جریان رویداد است؛ getvartype نوع داده‌های
صادر کردن متغیرها به جریان را می‌دهد؛ setvartype نوع
داده‌های وارد و صادر کردن متغیرها به جریان را
می‌نشاند؛ detectExportOptions گزینه‌های صادر کردن را
بر پایهٔ محتوای جریان رویداد می‌سازد؛ ExportOptions
گزینه‌های صادر کردن جریان رویداد است؛ readevents
رویدادهای خام را از جریان Kafka بی‌پردازش شِما
می‌خواند.
سبد فازینگ گام ۹۵۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۵۱ ماند. هیچ اتصالی
به Kafka یا سروری برقرار نشد، هیچ رویداد یا جدول
زمانی خوانده یا نوشته نشد، هیچ موقعیت خواندنی نشانده
نشد، هیچ تابع تحلیلی اعمال نشد، هیچ آرشیوی بسته‌بندی
نشد، هیچ نام جریانی گرفته نشد، هیچ گزینهٔ وارد یا
صادر کردنی ساخته نشد، هیچ نوع داده‌ای گرفته یا
نشانده نشد، هیچ رویداد خامی خوانده نشد و هیچ موفقیتی
جعل نشد: Launched و Connected و HasMPSEngineAccess
همیشه صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد از
خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۵۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال جریان رویداد یا جدول زمانی مستند و
Connected صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: inMemoryStream میدان
HasConnectedInMemoryStream صفرِ صادقانه و شمار واقعیِ
ورودی NumInMemoryStreamSets و نشاندن سازگاری را
دارد؛ هیچ اتصالی به جریان رویداد میزبانی‌شده در متلب
بدون پردازش شِما ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D3 نیمه‌بسته: testStream میدان HasConnectedTestStream
صفرِ صادقانه و شمار واقعیِ ورودی NumTestStreamSets و
نشاندن سازگاری را دارد؛ هیچ اتصالی با پردازش شِما
ساخته نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: readtimetable میدان HasReadTimetable
صفرِ صادقانه و شمار واقعیِ ورودی NumReadTimetableSets
و نشاندن سازگاری را دارد؛ هیچ جدول زمانی از جریان
رویداد خوانده نمی‌شود و Connected صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: writetimetable میدان
HasWrittenTimetable صفرِ صادقانه و شمار واقعیِ ورودی
NumWriteTimetableSets و نشاندن سازگاری را دارد؛ هیچ
جدول زمانی در جریان رویداد نوشته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: seek میدان HasSeekedStream صفرِ صادقانه
و شمار واقعیِ ورودی NumSeekSets و نشاندن سازگاری را
دارد؛ هیچ موقعیت خواندنی در جریان رویداد نشانده
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: eventStreamProcessor میدان
HasAppliedStreamFunction صفرِ صادقانه و شمار واقعیِ
ورودی NumProcessorSets و نشاندن سازگاری را دارد؛ هیچ
تابع تحلیلی بر جریان رویداد اعمال نمی‌شود و آرگومان
شیء جریان و میزبان و تاپیک و تابع مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: package میدان HasPackagedArchive صفرِ
صادقانه و شمار واقعیِ ورودی NumPackageSets و نشاندن
سازگاری را دارد و هشت نام مستند ماندهٔ گام ۹۵۱ ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ پنج نام مستند دیگر
صادقانه غایب ماندند و هیچ موتور MATLAB Production
Server یا Kafka واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ نام جریانی گرفته نمی‌شود،
گزینهٔ وارد یا صادر کردنی ساخته نمی‌شود، نوع داده‌ای
گرفته یا نشانده نمی‌شود و رویداد خامی خوانده
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasMPSEngineAccess و HasConnectedKafkaStream و
NumKafkaStreamSets و HasConnectedInMemoryStream و
NumInMemoryStreamSets و HasConnectedTestStream و
NumTestStreamSets و HasReadTimetable و
NumReadTimetableSets و HasWrittenTimetable و
NumWriteTimetableSets و HasSeekedStream و NumSeekSets
و HasAppliedStreamFunction و NumProcessorSets و
HasPackagedArchive و NumPackageSets و TargetNameLength
و NumIdentifyingNameSets و HasFetchedIdentifyingName و
IdentifyingNameSetsFetched و NumImportOptionSets و
HasCreatedImportOptions و ImportOptionSetsCreated و
NumImportOptionsSets و HasCreatedImportOptionsObject و
ImportOptionsSetsCreated و NumGetVarTypeSets و
HasFetchedVarType و VarTypeSetsFetched و
NumSetVarTypeSets و HasSetVarType و VarTypeSetsSet و
NumDetectExportSets و HasDetectedExportOptions و
ExportOptionSetsDetected و NumExportOptionsSets و
HasCreatedExportOptionsObject و
ExportOptionsSetsCreated و NumReadEventSets و
HasReadRawEvents و RawEventSetsRead و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz951 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۵۱ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۵۴ و ۱۹۵۴ و
۲۹۵۴، در برابر مرجع تحلیلی مستقل سبد گام ۹۵۱ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۵۱: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat954: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال حافظه‌ای، اتصال آزمایشی،
خواندن جدول زمانی، نوشتن جدول زمانی، نشاندن موقعیت،
اعمال تابع تحلیلی، مانده و مرز موتور) و test_fuzz951:
۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸
سبز و ۱۶ سنجاق.
