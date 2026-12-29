% Holt-Winters triple exponential smoothing:
% 48 months of synthetic demand, 36 to fit and
% 12 held out, additive and multiplicative
% seasonal forms fitted by grid search over
% alpha, beta, gamma in {0.05, 0.15, 0.25,
% 0.45, 0.65, 0.75, 0.95} (343 combinations
% each), against naive, seasonal
% naive, simple exponential smoothing and Holt
% linear trend.  Then parameter sensitivity,
% textbook fixed parameters, promotion-spike
% contamination, a level shift, a trend stop,
% damped trend, a 24-month short series, a
% refit on all 48 months forecasting months
% 49-60, and crude sqrt(h) prediction intervals.
%
% The course set had forecast.m (moving average,
% simple smoothing, linear trend) and croston.m
% (intermittent demand), but no seasonal
% exponential smoothing: no level-trend-seasonal
% recursion, no additive-versus-multiplicative
% choice, no grid search with a held-out year.
% This is that workflow.
%
% References: Holt (1957) and Winters (1960)
% for the recursions; Hyndman and Athanasopoulos,
% Forecasting: Principles and Practice, for the
% additive/multiplicative forms and damped
% trend.  Every number here is synthetic and
% labelled as such: the demand series was built
% with an additive seasonal pattern, a steady
% trend and bounded noise, so the deck is
% stacked in favour of the additive form and
% the comparison proves the mechanics, not that
% additive beats multiplicative in general.
% Initialisation is centred: the level at month
% 12 is the first-year mean plus 5.5 times the
% initial trend (second-year mean minus
% first-year mean, over 12), and each seasonal
% index is the first-year deviation from that
% centred line -- so the initial trend already
% uses the second year, and the one-step fits
% for months 13-24 are not pure out-of-sample.
%
% The fit.  Additive wins the grid at the
% boundary alpha = beta = 0.05, gamma = 0.15,
% SSE 1524.71 over months 13-36 (train RMSE
% 7.97), and the held-out year RMSE 6.47, MAD
% 5.78, MAPE 1.80 percent, bias +0.78.
% Multiplicative (0.05, 0.05, 0.45) reaches SSE
% 2500.60 and held-out RMSE 10.64 -- the wrong
% seasonal form costs 65 percent more error on
% data whose seasonal swing does not grow with
% the level.  Seasonal naive held-out RMSE is
% 33.50 (it misses a full year of trend, bias
% +32.25), simple smoothing 65.34, naive 66.10,
% and Holt without a seasonal term is a
% catastrophe: its grid optimum (0.75, 0.95)
% chases the December trough into a trend of
% -16.22 per month and a held-out RMSE of
% 180.77, worse than forecasting zero growth
% by an order of magnitude.  A seasonal series
% fed to a non-seasonal trend model does not
% degrade gracefully; it inverts.
%
% Identification is weak.  Alpha and beta sit
% on the grid boundary, the runner-up additive
% combination is only 0.25 percent worse in
% SSE, and sweeping beta from 0.05 to 0.8 at
% the optimum moves SSE from 1524.71 to only
% 1558.63 (+2.2 percent): the trend smoothing
% constant is nearly unidentified because the
% centred initialisation already hands the
% recursion a good trend.  Textbook fixed
% parameters (0.2, 0.1, 0.1) give held-out RMSE
% 6.78, almost the grid optimum's 6.47, while
% aggressive parameters (0.5, 0.3, 0.5) double
% it to 13.83.  Grid search here buys little
% over sane defaults and its boundary optimum
% must not be read as truth about the process.
%
% Honest failures.  (1) One promotion spike of
% +150 in month 31 (July, year 3), fitted with
% the same parameters, inflates July's seasonal
% index from 43.42 to 65.92 and next July's
% forecast from 365.0 to 396.7; held-out RMSE
% nearly doubles to 12.14, and re-running the
% grid search on the contaminated series drives
% gamma to 0.95 -- the optimiser learns to
% chase the spike.  Exponential smoothing has
% no outlier defence; one event is smeared into
% level, trend and that month's seasonal index
% for years.  (2) A 15 percent level drop in
% the held-out year (a lost customer, a
% competitor) leaves bias about -47 and RMSE
% about 48: the model extrapolates the old
% regime with full confidence, and the crude
% 95 percent interval at h = 12, half-width
% 54.1 on the clean fit, covers the clean year
% 12/12 only by being 18 percent of the
% forecast wide.  (3) Damping the trend
% (phi = 0.9) hurts here, held-out RMSE 10.69
% against 6.47, because the trend is real; but
% if the trend stopped, the undamped forecast
% overshoots month 12 by 12 * 2.589 = 31.07.
% Damping is insurance priced in bias, and this
% synthetic series cannot tell you whether to
% buy it.  (4) The 24-month short series
% forecasts months 25-36 at RMSE 4.64, better
% than the 36-month fit forecasts its year --
% luck on a stable synthetic process plus an
% initialisation that already consumed year 2,
% not evidence that two seasons suffice -- and
% at 24 months gamma is exactly unidentified,
% since no month is ever forecast twice, so
% its grid value there is arbitrary.
%
% Refit on all 48 months (grid optimum gamma
% rises to 0.25) forecasts months 49-60 from
% 286.4 in January to a July peak of 399.3,
% residual sigma 7.48.
%
% Printed, in order: 18 header numbers (months,
% train months, test months, period, train
% mean, test mean, minimum, maximum, initial
% level, initial trend, additive alpha/beta/
% gamma/SSE, multiplicative alpha/beta/gamma/
% SSE).  Then 48 data rows (t, demand, month
% of year, test flag).  Then 24 additive fit
% rows for months 13-36 (t, demand, one-step
% forecast, residual, level, trend, seasonal
% index after update).  Then 12 seasonal rows
% (month, additive final, multiplicative final,
% additive initial, multiplicative initial).
% Then 6 model rows (id, train errors counted,
% train RMSE/MAD/bias, test RMSE/MAD/MAPE
% percent/bias) for naive, seasonal naive,
% simple smoothing, Holt, Holt-Winters
% additive, Holt-Winters multiplicative --
% train errors run months 2-36 for the
% non-seasonal models and 13-36 for the
% seasonal ones, as the count column states.
% Then 12 holdout rows (t, demand, additive,
% multiplicative and seasonal-naive forecasts,
% the three residuals).  Then the 48-month
% refit row (alpha, beta, gamma, SSE, level,
% trend, sigma) and 12 future rows (h, month,
% forecast, lower, upper, half-width).  Then
% 18 sensitivity rows (parameter id 1/2/3 for
% alpha/beta/gamma, value, SSE, test RMSE),
% 4 fixed-parameter rows (id, alpha, beta,
% gamma, SSE, test RMSE, test bias), 3 spike
% rows (id, spike month t, delta, SSE at fixed
% parameters, that month's seasonal index
% after, forecast for that month, test RMSE,
% re-grid gamma, re-grid SSE), 4 regime rows
% (id, test RMSE, MAD, bias, month-12 forecast)
% for level shift -15 percent, trend stop,
% damped phi 0.9, damped phi 0.8, the
% short-series row (train months, alpha, beta,
% gamma, SSE, next-year RMSE, bias), the
% interval row (sigma, coverage count,
% half-widths at h = 1, 6, 12), and finally
% ten boolean checks.

