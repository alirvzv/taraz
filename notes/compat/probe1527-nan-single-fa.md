# گام ۱۵۲۷ — لاین ۴: پروب تفاضلی NaN منطقی و گم‌شدن کلاس single

<!-- غلام: یادداشت مسئله‌یابی لاین ۴ گام ۱۵۲۷؛ فقط گزارش، هیچ کد یا تستی دست نخورده و کامیت نشده -->

## روش و اوراکل

- تراز: `mr.run_source` روی برنچ `dev/taraz-loop`، هر کیس در مفسر تازه،
  بیش از ۲۰۰ کیس در دو خانوادهٔ گام ۱۵۲۵ (NaN در بافت منطقی و کلاس
  `single`). کلاس از روی dtype مقدار برگشتی در `env` خوانده شد و در
  کیس‌های کلیدی با `class(...)` و `isa(...)` در خود زبان هم شاهد گرفته شد.
- Octave روی این ماشین نیست (`/usr/bin/octave-cli` وجود ندارد)؛ پس اوراکل
  این اجرا معناشناسی مستند MATLAB است، به‌علاوهٔ شاهد Octave 8.4.0 که در
  گام ۱۵۲۵ ثبت شده و یادداشت داخلی `notes/fuzz/fuzz1277-fa.md`.
- درجهٔ هر ادعا مشخص است: «قطعی» یعنی مستند رسمی یا شاهد مستقیم،
  «محتمل» یعنی از قاعدهٔ مستند نتیجه می‌شود ولی تک‌تک شاهد مستقیم ندارد.

## حکم کلی

دو خانواده هر دو واقعی‌اند، ولی دامنه‌شان با گام ۱۵۲۵ فرق دارد:

1. **NaN منطقی:** فقط عملگرها و تابع‌های منطقی خراب‌اند. `if`/`while` با
   NaN، `any`/`all`، `find`/`nnz`، مقایسه‌ها و ایندکس با NaN در تراز
   درست‌اند و نباید «اصلاح» شوند؛ اختلافشان با Octave اختلاف خود Octave
   با MATLAB است.
