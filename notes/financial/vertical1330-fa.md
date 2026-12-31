# عمق عمودی ۱۳۳۰ — Financial Toolbox (جریان نقدی، معیار عملکرد، بازده)

عددها نخست: سطح مستند ۵۴ تابع، حضور پیش از اصلاح ۳۵/۵۴ و پس از آن ۵۱/۵۴؛ پروب تفاضلی `fuzz/vertical1330.py` (بذر 13301330) پیش از اصلاح ۱۴۷/۲۱۱ و پس از آن ۲۰۸/۲۱۱؛ ۳ شکست باقی‌مانده هر سه پین‌شده‌اند. نگهبان: `tests/financial/test_vertical1330.py` — ۷ تست، ۴ سبز و ۳ expectedFailure. Octave روی این VM نیست (`which octave` خالی)، پس اوراکل معناشناسی مستند و مثال‌های کاری MathWorks و انتگرال عددی برای elpm است.

## چرا این خانواده

عمودی‌های اخیر signal ‏(۱۲۸۲)، control ‏(۱۲۸۴)، optimization ‏(۱۳۰۵)، curvefit ‏(۱۳۱۸)، geometry ‏(۱۳۲۴) و statistics بودند؛ برای مالی هیچ گذر عمودی در notes/ ثبت نشده بود. سطح از فهرست مستند Cash Flows ‏(۴۴ تابع) + Investment Performance Metrics ‏(۷) + ‏tick2ret/ret2tick/ewstats ساخته شد. نام‌های اکسلی pmt/pv/fv/rate/nper تابع MATLAB نیستند و افزوده نشدند.

## سبز برحسب بخش (پس از اصلاح)

S01 سالانه و پرداخت ۴۷/۴۷؛ S02 ‏pv/fv و fvdisc ‏۱۲/۱۲؛ S03 نرخ و irr/xirr/mirr ‏۲۹/۲۹؛ S04 استهلاک ۳۱/۳۱؛ S05 ‏cf* ‏۲۱/۲۱؛ S06 معیار عملکرد ۲۹/۲۹؛ S07 بازده و ewstats ‏۱۲/۱۲؛ S08 مظنهٔ ارزی ۲۰/۲۰؛ S09 ‏cfdatesq/tmfactor ‏۷/۷؛ S10 پین‌شده ۰/۳.

بخش‌های موجود پیش از اصلاح هم سبز بودند، ولی فقط پس از اصلاح امضای اوراکل: annurate/annuterm ‏(NumPeriods/Rate, Payment, PresentValue, FutureValue, Due)، ‏payuni(CashFlow,Rate) با سری یکنواخت روی دوره‌های ۱ تا n-1، ‏payadv با مخرج k+a(r,n-k)، ‏payodd با ضریب بهرهٔ سادهٔ ‏(1+r(Days-30)/30)، ‏fvdisc(Settle,Maturity,Price,Discount,Basis)، ‏depfixdb/depgendb برگردانندهٔ جدول کامل (و سال آخر depgendb برابر مانده منهای اسقاط)، ‏deprdv(Cost,Salvage,Accum)، ‏cfprice(CFlowAmounts,CFlowDates,Yield,Settle) و cfyield با ترتیب وارونهٔ قیمت، ‏cfdur/cfconv روی جریان دوره‌ای و بازده دوره‌ای، ردیف بهرهٔ انباشته در cfamounts/cfdates، ‏xirr با کسر سال actual/actual ISDA، و price2ret/ret2price با پیش‌فرض پیوسته (برخلاف tick2ret). هیچ‌کدام نقص موجود نبودند؛ نقص واقعی فقط غیبت ۱۹ نام بود.

## اصلاح در ext

`ext/financial/ext_financial1330.py` شانزده نام غایب را افزود و هیچ نام موجودی را override نکرد: elpm (بازگشت بستهٔ گشتاور جزئی پایینی نرمال، حالت تباهیدهٔ Sigma=0)، lpm، inforatio (NaN نادیده گرفته می‌شود، خطای ردیابی صفر یعنی NaN)، portalpha (شش روش xs/sml/capm/mm/gh1/gh2 و all؛ عددهای مثال مستند برای mm/gh2 و sml/gh1 لنگر فرمول‌اند، ردیف capm همان sml است)، tick2ret/ret2tick (Simple و Continuous و TickTimes/StartPrice)، ewstats (وزن تازه‌ترین مشاهده ۱ و افت نمایی به عقب؛ مثال مستند با DecayFactor ‏0.98 بازتولید شد؛ NumEffObs جمع وزن‌های نرمال‌نشده است)، cur2frac/frac2cur/cur2str/dec2thirtytwo/thirtytwo2dec/todecimal/toquoted، cfdatesq (شبکهٔ شبه‌کوپن لنگرشده به سررسید با قاعدهٔ پایان ماه و PeriodsBeforeSettle/AfterMaturity؛ ورودی datetime خروجی datetime می‌دهد) و tmfactor (عامل نیم‌ساله روی همان شبکه). mr.py دست نخورد؛ ایندکس lazy با اثر انگشت فایل‌ها خودکار بازنویسی می‌شود و builtins از ۷۴۱۲ به ۷۴۲۸ رسید.

## پین‌شده (بسته نشد)

- cfspread و cfbyzero: هر دو RateSpec کامل منحنی بازده می‌خواهند و intenvset موجود فقط اسکالر می‌پذیرد؛ بستنشان کار خانوادهٔ Financial Instruments است، نه وصلهٔ این لاین.
- emaxdrawdown: فرمول درون‌یابی Malik–Atiya در متن مستند استخراج‌شده نیست (به‌صورت تصویر است)؛ بدون فرمول مستند جعل نشد.

بزرگ‌ترین شکاف بعدی این خانواده همین سه‌تاست؛ بعد از آن عمق اوراق (bnd*) و منحنی صفر که در این گذر فقط از راه cf* لمس شدند.
