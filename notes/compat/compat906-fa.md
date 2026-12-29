# گام ۹۰۶ — سازگاری Simscape Multibody (لاین ۱)

نقص‌های D1 تا D8 کاتالوگ fuzz903-fa.md در
ext_compat906.py نیمه‌بسته شدند: ۸ نام تازهٔ مستند رسمی
MathWorks از ماندهٔ ده‌نامی گام ۹۰۳
(sm_lib و component و removeConnector و addFrame و plotStructure و computeState و visualize و jointPrimitivePaths؛
غیبت هر ده نام مانده پیش از ساخت در برابر
mr.BUILTINS با جمع کل ۶۸۲۰ راستی‌آزمایی شد و جمع با
لاین‌های موازی در حرکت است؛ افزودهٔ این فایل دقیقاً ۸
است و دو نام
computeDynamics و jointPrimitiveAcceleration
از ماندهٔ گام ۹۰۳ صادقانه غایب ماندند و ساخته
نشدند) و ۸ override (هر ۸ نام گام ۹۰۳)؛ ثبت با
glob خودکار ext_compat* پس از ext_fuzz903، mr.py دست
نخورد و وابستگی تازه‌ای افزوده نشد. منابع رسمی نام‌ها
(خوانده‌شده در گام ۹۰۳): فهرست توابع دینامیک چندجسمی در
https://nl.mathworks.com/help/sm/referencelist.html?type=function&category=multibody-dynamics&s_tid=CRUX_topnav
و کلاس Multibody در
https://se.mathworks.com/help/sm/ref/simscape.multibody.multibody-class.html
و واردکردن مدل در
https://au.mathworks.com/help/sm/cad-import.html
و کلاس RigidBody در
https://www.mathworks.com/help/sm/ref/simscape.multibody.rigidbody-class.html
سبد فازینگ گام ۹۰۳ عیناً حفظ شد و در بازاجرا ۲۷۰ کیس
و ۲۵٬۹۲۰ عنصر و ناهمخوانی ۰ داد؛ فقط رفتار واقعیِ
قابل‌سنجش و میدان‌های صادقانه افزوده شد و شمار
آرگومان هر هشت override عین گام ۹۰۳ ماند. هیچ مدل
چندجسمی ساخته یا وارد یا کامپایل نشد، هیچ
اتصال‌دهنده‌ای افزوده یا پیوند نخورد و هیچ مدل
Simulink ساخته نشد و هیچ موفقیتی جعل نشد: Launched و
Connected و HasMultibodyAccess همیشه صفرند.
هستهٔ واقعی رجیستری سازگاری درحافظه است: نشاندن‌ها
واقعاً در آن ذخیره می‌شوند (Stored یک و
NumCompatSettings شمار همان جفت بُعد و TotalNumModels
جمع NumModels اصلی و آن شمار) و نام‌های تازه واقعاً
روی ورودی حساب می‌شوند (شمارهای طول نام هدف و رکورد
از خود داده)، با Simulated یک.

