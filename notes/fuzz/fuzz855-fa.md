# گام ۸۵۵ — هستهٔ MATLAB Support Package for Raspberry Pi Hardware (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صفرذکر صادقانه سنجیده و رد شدند: GPU Coder
در PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما API آن
عمدتاً gpucoder.* و coder.* نقطه‌دار است؛ Optimization
Toolbox صفر بار آمده، اما هسته‌اش ساخته شده و fmincon و
linprog و optimoptions حاضرند؛ Partial Differential
Equation Toolbox صفر بار آمده، اما createpde و pdepe و
solvepde حاضرند؛ Statistics and Machine Learning
Toolbox صفر بار آمده، اما fitlm و kmeans و pca حاضرند؛
Motor Control Blockset صفر بار آمده، اما API آن mcb.*
نقطه‌دار و بقیه بلاک سیمولینک است؛ SoC Blockset صفر بار
آمده، اما بلاک و soc.* نقطه‌دار است؛ DDS Blockset صفر
بار آمده، اما در گام ۶۷۸ نقطه‌دار ثبت شد؛ MATLAB Test
صفر بار آمده، اما کلاس‌هایش matlabtest.* نقطه‌دارند؛
Simulink Requirements صفر بار آمده، اما کلاس‌هایش
slreq.* نقطه‌دارند؛ Spreadsheet Link صفر بار آمده، اما
توابعش سمت اکسل‌اند و نام سادهٔ متلبی‌اش اندک است؛
MATLAB Support Package for Android Sensors صفر بار
آمده، اما نام سادهٔ مستندش از آستانه کمتر است؛ C2000
Microcontroller Blockset صفر بار آمده، اما بلاک
سیمولینک است؛ و MATLAB Web App Server صفر بار آمده،
اما استقرار سروری و کم‌نام ساده است. در برابر، MATLAB
Support Package for Raspberry Pi Hardware در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز به‌عنوان
هسته ساخته نشده بود؛ بازشماری صفحات رسمی MathWorks
سی‌وچهار نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۶۱۲
بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): هشت نام هسته و پانزده نام مانده غایب
بودند و یازده نام canChannel و scanI2CBus و readFrame
و readHumidity و readPressure و readTemperature و
configurePin و readDigitalPin و writeDigitalPin و
readAcceleration و readMagneticField از پیش حاضر بودند.
این گام هشت نام هسته را می‌سازد و پانزده نام مستند دیگر
غایب و در مانده‌اند و ساخته نشدند: showPins و writeLED
و showLEDs و system و openShell و getFile و putFile و
deleteFile و enableCAN و disableCAN و snapshot و
readJoystick و displayImage و writePixel و
clearLEDMatrix. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: raspi اتصال متلب به برد Raspberry
Pi می‌سازد؛ i2cdev و spidev و serialdev به‌ترتیب اتصال
به دستگاه I2C و SPI و سریال روی بردند؛ cameraboard
اتصال به برد دوربین و webcam اتصال به وب‌کم برد است؛
sensehat اتصال به برد افزونهٔ Sense HAT است؛ و
raspilist بردهای Raspberry Pi در دسترس اتصال MATLAB
Online را فهرست می‌کند. موتور واقعی نیست: هیچ بردی
متصل نمی‌شود، هیچ داده‌ای از گذرگاه خوانده یا نوشته
نمی‌شود، هیچ تصویری گرفته نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با
glob خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ raspi (raspi و raspilist
و configurePin و readDigitalPin و writeDigitalPin و
showPins و writeLED و showLEDs و scanI2CBus و system و
openShell و getFile و putFile و deleteFile و i2cdev و
spidev و serialdev و cameraboard و canChannel و
enableCAN و disableCAN و webcam) در
https://www.mathworks.com/help/raspberrypi/ref/raspi.html
و یادداشت‌های انتشار بسته (readFrame و snapshot و
sensehat و readHumidity و readPressure و
readTemperature و readAcceleration و readMagneticField و readJoystick و
displayImage و writePixel و clearLEDMatrix) در
https://in.mathworks.com/help/releases/r2022b/pdf_doc/supportpkg/raspberrypiio/rn.pdf
و صفحهٔ spidev در
https://ch.mathworks.com/help/matlab/supportpkg/spidev.html
و صفحهٔ نمای کلی بسته در
https://www.mathworks.com/help/releases/R2023a/supportpkg/raspberrypiio/index.html

فازینگ سه‌بذری (بذرهای ۸۵۵ و ۱۸۵۵ و ۲۸۵۵) در برابر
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

raspi، i2cdev، spidev، serialdev، cameraboard،
webcam، sensehat، raspilist.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

raspis و i2cdevs و spidevs و serialdevs و cameraboards
و webcams و sensehats و raspilists و Raspi و
CameraBoard و SenseHat و Webcam؛ غیبتشان در تست
نگهبان پین شده است. نام‌های مستند ساخته‌نشده (پانزده
نام showPins و writeLED و showLEDs و system و
openShell و getFile و putFile و deleteFile و enableCAN
و disableCAN و snapshot و readJoystick و displayImage
و writePixel و clearLEDMatrix) در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال برد
  مستند برنمی‌گردد و Launched صفر است.
- D2: raspi فقط در رجیستری می‌نشیند و بردی متصل
  نمی‌شود؛ Launched صفر است.
- D3: i2cdev و spidev و serialdev فقط در رجیستری
  می‌نشینند و داده‌ای از گذرگاه I2C و SPI و سریال
  جابه‌جا نمی‌شود؛ Connected صفر است.
- D4: cameraboard و webcam فقط در رجیستری می‌نشینند
  و تصویری گرفته نمی‌شود؛ Connected صفر است.
- D5: sensehat فقط در رجیستری می‌نشیند و حسگری
  خوانده نمی‌شود؛ Connected صفر است.
- D6: raspilist فقط در رجیستری می‌نشیند و بردی
  فهرست نمی‌شود؛ Connected صفر است.
- D7: اشیای مستند نشانی و نام کاربری و گذرواژه یا
  شیء raspi و کانال می‌گیرند، نه دو بُعد تحلیلی؛
  Launched صفر است.
- D8 (مرز واقعی موتور): پانزده نام مستند showPins و
  writeLED و showLEDs و system و openShell و getFile
  و putFile و deleteFile و enableCAN و disableCAN و
  snapshot و readJoystick و displayImage و writePixel
  و clearLEDMatrix ساخته نشدند و هیچ برد یا گذرگاه
  یا دوربین یا حسگر واقعی‌ای شبیه‌سازی نمی‌شود؛
  Launched صفر است و هیچ‌یک شبیه‌سازی نشدند و
  صادقانه غایب‌اند.
