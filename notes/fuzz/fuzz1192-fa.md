# فازینگ ۱۱۹۲ — خوشه‌بندی بی‌ناظر و کاهش بُعد (لاین ۲)

**عددها:** ۱٬۶۰۰ مورد، ۳۲٬۳۸۸ عنصر سنجیده، ۵۲۸ ناهمخوانی در ۱۱ ردهٔ نقص (D02 تا D12). بذر 11921192، اسکریپت `fuzz/fuzz1192.py`، تست نگهبان `tests/fuzz/test_fuzz1192.py` (۱۵ تست: ۴ سبز، ۱۱ شکست موردانتظار، اجرا و سبز وریفای شد). سنگین‌ترین رده D11 است: ۱۲۴ ناهمخوانی؛ پس از آن D05 با ۸۰.

## انتخاب سطح و شاهد پوشش

آخرین فاز اختصاصی این سطح گام ۳۴۶ بود، حدود ۸۴۶ گام پیش، آن‌گاه که هستهٔ `kmeans` و `linkage` و `pca` سنجیده شد. خانواده‌های اخیر — یادگیری نظارت‌شده ۱۱۸۵، آزمون فرض ۱۱۷۸، توزیع‌ها ۱۱۷۱، موجک ۱۱۶۶، کنترل ۱۱۵۹، مالی ۱۱۵۳، بهینه‌سازی ۱۱۴۷، تصویر ۱۱۴۰، هندسه ۱۱۳۵، دسته‌ای ۱۱۳۰، جدول ۱۱۲۶، سیگنال ۱۱۱۵، گراف ۱۱۱۰ و تاریخ ۱۱۰۵ — هیچ‌یک این سطح را نمی‌پوشانند. این گذر گزینه‌ها و خروجی‌های مستند را فاز کرد: `kmeans` و `kmedoids` و `dbscan` و `spectralcluster`، خانوادهٔ `linkage` و `cluster` و `clusterdata` و `cophenet` و `inconsistent` و `optimalleaforder` و `dendrogram`، `silhouette` و `evalclusters`، `pca` و `pcacov` و `pcares`، `ppca` و `factoran` و `rotatefactors` و `canoncorr` و `barttest`، `mdscale` و `cmdscale` و `procrustes` و `tsne`، و `gmdistribution` و `fitgmdist`.

## روش و شاهد

اوراکل اثبات‌شده (فرم بسته یا SciPy در خود اسکریپت): لوید `kmeans` با `Start` قطعی (میانگین برای sqeuclidean و میانه برای cityblock، با `idx` و `C` و `sumd` و `D`)، افراز خوشه‌های جداشدنی با مقایسهٔ کانونی برچسب، برچسب‌گذاری هسته و مرز و نویز `dbscan`، ارتفاع‌های `linkage` در شش روش در برابر SciPy و برش‌های `cluster`، همبستگی `cophenet`، مقدارهای `silhouette`، مقدار معیارهای CalinskiHarabasz و DaviesBouldin و میانگین سیلوئت برای افراز داده‌شده، `latent` و `explained` و `tsquared` و `mu` و قدرمطلق `coeff` و `score` در `pca` از تجزیهٔ ویژهٔ کوواریانس، باقیماندهٔ `pcares`، همبستگی‌های کانونی با SVD سفیدکننده، مقدارهای ویژهٔ `cmdscale`، صفر بودن `procrustes` روی دادهٔ یکسان، و `pdf` و `cdf` یک‌بعدی و `posterior` مخلوط گاوسی و `mahal` با فرم بسته.

فرض مستند (صورت‌های مستند MathWorks از حافظه، بی‌متلب زنده؛ در اسکریپت و تست برچسب خورده‌اند): گزینه‌های `Options` و `OnlinePhase` و `Display` و `Start` رشته‌ای `uniform` و `k=[]` در `kmeans`، ماتریس مرکز در `Start` برای `kmedoids`، خروجی دوم منطقی `corepts` و فاصلهٔ `precomputed` در `dbscan`، گزینه‌های `Distance` و `KNNGraphType` و `LaplacianNormalization` و `ClusterMethod` و خروجی `[idx,V,D]` در `spectralcluster`، `savememory` در `linkage`، صورت ماتریس افراز و `addK` و ویژگی `InspectedK` در `evalclusters`، `Algorithm` با `als` و `Economy` در `pca`، `Scores` در `factoran`، `Maxit` و `RelTol` در `rotatefactors`، نام فیلدهای `stats` در `canoncorr`، `Start` رشته‌ای و `Weights` و معیار `sammon` در `mdscale`، گزینه‌های `Distance` و `Algorithm` و `Options` در `tsne`، ویژگی `mu` و متدهای `pdf` و `cdf` و `posterior` و `mahal` و `random` و صورت چهارخروجی `cluster` در `gmdistribution` و گزینهٔ `Options` در `fitgmdist`، و وجود `fcm` و `subclust`.

سنجیده نشد: متن دقیق خطا، گسستن تساوی، ترتیب برچسب در آغاز تصادفی، مختصات خود `tsne` و `mdscale` (فقط ناوردای جدایی و تنش)، دستگیرهٔ نمودار.

## سبز (بی‌ناهمخوانی)

D01 هستهٔ لوید `kmeans` در ۱۸۰ مورد؛ افراز هسته و cityblock در `dbscan`؛ افراز هستهٔ `spectralcluster`؛ ارتفاع‌های شش روش `linkage` و برش‌ها و `cophenet` و `inconsistent` و `clusterdata` و `dendrogram` و `optimalleaforder`؛ مقدارهای `silhouette` در سه فاصله و صورت‌های `linkage` و `gmdistribution` در `evalclusters`؛ خروجی‌های هسته و `NumComponents` و `Centered` و `VariableWeights` و `Rows` در `pca` و `pcacov` و `pcares`؛ شکل خروجی‌های `ppca` و `barttest`؛ تنش `mdscale` در سه معیار، مقدارهای ویژهٔ `cmdscale` و `procrustes`؛ گزینه‌های کوواریانس `fitgmdist`؛ و `fcm` و `subclust`.

