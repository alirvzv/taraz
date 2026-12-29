# گام ۹۰۳ — هستهٔ Simscape Multibody (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای داده‌شده به ترتیب سنجیده شدند و چهار
نامزد نخست صادقانه کنار رفتند، چون هسته‌شان پیش‌تر
ساخته شده است: Satellite Communications Toolbox در
گام ۶۴۶ با بیست‌وچهار نام در ext_fuzz646؛ Bluetooth
Toolbox در گام ۶۴۲ با بیست‌وچهار نام در ext_fuzz642؛
WLAN Toolbox در گام ۶۳۴ با بیست‌وچهار نام در
ext_fuzz634؛ و 5G Toolbox در گام ۶۳۰ با بیست‌وچهار
نام در ext_fuzz630 (cat آن «5G NR» است). نامزد بعدی،
Simscape Multibody، هرگز به‌عنوان هسته ساخته نشده
بود (cat آن در ext/ نیست؛ اشاره‌هایش در ext/ و
notes/ فقط نامزد ردشدهٔ گام‌های پیشین‌اند، با شمار
چهار نام ساده در گام ۸۹۱ و دو نام وارداتی در گام
۸۳۸، و در DOCS-fa.md صفر بار و در PHASES-fa.md یک
بار آمده است) و بازشماری نام‌های سادهٔ مستند آن در
صفحه‌های رسمی MathWorks — توابع بالای صفحه‌های
Bodies و Model Import و روش‌های سادهٔ کلاس‌های
simscape.multibody در صفحهٔ Multibody و RigidBody و
یادداشت‌های انتشار — بیست‌ویک نام داد و پیش از ساخت
در برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۶۸۱۲ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): هجده نام غایب بودند
و سه نام از پیش حاضر بودند، پس از آستانهٔ شانزده
گذشت و برداشت پیشین «تنها چهار نام ساده» با این
بازشماری روش‌ها اصلاح شد؛ نوبت به Model-Based
Calibration Toolbox نرسید. این گام هشت نام هسته را
می‌سازد و ده نام مستند دیگر غایب و در مانده است و
ساخته نشد: sm_lib و component و removeConnector و
addFrame و plotStructure و computeState و visualize
و jointPrimitivePaths و computeDynamics و
jointPrimitiveAcceleration. قرارداد هر نام از
مستندات رسمی MathWorks خوانده شد: smnew قالب مدل
Simscape Multibody و کتابخانهٔ بلوک را باز می‌کند؛
smimport از مدل CAD یا URDF یا Robotics System
Toolbox مدل Simscape Multibody می‌سازد؛
smexportonshape مدل اسمبلی CAD را از Onshape صادر
می‌کند؛ addConnector به شیء Multibody اتصال‌دهنده
می‌افزاید؛ compile شیء Multibody را کامپایل و
درستی معنایی‌اش را بررسی می‌کند؛ componentPaths
مسیرهای شیءهای مؤلفه را برمی‌گرداند؛ connectVia دو
اتصال‌دهنده را از راه شیء میانی پیوند می‌دهد؛ و
makeBlockDiagram از شیء Multibody مدل Simulink
می‌سازد. موتور واقعی نیست: هیچ مدل چندجسمی ساخته یا
وارد یا کامپایل نمی‌شود، هیچ اتصال‌دهنده‌ای پیوند
نمی‌خورد و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درحافظه است: هر نام با دو بُعد تحلیلی در رجیستری
این فرایند ذخیره می‌شود (Stored یک و NumModels شمار
رکوردهای همان جفت بُعد و NumType شمار همان نوع برای
آن جفت) و TotalParams و Checksum از ورودی‌ها با فرم
بسته بازمحاسبه می‌شوند، با Simulated یک. این مرز در
D1 تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py
در mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد.

منابع رسمی MathWorks: فهرست توابع دینامیک چندجسمی در
https://nl.mathworks.com/help/sm/referencelist.html?type=function&category=multibody-dynamics&s_tid=CRUX_topnav
و کلاس Multibody در
https://se.mathworks.com/help/sm/ref/simscape.multibody.multibody-class.html
و واردکردن مدل در
https://au.mathworks.com/help/sm/cad-import.html
و کلاس RigidBody در
https://www.mathworks.com/help/sm/ref/simscape.multibody.rigidbody-class.html

فازینگ سه‌بذری (بذرهای ۹۰۳ و ۱۹۰۳ و ۲۹۰۳) در برابر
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

smnew، smimport، smexportonshape، addConnector، compile، componentPaths، connectVia، makeBlockDiagram.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۰): sm_lib و component و removeConnector و addFrame و plotStructure و computeState و visualize و jointPrimitivePaths و computeDynamics و jointPrimitiveAcceleration.
از پیش حاضر (۳): addComponent و connect و disp.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

smnews و smimports و smexportonshapes و addConnectors و Smnew و Smimport و Smexportonshape و AddConnector و Compile و ComponentPaths و ConnectVia و MakeBlockDiagram؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مدل چندجسمی
  مستند برنمی‌گردد و Launched صفر است.
- D2: smnew و smimport فقط در رجیستری می‌نشینند و
  قالبی باز یا مدلی وارد نمی‌شود؛ Launched صفر است.
- D3: smexportonshape فقط در رجیستری می‌نشیند و
  اسمبلی CAD از Onshape صادر نمی‌شود؛ Connected
  صفر است.
- D4: addConnector و connectVia فقط در رجیستری
  می‌نشینند و اتصال‌دهنده‌ای افزوده یا پیوند
  نمی‌خورد؛ Connected صفر است.
- D5: compile و componentPaths فقط در رجیستری
  می‌نشینند و شیء Multibody کامپایل یا مسیر مؤلفه‌ای
  خوانده نمی‌شود؛ Connected صفر است.
- D6: makeBlockDiagram فقط در رجیستری می‌نشیند و
  مدل Simulink ساخته نمی‌شود؛ Launched صفر است.
- D7: توابع مستند آرگومان مدل و شیء و فایل می‌گیرند،
  نه دو بُعد تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): ده نام مستند sm_lib و
  component و removeConnector و addFrame و
  plotStructure و computeState و visualize و
  jointPrimitivePaths و computeDynamics و
  jointPrimitiveAcceleration ساخته نشدند و هیچ
  سامانهٔ چندجسمی‌ای شبیه‌سازی نمی‌شود؛ Launched
  صفر است و صادقانه غایب‌اند.
