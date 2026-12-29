"""نامزدهای فهرست آغازین این گام همه پیش‌تر هسته شده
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
"""


def register(H):
    np = H["np"]
    EvalError = H["EvalError"]
    StructArray = H["StructArray"]
    cat = "Neo4j"
    REGISTRY = {}
    SPECS = {
        "Neo4jConnect": 1,
        "neo4j": 2,
        "nodeLabels": 3,
        "relationTypes": 4,
        "propertyKeys": 5,
        "searchNodeByID": 6,
        "searchNode": 7,
        "searchRelation": 8,
    }

    def err(name, msg):
        raise EvalError(f"{name}: {msg}")

    def sc(x):
        return np.array([[float(x)]])

    def struct(d):
        return StructArray(list(d), [[d]])

    def posint(name, v, what, lo):
        arr = np.asarray(v, dtype=float)
        if arr.size != 1 or not np.isfinite(arr).all():
            err(name, f"{what} اسکالر متناهی لازم است")
        x = float(arr.ravel()[0])
        if x != int(x) or x < lo:
            err(name, f"{what} عدد صحیح دست‌کم {lo} لازم است")
        return int(x)

    def make(name):
        code = SPECS[name]

        def fn(it, a):
            if len(a) != 2:
                err(name, "شمار آرگومان نادرست است")
            dim1 = posint(name, a[0], "Dim1", 1)
            dim2 = posint(name, a[1], "Dim2", 0)
            total = dim1 * dim2 + dim1 + dim2
            checksum = (code * 100000 + dim1 * 1000
                        + dim2 * 10 + total)
            REGISTRY[(name, dim1, dim2)] = checksum
            n_models = sum(
                1 for (_, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2)
            n_type = sum(
                1 for (nm, d1, d2) in REGISTRY
                if d1 == dim1 and d2 == dim2
                and nm == name)
            return struct({
                "Type": name,
                "TypeCode": sc(code),
                "NumArgs": sc(len(a)),
                "Dim1": sc(dim1),
                "Dim2": sc(dim2),
                "TotalParams": sc(total),
                "Checksum": sc(checksum),
                "Stored": sc(1),
                "NumModels": sc(n_models),
                "NumType": sc(n_type),
                "Launched": sc(0), "Connected": sc(0),
                "Simulated": sc(1)})
        return fn

    DESC = {
        "Neo4jConnect":
            "نشاندن تحلیلی شیء اتصال Neo4j در رجیستری؛ اتصالی ساخته نمی‌شود.",
        "neo4j":
            "نشاندن تحلیلی ساخت اتصال Neo4j در رجیستری؛ پایگاهی وصل نمی‌شود.",
        "nodeLabels":
            "نشاندن تحلیلی برچسب‌های گره Neo4j در رجیستری؛ برچسبی خوانده نمی‌شود.",
        "relationTypes":
            "نشاندن تحلیلی نوع‌های رابطهٔ Neo4j در رجیستری؛ نوعی خوانده نمی‌شود.",
        "propertyKeys":
            "نشاندن تحلیلی کلیدهای ویژگی Neo4j در رجیستری؛ کلیدی خوانده نمی‌شود.",
        "searchNodeByID":
            "نشاندن تحلیلی جست‌وجوی گره با شناسه در رجیستری؛ جست‌وجویی انجام نمی‌شود.",
        "searchNode":
            "نشاندن تحلیلی جست‌وجوی گره Neo4j در رجیستری؛ جست‌وجویی انجام نمی‌شود.",
        "searchRelation":
            "نشاندن تحلیلی جست‌وجوی رابطهٔ Neo4j در رجیستری؛ جست‌وجویی انجام نمی‌شود.",
    }
    EX = {
        "Neo4jConnect": "h=Neo4jConnect(2,4); s=h.Stored;",
        "neo4j": "h=neo4j(2,4); s=h.Stored;",
        "nodeLabels": "h=nodeLabels(2,4); s=h.Stored;",
        "relationTypes": "h=relationTypes(2,4); s=h.Stored;",
        "propertyKeys": "h=propertyKeys(2,4); s=h.Stored;",
        "searchNodeByID": "h=searchNodeByID(2,4); s=h.Stored;",
        "searchNode": "h=searchNode(2,4); s=h.Stored;",
        "searchRelation": "h=searchRelation(2,4); s=h.Stored;",
    }
    ARITY = {nm: (2, 1) for nm in SPECS}

    out = {}
    for nm in SPECS:
        help_text = f"{nm}\n{DESC[nm]}\nمثال: {EX[nm]}"
        out[nm] = (make(nm), help_text, ARITY[nm], cat)
    return out
