# گام ۹۷۵ — هستهٔ MATLAB Interface to Neo4j (لاین ۲)

## شاهد و گزینش جعبه‌ابزار

نامزدهای فهرست آغازین این گام همه پیش‌تر هسته شده
بودند — MATLAB Support Package for Raspberry Pi
Hardware گام ۸۵۵ و Simulink Real-Time گام ۷۹۸ و
Stateflow گام ۶۶۶ و Audio Toolbox گام ۴۵۰ و Lidar
Toolbox گام‌های ۴۶۶ و ۵۷۴ و UAV Toolbox گام ۵۵۴ و
Robotics System Toolbox گام‌های ۴۳۴ و ۵۴۲ و DSP
System Toolbox گام ۸۴۷ و MATLAB Support Package for
Arduino Hardware گام ۷۴۶ (grep در notes/ و ext/).
نامزدهای تازهٔ این گام نیز صادقانه سنجیده و رد
شدند: Bluetooth Low Energy در متلب هشت نام سادهٔ
مستند داشت (blelist و ble و characteristic و
descriptor و read و write و subscribe و
unsubscribe) و تنها پنج نام غایب بود (read و write
و subscribe حاضرند)؛ MongoDB C++ Interface در
Database Toolbox سیزده نام سادهٔ مستند داشت و شش
نام غایب بود (connection و mongoc و aggregate و
distinct و createCollection و dropCollection؛
isopen و close و count و find و insert و remove و
update حاضرند)؛ Apache Cassandra Database C++
Interface دوازده نام سادهٔ مستند داشت و هفت نام
غایب بود (saveAsDataSource و apacheCassandra و
columninfo و partitionRead و tablenames و upsert و
executecql؛ setoptions و testConnection و reset و
close و isopen حاضرند)؛ و Deep Learning Toolbox
Converter for PyTorch Models تنها یک نام سادهٔ
مستند داشت (importNetworkFromPyTorch) که غایب است
اما زیر آستانه ماند. خانواده‌های هسته‌شده در
notes/fuzz/ و notes/compat/ نیز بررسی شدند تا
تکرار نشود. پس خانوادهٔ تازه‌ای از مستندات رسمی
MathWorks برگزیده شد: MATLAB Interface to Neo4j
(رابط گراف‌پایگاه Database Toolbox) که هرگز
به‌عنوان هسته ساخته نشده بود و در notes/ و ext/
هیچ نشانی از Neo4j نیست؛ بازشماری دو صفحهٔ رسمی
آن بیست‌وهشت نام سادهٔ مستند یکتا داد: صفحهٔ شیء
Neo4jConnect خود شیء و تابع ساخت neo4j و هفده تابع
شیء (close و nodeLabels و relationTypes و
propertyKeys و searchNodeByID و searchNode و
searchRelation و searchRelationByID و searchGraph و
addNodeLabel و removeNodeLabel و removeNodeProperty
و removeRelationProperty و setNodeProperty و
setRelationProperty و updateNode و updateRelation)
و صفحهٔ گردش‌کار Graph Database Workflow نه نام
دیگر (createNode و createRelation و deleteNode و
deleteRelation و storeDigraph و neo4jStruct2Digraph
و executeCypher و nodeDegree و nodeRelationTypes)؛
در مجموع بیست‌وهشت نام یکتا، و پیش از ساخت در
برابر mr.BUILTINS راستی‌آزمایی شد (جمع کل هنگام
بررسی ۷۱۰۰ بود و با لاین‌های موازی در حرکت است؛
افزودهٔ این فایل دقیقاً ۸ است): بیست‌وهفت نام غایب
و یک نام از پیش حاضر (close) بود، پس از آستانهٔ
هشت گذشت. این گام هشت نام غایب نخست را می‌سازد و
نوزده نام سادهٔ مستند غایب دیگر صادقانه مانده و
ساخته‌نشده می‌مانند (فهرست زیر)؛ نام حاضر ساخته
نشد.
قرارداد هر نام از مستندات رسمی MathWorks خوانده
شد: Neo4jConnect شیء اتصال پایگاه دادهٔ Neo4j است؛ neo4j اتصال پایگاه دادهٔ Neo4j می‌سازد؛ nodeLabels همهٔ برچسب‌های گره در پایگاه Neo4j را برمی‌گرداند؛ relationTypes همهٔ نوع‌های رابطه در پایگاه Neo4j را برمی‌گرداند؛ propertyKeys همهٔ کلیدهای ویژگی در پایگاه Neo4j را برمی‌گرداند؛ searchNodeByID گره‌های پایگاه Neo4j را با شناسهٔ گره می‌جوید؛ searchNode گره‌های پایگاه Neo4j را با برچسب یا کلید و مقدار ویژگی می‌جوید؛ searchRelation رابطه‌های یک گرهٔ پایگاه Neo4j را می‌جوید.
موتور واقعی نیست: هیچ اتصالی به پایگاه Neo4j
ساخته نمی‌شود، هیچ برچسب و نوع رابطه و کلید
ویژگی‌ای خوانده نمی‌شود و هیچ جست‌وجویی انجام
نمی‌شود و Launched و Connected همیشه صفرند و هیچ
موفقیتی جعل نشد؛ هستهٔ واقعی حالت و رجیستری
درون‌حافظه‌ای است: هر نام با دو بُعد تحلیلی در
رجیستری این فرایند ذخیره می‌شود (Stored یک و
NumModels شمار رکوردهای همان جفت بُعد و NumType
شمار همان نوع برای آن جفت) و TotalParams و
Checksum از ورودی‌ها با فرم بسته بازمحاسبه
می‌شوند، با Simulated یک. این مرز در D1 تا D8
ثبت است. سیم‌کشی با glob خودکار ext_*.py در mr.py
است؛ mr.py دست نخورد و وابستگی تازه‌ای افزوده
نشد.

