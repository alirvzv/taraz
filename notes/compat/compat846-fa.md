# گام ۸۴۶ — سازگاری Simulink Fault Analyzer (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz842-fa.md در
ext_compat846.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks، هشت‌تای نخست از چهارده نام ماندهٔ گام ۸۴۲
(ChangeInformation و CellReference و DocumentFlag و
FailureModelParameters و addBehavior و deleteBehavior و
getAssociatedModel و getBehavior؛ غیبت هر چهارده نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۶۵۸۰
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است) و ۸ override (هر ۸ نام
گام ۸۴۲)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz842، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منابع رسمی نام‌های تازه (از کاتالوگ گام ۸۴۲،
خوانده‌شده ۲۰۲۶-۱۲-۲۸): نمایهٔ توابع Simulink Fault
Analyzer (مدل‌سازی خطا و شبیه‌سازی خطا و تحلیل ایمنی)
در
https://in.mathworks.com/help/fault-analyzer/referencelist.html?type=function&category=get-started-with-fault-analyzer&s_tid=CRUX_topnav
و فهرست توابع افزودنی (کلاس‌های Fault و Conditional و
Symbol و CutSet و ChangeInformation و CellReference و
DocumentFlag و Spreadsheet و SpreadsheetCell و
SpreadsheetRow و FailureModel و FailureModelParameters
و توابع شیء) در
https://www.mathworks.com/add-ons/FA/
و صفحهٔ Fault (ساخت یا تغییر خطا در مدل و توابع شیء
addBehavior و deleteBehavior و getAssociatedModel و
getBehavior و getFaultInfoFile و getFaultModel و
openBehavior و activate) در
https://nl.mathworks.com/help/simscape/ref/simulink.fault.fault.html
سبد فازینگ گام ۸۴۲ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۸۴۲ ماند. هیچ خطایی
به مدلی افزوده نشد، هیچ تزریق خطا یا شبیه‌سازی‌ای
انجام نشد، هیچ درخت خطا یا صفحهٔ تحلیل ایمنی واقعی
ساخته نشد و هیچ رفتاری افزوده یا حذف یا بازگردانده
نشد و هیچ موفقیتی جعل نشد: Launched و Connected همیشه
صفرند. هستهٔ واقعی رجیستری سازگاری درحافظه است:
نشاندن‌ها واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (CellProduct و
ExpectedFailures و شمارهای طول نام و رکورد از خود
داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۸۴۲ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء خطا یا شرط یا صفحهٔ مستند و Launched صفر ماند و
سنجاق ماند. D2 نیمه‌بسته: Fault میدان HasFaultInModel
صفرِ صادقانه و شمار واقعیِ ورودی NumElements و نشاندن
سازگاری را دارد؛ خطایی به عنصر مدلی افزوده نمی‌شود و
Launched صفر ماند و سنجاق ماند. D3 نیمه‌بسته:
Conditional و Symbol میدان‌های HasConditional و
HasSymbol صفرِ صادقانه و شمار واقعیِ ورودی
NumConditions و NumSymbols و نشاندن سازگاری را دارند؛
شرط ماشه یا نمادی تعریف نمی‌شود و Connected صفر ماند
و سنجاق ماند. D4 نیمه‌بسته: CutSet و FailureModel
میدان‌های HasCutSet و HasFailureModel صفرِ صادقانه و
شمار واقعیِ ورودی NumCutSets و NumFailureModes و
نشاندن سازگاری را دارند؛ درخت خطایی تحلیل نمی‌شود و
Connected صفر ماند و سنجاق ماند. D5 نیمه‌بسته: سه نام
Spreadsheet* میدان HasSafetySpreadsheet صفرِ صادقانه
و شمار واقعیِ ورودی NumSheets و NumCells و NumRows و
نشاندن سازگاری را دارند؛ صفحهٔ تحلیل ایمنی FMEA یا
FHA ساخته نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: هر ۸ نام میدان HasFaultInjection صفرِ
صادقانه و نشاندن سازگاری را دارند؛ هیچ تزریق خطا یا
شبیه‌سازی خطایی روی مدلی اجرا نمی‌شود و Connected
صفر ماند و سنجاق ماند. D7 نیمه‌بسته: هر ۸ نام میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارند؛ کلاس‌های مستند مسیر عنصر مدل و نام و ویژگی
نمی‌گیرند و Launched صفر ماند و سنجاق ماند. D8
نیمه‌بسته: هشت نام سادهٔ مستند ساخته شد و نشاننده‌های
تازه واقعاً در رجیستری سازگاری می‌نشینند و روی داده
حساب می‌شوند؛ شش نام مستند دیگر (getFaultInfoFile و
getFaultModel و getSymbols و getTriggeredFaults و
openBehavior و activate) در ماندهٔ برچسب‌خورده ماندند
و ساخته نشدند و هیچ شبیه‌سازی واقعی‌ای انجام نمی‌شود
و Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (ChangeInformation فقط
نام تغییر و شمار تغییر می‌گیرد و رکورد تغییری ساخته
نمی‌شود و مدلی تغییر نمی‌کند؛ CellReference فقط ردیف
و ستون می‌گیرد و CellProduct حاصل‌ضرب آن‌هاست و
سلولی ارجاع نمی‌شود؛ DocumentFlag فقط نام پرچم و
شمار پرچم می‌گیرد و سندی پرچم نمی‌خورد؛
FailureModelParameters فقط شمار پارامتر و نرخ خرابی
می‌گیرد و ExpectedFailures حاصل‌ضرب آن‌هاست و مدل
خرابی‌ای ساخته نمی‌شود؛ addBehavior فقط نام خطا و
شمار رفتار می‌گیرد و رفتاری افزوده نمی‌شود؛
deleteBehavior فقط نام خطا و شمار رفتار می‌گیرد و
رفتاری حذف نمی‌شود؛ getAssociatedModel فقط نام خطا و
شمار مدل می‌گیرد و مدلی بازگردانده نمی‌شود؛
getBehavior فقط نام خطا و شمار رفتار می‌گیرد و
رفتاری بازگردانده نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و
HasCompatModel و NumCompatSettings و TotalNumModels
و NumNameValuePairs و HasFaultInjection و
HasFaultInModel و NumElements و HasConditional و
NumConditions و HasSymbol و NumSymbols و HasCutSet و
NumCutSets و HasFailureModel و NumFailureModes و
HasSafetySpreadsheet و NumSheets و NumCells و NumRows
و ChangeNameLength و NumChanges و HasChangeRecord و
ModelChanged و Row و Column و CellProduct و HasCell و
FlagNameLength و NumFlags و HasDocument و FlagSet و
NumParameters و FailureRate و ExpectedFailures و
FaultNameLength و NumBehaviors و BehaviorAdded و
HasBehavior و BehaviorDeleted و NumModels نام‌های
تازه و HasAssociatedModel و ModelReturned و
BehaviorReturned و TotalParams نام‌های تازه. هیچ
معنای ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته
نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz842 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۸۴۲ دست‌نخورده ماندند)؛ آن نگهبان
همچنان ۱۳ تست دارد و فایلش دست نخورد. فازینگ خود
گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۸۴۶
و ۱۸۴۶ و ۲۸۴۶، در برابر مرجع تحلیلی مستقل سبد گام
۸۴۲ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۸۴۲: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat846: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، مدل‌سازی خطا، شرط و نماد، درخت
خطا، صفحهٔ تحلیل ایمنی، تزریق خطا، نحو مدل، مانده و
مرز موتور) و test_fuzz842: ۱۳ تست (۵ سبز و ۸ سنجاق)؛
مجموع هر دو ۳۴ تست با ۱۸ سبز و ۱۶ سنجاق.
