# عمق عمودی ۱۳۴۲ — جعبه‌ابزار بهینه‌سازی سراسری (Global Optimization)

عددها نخست: پروب مستند ۳۴ کیس پیش از اصلاح ۱۶/۳۴ سبز بود؛ پس از اصلاح ۳۴/۳۴. نگهبان `tests/globalopt/test_vertical1342.py` ‏۱۳ تست سبز است و همان ۳۴ کیس را پوشش می‌دهد. اصلاح همه در `ext/globalopt/ext_globalopt1342.py` است (رپر `call_named` مثل ext_statistics1312)؛ `mr.py` دست نخورد و نام تازه‌ای ثبت نشد، پس شمار builtins همان ۷۴۳۱ می‌ماند. Octave روی این VM نیست (`which octave` خالی)؛ اوراکل مثال‌های کاری مستند MathWorks و بهینه‌های فرم‌بسته است، نه تفاضلی Octave.

## چرا این خانواده

سیگنال (۱۲۸۲)، کنترل (۱۲۸۴ تا ۱۲۹۸)، بهینه‌سازی (۱۳۰۵)، آمار (۱۳۱۲)، Curve Fitting ‏(۱۳۱۸)، هندسه (۱۳۲۴) و مالی (۱۳۳۰/۱۳۳۶) عمودی بسته شده بودند؛ بهینه‌سازی سراسری هیچ یادداشت عمقی نداشت و برای مهندسی صنایع هسته است (برنامه‌ریزی تولید و جانمایی و زمان‌بندی با تابع‌های ناهموار و صحیح). حضور هر ۱۳ نام اصلی بود (ga و gamultiobj و particleswarm و simulannealbnd و patternsearch و surrogateopt و paretosearch و multistart و globalsearch و createOptimProblem و optimoptions و GlobalSearch و MultiStart) ولی عمقش یکدست نبود: ga و particleswarm و patternsearch و simulannealbnd و MultiStart/GlobalSearch عمیق بودند و surrogateopt و paretosearch کم‌عمق.

## رده‌های نقص (هر پنج بسته شد)

- D01: ‏surrogateopt گزینه‌ها را کامل نادیده می‌گرفت؛ با `MaxFunctionEvaluations=60` باز ۲۶۹۵ ارزیابی خرج می‌کرد و exitflag ‏۱ می‌داد. مستند: حل‌گر در سقف ارزیابی با exitflag ‏۰ می‌ایستد و سقف پیش‌فرض `100*nvars` است (مثال‌های MathWorks برای دو متغیر funccount ‏۲۰۰ نشان می‌دهند). حالا بودجه سقف سخت است، دقیق خرج می‌شود و `output.funccount` راست است.
- D02: ‏surrogateopt وقتی intcon خالی بود قیدهای خطی را هم رد می‌کرد (پارس قید زیر intcon ناتهی لانه کرده بود؛ جواب ناشدنی `[2 2]` با f=0 برمی‌گشت)، با intcon ناتهی خطا می‌داد، و صورت مستند تابع ساختاربرگردان (`Fval`/`Ineq`) و صورت problem و تابع خالی (جست‌وجوی شدنی) و خروجی پنجم trials را نداشت؛ output هم constrviolation و ineq و elapsedtime و rngstate نداشت. همه ساخته شدند. شاهد مستند: شش‌کوهانهٔ شتر ‎-1.03162845‎ (مستند ‎-1.0316284‎) و Rosenbrock در دیسک fval ‏۰٫۱۱۹۷ (مستند ۰٫۱۱۹۴۴) با constrviolation ‏۰٫۰۰۰۸ زیر تلرانس مستند ۱e-3.
- D03: ‏paretosearch گزینه‌ها را نادیده می‌گرفت (`ParetoSetSize=10` صد نقطه می‌داد)، averagedistance و spread و volume را صفرِ لفظی گزارش می‌کرد و خروجی پنجم residuals را نداشت. حالا اندازهٔ مجموعه رعایت می‌شود، هر سه سنجه از جبههٔ برگشتی حساب می‌شوند (حجم برای دو هدف مساحت بین جبهه و گوشهٔ nadir است) و residuals برمی‌گردد.
- D04: ‏createOptimProblem سه حل‌گر مستند gamultiobj و paretosearch و surrogateopt را رد می‌کرد؛ هر سه با فیلدهای مستندشان ساخته می‌شوند و صورت problem هر سه حل‌گر اجرا می‌شود.
- D05: هر دو حل‌گر از بذر ثابت ۲۷۰ نمونه می‌گرفتند و جریان rng کاربر را نادیده می‌گرفتند؛ حالا از همان جریان می‌کشند، پس `rng(k)` اجرا را بازتولید می‌کند و بذر دیگر نتیجه را عوض می‌کند.

## نگهبان کهنه‌ای که راست شد

`tests/fuzz/test_fuzz270.py` برای surrogateopt ‏exitflag ‏۱ پین کرده بود؛ مستند در سقف ارزیابی پیش‌فرض ۰ است، پس همان یک مقدار به ۰ راست شد و دلیلش در خود تست نوشته شد.

## رگرسیون

نگهبان تازه ۱۳/۱۳ سبز؛ `tests/fuzz/test_fuzz270.py` ‏۱۴/۱۴، `tests/compat/test_compat389.py` ‏۲۲/۲۲، `tests/optimization/test_vertical1305.py` ‏۶ تست با ۳ expectedFailure از پیش، `tests/fuzz/test_fuzz386.py` ‏۸/۸ و `tests/fuzz/test_fuzz502.py` ‏۱۴ تست با ۵ expectedFailure از پیش سبزند.

## بزرگ‌ترین شکاف بعدی این خانواده

گزینه‌های پیشرفتهٔ ga و particleswarm (CreationFcn و MutationFcn سفارشی، InitialSwarmMatrix و HybridFcn) و CheckpointFile در surrogateopt هنوز فقط پذیرفته می‌شوند و به کار نمی‌روند؛ بعد از آن عمق MultiStart با CustomStartPointSet.
