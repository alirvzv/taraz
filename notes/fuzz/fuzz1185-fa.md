# فازینگ ۱۱۸۵ — یادگیری ماشین نظارت‌شده و اعتبارسنجی (لاین ۲)

**عددها:** ۱٬۲۲۰ مورد، ۳٬۹۹۲ عنصر سنجیده، ۸۷۰ ناهمخوانی در ۱۱ ردهٔ نقص (D02 تا D12). بذر 11851185، اسکریپت `fuzz/fuzz1185.py`، تست نگهبان `tests/fuzz/test_fuzz1185.py` (۱۵ تست: ۴ سبز، ۱۱ شکست موردانتظار، اجرا و سبز وریفای شد). سنگین‌ترین رده D03 است: ۱۲۰ ناهمخوانی؛ پس از آن D05 و D06 هر یک ۱۰۰.

## انتخاب سطح و شاهد پوشش

هیچ گذر فازی پیشین سطح نظارت‌شدهٔ Statistics and Machine Learning Toolbox را نسنجیده بود: `fitcknn` و `fitcnb` و `fitctree` و `fitcsvm` و `fitcdiscr` و `fitcensemble` و `fitcgp` و خانوادهٔ رگرسیون `fitr*` و `predict` و `loss` و `crossval` و `cvpartition` و `confusionmat` و `perfcurve` فقط از گام‌های فازی ۳۴۶ تا ۳۵۷ حاضرند. خانواده‌های اخیر فازینگ — آزمون فرض ۱۱۷۸، توزیع‌ها ۱۱۷۱، موجک ۱۱۶۶، کنترل ۱۱۵۹، مالی ۱۱۵۳، بهینه‌سازی ۱۱۴۷، تصویر ۱۱۴۰، هندسه ۱۱۳۵، رده‌ای ۱۱۳۰، جدول ۱۱۲۶، سیگنال ۱۱۱۵، گراف ۱۱۱۰، تاریخ ۱۱۰۵ — هیچ‌یک این سطح را نمی‌پوشانند.

## مرجع و درجهٔ شاهد

- **اوارکل‌ثابت‌شده (فرم بسته در اسکریپت):** برچسب و امتیاز وزن‌دار KNN برای هشت فاصله و سه وزن و `Standardize`؛ برچسب بیز سادهٔ گاوسی و LDA و QDA و diag؛ برچسب خوشه‌های جداشدنی برای درخت و SVM و آنسامبل و GP؛ پیش‌بینی رگرسیون خطی دقیق؛ اندازه‌های `cvpartition`؛ شمارش و `Order` در `confusionmat`؛ AUC در `perfcurve` با Mann-Whitney.
- **مستند-فرض‌شده (متلب زنده در دست نیست):** `predict(mdl,X)` برای هر مدل برازش‌شده؛ `loss` و `resubLoss` و `crossval` و `kfoldLoss` و `kfoldPredict` و گزینهٔ `'CrossVal'`؛ روش‌های `test` و `training` و `repartition` در `cvpartition`؛ گزینه‌های `Prior` برداری و `Cost` و `ClassNames` و `Weights` و `PredictorNames`؛ فاصله‌های `seuclidean` و `mahalanobis`؛ روش‌های آنسامبل فراتر از Bag و AdaBoostM1؛ وجود `fitcnet` و `fitckernel` و `fitclinear` و `fitrensemble` و `fitrsvm` و `fitrgp` و `fitrnet` و `rocmetrics` و `confusionchart`؛ ویژگی `NumNodes` درخت.
- **سنجیده نشد:** متن خطا، شکست تساوی، کالیبراسیون امتیاز SVM و GP و آنسامبل، بهینه‌سازی ابرپارامتر، خروجی نموداری.

## سبزها (ناهمخوانی صفر)

- **D01 هستهٔ KNN (۱۸۰ مورد):** برچسب و امتیاز برای euclidean و squaredeuclidean و cityblock و chebychev و minkowski و cosine و correlation و hamming، با وزن‌های equal و inverse و squaredinverse و `Standardize`، همه با اوارکل فرم‌بسته خواند.
- پیش‌بینی `fitctree` روی دادهٔ جداشدنی (۶۰)، پیش‌بینی `fitrlinear` روی رابطهٔ خطی دقیق (۱۷)، اندازه‌های KFold و HoldOut و LeaveOut در `cvpartition` (۴۵)، و `confusionmat` با `Order` و AUC در `perfcurve` (۴۸).

## رده‌های نقص و بازتولید کمینه