2. **single:** گم‌شدن کلاس الگوی مشخص دارد، نه تصادفی: مسیر سریع اسکالر،
   ترکیب single با double/logical، کاهش‌ها با خروجی پیش‌فرض، الحاق با
   double، انتساب ایندکسی به آرایهٔ single و برداشتن عنصر اسکالر از
   آرایهٔ single. در عوض single با single در شکل آرایه‌ای، ضرب ماتریسی،
   `\` و `/` ماتریسی، ترانهاده و بیشتر توابع ابتدایی کلاس را نگه می‌دارند.

## خانوادهٔ ۱: NaN در بافت منطقی

### ۱-الف. عملگرهای منطقی NaN را بی‌صدا «درست» می‌گیرند — شدت: بالا

مستند `logical` می‌گوید مقدار مختلط و NaN به منطقی بدل نمی‌شوند و خطای
تبدیل می‌دهند (قطعی). برای `NaN & true` هم شاهد مستقیم MATLAB هست که
خطا می‌دهد و Octave گام ۱۵۲۵ هم برای همهٔ صورت‌های زیر خطا داده است.
پس انتظار برای هر عملوند NaN که واقعاً ارزیابی شود خطاست (برای `&`
قطعی، برای بقیه محتملِ قوی از همان قاعدهٔ تبدیل). تراز همه را ساکت
پاسخ می‌دهد و NaN را درست (truthy) می‌شمارد:

```matlab
r = NaN && true;        % انتظار: خطا        | تراز: true
r = true && NaN;        % انتظار: خطا        | تراز: true
r = NaN || false;       % انتظار: خطا        | تراز: true
r = false || NaN;       % انتظار: خطا        | تراز: true
r = ~NaN;               % انتظار: خطا        | تراز: false
r = ~[0 1 NaN];         % انتظار: خطا        | تراز: [1 0 0]
r = [1 NaN] & [1 1];    % انتظار: خطا        | تراز: [1 1]
r = [0 NaN] | [0 0];    % انتظار: خطا        | تراز: [0 1]
r = xor(NaN, 1);        % انتظار: خطا        | تراز: false
r = not(NaN);           % انتظار: خطا        | تراز: false
r = and(NaN, true);     % انتظار: خطا        | تراز: true
r = or(NaN, false);     % انتظار: خطا        | تراز: true
r = ~single(NaN);       % انتظار: خطا        | تراز: false
r = single(NaN) && true;% انتظار: خطا        | تراز: true
```

نکتهٔ اصلاحی نسبت به گام ۱۵۲۵: درون تراز ناسازگاری `&` و `~` نیست؛ هر دو
NaN را درست می‌شمارند. ناسازگاری با `logical(NaN)` است که درست خطا
می‌دهد، و با `any` که NaN را نادیده می‌گیرد (پایین). خطر عملی: ماسک
منطقی ساخته‌شده از دادهٔ دارای NaN بی‌صدا عنصر NaN را انتخاب می‌کند،
به‌جای اینکه همان‌جا خطا بدهد و کاربر مجبور شود تکلیف NaN را روشن کند.

حدس جای اصلاح کمینه در `mr.py` (شماره‌خط‌ها مال همین درخت‌اند):

- `&&`/`||` در `eval_bin` حوالی خط ۱۶۶۸۶: `scalar(...) != 0` بدون چک
  NaN؛ فقط وقتی عملوند ارزیابی می‌شود باید چک شود تا اتصال‌کوتاه سالم
  بماند (پایین).
- `&`/`|` در همان `eval_bin` حوالی خط ۱۶۸۵۴: `(l != 0) & (r != 0)`.
- `~` یکانی حوالی خط ۱۶۰۶۴ و `_not_builtin` حوالی خط ۲۲۹۸۳:
  `as_array(...) == 0`.
- `_logical_pair` حوالی خط ۲۳۰۷۶ (`and`/`or`/`xor`):
  `as_array(a[0]) != 0`.
- `_logical_builtin` حوالی خط ۲۲۹۴۹ از قبل چک درست NaN و مختلط را دارد؛
  اصلاح تمیز این است که همان چک به یک کمک‌تابع مشترک تبدیل و در پنج
  مسیر بالا صدا زده شود، نه پنج چک جدا. کامنت همان تابع که می‌گوید
  «برخلاف `~NaN` که false است» شاهدی ندارد و با این پروب ناسازگار است؛
  موقع اصلاح باید برداشته شود. همین‌طور اوراکل فاز `fuzz1277` بخش S01
  حقیقت NaN در عملگرها را سبز شمرده بود؛ آن اوراکل با شاهد MATLAB
  نمی‌خواند و نگهبانش اگر این رفتار را پین کرده باشد باید بازبینی شود.

### ۱-ب. آنچه در NaN سالم است و نباید دست بخورد

```matlab
r = logical(NaN);       % خطا — درست (قطعی، مستند)
r = logical([1 NaN]);   % خطا — درست
r = logical(Inf);       % true — درست
r = false && NaN;       % false — درست؛ سمت راست ارزیابی نمی‌شود
r = true || NaN;        % true — درست؛ سمت راست ارزیابی نمی‌شود
r=0; if NaN, r=1; else, r=2; end     % r=1 — درست MATLAB
r=0; if [1 NaN], r=1; else, r=2; end % r=1 — درست MATLAB
r=0; if [0 NaN], r=1; else, r=2; end % r=2 — درست
% while NaN هم وارد حلقه می‌شود — درست MATLAB
r = any(NaN);           % false — درست؛ مستند any می‌گوید NaN نادیده گرفته می‌شود
r = any([0 NaN]);       % false — درست (همان مستند)
r = all(NaN);           % true — درست
r = all([1 NaN]);       % true — درست
r = find([0 NaN 3]);    % [2 3] — درست؛ NaN ناصفر شمرده می‌شود
r = nnz(NaN);           % 1 — درست
r = NaN==NaN;           % false — درست
r = NaN~=NaN;           % true — درست
r = isequal(NaN,NaN);   % false — درست
r = isequaln(NaN,NaN);  % true — درست
A=[10 20 30]; r=A(NaN);        % خطا — درست
A=[10 20 30]; r=A([1 NaN]);    % خطا — درست
A=[10 20 30]; r=A([1 NaN]>0);  % 10 — درست؛ مقایسه ماسک سالم می‌سازد
A=[10 20 30]; r=A(isnan([1 NaN 3])); % 20 — درست
% switch NaN با case NaN هرگز match نمی‌شود و otherwise می‌رود — درست
```

توضیح `if NaN`: قاعدهٔ مستند شرط این است که عبارت وقتی درست است که
ناخالی باشد و همهٔ عنصرهایش ناصفر باشند؛ NaN ناصفر است، پس شاخهٔ درست
می‌رود. Octave گام ۱۵۲۵ این‌جا خطا می‌داد؛ آن اختلاف Octave است، نه
باگ تراز. همین‌طور `any`/`all` طبق مستند NaN را نادیده می‌گیرند ولی
`find`/`nnz` آن را می‌شمارند؛ این ناهماهنگی مال خود MATLAB است و تراز
هر دو طرفش را درست دارد.

## خانوادهٔ ۲: گم‌شدن کلاس single

قاعدهٔ مستند (قطعی): حساب single با single، double، char یا logical
همیشه single می‌دهد؛ single با عدد صحیح خطاست. الحاق single با double
ماتریس single می‌دهد و اگر عدد صحیحی در الحاق باشد کلاسِ چپ‌ترین عدد
صحیح برنده است. کاهش‌هایی مثل `sum` روی single به‌صورت پیش‌فرض single
برمی‌گردانند و `'double'` صریح لازم است تا double شود.

### ۲-الف. اسکالر single و ترکیب با double/logical — شدت: بالا

الگو دو تکه است. اول: هر دو عملوند اسکالر باشند، کلاس می‌افتد؛ حتی
single با single و حتی یکانی:

```matlab
r = single(1)+single(2);   % انتظار: single 3 | تراز: double 3
r = single(2).*single(3);  % انتظار: single 6 | تراز: double 6
r = single(1)/single(3);   % انتظار: single 0.3333333432674408
                           % تراز:    double 0.3333333333333333 (مقدار هم عوض شد)