y = [164, 170, 206, 219, 237, 269, 270, 275, 258, 230, ...
     222, 205, 188, 214, 224, 257, 272, 288, 314, 299, ...
     288, 271, 239, 246, 219, 237, 268, 276, 306, 326, ...
     333, 342, 314, 297, 282, 265, 257, 270, 289, 321, ...
     329, 357, 373, 359, 355, 327, 306, 309];
n = 48; nTrain = 36;

bestA = gridBest(y, 36, 0);
bestM = gridBest(y, 36, 1);
fullA = hwFull(y, 36, bestA(1), bestA(2), bestA(3), 0);
fullM = hwFull(y, 36, bestM(1), bestM(2), bestM(3), 1);
fcA = fcOf(fullA(2), fullA(3), fullA(4:15), 0, 1);
fcM = fcOf(fullM(2), fullM(3), fullM(4:15), 1, 1);
initA = initOf(y, 0);
initM = initOf(y, 1);

meanTrain = sum(y(1:36)) / 36;
meanTest = sum(y(37:48)) / 12;
yMin = y(1); yMax = y(1);
for t = 2:48
    if y(t) < yMin
        yMin = y(t);
    end
    if y(t) > yMax
        yMax = y(t);
    end
end
pr([n, nTrain, 12, 12, meanTrain, meanTest, yMin, yMax, ...
    initA(1), initA(2), bestA(1), bestA(2), bestA(3), ...
    bestA(4), bestM(1), bestM(2), bestM(3), bestM(4)]);

for t = 1:48
    pr([t, y(t), mod(t - 1, 12) + 1, t > 36]);
end

