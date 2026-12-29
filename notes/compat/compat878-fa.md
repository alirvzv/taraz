# گام ۸۷۸ — سازگاری Simulink Coder (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz875-fa.md در
ext_compat878.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (هفت نام ماندهٔ گام ۸۷۵: setModelParameter و
setDeploymentType و getModelVariantVariable و
model_initialize و model_reset و model_step و
model_terminate، به‌همراه روش مستند شیء
coder.codedescriptor.CodeDescriptor در صفحات رسمی
MathWorks: getReferencedModelCodeDescriptor؛ غیبت هر
هشت نام پیش از ساخت در برابر mr.BUILTINS با جمع کل
۶۷۰۸ راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸
نام گام ۸۷۵)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz875، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (خوانده‌شده ۲۰۲۶-۱۲-۲۸):
فهرست توابع Simulink Coder در
https://ch.mathworks.com/help/rtw/referencelist.html?type=function&category=getting-started&s_tid=CRUX_topnav
و صفحهٔ coder.mapping.api.CodeMapping در
https://in.mathworks.com/help/rtw/ref/coder.mapping.api.codemapping.html
و صفحهٔ getReferencedModelCodeDescriptor در
https://kr.mathworks.com/help/rtw/ref/coder.codedescriptor.codedescriptor.getreferencedmodelcodedescriptor.html
سبد فازینگ گام ۸۷۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۷۵ ماند. هیچ مدلی بار
یا کامپایل نشد، هیچ کدی تولید نشد، هیچ فایل هدف
سیستمی عوض نشد، هیچ نگاشت کدی نوشته یا خوانده نشد،
هیچ پورت ریشه‌ای پیکربندی نشد، هیچ ساختار پارامتر
مدلی خوانده یا نوشته نشد، هیچ شیء VariantControl یا
VariantVariable پیکربندی یا خوانده نشد، هیچ تابع
ورودی تولیدشده‌ای اجرا نشد و هیچ توصیف‌گر کدی
برگردانده نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasCodegen همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام مدل و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۷۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء مدل یا نگاشت کد مستند و Launched صفر ماند و
سنجاق ماند.
D2 نیمه‌بسته: switchTarget میدان HasTargetFile
صفرِ صادقانه و شمار واقعیِ ورودی NumTargetFiles و
نشاندن سازگاری را دارد؛ فایل هدف سیستمی عوض نمی‌شود
و Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
setDataDefault میدان HasDataDefault صفرِ صادقانه و
شمار واقعیِ ورودی NumDataDefaults و نشاندن سازگاری
را دارد؛ نگاشت کدی نوشته نمی‌شود و Connected صفر
ماند و سنجاق ماند. D4 نیمه‌بسته: setInport و
setOutport میدان HasInport و HasOutport صفرِ صادقانه
و شمار واقعیِ ورودی NumInports و NumOutports و
نشاندن سازگاری را دارند؛ پورت ریشه‌ای پیکربندی
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: rsimgetrtp میدان HasRtpStructure
صفرِ صادقانه و شمار واقعیِ ورودی NumRtpStructures و
نشاندن سازگاری را دارد؛ ساختار پارامتر مدلی خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: rsimsetrtpparam میدان HasRtpParameter
صفرِ صادقانه و شمار واقعیِ ورودی NumRtpParameters و
نشاندن سازگاری را دارد؛ پارامتر rtP نوشته نمی‌شود و
Connected صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸
نام میدان NumNameValuePairs صفرِ صادقانه و نشاندن
سازگاری را دارند؛ مدل یا شیء نگاشت کد مستند را
نمی‌گیرند و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ سه نام مستند دیگر (getCodeDescriptor و
getReferencedModelNames و addPublishedModelArtifact)
در ماندهٔ برچسب‌خورده ماندند و ساخته نشدند و هیچ مدل
یا تولید کد واقعی‌ای شبیه‌سازی نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام مدل
و شمار رکورد می‌گیرند؛ مدلی بار نمی‌شود و کدی تولید
یا اجرا نمی‌شود و توصیف‌گر کدی خوانده نمی‌شود)، تفسیر
Dim1 در هر هشت override به‌صورت شمارهای ورودی، و
میدان‌های شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasCodegen و HasTargetFile و
NumTargetFiles و HasDataDefault و NumDataDefaults و
HasInport و NumInports و HasOutport و NumOutports و
HasRtpStructure و NumRtpStructures و HasRtpParameter
و NumRtpParameters و HasVariantControl و
NumVariantControls و HasVariantControlSetting و
NumVariantControlSettings و ModelNameLength و
NumModelParameters و HasModelParameter و
ModelParametersWritten و NumDeploymentTypes و
HasDeploymentType و DeploymentTypesWritten و
NumModelVariantVariables و HasModelVariantVariable و
ModelVariantVariablesRead و NumModelInitializations و
HasModelInitialize و ModelInitializationsRun و
NumModelResets و HasModelReset و ModelResetsRun و
NumModelSteps و HasModelStep و ModelStepsRun و
NumModelTerminations و HasModelTerminate و
ModelTerminationsRun و
NumReferencedModelCodeDescriptors و
HasReferencedModelCodeDescriptor و
ReferencedModelCodeDescriptorsRead و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz875 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۷۵ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۷۸ و ۱۸۷۸ و
۲۸۷۸، در برابر مرجع تحلیلی مستقل سبد گام ۸۷۵ و متن‌های
واقعی نوع و شیوه و موتور و شمارهای رجیستری سازگاری و
حساب واقعی نام‌های تازه و چک‌سام و صفرهای Launched و
Connected؛ بازاجرای سبد ۸۷۵: ۲۷۰ کیس و ۲۵٬۹۲۰ عنصر،
ناهمخوانی ۰.
نگهبان test_compat878: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، تعویض هدف، پیش‌فرض داده،
پیکربندی پورت، خواندن rtP، نوشتن rtP، نحو مستند،
مانده و مرز موتور) و test_fuzz875: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶
سنجاق.
