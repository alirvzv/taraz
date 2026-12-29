# گام ۸۷۵ — هستهٔ Simulink Coder (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای فهرست ماندهٔ fuzz871 به ترتیب سنجیده شدند و
پنج نامزد نخست صادقانه رد شدند، چون هیچ‌یک به آستانهٔ
هشت نام سادهٔ مستند غایب نرسید، هرچند هر پنج در
PHASES-fa.md و DOCS-fa.md صفر بار آمده بودند:
LEGO MINDSTORMS NXT بستهٔ بلاک‌های Simulink منسوخ است
و مرجع تابع سادهٔ رسمی ندارد؛ Simulink Support Package
for Arduino Hardware فقط بلاک‌های چندواژه‌ای دارد و
گونهٔ MATLAB آن در گام ۷۴۶ ساخته شده است؛ ARM
Cortex-A تنها یک نام سادهٔ مستند دارد
(getQEMUEmulatorAddOn) و باقی بلاک است؛ Altera SoC
چهار نام ساده دارد (alterasoclib و intelsoc و
alterasoc و hdlHardwareSetup)؛ و Xilinx Zynq یک نام
ساده دارد (zynq) و باقی بلاک است. نامزد بعدی،
Simulink Coder، در هر دو سند صفر بار آمده و هرگز
به‌عنوان هسته ساخته نشده بود و به آستانه رسید، پس
نامزدهای بعدی لازم نشدند و به پس از این گام موکول
ماندند: IEC Certification Kit و DO Qualification Kit
و Polyspace Bug Finder و Simulink Report Generator و
Apple iOS Sensors. هیچ نامی از BeagleBone Black گام
۸۷۱ (beaglebone و showAllPins و configureDigitalPin و
enableSerialPort و enableI2C و enableSPI و enablePWM
و writePWMFrequency و ماندهٔ writeRead) در این گام
ساخته نمی‌شود. بازشماری رده‌های صفحهٔ رسمی MathWorks
سی‌وهفت نام سادهٔ مستند داد و پیش از ساخت در برابر
mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۷۰۰
بود و با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۸ است): پانزده نام غایب بودند و بیست‌ودو نام
از پیش حاضر بودند. این گام هشت نام هسته را می‌سازد و
هفت نام مستند دیگر غایب و در مانده است و ساخته نشد:
setModelParameter و setDeploymentType و
getModelVariantVariable و model_initialize و
model_reset و model_step و model_terminate. قرارداد هر
نام از مستندات رسمی MathWorks خوانده شد: switchTarget
فایل هدف سیستم را برای پیکربندی مدل عوض می‌کند؛
setDataDefault کلاس ذخیرهٔ پیش‌فرض ردهٔ دادهٔ مدل را
می‌نشاند؛ setInport پورت ورودی سطح ریشه را برای تولید
کد و فایل کالیبراسیون پیکربندی می‌کند؛ setOutport
پورت خروجی سطح ریشه را پیکربندی می‌کند؛ rsimgetrtp
ساختار پارامتر سراسری مدل را می‌دهد؛ rsimsetrtpparam
پارامترهای ساختار rtP را می‌نشاند؛
getModelVariantControl پیکربندی کد شیء
Simulink.VariantControl را از نگاشت‌های کد می‌خواند؛ و
setModelVariantControl همان شیء را برای تولید کد
پیکربندی می‌کند. موتور واقعی نیست: هیچ مدلی بار یا
کامپایل نمی‌شود، هیچ کدی تولید نمی‌شود، هیچ هدفی عوض
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه
است: هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت) و
TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1 تا
D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py
است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده نشد.

منابع رسمی MathWorks: فهرست توابع Simulink Coder در
https://ch.mathworks.com/help/rtw/referencelist.html?type=function&category=getting-started&s_tid=CRUX_topnav
و ردهٔ داده و واسط تابع در
https://www.mathworks.com/help/releases/R2023a/rtw/data0and-function-configuration.html
و شتاب شبیه‌سازی در
https://www.mathworks.com/help/releases/R2023a/rtw/accelerated-simulations.html?s_tid=CRUX_lftnav
و انتخاب فایل هدف در
https://wwW.mathworks.com/help/rtw/ug/select-a-target.html
و setModelVariantControl در
https://www.Mathworks.Com/help/rtw/ref/setmodelvariantcontrol.html
و نگاشت کد پارامترهای واریانت در
https://www.mathworks.com/help/rtw/ug/code-mappings-for-variant-parameters-in-model-workspace.html

فازینگ سه‌بذری (بذرهای ۸۷۵ و ۱۸۷۵ و ۲۸۷۵) در برابر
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

switchTarget، setDataDefault، setInport، setOutport،
rsimgetrtp، rsimsetrtpparam، getModelVariantControl،
setModelVariantControl.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۷): setModelParameter و
setDeploymentType و getModelVariantVariable و
model_initialize و model_reset و model_step و
model_terminate.
از پیش حاضر (۲۲): slbuild و codebuild و packNGo و
rtwrebuild و rtw_precompile_libs و addSignal و
getDataDefault و getDataStore و getInport و
getModelParameter و setDataStore و setState و find و
getFunction و setFunction و removeSignal و getOutport و
getSignal و setSignal و getDeploymentType و
setFunctionDefault و getFunctionDefault.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

switchTargets و setDataDefaults و setInports و
setOutports و rsimgetrtps و rsimsetrtpparams و
getModelVariantControls و setModelVariantControls و
SwitchTarget و SetDataDefault و SetInport و Rsimgetrtp؛
غیبتشان در تست نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء مدل یا
  نگاشت کد مستند برنمی‌گردد و Launched صفر است.
- D2: switchTarget فقط در رجیستری می‌نشیند و فایل
  هدف سیستمی عوض نمی‌شود؛ Launched صفر است.
- D3: setDataDefault فقط در رجیستری می‌نشیند و
  نگاشت کدی نوشته نمی‌شود؛ Connected صفر است.
- D4: setInport و setOutport فقط در رجیستری
  می‌نشینند و پورت ریشه‌ای پیکربندی نمی‌شود؛
  Connected صفر است.
- D5: rsimgetrtp فقط در رجیستری می‌نشیند و ساختار
  پارامتر مدلی خوانده نمی‌شود؛ Connected صفر است.
- D6: rsimsetrtpparam فقط در رجیستری می‌نشیند و
  پارامتر rtP نوشته نمی‌شود؛ Connected صفر است.
- D7: توابع مستند مدل یا شیء نگاشت کد می‌گیرند، نه
  دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): هفت نام مستند
  setModelParameter و setDeploymentType و
  getModelVariantVariable و model_initialize و
  model_reset و model_step و model_terminate ساخته
  نشدند و هیچ تولید کدی شبیه‌سازی نمی‌شود؛ Launched
  صفر است و صادقانه غایب‌اند.
