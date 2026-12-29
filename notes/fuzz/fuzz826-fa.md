# گام ۸۲۶ — هستهٔ HDL Verifier (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزد نخست Trading Toolbox در PHASES-fa.md و
DOCS-fa.md صفر بار آمده، اما گام ۸۱۸ آن را صادقانه رد
کرده بود و نام‌های هسته‌اش bloombergEMSX و createOrder
اکنون در ext_compat817 حاضرند و emsx و xtrader
مانده‌های D8 گام ۸۱۴ Datafeed هستند، پس ساختنشان زیر
این نام شمارش دوباره بود؛ نامزدهای بعدی نیز ساخته
شده‌اند: Database Toolbox در گام ۶۵۰ و Text Analytics
Toolbox در گام ۴۵۸ و Risk Management Toolbox در گام
۵۹۴ و Vehicle Network Toolbox در گام ۵۵۸. در برابر،
HDL Verifier در هر دو فایل صفر بار آمده و هرگز ساخته
نشده بود. از فهرست رسمی MathWorks بیست‌وچهار نام سادهٔ
مستند شمرده و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۴۹۷ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است): هر بیست‌وچهار نام غایب بود. این گام هشت نام هسته
را می‌سازد و شانزده نام مستند دیگر غایب و در مانده‌اند
و ساخته نشدند: mvl2dec و notifyMatlabServer و
hdlsimmatlab و hdlsimmatlabsysobj و matlabcp و matlabtb
و vsimmatlab و vsimmatlabsysobj و breakHdlSim و
cosimulationConfiguration و hdlsimulink و tclHdlSim و
vsimulink و filProgramFPGA و cosimWizard و filWizard.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
hdlcosim شیء System از نوع HDLCosimulation می‌سازد؛
vsim شبیه‌ساز ModelSim و nclaunch شبیه‌ساز Cadence
Xcelium و launchVCS شبیه‌ساز Synopsys VCS را برای
HDL Verifier آغاز و پیکربندی می‌کنند؛ hdldaemon سرور
MATLAB پشتیبان برهم‌کنش با شبیه‌ساز HDL را کنترل
می‌کند؛ pingHdlSim هم‌شبیه‌سازی را تا آماده‌شدن
شبیه‌ساز HDL نگه می‌دارد؛ waitForHdlClient تا رسیدن
شناسهٔ رویداد مشخص یا سررسید مهلت می‌ماند؛ و dec2mvl
عدد دهدهی را به بردار نویسه‌ای دودویی بدل می‌کند.
موتور هم‌شبیه‌سازی واقعی نیست: هیچ شبیه‌ساز HDL آغاز
نمی‌شود، هیچ سروری برپا و هیچ اتصالی برقرار نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی جعل
نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است: هر نام با
دو بُعد تحلیلی در رجیستری این فرایند ذخیره می‌شود
(Stored یک و NumModels شمار رکوردهای همان جفت بُعد و
NumType شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه می‌شوند، با
Simulated یک. این مرز در D1 تا D8 ثبت است. سیم‌کشی با
glob خودکار ext_*.py در mr.py است؛ mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد.

فازینگ سه‌بذری (بذرهای ۸۲۶ و ۱۸۲۶ و ۲۸۲۶) در برابر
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

hdlcosim، vsim، nclaunch، launchVCS، hdldaemon،
pingHdlSim، waitForHdlClient، dec2mvl.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

hdlcosims و vsims و nclaunchs و launchVCSs و
hdldaemons و pingHdlSims و waitForHdlClients و
dec2mvls و Hdlcosim و Vsim و Nclaunch و Hdldaemon؛
غیبتشان در تست نگهبان پین شده است. نام‌های مستند
ساخته‌نشده (شانزده نام mvl2dec و notifyMatlabServer و
hdlsimmatlab و hdlsimmatlabsysobj و matlabcp و matlabtb
و vsimmatlab و vsimmatlabsysobj و breakHdlSim و
cosimulationConfiguration و hdlsimulink و tclHdlSim و
vsimulink و filProgramFPGA و cosimWizard و filWizard)
در مانده می‌مانند.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء System یا
  دستهٔ آغاز یا بردار نویسه‌ای مستند برنمی‌گردد و
  Launched صفر است.
- D2: hdlcosim فقط در رجیستری می‌نشیند و شیء
  HDLCosimulation با ویژگی‌های نام‌دار ساخته نمی‌شود؛
  Launched صفر است.
- D3: vsim و nclaunch و launchVCS فقط در رجیستری
  می‌نشینند و هیچ شبیه‌ساز ModelSim یا Xcelium یا
  VCS آغاز نمی‌شود؛ Launched صفر است.
- D4: hdldaemon فقط در رجیستری می‌نشیند و سرور
  MATLAB روی حافظهٔ مشترک یا سوکت برپا نمی‌شود؛
  Connected صفر است.
- D5: pingHdlSim و waitForHdlClient فقط در رجیستری
  می‌نشینند و بر رویداد شبیه‌ساز زنده نگه نمی‌دارند؛
  Connected صفر است.
- D6: dec2mvl فقط در رجیستری می‌نشیند و بردار
  نویسه‌ای دودویی برنمی‌گرداند؛ Connected صفر است.
- D7: آغازگرهای مستند گزینهٔ رشته‌ای و نام-مقدار
  می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): شانزده نام مستند mvl2dec و
  notifyMatlabServer و hdlsimmatlab و
  hdlsimmatlabsysobj و matlabcp و matlabtb و
  vsimmatlab و vsimmatlabsysobj و breakHdlSim و
  cosimulationConfiguration و hdlsimulink و tclHdlSim
  و vsimulink و filProgramFPGA و cosimWizard و
  filWizard ساخته نشدند و هیچ هم‌شبیه‌سازی واقعی‌ای
  انجام نمی‌شود؛ Launched صفر است و هیچ‌یک
  شبیه‌سازی نشدند و صادقانه غایب‌اند.