نامزدهای بعدی برای گام‌های بعد: از این خانواده
نوزده نام سادهٔ مستند غایب مانده است (فهرست زیر) و
نامزدهای ردشدهٔ این گام با شمارشان ثبت‌اند تا
بازشماری روش‌ها در آینده اصلاحشان کند: Bluetooth
Low Energy با پنج نام غایب، MongoDB C++ Interface
با شش نام غایب، Apache Cassandra Database C++
Interface با هفت نام غایب و PyTorch Converter با
یک نام غایب.

فازینگ سه‌بذری (بذرهای ۹۷۵ و ۱۹۷۵ و ۲۹۷۵) در
اسکریپت fuzz/fuzz975_neo4j.py در برابر مرجع مستقل
اجرا شد: در هر کیس جفت‌بُعد تازه و بُعد دوم تصادفی
ساخته شد و هر هشت نام با کد نوع و بُعدها و
TotalParams و چک‌سام و شمارهای رجیستری سنجیده شد؛
مرجع فرم بستهٔ مستقل پایتون خالص است و ماژول ext
را وارد نمی‌کند. نتیجه:
cases=270 elements=25920 mismatches=0
(پیش از ساخت هر ۸ نام غایب بود، پس ناهمخوانی
۲۵٬۹۲۰ به ۰ رسید). جریان مستند و شانزده خطای
اعتبارسنجی نیز اجرا شد.

## نام‌های افزوده (۸)

Neo4jConnect، neo4j، nodeLabels، relationTypes، propertyKeys، searchNodeByID، searchNode، searchRelation.

## نام‌های مستند مانده

غایب و ساخته‌نشده (۱۹): searchRelationByID و searchGraph و addNodeLabel و removeNodeLabel و removeNodeProperty و removeRelationProperty و setNodeProperty و setRelationProperty و updateNode و updateRelation و createNode و createRelation و deleteNode و deleteRelation و storeDigraph و neo4jStruct2Digraph و executeCypher و nodeDegree و nodeRelationTypes.
از پیش حاضر (۱): close؛ ساخته نشد.

## نام‌های ردشده (۱۲، غلط‌حروف و پین‌شده در بررسی)

Neo4jConnects و neo4js و nodeLabelss و relationTypess و propertyKeyss و searchNodeByIDs و searchNodes و searchRelations و Neo4jConnectx و neo4jx و nodeLabelsx و relationTypesx؛ غیبتشان در بررسی این گام پین شد.

## انحراف‌ها D1 تا D8

- D1: شکل خروجی ساختار رجیستری است؛ شیء اتصال Neo4jConnect مستند ساخته نمی‌شود و Connected صفر است.
- D2: neo4j فقط در رجیستری می‌نشیند و هیچ اتصالی به پایگاه Neo4j ساخته نمی‌شود؛ Connected صفر است.
- D3: nodeLabels فقط در رجیستری می‌نشیند و هیچ برچسب گره‌ای خوانده نمی‌شود؛ Connected صفر است.
- D4: relationTypes فقط در رجیستری می‌نشیند و هیچ نوع رابطه‌ای خوانده نمی‌شود؛ Connected صفر است.
- D5: propertyKeys فقط در رجیستری می‌نشیند و هیچ کلید ویژگی‌ای خوانده نمی‌شود؛ Launched صفر است.
- D6: searchNodeByID فقط در رجیستری می‌نشیند و هیچ جست‌وجوی گره‌ای با شناسه انجام نمی‌شود؛ توابع مستند شیء اتصال Neo4j می‌گیرند، نه دو بُعد تحلیلی؛ Launched صفر است.
- D7: searchNode فقط در رجیستری می‌نشیند و هیچ جست‌وجوی گره‌ای انجام نمی‌شود؛ Launched صفر است.
- D8: (مرز واقعی موتور): searchRelation فقط در رجیستری می‌نشیند و هیچ رابطه‌ای جست‌وجو نمی‌شود، نوزده نام سادهٔ مستند غایب دیگر صادقانه مانده‌اند و هیچ پایگاه Neo4j واقعی در کار نیست؛ Launched صفر است و صادقانه غایب است.
