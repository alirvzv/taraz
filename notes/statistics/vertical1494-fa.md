# گام ۱۴۹۴ — خانوادهٔ بیرنباوم-ساندرز (عمق عمودی آمار)

<!-- غلام: هر پنج تابع خانوادهٔ بیرنباوم-ساندرز تعریف‌نشده
بودند و با هم بسته شدند؛ عددها از اجرای همین درخت‌اند. -->

**حکم عددی:** بیلتین ۷٬۵۰۰ ← **۷٬۵۰۵**؛ نگهبان تازه ۸ تست
سبز.

## پروب پیش از کار (درخت ۱۴۹۳)

`birnbaumsaunderspdf(1,1,1)` «تابع تعریف‌نشده» بود (همین‌طور
خانواده‌های inversegaussian و rician)، در حالی که
`makedist('BirnbaumSaunders','beta',1,'gamma',1)` از پیش بود
و در x=1 مقدار pdf=0.39894228 و میانگین 1.5 و واریانس 2.25
می‌داد. معناشناسی از صفحه‌های مستند MathWorks بازسازی شد،
بی‌کپی کد. makedist دست نخورد.

نکتهٔ پارامتر: در قرارداد مستند **beta مقیاس و gamma شکل**
است، برعکس حدس اول این گام؛ تست سازگاری با makedist در
beta=0.5 و gamma=2 آن را گرفت (میانگین 1.5 و واریانس 6، نه
2.25 و 1.3125) و خانوادهٔ تازه اصلاح شد، نه makedist.

## چه ساخته شد

- `ext/statistics/ext_compat_stats1494.py` — هر پنج تابع با
  قرارداد مستند beta مقیاس (beta>0) و gamma شکل (gamma>0)؛
  پشتیبانی x>0:
  - `y=birnbaumsaunderspdf(x,beta,gamma)` با
    phi(z)*(sqrt(x/beta)+sqrt(beta/x))/(2*gamma*x) و صفر
    برای x<=0، که z=(sqrt(x/beta)-sqrt(beta/x))/gamma است.
  - `y=birnbaumsaunderscdf(x,beta,gamma)` همان Phi(z) با
    erfc برای دقت دم چپ.
  - `x=birnbaumsaundersinv(p,beta,gamma)` حل بستهٔ
    sqrt(x/beta)-sqrt(beta/x)=gamma*Phi^-1(p) و سرهای p=0
    و p=1 به‌ترتیب 0 و Inf.
  - `r=birnbaumsaundersrnd(beta,gamma)` و فرم‌های اندازه
    با تبدیل وارون از جریان rng مفسر، پس `rng(seed)`
    تکرارپذیر است؛ با اندازه پارامترها اسکالرند و
    بی‌اندازه عنصری پخش می‌شوند (قرارداد unifrnd همین
    درخت).
  - `[m,v]=birnbaumsaundersstat(beta,gamma)` با میانگین
    beta*(1+gamma^2/2) و واریانس
    (beta*gamma)^2*(1+5*gamma^2/4).
  - x/p و پارامترها عنصری پخش می‌شوند؛ پارامتر نامعتبر
    یا p بیرون [0,1] عنصری NaN می‌دهد، قرارداد betapdf
    همین درخت.

## شاهد (اوراکل مستقل از مسیر پیاده‌سازی)

- مقادیر دستی در beta=gamma=1: pdf(1)=1/sqrt(2pi) و
  cdf(1)=1/2 و inv(0.5)=1 و stat=[1.5 2.25]؛ در beta=0.5
  و gamma=2 میانگین 1.5 و واریانس 6؛ در x=beta چگالی
  1/(beta*gamma*sqrt(2pi)).
- تفاضلی در برابر SciPy `fatiguelife` با c=gamma و
  scale=beta در پنج پیکربندی: pdf و cdf و ppf و میانگین
  و واریانس تا ۱e-12.
- سازگاری با سطح makedist موجود در beta=0.5 و gamma=2
  (pdf و cdf و icdf و میانگین و واریانس).
- انتگرال عددی pdf روی شبکهٔ لگاریتمی برابر ۱ و میانگین
  از انتگرال x*pdf برابر 2.25 در beta=2 و gamma=0.5؛
  رفت‌وبرگشت cdf(inv(p))=p.
- مونت‌کارلوی ۲۰۰۰۰ قرعهٔ بذرثابت در beta=2 و gamma=0.5:
  میانگین در برابر مقدار مستند، پشتیبانی x>0، اندازه و
  تکرارپذیری بذر و پخش پارامتر آرایه‌ای.
- خطاهای شمار ورودی و پارامتر آرایه‌ای با اندازه.

## وریفای

- نگهبان ۱۴۹۴: ۸ تست سبز.
- vertical14xx: ۲۴۴ سبز؛ هسته ۱۸۶۹/۱۸۶۹؛ پیکره ۱۴۴/۱۴۴.
- سطح‌ها همگام: README و README-fa و README-public و
  index.html و llms.txt و benchmarks.json و pyproject و
  DOCS-fa و بازتولید FUNCTIONS-en (۷٬۵۰۵).
- `mr.py` دست نخورد؛ مسیرهای داغ سرعت بی‌تغییر.
- کامیت روی برنچ dev/taraz-loop است، نه master/main.

## شکاف بعدی

۱. خانواده‌های inversegaussian و rician هنوز غایب‌اند.
۲. corpus48 شخص ثالث (اجرایش تأیید وفا را دارد) و بدهی
پین expectedFailure.
پوش ممکن نیست: remote نیست و gh احراز نشده است.
