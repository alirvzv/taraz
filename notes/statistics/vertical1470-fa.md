# گام ۱۴۷۰ — توزیع‌های Loglogistic و Loguniform و PiecewiseLinear

<!-- غلام: یادداشت هماهنگ‌کنندهٔ گام ۱۴۷۰؛ عددها از اجرای
خودم روی همین درخت‌اند. -->

**شاهد پیش از اصلاح:** پروب با `mr.run_source` روی درخت ۱۴۶۹:
هر پنج نام ماندهٔ شکاف (Loglogistic و Loguniform و
Multinomial و PiecewiseLinear و Pearson) در `makedist` و صورت
عمومی `pdf/cdf/icdf/random` خطا می‌دادند و
`fitdist(x,'Loglogistic')` هم خطا می‌داد. پیکرهٔ ثابت در
کامیت ۱۴۶۹ ‏۱۴۴/۱۴۴ ثبت شده؛ اجرای دوبارهٔ این گام روی درخت
نهایی در پیام کامیت می‌آید (اجرای نخست وسط نوشتن فایل تازه
افتاد و ۱۲۳/۱۴۴ خواند، چون نمونه‌ها کد را از دیسک می‌خوانند و
فایل نیمه‌نوشته بود؛ آن عدد شاهد نیست).

**اصلاح — `ext/statistics/ext_compat_stats1470.py` تازه**
(`mr.py` دست نخورد؛ `_stats1470` پس از `_stats1469` بار
می‌شود و بیرونی‌ترین لایهٔ آمار است):

- Loglogistic: `makedist` با پیش‌فرض ۰/۱، لگاریتمش
  Logistic(mu,sigma) است؛ میانگین فقط برای sigma<1 و
  واریانس فقط برای sigma<1/2 وجود دارد (بیرونش Inf/NaN با
  قاعدهٔ وجود گشتاور). `fitdist` با درست‌نمایی بیشینه و
  `Censoring` و `Frequency` و `By` و `Options` وریفای‌شده،
  `mle(...,'distribution','loglogistic')`، `paramci` ‏Wald/lr
  و `proflik`. مستند متلب mu≥0 چاپ کرده ولی mu میانگین
  لگاریتم‌هاست و برازش داده با میانهٔ زیر ۱ به mu منفی
  نیاز دارد؛ هر mu حقیقی پذیرفته می‌شود و این صریح ثبت شد.
- Loguniform: `makedist('Loguniform','Lower',a,'Upper',b)`
  پیش‌فرض ۱/۴، چگالی متناسب با 1/x. در متلب فقط makedist
  دارد؛ `fitdist` خطای نام‌دار می‌دهد.
- PiecewiseLinear: `makedist('PiecewiseLinear','x',xs,'Fx',fs)`
  پیش‌فرض F(0)=0 و F(1)=1؛ سی‌دی‌اف خطی‌تکه‌ای و چگالی
  ثابت‌تکه‌ای، جرم سرها (Fx(1)>0) اتم روی گره است و در
  میانگین/واریانس حساب می‌شود. صورت عمومی در متلب ندارد و
  اضافه نشد.
- متدهای هر سه: pdf/cdf/icdf/random/mean/var/std/median/
  iqr/negloglik/truncate؛ صورت عمومی Loglogistic و
  Loguniform با `'upper'` هم هست.

**وریفای:** نگهبان تازه `tests/statistics/test_vertical1470.py`
‏۱۲ تست سبز؛ اوراکل‌ها مستقل‌اند: اسکیپای fisk برای
Loglogistic و reciprocal برای Loguniform، جرم قطعه‌های
PiecewiseLinear نوشته‌شده در تست، بازیابی پارامتر بذردار
برازش (mu=0.8 و sigma=0.35 با n=4000 در تلرانس ۰٫۰۵/۰٫۰۳)
و توافق cdf نمونهٔ `random`. هسته و آمار و پیکره در پیام
کامیت ثبت می‌شوند. سرعت: مسیر داغ fft/sum/mean دست نخورده؛
بازسنجی این گام fft16 ‏۱٫۱۵–۱٫۱۸× و sum ‏۱٫۰۱–۱٫۰۳× و
mean ‏۰٫۷۰–۰٫۷۲× نوم‌پای خواند و عدد حاکم ۱۴۶۴ می‌ماند.

**ماندهٔ صادقانه:** Multinomial و Pearson هنوز نیستند و
شکاف مجاور بعدی‌اند (Pearson طبقه‌بندی تایپ ۰ تا ۷
می‌خواهد و Multinomial شیء بردار شمارش). قرارداد دقیق
Inf/NaN متلب برای گشتاور Loglogistic در sigma≥1/2 وریفای
نشده است. پوش روزانه همچنان ناممکن است: ریموت نیست و `gh`
احراز نشده.
