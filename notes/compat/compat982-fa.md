# گام ۹۸۲ — سازگاری AVEVA PI Server Access (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz979-fa.md در
ext_compat982.py نیمه‌بسته شدند. شش نام مستند غایب
ماندهٔ گام ۹۷۹ گرفته شد (findElementByName و
findElementByPath و findElementByTemplate و
findAttributeByPath و getRootElements و
listSupportedUnits؛ غیبت هر شش نام پیش از ساخت در
برابر mr.BUILTINS با جمع کل ۷۱۲۴ راستی‌آزمایی شد و
جمع با لاین‌های موازی در حرکت است؛ افزودهٔ این فایل
دقیقاً ۶ است و جمع پس از ساخت ۷۱۳۰ سنجیده شد) و ۸
override (هر ۸ نام گام ۹۷۹)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz979، mr.py دست نخورد و
وابستگی تازه‌ای افزوده نشد. خانواده نام سادهٔ مستند
غایب دیگری ندارد: بازشماری گام ۹۷۹ نوزده نام یکتا
داد (هشت نام ساختهٔ آن گام و شش نام ماندهٔ این گام و
پنج نام از پیش حاضر getChildren و getParent و read
و write و readHistory)؛ پس نام تازهٔ هفتم و هشتمی
ساخته نشد و پنج نام حاضر بازسازی نشدند و ماندهٔ
مستند غایب خانواده صفر است. منبع رسمی نام‌ها و
قراردادها (خوانده‌شده در این گام): فهرست نام مانده
از notes/fuzz/fuzz979-fa.md و صفحهٔ رسمی MathWorks
«AVEVA PI Server Access — Functions» که تابع‌های
PI Asset Framework و PI Data Archive — از جمله هر
شش نام تازه و هر هشت نام override — را مستند می‌کند
در
https://ch.mathworks.com/help/icomm/referencelist.html?type=function&category=aveva-pi&s_tid=CRUX_topnav
قراردادها: afclient کلاینت PI Asset Framework
می‌سازد؛ listDatabases پایگاه‌های دادهٔ موجود در
سرور AF متصل را فهرست می‌کند؛ selectDatabase
کلاینت AF را به پایگاه دادهٔ مشخص وصل می‌کند؛
getElement عنصر والد ویژگی AF را برمی‌گرداند؛
getAttributes ویژگی‌های عنصر AF را با نام می‌گیرد؛
piclient کلاینت PI Data Archive می‌سازد؛ tags
برچسب‌های PI Data Archive را فهرست می‌کند؛ viewer
دادهٔ PI Data Archive را تصویر می‌کند؛
findElementByName عنصرهای AF را با نام می‌جوید؛
findElementByPath عنصر AF را با مسیر می‌جوید؛
findElementByTemplate عنصرهای AF را با قالب
می‌جوید؛ findAttributeByPath ویژگی AF را با مسیر
می‌جوید؛ getRootElements عنصرهای ریشهٔ پایگاه
دادهٔ AF را برمی‌گرداند؛ listSupportedUnits
واحدهای پشتیبانی‌شده را فهرست می‌کند.
سبد فازینگ گام ۹۷۹ عیناً حفظ شد و در بازاجرا ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد و
شمار آرگومان هر هشت override عین گام ۹۷۹ ماند. هیچ
اتصالی به سرور AVEVA PI ساخته نشد، هیچ کلاینت PI
Asset Framework و PI Data Archive مستندی ساخته
نشد، هیچ پایگاه داده و عنصر و ویژگی و برچسب و واحدی
خوانده یا جست‌وجو نشد و هیچ تصویری گشوده نشد و هیچ
موفقیتی جعل نشد: Launched و Connected و
HasAvevaPIAccess همیشه صفرند. هستهٔ واقعی رجیستری
سازگاری درحافظه است: نشاندن‌ها واقعاً در آن ذخیره
می‌شوند (Stored یک و NumCompatSettings شمار همان
جفت بُعد و TotalNumModels جمع NumModels اصلی و آن
شمار) و نام‌های تازه واقعاً روی ورودی حساب می‌شوند
(شمارهای طول نام هدف و رکورد از خود داده)، با
Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۷۹ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه کلاینت PI Asset Framework مستند و Connected صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: listDatabases میدان HasListedDatabases
صفرِ صادقانه و شمار واقعیِ ورودی
NumListDatabasesSets و نشاندن سازگاری را دارد؛ هیچ
پایگاه دادهٔ AF خوانده نمی‌شود و Connected صفر ماند
و سنجاق ماند.
D3 نیمه‌بسته: selectDatabase میدان
HasSelectedDatabase صفرِ صادقانه و شمار واقعیِ ورودی
NumSelectDatabaseSets و نشاندن سازگاری را دارد؛ هیچ
اتصالی به پایگاه دادهٔ AF ساخته نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: getElement میدان HasRetrievedElement
صفرِ صادقانه و شمار واقعیِ ورودی NumGetElementSets
و نشاندن سازگاری را دارد؛ هیچ عنصر والد ویژگی AF
خوانده نمی‌شود و Connected صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: getAttributes میدان
HasRetrievedAttributes صفرِ صادقانه و شمار واقعیِ
ورودی NumGetAttributesSets و نشاندن سازگاری را
دارد؛ هیچ ویژگی عنصر AF خوانده نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: piclient میدان HasCreatedPiClient
صفرِ صادقانه و شمار واقعیِ ورودی NumPiclientSets و
نشاندن سازگاری را دارد؛ هیچ کلاینت PI Data Archive
ساخته نمی‌شود و آرگومان مستند شیء کلاینت PI گرفته
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: tags میدان HasListedTags صفرِ صادقانه
و شمار واقعیِ ورودی NumTagsSets و نشاندن سازگاری را
دارد؛ هیچ برچسب PI Data Archive خوانده نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: viewer میدان HasOpenedViewer صفرِ
صادقانه و شمار واقعیِ ورودی NumViewerSets و نشاندن
سازگاری را دارد و شش نام مستند تازهٔ خانواده ساخته
شد و نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ نام سادهٔ مستند
غایب دیگری در خانواده نماند و پنج نام از پیش حاضر
بازسازی نشدند و هیچ سرور AVEVA PI واقعی در کار نیست
و Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر شش نام فقط نام
هدف و شمار رکورد می‌گیرند؛ هیچ جست‌وجوی عنصر و
ویژگی و خواندن عنصر ریشه و فهرست واحدی انجام
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatStreaming و
NumCompatSettings و TotalNumModels و
NumNameValuePairs و HasAvevaPIAccess و
HasCreatedAfClient و NumAfclientSets و
HasListedDatabases و NumListDatabasesSets و
HasSelectedDatabase و NumSelectDatabaseSets و
HasRetrievedElement و NumGetElementSets و
HasRetrievedAttributes و NumGetAttributesSets و
HasCreatedPiClient و NumPiclientSets و HasListedTags
و NumTagsSets و HasOpenedViewer و NumViewerSets و
TargetNameLength و NumFindElementByNameSets و
HasFoundElementByName و FindElementByNameSetsSet و
NumFindElementByPathSets و HasFoundElementByPath و
FindElementByPathSetsSet و
NumFindElementByTemplateSets و
HasFoundElementByTemplate و
FindElementByTemplateSetsSet و
NumFindAttributeByPathSets و HasFoundAttributeByPath
و FindAttributeByPathSetsSet و
NumGetRootElementsSets و HasRetrievedRootElements و
GetRootElementsSetsSet و NumListSupportedUnitsSets و
HasListedSupportedUnits و ListSupportedUnitsSetsSet و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

اسکریپت فازینگ گام ۹۷۹ نیز پس از این overrideها
بازاجرا شد و سبز ماند (۲۷۰ کیس و ۲۵٬۹۲۰ عنصر و
ناهمخوانی ۰) و هیچ پینی برداشته نشد، چون هیچ‌یک
موفقیت غیرمنتظره نداد و صفرهای صادقانهٔ گام ۹۷۹
دست‌نخورده ماندند. فازینگ خود گام: ۱۸۰ کیس و
۵۵٬۸۰۰ عنصر، ناهمخوانی ۰، سه بذر ۹۸۲ و ۱۹۸۲ و
۲۹۸۲، در برابر مرجع تحلیلی مستقل سبد گام ۹۷۹ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۷۹: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat982: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، فهرست پایگاه‌های AF، اتصال به
پایگاه AF، خواندن عنصر والد، خواندن ویژگی‌های عنصر،
ساخت کلاینت PI Data Archive، خواندن برچسب‌ها، مانده
و مرز موتور).
