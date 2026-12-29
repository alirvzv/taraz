# گام ۹۳۹ — هستهٔ Simulink Test (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزد نزدیک صف، Simulink Test، هرگز به‌عنوان هسته ساخته
نشده بود؛ در گام ۹۳۵ با هفت نام سادهٔ مستند غایب ثبت شده
بود و از آستانه نمی‌گذشت. بازشماری نام‌های سادهٔ مستند آن
در صفحات رسمی MathWorks از Simulink Test — اسکریپت‌های
آزمون و آزمون‌های سیمولینک مبتنی بر متلب — دو نام دیگر
داد: addModelCoverage و addSimulinkTestResults؛ پس ده نام
سادهٔ مستند شد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۴۸ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): نه نام غایب و یک نام از پیش حاضر (simulate) بود،
پس از آستانهٔ هشت گذشت و برداشت پیشین «هفت نام غایب» با
این بازشماری اصلاح شد. این گام هشت نام هسته را می‌سازد و
یک نام مستند دیگر غایب و در مانده است و ساخته نشد:
addSimulinkTestResults. بازشماری نامزد نزدیک دیگر،
Simulink Desktop Real-Time، شش نام سادهٔ مستند غایب را
تأیید کرد (sldrtkernel و rtwho و sldrtconfigset و
createTimer و loadExecutable و loadDriver؛ stop و wait
از پیش حاضرند) و از آستانه نگذشت. نامزدهای ردشدهٔ صف با
شمار ثبت‌شده‌شان: Simulink Design Optimization چهار،
Motor Control Blockset صفر، Simulink Check یک، Vision
HDL Toolbox چهار، Wireless HDL Toolbox دو، MATLAB Coder
سه و Simulink Desktop Real-Time شش نام سادهٔ مستند غایب؛
خانوادهٔ GPU Coder به‌سبب کار هم‌زمان لاین ۱ برگزیده نشد.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
loadSystem مدل را برای آزمون سیمولینک مبتنی بر متلب
بارگذاری می‌کند؛ createSimulationInput شیء ورودی
شبیه‌سازی می‌سازد؛ createTemporaryFolder پوشهٔ موقت
می‌سازد؛ assumeSignalsMatch و assertSignalsMatch و
fatalAssertSignalsMatch و verifySignalsMatch هم‌ارزی دو
مجموعه‌داده را به‌ترتیب فرض و ادعا و ادعای مرگبار و
راستی‌آزمایی می‌کنند؛ و addModelCoverage گردآوری پوشش
مدل را برای آزمون‌های سیمولینک فعال می‌کند. موتور واقعی
نیست: هیچ مدلی بارگذاری یا شبیه‌سازی نمی‌شود، هیچ شیء
ورودی یا پوشه‌ای ساخته نمی‌شود، هیچ داده‌ای سنجیده
نمی‌شود، هیچ پوششی گردآوری و هیچ نتیجه‌ای به مدیر آزمون
فرستاده نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا D8
ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: ماندهٔ همین خانواده (یک
نام بالا) برای نیمهٔ بعدی؛ و نامزدهای ردشدهٔ این گام با
شمارشان ثبت‌اند تا بازشماری روش‌ها در آینده اصلاحشان
کند: Simulink Desktop Real-Time با شش نام سادهٔ غایب
نزدیک‌ترین بی‌هسته است و Motor Control Blockset با صفر
نام سادهٔ مستند همچنان بی‌هسته است.

فازینگ سه‌بذری (بذرهای ۹۳۹ و ۱۹۳۹ و ۲۹۳۹) در برابر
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

loadSystem، createSimulationInput، createTemporaryFolder، assumeSignalsMatch، assertSignalsMatch، fatalAssertSignalsMatch، verifySignalsMatch، addModelCoverage.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱): addSimulinkTestResults.
از پیش حاضر (۱): simulate.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

loadSystems و createSimulationInputs و createTemporaryFolders و assumeSignalsMatchs و assertSignalsMatchs و fatalAssertSignalsMatchs و verifySignalsMatchs و addModelCoverages و loadSystemn و createSimulationInputt و assumeSignalsMatchh و addModelCoveragee؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مدل یا شیء یا
  پوشهٔ مستند برنمی‌گردد و Launched صفر است.
- D2: loadSystem فقط در رجیستری می‌نشیند و هیچ مدلی
  برای آزمون بارگذاری نمی‌شود؛ Launched صفر است.
- D3: createSimulationInput و createTemporaryFolder
  فقط در رجیستری می‌نشینند و هیچ شیء ورودی شبیه‌سازی یا
  پوشهٔ موقتی ساخته نمی‌شود؛ Launched صفر است.
- D4: assumeSignalsMatch فقط در رجیستری می‌نشیند و
  هم‌ارزی هیچ دو مجموعه‌داده‌ای فرض نمی‌شود؛ Connected
  صفر است.
- D5: assertSignalsMatch فقط در رجیستری می‌نشیند و
  هم‌ارزی هیچ دو مجموعه‌داده‌ای ادعا نمی‌شود؛ Connected
  صفر است.
- D6: fatalAssertSignalsMatch فقط در رجیستری می‌نشیند
  و هیچ ادعای مرگباری بر داده‌ای نمی‌نشیند؛ Launched
  صفر است.
- D7: verifySignalsMatch و addModelCoverage فقط در
  رجیستری می‌نشینند و هیچ هم‌ارزی‌ای راستی‌آزمایی و هیچ
  پوشش مدلی گردآوری نمی‌شود؛ توابع مستند مدل و داده و
  اجراکننده می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر
  است.
- D8 (مرز واقعی موتور): یک نام مستند مانده ساخته نشد و
  هیچ موتور Simulink Test واقعی در کار نیست؛ Launched
  صفر است و صادقانه غایب است.