## رده‌های نقص

### D02 — گزینه‌ها و صورت‌های `kmeans` (۷۰)
`Options` و `OnlinePhase` و `Display` و `Start` رشته‌ای `uniform` رد می‌شوند و `k=[]` با ماتریس `Start` خطای «expected scalar» می‌دهد؛ افراز `hamming` روی دادهٔ دودویی در ۵ از ۲۰ مورد نادرست است.
```matlab
y = kmeans(X, 2, 'Options', statset('MaxIter',100), 'Start', [0 0;9 9])
y = kmeans(X, [], 'Start', [0 0;9 9])
```

### D03 — `Start` ماتریسی در `kmedoids` (۲۰)
`Start` فقط اندیس می‌پذیرد؛ ماتریس مرکز مستند رد می‌شود.
```matlab
y = kmedoids(X, 2, 'Start', [0 0;9 9])
```

### D04 — خروجی دوم و `precomputed` در `dbscan` (۶۰)
`corepts` ساختار است (با فیلدهای `nClusters` و `corePoints` و خویشان) نه بردار منطقی مستند، و فاصلهٔ `precomputed` رد می‌شود.
```matlab
[idx, corepts] = dbscan(X, 2, 2)   % corepts باید منطقی باشد
y = dbscan(D, 2, 2, 'Distance', 'precomputed')
```

### D05 — گزینه‌ها و خروجی‌های `spectralcluster` (۸۰)
نام گزینه‌های مستند (`Distance` و `KNNGraphType` و `LaplacianNormalization` و `ClusterMethod`) شناخته نیستند — تراز نام‌های دیگری دارد (`SimilarityGraph` و خویشان) — و صورت `[idx,V,D]` نیست.
```matlab
y = spectralcluster(X, 2, 'Distance', 'knn', 'KNNGraphType', 'mutual', 'NumNeighbors', 3)
[idx, V, D] = spectralcluster(X, 2)
```

### D06 — `savememory` در `linkage` (۱۰)
صورت نام-مقدار مستند رد می‌شود.
```matlab
y = linkage(X, 'ward', 'euclidean', 'savememory', 'on')
```

### D07 — صورت‌های `evalclusters` (۶۰)
صورت ماتریس افراز رد می‌شود، ویژگی `InspectedK` نیست و `addK` تعریف نشده است.
```matlab
eva = evalclusters(X, [1 1 1 2 2 2;1 1 2 2 2 2]', 'silhouette')
eva = addK(eva, 4); y = eva.InspectedK
```

### D08 — `als` و `Economy` در `pca` (۱۲)
```matlab
[c,s,l] = pca(X, 'Algorithm', 'als')
[c,s,l] = pca(X, 'Economy', false)
```

### D09 — `factoran` و `rotatefactors` و فیلدهای `canoncorr` (۶۰)
گزینهٔ `Scores` در `factoran` و `Maxit` و `RelTol` در `rotatefactors` رد می‌شوند؛ `stats.Wilks` نیست و فیلدها خُردحروف‌اند (`wilks` و `chisq` و `df` و `p`).
```matlab
[lam,psi,T,stats,F] = factoran(X, 1, 'Scores', 'regression')
[a,b,r,u,v,stats] = canoncorr(X, Y); y = stats.Wilks
```

### D10 — گزینه‌های `mdscale` و `tsne` (۲۲)
`Start` رشته‌ای `random` و `Weights` و معیار `sammon` در `mdscale` و `Distance` و `Algorithm` و `Options` در `tsne` رد می‌شوند.
```matlab
[yy,s] = mdscale(D, 2, 'Criterion', 'sammon')
yy = tsne(X, 'Perplexity', 2, 'Distance', 'cityblock')
```

### D11 — متدهای `gmdistribution` (۱۲۴، سنگین‌ترین)
دیسپچ شیء نیست: `pdf` و `cdf` و `random` خطای «نام توزیع رشته است» می‌دهند، `posterior` تعریف نشده، `mahal(gm,X)` خطای ساختار می‌دهد، ویژگی `mu` با حرف بزرگ `Mu` است، صورت چهارخروجی `cluster(gm,X)` نیست و `Options` در `fitgmdist` رد می‌شود. همین یک دیسپچ حدود یک‌چهارم همهٔ ناهمخوانی‌هاست.
```matlab
gm = gmdistribution([0 0;9 9], cat(3,[1 0;0 1],[1 0;0 1]), [0.5 0.5]);
y = pdf(gm, [0 0]); y = posterior(gm, [0 0]); y = gm.mu
[idx,nlogl,P,logpdf] = cluster(gm, X)
```

### D12 — `random` روی مخلوط گاوسی (۱۰)
```matlab
y = random(gmdistribution([0;9], cat(3,1,1), [0.5 0.5]), 5)
```

## بزرگ‌ترین شکاف بعدی

D11: دیسپچ متدهای شیء `gmdistribution` (`pdf` و `cdf` و `posterior` و `mahal` و `random` و `cluster` چهارخروجی) با ویژگی `mu` — ۱۲۴ ناهمخوانی از ۵۲۸. پس از آن D05 با نام‌های گزینهٔ `spectralcluster` (۸۰) و D02 با گزینه‌های `kmeans` (۷۰).
