# تراز — مستندات فارسی و مثال‌های درسی مهندسی صنایع

تراز جانشین متلب برای مهندسی صنایع است: نحو متلبی (ماتریس‌محور،
اندیس‌گذاری از ۱)، جعبه‌ابزار صنایع درون زبان، و راهنمای فارسی هر
تابع با `help`. هر بلوک کد این سند با برچسب `taraz` در مجموعهٔ تست
اجرا می‌شود؛ مثالی که کار نکند، تست را قرمز می‌کند.

## ۱. نصب و شروع

نصب از PyPI (پایتون ۳٫۱۰ یا بالاتر؛ NumPy و SciPy همراهش می‌آید):

```bash
pip install taraz-ie
taraz -e "disp(eoq(10000,50,2))"   # نخستین پاسخ: 707.107
taraz                              # محیط تعاملی (REPL)
taraz myscript.m                   # اجرای اسکریپت خودت
```

`demo.m` و نمونه‌های `samples/ie-course/` فقط در ریپوی گیت‌هاب‌اند،
نه در بستهٔ PyPI؛ کاربر نصب‌کرده اسکریپت خودش را می‌نویسد یا از
مثال‌های همین سند شروع می‌کند. در چک‌اوت ریپو، `./taraz` و
`./install.sh` هم همان فرمان را می‌دهند.

در محیط تعاملی `help` فهرست گروه‌بندی‌شدهٔ همهٔ تابع‌ها و
`help eoq` راهنمای یک تابع را نشان می‌دهد.

## ۲. زبان پایه: ماتریس، اندیس، حلقه، تابع

```taraz
A = [1 2; 3 4];
B = A * A;          % ضرب ماتریسی
C = A .* A;         % عنصر‌به‌عنصر
x = A(2, 1);        % اندیس از ۱: سطر ۲، ستون ۱
row = A(1, :);      % همهٔ ستون‌های سطر ۱
mask = A > 2;       % ماسک منطقی
big = A(mask);
s = 0;
for i = 1:10
    s = s + i;
end
disp(s)             % 55
```

```taraz
function y = sq(x)
    y = x * x;
end
f = @(x) x + 1;     % تابع بی‌نام
disp(sq(3) + f(1))  % 11
C = {1, 'a'; [1 2], @sqrt};
st.name = 'taraz';
st.phase = 50;
disp(st.name)
m = containers.Map({'a', 'b'}, {1, 2});  % نگاشت کلید/مقدار
m('c') = 3;
disp(m('c') + m.Count)                   % 6
function y = counter()
    persistent c          % میان فراخوانی‌ها می‌ماند، آغازش []
    if isempty(c), c = 0; end
    c = c + 1;
    y = c;
end
disp(counter() + counter())  % 1 + 2
global g
g = 10;                   % انبار سراسری مشترک با تابع‌ها
function y = scale(x, opts)
    arguments
        x (1,1) double {mustBePositive}
        opts.Factor (1,1) double = 2
    end
    y = x * opts.Factor;
end
disp(scale(3, 'Factor', 10))  % 30
```

## ۳. کنترل موجودی

EOQ مقدار سفارش اقتصادی، ROP نقطهٔ سفارش با موجودی اطمینان، EPQ
مدل تولید و newsvendor روزنامه‌فروش نرمال است.

```taraz
Q = eoq(10000, 50, 2);            % 707.107
[r, ss] = rop(20, 5, 4, 1.65);    % نقطهٔ سفارش و موجودی اطمینان
[Q2, Imax, TC] = epq(10000, 50, 2, 100, 40);
[Q3, cf, eshort, eleft, ecost] = newsvendor(100, 20, 9, 1);
disp(Q)
```

## ۴. نظریهٔ صف

خروجی mm1 و mmc بردار `[rho, L, Lq, W, Wq]` است.

```taraz
r = mm1(8, 10);     % [0.8, 4, 3.2, 0.5, 0.4]
r2 = mmc(8, 10, 2);
disp(r)
```

## ۵. مدیریت پروژه: CPM و PERT

جدول cpm ستون‌های `[ES EF LS LF slack critical]` دارد و path یک
مسیر بحرانی است؛ pert انحراف معیار مدت پروژه را هم می‌دهد.

```taraz
[tbl, T, path] = cpm([3 2 4], [0; 1; 2]);
[tbl2, T2, path2, sigma] = pert([2 1 3], [3 2 4], [4 3 5], [0; 1; 2]);
disp(T)
disp(path)
```

## ۶. برنامه‌ریزی تولید: MRP، بالانس خط، takt

```taraz
[rel, rec, proj, gross] = mrp([0 0 0 10 0 20; 0 0 0 0 0 0; 0 0 0 0 0 0], [0 2 0; 0 0 3; 0 0 0], [1 1 1], [0 5 0]);
[assign, loads, eff, idle, minSt] = linebal([6 5 4 3 2], [0 0; 1 0; 1 0; 2 3; 4 0], 10);
t = takt(450, 90);   % 5 دقیقه برای هر واحد
disp(t)
disp(eff)
```

## ۷. زمان‌بندی

Johnson برای دو ماشین، jobsched با قاعده‌های spt و edd و مانند آن،
و gantt متنی.

```taraz
[seq, Cmax, tbl, idle] = johnson([3 6 5 7 4], [6 2 4 3 8]);
[seq2, tbl2, metrics] = jobsched([3 1 4 2], [6 4 9 5], 'spt');
s = gantt([3 2 4]);
disp(seq)
disp(s)
```

## ۸. حمل‌ونقل، تخصیص و برنامه‌ریزی خطی و عدد صحیح

```taraz
[X, total, slack] = transport([8 6 10; 9 12 13; 14 9 16], [20 30 25], [10 35 30]);
[pairs, total2, assign] = assignment([9 2 7; 6 4 3; 5 8 1]);
x = linprog([-3; -5], [1 0; 0 2; 3 2], [4; 12; 18]);
[xi, fval, exitflag] = intprog([-3; -5], [1 2], [1 0; 0 2; 3 2], [4; 12; 18]);
disp(total)
disp(x)
```

## ۹. کنترل کیفیت آماری

```taraz
[tbl, xlim, rlim, sigma] = xbarr([10 11 9; 10 10 11; 9 10 10]);
[tbl2, pbar] = pchart([2 3 1 20], 100);
[idx, mu] = capability([8 9 10 11 12], 4, 16);
disp(xlim)
disp(idx)
```

## ۱۰. پیش‌بینی تقاضا

```taraz
[f, mae, rmse] = movavg([10 12 14 16], 2);
[f2, mae2, rmse2] = expsmooth([10 12 14 16], 0.5);
[fc, mae3, rmse3] = holt([10 12 14 16], 0.5, 0.3, 3);
disp(fc)
```

## ۱۱. قابلیت اطمینان

```taraz
[R, hazard] = wblrel(500, 1000, 2);
[m, lambda] = mtbf(10000, 8);
Rsys = sysrel([0.9 0.9 0.9], 2);   % ۲ از ۳
disp(R)
disp(Rsys)
```

## ۱۲. تصمیم‌گیری

```taraz
[ev, choice, tbl] = dectree([1 2 0 0 0], [0 1 1 2 2], [1 1 1 0.6 0.4], [0 0 30 100, -20]);
[ev2, best, evpi, eol] = emv([100, -20; 30 30], [0.6 0.4]);
[w, lambdaMax, CI, CR] = ahp([1 2 4; 0.5 1 2; 0.25 0.5 1]);
disp(ev)
disp(w)
```

## ۱۳. آمار و شبیه‌سازی

rng با بذر ثابت، شبیه‌سازی را تکرارپذیر می‌کند.

```taraz
rng(1);
[est, se, ci] = montecarlo(@(u) u.^2, 10000);
[h, p] = ttest([2.1 2.5 1.9 2.8 2.2], 2);
x = (1:5)';
[b, bint, r, rint, stats] = regress(1 + 2*x + [0.1;-0.2;0.15;-0.1;0.05], [ones(5,1) x]);
disp(est)
disp(b)
```

## ۱۴. محاسبات عددی

```taraz
d = eig([2 1; 1 2]);
vq = interp1([0 1 2], [0 1 4], 1.5);
[t, y] = ode45(@(t, y) -y, [0 1], 1);
x = fminsearch(@(x) (x(1)-1)^2 + (x(2)+2)^2, [0; 0]);
Y = fft([1 0 0 0]);
disp(vq)
disp(x)
```

## ۱۵. نمودار و خروجی

plot نمودار متنی می‌کشد و saveas خروجی SVG می‌نویسد.

```taraz
plot([1 4 9 16])
title('squares')
s = sprintf('EOQ = %.1f', eoq(10000, 50, 2));
j = jsonencode([1 2; 3 4]);
disp(s)
disp(j)
```

## ۱۶. سرعت: پروفایل و سنجش

```taraz
profile on
a = sqrt(16);
profile off
p = profile('info');
t = timeit(@() sqrt(2), 20);
disp(p.FunctionTable(1).FunctionName)
disp(t >= 0)
```

گزارش پوشش تست با `python3 coverage_report.py` ساخته می‌شود و در
`COVERAGE-fa.md` می‌نشیند؛ محک حلقه در `bench.py` است. اجرای دوبارهٔ
همان منبع از کش AST می‌گذرد و آمارش با `astcache()` دیده و با
`astcache('clear')` خالی می‌شود. فاز تجزیه‌گر بذردار در
`fuzz_parser.py` و تست تفاضلی برابر مقادیر مرجع دست‌حساب در
`differential.py` و `reference_cases.json` است.

## نمایهٔ همهٔ تابع‌ها

راهنمای هر تابع با `help نام` در خود زبان هست. نمایهٔ زیر همهٔ
تابع‌های داخلی را گروه‌بندی‌شده می‌آورد تا هیچ تابعی بی‌سند نماند.

### ماتریس و عدد

`zeros`، `ones`، `eye`، `size`، `length`، `isempty`، `sum`، `mean`، `prod`، `cumsum`، `cumprod`، `cummin`، `cummax`، `movmean`، `movsum`، `movprod`، `movmedian`، `movmin`، `movmax`، `movstd`، `movvar`، `movmad`، `movfun`، `isoutlier`، `filloutliers`، `rmoutliers`، `smoothdata`، `rescale`، `standardizeMissing`، `min`، `max`، `bounds`، `accumarray`، `blkdiag`، `kron`، `sqrt`، `abs`، `round`، `floor`، `ceil`، `mod`، `inv`، `det`، `rref`، `sin`، `cos`، `tan`، `asin`، `acos`، `atan`، `atan2`، `sinh`، `cosh`، `tanh`، `exp`، `log`، `log2`، `log10`، `hypot`، `sign`، `complex`، `angle`، `unwrap`، `cplxpair`، `rem`، `fix`، `eps`، `realmax`، `realmin`، `flintmax`، `bitmax`، `intmax`، `isequal`، `isequaln`، `flip`، `fliplr`، `flipud`، `rot90`، `tril`، `triu`، `linspace`، `logspace`، `isnan`، `isinf`، `isfinite`، `gcd`، `lcm`، `dot`، `cross`، `pow2`، `bitand`، `bitor`، `bitxor`، `bitcmp`، `bitget`، `bitset`، `bitshift`، `dec2bin`، `bin2dec`، `dec2hex`، `hex2dec`، `dec2base`، `base2dec`، `sind`, `cosd`, `tand`, `secd`, `cscd`, `cotd`, `asind`, `acosd`, `atand`, `atan2d`, `asecd`, `acscd`, `acotd`, `sec`, `csc`, `cot`, `asec`, `acsc`, `acot`, `coth`, `sech`, `csch`, `asinh`, `acosh`, `atanh`, `acoth`, `asech`, `acsch`, `expm1`, `log1p`, `nthroot`, `realpow`, `reallog`, `realsqrt`, `deg2rad`, `rad2deg`, `cart2pol`, `pol2cart`, `cart2sph`, `sph2cart`, `factorial`, `nchoosek`, `perms`, `primes`, `isprime`, `factor`, `gamma`, `gammaln`, `beta`, `betaln`, `erf`, `erfc`, `erfinv`, `erfcinv`, `psi`, `besselj`, `bessely`, `besseli`, `besselk`, `besselh`, `airy`, `legendre`, `betainc`, `gammainc`, `erfcx`, `ellipke`, `ellipj`, `ellipkinc`, `ellipeinc`, `expint`, `sinint`, `cosint`, `fresnelc`, `fresnels`, `dawson`, `erfi`, `betaincinv`, `gammaincinv`، `uint8`، `uint16`، `uint32`، `uint64`، `int8`، `int16`، `int32`، `int64`، `single`، `cast`، `intmin`، `swapbytes`، `typecast`، `isnumeric`، `isfloat`، `isinteger`، `issymmetric`، `ishermitian`، `isbanded`، `isdiag`، `istril`، `istriu`، `isfile`، `isfolder`، `isvarname`، `iskeyword`، `namelengthmax`، `isletter`، `isspace`، `isstrprop`

### آرایهٔ چندبعدی

`reshape`، `permute`، `ipermute`، `squeeze`، `cat`، `horzcat`، `vertcat`، `repmat`، `repelem`، `circshift`، `shiftdim`، `flipdim`، `sub2ind`، `ind2sub`، `mat2cell`، `pagefun`، `pagetranspose`، `pagectranspose`، `pagemtimes`، `pagenorm`، `pageinv`، `pagesvd`، `pageeig`، `ndims`، `numel`، `isscalar`، `isvector`، `ismatrix`، `isrow`، `iscolumn`

### رشته و چاپ

`disp`، `sprintf`، `fprintf`، `strcat`، `num2str`، `str2double`، `strcmp`، `strcmpi`، `lower`، `upper`، `strtrim`، `ischar`، `string`، `strings`، `isstring`، `strlength`، `contains`، `startsWith`، `endsWith`، `count`، `erase`، `replace`، `split`، `join`، `strip`، `ismissing`، `missing`، `char`، `cellstr`، `regexp`، `regexpi`، `regexprep`، `regexptranslate`، `strfind`، `strrep`، `strncmp`، `strncmpi`، `strtok`، `deblank`، `blanks`، `int2str`، `mat2str`، `str2num`، `hex2num`، `num2hex`، `sscanf`، `strsplit`، `strjoin`، `iscellstr`، `compose`، `strjust`، `matches`، `extract`، `eraseBetween`، `replaceBetween`، `isStringScalar`، `convertCharsToStrings`، `convertStringsToChars`، `convertContainedStringsToChars`

### رده‌ای categorical

`categorical`، `categories`، `iscategorical`، `iscategory`، `isprotected`، `isordinal`، `isundefined`، `addcats`، `removecats`، `renamecats`، `reordercats`، `mergecats`، `setcats`، `countcats`، `double`

### نگاشت dictionary

`dictionary`، `entries`، `numEntries`، `lookup`، `insert`، `configureDictionary`، `isConfigured`، `types`

### tall و datastore

`gpuArray`، `existsOnGPU`، `classUnderlying`، `gpuDevice`، `gpuDeviceCount`، `wait`، `tall`، `istall`، `gather`، `preview`، `datastore`، `tabularTextDatastore`، `spreadsheetDatastore`، `readall`، `read`، `hasdata`، `reset`

### جدول

`table`، `istable`، `istabular`، `timetable`، `istimetable`، `retime`، `height`، `width`، `summary`، `head`، `tail`، `readtable`، `writetable`، `addvars`، `removevars`، `renamevars`، `table2array`، `array2table`، `cell2table`، `table2cell`، `struct2table`، `table2struct`، `stack`، `unstack`، `rowfun`، `varfun`، `groupfilter`، `table2timetable`، `timetable2table`، `movevars`، `convertvars`، `splitvars`، `mergevars`، `vartype`، `timerange`، `withtol`، `addprop`، `rmprop`

### تاریخ و زمان

`datetime`، `duration`، `isdatetime`، `isduration`، `NaT`، `years`، `days`، `hours`، `minutes`، `seconds`، `milliseconds`، `year`، `month`، `day`، `hour`، `minute`، `second`، `weekday`، `caldays`، `calweeks`، `calmonths`، `calquarters`، `calyears`، `calendarDuration`، `iscalendarduration`، `dateshift`، `between`، `caldiff`، `isbetween`، `eomday`، `etime`، `exceltime`، `yyyymmdd`، `m2xdate`، `x2mdate`، `addtodate`، `months`، `lweekdate`، `nweekdate`، `weeknum`، `isregular`، `time`

### منطقی و ماسک

`logical`، `islogical`، `any`، `all`، `and`، `or`، `xor`، `not`، `nnz`، `true`، `false`

### مجموعه

`unique`، `union`، `intersect`، `setdiff`، `setxor`، `uniquetol`، `ismembertol`

### مرتب‌سازی و جست‌وجو

`sort`، `sortrows`، `find`، `ismember`، `issorted`، `issortedrows`، `mink`، `maxk`، `topkrows`

### جبر خطی

`eig`، `eigs`، `svd`، `svds`، `sparse`، `issparse`، `full`، `nzmax`، `nonzeros`، `speye`، `sprand`، `sprandn`، `spdiags`، `spy`، `spparms`، `pcg`، `gmres`، `bicgstab`، `minres`، `symmlq`، `bicg`، `cgs`، `qmr`، `tfqmr`، `amd`، `symamd`، `colamd`، `colperm`، `dmperm`، `sprank`، `etree`، `spconvert`، `spones`، `spalloc`، `spfun`، `sprandsym`، `gplot`، `ldl`، `condest`، `normest`، `cdf2rdf`، `ordqz`، `spaugment`، `qr`، `lu`، `chol`، `norm`، `rank`، `pinv`، `cond`، `diag`، `trace`، `expm`، `logm`، `sqrtm`، `funm`، `linsolve`، `lsqminnorm`، `mldivide`، `mrdivide`، `hilb`، `invhilb`، `rosser`، `wilkinson`، `peaks`، `hist`، `histc`، `rat`، `rats`، `wrapToPi`، `wrapTo2Pi`، `wrapTo180`، `wrapTo360`، `pagemldivide`، `pagemrdivide`، `real`، `imag`، `conj`، `isreal`، `onenormest`

### درون‌یابی و برازش

`interp1`، `interp2`، `interp3`، `interpn`، `interpft`، `makima`، `griddata`، `griddatan`، `scatteredInterpolant`، `griddedInterpolant`، `meshgrid`، `ndgrid`، `polyfit`، `polyval`، `polyder`، `polyint`، `roots`، `poly`، `deconv`، `polydiv`، `residue`، `mpoles`، `spline`، `csape`، `pchip`، `ppval`، `mkpp`، `unmkpp`، `fnval`، `fnder`، `chebfun`، `chebfit`، `chebval`، `chebpol`

### حساب عددی

`diff`، `gradient`، `del2`، `trapz`، `cumtrapz`، `quad`، `quadl`، `quadv`، `integral`، `integral2`، `quad2d`، `dblquad`، `integral3`، `triplequad`، `quad3d`، `fzero`، `fsolve`، `fminsearch`، `fminbnd`، `fmincon`، `quadprog`، `lsqlin`، `lsqnonneg`، `nnls`، `kalman`، `kalmansmooth`، `lsqnonlin`، `lsqcurvefit`، `ga`، `gamultiobj`، `simulannealbnd`، `gaoptimset`، `saoptimset`، `optimset`، `optimoptions`، `ode45`، `ode23`، `ode15s`، `ode23s`، `ode23t`، `ode23tb`، `dde23`، `ddeset`، `pdepe`، `ellipticpde`، `odeset`، `deval`، `bvp4c`، `bvpinit`، `bvpset`، `ode113`، `ode78`، `ode89`، `odeget`، `odextend`، `bvp5c`، `bvpget`، `bvpxtend`، `optimget`، `secondordercone`، `coneprog`، `fgoalattain`، `createOptimProblem`، `paretosearch`، `surrogateopt`، `MultiStart`، `GlobalSearch`، `fseminf`، `checkGradients`، `resetoptions`

### سیگنال و FFT

