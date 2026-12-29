# گام ۹۹۰ — سازگاری QUBO از MATLAB Support Package for Quantum Computing (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz987-fa.md در
ext_compat990.py نیمه‌بسته شدند. چهار نام مستند
غایب ماندهٔ گام ۹۸۷ گرفته شد (tsp2qubo و
qubo2ising و quboResult2knapsack و
quboResult2tsp) و چون خانوادهٔ QUBO نام مستند
دیگری نداشت، چهار نام مستند رسمی دیگر همان بستهٔ
Quantum Computing از صفحه‌های رسمی MathWorks
افزوده شد (quantumCircuit و querystates و hGate و
cxGate) تا هشت نام تازه کامل شود؛ غیبت هر هشت نام
پیش از ساخت در برابر mr.BUILTINS با جمع کل ۷۱۵۴
راستی‌آزمایی شد و جمع با لاین‌های موازی در حرکت
است؛ افزودهٔ این فایل دقیقاً ۸ است، به‌علاوهٔ ۸
override (هر ۸ نام گام ۹۸۷)؛ ثبت با glob خودکار
ext_compat* پس از ext_fuzz987_qubo، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. ده نام سادهٔ
مستند غایب دیگر همان بسته صادقانه مانده و
ساخته‌نشده می‌مانند (xGate و yGate و zGate و
compositeGate و qftGate و probability و observe و
plotBlochSphere و mapToBlochSphere و getMatrix) و
دو نام از پیش حاضر qaoa و solve بازسازی نشدند.
منبع رسمی نام‌ها و قراردادها (خوانده‌شده در این
گام): فهرست مانده از notes/fuzz/fuzz987-fa.md و
صفحهٔ رسمی MathWorks «Quadratic Unconstrained
Binary Optimization (QUBO)» در
https://nl.mathworks.com/help/matlab/qubo.html
و صفحهٔ tsp2qubo در
https://www.mathworks.com/help/matlab/ref/tsp2qubo.html
و صفحهٔ quboResult2tsp در
https://www.mathworks.com/help/matlab/ref/quboresult2tsp.html
و صفحهٔ querystates در
https://www.mathworks.com/help/releases/R2023a/matlab/ref/quantum.gate.quantumstate.querystates.html
و صفحهٔ «Introduction to Quantum Computing» در
https://www.mathworks.com/help/releases/R2023a/matlab/math/introduction-to-quantum-computing.html
و صفحهٔ «Types of Quantum Gates» در
https://uk.mathworks.com/help/matlab/math/types-of-quantum-gates.html
قراردادها: qubo مسئلهٔ بهینه‌سازی دودویی درجه‌دو
بی‌قید است؛ quboResult نتیجهٔ حل مسئلهٔ QUBO است؛
tabuSearch الگوریتم جست‌وجوی تابو برای حل QUBO
است؛ tabuSearchResult نتیجهٔ حل با الگوریتم
جست‌وجوی تابو است؛ qaoaResult نتیجهٔ حل مسئلهٔ
QUBO با QAOA است؛ evaluateObjective تابع هدف QUBO
را ارزیابی می‌کند؛ maxcut2qubo مسئلهٔ برش بیشینه
را به QUBO تبدیل می‌کند؛ knapsack2qubo مسئلهٔ
کوله‌پشتی را به QUBO تبدیل می‌کند؛ tsp2qubo مسئلهٔ
فروشندهٔ دوره‌گرد را به QUBO تبدیل می‌کند؛
qubo2ising مسئلهٔ QUBO را به مشاهده‌پذیر آیزینگ
تبدیل می‌کند؛ quboResult2knapsack نتیجهٔ QUBO را
به جواب کوله‌پشتی تبدیل می‌کند؛ quboResult2tsp
نتیجهٔ QUBO را به جواب فروشندهٔ دوره‌گرد تبدیل
می‌کند؛ quantumCircuit مدار کوانتومی می‌سازد؛
querystates حالت‌های ممکن و احتمال اندازه‌گیری هر
حالت را برمی‌گرداند؛ hGate گیت هادامارد است؛
cxGate گیت X کنترل‌شده است.
سبد فازینگ گام ۹۸۷ عیناً حفظ شد و در بازاجرا ۲۷۰
کیس و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار
واقعیِ قابل‌سنجش و میدان‌های صادقانه افزوده شد و
شمار آرگومان هر هشت override عین گام ۹۸۷ ماند.
هیچ مسئلهٔ QUBO ساخته یا حل نشد، هیچ جست‌وجوی
تابو یا QAOA اجرا نشد، هیچ تبدیلی انجام نشد، هیچ
مدار کوانتومی ساخته نشد و هیچ حالت کوانتومی
پرسیده نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasQuantumAccess همیشه صفرند. هستهٔ
واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و
TotalNumModels جمع NumModels اصلی و آن شمار) و
نام‌های تازه واقعاً روی ورودی حساب می‌شوند (شمارهای
طول نام هدف و رکورد از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۸۷ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مسئلهٔ QUBO مستند و Connected صفر ماند و سنجاق
ماند.
D2 نیمه‌بسته: quboResult میدان HasSolvedQuboProblem
صفرِ صادقانه و شمار واقعیِ ورودی NumQuboResultSets
و نشاندن سازگاری را دارد؛ هیچ مسئلهٔ QUBO حل
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D3 نیمه‌بسته: tabuSearch میدان HasRunTabuSearch
صفرِ صادقانه و شمار واقعیِ ورودی NumTabuSearchSets
و نشاندن سازگاری را دارد؛ هیچ جست‌وجوی تابو اجرا
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D4 نیمه‌بسته: tabuSearchResult میدان
HasSolvedTabuSearch صفرِ صادقانه و شمار واقعیِ
ورودی NumTabuSearchResultSets و نشاندن سازگاری را
دارد؛ هیچ حلی انجام نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D5 نیمه‌بسته: qaoaResult میدان HasRunQaoa صفرِ
صادقانه و شمار واقعیِ ورودی NumQaoaResultSets و
نشاندن سازگاری را دارد؛ هیچ QAOA اجرا نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: evaluateObjective میدان
HasEvaluatedObjective صفرِ صادقانه و شمار واقعیِ
ورودی NumEvaluateObjectiveSets و نشاندن سازگاری را
دارد؛ هیچ تابع هدفی ارزیابی نمی‌شود و Launched صفر
ماند و سنجاق ماند.
D7 نیمه‌بسته: maxcut2qubo میدان HasConvertedMaxcut
صفرِ صادقانه و شمار واقعیِ ورودی NumMaxcut2quboSets
و نشاندن سازگاری را دارد؛ هیچ تبدیلی انجام نمی‌شود
و Launched صفر ماند و سنجاق ماند.
D8 نیمه‌بسته: knapsack2qubo میدان
HasConvertedKnapsack صفرِ صادقانه و شمار واقعیِ
ورودی NumKnapsack2quboSets و نشاندن سازگاری را
دارد و هشت نام مستند تازهٔ خانواده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری می‌نشینند
و روی داده حساب می‌شوند؛ ده نام سادهٔ مستند غایب
دیگر صادقانه مانده‌اند و دو نام از پیش حاضر
بازسازی نشدند و هیچ موتور کوانتومی یا آنیلینگی
واقعی در کار نیست و Launched و Connected صفر
ماندند و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ هیچ تبدیل TSP یا آیزینگ
یا کوله‌پشتی و هیچ ساخت مدار و پرسش حالت و ساخت
گیت انجام نمی‌شود)، تفسیر Dim1 در هر هشت override
به‌صورت شمارهای ورودی، و میدان‌های شبیه‌سازی
Message و Kind و Mode و Engine و
HasCompatStreaming و NumCompatSettings و
TotalNumModels و NumNameValuePairs و
HasQuantumAccess و HasBuiltQuboProblem و
NumQuboSets و HasSolvedQuboProblem و
NumQuboResultSets و HasRunTabuSearch و
NumTabuSearchSets و HasSolvedTabuSearch و
NumTabuSearchResultSets و HasRunQaoa و
NumQaoaResultSets و HasEvaluatedObjective و
NumEvaluateObjectiveSets و HasConvertedMaxcut و
NumMaxcut2quboSets و HasConvertedKnapsack و
NumKnapsack2quboSets و TargetNameLength و
NumTsp2quboSets و HasConvertedTsp و
Tsp2quboSetsSet و NumQubo2isingSets و
HasConvertedQuboToIsing و Qubo2isingSetsSet و
NumQuboResult2knapsackSets و
HasConvertedQuboResultToKnapsack و
QuboResult2knapsackSetsSet و NumQuboResult2tspSets و
HasConvertedQuboResultToTsp و QuboResult2tspSetsSet و
NumQuantumCircuitSets و HasBuiltQuantumCircuit و
QuantumCircuitSetsSet و NumQuerystatesSets و
HasQueriedStates و QuerystatesSetsSet و
NumHGateSets و HasCreatedHGate و HGateSetsSet و
NumCxGateSets و HasCreatedCxGate و CxGateSetsSet و
TotalParams نام‌های تازه.
هیچ معنای ساختگی تمام‌بسته اعلام نشد و هیچ D
تمام‌بسته نیست؛ هر هشت نیمه‌بسته‌اند.

