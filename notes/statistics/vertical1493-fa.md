# گام ۱۴۹۳ — خانوادهٔ لاگ‌لاجستیک (عمق عمودی آمار)

<!-- غلام: هر پنج تابع خانوادهٔ لاگ‌لاجستیک تعریف‌نشده
بودند و با هم بسته شدند؛ عددها از اجرای همین درخت‌اند. -->

**حکم عددی:** بیلتین ۷٬۴۹۵ ← **۷٬۵۰۰**؛ نگهبان تازه ۹ تست
سبز.

## پروب پیش از کار (درخت ۱۴۹۲)

`loglogisticpdf(1,0,1)` و `loglogisticcdf(1,0,1)` و
`loglogisticinv(0.5,0,1)` و `loglogisticrnd(0,1)` و
`loglogisticstat(0,1)` هر پنج «تابع تعریف‌نشده» بودند، در
حالی که `makedist('Loglogistic','mu',0,'sigma',0.25)` از
پیش بود و در x=1 مقدار pdf=1 و cdf=1/2 و icdf=1 و میانگین
1.11072073 و واریانس 0.33709578 می‌داد و
`pdf('Loglogistic',1,0,1)=1/4` بود. معناشناسی از صفحه‌های
مستند MathWorks بازسازی شد، بی‌کپی کد. makedist دست نخورد.

## چه ساخته شد

- `ext/statistics/ext_compat_stats1493.py` — هر پنج تابع با
  قرارداد مستند mu مقیاس لگاریتمی و sigma شکل لگاریتمی
  (sigma>0)؛ اگر Y لاجستیک باشد X=exp(Y) است و پشتیبانی
  x>0:
  - `y=loglogisticpdf(x,mu,sigma)` با
    pdf=cdf*(1-cdf)/(sigma*x) و صفر برای x<=0.
  - `y=loglogisticcdf(x,mu,sigma)` سیگموید
    z=(ln x-mu)/sigma با شاخهٔ پایدار.
  - `x=loglogisticinv(p,mu,sigma)` با
    exp(mu+sigma*ln(p/(1-p))) و سرهای p=0 و p=1 به‌ترتیب
    0 و Inf.
  - `r=loglogisticrnd(mu,sigma)` و فرم‌های اندازه
    `loglogisticrnd(mu,sigma,m,n)` و
    `loglogisticrnd(mu,sigma,[m n])` با تبدیل وارون از
    جریان rng مفسر، پس `rng(seed)` تکرارپذیر است؛ با
    اندازه پارامترها اسکالرند و بی‌اندازه عنصری پخش
    می‌شوند (قرارداد unifrnd همین درخت).
  - `[m,v]=loglogisticstat(mu,sigma)` با میانگین
    exp(mu)*pi*sigma/sin(pi*sigma) برای sigma<1 و Inf
    برای sigma>=1؛ واریانس
    exp(2mu)*(2pi*sigma/sin(2pi*sigma)-(pi*sigma/sin(pi*sigma))^2)
    برای sigma<0.5 و Inf برای sigma>=0.5.
  - x/p و پارامترها عنصری پخش می‌شوند؛ پارامتر نامعتبر
    یا p بیرون [0,1] عنصری NaN می‌دهد، قرارداد betapdf
    همین درخت.
- درز شناخته‌شده: مسیر موجود makedist در sigma=1 واریانس
  NaN می‌دهد ولی خانوادهٔ مستند Inf؛ makedist این گام دست
  نخورد.

## شاهد (اوراکل مستقل از مسیر پیاده‌سازی)

- مقادیر دستی در mu=0 و sigma=1: pdf(1)=1/4 و cdf(1)=1/2 و
  inv(0.5)=1 و stat=[Inf Inf]؛ در sigma=0.25 میانگین
  (pi/4)/sin(pi/4) و pdf(1)=1؛ آستانه‌های sigma=0.5 و
  0.75 و 2 برای Inf شدن واریانس و میانگین.
- تفاضلی در برابر SciPy `fisk` با c=1/sigma و
  scale=exp(mu) در پنج پیکربندی: pdf و cdf و ppf و
  میانگین و واریانس متناهی تا ۱e-12.
- سازگاری با سطح makedist موجود در sigma=0.25 و واریانس
  Inf هر دو در sigma=0.75.
- انتگرال عددی pdf روی شبکهٔ لگاریتمی برابر ۱ و میانگین
  از انتگرال x*pdf برابر (pi/4)/sin(pi/4)؛ رفت‌وبرگشت
  cdf(inv(p))=p.
- مونت‌کارلوی ۲۰۰۰۰ قرعهٔ بذرثابت در sigma=0.25: میانگین
  در برابر مقدار مستند، پشتیبانی x>0، اندازه و
  تکرارپذیری بذر و پخش پارامتر آرایه‌ای.
- خطاهای شمار ورودی و پارامتر آرایه‌ای با اندازه.

## وریفای

- نگهبان ۱۴۹۳: ۹ تست سبز.
- vertical14xx: ۲۳۶ سبز؛ هسته ۱۸۶۹/۱۸۶۹؛ پیکره ۱۴۴/۱۴۴.
- سطح‌ها همگام: README و README-fa و README-public و
  index.html و llms.txt و benchmarks.json و pyproject و
  DOCS-fa و بازتولید FUNCTIONS-en (۷٬۵۰۰).
- `mr.py` دست نخورد؛ مسیرهای داغ سرعت بی‌تغییر.
- کامیت روی برنچ dev/taraz-loop است، نه master/main.

## شکاف بعدی

۱. خانواده‌های birnbaumsaunders و inversegaussian و
rician هنوز غایب‌اند.
۲. corpus48 شخص ثالث و بدهی پین expectedFailure.
پوش ممکن نیست: remote نیست و gh احراز نشده است.
