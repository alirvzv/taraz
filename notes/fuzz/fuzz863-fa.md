# گام ۸۶۳ — هستهٔ MATLAB Support Package for Parrot Drones (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدها صادقانه سنجیده شدند: Audio Toolbox در گام‌های
۴۵۰ و ۵۳۴ ساخته شده است؛ Image Acquisition Toolbox در
گام ۶۹۴؛ Data Acquisition Toolbox در گام ۶۹۰؛
Instrument Control Toolbox در گام ۶۸۶؛ Vehicle Network
Toolbox در گام ۵۵۸؛ و ROS Toolbox در گام ۶۹۸؛ OPC
Toolbox در PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما
opcda و opcserverinfo و addgroup و additem و connect و
disconnect حاضرند و از نام‌های سنجیده فقط opcread و
opcwrite غایب بودند، کمتر از آستانهٔ هشت نام؛ MATLAB
Support Package for USB Webcams صفر بار آمده، اما
webcam و preview حاضرند و از نام‌های سنجیده فقط
webcamlist و snapshot و closePreview غایب بودند؛
MATLAB Support Package for IP Cameras صفر بار آمده،
اما preview حاضر است و از نام‌های سنجیده فقط ipcam و
snapshot و closePreview غایب بودند؛ MATLAB Support
Package for Kinect for Windows Sensor صفر بار آمده،
اما بر بستر Image Acquisition است و videoinput و
imaqhwinfo و getsnapshot حاضرند؛ MATLAB Support
Package for LEGO MINDSTORMS NXT Hardware صفر بار آمده،
اما هستهٔ EV3 در گام ۸۵۹ تازه ساخته شده و motor و
readTouch حاضرند و به نفع نامزد پهن‌تر کنار گذاشته
شد؛ MATLAB Support Package for BeagleBone Blue
Hardware صفر بار آمده، اما API آن عمدتاً نام‌های GPIO
مشترک با بسته‌های ساخته‌شده است و readVoltage و
writeDigitalPin و readDigitalPin حاضرند؛ MATLAB
Support Package for Qualcomm Snapdragon صفر بار آمده،
اما نام سادهٔ مستند کافی برایش وریفای نشد؛ و MATLAB
Support Package for Ryze Tello Drones و for DJI Tello
Drones صفر بار آمده‌اند، اما نام‌های هسته‌شان با
Parrot مشترک است و ساختن هر دو در یک گام نام تکراری
می‌ساخت، پس به پس از این گام موکول شدند. در برابر،
MATLAB Support Package for Parrot Drones در
PHASES-fa.md و DOCS-fa.md صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود؛ بازشماری صفحات رسمی
MathWorks بیست نام سادهٔ مستند داد و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی
۶۶۴۴ بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این
فایل دقیقاً ۸ است): پانزده نام غایب بودند و پنج نام
flip و move و readOrientation و readSpeed و preview از
پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و هفت
نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
moveback و movedown و moveleft و moveright و moveup و
snapshot و closePreview. قرارداد هر نام از مستندات
رسمی MathWorks خوانده شد: parrot اتصال به پهپاد Parrot
می‌سازد؛ takeoff برخاستن پهپاد را آغاز می‌کند؛ land
پهپاد را فرود می‌آورد؛ abort پرواز پهپاد را پایان
می‌دهد؛ moveforward پهپاد را به جلو می‌راند؛ turn
پهپاد را به زاویهٔ مشخص می‌چرخاند؛ readHeight ارتفاع
کنونی پهپاد را می‌خواند؛ و camera اتصال به دوربین FPV
پهپاد است. موتور واقعی نیست: هیچ پهپادی متصل نمی‌شود،
هیچ پروازی رخ نمی‌دهد، هیچ دوربینی گشوده نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام با
دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با
glob خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ نمای کلی بسته در
https://se.mathworks.com/help/matlab/parrotio.html?s_tid=CRUX_lftnav
و صفحهٔ راه‌اندازی و پیکربندی (parrot) در
https://se.mathworks.com/help/matlab/parrotio-setup-and-configuration-parrotio.html
و صفحهٔ ناوبری پهپاد (takeoff و land و abort و flip و
move و moveback و movedown و moveforward و moveleft و
moveright و moveup و turn) در
https://uk.mathworks.com/help/matlab/parrotio-drone-navigation.html
و صفحهٔ دادهٔ پرواز (readHeight و readOrientation و
readSpeed) در
https://se.mathworks.com/help/matlab/parrotio-flight-data.html
و صفحهٔ تصویربرداری (camera و preview و snapshot و
closePreview) در
https://se.mathworks.com/help/matlab/parrotio-drone-camera-image-acquisition.html
و صفحهٔ readHeight در
https://es.mathworks.com/help/matlab/supportpkg/parrotio.readheight.html

فازینگ سه‌بذری (بذرهای ۸۶۳ و ۱۸۶۳ و ۲۸۶۳) در برابر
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

parrot، takeoff، land، abort، moveforward، turn،
readHeight، camera.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

parrots و takeoffs و lands و aborts و moveforwards و
turns و readHeights و cameras و Parrot و Takeoff و
Land و Turn؛ غیبتشان در تست نگهبان پین شده است.
نام‌های مستند ساخته‌نشده (هفت نام moveback و movedown
و moveleft و moveright و moveup و snapshot و
closePreview) در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال پهپاد
  مستند برنمی‌گردد و Launched صفر است.
- D2: parrot فقط در رجیستری می‌نشیند و پهپادی متصل
  نمی‌شود؛ Launched صفر است.
- D3: takeoff و land و abort فقط در رجیستری
  می‌نشینند و پروازی رخ نمی‌دهد؛ Connected صفر است.
- D4: moveforward و turn فقط در رجیستری می‌نشینند و
  پهپادی حرکت نمی‌کند؛ Connected صفر است.
- D5: readHeight فقط در رجیستری می‌نشیند و ارتفاع
  خوانده نمی‌شود؛ Connected صفر است.
- D6: camera فقط در رجیستری می‌نشیند و دوربین FPV
  گشوده نمی‌شود؛ Connected صفر است.
- D7: توابع مستند شیء پهپاد (و مدت یا زاویهٔ اختیاری)
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): هفت نام مستند moveback و
  movedown و moveleft و moveright و moveup و snapshot
  و closePreview ساخته نشدند و هیچ پهپاد یا پرواز یا
  دوربین واقعی‌ای شبیه‌سازی نمی‌شود؛ Launched صفر است
  و هیچ‌یک شبیه‌سازی نشدند و صادقانه غایب‌اند.
