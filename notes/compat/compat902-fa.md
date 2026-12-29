# گام ۹۰۲ — سازگاری System Composer (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz899-fa.md در
ext_compat902.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ بیست‌ودونامی گام ۸۹۹
(linkToModel و addComponent و getComponent و addPort و getPort و getConnectorTo و setName و getShown؛
غیبت هر بیست‌ودو نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۸۰۴ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و جمع پس از آن ۶۸۱۲ شد و چهارده نام
setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault
از ماندهٔ گام ۸۹۹ صادقانه غایب ماندند و ساخته
نشدند) و ۸ override (هر ۸ نام گام ۸۹۹)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz899، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌ها
(خوانده‌شده در گام ۸۹۹): ساخت مدل‌های معماری در
https://UK.mathworks.com/help/systemcomposer/composition-basics.html
و سازمان‌دهی دادهٔ معماری در
https://www.mathworks.com/help/releases/R2023b/systemcomposer/model-management.html?s_tid=CRUX_lftnav
سبد فازینگ گام ۸۹۹ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۹۹ ماند. هیچ مدل
معماری ساخته نشد، هیچ مؤلفه یا درگاهی وصل یا خوانده
نشد، هیچ پارامتری افزوده یا بازنشانی نشد و هیچ
موفقیتی جعل نشد: Launched و Connected و
HasArchitectureAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۹۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل معماری مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: createArchitectureModel میدان
HasArchitectureModel صفرِ صادقانه و شمار واقعیِ ورودی
NumArchitectureModels و نشاندن سازگاری را دارد؛ مدل
معماری از مؤلفه ساخته نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: createArchitectureSubsystem
و inlineComponent میدان HasArchitectureSubsystem و
HasInlinedComponent صفرِ صادقانه و شمار واقعیِ ورودی
NumArchitectureSubsystems و NumInlinedComponents و
نشاندن سازگاری را دارند؛ زیرسامانه‌ای ساخته یا ارجاعی
برداشته نمی‌شود و Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: smartConnect و getUnconnectedPorts
میدان HasSmartConnection و HasUnconnectedPorts
صفرِ صادقانه و شمار واقعیِ ورودی NumSmartConnections
و NumUnconnectedPortQueries و نشاندن سازگاری را
دارند؛ مؤلفه یا درگاهی وصل یا خوانده نمی‌شود و
Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: getQualifiedName میدان HasQualifiedName
صفرِ صادقانه و شمار واقعیِ ورودی NumQualifiedNames و
نشاندن سازگاری را دارد؛ نام عنصر مدل واقعی خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: addParameter و resetToDefault میدان
HasAddedParameter و HasResetParameter صفرِ صادقانه و
شمار واقعیِ ورودی NumAddedParameters و
NumResetParameters و نشاندن سازگاری را دارند؛
پارامتری افزوده یا بازنشانی نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ شیء معماری
مستند را نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ چهارده نام
setShown و getSmartConnectPolicy و setSmartConnectPolicy و IsAdapterComponent و setMaskImage و destroy و getParameter و getParameterPromotedFrom و getEvaluatedParameterValue و getParameterNames و getParameterValue و setParameterValue و setUnit و resetParameterToDefault
صادقانه غایب ماندند و هیچ معماری‌ای شبیه‌سازی
نمی‌شود و Launched و Connected صفر ماندند و سنجاق
ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ پیوندی به مدلی ساخته
نمی‌شود و مؤلفه یا درگاهی افزوده یا خوانده نمی‌شود و
رابطی خوانده نمی‌شود و نامی نهاده نمی‌شود و وضعیت
نمایانی خوانده نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و HasCompatArchitecture و NumCompatSettings و TotalNumModels و NumNameValuePairs و HasArchitectureAccess و HasArchitectureModel و NumArchitectureModels و HasArchitectureSubsystem و NumArchitectureSubsystems و HasInlinedComponent و NumInlinedComponents و HasSmartConnection و NumSmartConnections و HasUnconnectedPorts و NumUnconnectedPortQueries و HasQualifiedName و NumQualifiedNames و HasAddedParameter و NumAddedParameters و HasResetParameter و NumResetParameters و TargetNameLength و NumModelLinks و HasModelLink و ModelLinksPerformed و NumAddedComponents و HasAddedComponent و ComponentsAdded و NumComponentsRead و HasComponent و ComponentsRead و NumAddedPorts و HasAddedPort و PortsAdded و NumPortsRead و HasPort و PortsRead و NumConnectorsRead و HasConnector و ConnectorsRead و NumNamesSet و HasSetName و NamesSet و NumShownRead و HasShown و ShownRead و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر
هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz899 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۹۹ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۰۲ و ۱۹۰۲ و
۲۹۰۲، در برابر مرجع تحلیلی مستقل سبد گام ۸۹۹ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۸۹۹: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat902: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، ساخت مدل معماری، ساخت زیرسامانه
و درون‌خطی‌کردن، اتصال، نام واجدشرایط، پارامتر، نحو
مستند، مانده و مرز موتور) و test_fuzz899: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
