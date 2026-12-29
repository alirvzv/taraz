# گام ۹۲۷ — هستهٔ Vehicle Dynamics Blockset (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صف‌های پیشین زیر آستانه‌اند و دوباره ساخته
نشدند: Simulink Design Optimization چهار، Motor Control
صفر، GPU Coder هشت بی‌مانده، Simulink Check یک،
Simulink Test هفت، Vision HDL چهار، Wireless HDL دو و
MATLAB Coder سه نام سادهٔ مستند غایب. نامزدهای تازهٔ
پیشنهادی نیز به ترتیب بازشمرده شدند و یازده نامزد
کنار رفتند: Simulink Real-Time هسته‌اش در گام ۷۹۸
ساخته شده است؛ Simulink Desktop Real-Time هشت نام
سادهٔ مستند دارد که stop و wait حاضر و شش نام
sldrtkernel و rtwho و sldrtconfigset و createTimer و
loadExecutable و loadDriver غایب است، پس زیر آستانهٔ
هشت است؛ و Simulink PLC Coder (گام ۷۹۴)، Simulink
Report Generator (گام ۸۷۹)، Simulink Requirements
(گام ۸۱۰)، Simulink Coverage (گام ۷۳۴)، Simulink
Control Design (گام ۷۵۴)، Simulink Design Verifier
(گام ۷۹۰)، Simulink Coder (گام ۸۷۵)، Stateflow
(گام ۶۶۶) و Simulink 3D Animation (گام ۷۵۸) همگی
پیش‌تر به‌عنوان هسته ساخته شده‌اند. نامزد بعدی،
Vehicle Dynamics Blockset، هرگز به‌عنوان هسته ساخته
نشده بود (در گام‌های ۸۴۲ و ۸۹۵ با شمارش‌های کوچک‌تر
رد شده بود) و بازشماری نام‌های سادهٔ مستند آن در
صفحه‌های رسمی MathWorks — تعلیق K و C، داده و مدل
تایر، سناریوی سه‌بعدی و Virtual Vehicle Composer —
بیست‌وپنج نام داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۰۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): یازده نام غایب و چهارده نام از پیش حاضر
بودند (downsample و filter و mean و median و plot و
split و struct و table و diff و disp و export و get
و set و fit)، پس از آستانهٔ هشت گذشت و برداشت پیشین
«کم‌نام ساده» با این بازشماری روش‌ها اصلاح شد. این
گام هشت نام هسته را می‌سازد و سه نام مستند دیگر غایب
و در مانده است و ساخته نشد: ASim3dActor و
ReadSimulation3DMessage و Sim3dRelease. قرارداد هر نام
از مستندات رسمی MathWorks خوانده شد: kncSuspension
سرویس پردازش دادهٔ تعلیق سینماتیک و انطباق (K و C)
می‌سازد؛ tireData دادهٔ اندازه‌گیری تایر را وارد و
نگه می‌دارد؛ coordinateTransform روی کانال‌های دادهٔ
تایر تبدیل مختصات انجام می‌دهد؛ crop داده را از شیء
tireData حذف می‌کند؛ tireModel ابرکلاسی برای کار با
زیرکلاس‌های نوع مدل تایر است؛ compute روی کانال‌های
دادهٔ تایر محاسبهٔ مدل انجام می‌دهد؛ convert مدل
تایر را به نوع مدل تایر دیگری تبدیل می‌کند؛ و
virtualVehicleComposer برنامهٔ پیکربندی و ساخت و
تحلیل خودروی مجازی را باز می‌کند. موتور واقعی نیست:
هیچ سرویس یا داده یا مدل تایری ساخته یا وارد یا
تبدیل یا حذف نمی‌شود، هیچ محاسبهٔ مدلی انجام نمی‌شود
و هیچ برنامه‌ای باز نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: مانده‌های همین
خانواده (سه نام بالا) برای نیمهٔ بعدی؛ و نامزدهای
ردشدهٔ این گام با شمارشان ثبت‌اند تا بازشماری روش‌ها
در آینده اصلاحشان کند: Simulink Desktop Real-Time با
شش نام سادهٔ غایب نزدیک‌ترین به آستانه است و ده
نامزد پیشنهادی دیگر هسته‌شان پیش‌تر ساخته شده است.

فازینگ سه‌بذری (بذرهای ۹۲۷ و ۱۹۲۷ و ۲۹۲۷) در برابر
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

kncSuspension، tireData، coordinateTransform، crop، tireModel، compute، convert، virtualVehicleComposer.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۳): ASim3dActor و ReadSimulation3DMessage و Sim3dRelease.
از پیش حاضر (۱۴): downsample و filter و mean و median و plot و split و struct و table و diff و disp و export و get و set و fit.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

kncSuspensions و tireDatas و coordinateTransforms و crops و tireModels و computes و converts و virtualVehicleComposers و kncSuspensionn و tireDataa و computee و convertt؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ سرویس یا داده یا
  مدل مستند برنمی‌گردد و Launched صفر است.
- D2: kncSuspension فقط در رجیستری می‌نشیند و هیچ
  سرویس پردازش دادهٔ تعلیق K و C ساخته نمی‌شود؛
  Launched صفر است.
- D3: tireData و coordinateTransform و crop فقط در
  رجیستری می‌نشینند و هیچ دادهٔ تایری وارد یا تبدیل
  مختصات یا حذف نمی‌شود؛ Launched صفر است.
- D4: tireModel فقط در رجیستری می‌نشیند و هیچ شیء
  ابرکلاس مدل تایر ساخته نمی‌شود؛ Connected صفر است.
- D5: compute فقط در رجیستری می‌نشیند و هیچ محاسبهٔ
  مدلی روی کانال‌های دادهٔ تایر انجام نمی‌شود؛
  Connected صفر است.
- D6: convert فقط در رجیستری می‌نشیند و هیچ مدل
  تایری به نوع دیگری تبدیل نمی‌شود؛ Launched صفر است.
- D7: virtualVehicleComposer فقط در رجیستری می‌نشیند
  و هیچ برنامهٔ خودروی مجازی باز نمی‌شود؛ توابع مستند
  شیء و فایل و دادهٔ اندازه‌گیری می‌گیرند، نه دو بُعد
  تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): سه نام مستند مانده ساخته
  نشدند و هیچ موتور دینامیک خودروی واقعی در کار نیست؛
  Launched صفر است و صادقانه غایب‌اند.