for t = 13:36
    k = t - 12;
    pr([t, y(t), fullA(15 + k), y(t) - fullA(15 + k), ...
        fullA(39 + k), fullA(63 + k), fullA(87 + k)]);
end

for m = 1:12
    pr([m, fullA(3 + m), fullM(3 + m), initA(2 + m), ...
        initM(2 + m)]);
end

% Model comparison.
errNaiveTr = zeros(1, 35); errSesTr = zeros(1, 35);
errHoltTr = zeros(1, 35);
for t = 2:36
    errNaiveTr(t - 1) = y(t) - y(t - 1);
end
ses = sesBest(y);
holt = holtBest(y);
errSesTr = ses(4:38);
errHoltTr = holt(6:40);
errSnTr = zeros(1, 24); errATr = zeros(1, 24);
errMTr = zeros(1, 24);
for t = 13:36
    errSnTr(t - 12) = y(t) - y(t - 12);
    errATr(t - 12) = y(t) - fullA(15 + t - 12);
    errMTr(t - 12) = y(t) - fullM(15 + t - 12);
end
fcSn = y(25:36);
testY = y(37:48);
errNaiveTe = testY - y(36);
errSnTe = testY - fcSn;
errSesTe = testY - ses(3);
errHoltTe = zeros(1, 12);
for h = 1:12
    errHoltTe(h) = testY(h) - (holt(4) + h * holt(5));
end
errATe = testY - fcA;
errMTe = testY - fcM;
modelRow(1, errNaiveTr, y(2:36), errNaiveTe, testY);
modelRow(2, errSnTr, y(13:36), errSnTe, testY);
modelRow(3, errSesTr, y(2:36), errSesTe, testY);
modelRow(4, errHoltTr, y(2:36), errHoltTe, testY);
modelRow(5, errATr, y(13:36), errATe, testY);
modelRow(6, errMTr, y(13:36), errMTe, testY);
metA = metrics(errATe, testY);
metM = metrics(errMTe, testY);
metSn = metrics(errSnTe, testY);
metHolt = metrics(errHoltTe, testY);

for h = 1:12
    pr([36 + h, testY(h), fcA(h), fcM(h), fcSn(h), ...
        errATe(h), errMTe(h), errSnTe(h)]);
end

% Refit on all 48 and forecast months 49-60.
bestF = gridBest(y, 48, 0);
fullF = hwFull(y, 48, bestF(1), bestF(2), bestF(3), 0);
sigmaF = sqrt(bestF(4) / 36);
fcF = fcOf(fullF(2), fullF(3), fullF(4:15), 0, 1);
pr([bestF(1), bestF(2), bestF(3), bestF(4), fullF(2), ...
    fullF(3), sigmaF]);
for h = 1:12
    hw = 1.96 * sigmaF * sqrt(h);
    pr([h, 48 + h, fcF(h), fcF(h) - hw, fcF(h) + hw, hw]);
end

% Sensitivity slices at the additive optimum.
vals = [0.05, 0.1, 0.2, 0.3, 0.5, 0.8];
betaFirst = 0; betaLast = 0;
for pid = 1:3
    for vi = 1:6
        p = [bestA(1), bestA(2), bestA(3)];
        p(pid) = vals(vi);
        f = hwFull(y, 36, p(1), p(2), p(3), 0);
        fc = fcOf(f(2), f(3), f(4:15), 0, 1);
        mm = metrics(testY - fc, testY);
        if pid == 2 && vi == 1
            betaFirst = f(1);
        end
        if pid == 2 && vi == 6
            betaLast = f(1);
        end
        pr([pid, vals(vi), f(1), mm(1)]);
    end
end

fixed = [0.2, 0.1, 0.1; 0.3, 0.1, 0.3; ...
         0.5, 0.3, 0.5; 0.1, 0.1, 0.1];
fixedRmse1 = 0; fixedRmse3 = 0;
for i = 1:4
    f = hwFull(y, 36, fixed(i, 1), fixed(i, 2), ...
               fixed(i, 3), 0);
    fc = fcOf(f(2), f(3), f(4:15), 0, 1);
    mm = metrics(testY - fc, testY);
    if i == 1
        fixedRmse1 = mm(1);
    end
    if i == 3
        fixedRmse3 = mm(1);
    end
    pr([i, fixed(i, 1), fixed(i, 2), fixed(i, 3), f(1), ...
        mm(1), mm(3)]);
end