`fft`، `ifft`، `fft2`، `ifft2`، `fftn`، `ifftn`، `fftshift`، `ifftshift`، `fftw`، `conv`، `filter`، `nextpow2`، `fir1`، `butter`، `freqz`، `freqspace`، `dftmtx`، `detrend`، `ischange`، `hampel`، `medfilt1`، `sgolay`، `sgolayfilt`، `chirp`، `square`، `sawtooth`، `gauspuls`، `rectpuls`، `tripuls`، `pulstran`، `upsample`، `downsample`، `resample`، `filtfilt`، `filter2`، `dct`، `idct`، `goertzel`، `czt`، `autocorr`، `parcorr`، `crosscorr`، `convn`، `cconv`، `findpeaks`، `islocalmax`، `islocalmin`، `islocalextrema`، `hamming`، `hann`، `blackman`، `bartlett`، `triang`، `rectwin`، `gausswin`، `tukeywin`، `kaiser`، `bohmanwin`، `flattopwin`، `nuttallwin`، `blackmanharris`، `barthannwin`، `window`، `grpdelay`، `phasez`، `impz`، `stepz`، `freqs`، `zplane`، `tf2zp`، `zp2tf`، `tf2ss`، `ss2tf`، `bilinear`، `residuez`، `cheby2`، `zp2sos`، `tf2sos`، `sos2tf`، `sos2zp`، `zp2ss`، `sos2ss`، `ss2sos`، `cheb2ord`، `besself`، `firls`، `firpm`، `firpmord`، `fir2`، `kaiserord`، `chebwin`، `mag2db`، `db2mag`، `pow2db`، `db2pow`، `aryule`، `arburg`، `arcov`، `armcov`، `pburg`، `pcov`، `pmcov`، `rssq`، `rms`، `peak2peak`، `peak2rms`، `bandpower`، `obw`، `powerbw`، `meanfreq`، `medfreq`، `snr`، `thd`، `sinad`، `sfdr`، `toi`، `enbw`، `statelevels`، `midcross`، `risetime`، `falltime`، `slewrate`، `pulsewidth`، `pulseperiod`، `pulsesep`، `dutycycle`، `filtord`، `filternorm`، `isfir`، `isminphase`، `ismaxphase`، `isallpass`، `islinphase`، `firtype`، `finddelay`، `alignsignals`، `dtw`، `edr`، `findsignal`، `ac2poly`، `ac2rc`، `poly2rc`، `rc2poly`، `poly2ac`، `rc2ac`، `rc2lar`، `lar2rc`، `rc2is`، `is2rc`، `poly2lsf`، `lsf2poly`، `polystab`، `cceps`، `icceps`، `rceps`، `dct2`، `idct2`، `dctmtx`، `fwht`، `ifwht`، `pwelch`، `periodogram`، `spectrogram`، `dwt`، `idwt`، `wfilters`، `ss`، `zpk`، `pid`، `feedback`، `series`، `parallel`، `pole`، `zero`، `freqresp`، `evalfr`، `frd`، `getPeakGain`، `allmargin`، `sigma`، `minreal`، `gensig`، `ssdata`، `tfdata`، `zpkdata`، `frdata`، `isct`، `isdt`، `isproper`، `tzero`، `balreal`، `hsvd`، `modred`، `xelim`، `balred`، `stabsep`، `augstate`، `append`، `canon`، `ss2zp`، `d2d`، `modsep`، `freqsep`، `sminreal`، `issiso`، `order`، `lqry`، `lqrd`، `lqi`، `reg`، `lqe`، `ctrbf`، `obsvf`، `lyapchol`، `esort`، `dsort`، `lsiminfo`، `covar`، `hinfnorm`، `l2gain`، `pade`، `getDelayMargin`، `sinc`، `diric`، `gmonopuls`، `buffer`، `uencode`، `udecode`، `compand`، `quantiz`، `ammod`، `amdemod`، `ssbmod`، `ssbdemod`، `fmmod`، `fmdemod`، `pmmod`، `pmdemod`، `pammod`، `pamdemod`، `pskmod`، `pskdemod`، `qammod`، `qamdemod`، `bi2de`، `de2bi`، `genqammod`، `genqamdemod`، `dpskmod`، `dpskdemod`، `awgn`، `biterr`، `symerr`، `convertSNR`، `poly2trellis`، `istrellis`، `convenc`، `vitdec`، `hammgen`، `cyclpoly`، `cyclgen`، `gen2par`، `syndtable`، `gfweight`، `encode`، `decode`، `intrlv`، `deintrlv`، `matintrlv`، `matdeintrlv`، `randintrlv`، `randdeintrlv`، `convintrlv`، `convdeintrlv`، `helintrlv`، `heldeintrlv`، `qfunc`، `qfuncinv`، `berawgn`، `berfading`، `berconfint`، `fskmod`، `fskdemod`، `mskmod`، `mskdemod`، `ofdmmod`، `ofdmdemod`، `apskmod`، `apskdemod`، `int2bit`، `bit2int`، `rsgenpoly`، `rsenc`، `rsdec`، `bchgenpoly`، `bchenc`، `bchdec`، `bchnumerr`، `primpoly`، `huffmandict`، `huffmanenco`، `huffmandeco`، `arithenco`، `arithdeco`، `lloyds`، `dpcmenco`، `dpcmdeco`، `dpcmopt`، `distspec`، `iscatastrophic`، `bercoding`، `oct2dec`، `gfadd`، `gfsub`، `gfconv`، `gfdeconv`، `gfmul`، `gfdiv`، `gftuple`، `gftrunc`، `gfpretty`، `gfprimdf`، `gfminpol`، `pvvar`، `fvvar`، `pvfix`، `fvfix`، `payper`، `annurate`، `annuterm`، `amortize`، `effrr`، `nomrr`، `depstln`، `depfixdb`، `depgendb`، `depsoyd`، `bndprice`، `bndyield`، `controlchart`، `findchangepts`، `lowpass`، `highpass`، `bandpass`، `pspectrum`

### پردازش تصویر

`imread`، `imwrite`، `imfilter`، `rgb2gray`, `rgb2hsv`, `hsv2rgb`, `rgb2ycbcr`, `ycbcr2rgb`, `ind2rgb`, `mat2gray`, `im2double`, `im2uint8`, `graythresh`, `imbinarize`, `immse`, `psnr`, `strel`, `getnhood`, `imerode`, `imdilate`, `imopen`, `imclose`, `imtophat`, `imbothat`, `imfill`, `imclearborder`, `bwperim`, `bwareaopen`, `imregionalmax`, `imregionalmin`, `bwdist`, `bweuler`, `bwlabeln`, `bwconvhull`, `bwpropfilt`, `bwselect`, `labelmatrix`, `imreconstruct`, `imhmax`, `imhmin`, `imextendedmax`, `imextendedmin`, `imadd`, `imsubtract`, `immultiply`, `imdivide`, `imabsdiff`, `imlincomb`, `imcomplement`, `im2bw`, `stretchlim`, `bwareafilt`, `imcrop`, `imtranslate`, `imnoise`, `wiener2`, `entropy`, `stdfilt`, `rangefilt`, `imboxfilt`, `im2gray`, `gray2ind`, `ind2gray`, `label2rgb`, `rgb2lab`, `lab2rgb`, `rgb2xyz`, `xyz2rgb`, `rgb2ntsc`, `ntsc2rgb`, `rgb2ind`, `whitepoint`, `im2uint16`, `im2int16`, `im2single`, `im2logical`, `multithresh`, `imquantize`, `padarray`, `im2col`, `col2im`, `blockproc`, `nlfilter`, `colfilt`, `bestblk`, `watershed`, `imimposemin`, `bwboundaries`, `bwarea`, `bwskel`, `bwdistgeodesic`, `bwlookup`, `makelut`, `applylut`, `conndef`, `offsetstrel`, `bwfill`, `affine2d`, `projective2d`, `imref2d`, `imwarp`, `fitgeotrans`, `transformPointsForward`, `transformPointsInverse`, `invert`, `outputLimits`, `intrinsicToWorld`, `worldToIntrinsic`, `maketform`, `tformfwd`, `tforminv`, `imtransform`, `imgradientxy`, `entropyfilt`, `ordfilt2`, `modefilt`, `integralImage`, `integralBoxFilter`, `imguidedfilter`, `imbilatfilt`, `imdiffusefilt`, `imhistmatch`, `adaptthresh`, `deconvlucy`, `deconvwnr`, `deconvreg`, `edgetaper`, `psf2otf`, `otf2psf`, `hough`, `houghpeaks`, `houghlines`, `imfindcircles`, `corner`, `detectHarrisFeatures`, `detectMinEigenFeatures`, `detectFASTFeatures`, `extractFeatures`, `matchFeatures`، `berthalloc`، `bwmorph`، `bwmorph3`، `bwpack`، `bwunpack`، `phantom`، `superpixels`، `imhistmatchn`، `localtonemap`، `imlocalbrighten`، `imreducehaze`، `imnlmfilt`، `deconvblind`، `imfuse`، `impyramid`، `imresize3`، `imrotate3`، `radon`، `iradon`، `graydist`، `getneighbors`، `getsequence`، `decompose`، `reflect`، `multissim`، `imfindlines`، `lazysnapping`، `imshowpair`، `imregister`، `imregtform`، `estimateGeometricTransform2D`، `centerCropWindow2d`، `randomAffine2d`، `imfinfo`

### آمار و احتمال

`rng`، `rand`، `randn`، `randi`، `randperm`، `randsample`، `datasample`، `pearspdf`، `pearscdf`، `pearsinv`، `pearsrnd`، `johnsrnd`، `normpdf`، `normcdf`، `norminv`، `normrnd`، `poisspdf`، `poisscdf`، `poissinv`، `poissrnd`، `exppdf`، `expcdf`، `expinv`، `exprnd`، `unifpdf`، `unifcdf`، `unifinv`، `unifrnd`، `tpdf`، `tcdf`، `tinv`، `chi2pdf`، `chi2cdf`، `chi2inv`، `ttest`، `ttest2`، `chi2gof`، `crosstab`، `fpdf`، `fcdf`، `finv`، `regress`، `regstats`، `dwtest`، `ridge`، `lasso`، `factoran`، `rotatefactors`، `fitlme`، `multcompare`، `kmfit`، `coxphfit`، `fitcox`، `hazardratio`، `coefci`، `survival`، `linhyptest`، `plotSurvival`، `discardResiduals`، `fitlm`، `glmfit`، `fitglm`، `glmval`، `kmeans`، `pdist`، `pdist2`، `squareform`، `linkage`، `cluster`، `dendrogram`، `cophenet`، `pca`، `pcacov`، `pcares`، `classify`، `knnsearch`، `fitcknn`، `fitctree`، `mvnrnd`، `mvnpdf`، `mvncdf`، `mvtpdf`، `mvtrnd`، `mvtcdf`، `wishrnd`، `iwishrnd`، `wishpdf`، `iwishpdf`، `triangpdf`، `triangcdf`، `trianginv`، `triangrnd`، `triangstat`، `loglogisticpdf`، `loglogisticcdf`، `loglogisticinv`، `loglogisticrnd`، `loglogisticstat`، `birnbaumsaunderspdf`، `birnbaumsaunderscdf`، `birnbaumsaundersinv`، `birnbaumsaundersrnd`، `birnbaumsaundersstat`، `inversegaussianpdf`، `inversegaussiancdf`، `inversegaussianinv`، `inversegaussianrnd`، `inversegaussianstat`، `ricianpdf`، `riciancdf`، `ricianinv`، `ricianrnd`، `ricianstat`، `copularnd`، `copulapdf`، `copulacdf`، `copulafit`، `copulastat`، `copulaparam`، `hotellingt2`، `t2chart`، `mewma`، `predict`، `anova`، `anova1`، `anova2`، `anovan`، `aoctool`، `boxcox`، `datemnth`، `cov2corr`، `fullfact`، `ff2n`، `fracfact`، `fracfactgen`، `ccdesign`، `bbdesign`، `x2fx`، `candgen`، `cordexch`، `rowexch`، `candexch`، `dcovary`، `rsmfit`، `rsmpredict`، `steepest`، `montecarlo`، `bootstrp`، `lhsdesign`، `RandStream`، `sobolset`، `haltonset`، `net`، `scramble`، `lhsnorm`، `std`، `var`، `median`، `mode`، `prctile`، `quantile`، `iqr`، `skewness`، `kurtosis`، `range`، `mad`، `geomean`، `harmmean`، `trimmean`، `zscore`، `moment`، `cov`، `corrcoef`، `corr`، `binopdf`، `binocdf`، `binostat`، `weibpdf`، `weibcdf`، `weibinv`، `binoinv`، `binornd`، `geopdf`، `geocdf`، `geoinv`، `geornd`، `hygepdf`، `hygecdf`، `hygeinv`، `hygernd`، `betapdf`، `betacdf`، `betainv`، `betarnd`، `gampdf`، `gamcdf`، `gaminv`، `gamrnd`، `lognpdf`، `logncdf`، `logninv`، `lognrnd`، `wblpdf`، `wblcdf`، `wblinv`، `wblrnd`، `signrank`، `ranksum`، `kruskalwallis`، `fitdist`، `paramci`، `proflik`، `normfit`، `expfit`، `poissfit`، `unifit`، `gamfit`، `betafit`، `lognfit`، `binofit`، `mle`، `mlecov`، `raylpdf`، `raylcdf`، `raylinv`، `raylrnd`، `raylfit`، `evpdf`، `evcdf`، `evinv`، `evrnd`، `evfit`، `gevpdf`، `gevcdf`، `gevinv`، `gevrnd`، `gppdf`، `gpcdf`، `gpinv`، `gprnd`، `gpfit`، `nctpdf`، `nctcdf`، `nctinv`، `nctrnd`، `ncfpdf`، `ncfcdf`، `ncfinv`، `ncfrnd`، `ncx2pdf`، `ncx2cdf`، `ncx2inv`، `ncx2rnd`، `nbinpdf`، `nbincdf`، `nbininv`، `nbinrnd`، `unidpdf`، `unidcdf`، `unidinv`، `unidrnd`، `mnpdf`، `mnrnd`، `frnd`، `vartest`، `vartest2`، `vartestn`، `signtest`، `runstest`، `lillietest`، `friedman`، `fishertest`، `ztest`، `lbqtest`، `tabulate`، `grp2idx`، `dummyvar`، `grpstats`، `ecdf`، `ecdfhist`، `ksdensity`، `bootci`، `jackknife`، `mahal`، `manova1`، `kmedoids`، `cmdscale`، `procrustes`، `clusterdata`، `qqplot`، `probplot`، `normplot`، `wblplot`، `weibplot`، `cdfplot`، `histfit`، `hist3`، `gscatter`، `scatterhist`، `andrewsplot`، `glyphplot`، `gplotmatrix`، `normspec`، `capafit`، `capaplot`، `refline`، `refcurve`، `polytool`، `manovacluster`، `controlrules`، `acf`، `pacf`، `arima`، `dtmc`، `asymptotics`، `simulate`، `isergodic`، `mfpt`، `betastat`، `chi2stat`، `evstat`، `expstat`، `fstat`، `gamstat`، `geostat`، `gevstat`، `gpstat`، `hygestat`، `lognstat`، `nbinstat`، `ncfstat`، `nctstat`، `ncx2stat`، `normstat`، `poisstat`، `raylstat`، `tstat`، `unidstat`، `unifstat`، `weibstat`، `wblstat`، `betalike`، `evlike`، `explike`، `gamlike`، `gevlike`، `lognlike`، `nbinlike`، `normlike`، `wbllike`، `weiblike`، `trnd`، `nbinfit`، `weibfit`، `payadv`، `payodd`، `payuni`، `deprdv`، `taxedrr`، `fvdisc`، `splitlines`، `newline`، `ppca`، `barttest`، `inconsistent`، `optimalleaforder`، `mdscale`، `gmdistribution`، `evalclusters`، `createns`، `rangesearch`، `accrfrac`، `daysact`، `days360`، `sharpe`، `maxdrawdown`، `portvar`، `portstd`، `cfamounts`، `cftimes`، `cfdates`

### سلول‌آرایه

`cell`، `iscell`، `cellfun`، `cell2mat`، `num2cell`

### ساختار

`struct`، `isstruct`، `fieldnames`، `isfield`، `rmfield`، `orderfields`، `structfun`، `getfield`، `setfield`، `struct2cell`، `cell2struct`، `deal`

### نگاشت containers.Map

`keys`، `values`، `isKey`، `remove`

### کلاس و شیء

`isa`، `class`، `isobject`، `properties`، `methods`، `isprop`، `ismethod`، `enumeration`، `addlistener`، `notify`، `copy`، `onCleanup`، `clear`، `clearvars`، `builtin`، `inputParser`، `addRequired`، `addOptional`

### تابع

`help`، `nargin`، `nargout`، `arrayfun`، `bsxfun`، `plus`، `minus`، `uminus`، `uplus`، `times`، `rdivide`، `ldivide`، `mtimes`، `mpower`، `power`، `eq`، `ne`، `lt`، `le`، `gt`، `ge`، `transpose`، `ctranspose`، `colon`، `idivide`

### خطا و هشدار

`error`، `warning`، `MException`، `rethrow`، `lastwarn`، `lasterror`، `assert`

### جعبه‌ابزار مهندسی صنایع

`eoq`، `eoqshort`، `eoqjoint`، `elsp`، `jobshop`، `slinebal`، `multiechelon`، `dynprice`، `bcmp`، `phm`، `phmpolicy`، `facloc`، `agentsim`، `newsvendor`، `rop`، `epq`، `mm1`، `mmc`، `mg1`، `mmck`، `erlangb`، `erlangc`، `jackson`، `linprog`، `cpm`، `pert`، `mrp`، `rccp`، `crp`، `linebal`، `takt`، `johnson`، `jobsched`، `gantt`، `transport`، `assignment`، `intprog`، `intlinprog`، `desqueue`، `dijkstra`، `floyd`، `dynprog`، `knapsack`، `maxflow`، `mst`، `tsp`، `rcpsp`، `pmedian`، `weber`، `priqueue`، `vacqueue`، `agerep`، `grouprep`، `sspolicy`، `periodicrev`، `robustopt`، `prodplan`، `vrp`، `qap`، `flowshop`، `ulinebal`، `gordonnewell`، `relnet`، `fmea`، `fta`، `dea`، `revmgmt`، `overbook`، `dectree`، `emv`، `ahp`، `movavg`، `expsmooth`، `xbarr`، `wblfit`، `wblrel`، `mtbf`، `avail`، `sysrel`، `pchart`، `npchart`، `cchart`، `uchart`، `capability`، `pareto`، `histogram`، `histcounts`، `mcapability`، `dpmo`، `sigmalevel`، `holt`، `holtwinters`، `trendfc`، `seasidx`

### نمودار متنی

`plot`، `ezplot`، `fplot`، `semilogx`، `semilogy`، `loglog`، `imshow`، `figure`، `gcf`، `close`، `subplot`، `tiledlayout`، `nexttile`، `legend`، `sgtitle`، `title`، `xlabel`، `ylabel`، `hold`، `grid`، `clf`، `axis`، `box`، `xlim`، `ylim`، `drawnow`، `saveas`، `exportgraphics`، `print`، `openfig`، `savefig`، `parula`، `turbo`، `hsv`، `hot`، `cool`، `spring`، `summer`، `autumn`، `winter`، `gray`، `bone`، `copper`، `pink`، `jet`، `lines`، `colorcube`، `prism`، `flag`، `white`، `colormap`، `colororder`، `brighten`، `contrast`، `spinmap`، `rgbplot`، `colorbar`، `clim`، `caxis`، `grayslice`، `cmunique`، `cmpermute`، `cmap2gray`، `rgb2hex`، `colormaplist`

### رابط کاربری متنی

`uifigure`، `uibutton`، `uilabel`، `uieditfield`، `uislider`، `uidropdown`، `uicheckbox`، `uitextarea`، `uishow`، `uiclick`، `uichange`، `isvalid`

### فایل و زمان

`readmatrix`، `writematrix`، `readcell`، `writecell`، `readvars`، `readlines`، `writelines`، `importdata`، `dlmread`، `dlmwrite`، `csvread`، `csvwrite`، `detectImportOptions`، `delimitedTextImportOptions`، `fileread`، `fscanf`، `textscan`، `copyfile`، `movefile`، `fileattrib`، `type`، `setenv`، `jsonencode`، `jsondecode`، `xmlread`، `xmlwrite`، `readstruct`، `writestruct`، `yamlencode`، `yamldecode`، `webread`، `webwrite`، `weboptions`، `fopen`، `fclose`، `fgetl`، `fgets`، `feof`، `frewind`، `ftell`، `fseek`، `fread`، `fwrite`، `dir`، `ls`، `pwd`، `cd`، `mkdir`، `rmdir`، `delete`، `exist`، `fileparts`، `fullfile`، `filesep`، `pathsep`، `tempdir`، `tempname`، `getenv`، `now`، `date`، `clock`، `datestr`، `datenum`، `datevec`، `pause`، `run`، `eval`، `addpath`، `rmpath`، `path`، `which`، `mlxcode`

### سرعت و پروفایل

`tic`، `toc`، `profile`، `timeit`، `version`، `publish`، `profileflame`، `astcache`


### فضای کاری و اشکال‌زدایی

`save`، `load`، `who`، `whos`، `clc`، `input`، `diary`، `echo`، `format`، `dbstop`، `dbclear`، `dbstatus`، `dbstack`، `dbcont`، `dbstep`، `dbquit`، `keyboard`

### تست واحد

`runtests`، `assertSuccess`

### توابع افزونهٔ کمپین و هستهٔ تازه

`abcclass`، `acker`، `agereplace`، `aggplan`، `alphacheck`، `audioinfo`، `audioread`، `audiowrite`
`balance`، `base64decode`، `base64encode`، `matlab.net.base64decode`، `matlab.net.base64encode`، `binpack`، `blackscholes`، `bode`، `bondprice`، `busdate`
`busday`، `butter2`، `canoncorr`، `care`، `centrality`، `cheby1`، `clsp`، `conncomp`
`cfprice`، `cfyield`، `conv2`، `convhull`، `crc32`، `cronnext`، `csaps`، `csvsummary`، `dare`، `deabcc`
`deaccr`، `delaunay`، `discrate`، `discretize`، `dlyap`، `doe2k`، `echelon`، `filehash`، `flowshopcds`
`flowshopneh`، `forecastsel`، `freqz2`، `fspecial`، `gallery`، `garch`، `garchfc`، `garchforecast`
`gauss2d`، `geodest`، `geodist`، `glmfit2`، `graphcolor`، `groupsummary`، `hadamard`، `hess`
`hmmdecode`، `hmmtrain`، `hmmviterbi`، `hotelling`، `hungarian2`، `matchpairs`، `ilu`، `imgradient`، `impulse`
`imresize`، `imrotate`، `inspopt`، `integral2d`، `irr`، `isbusday`، `jsonpath`، `kmcurve`
`kmeans2`، `knap01`، `kstest`، `kstest2`، `levenshtein`، `logrank`، `lpsens`، `lqr`
`lscov`، `lsim`، `lyap`، `magic`، `margin`، `maxflow2`، `mcint`، `md5`
`minspantree`، `mstkruskal`، `multiobj`، `neareststr`، `nlinfit`، `nlpredci`، `nlparci`، `npv`، `nyquist`
`otsuthresh`، `pagerank`، `particlefilter`، `pascal`، `pca2`، `place`، `polyarea`، `polycentroid`، `polyxpoly`، `rectint`
`area`، `centroid`، `perimeter`، `polycompanion`، `polycontains`، `polyfromroots`، `polyintersect`، `polyperimeter`، `polyroots`، `polyshape`، `polyunion`
`portopt`، `prdisc`، `prioqueue`، `projectcrash`، `pwelch2`، `queuenet2`، `rcpspsched`، `relblock`، `riskvar`
`robustfit`، `rsf2csf`، `rsm`، `rtsmooth`، `schedpm`، `schur`، `seasinv`، `semvercmp`
`semverparse`، `semvervalid`، `setcover`، `sha1`، `sha256`، `shortestpath`، `silhouette`، `simopt`
`sixsigma`، `snratio`، `spcrule`، `spectrogram2`، `spsolve`، `stepinfo`، `stepwise`، `stepwisefit`، `stepwiselm`، `struct2xml`
`sunpos`، `svdimg`، `taguchi`، `taguchieffects`، `tar`، `textstats`، `tf`، `timer`
`timerdelete`، `timerrun`، `timerstart`، `timerstatus`، `timerstop`، `tobit`، `toolboxinfo`، `toposort`
`tsp2opt`، `unitconv`، `untar`، `unzip`، `urldecode`، `urlencode`، `voronoi`، `voronoin`
`vrpsavings`، `vrptw`، `wavedec`، `waverec`، `webfetch`، `webpost`، `xcorr`، `xirr`
`xml2struct`، `yamlread`، `yamlwrite`، `zip`، `csf2rsf`، `planerot`، `qrdelete`، `qrinsert`، `polyvalm`، `convmtx`

### افزونه‌های کمپین دوم (فازهای ۲۷۱ تا ۳۷۰)

