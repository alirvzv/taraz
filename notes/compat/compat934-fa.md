# گام ۹۳۴ — سازگاری Powertrain Blockset (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz931-fa.md در
ext_compat934.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از مانده‌های گام ۹۳۱ و خانوادهٔ MDF همان
صفحهٔ رسمی Vehicle Dynamics and Scenarios و مستندات
رسمی MDF (mdf و channelList و saveAttachment و
mdfDatastore و partition و numpartitions — شش ماندهٔ
گام ۹۳۱ — و mdfWrite و mdfCreate؛ غیبت هر هشت نام پیش
از ساخت در برابر mr.BUILTINS با جمع کل ۶۹۳۲
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و دو نام مستند دیگر همان
خانواده — mdfAddChannelGroupMetadata و combine —
صادقانه غایب ماندند و ساخته نشدند) و ۸ override (هر ۸
نام گام ۹۳۱)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz931، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منبع‌های رسمی نام‌ها و قراردادها (خوانده‌شده در
این گام): صفحهٔ Vehicle Dynamics and Scenarios در
https://de.mathworks.com/help/autoblks/vehicle.html
و صفحهٔ mdfWrite در
https://www.mathworks.com/help/releases/R2022a/vnt/ug/mdfwrite.html
و مثال رسمی نوشتن دادهٔ جدول زمانی در فایل MDF که
mdfCreate را مستند می‌کند. قراردادها: mdf به اطلاعات
درون فایل MDF دسترسی می‌دهد (توصیه‌نشده)؛ channelList
اطلاعات گروه‌ها و کانال‌های موجود MDF را می‌دهد
(توصیه‌نشده)؛ saveAttachment پیوست را از فایل MDF
ذخیره می‌کند (توصیه‌نشده)؛ mdfDatastore دیتااستور
مجموعهٔ فایل‌های MDF است؛ partition دیتااستور MDF را
بخش‌بندی می‌کند؛ numpartitions شمار بخش‌های دیتااستور
MDF است؛ mdfWrite دادهٔ جدول زمانی را در فایل MDF
می‌نویسد؛ mdfCreate فایل MDF تازه می‌سازد.
سبد فازینگ گام ۹۳۱ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۳۱ ماند. هیچ فایل
MDF خوانده یا نوشته یا ساخته یا مرتب یا نهایی نشد،
هیچ فراداده یا دادهٔ کانالی گرفته یا خوانده یا نمایش
داده نشد، هیچ پیوستی ذخیره نشد، هیچ دیتااستوری ساخته
یا بخش‌بندی نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasPowertrainEngineAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۳۱ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه فراداده یا دادهٔ مستند فایل MDF و Launched صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: mdfInfo میدان HasAccessedMdfMetadata
صفرِ صادقانه و شمار واقعیِ ورودی
NumAccessedMdfMetadataSets و نشاندن سازگاری را دارد؛
فرادادهٔ فایل MDF دسترسی یا ساخته نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: mdfChannelGroupInfo و mdfChannelInfo
میدان HasGotChannelGroupMetadata و
HasGotChannelMetadata صفرِ صادقانه و شمار واقعیِ
ورودی NumGotChannelGroupMetadataSets و
NumGotChannelMetadataSets و نشاندن سازگاری را دارند؛
فرادادهٔ گروه کانال یا کانالی گرفته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: mdfRead میدان HasReadChannelData
صفرِ صادقانه و شمار واقعیِ ورودی
NumReadChannelDataSets و نشاندن سازگاری را دارد؛
دادهٔ کانالی از فایل MDF خوانده نمی‌شود و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: mdfSaveAttachment میدان
HasSavedAttachments صفرِ صادقانه و شمار واقعیِ ورودی
NumSavedAttachmentSets و نشاندن سازگاری را دارد؛
پیوست جاسازی‌شده‌ای ذخیره نمی‌شود و Connected صفر
ماند و سنجاق ماند.
D6 نیمه‌بسته: mdfSort و mdfFinalize میدان
HasSortedMdfFiles و HasFinalizedMdfFiles صفرِ صادقانه
و شمار واقعیِ ورودی NumSortedMdfFiles و
NumFinalizedMdfFiles و نشاندن سازگاری را دارند؛ فایل
MDF بر پایهٔ ASAM مرتب یا نهایی نمی‌شود و Launched
صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: mdfVisualize میدان
HasVisualizedChannelData صفرِ صادقانه و شمار واقعیِ
ورودی NumVisualizedChannelDataSets و میدان
NumNameValuePairs صفرِ صادقانه و نشاندن سازگاری را
دارد؛ دادهٔ کانالی نمایش داده نمی‌شود و آرگومان فایل
و کانال مستند گرفته نمی‌شود و Launched صفر ماند و
سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده و هم‌خانوادهٔ گام
۹۳۱ ساخته شد و نشاننده‌های تازه واقعاً در رجیستری
سازگاری می‌نشینند و روی داده حساب می‌شوند؛ دو نام
مستند دیگر صادقانه غایب ماندند و هیچ موتور
Powertrain یا MDF واقعی برقرار نمی‌شود و Launched و
Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ فایل MDF دسترسی یا نوشته
یا ساخته نمی‌شود، کانالی فهرست نمی‌شود، پیوستی ذخیره
نمی‌شود و دیتااستوری ساخته یا بخش‌بندی یا شمارش
نمی‌شود)، تفسیر Dim1 در هر هشت override به‌صورت
شمارهای ورودی، و میدان‌های شبیه‌سازی Message و Kind
و Mode و Engine و HasCompatPowertrain و
NumCompatSettings و TotalNumModels و NumNameValuePairs
و HasPowertrainEngineAccess و HasAccessedMdfMetadata
و NumAccessedMdfMetadataSets و
HasGotChannelGroupMetadata و
NumGotChannelGroupMetadataSets و HasGotChannelMetadata
و NumGotChannelMetadataSets و HasReadChannelData و
NumReadChannelDataSets و HasSavedAttachments و
NumSavedAttachmentSets و HasSortedMdfFiles و
NumSortedMdfFiles و HasFinalizedMdfFiles و
NumFinalizedMdfFiles و HasVisualizedChannelData و
NumVisualizedChannelDataSets و TargetNameLength و
NumAccessedMdfFiles و HasAccessedMdfFile و
MdfFilesAccessed و NumListedChannelSets و
HasListedChannels و ChannelSetsListed و
NumSavedAttachmentFiles و HasSavedAttachmentFile و
AttachmentFilesSaved و NumCreatedMdfDatastores و
HasCreatedMdfDatastore و MdfDatastoresCreated و
NumPartitionedDatastores و HasPartitionedDatastore و
DatastoresPartitioned و NumCountedPartitions و
HasCountedPartitions و PartitionsCounted و
NumWrittenMdfFiles و HasWrittenMdfFile و
MdfFilesWritten و NumCreatedMdfFiles و
HasCreatedMdfFile و MdfFilesCreated و TotalParams
نام‌های تازه. هیچ معنای ساختگی تمام‌بسته اعلام نشد و
هیچ D تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz931 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۳۱ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۳۴ و ۱۹۳۴ و
۲۹۳۴، در برابر مرجع تحلیلی مستقل سبد گام ۹۳۱ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۳۱: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat934: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، فرادادهٔ فایل، فرادادهٔ کانال،
خواندن کانال، ذخیرهٔ پیوست، مرتب‌سازی و نهایی‌کردن،
آرگومان مستند، مانده و مرز موتور) و test_fuzz931: ۱۳
تست (۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز
و ۱۶ سنجاق.
