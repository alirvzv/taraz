# گام ۹۱۸ — سازگاری Spreadsheet Link (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz915-fa.md در
ext_compat918.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks (پنج ماندهٔ گام ۹۱۵:
MLAppendMatrix و MLOpen و MLClose و MLDeleteMatrix و MLShowMatlabErrors،
به‌علاوهٔ MLAutoStart و MLStartDir و MLUseFullDesktop،
سه نام مستند رسمی دیگر Spreadsheet Link از فهرست
Customization — آغاز خودکار MATLAB و پوشهٔ کاری پس از
آغاز و دسکتاپ کامل یا پنجرهٔ فرمان؛ غیبت هر هشت نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۸۶۸
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است و پنج نام مستند
MLProgramId و MLMissingDataAsNaN و MLUseCellArray و matlabinit و matlabfcn
صادقانه غایب ماندند و ساخته نشدند) و ۸ override (هر
۸ نام گام ۹۱۵)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz915، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): فهرست Customization در
https://WWW.mathworks.com/help/exlink/customization-1.html
و MLAppendMatrix در
https://ch.mathworks.com/help/exlink/mlappendmatrix.html
و MLAutoStart در
https://in.mathworks.com/help/exlink/mlautostart.html
و MLUseCellArray در
https://au.mathworks.com/help/exlink/mlusecellarray.html
و خطاهای سلول کاربرگ در
https://se.mathworks.com/help/exlink/worksheet-cell-errors.html
قراردادها: MLAppendMatrix دادهٔ کاربرگ Excel را به
ماتریس MATLAB می‌افزاید یا آن را می‌سازد؛ MLOpen
اتصال به MATLAB را برقرار یا راستی‌آزمایی می‌کند؛
MLClose اتصال را می‌بندد؛ MLDeleteMatrix ماتریس
MATLAB را حذف می‌کند؛ MLShowMatlabErrors نمایش خطای
کامل MATLAB را تنظیم می‌کند؛ MLAutoStart آغاز خودکار
MATLAB را تنظیم می‌کند؛ MLStartDir پوشهٔ کاری MATLAB
پس از آغاز را مشخص می‌کند؛ MLUseFullDesktop استفاده
از دسکتاپ کامل MATLAB یا پنجرهٔ فرمان را مشخص
می‌کند.
سبد فازینگ گام ۹۱۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۱۵ ماند. هیچ اتصال
Excel واقعی برقرار نشد، هیچ داده یا متغیری خوانده یا
نوشته نشد، هیچ رشتهٔ فرمانی اجرا و هیچ شکلی در
کاربرگ نشانده نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasExcelAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۱۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه داده یا متغیر مستند و Launched صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: MLPutMatrix و MLPutVar میدان
HasWrittenMatrix و HasSentVariable صفرِ صادقانه و
شمار واقعیِ ورودی NumWrittenMatrices و
NumSentVariables و نشاندن سازگاری را دارند؛ ماتریس
یا متغیری در Excel نوشته نمی‌شود و Launched صفر ماند
و سنجاق ماند.
D3 نیمه‌بسته: MLGetMatrix میدان HasReadMatrix
صفرِ صادقانه و شمار واقعیِ ورودی NumReadMatrices و
نشاندن سازگاری را دارد؛ داده‌ای از کاربرگ خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: MLGetVar میدان HasFetchedVariable
صفرِ صادقانه و شمار واقعیِ ورودی NumFetchedVariables
و نشاندن سازگاری را دارد؛ متغیری از Excel آورده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: MLPutRanges میدان HasWrittenRanges
صفرِ صادقانه و شمار واقعیِ ورودی NumWrittenRanges و
نشاندن سازگاری را دارد؛ محدوده‌ای در کاربرگ نوشته
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: MLEvalString میدان
HasEvaluatedCommand صفرِ صادقانه و شمار واقعیِ ورودی
NumEvaluatedCommands و نشاندن سازگاری را دارد؛
رشتهٔ فرمانی اجرا نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D7 نیمه‌بسته: MLGetFigure و MatlabRequest میدان
HasPlacedFigure و HasRegisteredRequest صفرِ صادقانه
و شمار واقعیِ ورودی NumPlacedFigures و
NumRegisteredRequests و نشاندن سازگاری را دارند و هر
۸ نام میدان NumNameValuePairs صفرِ صادقانه دارند؛
شکلی در کاربرگ نشانده نمی‌شود و درخواست اجرایی به
Excel نمی‌رسد و آرگومان نام متغیر و محدوده و رشتهٔ
فرمان مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند (پنج ماندهٔ گام ۹۱۵ و
MLAutoStart و MLStartDir و MLUseFullDesktop) ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ پنج نام مستند
MLProgramId و MLMissingDataAsNaN و MLUseCellArray و
matlabinit و matlabfcn صادقانه غایب ماندند و هیچ
اتصال Excel واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ داده‌ای افزوده نمی‌شود و
اتصالی گشوده یا بسته نمی‌شود و ماتریسی حذف نمی‌شود و
تنظیم نمایش خطا یا آغاز خودکار یا پوشهٔ آغاز یا
دسکتاپ کامل اعمال نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatSpreadsheetLink و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasExcelAccess
و HasWrittenMatrix و NumWrittenMatrices و
HasSentVariable و NumSentVariables و HasReadMatrix
و NumReadMatrices و HasFetchedVariable و
NumFetchedVariables و HasWrittenRanges و
NumWrittenRanges و HasEvaluatedCommand و
NumEvaluatedCommands و HasPlacedFigure و
NumPlacedFigures و HasRegisteredRequest و
NumRegisteredRequests و TargetNameLength و
NumAppendedMatrices و HasAppendedMatrix و
MatricesAppended و NumOpenedConnections و
HasOpenedConnection و ConnectionsOpened و
NumClosedConnections و HasClosedConnection و
ConnectionsClosed و NumDeletedMatrices و
HasDeletedMatrix و MatricesDeleted و
NumErrorDisplaySettings و HasErrorDisplaySetting و
ErrorDisplaySettingsApplied و NumAutoStartSettings
و HasAutoStartSetting و AutoStartSettingsApplied و
NumStartDirSettings و HasStartDirSetting و
StartDirSettingsApplied و NumFullDesktopSettings و
HasFullDesktopSetting و FullDesktopSettingsApplied و
TotalParams نام‌های تازه. هیچ معنای ساختگی
تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر هشت
نیمه‌بسته‌اند.

هیچ پین test_fuzz915 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۱۵ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۱۸ و ۱۹۱۸ و
۲۹۱۸، در برابر مرجع تحلیلی مستقل سبد گام ۹۱۵ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۱۵: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat918: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، نوشتن، خواندن ماتریس، آوردن
متغیر، نوشتن محدوده‌ها، اجرای رشتهٔ فرمان، شکل و
درخواست، مانده و مرز موتور) و test_fuzz915: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
