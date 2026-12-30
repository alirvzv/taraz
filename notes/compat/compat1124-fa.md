# گام ۱۱۲۴ — بستن رده‌های واقعی فازینگ ۱۱۲۰ (لاین ۱ سازگاری)

**شاهد:** همان اسکریپت `fuzz/fuzz1120.py` بی‌تغییر، بذر 11201120، روی همین ماشین. پیش از اصلاح (بازتولیدشده در همین اجرا، پیش از ساخته‌شدن فایل): ۵٬۶۶۱ مورد، ۱۷٬۲۰۹ عنصر، **۴۶۳ ناهمخوانی در ۱۷ رده**. پس از اصلاح: ۵٬۶۶۱ مورد، ۱۷٬۲۰۹ عنصر، **۹۰ ناهمخوانی در ۳ رده**؛ هر سه باقی‌مانده انتظار اوراکل‌غلط‌اند و زیر سندشان آمده است، و هیچ ردهٔ سبزی (G) نشکست. تست نگهبان `tests/compat/test_compat1124.py`: ۲۴ تست، همه سبز.

`mr.py` دست نخورد؛ اصلاح‌ها رهگیری `Interpreter.call_named` در `ext/compat/ext_compat1124.py` است (الگوی ext_compat1114 و ext_compat1119) و نام‌های تازه با `register` ثبت شدند. هیچ فایل دیگری ویرایش نشد و کامیت نشد.

## رده‌های بسته‌شده

- **D01 (۱):** `x0` ماتریسی در `fminunc` پذیرفته می‌شود و شکلش حفظ می‌گردد؛ حل با BFGS روی بردار ستون‌محور و تابع هدف با آرگومان هم‌شکل `x0`، گرادیان و هسین با تفاضل متناهی هنگام درخواست.
- **D02 (۲۰):** بی‌کرانگی `fmincon`: وقتی تکرارها واگرا می‌شوند و ‎|x|‎ از 1e10 می‌گذرد، پرچم مستند ‎-3‎ (مسئله بی‌کران به نظر می‌رسد) برگردانده می‌شود، نه ۲ با `x` در مرتبهٔ 1e30.
- **D03 (۱۸۰، سنگین‌ترین):** کران پایین خالی در `linprog` و `intlinprog` یعنی نبود کران (منفی بی‌نهایت)، نه صفر؛ صورت ساختار مسئله نیز همین را دارد.
- **D04 (۲۰):** ورودی تنک در `linprog` و `intlinprog` و `quadprog` و `lsqlin` چگال می‌شود و پذیرفته است (`f` و `A` و `Aeq` و `C`).
- **D05 (۲۰):** صورت نه‌آرگومانی مستند `linprog(f,A,b,Aeq,beq,lb,ub,x0,options)` پذیرفته است.
- **D06 (۲۰، بخش واقعی):** گزینه در آرگومان دهم `ga` پذیرفته است (صورت مستند با `IntCon` در جای یازدهم نیز می‌ماند) و شیء `optimoptions('ga',...)` به میدان‌های شناخته‌شدهٔ `ga` فروکاسته می‌شود؛ بهینه یافت می‌شود. پرچم خروج در ادامه رد شده است.
- **D07 (۲۰) و D08 (۲۰):** شیء `optimoptions` در `simulannealbnd` و `patternsearch` پذیرفته است؛ `patternsearch` با `nonlcon` واقعی نیز اجرا می‌شود (جست‌وجوی مستقیم کامل با رد قید غیرخطی).
- **D09 (۱۰):** گزینه در آرگومان نهم `gamultiobj` است، چون این حل‌گر `nonlcon` ندارد.
- **D12 (۳۵):** کران ناسازگار `lb>ub` در هر هفت حل‌گر سنجیده (`linprog` و `quadprog` و `intlinprog` و `fmincon` و `lsqnonlin` و `lsqlin` و `lsqcurvefit`) و نیز `fminimax` و `fgoalattain` خطا نمی‌دهد: پرچم ‎-2‎ با `x` برابر `x0` یا خالی و `fval` و `resnorm` و `residual` خالی، چنان‌که سند می‌گوید.
- **D13 (۱۰):** `o=optimset` بی‌پرانتز ساختار همه‌خالی مستند را می‌دهد؛ صورت‌های بی‌پرانتز `MultiStart` و `GlobalSearch` و `optimproblem` نیز فراخوان بی‌آرگومان‌اند.
- **D14 (۱۰):** `optimoptions('fminbnd','Algorithm','sqp')` خطاست، چون `fminbnd` گزینهٔ `Algorithm` ندارد.
- **D15 (۲۱):** هر ۲۱ نام مستند ردشده در `optimoptions` پذیرفته و در ساختار نگه داشته می‌شود: در `ga` نام‌های `UseVectorized` و `EliteCount` و `CrossoverFraction` و `MutationFcn`؛ در `intlinprog` نه نام `IntegerTolerance` تا `NodeSelection`؛ `HessianApproximation` در `fmincon` و `fminunc`؛ `UseVectorized` و `InertiaRange` در `particleswarm`؛ `UseVectorized` و `PollMethod` در `patternsearch`؛ و `InitialTemperature` و `ReannealInterval` در `simulannealbnd`. نام تازه برای حل‌گر نادرست خطاست و مقدارها اعتبارسنجی پایه دارند.
- **D16 (۴):** `multistart` و `globalsearch` و `optimvar` و `optimproblem` تعریف شدند. `run(ms,problem,k)` و `run(gs,problem)` واقعاً حل می‌کنند: آغازهای هالتون در کران‌ها (در `GlobalSearch` نخست نقاط آزمایشی با مقدار تابع رتبه‌بندی می‌شوند) و اجرای محلی با حل‌گر ساختار مسئله، با خروجی `[x,fval,exitflag,output,solutions]`. لایهٔ مسئله‌محور کمینه نیز هست: `optimvar` با کران و `Type`، عبارت با عملگرهای حسابی و مقایسه‌ای و `sum` و `norm` و اندیس، `prob.Objective` و `prob.Constraints` و `solve(prob,x0)` با `[sol,fval,exitflag,output]`؛ متغیر صحیح با `differential_evolution` حل می‌شود.
- **D17 (۲):** `fsolve` وقتی باقیماندهٔ پاسخ نخست از 1e-10 بزرگ‌تر است با `least_squares` از `x0` و از پاسخ نخست دوباره تلاش می‌کند و پاسخ بهتر را با پرچم و ژاکوبین تازه برمی‌گرداند؛ نمونهٔ نگهبان بدشرط (`cond` نزدیک ۱۱۹۵) اکنون ریشهٔ دقیق را با پرچم ۱ می‌دهد.

