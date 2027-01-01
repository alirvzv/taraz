# گام ۱۴۷۸ — قابلیت فرایند و خط‌های مرجع: capafit و capaplot و refline و refcurve و polytool و manovacluster + خطای صریح fitdist/makedist

<!-- غلام: یادداشت هماهنگ‌کنندهٔ گام ۱۴۷۸؛ عددها از اجرای
خودم روی همین درخت‌اند. -->

**شکاف:** یادداشت گام ۱۴۷۷ دو کار نام برده بود: بازسنجی عمق
fitdist برای خانواده‌های makedist-only و سطح بعدی آمار
(کنترل‌کیفیت و قابلیت اطمینان). پروب پیش از اصلاح:
`capafit` و `capaplot` و `refline` و `refcurve` و `polytool`
و `manovacluster` هر شش «تابع تعریف‌نشده» بودند؛
`fitdist(x,'Triangular')` و `fitdist(x,'F')` و
`fitdist(x,'Hypergeometric')` به خطای کهنهٔ هسته می‌افتادند
که توزیع را «شناخته نیست» می‌گفت و فقط هشت نام نخست fitdist
را فهرست می‌کرد، در حالی که Triangular خانوادهٔ مستند
makedist است و F و Hypergeometric صورت عمومی مستند دارند و
شیء توزیع ندارند؛ `makedist('F')` و
`makedist('Hypergeometric')` هم با فهرست کهنه خطا می‌دادند.
پیکرهٔ ثابت پیش از تغییر روی همان درخت بازسنجیده شد:
۱۴۴/۱۴۴ (۱۱ دامنه موازی).

**معناشناسی مستند:** `capafit(data,specs)` شاخص‌های قابلیت
برای دادهٔ نرمال در برابر حدود مشخصات [LSL USL] است (هر حد
می‌تواند بی‌نهایت باشد): mu و sigma نمونه‌ای، p احتمال
بیرون مشخصات، Cp و Cpu و Cpl و Cpk. `capaplot` هیستوگرام با
چگالی نرمال برازش‌شده است. `refline` خط مرجع
y=slope*x+intercept و `refcurve` منحنی چندجمله‌ای با ضرایب
نزولی است. `polytool` برازش چندجمله‌ای درجهٔ n با بازهٔ
اطمینان پاسخ میانگین است. `manovacluster` درخت خوشهٔ
میانگین گروه‌ها از stats ساختهٔ manova1 با فاصلهٔ
ماهالانوبیس gmdist است.

**اصلاح — `ext/statistics/ext_compat_stats1478.py` تازه**
(`mr.py` دست نخورد؛ ext_compat آخر لود می‌شود و این فایل
بیرونی‌ترین wrapper آمار است):

- قرارداد خروجی مثل qqplot و probplot همین درخت داده‌ای
  است، نه دستگیره و شکل تعاملی: `[h,stats,centers,counts]`
  برای capaplot (h منحنی چگالی)، دو سر خط برای refline،
  `[x y]` برای refcurve، `[p,xgrid,ygrid,ylo,yhi]` برای
  polytool و `[Z,labels]` برای manovacluster با قرارداد
  شماره‌گذاری linkage. در هر شش راهنما صریح نوشته شده.
- fitdist برای Triangular خطای نام‌دار makedist-only و
  fitdist و makedist برای F و Hypergeometric خطای نام‌دار
  generic-only با مثال صورت عمومی می‌دهند؛ مسیرهای سالم
  (fitdist نرمال، makedist Triangular، pdf عمومی F، فهرست
  بی‌آرگومان makedist) دست نخورده‌اند و نگهبان چکشان می‌کند.
- شش نام به ایندکس DOCS-fa اضافه و شمار بیلتین روی همهٔ
  سطح‌ها ۷٬۴۶۵→۷٬۴۷۱ همگام شد: README و README-fa و
  README-public و index.html و llms.txt و benchmarks.json و
  pyproject.toml؛ خط منشأ llms.txt هم که از گام ۱۴۷۵ مانده
  بود تازه شد.

**شاهد پس از اصلاح:** نگهبان
`tests/statistics/test_vertical1478.py` ‏۶ تست سبز با اوراکل
مستقل از مسیر پیاده‌سازی: شاخص‌های قابلیت از تعریف کتابی با
scipy norm.cdf، اوج چگالی capaplot از فرمول نرمال، سرهای خط
و منحنی دستی، ضرایب polytool از numpy polyfit و کران پاسخ
میانگین از فرمول رگرسیون و چندک t، ادغام‌های manovacluster
دستی روی gmdist معلوم، و متن خطاهای fitdist/makedist با نام
خانواده و مسیر درست و نبود «شناخته نیست». هسته و پیکرهٔ پس
از تغییر در پیام کامیت ثبت می‌شوند. مسیرهای داغ سرعت دست
نخوردند (`mr.py` بی‌تغییر).

**ماندهٔ صادقانه:** متلب روی این ماشین نیست؛ بازهٔ x در
refline و refcurve (محور پیش‌فرض [0,1]، چون محوری نیست که
حدش را ارث ببرد؛ refcurve آرگومان دوم [lo hi] را به‌عنوان
افزونهٔ صریح می‌گیرد)، شمار خانهٔ هیستوگرام capaplot
(ceil(sqrt(n)))، شبکه‌های ۱۰۱نقطه‌ای، میانگین‌پاسخ بودن
کران polytool، قاعدهٔ ادغام manovacluster (میانگین‌پیوند) و
متن دقیق خطاها فرض ثبت‌شده‌اند، نه واقعیت وریفای‌شده.
`lsline` و `gline` اسکتر محور جاری می‌خواهند و `rsmdemo`
دموی تعاملی است؛ هر سه تعریف‌نشده ماندند تا دادهٔ ساختگی
برنگردد.

**شکاف بعدی:** سطح بعدی آمار (مثلاً عمق controlchart برای
نوع‌های p/np/u/c و ewma/cusum اگر ناقص باشند، یا خانوادهٔ
قابلیت اطمینان) و بازسنجی پختگی هفتگی. پوش روزانه ممکن
نیست: کلون remote ندارد و gh احراز نشده است.
