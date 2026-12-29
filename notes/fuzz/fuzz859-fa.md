# گام ۸۵۹ — هستهٔ MATLAB Support Package for LEGO MINDSTORMS EV3 Hardware (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدها صادقانه سنجیده شدند: MATLAB Support Package
for Arduino Hardware در گام ۷۴۶ ساخته شده است و
MATLAB Support Package for Raspberry Pi Hardware در
گام ۸۵۵؛ GPU Coder در PHASES-fa.md و DOCS-fa.md صفر
بار آمده، اما API آن عمدتاً gpucoder.* و coder.*
نقطه‌دار است؛ Optimization Toolbox صفر بار آمده، اما
هسته‌اش ساخته شده و fmincon و linprog و optimoptions
حاضرند؛ Partial Differential Equation Toolbox صفر
بار آمده، اما createpde و pdepe و solvepde حاضرند؛
Statistics and Machine Learning Toolbox صفر بار آمده،
اما fitlm و kmeans و pca حاضرند؛ Motor Control
Blockset صفر بار آمده، اما API آن mcb.* نقطه‌دار و
بقیه بلاک سیمولینک است؛ SoC Blockset صفر بار آمده،
اما بلاک و soc.* نقطه‌دار است؛ MATLAB Test صفر بار
آمده، اما کلاس‌هایش matlabtest.* نقطه‌دارند؛
Simulink Requirements صفر بار آمده، اما کلاس‌هایش
slreq.* نقطه‌دارند؛ Spreadsheet Link صفر بار آمده،
اما توابعش سمت اکسل‌اند و نام سادهٔ متلبی‌اش اندک
است؛ MATLAB Support Package for Android Sensors صفر
بار آمده، اما نام سادهٔ مستندش از آستانه کمتر است؛
C2000 Microcontroller Blockset صفر بار آمده، اما
بلاک سیمولینک است؛ و MATLAB Web App Server صفر بار
آمده، اما استقرار سروری و کم‌نام ساده است. در برابر،
MATLAB Support Package for LEGO MINDSTORMS EV3
Hardware در PHASES-fa.md و DOCS-fa.md صفر بار آمده و
هرگز به‌عنوان هسته ساخته نشده بود (در گام ۷۵۸ فقط
نامزد ردشده بود)؛ بازشماری صفحات رسمی MathWorks
بیست‌وهفت نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی میان
۶۶۲۸ و ۶۶۳۶ با لاین‌های موازی در حرکت بود؛ افزودهٔ
این فایل دقیقاً ۸ است): هشت نام هسته و سیزده نام
مانده غایب بودند و شش نام playTone و beep و
readProximity و start و stop و readDistance از پیش
حاضر بودند. این گام هشت نام هسته را می‌سازد و سیزده
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
writeLCD و clearLCD و readButton و writeStatusLight
و readColor و readLightIntensity و readRotationAngle
و readRotationRate و resetRotationAngle و
readBeaconProximity و readBeaconButton و readRotation
و resetRotation. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: legoev3 اتصال متلب به آجر LEGO
MINDSTORMS EV3 می‌سازد؛ motor اتصال به موتور آجر
است؛ touchSensor و irSensor و gyroSensor و
colorSensor و sonicSensor به‌ترتیب اتصال به حسگر
تماس و فروسرخ و ژیروسکوپی و رنگ و فراصوتی آجرند؛ و
readTouch مقدار حسگر تماس را می‌خواند. موتور واقعی
نیست: هیچ آجری متصل نمی‌شود، هیچ موتوری نمی‌چرخد،
هیچ حسگری خوانده نمی‌شود و Launched و Connected
همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت
و رجیستری درحافظه است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ legoev3 (legoev3 و
touchSensor و irSensor و gyroSensor و colorSensor و
sonicSensor و motor و writeLCD و clearLCD و playTone
و beep و readButton و writeStatusLight) در
https://uk.mathworks.com/help/matlab/supportpkg/legoev3.html
و صفحهٔ نمای کلی بسته در
https://www.mathworks.com/help/matlab/legomindstormsev3io.html
و صفحه‌های رده‌ها: خواندن و نوشتن داده در
https://www.mathworks.com/help/matlab/legomindstormsev3io-read-and-write-data.html
و حسگر رنگ (readColor و readLightIntensity) در
https://www.mathworks.com/help/matlab/legomindstormsev3io-color-sensors.html
و حسگر ژیروسکوپی (readRotationAngle و
readRotationRate و resetRotationAngle) در
https://www.mathworks.com/help/matlab/legomindstormsev3io-touch-sensors-1.html
و حسگر فروسرخ (readProximity و readBeaconProximity و
readBeaconButton) در
https://www.mathworks.com/help/matlab/legomindstormsev3io-ir-sensors.html
و موتورها (readRotation و resetRotation و start و
stop) در
https://www.mathworks.com/help/matlab/legomindstormsev3io-motors.html
و حسگر فراصوتی (readDistance) در
https://www.mathworks.com/help/matlab/legomindstormsev3io-touch-sensors-3.html
و حسگر تماس (readTouch) در
https://www.mathworks.com/help/matlab/legomindstormsev3io-touch-sensors.html

فازینگ سه‌بذری (بذرهای ۸۵۹ و ۱۸۵۹ و ۲۸۵۹) در برابر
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

legoev3، motor، touchSensor، irSensor، gyroSensor،
colorSensor، sonicSensor، readTouch.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

legoev3s و motors و sonicSensors و touchSensors و
colorSensors و gyroSensors و irSensors و readTouchs
و LegoEV3 و Motor و SonicSensor و TouchSensor؛
غیبتشان در تست نگهبان پین شده است. نام‌های مستند
ساخته‌نشده (سیزده نام writeLCD و clearLCD و
readButton و writeStatusLight و readColor و
readLightIntensity و readRotationAngle و
readRotationRate و resetRotationAngle و
readBeaconProximity و readBeaconButton و readRotation
و resetRotation) در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال آجر
  مستند برنمی‌گردد و Launched صفر است.
- D2: legoev3 فقط در رجیستری می‌نشیند و آجری متصل
  نمی‌شود؛ Launched صفر است.
- D3: motor فقط در رجیستری می‌نشیند و موتوری
  نمی‌چرخد؛ Connected صفر است.
- D4: touchSensor و irSensor و gyroSensor و
  colorSensor و sonicSensor فقط در رجیستری می‌نشینند
  و حسگری خوانده نمی‌شود؛ Connected صفر است.
- D5: readTouch فقط در رجیستری می‌نشیند و مقدار
  حسگر تماس خوانده نمی‌شود؛ Connected صفر است.
- D6: اشیای حسگر مقدار واقعی برنمی‌گردانند؛
  Connected صفر است.
- D7: اشیای مستند نوع اتصال یا شیء آجر و درگاه
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): سیزده نام مستند writeLCD و
  clearLCD و readButton و writeStatusLight و
  readColor و readLightIntensity و readRotationAngle
  و readRotationRate و resetRotationAngle و
  readBeaconProximity و readBeaconButton و
  readRotation و resetRotation ساخته نشدند و هیچ آجر
  یا موتور یا حسگر واقعی‌ای شبیه‌سازی نمی‌شود؛
  Launched صفر است و هیچ‌یک شبیه‌سازی نشدند و
  صادقانه غایب‌اند.