`adapthisteq`، `adtest`، `articulationpoints`، `assemblyline`، `astarpath`، `bandwidth`، `biconnectedcomponents`، `bicubicresize`
`bintprog`، `blsdelta`، `blsgamma`، `blsprice`، `blsrho`، `blstheta`، `blsvega`، `boruvka`
`bridges`، `busdaycount`، `buttord`، `bwconncomp`، `bwlabel`، `c2d`، `cheb1ord`، `cholupdate`
`circumcenter`، `clusterGMM`، `compan`، `condeig`، `confusionmat`، `convhulln`، `coxph`، `cpsd`
`crossval`، `ctrb`، `cvTest`، `cvTraining`، `cvpartition`، `d2c`، `daglongestpath`، `damp`
`dbscan`، `dcgain`، `deasbm`، `decomposition`، `decimate`، `delaunayTriangulation`، `delayinspect`، `disjointPaths`، `distancecorr`
`dlqr`، `edge`، `ellip`، `ellipord`، `emsrb`، `envelope`، `eomdate`، `estim`
`extractAfter`، `extractBefore`، `extractBetween`، `facilityloc`، `fairshare`، `fitcdiscr`، `fitcensemble`، `fitcgp`
`fitcnb`، `fitcsvm`، `fitgmdist`، `fitnet`، `fitrlinear`، `fitrtree`، `flowshopexact`، `floydwarshall`
`fminimax`، `fminunc`، `gevfit`، `gjrgarch`، `gmmfit`، `gomoryHu`، `gram`، `groupcounts`
`gsvd`، `gunzip`، `gzip`، `hankel`، `harmonicCentrality`، `hdbscan`، `hilbert`، `histcounts2`
`histeq`، `hits`، `hmac`، `ichol`، `imadjust`، `imgaussfilt`، `imhist`، `impvol`
`imsharpen`، `inconvexhull`، `initial`، `innerjoin`، `inpolygon`، `insertAfter`، `insertBefore`، `invfreqz`
`isIllConditioned`، `isdag`، `isstable`، `jbtest`، `kalmanfilter`، `kalmd`، `kaplanmeier`، `katzCentrality`، `kernelpca`
`kshortestpaths`، `lanczosresize`، `lassoglm`، `levinson`، `lpc`، `lqg`، `lsqr`، `maxsharpe`
`maxspantree`، `mcusum`، `medfilt2`، `metropolis`، `mfcc`، `minboundcircle`، `minvar`، `mirr`
`mnrfit`، `mnrval`، `mscohere`، `mvaclosed`، `nichols`، `null`، `obsv`، `ordeig`، `ordschur`، `orth`، `outerjoin`
`pad`، `paretofront`، `partialcorr`، `partialcorri`، `particleswarm`، `patternsearch`، `payback`، `pbkdf2`، `pdfGMM`
`perfcurve`، `pidtune`، `pivot`، `pointLocation`، `polyeig`، `posterior`، `posteriorGMM`، `predictDiscr`، `predictEnsemble`
`predictGP`، `predictNB`، `predictNet`، `predictRTree`، `predictSVM`، `preemptqueue`، `pyulear`، `pzmap`
`qrupdate`، `quadgk`، `qz`، `rcond`، `reachability`، `redundalloc`، `regionprops`، `reverse`، `riskparity`، `rlocus`
`robustdesign`، `secondmst`، `sha512`، `sosfilt`، `spectralcluster`، `step`، `stft`، `stoerWagner`
`subspace`، `symrcm`، `sysbandwidth`، `toeplitz`، `triangulatePolygon`، `tsne`، `upfirdn`، `vander`
`varmodel`، `voronoiDiagram`، `vrpcw`، `wagnerwhitin`، `xcov`، `xnpv`، `yearfrac`
`digitsPattern`، `lettersPattern`، `whitespacePattern`، `alphanumericsPattern`، `wildcardPattern`، `characterListPattern`، `asManyOfPattern`، `optionalPattern`، `lookAheadBoundary`، `lookBehindBoundary`، `textBoundary`، `lineBoundary`، `regexpPattern`، `caseSensitivePattern`، `caseInsensitivePattern`، `textwrap`، `unicode2native`، `native2unicode`
`mpoles`
`tick2ret`، `ret2tick`، `ewstats`، `inforatio`، `lpm`، `elpm`، `portalpha`، `cur2frac`، `frac2cur`، `cur2str`، `dec2thirtytwo`، `thirtytwo2dec`، `todecimal`، `toquoted`، `cfdatesq`، `tmfactor`، `cfbyzero`، `cfspread`، `emaxdrawdown`

### افزونه‌های کمپین سوم (فازهای ۳۷۱ تا ۴۷۰)

`abc`، `adaptivecontrol`، `adftest`، `airportsim`، `archtest`، `backstepping`، `basinhopping`، `bat`
`bayesfactor`، `bayeslinreg`، `bayeslogreg`، `boundarylayer`، `burgers`، `bvpcoll`، `callcenter`، `changepoint`
`cmaes`، `cuckoo`، `dcc`، `ddesd`، `delaydde`، `desim`، `differentialevolution`، `dirichletprocess`
`distillation`، `dualannealing`، `egarch`، `epidemicsim`، `eventtriggered`، `factorysim`، `faulttolerant`، `fdmlaplace`
`fem1d`، `fem2d`، `firefly`، `fracode`، `fuzzycontrol`، `gain_scheduling`، `gibbs`، `gpReg`
`grasp`، `greywolf`، `harmonysearch`، `heat2d`، `heatexchanger`، `hinfsyn`، `hmc`، `hospitalsim`
`hwforecast`، `internalmodel`، `inventorysim`، `johansen`، `kalmansmoother`، `kpsstest`، `lmi`، `maintsim`
`mpc`، `musyn`، `neuralcontrol`، `nsga2`، `nuts`، `ode15i`، `ode45ev`، `odebdf`
`orbit`، `particlefilter2`، `pdepe2`، `pipeflow`، `ports_sim`، `postpred`، `productionsim`، `prophetlike`
`pumpcurve`، `reactorcstr`، `repetitivecontrol`، `rosenbrock23`، `sde`، `servicesim`، `shgo`، `simopt2`
`slice`، `slidingmode`، `smc`، `smithpredictor`، `spectralgranger`، `spectralmethod`، `statespace`، `stiffchem`
`structuralts`، `supplychainsim`، `tabusearch`، `tgarch`، `theta`، `trafficsim`، `vb`، `vecm`
`vns`، `warehoussim`، `wave1d`، `waveletdenoise`، `whale`

### افزونه‌های کمپین چهارم (فازهای ۴۷۱ تا ۵۷۰)

`acceleratedlife`، `acceptsampling`، `activitycost`، `aggregateplan`، `ahp2`، `airlinesched`، `aps`، `auction`
`bargaining`، `base_stock`، `batchsched`، `benefitcost`، `blockingflow`، `bom2`، `breakeven`، `burnin`
`capability2`، `coldchain`، `consignment`، `costaccounting`، `coursetimetabling`، `crossdock`، `crp2`، `cusum2`
`decisiontree`، `demandforecast`، `depreciation`، `doe_full`، `dropship`، `electre`، `ergonomics`، `ewma2`
`examtimetabling`، `facilitylayout`، `faulttree`، `fluidqueue`، `fmea2`، `gametheory`، `greenlogistics`، `heavytailed`
`hubspoke`، `humanerror`، `irr2`، `jobcost`، `jobshop2`، `kanban`، `leanflow`، `lighting`
`linebalance2`، `lossnetwork`، `maintenancewindow`، `markovreliability`، `materialhandling`، `milk_run`، `mixturedesign`، `mpnewsvendor`
`mrp2`، `msastudy`، `noiseexposure`، `nowait`، `npv2`، `nurserostering`، `oc_curve`، `oee`
`openshop`، `parallelmachine`، `perishable`، `phm2`، `polling`، `posture`، `procurement`، `promethee`
`qfd`، `queueingexact`، `reentrant`، `replacement`، `retrial`، `returns`، `robustparam`، `routings`
`rqpolicy`، `rsm2`، `safetyrisk`، `singlemachine`، `sixsigma2`، `smed`، `spareparts`، `spccharts`
`splitplot`، `sportssched`، `tandemqueue`، `timestudy`، `topsis`، `vacationqueue`، `valueengineering`، `vendor_managed`
`vikor`، `warranty`، `weibullfit`، `work_sampling`، `workforce`

### افزونه‌های کمپین پنجم (فازهای ۵۷۱ تا ۶۷۰)

`addCause`، `aes`، `assertEqual`، `audioio`، `benchmark`، `blockchain`، `boxplot`، `breakpointList`
`calconvert`، `callGraph`، `callStackInfo`، `categorical2`، `cellstr2`، `classGraph`، `classInfo`، `clearAllMemoizedCaches`
`clearGlobals`، `clearListeners`، `clearPersistent`، `climateidx`، `closureInfo`، `codegenInfo`، `composeFunction`، `contourdata`
`counterCall`، `database`، `datetime2`، `debugInfo`، `deepCopy`، `diffiehellman`، `digitalsign`، `discretize2`
`duration2`، `ecc`، `enumFromName`، `enumFromOrdinal`، `enumFromValue`، `enumInfo`، `enumMember`، `enumNames`
`enumOrdinal`، `enumValues`، `errorInfo`، `events`، `excelio`، `exceptionChain`، `feval`، `fillmissing`
`flipFunction`، `func2str`، `functionCoverage`، `functions`، `generateC`، `getGlobal`، `getPersistent`، `getReport`
`findgroups`، `gispoints`، `globalVars`، `grouptransform`، `groupsummary2`، `handleId`، `hashchain`، `hdf5`، `heatmapdata`، `histogram2`
`homomorphic`، `hotspots`، `imageio`، `importList`، `isClosure`، `isGlobal`، `isHandleClass`، `isenum`
`jsonencode2`، `jwt`، `languagedetect`، `listenerCount`، `listeners`، `makeCounter`، `mapproj`، `matfile`
`memoize`، `memoizeInfo`، `memoizedCall`، `merkle`، `metaClass`، `metaEvent`، `metaMethod`، `metaProperty`
`methodInfo`، `mustBeA`، `mustBeFinite`، `mustBeGreaterThan`، `mustBeGreaterThanOrEqual`، `mustBeInRange`، `mustBeInteger`، `mustBeLessThan`
`mustBeLessThanOrEqual`، `mustBeMember`، `mustBeNegative`، `mustBeNonNan`، `mustBeNonempty`، `mustBeNonmissing`، `mustBeNonnegative`، `mustBeNonpositive`
`mustBeNonzero`، `mustBeNumeric`، `mustBeNumericOrLogical`، `mustBePositive`، `mustBeReal`، `mustBeScalarOrEmpty`، `mustBeText`، `mustBeTextScalar`
`mustBeVector`، `narginchk`، `nargoutchk`، `ner`، `normalize`، `objectGraph`، `packageList`، `packageMembers`
`packageOf`، `parallelcoords`، `parquet`، `partialApply`، `passwordhash`، `persistentInfo`، `persistentVars`، `pivot_table`
`planetpos`، `plotdata`، `polarplot`، `pos_tagger`، `profileReport`، `propertyInfo`، `propertyTest`، `qualifiedName`
`quiverdata`، `radarplot`، `readability`، `readmatrix2`، `readtable2`، `regex2`، `resolveName`، `revgeocode`
`rmmissing`، `roadroute`، `rsa`، `sameHandle`، `sankey`، `scsrunoff`، `seisstats`، `sentiment`
`setGlobal`، `setListenersEnabled`، `setPersistent`، `setSharedVariable`، `shamir`، `sharedVariables`، `spellcheck`، `stemmer`، `splitapply`
`str2func`، `streamplot`، `stringarray`، `stringdist`، `structfun2`، `summarizer`، `superclasses`، `surfacedata`
`synchronize`، `tablejoin`، `ternaryplot`، `testReport`، `textclass`، `tfidf`، `throwAsCaller`، `timetable2`
`tls_handshake`، `tokenize`، `topicmodel`، `totp`، `traceCalls`، `treemap`، `tryCatch`، `validateattributes`
`verifyClass`، `verifyEmpty`، `verifyEqual`، `verifyError`، `verifyFalse`، `verifyGreaterThan`، `verifyGreaterThanOrEqualTo`، `verifyLength`
`verifyLessThan`، `verifyLessThanOrEqualTo`، `verifyNotEmpty`، `verifySize`، `verifySubstring`، `verifyTrue`، `videoio`، `violinplot`
`webapi`، `word2vec`، `writetable2`، `wxindices`، `xmlread2`، `yaml2`، `zeroknowledge`


## نمایهٔ توابع کمپین ششم (۶۷۱ تا ۷۷۰)

`actorcritic`، `anomaly2`، `attention2`، `audioclass`، `autoencoder`، `automl`، `bandit`، `bayesopt`، `optimizableVariable`، `spacing`، `celldisp`، `cellplot`، `beamforming`، `bertlike`، `bloomfilter`، `btree`، `cachepolicy`، `chirplet`، `cnn`، `compressed_sensing`، `consistenthash`، `countmin`، `crdt`، `dictionarylearn`، `diffusion`، `dqn`، `drone`، `echo_cancel`، `emd`، `entanglement`، `errorcorrection`، `facerecog`، `featureeng`، `formation`، `fractionalft`، `gait`، `gptlike`، `graphsignal`، `graspplan`، `grover`، `gru`، `hammingcode`، `hilbert2`، `humanoid`، `hyperloglog`، `hyperparam`، `imbalanced`، `inversekin`، `kalmanrobot`، `kinematics`، `lsm`، `lstm`، `mapreduce`، `matrixfactor`، `mcts`، `motionplan`، `musicgen`، `nmf`، `noisereduce`، `objecttrack`، `opticalflow`، `pathplan`، `paxos`، `pidrobot`، `pointcloud`، `policygradient`، `ppo`، `qaoa`، `qft`، `qlearning`، `quantumgate`، `raft`، `recommender`، `reedsolomon`، `resnet`، `rnn`، `robustpca`، `sketching`، `slam`، `slamrobot`، `softrobot`، `sonar`، `spark_like`، `sparsecoding`، `speakerid`، `speechrecog`، `stereovision`، `streamproc`، `synchrosqueeze`، `teleop`، `teleportation`، `tensordecomp`، `transformer`، `unet`، `vae`، `vectorclock`، `vmd`، `vqe`، `wavelet2`، `yololike`

`gan`، `ica`، `radar`، `shor`، `swarm`


## نمایهٔ توابع کمپین هفتم (۷۷۱ تا ۸۷۰)

`accessibility`، `adjustedwinner`، `alonsoland`، `apt`، `ardl`، `asianopt`، `auctionformats`، `barrieropt`، `batteryarbitrage`، `bedqueue`، `berthcap`، `binomopt`، `binpack2`، `bkfilter`، `bondduration`، `bracket`، `capm`، `carbonfootprint`، `chessengine`، `cir`، `congestionprice`، `dcopf`، `degreedays`، `did`، `doseresponse`، `draftopt`، `economicdispatch`، `efffrontier`، `elorating`، `emissionstrading`، `englegranger`، `envyfree`، `farrington`، `freightmode`، `frequencyresponse`، `garch11`، `gaussplume`، `glicko2`، `gmm`، `grangercausality`، `greeks`، `hardycross`، `heckman`، `hpfilter`، `hydroreservoir`، `impliedvol`، `inequality`، `iv2sls`، `jointcost`، `knapsackmd`، `lca`، `leaguetable`، `leontief`، `lifetable`، `logit`، `logitroute`، `lwrflow`، `markovcea`، `maze`، `mcoption`، `mertoncredit`، `metaanalysis`، `minimaxregret`، `mixednash`، `multiknapsack`، `nelsonsiegel`، `nowcast`، `panel`، `parkingqueue`، `phillipscurve`، `pk1comp`، `pk2comp`، `plusminus`، `poissongoals`، `pokerequity`، `powerflow`، `probit`، `puzzle15`، `qalyicer`، `r0est`، `rbc`، `rdd`، `renewableforecast`، `rocdiag`، `roundrobin`، `runwaycap`، `seirsim`، `shapleyvalue`، `sirsim`، `solarpv`، `solow`، `stablematching`، `sudoku`، `synthcontrol`، `taxishare`، `taylorrule`، `tdshortest`، `tobithet`، `transitfreq`، `trialpower`، `tripgravity`، `trueskill`، `tsp3opt`، `unitcommitment`، `vaccinopt`، `varcvar`، `varselect`، `vasicek`، `voting`، `vrpgensavings`، `wastewater`، `webstersignal`، `windturbine`


## نمایهٔ توابع کمپین هشتم (۸۷۱ تا ۹۷۰)

`abac`، `abstractinterp`، `actormodel`، `apistability`، `asyncfutures`، `auditchain`، `automemo`، `automemoClear`، `automemoInfo`، `balloon`، `benchPrecise`، `blockmatmul`، `bottleneck`، `boundarygen`، `bplustree`، `branchcov`، `bytecodevm`، `capsec`، `changeloggen`، `chaostest`، `chunkmap`، `circuitbreaker`، `constfold`، `contractcheck`، `covfuzz`، `cspchannel`، `ctlcheck`، `cuckoohash`، `dataflow`، `deadcode`، `deprecations`، `dfaminimize`، `difftest`، `doccoverage`، `doclint`، `elgamal`، `enreference`، `errcatalog`، `examplegallery`، `exprjit`، `fenwick2d`، `fenwicktree`، `fibonacciheap`، `fuzzyhelp`، `gengc`، `goldenmaster`، `hindleymilner`، `inlineopt`، `insnsched`، `installscriptgen`، `invinfer`، `jwtrs256`، `lazyEval`، `lazyOp`، `lazyarray`، `lexgen`، `loadtest`، `lockfreequeue`، `loopfusion`، `lrparse`، `markandsweep`، `matlabcompat`، `mempool`، `memprofile`، `migrationlint`، `muttest`، `pairingheap`، `parallelreduce`، `parallelsort`، `parsercomb`، `persistentunionfind`، `persistentvector`، `pipelineproc`، `prattparse`، `processpoolmap`، `propcheck`، `pubsubbroker`، `quotientfilter`، `radixtree`، `rbac`، `regalloc`، `releasechecklist`، `retrybackoff`، `robinhoodhash`، `ropestring`، `rwlockfair`، `sandbox`، `satsolve`، `segtree`، `skiplist`، `smt`، `snaptest`، `ssabuild`، `suffixarray`، `symexec`، `tailcall`، `thompsonregex`، `threadpoolmap`، `tokenbucket`، `versionbump`، `vmap`، `vss`، `wheelbuild`، `workstealing`، `zkor`


## نمایهٔ توابع کمپین نهم (۹۷۱ تا ۱۰۰۰)

`alphagate`، `bigmatstress`، `codesecurityscan`، `compatcorpus`، `contribguidegen`، `ctrlscriptsuite`، `dependencyaudit`، `doctorcheck`، `entrypointgen`، `errhelpaudit`، `finalsmokesuite`، `iescriptsuite`، `knownlimitsgen`، `licenseaudit`، `memregress`، `oneclickinstall`، `orscriptsuite`، `perfregress`، `portablezip`، `pypimetacheck`، `releasecertificate`، `releasemanifest`، `releasenotesgen`، `roadmapgen`، `sdistbuild`، `selftestcmd`، `startuptime`، `statscriptsuite`، `uninstallplan`، `updatecheck`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۲۴۵–۲۴۶)

`rows2vars`، `pidstd`، `piddata`، `pidstddata`، `hasdelay`، `totaldelay`، `hankelsv`، `get`، `set`، `ss2ss`، `dss`

## نمایهٔ توابع برنامهٔ دوم (گام ۲۴۹)

`isweekend`، `quarter`، `week`، `timeofday`، `ymd`، `hms`، `today`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۲۵۳–۲۵۴)

`isnat`، `isdst`، `tzoffset`، `posixtime`، `juliandate`، `convertTo`، `calendar`، `graph`، `digraph`، `distances`، `nearest`، `degree`، `indegree`، `outdegree`، `neighbors`، `successors`، `predecessors`، `bfsearch`، `dfsearch`، `numnodes`، `numedges`، `adjacency`، `incidence`، `laplacian`، `subgraph`، `condensation`، `allpaths`، `mincut`، `cyclebasis`، `isisomorphic`، `addedge`، `rmedge`، `addnode`، `rmnode`، `findedge`، `inedges`، `outedges`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۲۵۷–۲۵۸)

`mustBeUnderlyingType`، `mustBeNonzeroLengthText`، `mustBeFile`، `mustBeFolder`، `validatestring`، `checkerboard`، `mean2`، `std2`، `corr2`، `ssim`، `bwhitmiss`، `poly2mask`، `rgb2lin`، `lin2rgb`، `ind2ind`، `graydiffweight`، `normxcorr2`

## نمایهٔ توابع برنامهٔ دوم (گام ۲۶۲)

`symbfact`، `treelayout`، `unmesh`

## نمایهٔ توابع برنامهٔ دوم (گام ۲۶۶)

`boundary`، `boundingbox`، `isinterior`، `numregions`، `numholes`، `numboundaries`، `numsides`، `holes`، `ishole`، `rmholes`، `regions`، `addboundary`، `rmboundary`، `rotate`، `scale`، `translate`، `nearestvertex`، `issimplified`، `nsidedpoly`، `incenter`، `freeBoundary`، `delaunayn`، `tsearchn`، `dsearchn`

## نمایهٔ توابع برنامهٔ دوم (گام ۳۱۸)

`fitnlm`، `mvregress`، `plsregress`، `mvregresslike`، `coefCI`، `coefTest`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۳۲۱–۳۲۲)

`statset`، `statget`، `fftfilt`، `interp`، `intfilt`، `filtic`، `dst`، `idst`، `parzenwin`، `taylorwin`

## نمایهٔ توابع برنامهٔ دوم (گام ۳۲۶)

`imsplit`، `convmtx2`، `integralImage3`، `medfilt3`، `imadjustn`، `imboxfilt3`، `imgaussfilt3`، `imgradient3`، `imgradientxyz`، `imref3d`، `getheight`، `ordfiltn`، `intlut`، `impixel`

## نمایهٔ توابع برنامهٔ دوم (گام ۳۳۰)

`filt`، `getGainCrossover`، `rss`، `drss`، `prescale`، `normcov`، `c2dOptions`، `stepDataOptions`، `impulseDataOptions`

## نمایهٔ توابع برنامهٔ دوم (گام ۳۳۴)

