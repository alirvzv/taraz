# گام ۸۵۸ — سازگاری MATLAB Support Package for Raspberry Pi Hardware (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz855-fa.md در
ext_compat858.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks، هشت‌تای نخست از پانزده نام ماندهٔ گام ۸۵۵
(showPins و writeLED و showLEDs و system و openShell
و getFile و putFile و deleteFile؛ غیبت هر پانزده نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۶۲۸
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام
گام ۸۵۵)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz855، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (از کاتالوگ گام ۸۵۵،
خوانده‌شده ۲۰۲۶-۱۲-۲۸): صفحهٔ raspi در
https://www.mathworks.com/help/raspberrypi/ref/raspi.html
و یادداشت‌های انتشار بسته در
https://in.mathworks.com/help/releases/r2022b/pdf_doc/supportpkg/raspberrypiio/rn.pdf
و صفحهٔ spidev در
https://ch.mathworks.com/help/matlab/supportpkg/spidev.html
و صفحهٔ نمای کلی بسته در
https://www.mathworks.com/help/releases/R2023a/supportpkg/raspberrypiio/index.html
سبد فازینگ گام ۸۵۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۵۵ ماند. هیچ بردی
متصل نشد، هیچ داده‌ای از گذرگاه جابه‌جا نشد، هیچ
تصویری گرفته نشد، هیچ حسگری خوانده نشد، هیچ پین یا
LEDای نمایش داده یا نوشته نشد، هیچ فرمان یا پوسته‌ای
اجرا نشد، هیچ فایلی منتقل یا حذف نشد و هیچ
سخت‌افزاری در کار نبود و هیچ موفقیتی جعل نشد:
Launched و Connected و HasHardware و HasBus همیشه
صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (LEDValue و شمارهای طول نام و
رکورد از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۵۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال برد مستند و Launched صفر ماند و سنجاق
ماند. D2 نیمه‌بسته: raspi میدان HasBoard صفرِ
صادقانه و شمار واقعیِ ورودی NumBoards و نشاندن
سازگاری را دارد؛ بردی متصل نمی‌شود و Launched صفر
ماند و سنجاق ماند. D3 نیمه‌بسته: i2cdev و spidev و
serialdev میدان‌های HasI2CDevice و HasSPIDevice و
HasSerialDevice صفرِ صادقانه و شمار واقعیِ ورودی
NumDevices و نشاندن سازگاری را دارند؛ داده‌ای از
گذرگاه I2C و SPI و سریال جابه‌جا نمی‌شود و Connected
صفر ماند و سنجاق ماند. D4 نیمه‌بسته: cameraboard و
webcam میدان‌های HasCameraBoard و HasWebcam صفرِ
صادقانه و شمار واقعیِ ورودی NumFrames و نشاندن
سازگاری را دارند؛ تصویری گرفته نمی‌شود و Connected
صفر ماند و سنجاق ماند. D5 نیمه‌بسته: sensehat میدان
HasSenseHat صفرِ صادقانه و شمار واقعیِ ورودی
NumSensors و نشاندن سازگاری را دارد؛ حسگری خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند. D6
نیمه‌بسته: raspilist میدان HasBoardList صفرِ صادقانه
و شمار واقعیِ ورودی NumBoards و نشاندن سازگاری را
دارد؛ بردی فهرست نمی‌شود و Connected صفر ماند و
سنجاق ماند. D7 نیمه‌بسته: هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارند؛ اشیای مستند نشانی و نام کاربری و گذرواژه یا
شیء raspi و کانال نمی‌گیرند و Launched صفر ماند و
سنجاق ماند. D8 نیمه‌بسته: هشت نام سادهٔ مستند ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ هفت نام مستند
دیگر (enableCAN و disableCAN و snapshot و
readJoystick و displayImage و writePixel و
clearLEDMatrix) در ماندهٔ برچسب‌خورده ماندند و ساخته
نشدند و هیچ برد یا گذرگاه یا دوربین یا حسگر واقعی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند
و سنجاق ماند. حدس‌های برچسب‌خورده در docstring
فایل‌اند: قرارداد آرگومان ساده‌شدهٔ نام‌های تازه
(showPins فقط نام برد و شمار پین می‌گیرد و پینی نمایش
داده نمی‌شود؛ writeLED فقط نام برد و مقدار LED
می‌گیرد و LEDای نوشته نمی‌شود؛ showLEDs فقط نام برد
و شمار LED می‌گیرد و LEDای نمایش داده نمی‌شود؛
system فقط نام برد و شمار فرمان می‌گیرد و فرمانی
اجرا نمی‌شود؛ openShell فقط نام برد و شمار نشست
می‌گیرد و پوسته‌ای باز نمی‌شود؛ getFile فقط نام برد
و شمار فایل می‌گیرد و فایلی دریافت نمی‌شود؛ putFile
فقط نام برد و شمار فایل می‌گیرد و فایلی فرستاده
نمی‌شود؛ deleteFile فقط نام برد و شمار فایل می‌گیرد
و فایلی حذف نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی Message
و Kind و Mode و Engine و HasCompatModel و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasHardware و HasBus و HasBoard
و NumBoards و HasI2CDevice و HasSPIDevice و
HasSerialDevice و NumDevices و HasCameraBoard و
HasWebcam و NumFrames و HasSenseHat و NumSensors و
HasBoardList و BoardNameLength و NumPins و HasPinMap
و PinsShown و LEDValue و HasLED و LEDWritten و
NumLEDs و HasLEDs و LEDsShown و NumCommands و
HasSystemShell و CommandsRun و NumSessions و
HasShell و ShellOpened و NumFiles و HasFileTransfer
و FilesReceived و FilesSent و HasFileDelete و
FilesDeleted و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر
هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz855 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۵۵ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۶٬۲۴۰ عنصر، ناهمخوانی ۰، سه بذر ۸۵۸
و ۱۸۵۸ و ۲۸۵۸، در برابر مرجع تحلیلی مستقل سبد گام
۸۵۵ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۵۵: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat858: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال برد، دستگاه‌های گذرگاه،
دوربین‌ها، Sense HAT، فهرست بردها، نحو مستند، مانده
و مرز موتور) و test_fuzz855: ۱۳ تست (۵ سبز و ۸
سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
