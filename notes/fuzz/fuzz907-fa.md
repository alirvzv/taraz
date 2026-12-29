# گام ۹۰۷ — هستهٔ Model-Based Calibration Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای داده‌شده به ترتیب سنجیده شدند و نخستین
نامزد، Model-Based Calibration Toolbox، این بار از
آستانه گذشت: در گام ۸۹۱ چهارده نام سادهٔ مستندش
(fitlookupn و calibratepmsm و xregstatsmodel و
mbcproject و mbcrunner و نه نام روشی AddConstraint و
Augment و ConstrainedGenerate و AddFilter و
AddVariable و CopyData و AddDesign و CreateData و
CreateTestplan) هر چهارده غایب و زیر آستانهٔ شانزده
بودند، اما بازشماری نام‌های سادهٔ مستند آن در
صفحه‌های رسمی MathWorks — فهرست توابع خودروسازی،
صفحهٔ جدول‌های کالیبراسیون، نمونهٔ پیش‌پردازش موتور
القایی و صفحهٔ اپ MBC Optimization — نه نام دیگر
افزود: cage و Generate و Correlation و
ValidationRMSE و GetAllTerms و Add و
updateBreakpoints و updateConstraints و addSignal؛
پس شمار کل بیست‌وسه نام سادهٔ مستند شد و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۸۲۰ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌ودو نام غایب
بودند و یک نام، addSignal، از پیش حاضر بود، پس از
آستانهٔ شانزده گذشت و برداشت پیشین «تنها چهارده نام
ساده» با این بازشماری روش‌ها اصلاح شد؛ نوبت به SoC
Blockset با یازده نام و Spreadsheet Link با ده نام و
Simulink Design Optimization با چهار نام غایب و Motor
Control Blockset با صفر نام ساده نرسید و هرگز به‌عنوان
هسته ساخته نشده بود (cat آن در ext/ نیست). این گام
هشت نام هسته را می‌سازد و چهارده نام مستند دیگر غایب
و در مانده است و ساخته نشد: Augment و AddFilter و
AddVariable و CopyData و AddDesign و CreateData و
CreateTestplan و Generate و Correlation و
ValidationRMSE و GetAllTerms و Add و updateBreakpoints
و updateConstraints. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: fitlookupn جدول جست‌وجوی
چندبُعدی را از داده برازش می‌کند؛ calibratepmsm
جدول‌های بهینهٔ Id و Iq ماشین سنکرون آهنربای دائم را
حساب می‌کند؛ xregstatsmodel کلاس ارزیابی مدل‌ها و
حساب واریانس خطای پیش‌بینی است؛ mbcproject پروژهٔ
مدل کالیبراسیون می‌سازد؛ mbcrunner شیء اجراکنندهٔ
عملیات CAGE روی پروژهٔ قالب می‌سازد؛ cage مرورگر
CAGE را باز می‌کند؛ AddConstraint قید طراحی
می‌افزاید؛ و ConstrainedGenerate طرح فضای‌پُرکن
مقید با اندازهٔ معین تولید می‌کند. موتور واقعی نیست:
هیچ جدولی برازش یا کالیبراسیونی بهینه نمی‌شود، هیچ
پروژه یا مرورگری باز نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: فهرست توابع خودروسازی در
https://au.mathworks.com/help/releases/R2024a/overview/referencelist.html?category=automotive&s_tid=CRUX_topnav&type=function
و جدول‌های کالیبراسیون در
https://www.mathworks.com:443/help/releases/R2024a/mbc/tables.html?s_tid=CRUX_lftnav
و نمونهٔ پیش‌پردازش موتور القایی در
https://www.mathworks.com/help/mbc/mbc_gs/im-data-preprocessing.html
و اپ MBC Optimization در
https://uk.mathworks.com/help/releases/R2026b/mbc/mbccommandline/mbcoptimization-app.html

فازینگ سه‌بذری (بذرهای ۹۰۷ و ۱۹۰۷ و ۲۹۰۷) در برابر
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

fitlookupn، calibratepmsm، xregstatsmodel، mbcproject، mbcrunner، cage، AddConstraint، ConstrainedGenerate.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۴): Augment و AddFilter و AddVariable و CopyData و AddDesign و CreateData و CreateTestplan و Generate و Correlation و ValidationRMSE و GetAllTerms و Add و updateBreakpoints و updateConstraints.
از پیش حاضر (۱): addSignal.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

fitlookupns و calibratepmss و xregstatsmodels و mbcprojects و mbcrunners و cages و Fitlookupn و Calibratepmsm و Xregstatsmodel و Mbcproject و Mbcrunner و Cage؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ جدول یا مدل
  مستند برنمی‌گردد و Launched صفر است.
- D2: fitlookupn و calibratepmsm فقط در رجیستری
  می‌نشینند و جدولی برازش یا بهینه نمی‌شود؛ Launched
  صفر است.
- D3: xregstatsmodel فقط در رجیستری می‌نشیند و مدلی
  ارزیابی نمی‌شود؛ Connected صفر است.
- D4: AddConstraint و ConstrainedGenerate فقط در
  رجیستری می‌نشینند و قید یا طرحی ساخته نمی‌شود؛
  Connected صفر است.
- D5: mbcproject و mbcrunner فقط در رجیستری
  می‌نشینند و پروژه یا اجراکننده‌ای ساخته نمی‌شود؛
  Connected صفر است.
- D6: cage فقط در رجیستری می‌نشیند و مرورگر CAGE
  باز نمی‌شود؛ Launched صفر است.
- D7: توابع مستند آرگومان داده و مدل و فایل می‌گیرند،
  نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): چهارده نام مستند Augment و
  AddFilter و AddVariable و CopyData و AddDesign و
  CreateData و CreateTestplan و Generate و
  Correlation و ValidationRMSE و GetAllTerms و Add و
  updateBreakpoints و updateConstraints ساخته نشدند
  و هیچ کالیبراسیونی شبیه‌سازی نمی‌شود؛ Launched صفر
  است و صادقانه غایب‌اند.