اسکریپت فازینگ گام ۹۸۷ نیز پس از این overrideها
بازاجرا شد و سبز ماند (۲۷۰ کیس و ۲۵٬۹۲۰ عنصر و
ناهمخوانی ۰) و هیچ پینی برداشته نشد، چون هیچ‌یک
موفقیت غیرمنتظره نداد و صفرهای صادقانهٔ گام ۹۸۷
دست‌نخورده ماندند؛ تست نگهبان test_fuzz987 نیز
بازاجرا شد: ۱۳ تست، OK با ۸ expected failure.
فازینگ خود گام: ۱۸۰ کیس و ۶۳٬۳۶۰ عنصر،
ناهمخوانی ۰، سه بذر ۹۹۰ و ۱۹۹۰ و ۲۹۹۰، در برابر
مرجع تحلیلی مستقل سبد گام ۹۸۷ و متن‌های واقعی نوع
و شیوه و موتور و شمارهای رجیستری سازگاری و حساب
واقعی نام‌های تازه و چک‌سام و صفرهای Launched و
Connected؛ بازاجرای سبد ۹۸۷: ۲۷۰ کیس و ۲۵٬۹۲۰
عنصر، ناهمخوانی ۰.
نگهبان test_compat990: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، حل QUBO، جست‌وجوی تابو، حل
تابو، QAOA، ارزیابی تابع هدف، تبدیل برش بیشینه،
مانده و مرز موتور).