`triangulation`، `alphaShape`، `barycentricToCartesian`، `cartesianToBarycentric`، `edgeAttachments`، `vertexAttachments`، `edges`، `featureEdges`، `faceNormal`، `vertexNormal`، `isInterior`، `boundaryFacets`، `convexHull`، `criticalAlpha`، `alphaSpectrum`، `nearestNeighbor`، `subtract`، `overlaps`، `polybool`، `polybuffer`، `poly2ccw`، `poly2cw`، `ispolycw`، `reducem`، `interpm`، `numRegions`، `numHoles`، `inShape`، `alphaTriangulation`، `boundaryshape`، `turningdist`، `sortboundaries`، `rmslivers`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۳۳۷ و ۳۳۸)

`isConstrained`، `findnode`، `ismultigraph`، `reordernodes`، `flipedge`، `simplify`، `shortestpathtree`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۳۴۱ و ۳۴۲)

`cdf`، `chi2rnd`، `geofit`، `gplike`، `icdf`، `isomorphism`، `logisticcdf`، `logisticfit`، `logisticinv`، `logisticlike`، `logisticpdf`، `logisticrnd`، `logisticstat`، `mnstat`، `nakagamicdf`، `nakagamifit`، `nakagamiinv`، `nakagamilike`، `nakagamipdf`، `nakagamirnd`، `nakagamistat`، `pdf`، `random`، `ricecdf`، `ricefit`، `riceinv`، `ricelike`، `ricepdf`، `ricernd`، `ricestat`، `tlocationscalecdf`، `tlocationscalefit`، `tlocationscaleinv`، `tlocationscalelike`، `tlocationscalepdf`، `tlocationscalernd`، `tlocationscalestat`

## نمایهٔ توابع برنامهٔ دوم (گام ۳۶۶)

`strvcat`، `formattedDisplayText`، `evalc`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۰۵ و ۴۰۶)

`gca`، `axes`، `theme`، `fliplightness`، `delsq`، `numgrid`، `dissect`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۱۰)
`trimf`، `trapmf`، `gaussmf`، `gauss2mf`، `gbellmf`، `sigmf`، `dsigmf`، `psigmf`، `pimf`، `smf`، `zmf`، `mamfis`، `sugfis`، `addInput`، `addOutput`، `addMF`، `addRule`، `rmInput`، `rmOutput`، `rmMF`، `rmRule`، `addvar`، `addmf`، `addrule`، `evalfis`، `evalmf`، `defuzz`، `showrule`، `showfis`، `getfis`، `setfis`، `plotmf`، `gensurf`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۱۴)
`wrcoef`، `upcoef`، `detcoef`، `appcoef`، `wfiltinfo`، `dwtmode`، `wmaxlev`، `dyaddown`، `dyadup`، `wextend`، `wthresh`، `wthrmngr`، `ddencmp`، `wden`، `wpdec`، `dwt2`، `idwt2`، `wavedec2`، `waverec2`، `appcoef2`، `detcoef2`، `wrcoef2`، `upcoef2`، `wcodemat`، `wavefun`، `orthfilt`، `qmf`، `wenergy`، `wenergy2`، `wentropy`، `thselect`، `wdencmp`، `modwt`، `imodwt`، `modwtmra`، `wpcoef`، `wprcoef`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۱۳)
`mamfistype2`، `fcm`، `subclust`، `genfisOptions`، `genfis`، `anfisOptions`، `anfis`، `writefis`، `readfis`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۱۷)
`biorfilt`، `wbmpen`، `wdcbm`، `cwt`، `icwt`، `wavemngr`، `wnoise`، `wdenoise`، `dwtfilterbank`، `cwtfilterbank`، `wpsplt`، `wpjoin`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۱۸)
`bin2gray`، `gray2bin`، `rectpulse`، `intdump`، `rcosdesign`، `gaussdesign`، `oct2poly`، `hex2poly`، `vec2mat`، `algintrlv`، `algdeintrlv`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۲۲)
`convang`، `convvel`، `convacc`، `convlength`، `convmass`، `convforce`، `convtemp`، `convpres`، `convdensity`، `convangvel`، `convangacc`، `atmosisa`، `atmoscira`، `gravitywgs84`، `machnumber`، `airspeed`، `dcm2angle`، `angle2dcm`، `quatmultiply`، `quatinv`، `quatconj`، `quatnorm`، `quatnormalize`، `quatrotate`، `quat2dcm`، `dcm2quat`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۲۶)
`distance`، `azimuth`، `reckon`، `antipode`، `referenceEllipsoid`، `wgs84Ellipsoid`، `referenceSphere`، `geoidheight`، `egm96geoid`، `deg2km`، `km2deg`، `deg2nm`، `nm2deg`، `deg2sm`، `sm2deg`، `rad2km`، `km2rad`، `rad2nm`، `nm2rad`، `rad2sm`، `sm2rad`، `km2nm`، `nm2km`، `km2sm`، `sm2km`، `nm2sm`، `sm2nm`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۳۰)
`s2abcd`، `s2h`، `s2s`، `s2t`، `s2y`، `s2z`، `abcd2s`، `abcd2h`، `abcd2y`، `abcd2z`، `z2abcd`، `z2h`، `z2s`، `z2y`، `y2abcd`، `y2s`، `y2z`، `y2h`، `h2g`، `h2s`، `h2y`، `h2z`، `h2abcd`، `g2h`، `t2s`، `cascadesparams`، `deembedsparams`، `snp2smp`، `s2sdd`، `s2scd`، `s2sdc`، `s2scc`، `s2smm`، `smm2s`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۳۳ و ۴۳۴)
`sparameters`، `yparameters`، `zparameters`، `abcdparameters`، `hparameters`، `gparameters`، `tparameters`، `rfparam`، `gammain`، `gammaout`، `gammams`، `gammaml`، `powergain`، `stabilityk`، `stabilitymu`، `eul2rotm`، `rotm2eul`، `axang2rotm`، `rotm2axang`، `quat2rotm`، `rotm2quat`، `eul2quat`، `quat2eul`، `axang2quat`، `quat2axang`، `trvec2tform`، `tform2trvec`، `rotm2tform`، `tform2rotm`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۳۷ و ۴۳۸)
`axang2tform`، `eul2tform`، `quat2tform`، `tform2axang`، `tform2quat`، `tform2eul`، `rotx`، `roty`، `rotz`، `quaternion`، `se3`، `so3`، `compact`، `parts`، `euler`، `eulerd`، `rotmat`، `rotvec`، `rotvecd`، `rotm`، `quat`، `eul`، `axang`، `trvec`، `tform`، `xyzquat`، `iddata`، `idpoly`، `arx`، `armax`، `oe`، `bj`، `iv4`، `ar`، `cra`، `spa`، `etfe`، `pe`، `resid`، `compare`، `forecast`، `delayest`، `arxstruc`، `selstruc`، `struc`، `idfilt`، `misdata`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۴۱ و ۴۴۲)
`n4sid`، `ssest`، `tfest`، `procest`، `pem`، `polyest`، `idinput`، `impulseest`، `spafdr`، `ivx`، `ivar`، `getpvec`، `setpvec`، `idss`، `idtf`، `idfrd`، `blsimpv`، `blslambda`، `binprice`، `bnddurp`، `bnddury`، `bndconvp`، `bndconvy`، `cfdur`، `cfconv`، `cfport`، `tbillprice`، `tbillyield`، `tbillrepo`، `tbillval01`، `tbilldisc2yield`، `tbillyield2disc`، `disc2rate`، `rate2disc`، `cpncount`، `cpndaten`، `cpndatep`، `cpndatenq`، `cpndatepq`، `cpndaysn`، `cpndaysp`، `cpnpersz`، `daysdif`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۴۵ و ۴۴۶)
`blkprice`، `blkimpv`، `cfplot`، `lbusdate`، `fbusdate`، `wrkdydif`، `fit`، `fittype`، `fitoptions`، `prepareCurveData`، `prepareSurfaceData`، `excludedata`، `coeffvalues`، `coeffnames`، `formula`، `confint`، `predint`، `differentiate`، `integrate`، `argnames`، `category`، `numcoeffs`، `islinear`، `setoptions`، `probnames`، `probvalues`، `indepnames`، `dependnames`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۴۹ و ۴۵۰)
`cfit`، `sfit`، `numargs`، `melSpectrogram`، `pitch`، `harmonicRatio`، `spectralCentroid`، `spectralCrest`، `spectralDecrease`، `spectralEntropy`، `spectralFlatness`، `spectralFlux`، `spectralKurtosis`، `spectralRolloffPoint`، `spectralSkewness`، `spectralSlope`، `spectralSpread`، `zerocrossrate`، `audioFeatureExtractor`، `info`، `setExtractorParameters`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۵۳ و ۴۵۴)
`gtcc`، `audioDelta`، `designAuditoryFilterBank`، `aa2int`، `aa2nt`، `dna2rna`، `rna2dna`، `int2aa`، `int2nt`، `nt2aa`، `nt2int`، `seqcomplement`، `seqrcomplement`، `seqreverse`، `aacount`، `basecount`، `codoncount`، `dimercount`، `nmercount`، `codonbias`، `cpgisland`، `seqwordcount`، `aminolookup`، `baselookup`، `geneticcode`، `revgeneticcode`، `atomiccomp`، `molweight`، `isoelectric`، `nwalign`، `swalign`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۵۷)
`oligoprop`، `ntdensity`، `blosum`، `dayhoff`، `gonnet`، `nuc44`، `pam`، `localalign`، `seqconsensus`، `seqprofile`، `palindromes`، `restrict`، `cleave`، `cleavelookup`، `randseq`، `seq2regexp`، `seqmatch`، `seqshoworfs`، `proteinplot`، `isotopicdist`، `seqlogo`، `seqdisp`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۵۸)
`tokenizedDocument`، `bagOfWords`، `bagOfNgrams`، `addDocument`، `removeDocument`، `removeInfrequentWords`، `removeInfrequentNgrams`، `removeNgrams`، `removeEmptyDocuments`، `removeWords`، `removeShortWords`، `removeLongWords`، `removeStopWords`، `stopWords`، `normalizeWords`، `erasePunctuation`، `eraseTags`، `eraseURLs`، `decodeHTMLEntities`، `topkwords`، `topkngrams`، `cosineSimilarity`، `bm25Similarity`، `editDistance`، `joinWords`، `doc2cell`، `doclength`، `containsWords`، `containsNgrams`، `tokenDetails`، `replaceWords`، `splitSentences`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۶۱)
`context`، `docfun`، `correctSpelling`، `addSentenceDetails`، `addTypeDetails`، `addPartOfSpeechDetails`، `addEntityDetails`، `addLemmaDetails`، `addLanguageDetails`، `abbreviations`، `topLevelDomains`، `corpusLanguage`، `bleuEvaluationScore`، `rougeEvaluationScore`، `rakeKeywords`، `extractSummary`، `textrankScores`، `ldaModel`، `fitlda`، `fitlsa`، `trainWordEmbedding`، `readWordEmbedding`، `wordEmbedding`، `extractFileText`، `htmlTree`، `wordcloud`، `textscatter`، `editDistanceSearcher`، `replaceNgrams`، `wordCloudCounts`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۶۲)
`constvel`، `constveljac`، `cvmeas`، `cvmeasjac`، `constacc`، `constaccjac`، `cameas`، `cameasjac`، `constturn`، `constturnjac`، `ctmeas`، `ctmeasjac`، `trackingKF`، `trackingEKF`، `trackingUKF`، `trackingCKF`، `correct`، `likelihood`، `residual`، `objectDetection`، `initcvkf`، `initcakf`، `initcvekf`، `initcaekf`، `initctekf`، `initcvukf`، `initcaukf`، `initctukf`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۶۵ و ۴۶۶)
`pointCloud`، `pcdownsample`، `pcdenoise`، `pcnormals`، `pcfitplane`، `pcfitsphere`، `pcfitcylinder`، `pcsegdist`، `pcmerge`، `pctransform`، `rigidtform3d`، `affinetform3d`، `pcwrite`، `pcread`، `removeInvalidPoints`، `findPointsInROI`، `select`، `singer`، `singerjac`، `singermeas`، `singermeasjac`، `ctrv`، `ctrvjac`، `ctrvmeas`، `ctrvmeasjac`، `trackingABF`، `trackingGSF`، `trackingPF`، `trackingIMM`، `trackingMSCEKF`، `initcvabf`، `initcaabf`، `objectTrack`، `multiObjectTracker`، `trackerGNN`، `trackerJPDA`، `trackerTOMHT`، `trackerPHD`، `ahrsfilter`، `imufilter`، `insfilter`، `insfilterMARG`، `insfilterAsync`، `ecompass`، `accelcal`، `magcal`، `correctjpda`، `smooth`، `retrodict`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۶۹ و ۴۷۰)
`lidarParameters`، `pcorganize`، `pcshow`، `pcregistericp`، `pcregisterndt`، `pcregistercpd`، `pc2scan`، `lidarScan`، `pcfitcuboid`، `segmentGroundFromLidarData`، `pccat`، `pcalign`، `pcmedian`، `pcbin`، `blockedPointCloud`، `getblock`، `range2time`، `time2range`، `bw2range`، `dop2speed`، `speed2dop`، `radareqsnr`، `radareqrng`، `radareqpow`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۴۷۳ و ۴۷۴)
`bw2rangeres`، `rangeres2bw`، `freq2wavelen`، `wavelen2freq`، `physconst`، `range2beat`، `beat2range`، `radialspeed`، `rcssphere`، `rcsdisc`، `rcscylinder`، `rcstruncone`، `bboxOverlapRatio`، `bbox2points`، `bboxresize`، `bboxcrop`، `selectStrongestBbox`، `selectStrongestBboxMulticlass`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۷۷)
`bboxerase`، `bboxwarp`، `balanceBoxLabels`، `estimateAnchorBoxes`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۷۸)
`geodetic2ecef`، `ecef2geodetic`، `geodetic2enu`، `enu2geodetic`، `geodetic2ned`، `ned2geodetic`، `geodetic2aer`، `aer2geodetic`، `ecef2enu`، `enu2ecef`، `ecef2ned`، `ned2ecef`، `ecef2aer`، `aer2ecef`، `aer2enu`، `enu2aer`، `aer2ned`، `ned2aer`، `ecef2enuv`، `enu2ecefv`، `ecef2nedv`، `ned2ecefv`، `utmzone`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۸۱)
`ecefOffset`، `lookAtSpheroid`، `utmgeoid`، `mfwdtran`، `minvtran`، `projfwd`، `projinv`، `lla2ecef`، `ecef2lla`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۸۲)
`bicycleKinematics`، `ackermannKinematics`، `differentialDriveKinematics`، `unicycleKinematics`، `derivative`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۸۵)
`articulatedSteeringKinematics`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۸۶)
`setmpcsignals`، `mpcstate`، `mpcmove`، `mpcmoveopt`، `mpcverbosity`، `getoutdist`، `getindist`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۸۹)
`setoutdist`، `setindist`، `getEstimator`، `setEstimator`، `mpcprops`، `mpcsimopt`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۹۰)
`rlNumericSpec`، `rlFiniteSetSpec`، `rlTable`، `rlQValueFunction`، `rlVectorQValueFunction`، `rlValueFunction`، `rlQAgent`، `rlSARSAAgent`، `rlQAgentOptions`، `rlSARSAAgentOptions`، `rlOptimizerOptions`، `rlTrainingOptions`، `rlReplayMemory`، `getObservationInfo`، `getActionInfo`، `getAction`، `getValue`، `getMaxQValue`، `getCritic`، `setCritic`، `getModel`، `learn`، `validateExperience`، `allExperiences`، `sample`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۹۳)
`resize`، `rlDQNAgentOptions`، `rlDQNAgent`، `rlFunctionEnv`، `rlSimulationOptions`، `sim`، `train`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۹۴)
`fi`، `sfi`، `ufi`، `fimath`، `numerictype`، `quantizer`، `fipref`، `isfi`، `isfimath`، `isquantizer`، `isfipref`، `isfimathlocal`، `issigned`، `isfixed`، `isscalingbinarypoint`، `isslopebiasscaled`، `setfimath`، `removefimath`، `quantize`، `quantizenumeric`، `num2bin`، `bin2num`، `num2int`، `int2num`، `storedInteger`، `storedIntegerToDouble`، `int`، `lsb`، `bin`، `hex`، `oct`، `dec`، `sdec`، `lowerbound`، `upperbound`، `getlsb`، `getmsb`، `wordlength`، `fractionlength`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۹۷)
`globalfimath`، `resetglobalfimath`، `removeglobalfimathpref`، `savefipref`، `unitquantize`، `assignmentquantizer`، `exponentlength`، `exponentbias`، `tostring`، `noverflows`، `nunderflows`، `noperations`، `maxlog`، `minlog`، `resetlog`، `isnumerictype`، `isscaleddouble`، `isboolean`

