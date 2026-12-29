# گام ۸۴۷ — هستهٔ DSP System Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صفرذکر صادقانه سنجیده و رد شدند: DSP HDL
Toolbox در PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما
API آن dsphdl.* نقطه‌دار و بقیه بلاک سیمولینک است؛
Wireless HDL Toolbox صفر بار آمده، اما بلاک سیمولینک
است و نام سادهٔ مستند ندارد؛ Statistics and Machine
Learning Toolbox و Image Processing Toolbox و
Optimization Toolbox صفر بار آمده‌اند، اما هسته‌شان از
پیش حاضر است (fitlm و imread و linprog و مانندشان) و
ماندهٔ غایبشان هستهٔ تازه نیست؛ Signal Processing
Toolbox صفر بار آمده، اما ماندهٔ مستندش در گام ۶۱۸
ساخته شد و fft و filter و fir1 حاضرند؛ GPU Coder صفر
بار آمده، اما API آن gpucoder.* نقطه‌دار و تنها دو نام
ساده دارد؛ Simulink Coder صفر بار آمده، اما تنها
یازده نام سادهٔ مستند غایب دارد و slbuild حاضر است؛
Trading Toolbox صفر بار آمده، اما نام‌های هسته‌اش
ماندهٔ D8 گام ۸۱۴ Datafeed هستند؛ Spreadsheet Link
صفر بار آمده، اما به Excel و COM وابسته است؛ Simulink
Desktop Real-Time صفر بار آمده، اما تنها هفت نام سادهٔ
مستند دارد؛ Filter Design HDL Coder صفر بار آمده، اما
تنها نام سادهٔ مستندش generatehdl است؛ Model-Based
Calibration Toolbox صفر بار آمده، اما کلاس‌هایش
mbcmodel.* و mbcdoe.* نقطه‌دارند؛ Partial Differential
Equation Toolbox صفر بار آمده، اما هسته‌اش در گام ۶۲۲
ساخته شد و createpde حاضر است؛ و Phased Array System
Toolbox صفر بار آمده، اما نام‌های هسته‌اش چون steervec
از پیش حاضرند. در برابر، DSP System Toolbox در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز به‌عنوان
هسته ساخته نشده بود؛ رد پیشین آن در گام‌های ۷۴۶ و ۸۳۸
بر کلاس‌های dsp.* نقطه‌دار بود، اما بازشماری فهرست
رسمی توابع MathWorks بیست‌وچهار نام سادهٔ مستند طراحی
فیلتر داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۵۸۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): هر بیست‌وچهار نام غایب بود. این گام هشت نام
هسته را می‌سازد و شانزده نام مستند دیگر غایب و در
مانده‌اند و ساخته نشدند: designoptions و
validstructures و setspecs و designFracDelayFIR و
fircband و fireqint و firlpnorm و firpr2chfb و
iirlpnorm و designHighpassFIR و designBandpassFIR و
designBandstopFIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
fdesign شیء مشخصات طراحی فیلتر می‌سازد و designmethods
روش‌های طراحی از شیء مشخصات را برمی‌گرداند و
designopts آرگومان‌های معتبر شیء مشخصات و روش را نشان
می‌دهد؛ firceqrip فیلتر FIR هم‌موج مقید و firgr فیلتر
FIR پارکس‌مک‌کلن طراحی می‌کند؛ designMultirateFIR
فیلتر FIR چندنرخی و designLowpassFIR و
designLowpassIIR فیلتر پایین‌گذر FIR و IIR طراحی و
پیاده می‌کنند. موتور واقعی نیست: هیچ فیلتری طراحی
نمی‌شود، هیچ ضریبی محاسبه نمی‌شود، هیچ شیء سیستمی
dsp.* ساخته نمی‌شود و Launched و Connected همیشه
صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و
رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و NumModels
شمار رکوردهای همان جفت بُعد و NumType شمار همان نوع
برای آن جفت) و TotalParams و Checksum از ورودی‌ها با
فرم بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز
در D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py
در mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

منابع رسمی MathWorks: فهرست توابع DSP System Toolbox
(روش‌های fdesign و designmethods و designoptions و
designopts و validstructures و setspecs و توابع
designFracDelayFIR و designMultirateFIR و fircband و
firceqrip و fireqint و firgr و firlpnorm و firpr2chfb و
iirlpnorm) در
https://UK.mathworks.com/help/releases/R2023a/dsp/referencelist.html?type=function
و صفحهٔ طراحی فیلتر (fdesign و خانوادهٔ
designLowpassFIR و designHighpassFIR و
designBandpassFIR و designBandstopFIR و
designLowpassIIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder)
در
https://www.mathworks.com/help/releases/R2023b/dsp/filter-design.html?s_tid=CRUX_topnav
و صفحهٔ designMultirateFIR (طراحی فیلتر FIR چندنرخی و
پرچم SystemObject) در
https://UK.mathworks.com/help/dsp/ref/designmultiratefir.html

فازینگ سه‌بذری (بذرهای ۸۴۷ و ۱۸۴۷ و ۲۸۴۷) در برابر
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

fdesign، designmethods، designopts، firceqrip، firgr،
designMultirateFIR، designLowpassFIR،
designLowpassIIR.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

fdesigns و designmethod و designopt و firceqrips و
firgrs و designMultirateFIRs و designLowpassFIRs و
designLowpassIIRs و Fdesign و Designmethods و Firgr و
Firceqrip؛ غیبتشان در تست نگهبان پین شده است.
نام‌های مستند ساخته‌نشده (شانزده نام designoptions و
validstructures و setspecs و designFracDelayFIR و
fircband و fireqint و firlpnorm و firpr2chfb و
iirlpnorm و designHighpassFIR و designBandpassFIR و
designBandstopFIR و designHighpassIIR و
designBandpassIIR و designBandstopIIR و filterBuilder)
در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء مشخصات یا
  ضرایب فیلتر مستند برنمی‌گردد و Launched صفر است.
- D2: fdesign فقط در رجیستری می‌نشیند و شیء مشخصات
  طراحی فیلتری ساخته نمی‌شود؛ Launched صفر است.
- D3: designmethods و designopts فقط در رجیستری
  می‌نشینند و روش یا گزینهٔ واقعی‌ای برگردانده
  نمی‌شود؛ Connected صفر است.
- D4: firceqrip و firgr فقط در رجیستری می‌نشینند و
  فیلتر FIR طراحی و ضریبی محاسبه نمی‌شود؛ Connected
  صفر است.
- D5: designMultirateFIR فقط در رجیستری می‌نشیند و
  فیلتر چندنرخی‌ای طراحی نمی‌شود؛ Connected صفر است.
- D6: designLowpassFIR و designLowpassIIR فقط در
  رجیستری می‌نشینند و فیلتر پایین‌گذر FIR یا IIR
  طراحی و پیاده نمی‌شود؛ Connected صفر است.
- D7: توابع مستند نوع پاسخ و مرتبه و بسامد و موج
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): شانزده نام مستند
  designoptions و validstructures و setspecs و
  designFracDelayFIR و fircband و fireqint و
  firlpnorm و firpr2chfb و iirlpnorm و
  designHighpassFIR و designBandpassFIR و
  designBandstopFIR و designHighpassIIR و
  designBandpassIIR و designBandstopIIR و
  filterBuilder ساخته نشدند و کلاس‌های dsp.* نیز
  ساخته نشدند و هیچ فیلتر یا شیء سیستمی واقعی‌ای
  شبیه‌سازی نمی‌شود؛ Launched صفر است و هیچ‌یک
  شبیه‌سازی نشدند و صادقانه غایب‌اند.
