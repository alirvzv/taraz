# گام ۹۵۸ — سازگاری ADALM-Pluto Radio (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz955-fa.md در
ext_compat958.py نیمه‌بسته شدند. خانوادهٔ تابع‌های
مستند گام ۹۵۵ مانده‌ای نداشت (ده نام سادهٔ یکتا: هشت
ساخته‌شده و info و capture از پیش حاضر و صفر نام
مستند غایب)، پس ۸ نام تازهٔ مستند رسمی MathWorks از
ویژگی‌های مستند اشیای comm.SDRRxPluto و
comm.SDRTxPluto همان بستهٔ پشتیبانی گرفته شد (RadioID
و CenterFrequency و BasebandSampleRate و Gain و
SamplesPerFrame و OutputDataType و
ShowAdvancedProperties و FrequencyCorrection؛ غیبت هر
هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۷۰۲۸ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است و جمع پس از ساخت
۷۰۳۶ شد و سه نام ویژگی مستند دیگر همان اشیا —
EnableQuadratureTracking و EnableRFDCTracking و
EnableBasebandDCTracking — صادقانه غایب ماندند و
ساخته نشدند) و ۸ override (هر ۸ نام گام ۹۵۵)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz955، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منبع رسمی نام‌ها
و قراردادها (خوانده‌شده در این گام): صفحهٔ رسمی
MathWorks «Frequency Correction for ADALM-PLUTO Radio»
که هر هشت نام ویژگی را در ساخت اشیای sdrtx و sdrrx
مستند می‌کند در
https://in.mathworks.com/help/comm/plutoradio/ug/frequency-correction-for-adalm-pluto-radio.html
و صفحه‌های رسمی دسته‌های Radio Configuration و
Radio I/O که نبود ماندهٔ تابعی را تأیید می‌کنند در
https://in.mathworks.com:443/help/releases/R2026b/comm/plutoradio-radio-configuration.html?s_tid=CRUX_topnav
و
https://www.mathworks.com/help/comm/plutoradio-radio-io.html?s_tid=CRUX_topnav
قراردادها: RadioID شناسهٔ رادیوی متصل است؛
CenterFrequency فرکانس مرکزی رادیو است؛
BasebandSampleRate نرخ نمونه‌برداری بیس‌باند است؛
Gain بهرهٔ فرستنده است؛ SamplesPerFrame شمار
نمونه‌های هر فریم گیرنده است؛ OutputDataType نوع
دادهٔ خروجی گیرنده است؛ ShowAdvancedProperties
نمایش ویژگی‌های پیشرفته را می‌گشاید؛
FrequencyCorrection تغییر ppm نرخ نمونه‌برداری
بیس‌باند و فرکانس مرکزی است.
سبد فازینگ گام ۹۵۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۵۵ ماند. هیچ رادیویی
جست‌وجو یا پیکربندی نشد، هیچ شیء رادیو یا گیرنده یا
فرستنده‌ای ساخته نشد، هیچ فیلتری طراحی و هیچ
شکل‌موجی فرستاده نشد، هیچ ویژگی‌ای بر سخت‌افزار
واقعی نشانده نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasPlutoRadioAccess همیشه صفرند. هستهٔ
واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً
در آن ذخیره می‌شوند (Stored یک و NumCompatSettings
شمار همان جفت بُعد و TotalNumModels جمع NumModels
اصلی و آن شمار) و نام‌های تازه واقعاً روی ورودی حساب
می‌شوند (شمارهای طول نام هدف و رکورد از خود داده)، با
Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۵۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه گزارش وضعیت رادیوهای SDR متصل مستند و Connected
صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: configurePlutoRadio میدان
HasConfiguredPlutoFirmware صفرِ صادقانه و شمار واقعیِ
ورودی NumConfigurePlutoSets و نشاندن سازگاری را
دارد؛ هیچ سفت‌افزار رادیویی پیکربندی نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: findPlutoRadio میدان
HasReportedPlutoRadios صفرِ صادقانه و شمار واقعیِ
ورودی NumFindPlutoSets و نشاندن سازگاری را دارد؛
هیچ رادیوی متصلی جست‌وجو و گزارش نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: sdrdev میدان HasCreatedRadioObject
صفرِ صادقانه و شمار واقعیِ ورودی NumSdrDevSets و
نشاندن سازگاری را دارد؛ هیچ شیء رادیویی ساخته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: sdrrx میدان HasCreatedReceiverObject
صفرِ صادقانه و شمار واقعیِ ورودی NumSdrRxSets و
نشاندن سازگاری را دارد؛ هیچ شیء سامانهٔ گیرنده‌ای
ساخته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: sdrtx میدان HasCreatedTransmitterObject
صفرِ صادقانه و شمار واقعیِ ورودی NumSdrTxSets و
نشاندن سازگاری را دارد؛ هیچ شیء سامانهٔ فرستنده‌ای
ساخته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: designCustomFilter میدان
HasDesignedCustomFilter صفرِ صادقانه و شمار واقعیِ
ورودی NumDesignFilterSets و نشاندن سازگاری را دارد؛
هیچ فیلتر سفارشی برای تراشهٔ AD936x طراحی نمی‌شود و
آرگومان‌های پارامتر رادیو و فیلتر مستند گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: transmitRepeat میدان
HasTransmittedWaveform صفرِ صادقانه و شمار واقعیِ
ورودی NumTransmitRepeatSets و نشاندن سازگاری را
دارد و هشت نام ویژگی مستند اشیای Pluto ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ سه نام ویژگی مستند دیگر
صادقانه غایب ماندند و هیچ رادیوی ADALM-PLUTO واقعی
در کار نیست و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام هدف
و شمار رکورد می‌گیرند؛ هیچ ویژگی‌ای بر رادیوی واقعی
نشانده نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی Message
و Kind و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasPlutoRadioAccess و HasReportedSdrStatus و
NumFindSdrSets و HasConfiguredPlutoFirmware و
NumConfigurePlutoSets و HasReportedPlutoRadios و
NumFindPlutoSets و HasCreatedRadioObject و
NumSdrDevSets و HasCreatedReceiverObject و
NumSdrRxSets و HasCreatedTransmitterObject و
NumSdrTxSets و HasDesignedCustomFilter و
NumDesignFilterSets و HasTransmittedWaveform و
NumTransmitRepeatSets و TargetNameLength و
NumRadioIDSets و HasSetRadioID و RadioIDSetsSet و
NumCenterFrequencySets و HasSetCenterFrequency و
CenterFrequencySetsSet و NumBasebandSampleRateSets و
HasSetBasebandSampleRate و BasebandSampleRateSetsSet و
NumGainSets و HasSetGain و GainSetsSet و
NumSamplesPerFrameSets و HasSetSamplesPerFrame و
SamplesPerFrameSetsSet و NumOutputDataTypeSets و
HasSetOutputDataType و OutputDataTypeSetsSet و
NumShowAdvancedSets و HasSetShowAdvancedProperties و
ShowAdvancedSetsSet و NumFrequencyCorrectionSets و
HasSetFrequencyCorrection و FrequencyCorrectionSetsSet و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz955 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۵۵ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۵۸ و ۱۹۵۸ و
۲۹۵۸، در برابر مرجع تحلیلی مستقل سبد گام ۹۵۵ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۵۵: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat958: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، پیکربندی سفت‌افزار، گزارش
رادیوها، ساخت شیء رادیو، ساخت گیرنده، ساخت فرستنده،
طراحی فیلتر، مانده و مرز موتور) و test_fuzz955:
۱۳ تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸
سبز و ۱۶ سنجاق.
