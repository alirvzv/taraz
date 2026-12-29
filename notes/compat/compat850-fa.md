# گام ۸۵۰ — سازگاری DSP System Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz847-fa.md در
ext_compat850.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks، هشت‌تای نخست از شانزده نام ماندهٔ گام ۸۴۷
(designoptions و validstructures و setspecs و
designFracDelayFIR و fircband و fireqint و firlpnorm و
firpr2chfb؛ غیبت هر شانزده نام پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۵۹۶ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است) و ۸ override (هر ۸ نام گام ۸۴۷)؛ ثبت با glob
خودکار ext_compat* پس از ext_fuzz847، mr.py دست نخورد
و وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌های تازه
(از کاتالوگ گام ۸۴۷، خوانده‌شده ۲۰۲۶-۱۲-۲۸): فهرست
توابع DSP System Toolbox در
https://UK.mathworks.com/help/releases/R2023a/dsp/referencelist.html?type=function
و صفحهٔ طراحی فیلتر در
https://www.mathworks.com/help/releases/R2023b/dsp/filter-design.html?s_tid=CRUX_topnav
و صفحهٔ designMultirateFIR در
https://UK.mathworks.com/help/dsp/ref/designmultiratefir.html
سبد فازینگ گام ۸۴۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۴۷ ماند. هیچ فیلتری
طراحی نشد، هیچ ضریبی محاسبه نشد، هیچ شیء مشخصات یا
شیء سیستمی dsp.* ساخته نشد و هیچ جریان‌سازی یا
سخت‌افزاری در کار نبود و هیچ موفقیتی جعل نشد:
Launched و Connected و HasFilterDesign و HasStreaming
همیشه صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (DelaySamples و
BandCoefficients و IntervalCoefficients و NormWeight
و ChannelCoefficients و شمارهای طول نام و رکورد از
خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۴۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء مشخصات یا ضرایب فیلتر مستند و Launched صفر ماند
و سنجاق ماند. D2 نیمه‌بسته: fdesign میدان
HasSpecObject صفرِ صادقانه و شمار واقعیِ ورودی
NumSpecs و نشاندن سازگاری را دارد؛ شیء مشخصات طراحی
فیلتری ساخته نمی‌شود و Launched صفر ماند و سنجاق
ماند. D3 نیمه‌بسته: designmethods و designopts
میدان‌های HasDesignMethod و HasDesignOptions صفرِ
صادقانه و شمار واقعیِ ورودی NumMethods و NumOptions و
نشاندن سازگاری را دارند؛ روش یا گزینهٔ واقعی‌ای
برگردانده نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: firceqrip و firgr میدان HasFIRFilter
صفرِ صادقانه و شمار واقعیِ ورودی NumCoefficients و
نشاندن سازگاری را دارند؛ فیلتر FIR طراحی و ضریبی
محاسبه نمی‌شود و Connected صفر ماند و سنجاق ماند. D5
نیمه‌بسته: designMultirateFIR میدان
HasMultirateFilter صفرِ صادقانه و شمار واقعیِ ورودی
NumStages و نشاندن سازگاری را دارد؛ فیلتر چندنرخی‌ای
طراحی نمی‌شود و Connected صفر ماند و سنجاق ماند. D6
نیمه‌بسته: designLowpassFIR و designLowpassIIR میدان
HasLowpassFilter صفرِ صادقانه و شمار واقعیِ ورودی
NumCoefficients و نشاندن سازگاری را دارند؛ فیلتر
پایین‌گذر FIR یا IIR طراحی و پیاده نمی‌شود و
Connected صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸
نام میدان NumNameValuePairs صفرِ صادقانه و نشاندن
سازگاری را دارند؛ توابع مستند نوع پاسخ و مرتبه و
بسامد و موج نمی‌گیرند و Launched صفر ماند و سنجاق
ماند. D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ هشت نام مستند دیگر
(iirlpnorm و designHighpassFIR و designBandpassFIR و
designBandstopFIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder)
و کلاس‌های dsp.* در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند و هیچ فیلتر یا شیء سیستمی یا جریان یا سخت‌افزار
واقعی‌ای شبیه‌سازی نمی‌شود و Launched و Connected صفر
ماندند و سنجاق ماند. حدس‌های برچسب‌خورده در docstring
فایل‌اند: قرارداد آرگومان ساده‌شدهٔ نام‌های تازه
(designoptions فقط نام روش و شمار گزینه می‌گیرد و
گزینه‌ای برگردانده نمی‌شود؛ validstructures فقط نام
مشخصات و شمار ساختار می‌گیرد و ساختاری برگردانده
نمی‌شود؛ setspecs فقط نام مشخصات و شمار مشخصات
می‌گیرد و مشخصاتی ست نمی‌شود؛ designFracDelayFIR فقط
مرتبه و تأخیر کسری می‌گیرد و DelaySamples حاصل‌ضرب
آن‌هاست و فیلتری طراحی نمی‌شود؛ fircband فقط مرتبه و
شمار باند می‌گیرد و BandCoefficients حاصل
(مرتبه+۱)×شمار باند است و فیلتری طراحی نمی‌شود؛
fireqint فقط مرتبه و شمار بازه می‌گیرد و
IntervalCoefficients حاصل (مرتبه+۱)×شمار بازه است و
فیلتری طراحی نمی‌شود؛ firlpnorm فقط مرتبه و نرم p
می‌گیرد و NormWeight حاصل‌ضرب آن‌هاست و فیلتری طراحی
نمی‌شود؛ firpr2chfb فقط مرتبه و شمار کانال می‌گیرد و
ChannelCoefficients حاصل (مرتبه+۱)×شمار کانال است و
بانک فیلتری ساخته نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasFilterDesign و HasStreaming
و HasSpecObject و NumSpecs و HasDesignMethod و
NumMethods و HasDesignOptions و NumOptions و
HasFIRFilter و NumCoefficients و HasMultirateFilter
و NumStages و HasLowpassFilter و MethodNameLength و
OptionsReturned و SpecNameLength و NumStructures و
HasValidStructures و StructuresReturned و SpecsSet و
Order و FracDelay و DelaySamples و NumBands و
BandCoefficients و NumIntervals و
IntervalCoefficients و PNorm و NormWeight و
NumChannels و ChannelCoefficients و HasFilterBank و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz847 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۴۷ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۶٬۲۴۰ عنصر، ناهمخوانی ۰، سه بذر ۸۵۰
و ۱۸۵۰ و ۲۸۵۰، در برابر مرجع تحلیلی مستقل سبد گام
۸۴۷ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۴۷: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat850: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، شیء مشخصات، روش و گزینه، طراحی
FIR، چندنرخی، پایین‌گذر، نحو مستند، مانده و مرز
موتور) و test_fuzz847: ۱۳ تست (۵ سبز و ۸ سنجاق)؛
مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