## نمایهٔ توابع برنامهٔ دوم (گام ۴۹۸)
`steervec`، `cbfweights`، `mvdrweights`، `lcmvweights`، `sensorcov`، `musicdoa`، `espritdoa`، `rootmusicdoa`، `aictest`، `mdltest`، `phasedelay`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۰۱)
`digitalFilter`، `sensorsig`، `spsmooth`، `az2broadside`، `broadside2az`، `arrayfactor`، `iaadoa`، `gccphat`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۰۲)
`gacreationuniform`، `gacreationlinearfeasible`، `gacreationuniformint`، `fitscalingrank`، `fitscalingprop`، `fitscalingtop`، `fitscalingshiftlinear`، `selectionstochunif`، `selectionremainder`، `selectionuniform`، `selectionroulette`، `selectiontournament`، `mutationgaussian`، `mutationuniform`، `mutationadaptfeasible`، `mutationpower`، `mutationpositivebasis`، `crossoverscattered`، `crossoversinglepoint`، `crossovertwopoint`، `crossoverintermediate`، `crossoverarithmetic`، `crossoverheuristic`، `crossoverlaplace`، `temperatureexp`، `temperaturefast`، `temperatureboltz`، `annealingfast`، `annealingboltz`، `acceptancesa`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۰۵)
`gacreationsobol`، `gacreationnonlinearfeasible`، `distancecrowding`، `CustomStartPointSet`، `RandomStartPointSet`، `GlobalOptimSolution`، `list`، `sahonorbounds`، `gaplotbestf`، `gaplotbestindiv`، `gaplotdistance`، `gaplotexpectation`، `gaplotgenealogy`، `gaplotmaxconstr`، `gaplotpareto`، `gaplotparetodistance`، `gaplotrange`، `gaplotrankhist`، `gaplotscorediversity`، `gaplotscores`، `gaplotselection`، `gaplotspread`، `gaplotstopping`، `saplotbestf`، `saplotbestx`، `saplotf`، `saplotstopping`، `saplottemperature`، `saplotx`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۰۶)
`swt`، `iswt`، `swt2`، `iswt2`، `waveinfo`، `centfrq`، `scal2frq`، `wthcoef`، `wthcoef2`، `upwlev`، `upwlev2`، `wnoisest`، `wdcbm2`، `wdenoise2`، `wavefun2`، `wrev`، `wshift`، `wkeep`، `wcoherence`، `wsst`، `iwsst`، `cwtft`، `icwtft`، `modwpt`، `imodwpt`، `modwptdetails`، `gauswavf`، `cmorwavf`، `morlet`، `mexhhat`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۰۷)
`sinpi`، `cospi`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۰۹)
`dbwavf`، `symwavf`، `coifwavf`، `biorwavf`، `rbiowavf`، `ewt`، `iewt`، `liftwave`، `lwt`، `ilwt`، `wpdec2`، `wprec2`، `wprec`، `cwtft2`، `cmddenoise`، `wscalogram`، `wt`، `iwt`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۱۰)
`linsmf`، `linzmf`، `removeInput`، `removeOutput`، `removeMF`، `rmmf`، `rmvar`، `convertToSugeno`، `fismf`، `fisvar`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۱۱)
`tanpi`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۱۳)
`fisrule`، `sugfistype2`، `fismftype2`، `convertToType1`، `convertToType2`، `writeFIS`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۱۴)
`dipole`، `monopole`، `monopoleCylindrical`، `dipoleMeander`، `helix`، `spiralArchimedean`، `patchMicrostrip`، `lumpedElement`، `cylinder2strip`، `strip2cylinder`، `helixpitch2spacing`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۵۱۷ و ۵۱۸)
`bowtieTriangular`، `vivaldi`، `yagiUda`، `linearArray`، `horn`، `slot`، `dipoleFolded`، `invertedF`، `monopoleTopHat`، `metal`، `dielectric`، `pattern`، `impedance`، `design`، `show`، `mesh`، `capacitor`، `inductor`، `resistor`، `attenuator`، `seriesRLC`، `shuntRLC`، `mutualInductor`، `phaseshift`، `noisefigure`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۵۲۱ تا ۵۳۰)
`amplifier`، `modulator`، `rfelement`، `nport`، `rffilter`، `lcladder`، `rfantenna`، `txlineCoaxial`، `txlineMicrostrip`، `circuit`، `add`، `setports`، `clone`، `rfbudget`، `groupdelay`، `gjr`، `regARIMA`، `pptest`، `vratiotest`، `hfilter`، `estimate`، `infer`، `egcitest`، `jcitest`، `ssm`، `dssm`، `bayeslm`، `conjugateblm`، `lassoblm`، `cffilter`، `relu`، `leakyrelu`، `gelu`، `sigmoid`، `softmax`، `crossentropy`، `l1loss`، `l2loss`، `huber`، `adamupdate`، `rmspropupdate`، `sgdmupdate`، `dlarray`، `extractdata`، `dims`، `stripdims`، `finddim`، `isdlarray`، `dlgradient`، `dlfeval`، `fullyconnect`، `batchnorm`، `reluLayer`، `softmaxLayer`، `featureInputLayer`، `fullyConnectedLayer`، `classificationLayer`، `regressionLayer`، `layerGraph`، `dlnetwork`، `forward`، `trainingOptions`، `trainNetwork`، `bearingFaultBands`، `gearMeshFaultBands`، `faultBands`، `faultBandMetrics`، `gearConditionMetrics`، `phaseSpaceReconstruction`، `approximateEntropy`، `correlationDimension`، `lyapunovExponent`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۵۳۳ و ۵۳۴)
`envspectrum`، `tsa`، `tachorpm`، `tsaregular`، `tsaresidual`، `tsadifference`، `orderspectrum`، `ordertrack`، `signalTimeFeatureExtractor`، `signalFrequencyFeatureExtractor`، `diagnosticFeatureDesigner`، `fileEnsembleDatastore`، `workspaceEnsemble`، `readMember`، `writeMember`، `findIndex`، `refresh`، `writeToLastMemberRead`، `hz2mel`، `mel2hz`، `hz2bark`، `bark2hz`، `hz2erb`، `erb2hz`، `phon2sone`، `sone2phon`، `cepstralCoefficients`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۳۷)
`release`، `loudnessMeter`، `integratedLoudness`، `istft`، `mdct`، `imdct`، `stretchAudio`، `shiftPitch`، `audioDatastore`، `audioDataAugmenter`، `augment`، `detectSpeech`، `voiceActivityDetector`، `compressor`، `expander`، `limiter`، `noiseGate`، `octaveFilter`، `weightingFilter`، `splMeter`، `calibrateMicrophone`، `acousticLoudness`، `acousticSharpness`، `acousticFluctuation`، `acousticRoughness`، `audioDeviceReader`، `audioDeviceWriter`، `audioOscillator`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۳۸)
`binaryOccupancyMap`، `occupancyMap`، `getOccupancy`، `setOccupancy`، `checkOccupancy`، `inflate`، `occupancyMatrix`، `world2grid`، `grid2world`، `local2grid`، `grid2local`، `world2local`، `local2world`، `stateSpaceSE2`، `stateSpaceDubins`، `stateSpaceReedsShepp`، `enforceStateBounds`، `interpolate`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۴۱)
`plannerRRT`، `plannerAStarGrid`، `validatorOccupancyMap`، `controllerPurePursuit`، `controllerVFH`، `mobileRobotPRM`، `rangeSensor`، `lidarSensor`، `occupancyMap3D`، `signedDistanceMap`، `mapLayer`، `multiLayerMap`، `raycast`، `rayIntersection`، `insertRay`، `updateOccupancy`، `buildMap`، `move`، `syncWith`، `navPath`، `stateSpaceSE3`، `sampleUniform`، `sampleGaussian`، `plan`، `isStateValid`، `isMotionValid`، `findpath`، `update`، `getMapData`، `setMapData`، `closestBoundary`، `insertPointCloud`، `getLayer`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۴۲)
`rigidBodyTree`، `rigidBody`، `rigidBodyJoint`، `addBody`، `getBody`، `replaceJoint`، `replaceBody`، `removeBody`، `subtree`، `addSubtree`، `setFixedTransform`، `homeConfiguration`، `randomConfiguration`، `getTransform`، `geometricJacobian`، `centerOfMass`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۴۵)
`inverseKinematics`، `generalizedInverseKinematics`، `forwardDynamics`، `inverseDynamics`، `massMatrix`، `gravityTorque`، `velocityProduct`، `externalForce`، `checkCollision`، `showdetails`، `loadrobot`، `importrobot`، `constraintPositionTarget`، `constraintOrientationTarget`، `constraintCartesianBounds`، `constraintAiming`، `constraintJointBounds`، `constraintPoseTarget`، `addVisual`، `addCollision`، `clearCollision`، `collisionBox`، `collisionCylinder`، `collisionSphere`، `collisionCapsule`، `collisionMesh`، `writeAsFunction`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۴۶)
`lidarSLAM`، `addScan`، `scansAndPoses`، `poseGraph`، `addRelativePose`، `addPointLandmark`، `nodeEstimates`، `edgeNodePairs`، `edgeConstraints`، `findEdgeID`، `removeEdges`، `edgeResidualErrors`، `optimizePoseGraph`، `matchScans`، `matchScansGrid`، `transformScan`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۴۹)
`poseGraph3D`، `trimLoopClosures`، `poseGraphSolverOptions`، `lidarscanmap`، `detectLoopClosure`، `addLoopClosure`، `deleteLoopClosure`، `addLandmarkPose`، `nodes`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۵۰)
`insEKF`، `insAccelerometer`، `insGyroscope`، `insMagnetometer`، `insGPS`، `insMotionOrientation`، `insMotionPose`، `insOptions`، `fuse`، `stateparts`، `stateinfo`، `gpsSensor`، `imuSensor`، `insSensor`، `complementaryFilter`، `step550`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۵۳)
`estimateStates`، `tune`، `tunernoise`، `tunerconfig`، `accelparams`، `gyroparams`، `magparams`، `statecovparts`، `isLocked`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۵۴)
`uavScenario`، `uavPlatform`، `uavSensor`، `uavWaypointFollower`، `multirotor`، `fixedwing`، `state`، `control`، `environment`، `uavLidarPointCloudGenerator`، `uavWindSteady`، `uavWindGust`، `addMesh`، `advance`، `setup`، `addWind`، `windVelocity`، `step554`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۵۷)
`uavMission`، `addTakeoff`، `addWaypoint`، `addLand`، `addChangeSpeed`، `addLoiter`، `addHover`، `waypointTrajectory`، `polynomialTrajectory`، `lookupPose`، `multirotorMissionParser`، `fixedwingMissionParser`، `parse`، `multirotorFlightTrajectory`، `fixedwingFlightTrajectory`، `uavWindTurbulence`، `updateSensors`، `show3D`، `addGeoFence`، `checkPermission`، `updateMesh`، `terrainHeight`، `windAngularRate`، `removeWind`، `windDetails`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۵۸)
`canMessage`، `canFDMessage`، `pack`، `unpack`، `canDatabase`، `messageInfo`، `signalInfo`، `nodeInfo`، `attributeInfo`، `valueTableText`، `attachDatabase`، `canChannel`، `canFDChannel`، `canChannelList`، `canFDChannelList`، `start`، `stop`، `transmit`، `receive`، `filterAllowAll`، `filterAllowOnly`، `filterBlockAll`، `extractAll`، `extractRecent`، `extractTime`، `configBusSpeed`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۶۱)
`transmitPeriodic`، `transmitEvent`، `transmitConfiguration`، `replay`، `discard`، `filterBlockOnly`، `j1939Channel`، `j1939ParameterGroup`، `j1939ParameterGroupTimetable`، `j1939SignalTimetable`، `canMessageTimetable`، `canFDMessageTimetable`، `canSignalTimetable`، `canMessageImport`، `canSignalImport`، `blfread`، `blfwrite`، `blfinfo`، `arxmlDatabase`، `linDatabase`، `linMessageTimetable`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۶۲)
`drivingScenario`، `road`، `lanespec`، `laneMarking`، `laneType`، `actor`، `vehicle`، `barrier`، `trajectory`، `smoothTrajectory`، `restart`، `actorPoses`، `actorProfiles`، `roadBoundaries`، `currentLane`، `laneBoundaries`، `laneMarkingVertices`، `targetPoses`، `targetOutlines`، `vehicleDimensions`، `vehicleCostmap`، `inflationCollisionChecker`، `checkFree`، `checkOccupied`، `getCosts`، `setCosts`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۶۵)
`record`، `visionDetectionGenerator`، `drivingRadarDataGenerator`، `ultrasonicDetectionGenerator`، `addSensors`، `chasePlot`، `roadNetwork`، `export`، `compositeLaneSpec`، `laneSpecConnector`، `parkingLot`، `parkingSpace`، `insertParkingSpaces`، `parkingLaneMarkingVertices`، `pathPlannerRRT`، `checkPathValidity`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۶۶)
`detectSURFFeatures`، `detectSIFTFeatures`، `detectORBFeatures`، `detectBRISKFeatures`، `detectKAZEFeatures`، `detectMSERFeatures`، `SURFPoints`، `SIFTPoints`، `ORBPoints`، `BRISKPoints`، `KAZEPoints`، `cornerPoints`، `MSERRegions`، `cameraIntrinsics`، `cameraParameters`، `undistortPoints`، `undistortImage`، `pointsToWorld`، `worldToImage`، `extrinsics`، `intrinsics`، `triangulate`، `estimateFundamentalMatrix`، `estimateEssentialMatrix`، `generateCheckerboardPoints`، `detectCheckerboardPoints`، `estimateWorldCameraPose`، `cameraProjection`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۶۹)
`selectStrongest`، `selectUniform`، `selectMetricThreshold`، `estimateCameraParameters`، `stereoParameters`، `rectifyStereoImages`، `fisheyeIntrinsics`، `undistortFisheyeImage`، `undistortFisheyePoints`، `pointTrack`، `triangulateMultiview`، `bundleAdjustment`، `reconstructScene`، `insertObjectAnnotation`، `acfObjectDetector`، `trainACFObjectDetector`، `peopleDetector`، `peopleDetectorACF`، `detect`، `binaryFeatures`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۷۰)
`medicalVolume`، `medicalref3d`، `extractSlice`، `sliceLimits`، `sliceCorners`، `intrinsicToWorldMapping`، `oneSliceIntrinsicToWorldMapping`، `dicomwrite`، `dicomread`، `dicominfo`، `dicomCollection`، `dicomreadVolume`، `dicomlookup`، `dicomuid`، `dicomanon`، `dicomdict`، `niftiwrite`، `niftiread`، `niftiinfo`، `analyze75info`، `analyze75read`، `imsegkmeans`، `imsegkmeans3`، `grayconnected`، `activecontour`، `imsegfmm`، `imseggeodesic`، `gradientweight`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۵۷۳ تا ۵۸۶)
`planeModel`، `sphereModel`، `cylinderModel`، `cuboidModel`، `findNearestNeighbors`، `extractFPFHFeatures`، `extractEigenFeatures`، `pcmatchfeatures`، `pcshowMatchedFeatures`، `pcshowpair`، `scanContextDescriptor`، `lasFileReader`، `lasFileWriter`، `readPointCloud`، `writePointCloud`، `lidarPointAttributes`، `estimateLidarCameraTransform`، `projectLidarPointsOnImage`، `fuseCameraToLidar`، `bboxCameraToLidar`، `bboxLidarToCamera`، `detectRectangularPlanePoints`، `lidarCameraCalibrator`، `pcplayer`، `pcviewer`، `pcfitcuboidalign`، `estgeotform3d`، `showShape`، `dwt3`، `idwt3`، `wavedec3`، `waverec3`، `modwtvar`، `modwtcorr`، `modwtxcorr`، `dualtree`، `idualtree`، `dddtree`، `idddtree`، `haart`، `ihaart`، `dwpt`، `idwpt`، `dwtleader`، `wfbm`، `wfbmesti`، `wvarchg`، `wmpdictionary`، `wmpalg`، `wfusimg`، `wfusmat`، `frq2scal`، `wkeep1`، `wnoise2`، `wentropy2`، `wmspca`، `seqpdist`، `seqdotplot`، `multialign`، `profalign`، `seqinsertgaps`، `fastaread`، `fastawrite`، `fastainfo`، `fastqread`، `fastqwrite`، `fastqinfo`، `multialignread`، `phytreeread`، `phytreewrite`، `phytree`، `seqlinkage`، `seqneighjoin`، `hmmestimate`، `hmmgenerate`، `dnds`، `pdbread`، `pdbwrite`، `ramachandran`، `pdbtransform`، `pdbsuperpose`، `Portfolio`، `PortfolioCVaR`، `PortfolioMAD`، `setAssetList`، `setInitPort`، `setDefaultConstraints`، `setAssetMoments`، `setBounds`، `setBudget`، `setEquality`، `setInequality`، `setTurnover`، `setOneWayTurnover`، `setMinMaxNumAssets`، `setProbabilityLevel`، `setScenarios`، `getBounds`، `getBudget`، `getScenarios`، `getAssetMoments`، `checkFeasibility`، `estimateBounds`، `estimateAssetMoments`، `estimateScenarioMoments`، `estimatePortReturn`، `estimatePortRisk`، `estimatePortStd`، `estimatePortVaR`، `estimatePortMoments`، `estimateFrontier`، `estimateFrontierByReturn`، `estimateFrontierByRisk`، `estimateFrontierLimits`، `estimateMaxSharpeRatio`، `updateOrientation`، `medicalImage`، `extractFrame`، `volshow`، `labelvolshow`، `medicalImageLabeler`، `dicomContours`، `plotContour`، `addContour`، `deleteContour`، `convertToInfo`، `createMask`، `dicomfind`، `dicomupdate`، `dicomdisp`، `superpixels3`، `edge3`، `regionprops3`، `grabcut`، `eigenFeature`، `velodyneFileReader`، `ousterFileReader`، `hesaiFileReader`، `e57FileReader`، `ibeoLidarReader`، `readFrame`، `hasFrame`، `readMessages`، `hasPointCloud`، `readCRS`، `pointPillarsObjectDetector`، `estimateBoardCornersCamera`، `estimateBoardCornersLidar`، `estimateCheckerboardCorners3d`، `qorthwavf`، `qbiorthfilt`، `dtfilters`، `dddtreecfs`، `haart2`، `ihaart2`، `prune`، `reroot`، `getbyname`، `getcanonical`، `getnewickstr`، `getmatrix`، `reorder`، `weights`، `view`، `phytreeviewer`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۵۸۹ و ۵۹۰)
`setGroups`، `addGroups`، `setGroupRatio`، `addGroupRatio`، `getGroups`، `getGroupRatio`، `setConditionalBudget`، `simulateNormalScenariosByData`، `simulateNormalScenariosByMoments`، `addEquality`، `addInequality`، `setSolver`، `setSolverMINLP`، `getEquality`، `getInequality`، `getOneWayTurnover`، `setTrackingPort`، `setTrackingError`، `plotFrontier`، `track`، `track1`، `track2`، `departure`، `meridianarc`، `gc2sc`، `scircle1`، `scircle2`، `areaint`، `areaquad`، `oblateSpheroid`، `earthRadius`، `rsphere`، `convertlat`، `rcurve`، `axes2ecc`، `majaxis`، `minaxis`، `ecc2flat`، `flat2ecc`، `ecc2n`، `n2ecc`، `distdim`، `unitsratio`، `validateLengthUnit`، `meanm`، `stdm`، `stdist`، `newpole`، `rotatem`، `degrees2dm`، `dm2degrees`، `degrees2dms`، `dms2degrees`

