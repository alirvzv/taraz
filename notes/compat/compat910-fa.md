# گام ۹۱۰ — سازگاری Model-Based Calibration Toolbox (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz907-fa.md در
ext_compat910.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ چهارده‌نامی گام ۹۰۷
(Augment و AddFilter و AddVariable و CopyData و AddDesign و CreateData و CreateTestplan و ValidationRMSE؛
غیبت هر چهارده نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۸۳۶ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و شش نام
Generate و Correlation و GetAllTerms و Add و updateBreakpoints و updateConstraints
از ماندهٔ گام ۹۰۷ صادقانه غایب ماندند و ساخته
نشدند) و ۸ override (هر ۸ نام گام ۹۰۷)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz907، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌ها
(خوانده‌شده در گام ۹۰۷): فهرست توابع خودروسازی در
https://au.mathworks.com/help/releases/R2024a/overview/referencelist.html?category=automotive&s_tid=CRUX_topnav&type=function
و جدول‌های کالیبراسیون در
https://www.mathworks.com:443/help/releases/R2024a/mbc/tables.html?s_tid=CRUX_lftnav
و نمونهٔ پیش‌پردازش موتور القایی در
https://www.mathworks.com/help/mbc/mbc_gs/im-data-preprocessing.html
و اپ MBC Optimization در
https://uk.mathworks.com/help/releases/R2026b/mbc/mbccommandline/mbcoptimization-app.html
سبد فازینگ گام ۹۰۷ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۰۷ ماند. هیچ جدولی
برازش یا کالیبراسیونی بهینه نشد، هیچ مدلی ارزیابی
نشد، هیچ قید یا طرحی ساخته نشد و هیچ پروژه یا
اجراکننده یا مرورگر CAGE باز نشد و هیچ موفقیتی جعل
نشد: Launched و Connected و HasCalibrationAccess
همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۰۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه جدول یا مدل مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: fitlookupn و calibratepmsm میدان
HasFittedLookupTable و HasOptimalPmsmTables صفرِ
صادقانه و شمار واقعیِ ورودی NumFittedLookupTables و
NumOptimalPmsmTables و نشاندن سازگاری را دارند؛
جدولی برازش یا بهینه نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: xregstatsmodel میدان
HasEvaluatedModel صفرِ صادقانه و شمار واقعیِ ورودی
NumEvaluatedModels و نشاندن سازگاری را دارد؛ مدلی
ارزیابی نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: AddConstraint و ConstrainedGenerate
میدان HasAddedConstraint و HasConstrainedDesign
صفرِ صادقانه و شمار واقعیِ ورودی NumAddedConstraints
و NumConstrainedDesigns و نشاندن سازگاری را دارند؛
قید یا طرحی ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: mbcproject و mbcrunner میدان
HasCalibrationProject و HasCageRunner صفرِ صادقانه
و شمار واقعیِ ورودی NumCalibrationProjects و
NumCageRunners و نشاندن سازگاری را دارند؛ پروژه یا
اجراکننده‌ای ساخته نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D6 نیمه‌بسته: cage میدان HasCageBrowser صفرِ
صادقانه و شمار واقعیِ ورودی NumCageBrowsers و
نشاندن سازگاری را دارد؛ مرورگر CAGE باز نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ آرگومان داده
و مدل و فایل مستند را نمی‌گیرند و Launched صفر ماند
و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ شش نام Generate
و Correlation و GetAllTerms و Add و updateBreakpoints
و updateConstraints صادقانه غایب ماندند و هیچ
کالیبراسیونی شبیه‌سازی نمی‌شود و Launched و Connected
صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ طرحی افزوده نمی‌شود و
فیلتری افزوده نمی‌شود و متغیری افزوده نمی‌شود و
داده‌ای رونوشت نمی‌شود و طرحی افزوده نمی‌شود و
داده‌ای ساخته نمی‌شود و برنامهٔ آزمونی ساخته نمی‌شود
و RMSE اعتبارسنجی حساب نمی‌شود)، تفسیر Dim1 در هر
هشت override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و HasCompatCalibration و NumCompatSettings و TotalNumModels و NumNameValuePairs و HasCalibrationAccess و HasFittedLookupTable و NumFittedLookupTables و HasOptimalPmsmTables و NumOptimalPmsmTables و HasEvaluatedModel و NumEvaluatedModels و HasCalibrationProject و NumCalibrationProjects و HasCageRunner و NumCageRunners و HasCageBrowser و NumCageBrowsers و HasAddedConstraint و NumAddedConstraints و HasConstrainedDesign و NumConstrainedDesigns و TargetNameLength و NumAugmentedDesigns و HasAugmentedDesign و DesignsAugmented و NumAddedFilters و HasAddedFilter و FiltersAdded و NumAddedVariables و HasAddedVariable و VariablesAdded و NumCopiedData و HasCopiedData و DataCopied و NumAddedDesigns و HasAddedDesign و DesignsAdded و NumCreatedData و HasCreatedData و DataCreated و NumCreatedTestplans و HasCreatedTestplan و TestplansCreated و NumValidationRmseValues و HasValidationRmse و ValidationRmseComputed و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر
هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz907 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۰۷ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۱۰ و ۱۹۱۰ و
۲۹۱۰، در برابر مرجع تحلیلی مستقل سبد گام ۹۰۷ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۰۷: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat910: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، برازش و بهینه‌سازی جدول،
ارزیابی مدل، قید و طرح، پروژه و اجراکننده، مرورگر
CAGE، نحو مستند، مانده و مرز موتور) و
test_fuzz907: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