r = single(2)^single(3);   % انتظار: single 8 | تراز: double 8
r = -single(2);            % انتظار: single -2 | تراز: double -2
r = +single(2);            % انتظار: single 2 | تراز: double 2
a=single(1); r=a+a;        % انتظار: single 2 | تراز: double 2
r = isa(single(1)+single(2),'single'); % انتظار: true | تراز: false
r = plus(single(1),single(2));         % double — صورت تابعی هم همان
r = mtimes(single(2),single(3));       % double
r = rdivide(single(1),single(3));      % double
r = power(single(2),3);                % double
```

دوم: single با double یا logical در هر شکل، حتی آرایه‌ای:

```matlab
r = single(1)+2;              % انتظار: single | تراز: double
r = 2+single(1);              % انتظار: single | تراز: double
r = single([1 2])+2;          % انتظار: single [3 4] | تراز: double [3 4]
r = single([1 2])*2;          % انتظار: single | تراز: double
r = single([1 2]).*[3 4];     % انتظار: single [3 8] | تراز: double [3 8]
r = single([1;2]).*[3 4];     % انتظار: single 2x2 | تراز: double 2x2 (پخش ضمنی)
r = single([1 2]).^2;         % انتظار: single [1 4] | تراز: double [1 4]
r = 1/single(3);              % انتظار: single | تراز: double
r = 2^single(3);              % انتظار: single | تراز: double
r = single(1)+true;           % انتظار: single 2 | تراز: double 2
r = class(single(1)+2);       % انتظار: 'single' | تراز: 'double'
```

در عوض این‌ها سالم‌اند و مرز الگو را نشان می‌دهند:

```matlab
r = single([1 2])+single([3 4]);   % single [4 6] — سالم
r = single([1 2]).*single([3 4]);  % single [3 8] — سالم
r = single([1 2])./single([3 4]);  % single — سالم
r = single([1 2]).^single([2 2]);  % single — سالم
r = -single([1 2]);                % single — سالم
r = single([1 2])*single([3;4]);   % single 11 — سالم
r = single([1 2;3 4])\single([1;2]); % single — سالم
r = single([1 2;3 4])/2;           % single — سالم (تقسیم ماتریسی با اسکالر)
r = single(1)+int8(2);             % خطا — درست (قطعی)
```

حدس جای اصلاح کمینه:

- مسیر سریع اسکالر در `eval_bin` حوالی خط ۱۶۸۱۸:
  `_scalar_binop(op, float(lv.item()), float(rv.item()))` هر دو عملوند
  را به float پایتون می‌برد و dtype را دور می‌اندازد؛ `_scalar_array`
  حوالی خط ۱۱۸۳۶ هم همیشه float64 می‌سازد. یکانی اسکالر حوالی خط
  ۱۶۰۶۸ همین کار را می‌کند (`-raw.item()`).
- مسیر غیراسکالر همان `eval_bin`: عمل numpy روی float32 و float64
  خودکار float64 می‌دهد، ولی قاعدهٔ MATLAB برعکس است (single برنده
  است)؛ پس پیش از عمل باید عملوند double/logical به single کست شود،
  یا نتیجه به single برگردد. `_power_elementwise` حوالی خط ۱۲۱۳۲ هم
  همین ارتقای numpy را دارد.
- اصلاح باید یک قاعدهٔ ارتقای کلاس مشترک باشد (single بر double و
  logical برنده، صحیح خطا) که مسیر سریع اسکالر، مسیر آرایه‌ای، یکانی و
  صورت‌های تابعی (`plus`/`times`/`mtimes`/`rdivide`/`power`) همه از
  آن رد شوند؛ وصلهٔ جدا روی هر عملگر همان الگو را در مسیر بعدی زنده
  می‌گذارد.

### ۲-ب. انتساب ایندکسی و برداشتن عنصر اسکالر — شدت: بالا

```matlab
A=single([1 2]); A(1)=0.1;        r=A; % انتظار: single [0.1 2] | تراز: double [0.1 2]
A=single([1 2]); A(1)=single(9);  r=A; % انتظار: single [9 2]   | تراز: double [9 2]
A=single([1 2]); A(3)=3;          r=A; % انتظار: single [1 2 3] | تراز: double [1 2 3]
A=single([1 2]); A([true false])=9; r=A; % انتظار: single | تراز: double
A=single([10 20 30]); r=A(2);     % انتظار: single 20 | تراز: double 20
A=single([10 20 30]); r=A(end);   % انتظار: single 30 | تراز: double 30
A=single([10 20;30 40]); r=A(1,2);% انتظار: single 20 | تراز: double 20
A=single([10 20 30]); r=A(1:2);   % single [10 20] — سالم
A=single([10 20;30 40]); r=A(:,2);% single [20;40] — سالم
A=single([10 20 30]); r=A([true false true]); % single [10 30] — سالم
```

یعنی یک انتساب ایندکسی کل آرایهٔ single را بی‌صدا double می‌کند (حافظه
دو برابر و کلاس عوض)، حتی وقتی مقدار انتسابی خودش single است؛ و خواندن
یک عنصر اسکالر هم کلاس را می‌اندازد ولی خواندن برش نگه می‌دارد. حدس
جای اصلاح: `exec_iassign`/`_exec_iassign_value` حوالی خط ۲۱۲۰۸ و
`eval_index` حوالی خط ۱۹۸۱۶ در `mr.py`؛ به احتمال زیاد همان تبدیل به
float پایتون یا `np.asarray(..., dtype=float)` در مسیر اسکالر.

### ۲-ج. کاهش‌ها و گردکردن و mod/rem — شدت: متوسط

```matlab
r = sum(single([1 2 3]));     % انتظار: single 6 | تراز: double 6
r = prod(single([1 2 3]));    % انتظار: single 6 | تراز: double 6
r = mean(single([1 2 3]));    % انتظار: single 2 | تراز: double 2
r = median(single([1 2 3]));  % انتظار: single 2 | تراز: double 2
r = std(single([1 2 3]));     % انتظار: single 1 | تراز: double 1
r = var(single([1 2 3]));     % انتظار: single 1 | تراز: double 1
r = cumsum(single([1 2 3]));  % انتظار: single [1 3 6] | تراز: double
r = cumprod(single([1 2 3])); % انتظار: single | تراز: double
r = floor(single(1.5));       % انتظار: single 1 | تراز: double 1
r = ceil(single(1.5));        % انتظار: single 2 | تراز: double 2
r = round(single(1.5));       % انتظار: single 2 | تراز: double 2
r = fix(single(-1.5));        % انتظار: single -1 | تراز: double -1
r = mod(single(7),single(3)); % انتظار: single 1 | تراز: double 1
r = rem(single(7),3);         % انتظار: single 1 | تراز: double 1
r = min(single(1),2);         % انتظار: single 1 | تراز: double 1
r = max(single([1 2]),2);     % انتظار: single [2 2] | تراز: double [2 2]
r = mean(single([1 2]),'native'); % انتظار: single 1.5 | تراز: double 1.5
```

شاهد دامنه: `sum(single([1 2]),'native')` و
`prod(...,'native')` و `cumsum(...,'native')` در تراز single می‌دهند و
`sum(...,'double')` درست double می‌دهد؛ یعنی ماشین `'native'` هست ولی
پیش‌فرض روی double نشسته است، برعکس MATLAB. `mean(...,'native')` حتی
با گزینهٔ صریح هم double می‌دهد. سالم‌ها: `diff`، `dot`، `norm`،
`sort`، `unique`، `flip`، `reshape`، `repmat`، `det`، `inv`، `fft`،
`min`/`max` تک‌ورودی و دوورودی single-single، `sign`، `hypot`،
`atan2`، `abs`، `sqrt`، `exp`، `log`، `sin`، `conj`، `real`، `imag`
همه کلاس single را نگه می‌دارند.

### ۲-د. الحاق و cat — شدت: متوسط

```matlab
r = [single(1) 2];        % انتظار: single [1 2] | تراز: double [1 2]
r = [2 single(1)];        % انتظار: single [2 1] | تراز: double [2 1]
r = [single(1); 2];       % انتظار: single | تراز: double
r = [single([1 2]) 3];    % انتظار: single [1 2 3] | تراز: double
r = cat(2, single(1), 2); % انتظار: single | تراز: double
r = horzcat(single(1),2); % انتظار: single | تراز: double
r = vertcat(single(1),2); % انتظار: single | تراز: double
r = [single(1) int8(2)];  % انتظار: int8 [1 2] (چپ‌ترین صحیح برنده) | تراز: single
r = [int8(2) single(1)];  % انتظار: int8 [2 1] | تراز: single
r = [single(1) single(2)];% single — سالم
r = [single(1) true];     % single — سالم
r = [true single(1)];     % single — سالم
```

شاهد مجاور همان مسیر الحاق، بیرون از دامنهٔ single ولی همان علت:
`[1 int8(2)]` و `[int8(2) 1]` هر دو در تراز double می‌شوند، در حالی که
قاعدهٔ مستند الحاق کلاس چپ‌ترین عدد صحیح (int8) را می‌دهد. اصلاح الحاق
باید هر سه قاعده را با هم بنشاند: صحیح برنده است، وگرنه single بر
double و logical برنده است.

### ۲-ه. موارد محتمل یا کوچک — شدت: پایین، بدون شاهد مستقیم اصلاح نشوند

```matlab
r = single(1):single(3);  % تراز: double [1 2 3]
r = 1:single(3);          % تراز: double [1 2 3]
r = linspace(single(0),single(1),3); % تراز: double [0 0.5 1]
r = isdouble(single(1));  % تراز: double 0 (نه logical false)
r = issingle(single(1));  % تراز: خطای تابع تعریف‌نشده
```

- کولون با عملوند single در MATLAB به احتمال زیاد single می‌دهد
  (محتمل، شاهد مستقیم در این اجرا گرفته نشد)؛ پیش از اصلاح با مرجع
  رسمی چک شود.
- `linspace` در MATLAB معمولاً double می‌دهد؛ این یکی را باگ نمی‌شمارم.
- `isdouble`/`issingle` در MATLAB پایه تابع مستند نیستند؛ نبود
  `issingle` باگ نیست. ولی `isdouble` موجود در تراز double برمی‌گرداند
  نه logical، که با بقیهٔ `is*`ها (`isnumeric` و `isfloat` درست logical
  می‌دهند) ناهماهنگ است؛ شدت پایین.
- سالم‌های این بخش: `class`/`isa` روی خود single درست‌اند
  (`isa(single(1),'single')` و `'float'` و `'numeric'` درست، `'double'`
  نادرست)، `zeros`/`ones`/`eye` با `'single'`، `cast`، `eps(single(1))`
  و `eps('single')` و `realmax('single')` همه single می‌دهند، و
  مقایسه و منطقی روی single درست logical می‌دهند
  (`single(1)==1`، `~single([1 0])`، `find(single([0 2 0]))` با
  ایندکس double).

## ترتیب پیشنهادی بستن

1. NaN در عملگرها و تابع‌های منطقی (۱-الف): یک چک مشترک از روی
   `_logical_builtin`، با حفظ اتصال‌کوتاه و دست‌نخوردن `if`/`any`/`find`.
2. قاعدهٔ ارتقای کلاس single در `eval_bin` و یکانی (۲-الف): مسیر سریع
   اسکالر و ترکیب با double/logical با یک قاعده، نه وصلهٔ جدا.
3. انتساب ایندکسی و برداشتن عنصر اسکالر از آرایهٔ single (۲-ب).
4. پیش‌فرض `'native'` برای کاهش‌های single و `floor`/`ceil`/`round`/
   `fix`/`mod`/`rem` و `min`/`max` دوورودی مختلط (۲-ج).
5. قاعدهٔ کلاس الحاق و `cat`/`horzcat`/`vertcat` (۲-د)، همراه شاهد
   مجاور int8.
6. کولون single فقط پس از شاهد مرجع رسمی (۲-ه).