## نمایهٔ توابع برنامهٔ دوم (گام ۵۹۴)
`valueAtRisk`، `expectedShortfall`، `asrf`، `concentrationIndices`، `transprob`، `transprobbytotals`، `transprobgrouptotals`، `transprobprep`، `cdsbootstrap`، `cdsprice`، `cdsspread`، `cdsrpv01`، `creditDefaultCopula`، `creditMigrationCopula`، `portfolioRisk`، `riskContribution`، `confidenceBands`، `varbacktest`، `esbacktest`، `esbacktestbysim`، `esbacktestbyde`، `developmentTriangle`، `chainLadder`، `expectedClaims`، `bornhuetterFerguson`، `capeCod`، `linkRatios`، `linkRatioAverages`، `cdfSummary`، `ultimateClaims`، `unpaidClaims`، `ibnr`، `fullTriangle`، `portfolioECL`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۵۹۷ و ۵۹۸)
`makedist`، `truncate`، `negloglik`، `unconditional`، `atmoslapse`، `atmoscoesa`، `atmospalt`، `correctairspeed`، `alphabeta`، `dpressure`، `rrdelta`، `rrsigma`، `rrtheta`، `angle2quat`، `quat2angle`، `quatdivide`، `quatmod`، `quatexp`، `quatlog`، `quatinterp`، `angle2rod`، `rod2angle`، `dcm2rod`، `rod2dcm`، `quat2rod`، `rod2quat`، `gravityzonal`، `gravitycentrifugal`، `geocradius`، `geoc2geod`، `geod2geoc`، `lla2ned`، `ned2lla`، `lla2enu`، `enu2lla`، `lla2flat`، `flat2lla`، `mjuliandate`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۰۱ و ۶۰۲)
`gravitysphericalharmonic`، `igrfmagm`، `wrldmagm`، `decyear`، `makeweight`، `loopsens`، `diskmargin`، `getDGM`، `getDPM`، `dm2gm`، `gm2dm`، `augw`، `h2syn`، `ncfmargin`، `lft`، `lncf`، `rncf`، `ltrsyn`، `mktito`، `fitmagfrd`، `ncfmr`، `h2synOptions`، `hinfsynOptions`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۰۵ و ۶۰۶)
`mixsyn`، `ncfsyn`، `loopsyn`، `gapmetric`، `ureal`، `ucomplex`، `ultidyn`، `umat`، `umargin`، `uss`، `robstab`، `wcgain`، `robuststab`، `robustperf`، `wcmargin`، `wcsens`، `loopmargin`، `mussv`، `dksyn`، `tunablePID`، `tunableGain`، `tunableTF`، `systune`، `looptune`، `mpcActiveSetSolver`، `mpcInteriorPointSolver`، `mpcActiveSetOptions`، `mpcInteriorPointOptions`، `mpcqpsolver`، `mpcqpsolverOptions`، `setCustomSolver`، `mpcmoveAdaptive`، `mpcmoveMultiple`، `mpcmoveExplicit`، `generateExplicitRange`، `generateExplicitOptions`، `generateExplicitMPC`، `getCodeGenerationData`، `mpcmoveCodeGeneration`، `nlmpcmoveCodeGeneration`، `nlmpc`، `nlmpcMultistage`، `nlmpcmove`، `nlmpcmoveopt`، `validateFcns`، `getSimulationData`، `cloffset`، `review`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۱۰)
`idproc`، `idgrey`، `idnlgrey`، `idnlhw`، `greyest`، `nlgreyest`، `nlhw`، `init`، `getpar`، `setpar`، `findstates`، `data2state`، `merge`، `getexp`، `idresamp`، `arxOptions`، `n4sidOptions`، `ssestOptions`، `tfestOptions`، `procestOptions`، `greyestOptions`، `nlgreyestOptions`، `nlhwOptions`، `idresampOptions`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۱۳ و ۶۱۴)
`idWaveletNetwork`، `idSigmoidNetwork`، `idGaussianProcess`، `idTreePartition`، `idCustomNetwork`، `findstatesOptions`، `idpar`، `getinit`، `setinit`، `idnlarx`، `nlarx`، `compareOptions`، `predictOptions`، `residOptions`، `simOptions`، `armaxOptions`، `ssregest`، `absorbDelay`، `compreal`، `idplot`، `identpref`، `ssregestOptions`، `nlarxOptions`، `oqpskmod`، `oqpskdemod`، `bersync`، `berfit`، `semianalytic`، `bsc`، `crcConfig`، `crcGenerate`، `crcDetect`، `gf`، `gfprimck`، `gfprimfd`، `gfrank`، `gfroots`، `gflineq`، `gfrepcov`، `isprimitive`، `genpoly2b`، `randint`، `randerr`، `randsrc`، `frequencyOffset`، `ldpcEncoderConfig`، `ldpcEncode`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۱۷ و ۶۱۸)
`ldpcDecoderConfig`، `ldpcDecode`، `ldpcQuasiCyclicMatrix`، `sosfiltfilt`، `pmtm`، `peig`، `pmusic`، `rootmusic`، `tfestimate`، `powbw`، `pulseduty`، `overshoot`، `undershoot`، `xcorr2`، `yulewalk`، `maxflat`، `besselap`، `vco`، `alaw2lin`، `lin2alaw`، `mu2lin`، `lin2mu`، `rlevinson`، `instfreq`، `firhalfband`، `firnyquist`، `firminphase`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۲۱ و ۶۲۲)
`dpss`، `corrmtx`، `rooteig`، `decsg`، `initmesh`، `refinemesh`، `jigglemesh`، `pdetriq`، `assema`، `assemb`، `assempde`، `elliptic`، `parabolic`، `hyperbol`، `adaptmesh`، `pdeintrp`، `pdegrad`، `pdecgrad`، `tri2grid`، `createpde`، `geometryFromEdges`، `generateMesh`، `specifyCoefficients`، `specifyBoundaryCondition`، `solvepde`، `interpolateSolution`، `evaluateGradient`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۲۵ و ۶۲۶)
`csgdel`، `pdejmps`، `pdeadworst`، `pdeadgsc`، `albersheim`، `shnidman`، `rocsnr`، `rocpfa`، `rocinterp`، `npwgnthresh`، `pulsint`، `fspl`، `aperture2gain`، `gain2aperture`، `effearthradius`، `horizonrange`، `azel2uv`، `uv2azel`، `azel2phitheta`، `phitheta2azel`، `phitheta2uv`، `uv2phitheta`، `cart2sphvec`، `sph2cartvec`، `azelaxes`، `rangeangle`، `matchinggain`، `noisepow`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۳۰)
`nrCarrierConfig`، `nrPDSCHConfig`، `nrPUSCHConfig`، `nrSymbolModulate`، `nrSymbolDemodulate`، `nrCRCEncode`، `nrCRCDecode`، `nrLayerMap`، `nrLayerDemap`، `nrPRBS`، `nrResourceGrid`، `nrOFDMModulate`، `nrOFDMDemodulate`، `nrOFDMInfo`، `nrPDSCHIndices`، `nrPDSCHDMRSIndices`، `nrPUSCHIndices`، `nrPUSCHDMRSIndices`، `nrChannelEstimate`، `nrTimingEstimate`، `nrEqualizeMMSE`، `nrTBS`، `nrDLSCHInfo`، `nrULSCHInfo`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۳۳ و ۶۳۴)
`nrPDSCHPTRSConfig`، `nrPUSCHPTRSConfig`، `wlanNonHTConfig`، `wlanHTConfig`، `wlanVHTConfig`، `wlanHESUConfig`، `wlanEHTSUConfig`، `wlanSymbolModulate`، `wlanSymbolDemodulate`، `wlanBCCEncode`، `wlanBCCDecode`، `wlanScramble`، `wlanOFDMInfo`، `wlanOFDMModulate`، `wlanOFDMDemodulate`، `wlanFieldIndices`، `wlanSampleRate`، `wlanLSTF`، `wlanLLTF`، `wlanLSIG`، `wlanHTSIG`، `wlanPacketDetect`، `wlanSymbolTimingEstimate`، `wlanCoarseCFOEstimate`، `wlanFineCFOEstimate`، `wlanLTFChannelEstimate`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۳۸)
`lteDLResourceGridSize`، `lteOFDMInfo`، `lteOFDMModulate`، `lteOFDMDemodulate`، `lteSCFDMAInfo`، `lteSCFDMAModulate`، `lteSCFDMADemodulate`، `ltePSS`، `lteSSS`، `lteCellRS`، `lteCellRSIndices`، `ltePSSIndices`، `lteSSSIndices`، `ltePRBS`، `lteSymbolModulate`، `lteSymbolDemodulate`، `lteCRCEncode`، `lteCRCDecode`، `lteConvolutionalEncode`، `lteConvolutionalDecode`، `lteRateMatchConvolutional`، `lteRateRecoverConvolutional`، `lteDLPrecode`، `lteTransmitDiversityDecode`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۴۲)
`bleWaveformGenerator`، `bleIdealReceiver`، `bluetoothWaveformGenerator`، `bluetoothWaveformConfig`، `bluetoothIdealReceiver`، `bluetoothPacketDuration`، `bluetoothPathLoss`، `bluetoothRange`، `bluetoothRangeConfig`، `bleAngleEstimate`، `bleAngleEstimateConfig`، `blePositionEstimate`، `bleCTEIQSample`، `bleLLAdvertisingChannelPDU`، `bleLLAdvertisingChannelPDUConfig`، `bleLLAdvertisingChannelPDUDecode`، `bleLLDataChannelPDU`، `bleLLDataChannelPDUConfig`، `bleLLDataChannelPDUDecode`، `bluetoothTestWaveform`، `bluetoothTestWaveformConfig`، `bleATTPDUConfig`، `bleATTPDU`، `bleATTPDUDecode`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۴۶)
`satelliteScenario`، `satellite`، `groundStation`، `states`، `aer`، `access`، `accessStatus`، `accessIntervals`، `accessPercentage`، `conicalSensor`، `gimbal`، `transmitter`، `receiver`، `link`، `ebno`، `p618Config`، `p618PropagationLosses`، `p618SiteDiversityOutage`، `satelliteCNRConfig`، `satelliteCNR`، `dvbs2WaveformGenerator`، `dvbs2xWaveformGenerator`، `dvbsapskmod`، `dvbsapskdemod`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۴۹ و ۶۵۰)
`gaussianAntenna`، `sqlite`، `isopen`، `execute`، `exec`، `fetch`، `fetchmulti`، `sqlread`، `sqlwrite`، `sqlupdate`، `sqlfind`، `datainsert`، `fastinsert`، `commit`، `rollback`، `sqlinnerjoin`، `sqlouterjoin`، `rowfilter`، `databaseImportOptions`، `databaseConnectionOptions`، `testConnection`، `listDataSources`، `splitsqlquery`، `executeSQLScript`، `sqltableinfo`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۵۴)
`mf2mf`، `probor`، `fuzarith`، `newfis`، `genfis1`، `genfis2`، `genfis3`، `evalfisOptions`، `gensurfOptions`، `tunefisOptions`، `tunefis`، `getTunableSettings`، `setTunable`، `fistree`، `convertToStruct`، `convertfis`، `plotfis`، `fuzzy`، `mfedit`، `ruleedit`، `ruleview`، `surfview`، `anfisedit`، `findcluster`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۵۷ و ۶۵۸)
`getTunableValues`، `setTunableValues`، `createMDP`، `createGridWorld`، `rlMDPEnv`، `rlPredefinedEnv`، `rlDiscreteCategoricalActor`، `rlContinuousGaussianActor`، `rlContinuousDeterministicActor`، `rlPGAgent`، `rlACAgent`، `rlPPOAgent`، `rlTRPOAgent`، `rlDDPGAgent`، `rlTD3Agent`، `rlSACAgent`، `rlPGAgentOptions`، `rlACAgentOptions`، `rlPPOAgentOptions`، `rlTRPOAgentOptions`، `rlDDPGAgentOptions`، `rlTD3AgentOptions`، `rlSACAgentOptions`، `rlAgentInitializationOptions`، `getActor`، `setActor`، `evaluate`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۶۱ و ۶۶۲)
`getLearnableParameters`، `setLearnableParameters`، `setModel`، `state2idx`، `idx2state`، `action2idx`، `idx2action`، `simevents`، `entityType`، `queueFIFO`، `queueLIFO`، `queuePriority`، `queueSysPriority`، `eventGenerate`، `eventIterate`، `eventTimer`، `eventForward`، `eventDestroy`، `eventTestEntry`، `eventAcquireResource`، `eventReleaseResource`، `eventReleaseAllResources`، `cancelDestroy`، `cancelForward`، `cancelGenerate`، `cancelIterate`، `cancelTimer`، `cancelAcquireResource`، `resourceType`، `resourceSpecification`، `initResourceArray`، `initEventArray`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۶۵ و ۶۶۶)
`new_system`، `add_block`، `add_line`، `set_param`، `get_param`، `close_system`، `stateflow`، `sflib`، `sfnew`، `sfopen`، `sfclose`، `sfsave`، `sfprint`، `sfpref`، `sfhelp`، `sfdebugger`، `sfexplr`، `sfroot`، `sfclipboard`، `sfgco`، `convertToChart`، `convertToSTT`، `exportAsStruct`، `disableInstrumentation`، `exportToVersion`، `exportAsClass`، `getParent`، `getChildren`، `simulink`، `start_simulink`، `isSimulinkStarted`، `load_system`، `open_system`، `save_system`، `bdclose`، `bdroot`، `gcs`، `gcb`، `gcbh`، `getfullname`، `getSimulinkBlockHandle`، `find_system`، `delete_block`، `delete_line`، `add_param`، `delete_param`، `hilite_system`، `bdIsLoaded`، `bdIsDirty`، `bdIsLibrary`، `bdIsSubsystem`، `addterms`، `replace_block`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۷۳ و ۶۷۴)
`getActiveConfigSet`، `getConfigSet`، `getConfigSets`، `attachConfigSet`، `detachConfigSet`، `setActiveConfigSet`، `accumpos`، `accumneg`، `bitconcat`، `bitreplicate`، `cast64BitFiToInt`، `castFiToInt`، `castIntToFi`، `ceilDiv`، `fixDiv`، `floorDiv`، `nearestDiv`، `divide`، `mpy`، `sub`، `fixdt`، `fixptbestexp`، `fixptbestprec`، `isdouble`، `ispropequal`، `reinterpretcast`، `cordicsigmoid`، `copyobj`، `denormalmax`، `denormalmin`، `sfix`، `ufix`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۷۷ و ۶۷۸)
`makehdl`، `makehdltb`، `checkhdl`، `importhdl`، `hdlsetup`، `hdlsetuptoolpath`، `hdlsetuphlstoolpath`، `hdlset_param`، `hdlget_param`، `hdlsaveparams`، `hdlrestoreparams`، `hdldispmdlparams`، `hdldispblkparams`، `hdlcleanup`، `genhdltdb`، `hdladvisor`، `hdlcodeadvisor`، `hdllib`، `hdlcoder`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۸۲)
`sym`، `syms`، `str2sym`، `symvar`، `expand`، `collect`، `horner`، `coeffs`، `polynomialDegree`، `numden`، `partfrac`، `subs`، `solve`، `taylor`، `limit`، `laplace`، `ilaplace`، `ztrans`، `jacobian`، `hessian`، `symsum`، `symprod`، `vpa`، `digits`، `poly2sym`، `sym2poly`، `resultant`، `discriminant`، `children`، `rewrite`، `pretty`، `latex`، `matlabFunction`، `symfun`، `assumptions`، `assume`، `assumeAlso`، `sympref`، `symType`، `isSymType`، `piecewise`، `heaviside`، `dirac`، `kroneckerDelta`، `equationsToMatrix`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۸۵ و ۶۸۶)
`dsolve`، `fourier`، `ifourier`، `iztrans`، `visadev`، `visadevlist`، `visadevfind`، `visastatus`، `visatrigger`، `tcpclient`، `tcpserver`، `tcpclientfind`، `udpport`، `udpportfind`، `serialport`، `serialportlist`، `serialportfind`، `writeline`، `readline`، `write`، `writebinblock`، `readbinblock`، `writeread`، `configureTerminator`، `configureCallback`، `flush`، `spi`، `i2c`، `aardvark`، `ni845x`، `device`، `instrhwinfo`، `instrfind`، `getpinstatus`، `setDTR`، `setRTS`، `serialbreak`، `writeAndRead`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۸۹ و ۶۹۰)
`icdevice`، `connect`، `disconnect`، `invoke`، `propinfo`، `instrreset`، `instrfindall`، `instrcallback`، `obj2mfile`، `visa`، `gpib`، `serial`، `tcpip`، `udp`، `readasync`، `stopasync`، `daq`، `daqlist`، `daqvendorlist`، `daqreset`، `daqchannellist`، `addinput`، `addoutput`، `addbidirectional`، `addtrigger`، `addclock`، `removechannel`، `readwrite`، `preload`، `getscandata`، `inputSingleScan`، `outputSingleScan`، `queueOutputData`، `startBackground`، `trigger`، `addAnalogInputChannel`، `addAnalogOutputChannel`، `addDigitalChannel`، `addCounterInputChannel`، `addAudioInputChannel`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۶۹۳ و ۶۹۴)
`daqhelp`، `daqsupport`، `resetcounters`، `startForeground`، `imaqhwinfo`، `imaqfind`، `videoinput`، `getsnapshot`، `stoppreview`، `closepreview`، `triggerconfig`، `triggerinfo`، `imaqreset`، `imaqmem`، `getdata`، `peekdata`، `flushdata`، `islogging`، `isrunning`، `getselectedsource`، `imaqmontage`، `imaqregister`، `imageAcquisitionExplorer`، `imaqhelp`، `imaqcallback`، `chunkDataInfo`، `commands`، `imaqsupport`

