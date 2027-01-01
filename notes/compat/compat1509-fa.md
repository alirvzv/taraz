# گام ۱۵۰۹ — inputParser (محور بعدی گام ۱۵۰۸: اسکاوت پیکرهٔ تازه)

<!-- غلام: inputParser الگوی استاندارد آرگومان متلب است و
کاملاً نبود؛ عددها از اجرای همین درخت‌اند. -->

**حکم عددی:** بیلتین ۷٬۵۱۸ ← **۷٬۵۲۱** (inputParser و
addRequired و addOptional تازه؛ ezplot/fplot/zplane گام‌های
۱۵۰۵/۱۵۰۷ هم در همین همگام‌سازی سطح‌ها از ۷٬۵۱۵ جا افتاده
بودند و گرفته شدند)؛ نگهبان تازه ۱۴ تست سبز؛ پیکرهٔ ۴۸تایی
ثابت ۴۱/۴۸ (۷ شکست غیرشکاف: ۲ تایپوی خود اسکریپت، ۱ ورودی
تعاملی، ۴ داده/مسیر ویندوزی گمشده).

## پروب پیش از کار

`p=inputParser;` با «متغیر تعریف‌نشده» و `inputParser()` با
«تابع تعریف‌نشده» می‌مرد. معناشناسی از مستند MathWorks و
اوراکل GNU Octave 8.4 (inputParser خودش) بازسازی شد، بی‌کپی
کد: اختیاری جلوی نام پارامتر یا struct می‌ایستد، پیش‌فرض
اعتبارسنجی نمی‌شود، نام تکراری و ترتیب غلط طرح خطاست،
KeepUnmatched ناشناخته‌ها را در Unmatched می‌نشاند، پارامتر
تکراری آخرین مقدار را می‌گیرد. PartialMatching طبق مستند
متلب پیش‌فرض روشن است (پیشوند یکتا)؛ Octave آن را پیاده
نکرده و خاموش است — این‌جا مستند متلب برنده است.

## چه ساخته شد

- هستهٔ mr.py: `InputParserObject` شیء handle مثل
  containers.Map؛ addRequired/addOptional/addParameter/parse
  در هر دو صورت تابعی و متدی (`p.parse(...)`)؛ ویژگی‌های
  FunctionName/Parameters/Results/Unmatched/UsingDefaults/
  KeepUnmatched/PartialMatching/CaseSensitive/StructExpand؛
  صورت برهنهٔ `p=inputParser;`؛ class/isa('handle')/isobject
  و properties/methods/isprop/ismethod.
- مالکیت اسم‌ها یکی ماند: addParameter نزد ext_fuzz899/
  compat902 (صورت دونعددی قدیمی سر جایش است) و parse نزد
  ext_compat557 (پارسر مأموریت UAV سر جایش است)؛ هر دو صورت
  inputParser را به هسته برمی‌گردانند. validateattributes از
  پیش در ext_phase616 بود و به‌عنوان اعتبارسنج کار می‌کند:
  `@(v) validateattributes(v,{'numeric'},{'scalar'})`.
- سطح‌ها همگام شدند: README و README-fa و README-public و
  index.html و llms.txt و pyproject و benchmarks.json و
  DOCS-fa (ایندکس) و FUNCTIONS-en بازتولیدشده با enreference.

## وریفای

- نگهبان ۱۵۰۹: ۱۴ تست سبز (پیش‌فرض‌ها، رد شدن اختیاری،
  تطابق جزئی و بی‌حساسیت حروف، StructExpand، KeepUnmatched و
  نام مستعار handle، صورت متدی، اعتبارسنج validateattributes،
  خطاها، سطح properties/methods، صورت قدیمی addParameter).
- نگهبان‌های ۱۴۹۸–۱۵۰۹ + compat557 + compat902 + fuzz899:
  ۱۱۵ تست سبز (۱۸ expected failure از پیش).
- هسته: اجرای کامل test_mr.py؛ نخست فقط ایندکس DOCS-fa
  افتاد (سه اسم تازه نبودند) و پس از افزودن مستقیم چک شد
  هیچ بیلتینی از ایندکس جا نیست.
- پیکرهٔ ۴۸تایی: ۴۱/۴۸ ثابت (results-1509.json). بنچ اسموک
  scale 0.01 سالم؛ مسیرهای داغ دست نخوردند.

محور بعدی: extrema vecdim tie (fuzz1041) / سرعت حلقهٔ فراخوانی
کاربر ۱۹۰µs / اسکاوت پیکرهٔ تازهٔ دیگر.
