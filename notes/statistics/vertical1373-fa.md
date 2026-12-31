# عمق عمودی ۱۳۷۳ — شیءهای توزیع آمار (Statistics)

عددها نخست: ۱۶۱ کیس، پیش از اصلاح ۱۶ سبز (۱۳ خطای اعتبارسنجی که مسیر خطای قدیمی هم می‌داد + ۳ رگرسیون) و پس از اصلاح ۱۶۱/۱۶۱ سبز. شاهد و نگهبان: `tests/statistics/test_vertical1373.py` (مستقیم اجرا شود شمار هر بخش را چاپ می‌کند). اصلاح همه در `ext/statistics/ext_statistics1373.py` است (رپر `call_named` مثل گام ۱۳۱۲ + دو تابع تازهٔ رجیستری)؛ `mr.py` دست نخورد و کامیت نشد.

## چرا این خانواده و این شکاف

آمار کم‌عمق‌ترین خانوادهٔ `ext/` بود (یک فایل، ۳۰۳ خط) و یادداشت ۱۳۱۲ بزرگ‌ترین شکاف بعدی‌اش را عمق `fitdist`/`makedist` نامیده بود. سنجش زنده نشان داد `makedist` فقط Normal و tLocationScale می‌ساخت (باقی‌ماندهٔ D2 گام ۵۹۷) و روش‌های مستند شیء توزیع — `mean` و `std` و `var` و `median` و `iqr` — روی هر شیئی خطا می‌دادند و `truncate` و `negloglik` اصلاً نبودند.

## اوراکل

`scipy.stats` برای هر ۲۰ توزیع (cdf/pdf/icdf و میانگین و واریانس و چارک‌ها با پارامتربندی متلبی) و انتگرال عددی مستقل `scipy.integrate.quad` برای گشتاورهای بریدهٔ پیوسته؛ پیش‌فرض‌های مستند از صفحه‌های شیء MathWorks چک شد (Gamma ‏a=b=1، Binomial ‏N=1 و p=0.5، Rician ‏s=sigma=1، GeneralizedPareto ‏k=sigma=theta=1، GeneralizedExtremeValue ‏k=0 و sigma=1 و mu=0، ExtremeValue ‏mu=0 و sigma=1، NegativeBinomial ‏R=1 و p=0.5، Exponential ‏mu=1). Octave در این بوت نیست، پس ادعای تفاضلی Octave نداریم.

## سبز برحسب بخش (پیش ← پس)

S01 ساخت شیء ۰/۲۹ ← ۲۹/۲۹؛ S02 ‏cdf/pdf/icdf ‏۰/۶۰ ← ۶۰/۶۰؛ S03 روش‌های خلاصه ۰/۲۴ ← ۲۴/۲۴؛ S04 برش ۰/۲۶ ← ۲۶/۲۶؛ S05 ‏negloglik ‏۰/۶ ← ۶/۶؛ S06 خطاهای اعتبارسنجی ۱۳/۱۳ ← ۱۳/۱۳؛ S07 رگرسیون ۳/۳ ← ۳/۳.

## چه ساخته شد

- `makedist` برای ۲۰ توزیع دیگر: Exponential و Weibull و Gamma و Beta و Lognormal و Uniform و Poisson و Binomial و Rayleigh و Logistic و ExtremeValue و GeneralizedExtremeValue و GeneralizedPareto و NegativeBinomial و Rician و Nakagami و BirnbaumSaunders و InverseGaussian و HalfNormal و Burr؛ با نام پارامتر مستند (Weibull ‏A/B، Binomial ‏N/p، NegativeBinomial ‏R/p، Uniform ‏Lower/Upper، Rayleigh ‏B)، پیش‌فرض، اعتبارسنجی تکیه‌گاه (مثبت/نامنفی/احتمال/صحیح مثبت و Lower<Upper) و فیلدهای پارامتر و Mean و Variance. شیء همان ساختار تک‌عضوی قبلی است، پس pdf/cdf/icdf/random گام ۱۱۷۷ بی‌تغییر رویش کار می‌کند.
- `mean/std/var/median/iqr(pd)` برای هر شیء توزیع، از جمله Normal و tLocationScale و خروجی `fitdist`.
- `truncate(pd,lower,upper)` تازه: شیء نرمال‌شده با IsTruncated و Truncation و Mean/Variance بریده (پیوسته با انتگرال چندک گاوس-لژاندر ۲۵۶ نقطه‌ای، گسسته با جمع pmf)؛ cdf/pdf/icdf/random آن نرمال‌سازی می‌شود و برش دوباره اشتراک بازه‌هاست. نکتهٔ گسسته: جرم بریده از F(lo−) حساب می‌شود، نه F(lo)، وگرنه pmf نقطهٔ پایین جا می‌ماند (در همین اجرا گرفته و بسته شد: ۱۵۷ ← ۱۶۱).
- `negloglik(pd,x)` تازه: ‎−sum(log pdf)‎، بیرون تکیه‌گاه Inf، و برای شیء fitdist با NLogL خودش یکی است.

## رگرسیون

`test_vertical1312` ‏۲۵۶/۲۵۶ سبز؛ نگهبان‌های compat597 و compat1177 با unittest سبز (۳۱ تست، ۹ شکست موردانتظار از پیش). pytest در این بوت نیست.

## بزرگ‌ترین شکاف بعدی این خانواده

`makedist` برای Kernel و Stable و Loglogistic و Loguniform و Triangular و Multinomial و PiecewiseLinear و Pearson و خانواده‌های shifted هنوز نیست؛ `paramci` و `proflik` نیستند؛ `fitdist` هنوز فقط هشت نام هسته را می‌گیرد (Rayleigh و Logistic و ExtremeValue و tLocationScale و بقیهٔ برازش‌ها مانده‌اند).