## رده‌های ردشده با سند MathWorks

- **D11 (۶۰) — صورت نه‌آرگومانی `coneprog` نیست:** سند `coneprog` صورت‌ها را چنین می‌دهد: `coneprog(f,socConstraints,A,b,Aeq,beq,lb,ub)` و با گزینه `coneprog(f,socConstraints,A,b,Aeq,beq,lb,ub,options)`؛ آرگومان نهم `options` است و `Asc` و `bsc` ورودی‌های `secondordercone(Asc,bsc,d,gamma)`‌اند، نه خود `coneprog` (https://www.mathworks.com/help/releases/R2022a/optim/ug/coneprog.html). فراخوان فازینگ در متلب نیز `lb=[]` و `ub` برابر بردار کران پایین و `options` عددی می‌خواند. صورت مستند در تراز درست کار می‌کند و در تست نگهبان سنجاق است.
- **D10 (۱۰) — قرارداد `seminfcon` چهار خروجی دارد:** سند `fseminf` می‌گوید `[c,ceq,K1,...,Kntheta,S] = seminfcon(x,S)` و هر `Ki` نمونهٔ ناتهی است (https://www.mathworks.com/help/releases/R2023b/optim/ug/fseminf.html)؛ پس `@(x,K)deal(x-1,[],[])` برای `ntheta=1` در متلب نیز خطای شمار خروجی می‌گیرد. صورت مستند در تراز درست کار می‌کند و در تست نگهبان سنجاق است.
- **D06، فقط پرچم خروج (۲۰):** سند `ga` می‌گوید الگوریتم وقتی می‌ایستد که میانگین تغییر نسبی بهترین مقدار تابع در `MaxStallGenerations` نسل (پیش‌فرض ۵۰) از `FunctionTolerance` کوچک‌تر شود و پرچم ۱ همان ایستادن است (https://www.mathworks.com/help/releases/R2021b/gads/ga.html)؛ با `MaxGenerations=30` پنجرهٔ ۵۰ نسلی کامل نمی‌شود و پرچم درست ۰ است، نه ۱ که فازینگ انتظار داشت. بخش واقعی رده (جای گزینه و یافتن بهینه) بسته شد؛ `x` هر ۲۰ مورد در تلرانس فازینگ است و تنها پرچم می‌ماند.

## محدودیت‌های صادقانه

- تشخیص بی‌کرانگی `fmincon` بر واگرایی عددی است (‎|x|>1e10‎)؛ بهینهٔ واقعی در آن مرتبه پرچم ‎-3‎ می‌گیرد.
- میدان‌های تازهٔ `optimoptions` (D15) فقط هنگام ست‌شدن در ساختار می‌نشینند و پیش‌فرض مستندشان پر نمی‌شود؛ از میان آن‌ها `EliteCount` و `CrossoverFraction` در `ga` و `InitialTemperature` و `ReannealInterval` در `simulannealbnd` واقعاً خوانده می‌شوند و بقیه نگه داشته می‌شوند بی‌آن‌که حل‌گر را بچرخانند.
- `run` برای `GlobalSearch` تقریب مرحلهٔ یک و دو است: نقاط آزمایشی هالتون با سقف ۱۰۰۰ و اجرای محلی از بهترین‌ها، نه الگوریتم دقیق MathWorks؛ `solutions` ساختار است، نه شیء `GlobalOptimSolution`.
- لایهٔ مسئله‌محور کمینه است: الحاق ماتریسی عبارت‌ها (`[x;y]`)، `optimconstr` و `prob2struct` و حساسیت‌ها نیست؛ `class` نام‌های `OptimizationVariable` و خویشان را می‌دهد.
- `x0` ماتریسی فقط در `fminunc` افزوده شد؛ `fmincon` ماتریسی در این فازینگ نبود و دست نخورد.
- تلاش دوبارهٔ `fsolve` برای بیش از ۵۰ متغیر انجام نمی‌شود.

وابستگی تازه جز numpy و scipy نیست. فایل‌ها: `ext/compat/ext_compat1124.py` و `tests/compat/test_compat1124.py` و همین یادداشت.
