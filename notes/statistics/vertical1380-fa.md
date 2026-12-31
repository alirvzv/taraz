# عمق عمودی ۱۳۸۰ — پوشش fitdist (Statistics)

عددها نخست: ۱۳۴ کیس، پیش از اصلاح ۱۹ سبز (۱۶ خطای اعتبارسنجی که مسیر خطای قدیمی هم می‌داد + ۳ رگرسیون) و پس از اصلاح ۱۳۴/۱۳۴ سبز. شاهد و نگهبان: `tests/statistics/test_vertical1380.py` (مستقیم اجرا شود شمار هر بخش را چاپ می‌کند). اصلاح همه در `ext/statistics/ext_statistics1380.py` است (رپر `call_named` مثل گام ۱۳۷۳، فقط نام‌های تازه را می‌گیرد و هشت نام هسته بی‌تغییر واگذار می‌شوند)؛ `mr.py` دست نخورد و کامیت نشد. فایل ایندکس مشترکی لازم نبود؛ ماژول‌های `ext/` خودکار لود می‌شوند.

## چرا این شکاف

پروب زنده پیش از کار: `pdf/cdf/icdf/random` و `mean/std/var/median/iqr/truncate/negloglik` روی شیء توزیع سالم بودند (گام ۱۳۷۳)، ولی `fitdist` فقط هشت نام هسته را می‌گرفت (Normal و Exponential و Weibull و Gamma و Lognormal و Beta و Poisson و Uniform) و هر چهارده توزیع دیگری که `makedist` از گام ۱۳۷۳ می‌سازد برازش نمی‌شدند. `paramci` و `proflik` هم نیستند، ولی بدون برازش این چهارده، لایهٔ بعدیِ عمودی همین برازش است.

## اوراکل

`scipy.stats` با مسیر مستقل: برازش خود scipy (`.fit` با قید مکان ثابت) برای MLEهای عددی، فرم بسته برای Rayleigh و HalfNormal و InverseGaussian و Binomial، و پروفایل دقیق روی R برای NegativeBinomial. دادهٔ هر توزیع نمونهٔ ثابت با بذر ۱۳۸۰ از همان توزیع است (۲۰۰ تا ۳۰۰ مشاهده). پارامتر ثابتِ مستند از صفحه‌های MathWorks چک شد: Binomial ‏N از گزینهٔ الزامی `'NTrials'` می‌آید و برآورد نمی‌شود (p = میانگین/N)، GeneralizedPareto ‏theta برآورد نمی‌شود و صفر است و داده باید از آن بزرگ‌تر باشد، HalfNormal ‏mu برآورد نمی‌شود و صفر است. Octave در این بوت نیست، پس ادعای تفاضلی Octave نداریم.

## سبز برحسب بخش (پیش ← پس)

S01 پارامترهای برازش در برابر اوراکل ۰/۱۴ ← ۱۴/۱۴؛ S02 ‏NLogL و برابری `negloglik(pd,x)` با آن ۰/۲۸ ← ۲۸/۲۸؛ S03 فیلدهای Mean/Variance و روش‌های `mean/std` ‏۰/۲۸ ← ۲۸/۲۸؛ S04 ‏pdf/cdf/icdf روی شیء برازش‌شده ۰/۴۰ ← ۴۰/۴۰؛ S05 شکل شیء و حذف NaN و فیلد پارامتر ۰/۵ ← ۵/۵؛ S06 خطاهای اعتبارسنجی ۱۶/۱۶ ← ۱۶/۱۶؛ S07 رگرسیون ۳/۳ ← ۳/۳.

## چه ساخته شد

- `fitdist(x,name)` برای چهارده توزیع: Rayleigh ‏(B)، Logistic ‏(mu,sigma)، ExtremeValue ‏(mu,sigma)، GeneralizedExtremeValue ‏(k,sigma,mu)، GeneralizedPareto ‏(k,sigma,theta=0)، NegativeBinomial ‏(R,p)، Rician ‏(s,sigma)، Nakagami ‏(mu,omega)، BirnbaumSaunders ‏(beta,gamma)، InverseGaussian ‏(mu,lambda)، HalfNormal ‏(mu=0,sigma)، Burr ‏(alpha,c,k)، tLocationScale ‏(mu,sigma,nu)، Binomial ‏(N از NTrials و p). نام و ترتیب پارامترها همان مستند و همان شیء `makedist` گام ۱۳۷۳ است، پس همهٔ روش‌های شیء بی‌تغییر رویش کار می‌کند (در S02 تا S04 سنجیده شد، `random` و `truncate` هم دستی چک شد).
- MLE فرم‌بسته هرجا هست (Rayleigh و HalfNormal و InverseGaussian و Binomial)؛ باقی کمینه‌سازی NLL دقیق (`logpdf/logpmf` ‏scipy) روی پارامترهای مثبتِ لگاریتمی از شروع گشتاوری، با ری‌استارت Nelder-Mead تا همگرایی.
- شکل شیء همان `fitdist` هسته است (DistributionName و ParameterNames و ParameterValues و Params و NumParameters و NumObservations و NLogL و Mean و Variance) به‌علاوهٔ یک فیلد برای هر پارامتر، مثل چیزی که گام ۱۳۱۲ برای هشت نام هسته اضافه می‌کند. NaN حذف می‌شود، مثل هسته.
- اعتبارسنجی تکیه‌گاه هر توزیع (نامنفی/مثبت/شمارشی)، نبودن NTrials، دادهٔ بالای N، گزینهٔ ناشناخته یا NTrials روی توزیع دیگر، دادهٔ ثابت و کمتر از دو مشاهده — همه خطای نام‌دار فارسی، نه جواب ساختگی.

## رگرسیون

`test_vertical1373` ‏۱۶۱/۱۶۱ و `test_vertical1312` ‏۲۵۶/۲۵۶ سبز. (درخت هنگام اجرا فایل‌های لاین‌های موازی را هم داشت؛ دست نخوردند.)

## لبه‌های باز و بزرگ‌ترین شکاف بعدی

- `tLocationScale` روی دادهٔ نزدیک‌نرمال: nu به مرز بی‌نهایت می‌رود (روی نمونهٔ ۸تایی پروب ۵٫۵e15 شد؛ `mle` موجود هم روی همان داده ۱٫۹e7 می‌داد). رفتار مرزی صادقانه است ولی سقف مستندی برایش نگذاشتیم.
- NegativeBinomial با واریانس ≤ میانگین: MLE روی مرز R→∞ است؛ بهینه‌ساز R بزرگ برمی‌گرداند و تست فقط دادهٔ بیش‌پراکنده را می‌سنجد.
- `NumParameters` شمار همهٔ پارامترهای شیء است (از جمله ثابت‌ها مثل N و theta و mu)، هم‌سبک هسته؛ این‌که متلب برای پارامتر ثابت چه می‌شمارد وریفای نشده.
- بزرگ‌ترین شکاف بعدی این خانواده: `paramci` و `proflik` روی شیء برازش‌شده (حالا که برازش هر ۲۲ توزیع هست، لایهٔ طبیعی بعدی است)؛ بعدش گزینه‌های `fitdist` ‏(Censoring و Frequency و By) و خانواده‌های هنوز نساختهٔ `makedist` ‏(Kernel و Stable و Loglogistic و Loguniform و Triangular و Multinomial و PiecewiseLinear و Pearson).