## نمایهٔ توابع برنامهٔ دوم (گام ۶۹۸)
`rosinit`، `rosshutdown`، `rospublisher`، `rossubscriber`، `send`، `rosmessage`، `rosmsg`، `rostopic`، `rosnode`، `rosparam`، `rossvcserver`، `rossvcclient`، `call`، `rosservice`، `rosactionserver`، `rosactionclient`، `rosrate`، `waitfor`، `rostime`، `rosduration`، `rosbag`، `rosdevice`، `rosgenmsg`، `rostf`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۰۱ و ۷۰۲)
`has`، `search`، `del`، `isServerAvailable`، `sendGoal`، `sendGoalAndWait`، `cancelGoal`، `cancelAllGoals`، `waitForServer`، `rosaction`، `canTransform`، `waitForTransform`، `sendTransform`، `transform`، `rosbagreader`، `ros2node`، `ros2publisher`، `ros2subscriber`، `ros2message`، `ros2svcclient`، `ros2svcserver`، `ros2actionclient`، `ros2actionserver`، `ros2param`، `ros2rate`، `ros2genmsg`، `ros2bagreader`، `rosShowDetails`، `radareqsarsnr`، `radareqsarpow`، `radareqsarrng`، `radareqsearchsnr`، `radareqsearchrng`، `radareqsearchpap`، `solidangle`، `sarazgain`، `sarazres`، `sarlen`، `sarchirprate`، `sarpointdopbw`، `sarscenedopbw`، `sarbeamcompratio`، `sarbeamwidth`، `sarinttime`، `sarintang`، `sarprf`، `sarmaxswath`، `sarmaxcovrate`، `aperture2swath`، `beamloss`، `eclipsingfactor`، `grazingang`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۰۵ و ۷۰۶)
`radarScenario`، `ap2beamwidth`، `depressionang`، `assignmunkres`، `assignjv`، `assignauction`، `assignkbest`، `assignsd`، `assignkbestsd`، `fusecovint`، `fusecovunion`، `fusexcov`، `staticDetectionFuser`، `trackFuser`، `fuserSourceConfiguration`، `trackHistoryLogic`، `trackScoreLogic`، `trackAssignmentMetrics`، `trackErrorMetrics`، `trackOSPAMetric`، `trackGOSPAMetric`، `trackingScenario`، `platform`، `kinematicTrajectory`، `geoTrajectory`، `fusionRadarSensor`، `theaterPlot`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۰۹ و ۷۱۰)
`checkConfirmation`، `checkDeletion`، `hit`، `miss`، `output`، `pose`، `plotTrack`، `trackPlotter`، `icare`، `idare`، `dlyapchol`، `gcare`، `gdare`، `lqgreg`، `lqgtrack`، `thiran`، `delay2z`، `hasInternalDelay`، `getDelayModel`، `setDelayModel`، `genss`، `genmat`، `realp`، `sumblk`، `AnalysisPoint`، `tunableSS`، `getIOTransfer`، `getLoopTransfer`، `getSensitivity`، `getPoints`، `isstatic`، `pid2`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۱۳ و ۷۱۴)
`setValue`، `getBlockValue`، `setBlockValue`، `replaceBlock`، `nblocks`، `showTunable`، `showBlockValue`، `getCompSensitivity`، `pidstd2`، `connectOptions`، `spmak`، `ppmak`، `spapi`، `spap2`، `spaps`، `csapi`، `cscvn`، `augknt`، `aveknt`، `brk2knt`، `knt2brk`، `knt2mlt`، `aptknt`، `fnbrk`، `fn2fm`، `fncmb`، `fnint`، `fnmin`، `fnzeros`، `fnjmp`، `fnrfn`، `fnxtr`، `spcol`، `spcrv`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۱۷ و ۷۱۸)
`fnplt`، `slvblk`، `rpmak`، `rectangularArray`، `circularArray`، `conformalArray`، `infiniteArray`، `patchMicrostripCircular`، `patchMicrostripElliptical`، `patchMicrostripTriangular`، `patchMicrostripInsetfed`، `patchMicrostripEnotch`، `patchMicrostripHnotch`، `dipoleCycloid`، `dipoleHelixMultifilar`، `helixMultifilar`، `wireStack`، `monopoleRadial`، `invertedL`، `invertedLcoplanar`، `invertedFcoplanar`، `reflector`، `reflectorCorner`، `reflectorCylindrical`، `quadCustom`، `bicone`، `monocone`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۲۱ و ۷۲۲)
`arrayFactor`، `impulse2step`، `impulse2pulse`، `step2impulse`، `pulse2impulse`، `pulse2wave`، `wave2pulse`، `pulse2pda`، `optPulseMetric`، `prbs`، `eyeMask`، `eyeMaskRectangle`، `eyeMaskDiamond`، `eyeMaskHexagon`، `timingError`، `timeIntervalError`، `jitterTotal`، `jitterDutyCycle`، `jitterIntersymbol`، `jitterDataDependent`، `jitterSinusoidal`، `jitterPeriodic`، `jitterDeterministic`، `jitterRandom`، `jitter`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۲۵ و ۷۲۶)
`pulse2stateye`، `eyeDiagramSI`، `eyeContour`، `eyeHeight`، `eyeWidth`، `eyeArea`، `eyeAmplitude`، `eyeLevels`، `eyeCrossing`، `eyeCenter`، `eyeLinearity`، `com`، `vec`، `upperContour`، `lowerContour`، `closedContour`، `findall`، `parpool`، `gcp`، `parcluster`، `parfeval`، `parfevalOnAll`، `fetchOutputs`، `fetchNext`، `cancel`، `afterEach`، `afterAll`، `batch`، `createJob`، `createCommunicatingJob`، `createTask`، `submit`، `distributed`، `codistributed`، `codistributor1d`، `isdistributed`، `iscodistributed`، `redistribute`، `spmdIndex`، `spmdSize`، `spmdBarrier`، `spmdBroadcast`، `spmdSend`، `spmdReceive`، `spmdProbe`، `spmdSendReceive`، `spmdReduce`، `spmdCat`، `spmdPlus`، `labindex`، `numlabs`، `labBarrier`، `labBroadcast`، `labSend`، `labReceive`، `labProbe`، `labSendReceive`، `gcat`، `gop`، `gplus`، `ticBytes`، `tocBytes`، `parforOptions`، `canUseGPU`، `gputimeit`، `listAutoAttachedFiles`، `addAttachedFiles`، `updateAttachedFiles`، `deleteAttachedFiles`، `getCurrentTask`، `getCurrentJob`، `getCurrentCluster`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۲۹ و ۷۳۰)
`codistributor2dbc`، `Composite`، `getCodistributor`، `getLocalPart`، `globalIndices`، `findJob`، `findTask`، `demote`، `promote`، `recreate`، `saveProfile`، `saveAsProfile`، `backgroundPool`، `opcserverinfo`، `opcda`، `addgroup`، `additem`، `clonegroup`، `serveritems`، `serveritemprops`، `getnamespace`، `browsenamespace`، `opcfind`، `opcreset`، `opcregister`، `opchelp`، `opchdaserverinfo`، `opchda`، `readRaw`، `readModified`، `readAtTime`، `readProcessed`، `readItemAttributes`، `getDescription`، `getIDFromName`، `getIDList`، `getNameList`، `getIndexFromID`، `findDescription`، `arrayHasSameTimeStamp`، `tsintersect`، `tsunion`، `getNameSpace`، `browseNameSpace`، `opcuaserverinfo`، `findAuthentication`، `opcua`، `opcuanode`، `getNamespace`، `browseNamespace`، `getServerStatus`، `isConnected`، `readValue`، `writeValue`، `readHistory`، `findNodeByName`، `findNodeById`، `getAllChildren`، `getNodeAttributes`، `isEmptyNode`، `isVariableType`، `isObjectType`، `isMethodType`، `subscribe`، `setSecurityModel`، `isGood`، `isRaw`، `isInterpolated`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۳۳ و ۷۳۴)
`removenode`، `cleareventlog`، `flatnamespace`، `cvtest`، `cvsim`، `cvdata`، `cvload`، `cvsave`، `cvresults`، `cvhtml`، `cvmodelview`، `cvexit`، `slcovmex`، `allNames`، `executioninfo`، `conditioninfo`، `decisioninfo`، `mcdcinfo`، `getCoverageInfo`، `complexityinfo`، `overflowsaturationinfo`، `relationalboundaryinfo`، `sigrangeinfo`، `sigsizeinfo`، `tableinfo`، `rules`، `removeRule`، `setFilterName`، `filterName`، `setFilterDescription`، `filterDescription`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۳۷ و ۷۳۸)
`getAll`، `allSimulationModes`، `sbiomodel`، `sbioroot`، `addcompartment`، `addspecies`، `addparameter`، `addreaction`، `addevent`، `addvariant`، `adddose`، `addobservable`، `addconfigset`، `getvariant`، `getdose`، `getconfigset`، `sbioselect`، `sbiovariant`، `sbiodose`، `sbioconfigset`، `sbiosimulate`، `sbiosteadystate`، `sbiofit`، `sbioensemblerun`، `sbioensemblestats`، `sbioaccelerate`، `sbioexport`، `sbioimport`، `sbioloadproject`، `sbiosaveproject`، `addcontent`، `selectbyname`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۴۱ و ۷۴۲)
`addkineticlaw`، `createSimFunction`، `sbiodiff`، `sbioplot`، `rmcontent`، `removedose`، `getsensmatrix`، `pcbComponent`، `microstripLine`، `coplanarWaveguide`، `coupledMicrostripLine`، `wilkinsonSplitter`، `wilkinsonSplitterUnequal`، `wilkinsonSplitterWideband`، `couplerBranchline`، `couplerDirectional`، `spiralInductor`، `traceRectangular`، `traceTee`، `traceCross`، `traceSpiral`، `traceTapered`، `traceStep`، `radial`، `delta`، `curve`، `pcbcascade`، `getZ0`، `getZEven`، `getZOdd`، `propagationDelay`، `rlgc`، `gerberWrite`، `gerberRead`، `PCBReader`، `PCBWriter`، `pcbElement`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۴۵ و ۷۴۶)
`current`، `charge`، `layout`، `feedCurrent`، `arduino`، `configurePin`، `readDigitalPin`، `writeDigitalPin`، `readVoltage`، `writePWMDutyCycle`، `writePWMVoltage`، `playTone`، `scanI2CBus`، `servo`، `writePosition`، `readPosition`، `rotaryEncoder`، `readCount`، `readSpeed`، `resetCount`، `ultrasonic`، `readDistance`، `shiftRegister`، `addon`، `dcmotor`، `stepper`، `motorCarrier`، `pidMotor`، `listArduinoLibraries`، `arduinosetup`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۴۹ و ۷۵۰)
`readRegister`، `writeRegister`، `writeSpeed`، `readAngularPosition`، `writeAngularPosition`، `lsm9ds1`، `bno055`، `apds9960`، `hts221`، `lps22hb`، `readAcceleration`، `readAngularVelocity`، `readMagneticField`، `readOrientation`، `readTemperature`، `readHumidity`، `readPressure`، `readProximity`، `power_analyze`، `power_cableparam`، `power_customize`، `power_hysteresis`، `power_init`، `power_initstates`، `power_lineparam`، `power_loadflow`، `power_new`، `power_report`، `power_statespace`، `power_steadystate`، `ee_calculateFluxPartialDerivatives`، `ee_calculateThdPercent`، `ee_comtradeDataset`، `ee_generateIdealPMSMfluxData`، `ee_getBillOfMaterials`، `ee_getCauerFromFoster`، `ee_getEfficiency`، `ee_getHarmonics`، `ee_getNodeDvDtSummary`، `ee_getNodeDvDtTimeSeries`، `ee_getPowerLossSummary`، `ee_getPowerLossTimeSeries`، `ee_importDeviceParameters`، `ee_plotHarmonics`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۵۳ و ۷۵۴)
`power_fftscope`، `spsConversionFindBlocks`، `spsConversionAssistant`، `ee_updateSolver`، `operspec`، `operpoint`، `findop`، `findopOptions`، `initopspec`، `addoutputspec`، `getStateIndex`، `getInputIndex`، `getOutputIndex`، `getinputstruct`، `getstatestruct`، `linio`، `getlinio`، `linearize`، `linearizeOptions`، `slLinearizer`، `addPoint`، `addOpening`، `removeOpening`، `frestimate`، `frestimateOptions`، `fastRestartForLinearAnalysis`، `slTuner`، `addBlock`، `removeBlock`، `writeBlockValue`، `evalGoal`، `viewGoal`، `ssInterpolant`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۵۷ و ۷۵۸)
`getOpenings`، `removePoint`، `removeAllPoints`، `removeAllOpenings`، `getBlockParam`، `setBlockParam`، `getTunedValue`، `setTunedValue`، `systuneOptions`، `vredit`، `vrgetpref`، `vrsetpref`، `vrcadcleanup`، `vrimport`، `vrphysmod`، `vrinsertrobot`، `vrupdaterobot`، `vrlib`، `vrjoystick`، `vrspacemouse`، `vrcoordm2vr`، `vrcoordvr2m`، `vrrotmat2vec`، `vrrotvec2mat`، `vrworld`، `vrdrawnow`، `vrnode`، `vrclear`، `vrwho`، `vrwhos`، `vrfigure`، `vrgcf`، `vrgcbf`، `vrclose`، `vrdir2ori`، `vrori2dir`، `vrrotvec`، `vrifs2patch`، `vrpatch2ifs`، `vrplay`، `vrview`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۶۱ و ۷۶۲)
`vrinstall`، `fields`، `capture`، `open`، `reload`، `edit`، `sync`، `loadlibrary`، `unloadlibrary`، `calllib`، `libfunctions`، `libfunctionsview`، `libisloaded`، `libpointer`، `libstruct`، `isjava`، `javaaddpath`، `javaArray`، `javachk`، `javaclasspath`، `javaMethod`، `javaMethodEDT`، `javaObject`، `javaObjectEDT`، `javarmpath`، `usejava`، `jenv`، `JavaEnvironment`، `actxserver`، `actxGetRunningServer`، `eventlisteners`، `registerevent`، `unregisterevent`، `iscom`، `isevent`، `isinterface`، `dotnetenv`، `NETEnvironment`، `pyenv`، `pyrun`، `pyrunfile`، `pyargs`، `PythonEnvironment`، `terminate`، `mex`، `mexext`، `mexhost`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۶۵ و ۷۶۶)
`actxcontrol`، `actxcontrollist`، `propedit`، `setdatatype`، `guide`، `guidata`، `guihandles`، `uigetfile`، `uiputfile`، `uigetdir`، `uigetpref`، `uigetcolor`، `uisetcolor`، `uisetfont`، `msgbox`، `errordlg`، `warndlg`، `helpdlg`، `questdlg`، `inputdlg`، `listdlg`، `dialog`، `uicontrol`، `uipanel`، `uibuttongroup`، `uimenu`، `uicontextmenu`، `uitoolbar`، `uipushtool`، `uitoggletool`، `uisplittool`، `uistack`، `waitbar`، `uialert`، `uiconfirm`، `uiprogressdlg`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۶۹ و ۷۷۰)
`prefdir`، `getpref`، `setpref`، `addpref`، `rmpref`، `ispref`، `preferences`، `matlabroot`، `userpath`، `computer`، `ispc`، `ismac`، `isunix`، `islinux`، `ver`، `license`، `inmem`، `memory`، `maxNumCompThreads`، `restoredefaultpath`، `rehash`، `matlabrc`، `path2rc`، `savepath`، `genpath`، `bench`، `whatsnew`، `opengl`، `rendererinfo`، `more`، `beep`، `commandwindow`، `printdlg`، `pagesetupdlg`، `exportsetupdlg`، `uiaxes`، `uitable`، `uitree`، `uiradiobutton`، `uispinner`، `uigauge`، `uilamp`، `uiknob`، `uiswitch`، `uitab`، `uitabgroup`، `uigridlayout`، `ishandle`، `ishghandle`، `findobj`، `gcbf`، `gcbo`، `gco`، `cla`، `movegui`، `inspect`، `uisave`، `uiload`، `uiwait`، `uiresume`، `shg`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۷۳ و ۷۷۴)
`doc`، `lookfor`، `helpwin`، `commandhistory`، `isstudent`، `mcc`، `deploytool`، `createDeploymentScript`، `ctfroot`، `isdeployed`، `ismcc`، `mcrversion`، `mcrinstaller`، `mbuild`، `libraryCompiler`، `productionServerCompiler`، `applicationCompiler`، `webAppCompiler`، `excelAddinCompiler`، `standaloneApplicationCompiler`، `javaPackageCompiler`، `cSharedLibraryCompiler`، `comComponentCompiler`، `pythonPackageCompiler`، `dotNetAssemblyCompiler`، `componentinfo`، `figToImStream`، `getmcruserdata`، `setmcruserdata`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۷۷ و ۷۷۸)
`cppSharedLibraryCompiler`، `productionServerArchiveCompiler`، `functiontests`، `testsuite`، `testrunner`، `runperf`، `verifyNotEqual`، `verifyLessThanOrEqual`، `verifyGreaterThanOrEqual`، `verifyNumElements`، `verifyInstanceOf`، `verifyWarning`، `verifyWarningFree`، `verifyReturnsTrue`، `verifyThat`، `verifyFail`، `verifyMatches`، `verifySameHandle`، `verifyNotSameHandle`، `assertTrue`، `assertFalse`، `assertNotEqual`، `assumeEqual`، `assumeTrue`، `fatalAssertEqual`، `fatalAssertTrue`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۸۱ و ۷۸۲)
`report`، `setedit`، `rptview`، `pptview`، `rptconvert`، `docview`، `rpt2api`، `localfunctions`، `assumeNotEqual`، `assumeLessThanOrEqual`، `assumeGreaterThanOrEqual`، `assumeNumElements`، `assumeInstanceOf`، `assumeWarning`، `assumeWarningFree`، `assumeReturnsTrue`، `assumeThat`، `assumeFail`، `assumeMatches`، `assumeSameHandle`، `assumeNotSameHandle`، `assumeFalse`، `assertLessThanOrEqual`، `assertGreaterThanOrEqual`، `assertNumElements`، `assertInstanceOf`، `assertWarning`، `assertWarningFree`، `assertReturnsTrue`، `assertThat`، `assertFail`، `assertMatches`، `assertSameHandle`، `assertNotSameHandle`، `fatalAssertNotEqual`، `fatalAssertLessThanOrEqual`، `fatalAssertGreaterThanOrEqual`، `fatalAssertNumElements`، `fatalAssertInstanceOf`، `fatalAssertWarning`، `fatalAssertWarningFree`، `fatalAssertReturnsTrue`، `fatalAssertThat`، `fatalAssertFail`، `fatalAssertMatches`، `fatalAssertSameHandle`، `fatalAssertNotSameHandle`، `fatalAssertFalse`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۸۵ و ۷۸۶)
`normalizeString`، `makeSingleLineText`، `capitalizeFirstChar`، `normalizeLinkID`، `findFile`، `polyspaceBugFinder`، `polyspaceCodeProver`، `polyspaceConfigure`، `polyspaceroot`، `polyspacesetup`، `pslinkoptions`، `pslinkrun`، `polyspacePackNGo`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۸۹ و ۷۹۰)
`polyspaceBugFinderServer`، `polyspaceCodeProverServer`، `polyspaceAutosar`، `pslinkfun`، `polyspaceArtifact`، `pslinkrunCrossRelease`، `sldvoptions`، `sldvrun`، `sldvcompat`، `sldvmakeharness`، `sldvmergeharness`، `sldvlogsignals`، `sldvruntest`، `sldvextract`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۹۳ و ۷۹۴)
`sldvreport`، `sldvruntestopts`، `sldvharnessopts`، `sldvmakefilter`، `sldvgencov`، `sldvgenspreadsheet`، `sldvtimer`، `sldvmergedata`، `sldvruncgvtest`، `plcgeneratecode`، `plcopenconfigset`، `plccoderpref`، `plcimportladder`، `plcladderlib`، `plcladderoption`، `plcloadtypes`، `plccleartypes`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۷۹۷ و ۷۹۸)
`plccoderdemos`، `plcgeneraterunnertb`، `slrealtime`، `slrtExplorer`، `slrtTETMonitor`، `slrtAppGenerator`، `slrtApplicationInspector`، `configureModelForTargetPlatform`، `getSTFName`، `setipaddr`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۰۱ و ۸۰۲)
`slrtLogViewer`، `slrtPerformanceAnalyzer`، `addTarget`، `removeTarget`، `getDefaultTargetName`، `slbuild`، `packNGo`، `codebuild`، `rtwrebuild`، `rtw_precompile_libs`، `addSignal`، `getSignal`، `getState`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۰۵ و ۸۰۶)
`getFunction`، `setFunction`، `removeSignal`، `setSignal`، `setState`، `getDataStore`، `setDataStore`، `getInport`، `getOutport`، `getModelParameter`، `getDataDefault`، `getFunctionDefault`، `setFunctionDefault`، `getDeploymentType`، `slciadvisor`، `checkCompatibility`، `setTopModel`، `setCodeFolder`، `setCodePlacement`، `setReportFolder`، `setShowReport`، `setGenerateCode`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۰۹ و ۸۱۰)
`fixIncompatibilities`، `setFollowModelLinks`، `setTerminateOnIncompatibility`، `addAttribute`، `addJustification`، `deleteAttribute`، `explore`، `getImplementationStatus`، `getVerificationStatus`، `importProfile`، `runTests`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۱۳ و ۸۱۴)
`createReferences`، `inspectAttribute`، `profiles`، `removeProfile`، `saveProfileMapping`، `updateAttribute`، `updateImplementationStatus`، `updateVerificationStatus`، `bloomberg`، `blp`، `bloombergHypermedia`، `fredrs`، `haver`، `haverview`، `datastreamws`، `cqg`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۱۷ و ۸۱۸)
`bloombergEMSX`، `haverdirect`، `wds`، `datascopeSelect`، `quandl`، `history`، `realtime`، `createOrder`، `instbond`، `instcbond`، `instcap`، `instfloor`، `instfixed`، `instfloat`، `instswap`، `instcf`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۲۱ و ۸۲۲)
`instasian`، `instbarrier`، `instswaption`، `instadd`، `instfind`، `instselect`، `intenvset`، `intenvget`، `varm`، `bayesvarm`، `normalbvarm`، `semiconjugateblm`، `diffuseblm`، `empiricalblm`، `customblm`، `mixconjugateblm`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۲۵ و ۸۲۶)
`mixsemiconjugateblm`، `msVAR`، `lagmatrix`، `price2ret`، `ret2price`، `gctest`، `lmctest`، `sampleroptions`، `hdlcosim`، `vsim`، `nclaunch`، `launchVCS`، `hdldaemon`، `pingHdlSim`، `waitForHdlClient`، `dec2mvl`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۲۹ و ۸۳۰)
`mvl2dec`، `notifyMatlabServer`، `hdlsimmatlab`، `hdlsimmatlabsysobj`، `matlabcp`، `matlabtb`، `vsimmatlab`، `vsimmatlabsysobj`، `newSignalIntegrityProject`، `SignalIntegrityProject`، `SignalIntegrityInterface`، `SignalIntegritySheet`، `SignalIntegritySimulation`، `SignalIntegrityWaveform`، `estimateStateye`، `tdr`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۳۳ و ۸۳۴)
`SignalIntegrityState`، `SignalIntegritySolutionSpace`، `bathtub`، `makeWave`، `sndr`، `plotStateye`، `plotAveragingResults`، `openSignalIntegrityKit`، `batteryCylindricalGeometry`، `batteryPouchGeometry`، `batteryPrismaticGeometry`، `batteryCell`، `batteryParallelAssembly`، `batteryModule`، `batteryModuleAssembly`، `batteryPack`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۳۷ و ۸۳۸)
`Cell`، `ParallelAssembly`، `Module`، `ModuleAssembly`، `Pack`، `CellModelBlock`، `CylindricalGeometry`، `PouchGeometry`، `phaseNoiseMeasure`، `phaseNoiseToJitter`، `inldnl`، `calibrateADC`، `calibrateDAC`، `timeDomainSignal2RiseTime`، `timeDomainSignal2FallTime`، `timeDomainSignal2DutyCycle`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۴۱ و ۸۴۲)
`adeinfo2msa`، `msaSessionUpdate`، `clockJitterMeasure`، `lockTimeMeasure`، `lowpassResample`، `interpExtrap`، `laplace2sos`، `ac0Reader`، `Fault`، `Conditional`، `Symbol`، `CutSet`، `Spreadsheet`، `SpreadsheetCell`، `SpreadsheetRow`، `FailureModel`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۴۶ و ۸۴۷)
`ChangeInformation`، `CellReference`، `DocumentFlag`، `FailureModelParameters`، `addBehavior`، `deleteBehavior`، `getAssociatedModel`، `getBehavior`، `fdesign`، `designmethods`، `designopts`، `firceqrip`، `firgr`، `designMultirateFIR`، `designLowpassFIR`، `designLowpassIIR`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۵۰ و ۸۵۱)
`designoptions`، `validstructures`، `setspecs`، `designFracDelayFIR`، `fircband`، `fireqint`، `firlpnorm`، `firpr2chfb`، `basebandTransceiver`، `basebandTransmitter`، `basebandReceiver`، `preambleDetector`، `energyDetector`، `radioConfigurations`، `stopTransmission`، `stopCapture`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۵۴ و ۸۵۵)
`captureOutputs`، `isCapturing`، `getRadioTime`، `referenceLockedStatus`، `hasGPSDO`، `gpsLockedStatus`، `setTimeNextPPS`، `usrp`، `raspi`، `i2cdev`، `spidev`، `serialdev`، `cameraboard`، `webcam`، `sensehat`، `raspilist`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۵۸ و ۸۵۹)
`showPins`، `writeLED`، `showLEDs`، `system`، `openShell`، `getFile`، `putFile`، `deleteFile`، `legoev3`، `motor`، `touchSensor`، `irSensor`، `gyroSensor`، `colorSensor`، `sonicSensor`، `readTouch`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۶۲ و ۸۶۳)
`writeLCD`، `clearLCD`، `readButton`، `writeStatusLight`، `readColor`، `readLightIntensity`، `readRotationAngle`، `readRotationRate`، `parrot`، `takeoff`، `land`، `abort`، `moveforward`، `turn`، `readHeight`، `camera`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۶۶ و ۸۶۷)
`moveback`، `movedown`، `moveleft`، `moveright`، `moveup`، `snapshot`، `closePreview`، `BatteryLevel`، `mobiledev`، `mobiledevlist`، `accellog`، `angvellog`، `magfieldlog`، `orientlog`، `poslog`، `discardlogs`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۷۰ و ۸۷۱)
`readMobileSensorData`، `readAudio`، `AccelerationSensorEnabled`، `AngularVelocitySensorEnabled`، `MagneticSensorEnabled`، `OrientationSensorEnabled`، `PositionSensorEnabled`، `Logging`، `beaglebone`، `showAllPins`، `configureDigitalPin`، `enableSerialPort`، `enableI2C`، `enableSPI`، `enablePWM`، `writePWMFrequency`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۷۴ و ۸۷۵)
`writeRead`، `BoardName`، `DeviceAddress`، `AvailableDigitalPins`، `AvailableAnalogPins`، `AvailablePWMPins`، `AvailableI2CBuses`، `AvailableSPIChannels`، `switchTarget`، `setDataDefault`، `setInport`، `setOutport`، `rsimgetrtp`، `rsimsetrtpparam`، `getModelVariantControl`، `setModelVariantControl`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۷۸ و ۸۷۹)
`setModelParameter`، `setDeploymentType`، `getModelVariantVariable`، `model_initialize`، `model_reset`، `model_step`، `model_terminate`، `getReferencedModelCodeDescriptor`، `slwebview`، `fillslwebview`، `fill`، `getExportDiagrams`، `getExportModels`، `createDiagramLink`، `createDiagramTwoWayLink`، `getReportObject`
`getExportSimulinkSubSystems`، `getExportStateflowDiagrams`، `createElementLink`، `createElementTwoWayLink`، `getExportStateflowCharts`، `getSlSfHandle`، `isCommented`، `traceSignal`، `simulationEnsembleDatastore`، `hashSimilarityModel`، `pairwiseSimilarityModel`، `residualSimilarityModel`، `exponentialDegradationModel`، `linearDegradationModel`، `covariateSurvivalModel`، `predictRUL`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۸۶ و ۸۸۷)
`findSimilar`، `diagnosticFeatures`، `meanDifferenceModel`، `rpmtrack`، `rainflow`، `pkurtosis`، `pentropy`، `modalfrf`، `ambgfun`، `pambgfun`، `azel2uvpat`، `uv2azelpat`، `azelcut2pat`، `circpol2pol`، `pol2circpol`، `dopsteeringvec`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۹۰ و ۸۹۱)
`stokes`، `rotpat`، `polellip`، `polratio`، `polloss`، `polsignature`، `local2globalcoord`، `global2localcoord`، `jetson`، `audiocapture`، `audioplayer`، `imageDisplay`، `velodynelidar`، `getCameraList`، `listAudioDevices`، `updatePeripheralInfo`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۹۴ و ۸۹۵)
`play`، `image`، `getL4TVersion`، `getPdkorSdkVersion`، `getDisplayEnvironment`، `setDisplayEnvironment`، `runExecutable`، `workspaceDir`، `createComponentAsModel`، `createCompositionAsModel`، `getComponentNames`، `importFromARXML`، `updateAUTOSARProperties`، `updateModel`، `autosar_ui_launch`، `autosar_ui_close`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۸۹۸ و ۸۹۹)
`updateArchitecturalData`، `getDataDefaults`، `getDataTransfer`، `getFunctionCaller`، `mapFunctionCaller`، `overflowed`، `addPackageableElement`، `getClassName`، `createArchitectureModel`، `createArchitectureSubsystem`، `inlineComponent`، `smartConnect`، `getUnconnectedPorts`، `getQualifiedName`، `addParameter`، `resetToDefault`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۰۲ و ۹۰۳)
`linkToModel`، `addComponent`، `getComponent`، `addPort`، `getPort`، `getConnectorTo`، `setName`، `getShown`، `smnew`، `smimport`، `smexportonshape`، `addConnector`، `compile`، `componentPaths`، `connectVia`، `makeBlockDiagram`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۰۶ و ۹۰۷)
`sm_lib`، `component`، `removeConnector`، `addFrame`، `plotStructure`، `computeState`، `visualize`، `jointPrimitivePaths`، `fitlookupn`، `calibratepmsm`، `xregstatsmodel`، `mbcproject`، `mbcrunner`، `cage`، `AddConstraint`، `ConstrainedGenerate`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۱۰ و ۹۱۱)
`Augment`، `AddFilter`، `AddVariable`، `CopyData`، `AddDesign`، `CreateData`، `CreateTestplan`، `ValidationRMSE`، `socModelAnalyzer`، `socFunctionAnalyzer`، `socAlgorithmAnalyzerReport`، `socExportReferenceDesign`، `socTaskSchedulability`، `socCreateModel`، `socModelBuilder`، `socSDCardImage`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۱۴ و ۹۱۵)
`socWriteSDCardImage`، `socHardwareUsage`، `socTaskTimes`، `socHardwareBoard`، `socIPCore`، `socModelCreator`، `soc_blockset_profile`، `socMemoryProfiler`، `MLPutMatrix`، `MLPutVar`، `MLGetMatrix`، `MLGetVar`، `MLPutRanges`، `MLEvalString`، `MLGetFigure`، `MatlabRequest`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۱۸ و ۹۱۹)
`MLAppendMatrix`، `MLOpen`، `MLClose`، `MLDeleteMatrix`، `MLShowMatlabErrors`، `MLAutoStart`، `MLStartDir`، `MLUseFullDesktop`، `dlquantizer`، `dlquantizationOptions`، `deploy`، `activations`، `validateConnection`، `getBuildInfo`، `estimatePerformance`، `estimateResources`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۲۲ و ۹۲۳)
`loadInfoFromPlugin`، `saveBitstreamInfoFile`، `getStatusRegisterList`، `readStatusRegister`، `getExpectedPaddedInputData`، `getUnpaddedOutputData`، `buildCalibrationBitstream`، `deployCalibrationBitstream`، `sscnew`، `sscnewfile`، `sscbuild`، `sscmirror`، `sscprotect`، `sscclean`، `sscexplore`، `sscprintzcs`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۲۶ و ۹۲۷)
`ssc_build`، `ssc_mirror`، `ssc_protect`، `sl_postprocess`، `ssc_clean`، `ssc_update`، `subsystem2ssc`، `ssc_new`، `kncSuspension`، `tireData`، `coordinateTransform`، `crop`، `tireModel`، `compute`، `convert`، `virtualVehicleComposer`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۳۰ و ۹۳۱)
`ASim3dActor`، `ReadSimulation3DMessage`، `Sim3dRelease`، `Sim3dSetup`، `Sim3dStep`، `StartSimulation3DMessageReader`، `WriteSimulation3DMessage`، `copyExampleSim3dProject`، `mdfInfo`، `mdfChannelGroupInfo`، `mdfChannelInfo`، `mdfRead`، `mdfSaveAttachment`، `mdfSort`، `mdfFinalize`، `mdfVisualize`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۳۴ و ۹۳۵)
`mdf`، `channelList`، `saveAttachment`، `mdfDatastore`، `partition`، `numpartitions`، `mdfWrite`، `mdfCreate`، `codegen`، `gpucoder`، `cudaMemoryManager`، `half`، `selectdata`، `stencilfun`، `analyzeNetworkForCodegen`، `cnncodegen`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۳۸ و ۹۳۹)
`gpuPerformanceAnalyzer`، `gpuprofile`، `freeUnusedMemory`، `gpucoderSetup`، `checkGpuInstall`، `gpuConfig`، `DeepLearningConfig`، `loadDeepLearningNetwork`، `loadSystem`، `createSimulationInput`، `createTemporaryFolder`، `assumeSignalsMatch`، `assertSignalsMatch`، `fatalAssertSignalsMatch`، `verifySignalsMatch`، `addModelCoverage`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۴۲ و ۹۴۳)
`addSimulinkTestResults`، `createTestForComponent`، `createTestsFromModel`، `copyTests`، `moveTests`، `getTestFiles`، `BaselineCriteria`، `EquivalenceCriteria`، `restore`، `evalRequirement`، `prepareToDeploy`، `updateIOData`، `combine`، `removeParameter`، `setDistribution`، `setValues`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۴۶ و ۹۴۷)
`createSimulator`، `setEstimatedValues`، `getParameterFromModel`، `getStateFromModel`، `getValueFromModel`، `setValueInModel`، `getModelDependencies`، `OptimizeOptions`، `roadrunner`، `roadrunnerSetup`، `newScene`، `openScene`، `saveScene`، `importScene`، `exportScene`، `newScenario`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۵۰ و ۹۵۱)
`status`، `getAPIPort`، `getCoSimPort`، `changeWorldSettings`، `openScenario`، `saveScenario`، `exportCustomFormat`، `importScenario`، `kafkaStream`، `inMemoryStream`، `testStream`، `readtimetable`، `writetimetable`، `seek`، `eventStreamProcessor`، `package`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۵۴ و ۹۵۵)
`identifyingName`، `eventStreamImportOptions`، `ImportOptions`، `getvartype`، `setvartype`، `detectExportOptions`، `ExportOptions`، `readevents`، `findsdr`، `configurePlutoRadio`، `findPlutoRadio`، `sdrdev`، `sdrrx`، `sdrtx`، `designCustomFilter`، `transmitRepeat`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۵۸ و ۹۵۹)
`RadioID`، `CenterFrequency`، `BasebandSampleRate`، `Gain`، `SamplesPerFrame`، `OutputDataType`، `ShowAdvancedProperties`، `FrequencyCorrection`، `studentTeacherAnomalyDetector`، `fastFlowAnomalyDetector`، `patchCoreAnomalyDetector`، `fcddAnomalyDetector`، `caliper`، `fitcircle`، `shapemodel`، `matchshape`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۶۲ و ۹۶۳)
`anomalyMap`، `percentileNormalizer`، `anomalyMapOverlay`، `viewAnomalyDetectionResults`، `anomalyThreshold`، `evaluateAnomalyDetection`، `anomalyDetectionMetrics`، `uicaliper`، `wirelessNetworkSimulator`، `networkTrafficOnOff`، `networkTrafficVoIP`، `networkTrafficVideoConference`، `networkTrafficFTP`، `networkTrafficFTPModel1`، `nodeMobilityRandomWalk`، `nodeMobilityRandomWaypoint`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۶۶ و ۹۶۷)
`nodeMobilityConstantVelocity`، `wirelessPacket`، `nodePositionRandom`، `nodePositionGrid`، `nrGNB`، `nrUE`، `wirelessNetworkViewer`، `wirelessNetworkEventTracer`، `createMat`، `createUMat`، `getBasePtr`، `getImage`، `keyPointsToStruct`، `rectToBbox`، `ocvCheckFeaturePointsStruct`، `ocvStructToKeyPoints`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۷۰ و ۹۷۱)
`ocvKeyPointsToStruct`، `ocvMxArrayToCvRect`، `ocvCvRectToMxArray`، `ocvCvBox2DToMxArray`، `ocvMxArrayFromPoints2f`، `clibArray`، `underlyingValue`، `mexOpenCV`، `mmWaveRadar`، `mmWaveRadarSetup`، `sendCommand`، `dca1000`، `startRecording`، `stopRecording`، `isRecording`، `dca1000FileReader`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۷۴ و ۹۷۵)
`hasData`، `updateProcessingChain`، `ConfigPort`، `DataPort`، `ConfigFile`، `RecordLocation`، `NumDataCubes`، `CurrentPosition`، `Neo4jConnect`، `neo4j`، `nodeLabels`، `relationTypes`، `propertyKeys`، `searchNodeByID`، `searchNode`، `searchRelation`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۷۸ و ۹۷۹)
`searchRelationByID`، `searchGraph`، `addNodeLabel`، `removeNodeLabel`، `removeNodeProperty`، `removeRelationProperty`، `setNodeProperty`، `setRelationProperty`، `afclient`، `listDatabases`، `selectDatabase`، `getElement`، `getAttributes`، `piclient`، `tags`، `viewer`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۸۲ و ۹۸۳)
`findElementByName`، `findElementByPath`، `findElementByTemplate`، `findAttributeByPath`، `getRootElements`، `listSupportedUnits`، `hypercube`، `imhypercube`، `geohypercube`، `multicube`، `immulticube`، `geomulticube`، `enviwrite`، `enviinfo`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۸۶ و ۹۸۷)
`assignData`، `cropData`، `selectBands`، `removeBands`، `resampleBands`، `colorize`، `apply`، `denoiseNGMeet`، `qubo`، `quboResult`، `tabuSearch`، `tabuSearchResult`، `qaoaResult`، `evaluateObjective`، `maxcut2qubo`، `knapsack2qubo`

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۹۹۰ و ۹۹۱)
`tsp2qubo`، `qubo2ising`، `quboResult2knapsack`، `quboResult2tsp`، `quantumCircuit`، `querystates`، `hGate`، `cxGate`، `squeezenet`، `googlenet`، `inceptionv3`، `densenet201`، `mobilenetv2`، `resnet18`، `resnet50`، `resnet101`

