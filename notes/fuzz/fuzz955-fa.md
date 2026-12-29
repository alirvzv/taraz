# گام ۹۵۵ — هستهٔ Communications Toolbox Support Package for Analog Devices ADALM-Pluto Radio (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای نزدیک صف از آستانهٔ هشت نگذشتند:
Simulink Check یک، Wireless HDL Toolbox دو، MATLAB
Coder سه، Motor Control Blockset صفر و Simulink
Desktop Real-Time و Vision HDL Toolbox هر یک شش نام
سادهٔ مستند غایب (بازشماری گام ۹۴۳ و تأیید گام ۹۴۷).
نامزدهای تازهٔ این گام نیز صادقانه سنجیده و رد شدند:
MATLAB Support Package for Ryze Tello Drones با
بیست‌ودو نام سادهٔ مستند یکتا تنها سه نام غایب داشت
(ryze و ryzelist و ryzesetup؛ نوزده نام دیگر از
Parrot حاضر بود)، MATLAB Support Package for USB
Webcams با شش نام تنها یک نام غایب (webcamlist)،
MATLAB Support Package for IP Cameras با چهار نام
تنها یک نام غایب (ipcam)، MATLAB Support Package
for Apple iOS Sensors با دوازده نام صفر نام غایب،
Image Acquisition Toolbox Support Package for GigE
Vision Hardware با هفت نام سه نام غایب
(gigecamlist و gigecam و executeCommand) و
ThingSpeak با دو نام مستند (thingSpeakRead و
thingSpeakWrite) هر دو غایب اما زیر آستانه بود.
خانواده‌های هسته‌شده در notes/fuzz/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: Communications Toolbox
Support Package for Analog Devices ADALM-Pluto
Radio که هرگز به‌عنوان هسته ساخته نشده بود؛
بازشماری صفحات رسمی دسته‌های آن (Installation and
Setup چهار مدخل، Radio Configuration هشت مدخل و
Radio I/O شش مدخل؛ دسته‌های دیگر فهرست تابع ندارند)
هجده مدخل داد که با حذف تکرارها ده نام سادهٔ مستند
یکتاست، و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۷۰۲۰ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): هشت نام غایب و دو نام از پیش حاضر (info و
capture) بود، پس دقیقاً به آستانهٔ هشت رسید. این گام
هر هشت نام غایب را می‌سازد و هیچ نام مستند غایب
دیگری مانده نیست؛ دو نام حاضر info و capture ساخته
نشدند. قرارداد هر نام از مستندات رسمی MathWorks
خوانده شد: findsdr وضعیت رادیوهای نرم‌افزارتعریف‌شدهٔ متصل به رایانهٔ میزبان را گزارش می‌کند؛ configurePlutoRadio سفت‌افزار رادیوی ADALM-PLUTO را پیکربندی می‌کند؛ findPlutoRadio اطلاعات رادیوهای متصل را گزارش می‌کند؛ sdrdev شیء رادیو برای سخت‌افزار رادیویی مشخص می‌سازد؛ sdrrx شیء سامانهٔ گیرنده برای سخت‌افزار رادیویی می‌سازد؛ sdrtx شیء سامانهٔ فرستنده برای سخت‌افزار رادیویی می‌سازد؛ designCustomFilter فیلتر سفارشی برای تراشهٔ RF مدل AD936x طراحی می‌کند؛ transmitRepeat شکل‌موج را در رادیو بار می‌کند و پیوسته از راه هوا می‌فرستد.
موتور واقعی نیست: هیچ رادیویی جست‌وجو یا پیکربندی
نمی‌شود، هیچ شیء رادیو یا گیرنده یا فرستنده‌ای ساخته
نمی‌شود، هیچ فیلتری طراحی و هیچ شکل‌موجی فرستاده
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درون‌حافظه‌ای است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType شمار
همان نوع برای آن جفت) و TotalParams و Checksum از
ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با Simulated
یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با glob
خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده هیچ
نام مستند غایبی مانده نیست (info و capture از پیش
حاضرند)؛ و نامزدهای ردشدهٔ این گام با شمارشان ثبت‌اند
تا بازشماری روش‌ها در آینده اصلاحشان کند: Ryze Tello
با سه نام غایب، GigE Vision با سه نام غایب، ThingSpeak
با دو نام غایب، USB Webcams و IP Cameras هر یک با یک
نام غایب و Apple iOS Sensors با صفر نام غایب؛ و
نامزدهای ردشدهٔ صف (Simulink Desktop Real-Time و
Vision HDL Toolbox با شش نام سادهٔ غایب نزدیک‌ترین
بی‌هسته‌ها و Motor Control Blockset با صفر نام سادهٔ
مستند) همچنان بی‌هسته‌اند.

فازینگ سه‌بذری (بذرهای ۹۵۵ و ۱۹۵۵ و ۲۹۵۵) در
اسکریپت fuzz/fuzz955_pluto_radio.py و در تست نگهبان
در برابر مرجع مستقل اجرا شد: در هر کیس جفت‌بُعد
تازه و بُعد دوم تصادفی ساخته شد و هر هشت نام با کد
نوع و بُعدها و TotalParams و چک‌سام و شمارهای
رجیستری سنجیده شد؛ مرجع فرم بستهٔ مستقل پایتون
خالص است و ماژول ext را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد. تست نگهبان ۱۳ تست دارد:
۵ سبز و ۸ expectedFailure برای D1 تا D8.

## نام‌های افزوده (۸)

findsdr، configurePlutoRadio، findPlutoRadio، sdrdev، sdrrx، sdrtx، designCustomFilter، transmitRepeat.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۰): هیچ‌کدام؛ هر هشت نام غایب ساخته شد.
از پیش حاضر (۲): info و capture.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

findsdrs و configurePlutoRadios و findPlutoRadios و sdrdevs و sdrrxs و sdrtxs و designCustomFilters و transmitRepeats و findsdrx و sdrdevx و sdrrxx و transmitRepeatx؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ گزارش وضعیت رادیوهای SDR متصل مستند برنمی‌گردد و Connected صفر است.
- D2: configurePlutoRadio فقط در رجیستری می‌نشیند و هیچ سفت‌افزار رادیویی پیکربندی نمی‌شود؛ Connected صفر است.
- D3: findPlutoRadio فقط در رجیستری می‌نشیند و هیچ رادیوی متصلی جست‌وجو و گزارش نمی‌شود؛ Connected صفر است.
- D4: sdrdev فقط در رجیستری می‌نشیند و هیچ شیء رادیویی ساخته نمی‌شود؛ Connected صفر است.
- D5: sdrrx فقط در رجیستری می‌نشیند و هیچ شیء سامانهٔ گیرنده‌ای ساخته نمی‌شود؛ Launched صفر است.
- D6: sdrtx فقط در رجیستری می‌نشیند و هیچ شیء سامانهٔ فرستنده‌ای ساخته نمی‌شود؛ Launched صفر است.
- D7: designCustomFilter فقط در رجیستری می‌نشیند و هیچ فیلتر سفارشی برای تراشهٔ AD936x طراحی نمی‌شود؛ توابع مستند پارامترهای رادیو و فیلتر می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8: (مرز واقعی موتور): transmitRepeat فقط در رجیستری می‌نشیند و هیچ شکل‌موجی بار یا از راه هوا فرستاده نمی‌شود، هیچ نام مستند غایب دیگری مانده نیست و هیچ رادیوی ADALM-PLUTO واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