% Promotion-spike contamination.
scen = [31, 150; 31, -100; 36, 150];
spikeFc1 = 0; spikeRmse1 = 0;
for i = 1:3
    yy = y;
    yy(scen(i, 1)) = yy(scen(i, 1)) + scen(i, 2);
    f = hwFull(yy, 36, bestA(1), bestA(2), bestA(3), 0);
    fc = fcOf(f(2), f(3), f(4:15), 0, 1);
    mm = metrics(testY - fc, testY);
    mo = mod(scen(i, 1) - 1, 12) + 1;
    re = gridBest(yy, 36, 0);
    if i == 1
        spikeFc1 = fc(mo);
        spikeRmse1 = mm(1);
    end
    pr([i, scen(i, 1), scen(i, 2), f(1), f(3 + mo), ...
        fc(mo), mm(1), re(3), re(4)]);
end

% Regime breaks and damped trend.
shiftY = 0.85 * testY;
mm = metrics(shiftY - fcA, shiftY);
shiftBias = mm(3);
pr([1, mm(1), mm(2), mm(3), fcA(12)]);
stopY = zeros(1, 12);
for h = 1:12
    stopY(h) = fcA(h) - h * fullA(3);
end
mm = metrics(stopY - fcA, stopY);
pr([2, mm(1), mm(2), mm(3), fcA(12)]);
dampRmse = 0;
for i = 1:2
    phi = 0.9;
    if i == 2
        phi = 0.8;
    end
    fcD = fcOf(fullA(2), fullA(3), fullA(4:15), 0, phi);
    mm = metrics(testY - fcD, testY);
    if i == 1
        dampRmse = mm(1);
    end
    pr([2 + i, mm(1), mm(2), mm(3), fcD(12)]);
end

% Short series: fit 24 months, forecast 25-36.
best24 = gridBest(y, 24, 0);
full24 = hwFull(y, 24, best24(1), best24(2), best24(3), 0);
fc24 = fcOf(full24(2), full24(3), full24(4:15), 0, 1);
mm = metrics(y(25:36) - fc24, y(25:36));
pr([24, best24(1), best24(2), best24(3), best24(4), ...
    mm(1), mm(3)]);

% Crude sqrt(h) intervals on the clean fit.
sigmaA = sqrt(bestA(4) / 24);
cov = 0;
for h = 1:12
    if abs(errATe(h)) <= 1.96 * sigmaA * sqrt(h)
        cov = cov + 1;
    end
end
pr([sigmaA, cov, 1.96 * sigmaA, 1.96 * sigmaA * sqrt(6), ...
    1.96 * sigmaA * sqrt(12)]);

pr(abs(bestA(1) - 0.05) < 1e-9 && bestA(4) < bestM(4));
pr(metA(1) < metM(1) && metA(1) < metSn(1) / 4);
pr(metHolt(1) > 150 && holt(5) < -15);
pr(betaLast < 1.03 * betaFirst && betaFirst > 1500);
pr(spikeFc1 > fcA(7) + 25 && spikeRmse1 > 1.8 * metA(1));
pr(shiftBias < -40);
pr(dampRmse > metA(1) + 3);
pr(cov == 12 && 1.96 * sigmaA * sqrt(12) > 50);
pr(fixedRmse1 < 7 && fixedRmse3 > 12);
pr(abs(bestF(3) - 0.25) < 1e-9 && fcF(7) > fcF(1) + 100);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function r = initOf(y, mult)
    m1 = sum(y(1:12)) / 12;
    b0 = (sum(y(13:24)) / 12 - m1) / 12;
    s = zeros(1, 12);
    for i = 1:12
        centre = m1 + b0 * (i - 6.5);
        if mult > 0
            s(i) = y(i) / centre;
        else
            s(i) = y(i) - centre;
        end
    end
    r = [m1 + 5.5 * b0, b0, s];
end

function r = hwFull(y, n, a, b, g, mult)
    ini = initOf(y, mult);
    L = ini(1); tr = ini(2); s = ini(3:14);
    sse = 0;
    fits = zeros(1, n - 12);
    lPath = zeros(1, n - 12);
    tPath = zeros(1, n - 12);
    sPath = zeros(1, n - 12);
    for t = 13:n
        mo = mod(t - 1, 12) + 1;
        sm = s(mo);
        if mult > 0
            F = (L + tr) * sm;
        else
            F = L + tr + sm;
        end
        sse = sse + (y(t) - F)^2;
        if mult > 0
            Ln = a * (y(t) / sm) + (1 - a) * (L + tr);
        else
            Ln = a * (y(t) - sm) + (1 - a) * (L + tr);
        end
        bn = b * (Ln - L) + (1 - b) * tr;
        if mult > 0
            sn = g * (y(t) / (L + tr)) + (1 - g) * sm;
        else
            sn = g * (y(t) - L - tr) + (1 - g) * sm;
        end
        L = Ln; tr = bn; s(mo) = sn;
        fits(t - 12) = F;
        lPath(t - 12) = L;
        tPath(t - 12) = tr;
        sPath(t - 12) = sn;
    end
    r = [sse, L, tr, s, fits, lPath, tPath, sPath];