## نمایهٔ توابع برنامهٔ دوم (گام ۱۰۵۹)
`ruralpostman`

## نمایهٔ توابع برنامهٔ دوم (گام ۱۰۶۴)
`dialaride`

## نمایهٔ توابع برنامهٔ دوم (گام ۱۰۶۹)
`truckdrone`

## نمایهٔ توابع برنامهٔ دوم (گام ۱۰۷۵)
`orienteer`

## نمایهٔ توابع برنامهٔ دوم (گام ۱۰۹۱)

`cutstock` — برش انباری یک‌بعدی با تولید ستون گیل‌مور–گوموری و کران LP؛ نمونهٔ درسی در `samples/ie-course/cutstock1091.m`.
`fleetassign` — تخصیص دقیق ناوگان هواپیما به پروازها با MILP زمان–مکان و کران LP؛ نمونهٔ درسی در `samples/ie-course/fleetassign1096.m`.
`gateassign` — تخصیص دقیق گیت فرودگاه به پروازها با MILP گراف تعارض و کران LP؛ نمونهٔ درسی در `samples/ie-course/gateassign1101.m`.
`blockreloc` — جابه‌جایی بلوکی کانتینر در محوطه با بهینهٔ دقیق A* و کران پذیرفتنی؛ نمونهٔ درسی در `samples/ie-course/blockreloc1107.m`.
`pitclosure` — حد نهایی معدن روباز به‌صورت بستار بیشینهٔ گراف جهت‌دار با کاهش پیکار به برش کمینه؛ گزارش در `notes/ie1112-fa.md`.
`invroute` — مسیریابی موجودی دقیق با DP لایه‌ای بر بردار موجودی و تور Held-Karp؛ نمونهٔ درسی در `samples/ie-course/invroute1117.m`.
`edgecount` — شمار یال‌های گراف یا دی‌گراف، با یال‌های چندگانه و پادموازی.
`biconncomp` — مؤلفه‌های دوهمبند گراف بی‌جهت.
`transclosure` — بستار تراگذری دی‌گراف.
`transreduction` — کاهش تراگذری دی‌گراف.

## نمایهٔ توابع برنامهٔ دوم (گام‌های ۱۱۱۹ و ۱۱۲۲ و ۱۱۲۴ و ۱۱۲۷)
`minlatency` — [route, arrivals, total, info] = minlatency(coords, weights, service, params)
`tripchain` — [succ, fleet, deadhead, info] = tripchain(trips, params)
`buttap` — buttap(n) نمونهٔ آنالوگ باترورث: [z,p,k] = buttap(n)
`cheb1ap` — cheb1ap(n,Rp) نمونهٔ آنالوگ چبیشف نوع ۱
`cheb2ap` — cheb2ap(n,Rs) نمونهٔ آنالوگ چبیشف نوع ۲
`ellipap` — ellipap(n,Rp,Rs) نمونهٔ آنالوگ بیضوی
`lp2lp` — lp2lp(b,a,Wo) تبدیل پایین‌گذر آنالوگ به پایین‌گذر
`lp2hp` — lp2hp(b,a,Wo) تبدیل پایین‌گذر آنالوگ به بالاگذر
`lp2bp` — lp2bp(b,a,Wo,Bw) تبدیل پایین‌گذر به میان‌گذر
`lp2bs` — lp2bs(b,a,Wo,Bw) تبدیل پایین‌گذر به میان‌نگذر
`prony` — [b,a] = prony(h,nb,na) روش پرونی
`stmcb` — [b,a] = stmcb(h,nb,na) تکرار استیگلیتز-مک‌براید
`impinvar` — [bz,az] = impinvar(b,a,fs) ناوردایی ضربه
`tf2latc` — [k,v] = tf2latc(b,a) صورت شبکه‌ای/نردبانی
`latc2tf` — [b,a] = latc2tf(k,v) از شبکه‌ای به تابع تبدیل
`schurrc` — [k,e] = schurrc(r) ضرایب بازتاب از خودهمبستگی
`durbin` — [a,e,k] = durbin(r,n) بازگشت لوینسون-دوربین
`zerophase` — [hr,w] = zerophase(b,a,n) پاسخ فاز صفر
`impzlength` — len = impzlength(b,a) طول مؤثر پاسخ ضربه
`iirnotch` — [b,a] = iirnotch(wo,bw) فیلتر شکافی آی‌آی‌آر
`iirpeak` — [b,a] = iirpeak(wo,bw) فیلتر قله‌ای آی‌آی‌آر
`iircomb` — [b,a] = iircomb(n,bw,type) فیلتر شانه‌ای
`firgauss` — b = firgauss(k,n) فیلتر گاوسی از آبشار جعبه‌ای
`cfirpm` — b = cfirpm(n,f,a) طراحی FIR هم‌موج مختلط و غیرخطی‌فاز؛ [b,delta,opt] = cfirpm(n,f,{@multiband,a},w,sym)
`fircls` — b = fircls(n,f,amp,up,lo) طراحی FIR چندباندی کمترین مربعات مقید
`fircls1` — b = fircls1(n,wo,dp,ds) طراحی FIR پایین‌گذر کمترین مربعات مقید؛ 'high' برای بالاگذر
`designfilt` — d = designfilt(resp,Name,Value) طراحی فیلتر دیجیتال؛ resp چون 'lowpassfir' و 'lowpassiir'
`multistart` — ms = multistart() حل‌گر چندآغازه (MultiStart)؛ [x,fval] = run(ms,problem,k)
`globalsearch` — gs = globalsearch() جست‌وجوی سراسری (GlobalSearch)؛ [x,fval] = run(gs,problem)
`optimvar` — x = optimvar('x','LowerBound',0) متغیر مسئله‌محور؛ prob.Objective = (x-2)^2
`optimproblem` — prob = optimproblem مسئلهٔ مسئله‌محور؛ sol = solve(prob,x0)
`shipconsol` — [loads, trucks, total, info] = shipconsol(orders, params) تجمیع محموله و اعزام دقیق
`carseq` — [seq, cost, info] = carseq(models, weights) توالی‌سازی دقیق خط مونتاژ مدل‌مخلوط
`shelfspace` — [alloc, profit, info] = shelfspace(products, shelf) تخصیص دقیق فضای قفسهٔ خرده‌فروشی با آستانهٔ دیده‌شدن
`stembuck` — [cuts, value, info] = stembuck(diameter, products, defect) برش بهینهٔ تنهٔ درخت با برنامه‌ریزی پویا؛ نمونهٔ درسی در `samples/ie-course/stembuck1155.m`
`crewpair` — [plan, cost, npair] = crewpair(legs, params) جفت‌سازی دقیق خدمهٔ پرواز با DP زیرمجموعه؛ نمونهٔ درسی در `samples/ie-course/crewpair1161.m`
`vaccalloc` — [alloc, benefit, used] = vaccalloc(regions, params)
`repairkit` — [stock, cost, wused, vused] = repairkit(parts, caps)
`emptyrepo` — [cost, leased, moved, leftover, lease, moves] = emptyrepo(supply, demand, laneCost, laneCap, params) بازموقعیت‌دهی دقیق کانتینر خالی؛ نمونهٔ درسی در `samples/ie-course/emptyrepo1180.m`
`kidneyx` — تبادل دقیق کلیه با بسته‌بندی چرخه (DP زیرمجموعه)؛ نمونهٔ درسی در `samples/ie-course/kidneyx1187.m`
`greenwave` — موج سبز دقیق دوطرفهٔ شریانی (هماهنگی آفست چراغ‌ها به سبک MAXBAND، شاخه‌وکران دقیق)
`prob2struct` — problem = prob2struct(prob) ساختار حل‌گر مسئلهٔ مسئله‌محور؛ [x,fval] = fmincon(problem)
`optimconstr` — cons = optimconstr(m,n) آرایهٔ قید مسئله‌محور خالی (OptimizationConstraint)
`rsindex` — RSI = rsindex(Data,WindowSize) شاخص قدرت نسبی وایلدر (پیش‌فرض ۱۴)
`macd` — [MACDLine,SignalLine,MACDHist] = macd(Data,ShortPeriod,LongPeriod,SignalPeriod)
`bollinger` — [Mid,Upper,Lower] = bollinger(Data,WindowSize,NumStd) باندهای بولینگر
`stochosc` — [PercentK,PercentD] = stochosc(High,Low,Close,WindowSize) نوسان‌ساز تصادفی
`willpctr` — PercentR = willpctr(High,Low,Close,WindowSize) ویلیامز %R
`negvolidx` — Index = negvolidx(Close,Volume) شاخص حجم منفی
`posvolidx` — Index = posvolidx(Close,Volume) شاخص حجم مثبت
`onbalvol` — OBV = onbalvol(Close,Volume) حجم متوازن
`chaikosc` — Oscillator = chaikosc(High,Low,Close,Volume,ShortPeriod,LongPeriod) نوسان‌ساز چایکین
`chaikvolat` — Volatility = chaikvolat(High,Low,WindowSize,RateOfChange) نوسان چایکین
`tsaccel` — Acceleration = tsaccel(Data,WindowSize) شتاب سری زمانی
`tsmom` — Momentum = tsmom(Data,WindowSize) مومنتوم سری زمانی
`williamsad` — AD = williamsad(High,Low,Close) انباشت/توزیع ویلیامز
`hhigh` — HighestHigh = hhigh(High,WindowSize) بیشینهٔ غلتان
`llow` — LowestLow = llow(Low,WindowSize) کمینهٔ غلتان
`medprice` — MedianPrice = medprice(High,Low) قیمت میانی
`typprice` — TypicalPrice = typprice(High,Low,Close) قیمت نمونه‌ای
`tpvi` — TPVI = tpvi(Close,Volume,WindowSize) شاخص حجم تیک
`trix` — TRIX = trix(Data,WindowSize) میانگین متحرک سه‌گانهٔ نمایی
`adline` — ADLine = adline(High,Low,Close,Volume) خط انباشت/توزیع
`adosc` — Oscillator = adosc(High,Low,Close,Volume,ShortPeriod,LongPeriod) نوسان‌ساز انباشت/توزیع
`aroon` — [AroonUp,AroonDown] = aroon(High,Low,WindowSize) شاخص آرون
`diridx` — [ADX,PDI,MDI] = diridx(High,Low,Close,WindowSize) شاخص جهت‌دار
`dirmov` — [PDI,MDI] = dirmov(High,Low,Close,WindowSize) حرکت جهت‌دار
`zbtprice` — [ZeroRates,CurveDates] = zbtprice(BondData,Settle,Compounding,Basis) بوت‌استرپ منحنی صفر از قیمت اوراق
`zbtyield` — [ZeroRates,CurveDates] = zbtyield(BondData,Settle,Compounding,Basis) بوت‌استرپ منحنی صفر از بازده اوراق
`zero2disc` — DiscRates = zero2disc(ZeroData,Settle,Compounding,Basis) نرخ صفر به تنزیل
`disc2zero` — ZeroRates = disc2zero(DiscData,Settle,Compounding,Basis) تنزیل به نرخ صفر
`zero2fwd` — ForwardRates = zero2fwd(ZeroData,Settle,Compounding,Basis) نرخ صفر به آتی
`fwd2zero` — ZeroRates = fwd2zero(ForwardData,Settle,Compounding,Basis) نرخ آتی به صفر
`zero2pyld` — ParYields = zero2pyld(ZeroData,Settle,Compounding,Basis) نرخ صفر به بازده هم‌ارز
`pyld2zero` — ZeroRates = pyld2zero(ParYieldData,Settle,Compounding,Basis) بازده هم‌ارز به نرخ صفر
`tbl2bond` — BondData = tbl2bond(TBillData,Settle,Compounding,Basis) اسناد خزانه به دادهٔ اوراق
`tr2bonds` — BondData = tr2bonds(TreasuryData,Settle,Compounding,Basis) دادهٔ خزانه به دادهٔ اوراق
`optstockbycrr` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`optstockbybks` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`optstockbylr` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`optstockbyrgw` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`optstockbytt` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`optstockbyfd` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`optstockbysensbyfd` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`asianbyls` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`asianbybks` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`barrierbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`lookbackbybks` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`spreadbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`swapbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`capbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`floorbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`bondbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`swaptionbybks` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`instoptstock` — ابزار/قیمت‌گذاری مشتقهٔ نرخ بهره و سهام؛ صورت عددی در یادداشت گام ۱۱۵۸ مستند است
`eurprice` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`amprice` — قیمت‌گذاری درختی/اگزوتیک مشتقه؛ هستهٔ عددی (Price,Strike,Rate,Time,Volatility,OptClass) و مشخصات RateSpec/StockSpec/OptSpec پذیرفته است
`iopzmap` — iopzmap(sys) قطب و صفر هر کانال ورودی/خروجی را رسم می‌کند (رندر متنی تراز).
`pzplot` — pzplot(sys) نمودار قطب-صفر را رسم می‌کند (رندر متنی تراز).
`rlocusplot` — rlocusplot(sys) مکان ریشه‌ها را رسم می‌کند (رندر متنی تراز).
`stepplot` — stepplot(sys[,t]) پاسخ پله را رسم می‌کند (رندر متنی تراز).
`impulseplot` — impulseplot(sys[,t]) پاسخ ضربه را رسم می‌کند (رندر متنی تراز).
`initialplot` — initialplot(sys,x0) پاسخ حالت اولیه را رسم می‌کند (رندر متنی تراز).
`lsimplot` — lsimplot(sys,u,t) پاسخ ورودی دلخواه را رسم می‌کند (رندر متنی تراز).
`bodeplot` — bodeplot(sys[,w]) اندازه و فاز بود را در دو زیرنمودار رسم می‌کند (رندر متنی تراز).
`nyquistplot` — nyquistplot(sys) نمودار نایکویست را رسم می‌کند (رندر متنی تراز).
`nicholsplot` — nicholsplot(sys) نمودار نیکولز را رسم می‌کند (رندر متنی تراز).
`sigmaplot` — sigmaplot(sys) مقدارهای تکین را رسم می‌کند (رندر متنی تراز).
`marginplot` — marginplot(sys) بود را با حاشیه‌های بهره و فاز رسم می‌کند (رندر متنی تراز).
`pidtuneOptions` — opt = pidtuneOptions('PhaseMargin',60,'DesignFocus','balanced','NumUnstablePoles',0) گزینه‌های pidtune است.
`TuningGoal` — TuningGoal('Gain',input,output,maxgain) و هدف‌های هم‌خانواده برای systune؛ در تراز ساختار هدف برمی‌گرداند.
`hinfstruct` — [CL,gamma,info] = hinfstruct(CL0) تنظیم ساخت‌یافته؛ در تراز بر systune تکیه دارد و gamma نرم H-infinity حلقهٔ تنظیم‌شده است.
`usample` — [samples,values] = usample(sys,N) نمونه‌های تصادفی سامانهٔ نامطمئن در بازهٔ بلوک‌ها است.
`usubs` — usubs(sys,'a',value,...) جایگذاری مقدار بلوک نامطمئن است؛ بلوک‌های باقی‌مانده نامطمئن می‌مانند.
`ucover` — [Usys,Info] = ucover(Parray,Pnom,orderWt,type) پوشش عدم‌قطعیت ضربی یا جمعی آرایهٔ مدل حول مدل نامی است (SISO).
`getNominal` — getNominal(sys) مدل نامی سامانهٔ نامطمئن است.
`getUncertainty` — getUncertainty(sys) ساختار بلوک‌های نامطمئن است.
`balancmr` — [rsys,redinfo] = balancmr(sys,order) برش متوازن با کران خطای 2*sum مقدارهای تکین حذف‌شده است.
`dlqe` — [M,P,Z,E] = dlqe(A,G,C,Q,R[,S]) برآوردگر کالمن گسسته است؛ G تهی یعنی همانی.
`nanmean` — nanmean(x[,dim]) میانگین با چشم‌پوشی از NaN است.
`nanmedian` — nanmedian(x[,dim]) میانه با چشم‌پوشی از NaN است.
`nansum` — nansum(x[,dim]) جمع با چشم‌پوشی از NaN است.
`nanstd` — nanstd(x[,w,dim]) انحراف معیار با چشم‌پوشی از NaN است.
`nanvar` — nanvar(x[,w,dim]) واریانس با چشم‌پوشی از NaN است.
`nanmin` — nanmin(x[,y,dim]) کمینه با چشم‌پوشی از NaN است.
`nanmax` — nanmax(x[,y,dim]) بیشینه با چشم‌پوشی از NaN است.
`nanquantile` — nanquantile(x,p[,dim]) چندک با چشم‌پوشی از NaN است.
`nancov` — nancov(x[,y]) کوواریانس با حذف سطری NaN است.
`tiedrank` — tiedrank(x) رتبهٔ میانگین گره‌ها است و NaN رتبهٔ NaN می‌گیرد.
`vecnorm` — vecnorm(A) نرم هر ستون و vecnorm(A,p,dim) نرم بردارها در بُعد dim است.
`sylvester` — sylvester(A,B,C) معادلهٔ AX+XB=C را حل می‌کند.
`isflat` — isflat(SE) تخت‌بودن عنصر ساختاری را می‌گوید.
`graycomatrix` — graycomatrix(I,'Offset',[0 1],'NumLevels',8) ماتریس هم‌رخدادی سطح خاکستری است.
`graycoprops` — graycoprops(glcm) ویژگی‌های Contrast و Correlation و Energy و Homogeneity را می‌دهد.
`isgray` — isgray(A) تصویر خاکستری‌بودن ورودی را می‌گوید.
`isrgb` — isrgb(A) تصویر رنگی RGB بودن ورودی را می‌گوید.
`isind` — isind(X) یا isind(X,map) تصویر نمایه‌ای‌بودن را می‌گوید.
`isbw` — isbw(A) تصویر دودویی‌بودن ورودی را می‌گوید.
`makecform` — makecform('srgb2lab') ساختار تبدیل رنگ می‌سازد.
`applycform` — applycform(I,cform) تبدیل رنگ ساختار را بر تصویر اعمال می‌کند.
`imcontour` — imcontour(I,n) ماتریس خطوط تراز تصویر است.
`bwferet` — bwferet(BW) قطرهای فرهٔ اشیا با زاویه و مختصات است.
`bwulterode` — bwulterode(BW) فرسایش نهایی، بیشینه‌های منطقه‌ای تبدیل فاصله است.
`imdistline` — imdistline(x,y) ساختار Position و Distance ابزار اندازه‌گیری فاصله است.
`randomCropWindow2d` — randomCropWindow2d(inputSize,targetSize) پنجرهٔ برش تصادفی با XLimits و YLimits است.
`randomWindow2d` — randomWindow2d(inputSize,windowSize) پنجرهٔ تصادفی با XLimits و YLimits است.
`centerCropWindow3d` — centerCropWindow3d(inputSize,targetSize) پنجرهٔ برش مرکزی سه‌بعدی با XLimits و YLimits و ZLimits است.
`cusum` — cusum(x,climit,mshift,tmean,tdev) نمودار کنترل مجموع تجمعی است؛ [iupper,ilower,uppersum,lowersum] نخستین شاخص نقض و دنباله‌های مجموع بالا و پایین را می‌دهد.
`daugment` — daugment(startdes,nruns,model) طرح موجود را با تبادل مختصاتی D-بهینه بزرگ می‌کند و سطرهای اصلی را ثابت نگه می‌دارد.
