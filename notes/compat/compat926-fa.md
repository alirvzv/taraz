# گام ۹۲۶ — سازگاری Simscape (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz923-fa.md در
ext_compat926.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از مانده‌های گام ۹۲۳
(ssc_build و ssc_mirror و ssc_protect و sl_postprocess
و ssc_clean و ssc_update و subsystem2ssc و ssc_new؛
غیبت هر هشت نام پیش از ساخت در برابر mr.BUILTINS با
جمع کل ۶۹۰۰ راستی‌آزمایی شد و جمع با لاین‌های موازی
در حرکت است؛ افزودهٔ این فایل دقیقاً ۸ است و پنج نام
مستند دیگر ماندهٔ گام ۹۲۳ — pm_adddimension و
pm_addunit و pm_getdimensions و pm_getunits و value —
صادقانه غایب ماندند و ساخته نشدند) و ۸ override (هر ۸
نام گام ۹۲۳)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz923، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): صفحهٔ استقرار فایل Simscape در
https://in.mathworks.com/help/releases/R2026b/simscape/simscape-file-deployment.html
و صفحهٔ ابزارهای مدل‌سازی در
https://in.mathworks.com/help/simscape/modeling-environment-and-interface.html
قراردادها: ssc_build از مجموعهٔ فایل‌های Simscape
کتابخانهٔ سفارشی می‌سازد؛ ssc_mirror آینهٔ محافظت‌شدهٔ
کتابخانهٔ فایل‌های Simscape می‌سازد؛ ssc_protect از
فایل‌های منبع فایل محافظت‌شده تولید می‌کند؛
sl_postprocess هنگام ساخت کتابخانهٔ بلوک سفارشی
سفارشی‌سازی پس‌پردازشی انجام می‌دهد؛ ssc_clean همهٔ
فایل‌های مشتق فرایند ساخت کتابخانه را پاک می‌کند؛
ssc_update فایل‌های مؤلفهٔ Simscape را برای نحو تازه
به‌روز می‌کند؛ subsystem2ssc زیرسامانهٔ دارای
بلوک‌های Simscape را به فایل یا فایل‌های Simscape
هم‌ارز تبدیل می‌کند؛ ssc_new مدل Simscape تازه‌ای با
بلوک‌های لازم و پرکاربرد می‌سازد.
سبد فازینگ گام ۹۲۳ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۲۳ ماند. هیچ مدل یا
فایلی ساخته نشد، هیچ کتابخانه‌ای ساخته یا آینه یا
محافظت یا پاک نشد، هیچ کاوشگر نتایجی باز نشد، هیچ
اطلاعات گذر از صفری چاپ نشد و هیچ موفقیتی جعل نشد:
Launched و Connected و HasSimscapeEngineAccess همیشه
صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۲۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل یا فایل مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: sscnew و sscnewfile میدان
HasCreatedModel و HasCreatedFile صفرِ صادقانه و شمار
واقعیِ ورودی NumCreatedModels و NumCreatedFiles و
نشاندن سازگاری را دارند؛ مدل یا فایل Simscape ساخته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: sscbuild و sscmirror و sscprotect
میدان HasBuiltLibrary و HasCreatedMirror و
HasProtectedFiles صفرِ صادقانه و شمار واقعیِ ورودی
NumBuiltLibraries و NumCreatedMirrors و
NumProtectedFileSets و نشاندن سازگاری را دارند؛
کتابخانه‌ای ساخته یا آینه یا محافظت نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: sscclean میدان HasCleanedDerivedFiles
صفرِ صادقانه و شمار واقعیِ ورودی
NumCleanedDerivedFileSets و نشاندن سازگاری را دارد؛
فایل مشتقی پاک نمی‌شود و Launched صفر ماند و سنجاق
ماند.
D5 نیمه‌بسته: sscexplore میدان HasOpenedExplorer
صفرِ صادقانه و شمار واقعیِ ورودی NumOpenedExplorers
و نشاندن سازگاری را دارد؛ کاوشگر نتایجی باز نمی‌شود
و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: sscprintzcs میدان
HasPrintedZeroCrossings صفرِ صادقانه و شمار واقعیِ
ورودی NumPrintedZeroCrossingSets و نشاندن سازگاری را
دارد؛ اطلاعات گذر از صفری چاپ نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و شمارهای واقعیِ ورودی و نشاندن سازگاری
را دارند؛ آرگومان نام مدل و فایل و فضای نام و گرهٔ
ثبت دادهٔ مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند ماندهٔ گام ۹۲۳ ساخته شد
و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ پنج نام مستند
دیگر صادقانه غایب ماندند و هیچ موتور Simscape واقعی
برقرار نمی‌شود و Launched و Connected صفر ماندند و
سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ کتابخانه‌ای ساخته یا آینه
یا محافظت یا پاک نمی‌شود و سفارشی‌سازی پس‌پردازشی
انجام نمی‌شود و فایل مؤلفه‌ای به‌روز نمی‌شود و
زیرسامانه‌ای تبدیل نمی‌شود و مدل تازه‌ای ساخته
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatSimscape و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasSimscapeEngineAccess و
HasCreatedModel و NumCreatedModels و HasCreatedFile و
NumCreatedFiles و HasBuiltLibrary و NumBuiltLibraries
و HasCreatedMirror و NumCreatedMirrors و
HasProtectedFiles و NumProtectedFileSets و
HasCleanedDerivedFiles و NumCleanedDerivedFileSets و
HasOpenedExplorer و NumOpenedExplorers و
HasPrintedZeroCrossings و NumPrintedZeroCrossingSets و
TargetNameLength و NumBuiltCustomLibraries و
HasBuiltCustomLibrary و CustomLibrariesBuilt و
NumCreatedProtectedMirrors و HasCreatedProtectedMirror
و ProtectedMirrorsCreated و NumGeneratedProtectedFiles
و HasGeneratedProtectedFile و ProtectedFilesGenerated
و NumPostprocessedLibraries و HasPostprocessedLibrary
و LibrariesPostprocessed و
NumCleanedLibraryDerivedFiles و
HasCleanedLibraryDerivedFile و
LibraryDerivedFilesCleaned و NumUpdatedComponentFiles و
HasUpdatedComponentFile و ComponentFilesUpdated و
NumConvertedSubsystems و HasConvertedSubsystem و
SubsystemsConverted و NumCreatedNewModels و
HasCreatedNewModel و NewModelsCreated و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz923 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۲۳ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۲۶ و ۱۹۲۶ و
۲۹۲۶، در برابر مرجع تحلیلی مستقل سبد گام ۹۲۳ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۲۳: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat926: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، ساخت مدل و فایل، ساخت و آینه و
محافظت کتابخانه، پاک‌سازی، کاوشگر، چاپ گذر از صفر،
آرگومان مستند، مانده و مرز موتور) و test_fuzz923: ۱۳
تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز
و ۱۶ سنجاق.