end

function sse = hwSSE(y, n, a, b, g, mult)
    ini = initOf(y, mult);
    L = ini(1); tr = ini(2); s = ini(3:14);
    sse = 0;
    for t = 13:n
        mo = mod(t - 1, 12) + 1;
        sm = s(mo);
        if mult > 0
            F = (L + tr) * sm;
        else
            F = L + tr + sm;
        end
        sse = sse + (y(t) - F)^2;
        if mult > 0
            Ln = a * (y(t) / sm) + (1 - a) * (L + tr);
        else
            Ln = a * (y(t) - sm) + (1 - a) * (L + tr);
        end
        bn = b * (Ln - L) + (1 - b) * tr;
        if mult > 0
            sn = g * (y(t) / (L + tr)) + (1 - g) * sm;
        else
            sn = g * (y(t) - L - tr) + (1 - g) * sm;
        end
        L = Ln; tr = bn; s(mo) = sn;
    end
end

function r = gridBest(y, n, mult)
    grid = [0.05, 0.15, 0.25, 0.45, 0.65, 0.75, 0.95];
    best = 1e18; second = 1e18;
    ba = 0; bb = 0; bg = 0;
    for ia = 1:7
        for ib = 1:7
            for ig = 1:7
                sse = hwSSE(y, n, grid(ia), grid(ib), ...
                            grid(ig), mult);
                if sse < best
                    second = best;
                    best = sse;
                    ba = grid(ia); bb = grid(ib);
                    bg = grid(ig);
                elseif sse < second
                    second = sse;
                end
            end
        end
    end
    r = [ba, bb, bg, best, second];
end

function fc = fcOf(L, tr, s, mult, phi)
    fc = zeros(1, 12);
    cum = 0;
    for h = 1:12
        cum = cum + phi^h;
        if mult > 0
            fc(h) = (L + cum * tr) * s(h);
        else
            fc(h) = L + cum * tr + s(h);
        end
    end
end

function r = sesBest(y)
    grid = [0.05, 0.15, 0.25, 0.45, 0.65, 0.75, 0.95];
    best = 1e18; ba = 0; bL = 0; bErr = zeros(1, 35);
    for ia = 1:7
        a = grid(ia);
        L = y(1); sse = 0; errs = zeros(1, 35);
        for t = 2:36
            errs(t - 1) = y(t) - L;
            sse = sse + errs(t - 1)^2;
            L = a * y(t) + (1 - a) * L;
        end
        if sse < best
            best = sse; ba = a; bL = L; bErr = errs;
        end
    end
    r = [ba, best, bL, bErr];
end

function r = holtBest(y)
    grid = [0.05, 0.15, 0.25, 0.45, 0.65, 0.75, 0.95];
    best = 1e18; ba = 0; bb = 0; bL = 0; bTr = 0;
    bErr = zeros(1, 35);
    for ia = 1:7
        for ib = 1:7
            a = grid(ia); b = grid(ib);
            L = y(1); tr = y(2) - y(1);
            sse = 0; errs = zeros(1, 35);
            for t = 2:36
                errs(t - 1) = y(t) - (L + tr);
                sse = sse + errs(t - 1)^2;
                Ln = a * y(t) + (1 - a) * (L + tr);
                tr = b * (Ln - L) + (1 - b) * tr;
                L = Ln;
            end
            if sse < best
                best = sse; ba = a; bb = b;
                bL = L; bTr = tr; bErr = errs;
            end
        end
    end
    r = [ba, bb, best, bL, bTr, bErr];
end

function m = metrics(errs, acts)
    nn = numel(errs);
    se = 0; ae = 0; be = 0; pe = 0;
    for i = 1:nn
        se = se + errs(i)^2;
        ae = ae + abs(errs(i));
        be = be + errs(i);
        pe = pe + abs(errs(i)) / acts(i);
    end
    m = [sqrt(se / nn), ae / nn, be / nn, 100 * pe / nn];
end

function modelRow(id, trErr, trAct, teErr, teAct)
    a = metrics(trErr, trAct);
    b = metrics(teErr, teAct);
    pr([id, numel(trErr), a(1), a(2), a(3), b(1), b(2), ...
        b(4), b(3)]);
end
