# گام ۹۴۷ — هستهٔ RoadRunner (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای نزدیک صف بازشماری شدند و هیچ‌یک از آستانهٔ
هشت نگذشت: Simulink Check یک، Wireless HDL Toolbox
دو، MATLAB Coder سه، Motor Control Blockset صفر و
Simulink Desktop Real-Time و Vision HDL Toolbox هر
یک شش نام سادهٔ مستند غایب (بازشماری گام ۹۴۳؛ نام‌های
دو تای آخر پیش از ساخت دوباره در برابر mr.BUILTINS
سنجیده شد: هر شش نام هر یک غایب و stop و wait حاضر).
نامزدهای تازهٔ پیشنهادی نیز پیش‌تر هسته شده بودند:
Simulink Coverage گام ۷۳۴، Simulink Report Generator
گام ۸۷۹، Stateflow گام ۶۶۶، Simulink Real-Time گام
۷۹۸، HDL Verifier گام ۸۲۶، Fixed-Point Designer
گام‌های ۴۹۴ و ۶۷۴، Simulink PLC Coder گام ۷۹۴ و
Simulink Code Inspector گام ۸۰۶. پس جعبه‌ابزار تازه‌ای
از مستندات رسمی متلب برگزیده شد: RoadRunner، ویرایشگر
صحنه‌های سه‌بعدی رانندگی خودکار که هرگز به‌عنوان هسته
ساخته نشده بود (در PHASES-fa.md و DOCS-fa.md نشانی از
آن نیست). صفحهٔ رسمی MathWorks «MATLAB Functions for
Scene and Scenario Management» بیست‌وشش مدخل دارد:
یک نام نقطه‌دار (roadrunner.connect) و بیست‌وچهار نام
سادهٔ مستند، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۹۸۰ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): بیست‌وسه نام غایب و یک نام از پیش حاضر (close)
بود، پس از آستانهٔ هشت گذشت. این گام هشت نام هسته را
می‌سازد و پانزده نام مستند دیگر غایب و در مانده است و
ساخته نشد: status و getAPIPort و getCoSimPort و
changeWorldSettings و openScenario و saveScenario و
exportCustomFormat و importScenario و exportScenario
و exportActorTrajectoryToCSV و setCameraMode و
prepareSimulation و createSimulation و
simulateScenario و exportVideo. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: roadrunner برنامهٔ
RoadRunner را آغاز می‌کند؛ roadrunnerSetup آن را به
صورت تعاملی با متلب آغاز می‌کند؛ newScene صحنهٔ تازهٔ
RoadRunner می‌سازد؛ openScene صحنه را می‌گشاید؛
saveScene صحنه را ذخیره می‌کند؛ importScene صحنه را
به RoadRunner وارد می‌کند؛ exportScene صحنه را از
RoadRunner صادر می‌کند؛ و newScenario سناریوی تازه در
RoadRunner Scenario می‌سازد. موتور واقعی نیست: هیچ
برنامه‌ای آغاز نمی‌شود، هیچ صحنه‌ای ساخته یا گشوده یا
ذخیره یا وارد یا صادر نمی‌شود، هیچ سناریویی ساخته
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای آن
جفت) و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا D8
ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py است؛
mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: مانده‌های همین
خانواده (پانزده نام بالا) برای نیمهٔ بعدی؛ و نامزدهای
ردشدهٔ این گام با شمارشان ثبت‌اند تا بازشماری روش‌ها
در آینده اصلاحشان کند: Simulink Desktop Real-Time و
Vision HDL Toolbox با شش نام سادهٔ غایب نزدیک‌ترین
بی‌هسته‌ها هستند و Motor Control Blockset با صفر نام
سادهٔ مستند همچنان بی‌هسته است.

فازینگ سه‌بذری (بذرهای ۹۴۷ و ۱۹۴۷ و ۲۹۴۷) در برابر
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

roadrunner، roadrunnerSetup، newScene، openScene، saveScene، importScene، exportScene، newScenario.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۵): status و getAPIPort و getCoSimPort و changeWorldSettings و openScenario و saveScenario و exportCustomFormat و importScenario و exportScenario و exportActorTrajectoryToCSV و setCameraMode و prepareSimulation و createSimulation و simulateScenario و exportVideo.
از پیش حاضر (۱): close.
نقطه‌دار و ساخته‌نشده (۱): roadrunner.connect.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

roadrunners و roadrunnerSetups و newScenes و openScenes و saveScenes و importScenes و exportScenes و newScenarios و roadrunnerr و roadrunnerSetupp و newScenee و openScenee؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء roadrunner یا
  صحنه یا سناریوی مستند برنمی‌گردد و Launched صفر است.
- D2: roadrunnerSetup فقط در رجیستری می‌نشیند و هیچ
  برنامهٔ RoadRunnerای به صورت تعاملی آغاز نمی‌شود؛
  Launched صفر است.
- D3: newScene فقط در رجیستری می‌نشیند و هیچ صحنه‌ای
  ساخته نمی‌شود؛ Connected صفر است.
- D4: openScene فقط در رجیستری می‌نشیند و هیچ صحنه‌ای
  گشوده نمی‌شود؛ Connected صفر است.
- D5: saveScene فقط در رجیستری می‌نشیند و هیچ صحنه‌ای
  ذخیره نمی‌شود؛ Connected صفر است.
- D6: importScene فقط در رجیستری می‌نشیند و هیچ
  صحنه‌ای وارد نمی‌شود؛ Launched صفر است.
- D7: exportScene فقط در رجیستری می‌نشیند و هیچ
  صحنه‌ای صادر نمی‌شود؛ توابع مستند شیء roadrunner و
  مسیر پوشه و فایل می‌گیرند، نه دو بُعد تحلیلی؛
  Launched صفر است.
- D8 (مرز واقعی موتور): newScenario فقط در رجیستری
  می‌نشیند و هیچ سناریویی ساخته نمی‌شود، پانزده نام
  مستند مانده ساخته نشدند و هیچ موتور RoadRunner واقعی
  در کار نیست؛ Launched صفر است و صادقانه غایب است.
