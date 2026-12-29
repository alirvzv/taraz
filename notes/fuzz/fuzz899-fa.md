# گام ۸۹۹ — هستهٔ System Composer (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای داده‌شده به ترتیب سنجیده شدند و هر چهار
صادقانه کنار رفتند: Vehicle Dynamics Blockset در گام
۸۹۵ با نه نام سادهٔ مستند بررسی‌شده و هشت نام غایب
رد شده بود؛ Simulink Real-Time هسته‌اش ساخته شده
است (cat آن در ext_fuzz798 و ext_compat801 هست)؛
Motor Control Blockset در گام ۸۹۱ با شش نام مستند
همه mcb.* نقطه‌دار و صفر نام ساده رد شده بود؛ و
Powertrain Blockset در گام ۷۲۶ چون بیست نام سادهٔ
مستند تازه نمی‌داد و تقریباً سراسر بلوک Simulink
است رد شده بود. نامزد بعدی، System Composer، هرگز
به‌عنوان هسته ساخته نشده بود (cat آن در ext/ نیست؛
تنها اشاره‌اش در PHASES-fa.md یک بار و در گام ۶۷۴
به‌عنوان نامزد نقطه‌دار است و در DOCS-fa.md صفر
بار آمده) و بازشماری نام‌های سادهٔ روشی آن در صفحهٔ
رسمی Author Architecture Models در MathWorks
سی‌وشش نام داد و پیش از ساخت در برابر mr.BUILTINS
راستی‌آزمایی شد (جمع کل هنگام بررسی ۶۷۹۶ بود و با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً
۸ است): سی نام غایب بودند و شش نام از پیش حاضر
بودند، پس از آستانهٔ شانزده گذشت و برداشت پیشین
«سراسر نقطه‌دار» با این بازشماری اصلاح شد. این گام
هشت نام هسته را می‌سازد و بیست‌ودو نام مستند دیگر
غایب و در مانده است و ساخته نشد: linkToModel و addComponent و getComponent و addPort و getPort و getConnectorTo و setName و getShown و setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault.
قرارداد هر نام از مستندات رسمی MathWorks خوانده شد:
createArchitectureModel از مؤلفه مدل معماری می‌سازد؛
createArchitectureSubsystem از مؤلفه زیرسامانهٔ
معماری می‌سازد؛ inlineComponent معماری یا رفتار
ارجاعی را از مؤلفه برمی‌دارد؛ smartConnect مؤلفه‌های
برگزیده را با نام درگاه یا سیاست سفارشی خودکار وصل
می‌کند؛ getUnconnectedPorts درگاه‌های وصل‌نشده را
می‌گیرد؛ getQualifiedName نام واجدشرایط عنصر مدل را
می‌گیرد؛ addParameter به معماری پارامتر می‌افزاید؛
و resetToDefault مقدار پارامتر را به پیش‌فرض
برمی‌گرداند. موتور واقعی نیست: هیچ مدل معماری
ساخته نمی‌شود، هیچ مؤلفه یا درگاهی وصل نمی‌شود و
Launched و Connected همیشه صفرند و هیچ موفقیتی
جعل نشد؛ هستهٔ واقعی حالت و رجیستری درحافظه است:
هر نام با دو بُعد تحلیلی در رجیستری این فرایند
ذخیره می‌شود (Stored یک و NumModels شمار رکوردهای
همان جفت بُعد و NumType شمار همان نوع برای آن جفت)
و TotalParams و Checksum از ورودی‌ها با فرم بسته
بازمحاسبه می‌شوند، با Simulated یک. این مرز در D1
تا D8 ثبت است. سیم‌کشی با glob خودکار ext_*.py در
mr.py است؛ mr.py دست نخورد و وابستگی تازه‌ای
افزوده نشد.

منابع رسمی MathWorks: ساخت مدل‌های معماری در
https://UK.mathworks.com/help/systemcomposer/composition-basics.html
و سازمان‌دهی دادهٔ معماری در
https://www.mathworks.com/help/releases/R2023b/systemcomposer/model-management.html?s_tid=CRUX_lftnav

فازینگ سه‌بذری (بذرهای ۸۹۹ و ۱۸۹۹ و ۲۸۹۹) در برابر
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

createArchitectureModel، createArchitectureSubsystem، inlineComponent، smartConnect، getUnconnectedPorts، getQualifiedName، addParameter، resetToDefault.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۲۲): linkToModel و addComponent و getComponent و addPort و getPort و getConnectorTo و setName و getShown و setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault.
از پیش حاضر (۶): open و save و close و connect و
current و lookup.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در تست)

createArchitectureModels و createArchitectureSubsystems و inlineComponents و smartConnects و CreateArchitectureModel و CreateArchitectureSubsystem و InlineComponent و SmartConnect و GetUnconnectedPorts و GetQualifiedName و AddParameter و ResetToDefault؛ غیبتشان در تست
نگهبان پین شده است.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ مدل معماری
  مستند برنمی‌گردد و Launched صفر است.
- D2: createArchitectureModel فقط در رجیستری
  می‌نشیند و مدل معماری از مؤلفه ساخته نمی‌شود؛
  Launched صفر است.
- D3: createArchitectureSubsystem و inlineComponent
  فقط در رجیستری می‌نشینند و زیرسامانه‌ای ساخته یا
  ارجاعی برداشته نمی‌شود؛ Launched صفر است.
- D4: smartConnect و getUnconnectedPorts فقط در
  رجیستری می‌نشینند و مؤلفه یا درگاهی وصل یا خوانده
  نمی‌شود؛ Connected صفر است.
- D5: getQualifiedName فقط در رجیستری می‌نشیند و
  نام عنصر مدل واقعی خوانده نمی‌شود؛ Connected
  صفر است.
- D6: addParameter و resetToDefault فقط در
  رجیستری می‌نشینند و پارامتری افزوده یا بازنشانی
  نمی‌شود؛ Connected صفر است.
- D7: توابع مستند شیء معماری می‌گیرند، نه دو بُعد
  تحلیلی؛ Launched صفر است.
- D8 (مرز واقعی موتور): بیست‌ودو نام مستند
  linkToModel و addComponent و getComponent و addPort و getPort و getConnectorTo و setName و getShown و setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault
  ساخته نشدند و هیچ معماری‌ای شبیه‌سازی نمی‌شود؛
  Launched صفر است و صادقانه غایب‌اند.
