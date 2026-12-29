# گام ۹۷۸ — سازگاری MATLAB Interface to Neo4j (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz975-fa.md در
ext_compat978.py نیمه‌بسته شدند. هشت نام مستند غایب
ماندهٔ گام ۹۷۵ گرفته شد (searchRelationByID و
searchGraph و addNodeLabel و removeNodeLabel و
removeNodeProperty و removeRelationProperty و
setNodeProperty و setRelationProperty؛ غیبت هر هشت
نام پیش از ساخت در برابر mr.BUILTINS با جمع کل ۷۱۰۸
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است و یازده نام سادهٔ مستند
غایب دیگر همان خانواده — updateNode و updateRelation
و createNode و createRelation و deleteNode و
deleteRelation و storeDigraph و neo4jStruct2Digraph و
executeCypher و nodeDegree و nodeRelationTypes —
صادقانه غایب ماندند و ساخته نشدند) و ۸ override (هر
۸ نام گام ۹۷۵)؛ ثبت با glob خودکار ext_compat* پس از
ext_fuzz975، mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد. منبع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): فهرست نام مانده از notes/fuzz/fuzz975-fa.md و
صفحهٔ رسمی MathWorks «Neo4jConnect» که شیء اتصال و
تابع‌های شیء آن — از جمله هر هشت نام تازه و هر هشت
نام override — را مستند می‌کند در
https://au.mathworks.com/help/database/ug/database.neo4j.http.neo4jconnect.html
قراردادها: Neo4jConnect شیء اتصال پایگاه دادهٔ Neo4j
است؛ neo4j اتصال پایگاه دادهٔ Neo4j می‌سازد؛
nodeLabels همهٔ برچسب‌های گره در پایگاه Neo4j را
برمی‌گرداند؛ relationTypes همهٔ نوع‌های رابطه در
پایگاه Neo4j را برمی‌گرداند؛ propertyKeys همهٔ
کلیدهای ویژگی در پایگاه Neo4j را برمی‌گرداند؛
searchNodeByID گره‌های پایگاه Neo4j را با شناسهٔ گره
می‌جوید؛ searchNode گره‌های پایگاه Neo4j را با برچسب
یا کلید و مقدار ویژگی می‌جوید؛ searchRelation
رابطه‌های یک گرهٔ پایگاه Neo4j را می‌جوید؛
searchRelationByID رابطهٔ Neo4j را با شناسهٔ رابطه
می‌جوید؛ searchGraph زیرگراف یا همهٔ گراف پایگاه
Neo4j را می‌جوید؛ addNodeLabel برچسب‌هایی به گره‌های
پایگاه Neo4j می‌افزاید؛ removeNodeLabel برچسب‌هایی
را از گره‌های پایگاه Neo4j برمی‌دارد؛
removeNodeProperty ویژگی‌هایی را از گره‌های پایگاه
Neo4j برمی‌دارد؛ removeRelationProperty ویژگی‌هایی
را از رابطه‌های پایگاه Neo4j برمی‌دارد؛
setNodeProperty ویژگی‌هایی برای گره‌های پایگاه
Neo4j می‌نشاند؛ setRelationProperty ویژگی‌هایی برای
رابطه‌های پایگاه Neo4j می‌نشاند.
سبد فازینگ گام ۹۷۵ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۷۵ ماند. هیچ اتصالی
به پایگاه Neo4j ساخته نشد، هیچ شیء اتصال
Neo4jConnect مستندی ساخته نشد، هیچ برچسب گره و نوع
رابطه و کلید ویژگی‌ای خوانده نشد، هیچ گره و رابطه و
زیرگرافی جست‌وجو نشد و هیچ برچسب و ویژگی‌ای افزوده
یا برداشته یا نشانده نشد و هیچ موفقیتی جعل نشد:
Launched و Connected و HasNeo4jAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۷۵ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه شیء اتصال Neo4jConnect مستند و Connected صفر
ماند و سنجاق ماند.
D2 نیمه‌بسته: neo4j میدان HasConnectedNeo4jDatabase
صفرِ صادقانه و شمار واقعیِ ورودی NumNeo4jSets و
نشاندن سازگاری را دارد؛ هیچ اتصالی به پایگاه Neo4j
ساخته نمی‌شود و Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: nodeLabels میدان HasReadNodeLabels
صفرِ صادقانه و شمار واقعیِ ورودی NumNodeLabelsSets و
نشاندن سازگاری را دارد؛ هیچ برچسب گره‌ای خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: relationTypes میدان
HasReadRelationTypes صفرِ صادقانه و شمار واقعیِ
ورودی NumRelationTypesSets و نشاندن سازگاری را دارد؛
هیچ نوع رابطه‌ای خوانده نمی‌شود و Connected صفر ماند
و سنجاق ماند.
D5 نیمه‌بسته: propertyKeys میدان HasReadPropertyKeys
صفرِ صادقانه و شمار واقعیِ ورودی NumPropertyKeysSets
و نشاندن سازگاری را دارد؛ هیچ کلید ویژگی‌ای خوانده
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: searchNodeByID میدان
HasSearchedNodeByID صفرِ صادقانه و شمار واقعیِ ورودی
NumSearchNodeByIDSets و نشاندن سازگاری را دارد؛ هیچ
جست‌وجوی گره‌ای با شناسه انجام نمی‌شود و آرگومان
مستند شیء اتصال Neo4j گرفته نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: searchNode میدان HasSearchedNode
صفرِ صادقانه و شمار واقعیِ ورودی NumSearchNodeSets و
نشاندن سازگاری را دارد؛ هیچ جست‌وجوی گره‌ای انجام
نمی‌شود و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: searchRelation میدان HasSearchedRelation
صفرِ صادقانه و شمار واقعیِ ورودی
NumSearchRelationSets و نشاندن سازگاری را دارد و هشت
نام مستند تازهٔ خانواده ساخته شد و نشاننده‌های تازه
واقعاً در رجیستری سازگاری می‌نشینند و روی داده حساب
می‌شوند؛ یازده نام سادهٔ مستند غایب دیگر صادقانه
غایب ماندند و هیچ پایگاه Neo4j واقعی در کار نیست و
Launched و Connected صفر ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ هیچ جست‌وجو و افزودن و
برداشتن و نشاندن برچسب و ویژگی‌ای انجام نمی‌شود)،
تفسیر Dim1 در هر هشت override به‌صورت شمارهای
ورودی، و میدان‌های شبیه‌سازی Message و Kind و Mode
و Engine و HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و HasNeo4jAccess و
HasCreatedNeo4jConnectObject و NumNeo4jConnectSets و
HasConnectedNeo4jDatabase و NumNeo4jSets و
HasReadNodeLabels و NumNodeLabelsSets و
HasReadRelationTypes و NumRelationTypesSets و
HasReadPropertyKeys و NumPropertyKeysSets و
HasSearchedNodeByID و NumSearchNodeByIDSets و
HasSearchedNode و NumSearchNodeSets و
HasSearchedRelation و NumSearchRelationSets و
TargetNameLength و NumSearchRelationByIDSets و
HasSearchedRelationByID و SearchRelationByIDSetsSet و
NumSearchGraphSets و HasSearchedGraph و
SearchGraphSetsSet و NumAddNodeLabelSets و
HasAddedNodeLabel و AddNodeLabelSetsSet و
NumRemoveNodeLabelSets و HasRemovedNodeLabel و
RemoveNodeLabelSetsSet و NumRemoveNodePropertySets و
HasRemovedNodeProperty و RemoveNodePropertySetsSet و
NumRemoveRelationPropertySets و
HasRemovedRelationProperty و
RemoveRelationPropertySetsSet و
NumSetNodePropertySets و HasSetNodeProperty و
SetNodePropertySetsSet و NumSetRelationPropertySets و
HasSetRelationProperty و SetRelationPropertySetsSet و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

نگهبان test_fuzz975 گام ۹۷۵ نیز پس از این overrideها
بازاجرا شد و سبز ماند (۱۳ تست، ۸ سنجاق مانده) و هیچ
پینی برداشته نشد، چون هیچ‌یک موفقیت غیرمنتظره نداد و
صفرهای صادقانهٔ گام ۹۷۵ دست‌نخورده ماندند. فازینگ
خود گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر
۹۷۸ و ۱۹۷۸ و ۲۹۷۸، در برابر مرجع تحلیلی مستقل سبد
گام ۹۷۵ و متن‌های واقعی نوع و شیوه و موتور و شمارهای
رجیستری سازگاری و حساب واقعی نام‌های تازه و چک‌سام و
صفرهای Launched و Connected؛ بازاجرای سبد ۹۷۵: ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat978: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، اتصال پایگاه Neo4j، خواندن
برچسب‌های گره، خواندن نوع‌های رابطه، خواندن کلیدهای
ویژگی، جست‌وجوی گره با شناسه، جست‌وجوی گره، مانده و
مرز موتور).
