# گام ۹۸۷ — هستهٔ QUBO از MATLAB Support Package for Quantum Computing (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای کم‌نام‌غایب این گام صادقانه سنجیده و رد
شدند: MATLAB Support Package for Ryze Tello Drones
با بیست‌ودو نام سادهٔ مستند و تنها سه نام غایب (ryze
و ryzelist و ryzesetup)؛ Simulink Coder Support
Package for BBC micro:bit با نوزده نام سادهٔ مستند و
تنها دو نام غایب (microbit و clearLED)؛ و MATLAB
Web App Server با دوازده نام مستند خط‌تیره‌دار
(webapps-*) و صفر نام سادهٔ قابل ثبت (شمارش گام
۹۸۳؛ غیبت هر پنج نام غایبشان در این گام دوباره در
برابر mr.BUILTINS راستی‌آزمایی شد و همچنان غایب‌اند).
خانواده‌های هسته‌شده در notes/fuzz/ و notes/compat/
و PHASES-fa.md نیز بررسی شدند تا تکرار نشود؛ هیچ
نشانی از qubo و quantum در آن‌ها نیست. پس خانوادهٔ
تازه‌ای از مستندات رسمی MathWorks برگزیده شد: دستهٔ
Quadratic Unconstrained Binary Optimization (QUBO)
از MATLAB Support Package for Quantum Computing
(بهینه‌سازی دودویی درجه‌دو بی‌قید، مرتبط با آنیلینگ
کوانتومی) که هرگز به‌عنوان هسته ساخته نشده بود؛
بازشماری صفحهٔ مرجع رسمی آن چهارده نام سادهٔ مستند
یکتا داد: شیءها شش نام (qubo و quboResult و
tabuSearch و tabuSearchResult و qaoa و qaoaResult)
و تابع‌ها هشت نام (evaluateObjective و solve و
maxcut2qubo و knapsack2qubo و tsp2qubo و
qubo2ising و quboResult2knapsack و
quboResult2tsp)؛ در مجموع چهارده نام یکتا، و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۷۱۳۸ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): دوازده نام غایب
و دو نام از پیش حاضر (qaoa و solve) بود، پس از
آستانهٔ هشت گذشت. این گام هشت نام غایب نخست را
می‌سازد و چهار نام سادهٔ مستند غایب دیگر صادقانه
مانده و ساخته‌نشده می‌مانند (فهرست زیر)؛ نام‌های
حاضر ساخته نشدند. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: qubo مسئلهٔ بهینه‌سازی دودویی
درجه‌دو بی‌قید است؛ quboResult نتیجهٔ حل مسئلهٔ
QUBO است؛ tabuSearch الگوریتم جست‌وجوی تابو برای حل
QUBO است؛ tabuSearchResult نتیجهٔ حل با الگوریتم
جست‌وجوی تابو است؛ qaoaResult نتیجهٔ حل مسئلهٔ QUBO
با QAOA است؛ evaluateObjective تابع هدف QUBO را
ارزیابی می‌کند؛ maxcut2qubo مسئلهٔ برش بیشینه را به
QUBO تبدیل می‌کند؛ knapsack2qubo مسئلهٔ کوله‌پشتی
را به QUBO تبدیل می‌کند.
موتور واقعی نیست: هیچ مسئلهٔ QUBO ساخته یا حل
نمی‌شود، هیچ جست‌وجوی تابو یا QAOA اجرا نمی‌شود و
هیچ تبدیلی انجام نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درون‌حافظه‌ای است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored
یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند،
با Simulated یک. این مرز در D1 تا D8 ثبت است.
سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده چهار
نام سادهٔ مستند غایب مانده است (فهرست زیر) و
نامزدهای ردشدهٔ این گام با شمارش ثبت‌اند تا
بازشماری روش‌ها در آینده اصلاحشان کند: Ryze Tello
با سه نام غایب و BBC micro:bit با دو نام غایب و
MATLAB Web App Server با صفر نام ساده.

فازینگ سه‌بذری (بذرهای ۹۸۷ و ۱۹۸۷ و ۲۹۸۷) در
اسکریپت fuzz/fuzz987.py در برابر مرجع مستقل اجرا
شد: در هر کیس جفت‌بُعد تازه و بُعد دوم تصادفی ساخته
شد و هر هشت نام با کد نوع و بُعدها و TotalParams و
چک‌سام و شمارهای رجیستری سنجیده شد؛ مرجع فرم بستهٔ
مستقل پایتون خالص است و ماژول ext را وارد نمی‌کند.
نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد.

## نام‌های افزوده (۸)

qubo, quboResult, tabuSearch, tabuSearchResult, qaoaResult, evaluateObjective, maxcut2qubo, knapsack2qubo.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۴): tsp2qubo و qubo2ising و quboResult2knapsack و quboResult2tsp.
از پیش حاضر (۲): qaoa و solve؛ ساخته نشدند.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در بررسی)

qubos و quboResults و tabuSearchs و tabuSearchResults و qaoaResults و evaluateObjectives و maxcut2qubos و knapsack2qubos و qubox و quboResultx و tabuSearchx و tabuSearchResultx؛ غیبتشان در بررسی این گام پین شد.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مسئلهٔ QUBO مستند ساخته نمی‌شود و Connected صفر است.
- D2: quboResult فقط در رجیستری می‌نشیند و هیچ مسئلهٔ QUBO حل نمی‌شود؛ Connected صفر است.
- D3: tabuSearch فقط در رجیستری می‌نشیند و هیچ جست‌وجوی تابو اجرا نمی‌شود؛ Connected صفر است.
- D4: tabuSearchResult فقط در رجیستری می‌نشیند و هیچ حلی انجام نمی‌شود؛ Connected صفر است.
- D5: qaoaResult فقط در رجیستری می‌نشیند و هیچ QAOA اجرا نمی‌شود؛ Launched صفر است.
- D6: evaluateObjective فقط در رجیستری می‌نشیند و هیچ تابع هدفی ارزیابی نمی‌شود؛ توابع مستند شیء مسئله و بردار دودویی می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D7: maxcut2qubo فقط در رجیستری می‌نشیند و هیچ تبدیلی انجام نمی‌شود؛ Launched صفر است.
- D8: (مرز واقعی موتور): knapsack2qubo فقط در رجیستری می‌نشیند و هیچ تبدیلی انجام نمی‌شود، چهار نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و هیچ موتور کوانتومی یا آنیلینگی واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
