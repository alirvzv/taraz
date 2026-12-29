# گام ۸۴۱ — سازگاری Mixed-Signal Blockset (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz838-fa.md در
ext_compat841.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از هفده نام ماندهٔ گام ۸۳۸ (adeinfo2msa و
msaSessionUpdate و clockJitterMeasure و
lockTimeMeasure و lowpassResample و interpExtrap و
laplace2sos و ac0Reader؛ غیبت هر هفده نام پیش از ساخت
در برابر mr.BUILTINS با جمع کل ۶۵۶۱ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است) و ۸ override (هر ۸ نام گام ۸۳۸)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz838، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منابع رسمی
نام‌های تازه (از کاتالوگ گام ۸۳۸، خوانده‌شده
۲۰۲۶-۱۲-۲۸): صفحهٔ Measurements and Testbenches
(توابع phaseNoiseMeasure و phaseNoiseToJitter و
inldnl و calibrateADC و calibrateDAC و سه تابع
timeDomainSignal2* و adeinfo2msa و msaSessionUpdate)
در
https://se.mathworks.com/help/releases/R2023a/msblks/measurement-and-testbenches.html
و صفحهٔ Analysis and Optimization (تحلیل و بهینه‌سازی
داده و موج سیگنال مختلط و توابع clockJitterMeasure و
lockTimeMeasure و lowpassResample و interpExtrap و
laplace2sos و ac0Reader و tr0Reader و sw0Reader) در
https://www.Mathworks.Com/help/msblks/analysis-and-optimization-using-matlab.html?s_tid=CRUX_lftnav
و صفحهٔ Simscape Automation Using Command Line
Interface (اشیای cktconfig و توابع cktoperpoint و
cktssmodel و cktzpk و ssc2cw و circuitWizard) در
https://www.mathworks.com/help/msblks/ug/simscape-automation-using-command-line-interface.html
و صفحهٔ optimizeDesign (کلاس msbOptimizer) در
https://in.mathworks.com/help/msblks/ref/msboptimizer.optimizedesign.html
و نمایهٔ Mixed-Signal Blockset در
https://in.mathworks.com/help/msblks/index.html?s_tid=CRUX_lftnav
سبد فازینگ گام ۸۳۸ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۳۸ ماند. هیچ موج یا
طیفی سنجیده نشد، هیچ PLL یا ADC یا DAC شبیه‌سازی
نگردید، هیچ دادهٔ Cadence یا HSpice خوانده نشد و هیچ
جلسهٔ MSA ساخته یا به‌روز نگردید و هیچ موفقیتی جعل
نشد: Launched و Connected همیشه صفرند. هستهٔ واقعی
رجیستری سازگاری درحافظه است: نشاندن‌ها واقعاً در آن
ذخیره می‌شوند (Stored یک و NumCompatSettings شمار
همان جفت بُعد و TotalNumModels جمع NumModels اصلی و
آن شمار) و نام‌های تازه واقعاً روی ورودی حساب
می‌شوند (JitterRatio و JitterPercent و LockTime و
Nyquist و CutoffRatio و ExtrapolatedValue و
OmegaSquared و شمارهای طول نام و رکورد از خود داده)،
با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۳۸ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه نتیجهٔ سنجش مستند و Launched صفر ماند و سنجاق
ماند. D2 نیمه‌بسته: phaseNoiseMeasure میدان
HasPhaseNoiseProfile صفرِ صادقانه و شمار واقعیِ
ورودی NumSamples و نشاندن سازگاری را دارد؛ پروفایل
نویز فاز موج یا طیفی سنجیده نمی‌شود و Launched صفر
ماند و سنجاق ماند. D3 نیمه‌بسته: phaseNoiseToJitter
میدان HasJitterResult صفرِ صادقانه و شمار واقعیِ
ورودی NumFrequencyPoints و نشاندن سازگاری را دارد؛
جیتر RMS از دادهٔ نویز فاز برگردانده نمی‌شود و
Connected صفر ماند و سنجاق ماند. D4 نیمه‌بسته:
inldnl میدان HasInlDnlResult صفرِ صادقانه و شمار
واقعیِ ورودی NumCodes و نشاندن سازگاری را دارد؛
نالینیرهای INL و DNL مبدلی سنجیده نمی‌شود و
Connected صفر ماند و سنجاق ماند. D5 نیمه‌بسته:
calibrateADC و calibrateDAC میدان‌های
HasAdcCalibration و HasDacCalibration صفرِ صادقانه و
شمار واقعیِ ورودی NumSamples و نشاندن سازگاری را
دارند؛ خطای آفست و گینی برداشته یا جبران نمی‌شود و
Connected صفر ماند و سنجاق ماند. D6 نیمه‌بسته: سه
تابع timeDomainSignal2* میدان HasTimingResult صفرِ
صادقانه و شمار واقعیِ ورودی NumSamples و نشاندن
سازگاری را دارند؛ زمان خیزش و افت و چرخهٔ کاری موجی
سنجیده نمی‌شود و Connected صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ توابع مستند
بردار موج یا طیف و گزینهٔ نام-مقدار نمی‌گیرند و
Launched صفر ماند و سنجاق ماند. D8 نیمه‌بسته: هشت
نام سادهٔ مستند ساخته شد و نشاننده‌های تازه واقعاً در
رجیستری سازگاری می‌نشینند و روی داده حساب می‌شوند؛
نه نام مستند دیگر (tr0Reader و sw0Reader و
msbOptimizer و cktconfig و cktoperpoint و cktssmodel
و cktzpk و ssc2cw و circuitWizard) در ماندهٔ
برچسب‌خورده ماندند و ساخته نشدند و هیچ شبیه‌سازی
واقعی‌ای انجام نمی‌شود و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (adeinfo2msa فقط نام
نشست و شمار رکورد می‌گیرد و دادهٔ Cadence خوانده
نمی‌شود و جلسه‌ای ساخته نمی‌شود؛ msaSessionUpdate
فقط نام جلسه و شمار به‌روزرسانی می‌گیرد و جلسه‌ای
به‌روز نمی‌شود؛ clockJitterMeasure فقط دوره و جیتر
می‌گیرد و JitterRatio نسبت آن‌هاست و موجی سنجیده
نمی‌شود؛ lockTimeMeasure فقط ثابت زمانی و نسبت خطا
می‌گیرد و LockTime فرم بستهٔ ثابت زمانی در لگاریتم
نسبت خطاست و PLL قفل نمی‌شود؛ lowpassResample فقط
نرخ نمونه و فرکانس قطع می‌گیرد و Nyquist نصف نرخ
نمونه و CutoffRatio نسبت قطع به نرخ است و موجی
بازنمونه نمی‌شود؛ interpExtrap فقط نقطه و شیب
می‌گیرد و ExtrapolatedValue حاصل‌ضرب آن‌هاست از
مبدأ و درون‌یابی‌ای انجام نمی‌شود؛ laplace2sos فقط
فرکانس قطب و میرایی می‌گیرد و OmegaSquared مربع
فرکانس زاویه‌ای است و بخش مرتبهٔ دومی ساخته
نمی‌شود؛ ac0Reader فقط نام فایل و شمار نقطه می‌گیرد
و فایلی خوانده نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasPhaseNoiseProfile و
NumSamples و HasJitterResult و NumFrequencyPoints و
HasInlDnlResult و NumCodes و HasAdcCalibration و
HasDacCalibration و HasTimingResult و
SessionNameLength و NumRecords و HasAdeData و
SessionCreated و NumUpdates و HasSession و Period و
Jitter و JitterRatio و JitterPercent و HasWaveform و
TimeConstant و ErrorRatio و LockTime و HasPll و
SampleRate و Cutoff و Nyquist و CutoffRatio و
Resampled و X و Slope و ExtrapolatedValue و
PoleFrequency و DampingRatio و OmegaSquared و
HasSos و FileNameLength و NumPoints و FileRead و
HasSpectrum و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛
هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz838 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۳۸ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۰٬۸۴۰ عنصر، ناهمخوانی ۰، سه بذر ۸۴۱
و ۱۸۴۱ و ۲۸۴۱، در برابر مرجع تحلیلی مستقل سبد گام
۸۳۸ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۳۸: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat841: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، پروفایل نویز فاز، تبدیل جیتر،
INL و DNL، کالیبراسیون، سنجش‌های زمانی، نحو موج و
نام-مقدار، مانده و مرز موتور) و test_fuzz838: ۱۳
تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز
و ۱۶ سنجاق.
