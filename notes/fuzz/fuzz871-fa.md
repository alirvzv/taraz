# گام ۸۷۱ — هستهٔ MATLAB Support Package for BeagleBone Black Hardware (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نخستین نامزد فهرست ماندهٔ fuzz867، یعنی BeagleBone
Black، در PHASES-fa.md و DOCS-fa.md صفر بار آمده و
هرگز به‌عنوان هسته ساخته نشده بود و به آستانه رسید،
پس نامزدهای بعدی لازم نشدند و به پس از این گام
موکول ماندند: LEGO MINDSTORMS NXT و Simulink Support
Package for Arduino Hardware و ARM Cortex-A و Altera
SoC و Xilinx Zynq و Simulink Coder و IEC
Certification Kit و DO Qualification Kit و Polyspace
Bug Finder و Simulink Report Generator و Apple iOS
Sensors. هیچ نامی از Android Sensors گام ۸۶۷
(mobiledev و mobiledevlist و accellog و angvellog و
magfieldlog و orientlog و poslog و discardlogs و
readMobileSensorData و readAudio و camera و snapshot)
در این گام ساخته نمی‌شود. بازشماری رده‌های صفحهٔ
رسمی MathWorks سی‌وسه نام سادهٔ مستند داد و پیش از
ساخت در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل
هنگام بررسی ۶۶۷۶ بود و با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است): نه نام غایب
بودند و بیست‌وچهار نام از پیش حاضر بودند. این گام
هشت نام هسته را می‌سازد و یک نام مستند دیگر غایب و
در مانده است و ساخته نشد: writeRead. قرارداد هر نام
از مستندات رسمی MathWorks خوانده شد: beaglebone
اتصال به سخت‌افزار BeagleBone Black است؛ showAllPins
نمودار همهٔ پین‌ها را نشان می‌دهد؛ configureDigitalPin
پین GPIO را ورودی یا خروجی پیکربندی می‌کند؛
enableSerialPort رابط سریال را فعال می‌کند؛
enableI2C رابط I2C را فعال می‌کند؛ enableSPI رابط
SPI را فعال می‌کند؛ enablePWM پین PWM را فعال
می‌کند؛ و writePWMFrequency فرکانس PWM را روی پین
می‌نویسد. موتور واقعی نیست: هیچ برد BeagleBone
Blackی متصل نمی‌شود، هیچ پینی پیکربندی یا فعال
نمی‌شود، هیچ فرکانسی نوشته نمی‌شود و Launched و
Connected همیشه صفرند و هیچ موفقیتی جعل نشد؛ هستهٔ
واقعی حالت و رجیستری درحافظه است: هر نام با دو بُعد
تحلیلی در رجیستری این فرایند ذخیره می‌شود (Stored یک
و NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و Checksum
از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی
با glob خودکار ext_*.py در mr.py است؛ mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: صفحهٔ بسته در
https://www.mathworks.com/help/matlab/beagleboneio.html
و رده‌های آن: اتصال در
https://www.mathworks.com/help/matlab/beagleboneioconnection-to-beaglebone-black-hardware.html
و LED در
https://www.mathworks.com/help/matlab/beagleboneioleds.html
و پین‌های GPIO در
https://www.mathworks.com/help/matlab/beagleboneiogpio-pins.html
و پورت سریال در
https://www.mathworks.com/help/matlab/beagleboneioserial-port.html
و رابط I2C در
https://www.mathworks.com/help/matlab/beagleboneioi2c-interface.html
و رابط SPI در
https://www.mathworks.com/help/matlab/beagleboneiospi-interface.html
و PWM در
https://www.mathworks.com/help/matlab/beagleboneiopwm.html
و ADC در
https://www.mathworks.com/help/matlab/beagleboneioadc.html
و وب‌کم در
https://www.mathworks.com/help/matlab/beagleboneiocamera-board.html
و لینوکس در
https://www.mathworks.com/help/matlab/beagleboneiolinux.html

فازینگ سه‌بذری (بذرهای ۸۷۱ و ۱۸۷۱ و ۲۸۷۱) در برابر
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

beaglebone، showAllPins، configureDigitalPin،
enableSerialPort، enableI2C، enableSPI، enablePWM،
writePWMFrequency.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱): writeRead.
از پیش حاضر (۲۴): clear و writeLED و showLEDs و
showPins و readDigitalPin و writeDigitalPin و
serialdev و read و write و i2cdev و scanI2CBus و
readRegister و writeRegister و spidev و
writePWMDutyCycle و writePWMVoltage و readVoltage و
webcam و snapshot و openShell و system و getFile و
putFile و deleteFile.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

beaglebones و showAllPinss و configureDigitalPins و
enableSerialPorts و enableI2Cs و enableSPIs و
enablePWMs و writePWMFrequencys و Beaglebone و
ShowAllPins و EnableI2C و EnablePWM؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال مستند
  برنمی‌گردد و Launched صفر است.
- D2: beaglebone و showAllPins فقط در رجیستری
  می‌نشینند و بردی متصل نمی‌شود و نموداری نمایش داده
  نمی‌شود؛ Launched صفر است.
- D3: configureDigitalPin فقط در رجیستری می‌نشیند و
  پین GPIO پیکربندی نمی‌شود؛ Connected صفر است.
- D4: enableSerialPort و enableI2C فقط در رجیستری
  می‌نشینند و رابطی فعال نمی‌شود؛ Connected صفر است.
- D5: enableSPI فقط در رجیستری می‌نشیند و رابط SPI
  فعال نمی‌شود؛ Connected صفر است.
- D6: enablePWM و writePWMFrequency فقط در رجیستری
  می‌نشینند و پینی فعال و فرکانسی نوشته نمی‌شود؛
  Connected صفر است.
- D7: توابع مستند شیء beaglebone می‌گیرند، نه دو بُعد
  تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): نام مستند writeRead ساخته
  نشد و هیچ برد یا پین واقعی‌ای شبیه‌سازی نمی‌شود؛
  Launched صفر است و صادقانه غایب است.
