# گام ۸۷۴ — سازگاری MATLAB Support Package for BeagleBone Black Hardware (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz871-fa.md در
ext_compat874.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (نام ماندهٔ گام ۸۷۱: writeRead، به‌همراه هفت
ویژگی مستند شیء beaglebone در صفحات رسمی MathWorks:
BoardName و DeviceAddress و AvailableDigitalPins و
AvailableAnalogPins و AvailablePWMPins و
AvailableI2CBuses و AvailableSPIChannels؛ غیبت هر هشت
نام پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۶۹۲
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام
گام ۸۷۱)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz871، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
مثال روشن و خاموش‌کردن LED در
https://www.mathworks.com/help/matlab/supportpkg/turn-the-beaglebone-black-led-on-and-off.html
و صفحهٔ configureDigitalPin در
https://in.mathworks.com/help/matlab/supportpkg/beagleboneio.configuredigitalpin.html
و صفحهٔ بسته در
https://www.mathworks.com/help/matlab/beagleboneio.html
سبد فازینگ گام ۸۷۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۷۱ ماند. هیچ برد
BeagleBone Blackی متصل نشد، هیچ نمودار پینی نمایش
داده نشد، هیچ پین GPIO پیکربندی نشد، هیچ رابط سریال
یا I2C یا SPI فعال نشد، هیچ پین PWM فعال نشد، هیچ
فرکانسی نوشته نشد، هیچ بایتی فرستاده یا خوانده نشد،
هیچ ویژگی بردی از سخت‌افزار خوانده نشد و هیچ
سخت‌افزاری در کار نبود و هیچ موفقیتی جعل نشد:
Launched و Connected و HasHardware همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام برد و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۷۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: beaglebone و showAllPins میدان HasBoard
و HasPinDiagram صفرِ صادقانه و شمار واقعیِ ورودی
NumBoards و NumPinDiagrams و نشاندن سازگاری را دارند؛
بردی متصل نمی‌شود و نموداری نمایش داده نمی‌شود و
Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
configureDigitalPin میدان HasDigitalPin صفرِ صادقانه و
شمار واقعیِ ورودی NumDigitalPins و نشاندن سازگاری را
دارد؛ پین GPIO پیکربندی نمی‌شود و Connected صفر ماند
و سنجاق ماند. D4 نیمه‌بسته: enableSerialPort و
enableI2C میدان HasSerialPort و HasI2CInterface صفرِ
صادقانه و شمار واقعیِ ورودی NumSerialPorts و
NumI2CInterfaces و نشاندن سازگاری را دارند؛ رابطی
فعال نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: enableSPI میدان HasSPIInterface صفرِ
صادقانه و شمار واقعیِ ورودی NumSPIInterfaces و نشاندن
سازگاری را دارد؛ رابط SPI فعال نمی‌شود و Connected
صفر ماند و سنجاق ماند. D6 نیمه‌بسته: enablePWM و
writePWMFrequency میدان HasPWMPin و HasPWMFrequency
صفرِ صادقانه و شمار واقعیِ ورودی NumPWMPins و
NumPWMFrequencies و نشاندن سازگاری را دارند؛ پینی
فعال و فرکانسی نوشته نمی‌شود و Connected صفر ماند و
سنجاق ماند. D7 نیمه‌بسته: هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارند؛ شیء beaglebone مستند را نمی‌گیرند و Launched
صفر ماند و سنجاق ماند. D8 نیمه‌بسته: هشت نام مستند
ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ سه ویژگی
مستند دیگر (AvailableLEDs و AvailableSerialPorts و
AvailableWebcams) در ماندهٔ برچسب‌خورده ماندند و
ساخته نشدند و هیچ برد یا پین واقعی‌ای شبیه‌سازی
نمی‌شود و Launched و Connected صفر ماندند و سنجاق
ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام برد
و شمار رکورد می‌گیرند؛ بایتی فرستاده یا خوانده نمی‌شود
و ویژگی بردی از سخت‌افزار خوانده نمی‌شود)، تفسیر Dim1
در هر هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasHardware و HasBoard و NumBoards
و HasPinDiagram و NumPinDiagrams و HasDigitalPin و
NumDigitalPins و HasSerialPort و NumSerialPorts و
HasI2CInterface و NumI2CInterfaces و HasSPIInterface و
NumSPIInterfaces و HasPWMPin و NumPWMPins و
HasPWMFrequency و NumPWMFrequencies و BoardNameLength
و NumBytes و HasWriteRead و BytesTransferred و
NumBoardNames و HasBoardName و BoardNamesRead و
NumDeviceAddresses و HasDeviceAddress و
DeviceAddressesRead و NumAvailableDigitalPins و
HasAvailableDigitalPins و AvailableDigitalPinsRead و
NumAvailableAnalogPins و HasAvailableAnalogPins و
AvailableAnalogPinsRead و NumAvailablePWMPins و
HasAvailablePWMPins و AvailablePWMPinsRead و
NumAvailableI2CBuses و HasAvailableI2CBuses و
AvailableI2CBusesRead و NumAvailableSPIChannels و
HasAvailableSPIChannels و AvailableSPIChannelsRead و
TotalParams نام‌های تازه. هیچ معنای ساختگی تمام‌بسته
اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz871 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۷۱ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۷۴ و ۱۸۷۴ و
۲۸۷۴، در برابر مرجع تحلیلی مستقل سبد گام ۸۷۱ و متن‌های
واقعی نوع و شیوه و موتور و شمارهای رجیستری سازگاری و
حساب واقعی نام‌های تازه و چک‌سام و صفرهای Launched و
Connected؛ بازاجرای سبد ۸۷۱: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر،
ناهمخوانی ۰.
نگهبان test_compat874: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال برد، پیکربندی پین،
فعال‌سازی سریال و I2C، فعال‌سازی SPI، فعال‌سازی PWM،
نحو مستند، مانده و مرز موتور) و test_fuzz871: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶
سنجاق.
