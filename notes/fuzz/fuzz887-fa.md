# گام ۸۸۷ — هستهٔ Phased Array System Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای ماندهٔ فهرست fuzz883 به ترتیب سنجیده شدند و
چهار نامزد نخست صادقانه رد شدند: Apple iOS Sensors
دوازده نام سادهٔ مستند رسمی دارد (mobiledev و
mobiledevlist و accellog و angvellog و magfieldlog و
orientlog و poslog و discardlogs و readMobileSensorData
و readAudio و camera و snapshot) که هر دوازده از پیش
حاضرند، پس شمار غایبش صفر است؛ Trading Toolbox از
R2021a در Datafeed Toolbox ادغام شده و بخشی از آن به
File Exchange رفته است و دیگر جعبه‌ابزار مستقل جاری
نیست (از بیست نام بررسی‌شده چهار نام createOrder و
getdata و realtime و cqg حاضر و شانزده نام غایب بود،
اما محصول مستقلی برای ساخت هسته نیست)؛ OPC Toolbox
اکنون زیر Industrial Communication Toolbox است و از
سی‌ونه نام سادهٔ مستند بررسی‌شده سی‌وهفت نام حاضر و
تنها دو نام opcDataAccessExplorer و opctool غایب است،
پس شمار غایبش دو است؛ و Simulink Desktop Real-Time
هشت نام سادهٔ مستند بررسی‌شده دارد که دو نام stop و
wait حاضر و شش نام sldrtkernel و rtwho و
sldrtconfigset و createTimer و loadExecutable و
loadDriver غایب است، پس شمار غایبش شش و زیر آستانهٔ
شانزده است. نامزد بعدی، Phased Array System Toolbox،
در PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید.
بازشماری نام‌های سادهٔ مستند رسمی MathWorks در
رده‌های آنتن و میکروفون، تابع ابهام و حرکت و دستگاه
مختصات سی‌وپنج نام داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۷۴۰ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): شانزده نام غایب بودند و نوزده نام
از پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و
هشت نام مستند دیگر غایب و در مانده است و ساخته نشد:
stokes و rotpat و polellip و polratio و polloss و
polsignature و local2globalcoord و
global2localcoord. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: ambgfun اندازهٔ تابع ابهام و
ابهام متقاطع نرمال‌شده را می‌دهد؛ pambgfun اندازهٔ
تابع ابهام تناوبی نرمال‌شدهٔ یک دورهٔ سیگنال تناوبی
را می‌دهد؛ azel2uvpat الگوی تابش را از فرم
آزیموت/ارتفاع به فرم u/v می‌برد؛ uv2azelpat الگوی
تابش را از فرم u/v به فرم آزیموت/ارتفاع می‌برد؛
azelcut2pat الگوی پاسخ سه‌بعدی را از برش‌های آزیموت
و ارتفاع می‌سازد؛ circpol2pol نمایش مؤلفهٔ دایره‌ای
میدان را به نمایش خطی می‌برد؛ pol2circpol نمایش
مؤلفهٔ خطی میدان را به نمایش دایره‌ای می‌برد؛ و
dopsteeringvec بردار هدایت زمانی داپلر را می‌دهد.
موتور واقعی نیست: هیچ سیگنال یا الگوی تابش یا میدان
قطبیده‌ای پردازش نمی‌شود، هیچ بردار هدایتی محاسبه
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 ثبت است. سیم‌کشی با glob خودکار
ext_*.py در mr.py است؛ mr.py دست نخورد و وابستگی
تازه‌ای افزوده نشد.

منابع رسمی MathWorks: ردهٔ آنتن و میکروفون و
مبدل سونار در
https://www.mathworks.com/help/releases/R2023a/phased/antenna-and-microphone-elements.html
و تابع ابهام در
https://www.mathworks.com/help/phased/ambiguity-function.html?s_tid=CRUX_lftnav
و ambgfun در
https://in.mathworks.com/help/phased/ref/ambgfun.html
و pambgfun در
https://au.mathworks.com/help/phased/ref/pambgfun.html
و dopsteeringvec در
https://www.mathworks.com/help/releases/r2026a/phased/ref/dopsteeringvec.html
و azel2uvpat در
https://www.mathworks.com/help/releases/r2026a/phased/ref/azel2uvpat.html
و stokes در
https://wwW.mathworks.com/help/phased/ref/stokes.html
و local2globalcoord در
https://se.mathworks.com/help/phased/ref/local2globalcoord.html
و ادغام Trading Toolbox در Datafeed Toolbox در
https://www.mathworks.com/help/releases/R2021a/relnotes/installation-and-licensing.html
و فهرست توابع Industrial Communication Toolbox در
https://www.Mathworks.com/help/icomm/referencelist.html?type=function&s_tid=CRUX_topnav
و آماده‌سازی مدل Simulink Desktop Real-Time در
https://au.mathworks.com/help/sldrt/model-preparation-for-real-time-execution.html

فازینگ سه‌بذری (بذرهای ۸۸۷ و ۱۸۸۷ و ۲۸۸۷) در برابر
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

ambgfun، pambgfun، azel2uvpat، uv2azelpat،
azelcut2pat، circpol2pol، pol2circpol،
dopsteeringvec.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۸): stokes و rotpat و polellip و
polratio و polloss و polsignature و
local2globalcoord و global2localcoord.
از پیش حاضر (۱۹): uv2azel و azel2uv و phitheta2azel و
azel2phitheta و uv2phitheta و phitheta2uv و
bw2rangeres و rangeres2bw و rotx و roty و rotz و
cart2sphvec و sph2cartvec و azelaxes و dop2speed و
speed2dop و radialspeed و range2time و time2range.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

ambgfuns و pambgfuns و azel2uvpats و uv2azelpats و
azelcut2pats و circpol2pols و pol2circpols و
dopsteeringvecs و Ambgfun و Pambgfun و Azel2uvpat و
Dopsteeringvec؛ غیبتشان در تست نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ اندازهٔ تابع
  ابهام یا الگوی تابش یا بردار هدایت مستند برنمی‌گردد
  و Launched صفر است.
- D2: ambgfun و pambgfun فقط در رجیستری می‌نشینند و
  تابع ابهامی محاسبه نمی‌شود؛ Launched صفر است.
- D3: azel2uvpat و uv2azelpat فقط در رجیستری
  می‌نشینند و الگوی تابشی تبدیل نمی‌شود؛ Connected
  صفر است.
- D4: azelcut2pat فقط در رجیستری می‌نشیند و الگوی
  سه‌بعدی از برش‌ها ساخته نمی‌شود؛ Connected صفر است.
- D5: circpol2pol و pol2circpol فقط در رجیستری
  می‌نشینند و نمایش میدان قطبیده‌ای تبدیل نمی‌شود؛
  Connected صفر است.
- D6: dopsteeringvec فقط در رجیستری می‌نشیند و بردار
  هدایت داپلری محاسبه نمی‌شود؛ Connected صفر است.
- D7: توابع مستند سیگنال یا الگوی تابش یا میدان
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): هشت نام مستند stokes و
  rotpat و polellip و polratio و polloss و
  polsignature و local2globalcoord و
  global2localcoord ساخته نشدند و هیچ پردازش آرایه‌ای
  شبیه‌سازی نمی‌شود؛ Launched صفر است و صادقانه
  غایب‌اند.
