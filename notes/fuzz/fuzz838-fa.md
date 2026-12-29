# گام ۸۳۸ — هستهٔ Mixed-Signal Blockset (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صفرذکر صادقانه رد شدند: Partial Differential
Equation Toolbox در PHASES-fa.md و DOCS-fa.md صفر بار
آمده، اما هسته‌اش در گام ۶۲۲ ساخته شد و createpde و
generateMesh و solvepde حاضرند؛ Phased Array System
Toolbox صفر بار آمده، اما نام‌های هسته‌اش چون steervec
و sensorcov و rangeangle از پیش حاضرند؛ Signal
Processing Toolbox صفر بار آمده، اما fft و filter و
fir1 حاضرند؛ DSP System Toolbox صفر بار آمده، اما
کلاس‌های هسته‌اش dsp.* نقطه‌دارند؛ GPU Coder صفر بار
آمده، اما API آن gpucoder.* نقطه‌دار است؛ Simulink
Coder صفر بار آمده، اما slbuild و rtwrebuild حاضرند؛
Model-Based Calibration Toolbox صفر بار آمده، اما
کلاس‌هایش mbcmodel.* و mbcdoe.* نقطه‌دارند و نام‌های
ساده‌اش روش‌های شیءند؛ و Simscape Multibody صفر بار
آمده، اما تنها دو نام سادهٔ مستند وارداتی دارد
(smimport و smexportonshape) و به هشت نمی‌رسد. در
برابر، Mixed-Signal Blockset در هر دو فایل صفر بار
آمده و هرگز ساخته نشده بود. از مستندات رسمی MathWorks
بیست‌وپنج نام سادهٔ مستند شمرده و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۵۵۳ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): هر بیست‌وپنج نام غایب بود. این گام
هشت تابع سنجش و کالیبراسیون هسته را می‌سازد و هفده
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
adeinfo2msa و msaSessionUpdate و clockJitterMeasure و
lockTimeMeasure و lowpassResample و interpExtrap و
laplace2sos و ac0Reader و tr0Reader و sw0Reader و
msbOptimizer و cktconfig و cktoperpoint و cktssmodel
و cktzpk و ssc2cw و circuitWizard. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: phaseNoiseMeasure
پروفایل نویز فاز سیگنال زمان یا فرکانس را می‌سنجد و
phaseNoiseToJitter از دادهٔ نویز فاز جیتر RMS فاز را
برمی‌گرداند؛ inldnl نالینیرهای INL و DNL مبدل داده را
می‌سنجد؛ calibrateADC خطای آفست و گین خروجی ADC را
برمی‌دارد و calibrateDAC ورودی DAC را برای همان
خطاها جبران می‌کند؛ و سه تابع timeDomainSignal2*
زمان خیزش و زمان افت و چرخهٔ کاری سیگنال حوزهٔ زمان
را می‌سنجند. موتور واقعی نیست: هیچ موج یا طیفی سنجیده
نمی‌شود، هیچ PLL یا ADC یا DAC شبیه‌سازی نمی‌شود، هیچ
دادهٔ Cadence یا HSpice خوانده نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با
glob خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ Measurements and
Testbenches (توابع phaseNoiseMeasure و
phaseNoiseToJitter و inldnl و calibrateADC و
calibrateDAC و سه تابع timeDomainSignal2* و
adeinfo2msa و msaSessionUpdate) در
https://se.mathworks.com/help/releases/R2023a/msblks/measurement-and-testbenches.html
و صفحهٔ Analysis and Optimization (تحلیل و بهینه‌سازی
داده و موج سیگنال مختلط) در
https://www.Mathworks.Com/help/msblks/analysis-and-optimization-using-matlab.html?s_tid=CRUX_lftnav
و صفحهٔ Simscape Automation Using Command Line
Interface (اشیای cktconfig و توابع cktoperpoint و
cktssmodel و cktzpk و ssc2cw و circuitWizard) در
https://www.mathworks.com/help/msblks/ug/simscape-automation-using-command-line-interface.html
و صفحهٔ optimizeDesign (کلاس msbOptimizer) در
https://in.mathworks.com/help/msblks/ref/msboptimizer.optimizedesign.html
و نمایهٔ Mixed-Signal Blockset در
https://in.mathworks.com/help/msblks/index.html?s_tid=CRUX_lftnav

فازینگ سه‌بذری (بذرهای ۸۳۸ و ۱۸۳۸ و ۲۸۳۸) در برابر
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

phaseNoiseMeasure، phaseNoiseToJitter، inldnl،
calibrateADC، calibrateDAC،
timeDomainSignal2RiseTime،
timeDomainSignal2FallTime،
timeDomainSignal2DutyCycle.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

phaseNoiseMeasures و phaseNoiseToJitters و inldnls و
calibrateADCs و calibrateDACs و
timeDomainSignal2RiseTimes و
timeDomainSignal2FallTimes و
timeDomainSignal2DutyCycles و phasenoisemeasure و
PhaseNoiseMeasure و INLDNL و calibrateadc؛ غیبتشان در
تست نگهبان پین شده است. نام‌های مستند ساخته‌نشده
(هفده نام adeinfo2msa و msaSessionUpdate و
clockJitterMeasure و lockTimeMeasure و
lowpassResample و interpExtrap و laplace2sos و
ac0Reader و tr0Reader و sw0Reader و msbOptimizer و
cktconfig و cktoperpoint و cktssmodel و cktzpk و
ssc2cw و circuitWizard) در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ نتیجهٔ سنجش
  مستند برنمی‌گردد و Launched صفر است.
- D2: phaseNoiseMeasure فقط در رجیستری می‌نشیند و
  پروفایل نویز فاز موج یا طیفی سنجیده نمی‌شود؛
  Launched صفر است.
- D3: phaseNoiseToJitter فقط در رجیستری می‌نشیند و
  جیتر RMS از دادهٔ نویز فاز برگردانده نمی‌شود؛
  Connected صفر است.
- D4: inldnl فقط در رجیستری می‌نشیند و نالینیرهای
  INL و DNL مبدلی سنجیده نمی‌شود؛ Connected صفر است.
- D5: calibrateADC و calibrateDAC فقط در رجیستری
  می‌نشینند و خطای آفست و گینی برداشته یا جبران
  نمی‌شود؛ Connected صفر است.
- D6: سه تابع timeDomainSignal2* فقط در رجیستری
  می‌نشینند و زمان خیزش و افت و چرخهٔ کاری موجی
  سنجیده نمی‌شود؛ Connected صفر است.
- D7: توابع مستند بردار موج یا طیف و گزینهٔ نام-مقدار
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): هفده نام مستند adeinfo2msa و
  msaSessionUpdate و clockJitterMeasure و
  lockTimeMeasure و lowpassResample و interpExtrap و
  laplace2sos و ac0Reader و tr0Reader و sw0Reader و
  msbOptimizer و cktconfig و cktoperpoint و
  cktssmodel و cktzpk و ssc2cw و circuitWizard ساخته
  نشدند و هیچ شبیه‌سازی واقعی‌ای انجام نمی‌شود؛
  Launched صفر است و هیچ‌یک شبیه‌سازی نشدند و صادقانه
  غایب‌اند.
