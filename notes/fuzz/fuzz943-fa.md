# گام ۹۴۳ — هستهٔ Simulink Design Optimization (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزد نزدیک صف، Simulink Design Optimization، هرگز
به‌عنوان هسته ساخته نشده بود؛ در گام ۹۳۹ با چهار نام
سادهٔ مستند غایب ثبت شده بود و از آستانه نمی‌گذشت.
بازشماری نام‌های سادهٔ مستند آن در صفحات رسمی MathWorks
از Simulink Design Optimization — تحلیل حساسیت و
برآورد پارامتر و طراحی کنترل در سیمولینک — روش‌های
فضای پارامتر و آزمایش را نیز داد: combine و
removeParameter و setDistribution و setValues و
createSimulator و setEstimatedValues؛ پس دوازده نام
سادهٔ مستند شد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۷۲ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): ده نام غایب و دو نام از پیش حاضر (setup و
addParameter) بود، پس از آستانهٔ هشت گذشت و برداشت
پیشین «چهار نام غایب» با این بازشماری اصلاح شد. این
گام هشت نام هسته را می‌سازد و دو نام مستند دیگر غایب
و در مانده است و ساخته نشد: createSimulator و
setEstimatedValues. بازشماری نامزدهای نزدیک دیگر:
Simulink Desktop Real-Time شش نام سادهٔ مستند غایب را
تأیید کرد (sldrtkernel و rtwho و sldrtconfigset و
createTimer و loadExecutable و loadDriver؛ stop و wait
از پیش حاضرند) و Vision HDL Toolbox از چهار به شش
نام غایب اصلاح شد (pixelcontrolstruct و
pixelcontrolsignals و getparamfromfrm2pix و
visionhdllib و visionhdlsetup و pixelcontrolbus) و هر
دو از آستانه نگذشتند. نامزدهای ردشدهٔ صف با شمار
بازشمرده‌شان: Motor Control Blockset صفر، Simulink
Check یک، Wireless HDL Toolbox دو، MATLAB Coder سه و
Simulink Desktop Real-Time و Vision HDL Toolbox هر یک
شش نام سادهٔ مستند غایب؛ نامزدهای تازهٔ پیشنهادی نیز
یا پیش‌تر هسته شده بودند (Simulink Coverage گام ۷۳۴ و
Requirements Toolbox گام ۸۱۰ و Simulink Design
Verifier گام ۷۹۰ و Database Toolbox گام ۶۵۰) یا
APIشان نقطه‌دار است (Simulink Compiler با compiler.*).
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
restore پیکربندی شبیه‌سازی و مدل را به حالت پیشین
برمی‌گرداند؛ evalRequirement نیاز طراحی را ارزیابی
می‌کند؛ prepareToDeploy آزمایش یا سناریوی شبیه‌سازی
را برای استقرار با Simulink Compiler پیکربندی می‌کند؛
updateIOData دادهٔ ورودی و خروجی آزمایش را به‌روز
می‌کند؛ combine فضاهای پارامتر تحلیل حساسیت را
ترکیب می‌کند؛ removeParameter پارامتر را از فضای
پارامتر برمی‌دارد؛ setDistribution توزیع پارامتر را
در فضای پارامتر می‌نشاند؛ و setValues مقادیر شبکه‌ای
پارامترها را در فضای شبکه‌ای می‌نشاند. موتور واقعی
نیست: هیچ مدلی بازگردانده یا شبیه‌سازی نمی‌شود، هیچ
نیازی ارزیابی نمی‌شود، هیچ استقراری پیکربندی و هیچ
داده‌ای به‌روز نمی‌شود، هیچ فضای پارامتری ترکیب یا
دستکاری نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا D8
ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: مانده‌های همین
خانواده (دو نام بالا) برای نیمهٔ بعدی؛ و نامزدهای
ردشدهٔ این گام با شمارشان ثبت‌اند تا بازشماری روش‌ها
در آینده اصلاحشان کند: Simulink Desktop Real-Time و
Vision HDL Toolbox با شش نام سادهٔ غایب نزدیک‌ترین
بی‌هسته‌ها هستند و Motor Control Blockset با صفر نام
سادهٔ مستند همچنان بی‌هسته است.

فازینگ سه‌بذری (بذرهای ۹۴۳ و ۱۹۴۳ و ۲۹۴۳) در برابر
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

restore، evalRequirement، prepareToDeploy، updateIOData، combine، removeParameter، setDistribution، setValues.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۲): createSimulator و setEstimatedValues.
از پیش حاضر (۲): setup و addParameter.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

restores و evalRequirements و prepareToDeploys و updateIODatas و combines و removeParameters و setDistributions و setValuez و restoree و evalRequirementt و combinee و removeParameterr؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مدل یا شیء یا
  فضای پارامتر مستند برنمی‌گردد و Launched صفر است.
- D2: restore فقط در رجیستری می‌نشیند و هیچ پیکربندی
  یا مدلی به حالت پیشین برنمی‌گردد؛ Launched صفر است.
- D3: evalRequirement فقط در رجیستری می‌نشیند و هیچ
  نیاز طراحی‌ای ارزیابی نمی‌شود؛ Launched صفر است.
- D4: prepareToDeploy و updateIOData فقط در رجیستری
  می‌نشینند و هیچ استقراری پیکربندی و هیچ دادهٔ
  آزمایشی به‌روز نمی‌شود؛ Connected صفر است.
- D5: combine فقط در رجیستری می‌نشیند و هیچ فضای
  پارامتری ترکیب نمی‌شود؛ Connected صفر است.
- D6: removeParameter فقط در رجیستری می‌نشیند و هیچ
  پارامتری از فضای پارامتر برداشته نمی‌شود؛ Connected
  صفر است.
- D7: setDistribution و setValues فقط در رجیستری
  می‌نشینند و هیچ توزیع یا مقدار شبکه‌ای نشانده
  نمی‌شود؛ توابع مستند شیء فضای پارامتر و پارامتر و
  مقدار می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): دو نام مستند مانده ساخته
  نشدند و هیچ موتور Simulink Design Optimization
  واقعی در کار نیست؛ Launched صفر است و صادقانه غایب
  است.