علت ریشه‌ای بزرگ‌ترین سهم، یک جاست و در `mr.py` است (این لاین دستش نزد): `_predict_builtin` فقط سه صورت را می‌شناسد — مدل دارای `Beta` ‏(fitlm/fitglm)، دارای `CutPredictor` ‏(fitctree) و دارای `NumNeighbors` ‏(fitcknn) — و هر مدل برازش‌شدهٔ دیگر را با خطای «predict: mdl مدل fitlm است» رد می‌کند. حدود ۴۱۱ ناهمخوانی از ۸۷۰ از همین یک علت است.

- **D03 — `fitcnb` پیش‌بینی ندارد (۱۲۰، سنگین‌ترین رده):** `m=fitcnb(X,Y); predict(m,[0.2 0.2])` خطای بالا را می‌دهد؛ هر چهار صورت گزینه‌ای همین سرنوشت را دارند.
- **D05 — `fitcsvm` پیش‌بینی ندارد (۱۰۰):** هر سه کرنل linear و rbf و polynomial و صورت‌های `BoxConstraint` و `Standardize` و `KernelScale` برازش می‌شوند، اما `predict` خطا می‌دهد.
- **D06 — `fitcdiscr` پیش‌بینی ندارد (۱۰۰):** هر چهار `DiscrimType` ‏(linear و quadratic و diaglinear و diagquadratic) همین خطا را می‌دهند.
- **D07 — `fitcensemble` پیش‌بینی ندارد و روش‌ها ناقص‌اند (۹۰):** Bag و AdaBoostM1 برازش می‌شوند و در `predict` می‌میرند (۶۰)؛ GentleBoost و LogitBoost و RUSBoost در برازش رد می‌شوند (۳۰).
- **D10 — خانوادهٔ زیان و اعتبارسنجی متقابل غایب است (۹۰):** `loss` و `resubLoss` و `crossval` و `kfoldLoss` و `kfoldPredict` تعریف‌نشده‌اند و گزینهٔ `'CrossVal','on'` در `fitcknn` و `fitctree` رد می‌شود.
- **D02 — گزینه‌های مستند `fitcknn` رد می‌شوند (۸۰):** فاصله‌های `seuclidean` و `mahalanobis`، و گزینه‌های `Weights` و `Cost` و `ClassNames` و `Prior` برداری و `NSMethod` و `PredictorNames`، هر یک ۱۰ مورد.
- **D09 — رگرسیون: `fitrtree` پیش‌بینی ندارد و چهار تابع غایب‌اند (۸۳):** `fitrtree` در `predict` می‌میرد (۱۷)؛ `fitrensemble` و `fitrsvm` و `fitrgp` و `fitrnet` تعریف‌نشده‌اند (۶۶).
- **D08 — `fitcgp` پیش‌بینی ندارد و سه تابع طبقه‌بندی غایب‌اند (۷۰):** `fitcgp` در `predict` می‌میرد و `KernelFunction` را نمی‌شناسد؛ `fitcnet` و `fitckernel` و `fitclinear` تعریف‌نشده‌اند.
- **D04 — درخت: ویژگی و گزینه‌های مستند غایب‌اند (۶۰):** `m.NumNodes` فیلد نیست (۲۰)؛ `Prior` و `Cost` و `Weights` در `fitctree` رد می‌شوند (۴۰).
- **D11 — روش‌های `cvpartition` غایب‌اند (۴۵):** `test(c,1)` و `training(c,1)` و `repartition(c)` تعریف‌نشده‌اند؛ اندازه‌ها و شمار طبقه‌ای درست‌اند، اما راه مستند رسیدن به شاخص‌های هر فولد نیست.
- **D12 — ارزیابی: `rocmetrics` و `confusionchart` غایب‌اند (۳۲):** هر دو تعریف‌نشده‌اند؛ `confusionmat` و `perfcurve` سبزند.

## بزرگ‌ترین کلاس برای لاین سازگاری بعدی

بستن دیسپچ `predict` در `_predict_builtin` برای مدل‌های دارای `ModelType` ‏(fitcnb و fitcsvm و fitcdiscr و fitcensemble و fitcgp و fitrtree) به‌تنهایی حدود ۴۱۱ ناهمخوانی از ۸۷۰ را می‌بندد و هر شش ردهٔ D03 و D05 و D06 و D07 و D08 و D09 را هم‌زمان می‌کاهد؛ مدل‌ها از پیش برازش می‌شوند و پارامترهای لازم در ساختارشان هست (Mu و Variance در NB، AlphaSigned و Bias و SupportVectors در SVM، Mu و Sigma و Precision در discr، NodeProbability در آنسامبل و درخت رگرسیون). پس از آن D10 ‏(loss/crossval) بزرگ‌ترین مانده است.
