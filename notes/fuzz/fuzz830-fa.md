# گام ۸۳۰ — هستهٔ Signal Integrity Toolbox (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای صفرذکر صادقانه رد شدند: Trading Toolbox در
PHASES-fa.md و DOCS-fa.md صفر بار آمده، اما گام ۸۱۸ آن
را رد کرده بود و نام‌های هسته‌اش اکنون حاضرند، پس
ساختنش شمارش دوباره بود؛ OPC Toolbox صفر بار آمده،
اما هستهٔ OPC در گام ۷۳۰ زیر Industrial Communication
Toolbox ساخته شد و opcda و opchda حاضرند؛ Vision HDL
Toolbox صفر بار آمده، اما تنها نام سادهٔ مستندش
visionhdlsetup است و بقیه visionhdl.* نقطه‌دارند و به
هشت نمی‌رسد؛ Optimization Toolbox و Image Processing
Toolbox صفر بار آمده‌اند، اما نام‌های هسته‌شان چون
linprog و fmincon و imread و imresize از پیش حاضرند.
در برابر، Signal Integrity Toolbox در هر دو فایل صفر
بار آمده و هرگز ساخته نشده بود. از فهرست رسمی
MathWorks سی‌وشش نام سادهٔ مستند شمرده و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۵۱۳ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌ویک نام از پیش
حاضر بود (خانوادهٔ eye و jitter گام‌های SerDes) و
پانزده نام غایب. این گام هشت نام هسته را می‌سازد و
هفت نام مستند دیگر غایب و در مانده‌اند و ساخته نشدند:
SignalIntegrityState و SignalIntegritySolutionSpace و
bathtub و makeWave و sndr و plotStateye و
plotAveragingResults. قرارداد هر نام از مستندات رسمی
MathWorks خوانده شد: newSignalIntegrityProject پروژهٔ
پیوند سریال یا موازی تازه می‌سازد؛
SignalIntegrityProject شیء پروژه و
SignalIntegrityInterface شیء واسط و SignalIntegritySheet
شیء برگه و SignalIntegritySimulation شیء شبیه‌سازی و
SignalIntegrityWaveform شیء موج را از شیء والد
برمی‌گردانند؛ estimateStateye از پاسخ‌های پلهٔ مؤثر
چشم آماری می‌سازد؛ و tdr ناپیوستگی‌های امپدانس را از
پارامترهای S با TDR مشخص می‌کند. موتور واقعی نیست:
هیچ پروژه یا طراح پیوندی گشوده نمی‌شود، هیچ شبیه‌سازی
SPICE یا IBIS-AMI اجرا نمی‌شود و هیچ فایل Touchstone
خوانده نمی‌شود و Launched و Connected همیشه صفرند و
هیچ موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری این
فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

فازینگ سه‌بذری (بذرهای ۸۳۰ و ۱۸۳۰ و ۲۸۳۰) در برابر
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

newSignalIntegrityProject، SignalIntegrityProject،
SignalIntegrityInterface، SignalIntegritySheet،
SignalIntegritySimulation، SignalIntegrityWaveform،
estimateStateye، tdr.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

newSignalIntegrityProjects و SignalIntegrityProjects و
SignalIntegrityInterfaces و SignalIntegritySheets و
SignalIntegritySimulations و SignalIntegrityWaveforms و
estimateStateyes و tdrs و newsignalintegrityproject و
signalIntegrityProject و EstimateStateye و Tdr؛
غیبتشان در تست نگهبان پین شده است. نام‌های مستند
ساخته‌نشده (هفت نام SignalIntegrityState و
SignalIntegritySolutionSpace و bathtub و makeWave و
sndr و plotStateye و plotAveragingResults) در مانده
می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء پروژه یا
  واسط یا برگه یا شبیه‌سازی یا موج یا نتیجهٔ چشم و
  TDR مستند برنمی‌گردد و Launched صفر است.
- D2: newSignalIntegrityProject فقط در رجیستری
  می‌نشیند و پروژهٔ پیوند سریال یا موازی ساخته
  نمی‌شود؛ Launched صفر است.
- D3: SignalIntegrityProject و
  SignalIntegrityInterface و SignalIntegritySheet فقط
  در رجیستری می‌نشینند و به دادهٔ پروژهٔ واقعی وصل
  نیستند؛ Connected صفر است.
- D4: SignalIntegritySimulation و
  SignalIntegrityWaveform فقط در رجیستری می‌نشینند و
  جدول نتایج و موج واقعی ندارند؛ Connected صفر است.
- D5: estimateStateye فقط در رجیستری می‌نشیند و چشم
  آماری از پاسخ‌های پله ساخته نمی‌شود؛ Connected
  صفر است.
- D6: tdr فقط در رجیستری می‌نشیند و پارامتر S یا
  فایل Touchstone خوانده نمی‌شود و ناپیوستگی امپدانس
  مشخص نمی‌گردد؛ Connected صفر است.
- D7: سازنده‌های مستند نام پروژه و شیء والد و گزینهٔ
  نام-مقدار می‌گیرند، نه دو بُعد تحلیلی؛ Launched
  صفر است.
- D8 (مرز واقعی موتور): هفت نام مستند
  SignalIntegrityState و SignalIntegritySolutionSpace
  و bathtub و makeWave و sndr و plotStateye و
  plotAveragingResults ساخته نشدند و هیچ شبیه‌سازی
  واقعی‌ای انجام نمی‌شود؛ Launched صفر است و هیچ‌یک
  شبیه‌سازی نشدند و صادقانه غایب‌اند.