D1 نیمه‌بسته: هر ۸ نام گام ۹۰۳ میدان Message علت
انجام‌نشدن و Kind متن واقعی نوع و Mode متن واقعی
شیوه و Engine متن واقعی موتور و شمارهای رجیستری
سازگاری دارند؛ تک‌خروجی‌ها همچنان ساختار رجیستری‌اند
نه مدل چندجسمی مستند و Launched صفر ماند و سنجاق ماند.
D2 نیمه‌بسته: smnew و smimport میدان
HasMultibodyTemplate و HasImportedModel صفرِ صادقانه
و شمار واقعیِ ورودی NumMultibodyTemplates و
NumImportedModels و نشاندن سازگاری را دارند؛ قالبی
باز یا مدلی وارد نمی‌شود و Launched صفر ماند و
سنجاق ماند. D3 نیمه‌بسته: smexportonshape میدان
HasOnshapeExport صفرِ صادقانه و شمار واقعیِ ورودی
NumOnshapeExports و نشاندن سازگاری را دارد؛ اسمبلی
CAD از Onshape صادر نمی‌شود و Connected صفر ماند و
سنجاق ماند.
D4 نیمه‌بسته: addConnector و connectVia میدان
HasAddedConnector و HasConnectorLink صفرِ صادقانه و
شمار واقعیِ ورودی NumAddedConnectors و
NumConnectorLinks و نشاندن سازگاری را دارند؛
اتصال‌دهنده‌ای افزوده یا پیوند نمی‌خورد و Connected
صفر ماند و سنجاق ماند.
D5 نیمه‌بسته: compile و componentPaths میدان
HasCompiledMultibody و HasComponentPaths صفرِ
صادقانه و شمار واقعیِ ورودی NumCompiledModels و
NumComponentPathQueries و نشاندن سازگاری را دارند؛
شیء Multibody کامپایل یا مسیر مؤلفه‌ای خوانده
نمی‌شود و Connected صفر ماند و سنجاق ماند.
D6 نیمه‌بسته: makeBlockDiagram میدان HasBlockDiagram
صفرِ صادقانه و شمار واقعیِ ورودی NumBlockDiagrams و
نشاندن سازگاری را دارد؛ مدل Simulink ساخته نمی‌شود و
Launched صفر ماند و سنجاق ماند.
D7 نیمه‌بسته: هر ۸ نام میدان NumNameValuePairs
صفرِ صادقانه و نشاندن سازگاری را دارند؛ آرگومان مدل
و شیء و فایل مستند را نمی‌گیرند و Launched صفر ماند
و سنجاق ماند.
D8 نیمه‌بسته: هشت نام مستند مانده ساخته شد و
نشاننده‌های تازه واقعاً در رجیستری سازگاری
می‌نشینند و روی داده حساب می‌شوند؛ دو نام
computeDynamics و jointPrimitiveAcceleration
صادقانه غایب ماندند و هیچ سامانهٔ چندجسمی‌ای
شبیه‌سازی نمی‌شود و Launched و Connected صفر ماندند
و سنجاق ماند.
حدس‌های برچسب‌خورده در docstring فایل‌اند: قرارداد
آرگومان ساده‌شدهٔ نام‌های تازه (هر هشت نام فقط نام
هدف و شمار رکورد می‌گیرند؛ کتابخانه‌ای باز نمی‌شود و
مؤلفه‌ای خوانده نمی‌شود و اتصال‌دهنده‌ای برداشته
نمی‌شود و چارچوبی افزوده نمی‌شود و ساختاری رسم
نمی‌شود و حالتی حساب نمی‌شود و نمایشی ساخته نمی‌شود
و مسیر مفصلی خوانده نمی‌شود)، تفسیر Dim1 در هر هشت
override به‌صورت شمارهای ورودی، و میدان‌های
شبیه‌سازی Message و Kind و Mode و Engine و HasCompatMultibody و NumCompatSettings و TotalNumModels و NumNameValuePairs و HasMultibodyAccess و HasMultibodyTemplate و NumMultibodyTemplates و HasImportedModel و NumImportedModels و HasOnshapeExport و NumOnshapeExports و HasAddedConnector و NumAddedConnectors و HasCompiledMultibody و NumCompiledModels و HasComponentPaths و NumComponentPathQueries و HasConnectorLink و NumConnectorLinks و HasBlockDiagram و NumBlockDiagrams و TargetNameLength و NumLibrariesRead و HasLibrary و LibrariesOpened و NumComponentsRead و HasComponent و ComponentsRead و NumRemovedConnectors و HasRemovedConnector و ConnectorsRemoved و NumAddedFrames و HasAddedFrame و FramesAdded و NumStructurePlots و HasStructurePlot و StructurePlotsMade و NumComputedStates و HasComputedState و StatesComputed و NumVisualizations و HasVisualization و VisualizationsMade و NumJointPrimitivePaths و HasJointPrimitivePath و JointPrimitivePathsRead و TotalParams نام‌های تازه. هیچ معنای
ساختگی تمام‌بسته اعلام نشد و هیچ D تمام‌بسته نیست؛ هر
هشت نیمه‌بسته‌اند.

هیچ پین test_fuzz903 برداشته نشد (هر ۸ پین D1 تا D8
ماند، چون هیچ‌یک موفقیت غیرمنتظره نداد و صفرهای
صادقانهٔ گام ۹۰۳ دست‌نخورده ماندند)؛ آن نگهبان همچنان
۱۳ تست دارد و فایلش دست نخورد. فازینگ خود گام: ۱۸۰
کیس و ۶۳٬۳۶۰ عنصر، ناهمخوانی ۰، سه بذر ۹۰۶ و ۱۹۰۶ و
۲۹۰۶، در برابر مرجع تحلیلی مستقل سبد گام ۹۰۳ و
متن‌های واقعی نوع و شیوه و موتور و شمارهای رجیستری
سازگاری و حساب واقعی نام‌های تازه و چک‌سام و صفرهای
Launched و Connected؛ بازاجرای سبد ۹۰۳: ۲۷۰ کیس و
۲۵٬۹۲۰ عنصر، ناهمخوانی ۰.
نگهبان test_compat906: ۲۱ تست (۱۳ سبز و ۸ سنجاق
مانده: شکل تک‌خروجی، قالب و واردکردن، صادرکردن از
Onshape، اتصال‌دهنده و پیوند، کامپایل و مسیرها،
نمودار بلوکی، نحو مستند، مانده و مرز موتور) و
test_fuzz903: ۱۳ تست
(۵ سبز و ۸ سنجاق)؛ مجموع هر دو ۳۴ تست با ۱۸ سبز و
۱۶ سنجاق.
