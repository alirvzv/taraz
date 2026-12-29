% Newsvendor demand estimation from censored sales:
% when the shelf empties, sales stop at the stock
% level and the demand that went unmet is never
% recorded.  Estimating demand from sales as if
% they were demand biases the mean and the spread
% down, the next order is smaller, censoring gets
% worse, and the estimate spirals down.  This
% workflow measures that bias, repairs it with a
% censored-normal EM (Tobit) estimator and a
% Kaplan-Meier nonparametric check, prices the
% repair in expected newsvendor profit, and shows
% where each repair breaks.
%
% The course set had the newsvendor order quantity
% itself (newsvendor.m, pricenews.m), EMSR and
% overbooking protection (emsr.m, emsrb.m,
% overbooking.m) and generic censored lifetimes
% (survival.m), but no demand estimation from
% stockout-censored sales: no naive-estimator bias,
% no EM unconstraining, no spiral-down.  This is
% that workflow.
%
% References: Tobin (1958) for the censored
% regression (Tobit) likelihood; Kaplan and Meier
% (1958) for the product-limit estimator; Nahmias
% (1994), "Demand estimation in lost sales
% inventory systems", Naval Research Logistics, for
% censored-demand estimation and the spiral-down
% effect in inventory systems.
%
% Model.  True demand D ~ Normal(mu, sigma) with
% mu = 100 and sigma = 30.  Eighty days of demand
% are the deterministic plotting-position quantiles
% mu + sigma*norminv((i-0.5)/80), scrambled by a
% fixed stride permutation so no randomness enters;
% stock caps cycle 85, 100, 115, 130, sales are
% min(D, cap), and a day is censored when D >= cap.
% Economics: price r = 60, cost c = 25, salvage
% s = 10, shortage penalty g = 5, so Cu = r-c+g = 40,
% Co = c-s = 15, the critical fractile is 40/55 =
% 0.7273, z = 0.6046, and the true optimum is
% Q = 118.138 with expected profit 2951.70 against
% 3500 under perfect information.  Parameters are
% synthetic, chosen for this workflow.  The witness
% recomputes every number independently: the EM
% endpoint against direct scipy maximisation of the
% censored likelihood, profits against numerical
% integration of the demand density, Kaplan-Meier
% from explicit risk sets, spiral moments against
% quadrature, and break-even caps against brentq.
%
% The dataset.  33 of 80 days (41.25 percent) are
% censored.  Sales average 89.947 with sample sd
% 21.579 against the true demand sample mean
% 100.000 and sd 29.762: the naive mean is 10
% percent low and the naive sd 27 percent low, and
% the bias compounds in the order quantity because
% Q = muhat + z*sigmahat loses on both terms.
% Dropping censored days is worse, not better: the
% 47 uncensored days average 82.569 with sd 22.222,
% because conditioning on D < cap selects small
% demands.  The censored-normal EM, started at the
% naive moments, climbs 89.947/21.444 (population
% sd) through 95.992/25.529 and 99.064/28.834 to
% 100.160/30.146, recovering both parameters to
% within 0.5 percent from data that never showed a
% demand above 130.  Kaplan-Meier, which assumes no
% distribution, gives a restricted mean of 97.517
% (truncated at the largest cap 130, where survival
% is still 0.182) and a 0.7273 quantile of 119.648
% against the true 118.138: usable, but the tail
% beyond the largest cap is simply not in the data.
%
% What the bias costs.  Ordering from the naive
% estimates gives Q = 102.993 and expected profit
% 2875.89, a 2.568 percent loss against the true
% optimum; uncensored-only gives Q = 96.005 and a
% 5.614 percent loss; EM gives Q = 118.385 and a
% 0.0006 percent loss; the Kaplan-Meier quantile
% loses almost nothing at this fractile.  The EM
% repair is worth 75.79 per period over naive
% ordering, so a demand-unconstraining system
% costing 10000 breaks even in 132 periods.
% Moving the critical fractile from 0.5 to 0.95
% through the unit cost (c = 65 - 55 f), the naive
% loss stays between 1.8 and 2.6 percent -- at
% f = 0.5 the mean bias alone costs 2.30 percent
% even though z = 0 kills the sd bias -- while the
% EM gain per period grows from 36.6 at f = 0.5 to
% 91.6 at f = 0.9: the deeper into the censored
% tail the optimum sits, the more unconstraining
% is worth in currency, whatever the percentage.  Sweeping a single fixed cap
% from 70 to 160, the censored share falls from
% 83.75 to 2.5 percent, the naive profit loss from
% 24.5 to 0.003 percent, and EM stays within
% 0.09 percent of optimal throughout: even at cap
% 70, where five days in six are censored, the
% normal tail shape plus the censoring count still
% identify the parameters.  Population break-evens:
% a fixed cap of 117.16 (28.4 percent censored)
% holds the naive loss to 1 percent, and 137.82
% (10.4 percent censored) holds it to 0.1 percent;
% below those caps, unconstraining pays.
%
% The spiral-down.  If each period's stock is set
% from the naive moments of the previous period's
% censored sales (population version, exact censored
% moments), stock falls 118.138, 109.004, 104.390,
% 101.584, ... toward a fixed point near 94, with
% the censored share rising from 27.3 percent past
% 57 percent: the system manufactures the evidence
% that demand is small.  Nothing in the sales data
% ever contradicts it, which is why the failure is
% silent in practice.
%
% The honest failures.  (1) Extreme censoring: at
% cap 30, 79 of 80 days are censored and EM,
% started naive, collapses after 50 iterations to
% mu = 35.36, sigma = 2.85 -- it fits the single
% uncensored day and a spike at the cap; the
% parametric identification that worked at cap 70
% is gone, and the order quantity and profit
% collapse with it.  (2) Kaplan-Meier cannot price
% a 0.95 fractile at all here: survival at the
% largest cap is 0.182, so every quantile above
% 0.818 is inestimable without a distributional
% assumption (printed as -1).  (3) Wrong family:
% if true demand is lognormal with the same mean
% 100 and sd 30, the normal EM estimates
% 97.52/24.99 and orders 112.63 against the true
% lognormal optimum 114.38, losing only about
% 0.03 percent -- the family error is second-order
% at this fractile, unlike the censoring error.
% (4) Nonstationarity: if mu trends 80 to 120 over
% the 80 days, pooled EM estimates 101.75/34.62
% (the trend inflates sigma) and orders 122.68
% against the current optimum 138.14, losing about
% 2.2 percent: unconstraining repairs censoring,
% not drift.  Every estimator here answers the
% question it was asked; the failures are the
% questions nobody asked.
%
% Printed, in order: mu, sigma, N, the four caps,
% r, c, s, g, Cu, Co, fractile, z, true Q, profit
% at true Q, perfect-information profit (19).  Then
% thirteen dataset numbers: censored count, censored
% fraction, sales mean, sales sample sd, sales
% population sd, uncensored count, uncensored mean,
% uncensored sample sd, demand sample mean, demand
% population sd, min sales, max sales, max demand.
% Then eight EM trace rows (iteration 0, 1, 2, 3, 5,
% 10, 20, 50), four numbers each: iteration, muhat,
% sigmahat, censored log-likelihood.  Then five
% estimator rows (naive, uncensored-only, EM,
% Kaplan-Meier, true), seven numbers each: muhat,
% sigmahat, Q, expected profit under true demand,
% profit loss, loss fraction, in-stock probability
% under true demand; the Kaplan-Meier sigmahat is
% its interquartile range over 1.349 and its Q is
% the Kaplan-Meier fractile quantile.  Then five
% Kaplan-Meier quantile rows (q = 0.25, 0.5,
% fractile, 0.8, 0.95), four numbers each: q,
% Kaplan-Meier estimate (-1 if inestimable), true
% quantile, estimate minus true (0 if inestimable).
% Then six fixed-cap rows (cap 70, 85, 100, 115,
% 130, 160), eleven numbers each: cap, censored
% fraction, naive muhat, naive sample sd, EM muhat,
% EM sigmahat, naive Q, EM Q, naive loss fraction,
% EM loss fraction, EM profit gain over naive.
% Then five fractile rows (0.5, 0.7, 0.8, 0.9,
% 0.95), eight numbers each: fractile, z, true Q,
% naive Q, EM Q, naive loss fraction, EM loss
% fraction, EM profit gain.  Then eleven spiral
% rows (t = 0..10), five numbers each: t, stock Q,
% expected sales, sd of sales, censored probability.
% Then eight extreme-censoring numbers (cap 30):
% censored fraction, naive mean, naive population
% sd, EM muhat after 50 iterations, EM sigmahat,
% EM Q, expected profit, loss fraction.  Then nine
% lognormal numbers: mulog, sigmalog, EM muhat, EM
% sigmahat, true optimal Q, EM Q, profit at true Q,
% profit at EM Q, loss fraction.  Then seven trend
% numbers: pooled EM muhat, sigmahat, Q, current
% optimal Q, profit at Q, profit at current
% optimum, loss fraction.  Then seven break-even
% numbers: cap for 1 percent naive loss, censored
% probability there, cap for 0.1 percent loss,
% censored probability there, EM gain per period
% over naive, gain as fraction of optimal profit,
% periods to repay a 10000 system.  Finally eight
% boolean checks.

mu = 100; sigma = 30; N = 80;
caps = [85 100 115 130];
r = 60; c = 25; s = 10; g = 5;
Cu = r - c + g; Co = c - s;
fract = Cu / (Cu + Co);
z = norminv(fract);
Qtrue = mu + sigma * z;
profTrue = profit(Qtrue, mu, sigma, r, c, s, g);
profPI = (r - c) * mu;

% Deterministic demand sample, stride-scrambled.
u = ((1:N) - 0.5) / N;
Dsorted = mu + sigma * norminv(u);
perm = mod((0:N-1) * 37, N) + 1;
D = Dsorted(perm);
capDay = caps(mod(0:N-1, 4) + 1);
sales = min(D, capDay);
cens = D >= capDay;

% EM trace on the main dataset.
traceIt = [0 1 2 3 5 10 20 50];
[muEM, sigEM, trace] = emfit(sales, cens, capDay, 50, traceIt, 0);

% Kaplan-Meier on (sales, uncensored = event).
[kmT, kmS, kmMean] = kaplan(sales, ~cens);
kmQ = kmquant(kmT, kmS, fract);
kmIQR = kmquant(kmT, kmS, 0.75) - kmquant(kmT, kmS, 0.25);

% Estimator rows.
estMu = [mean(sales), mean(sales(~cens)), muEM, ...
    kmMean, mu];
estSig = [std(sales), std(sales(~cens)), sigEM, ...
    kmIQR / 1.349, sigma];
estQ = estMu + z * estSig;
estQ(4) = kmQ;
estRows = zeros(5, 7);
for i = 1:5
    p = profit(estQ(i), mu, sigma, r, c, s, g);
    estRows(i, :) = [estMu(i), estSig(i), estQ(i), p, ...
        profTrue - p, 1 - p / profTrue, ...
        normcdf((estQ(i) - mu) / sigma)];
end

% Kaplan-Meier quantile rows.
qList = [0.25, 0.5, fract, 0.8, 0.95];
kmRows = zeros(5, 4);
for i = 1:5
    est = kmquant(kmT, kmS, qList(i));
    tru = mu + sigma * norminv(qList(i));
    if est < 0
        kmRows(i, :) = [qList(i), -1, tru, 0];
    else
        kmRows(i, :) = [qList(i), est, tru, est - tru];
    end
end

% Fixed-cap sweep.
capList = [70 85 100 115 130 160];
capRows = zeros(6, 11);
for i = 1:6
    cp = capList(i) * ones(1, N);
    sl = min(D, cp);
    cn = D >= cp;
    [mE, sE] = emfit(sl, cn, cp, 3000, [], 1e-11);
    Qn = mean(sl) + z * std(sl);
    Qe = mE + z * sE;
    pn = profit(Qn, mu, sigma, r, c, s, g);
    pe = profit(Qe, mu, sigma, r, c, s, g);
    capRows(i, :) = [capList(i), mean(cn), mean(sl), ...
        std(sl), mE, sE, Qn, Qe, 1 - pn / profTrue, ...
        1 - pe / profTrue, pe - pn];
end

% Fractile sweep (main-dataset estimates).  The
% fractile is moved through the unit cost: with
% r = 60, s = 10, g = 5, Cu = 65 - c and
% Co = c - 10, so f = (65 - c) / 55 and
% c = 65 - 55 f; profit is evaluated at that c,
% so the true quantile is the true optimum.
fList = [0.5 0.7 0.8 0.9 0.95];
fRows = zeros(5, 8);
for i = 1:5
    zf = norminv(fList(i));
    cf = 65 - 55 * fList(i);
    Qt = mu + sigma * zf;
    Qn = estMu(1) + zf * estSig(1);
    Qe = muEM + zf * sigEM;
    pt = profit(Qt, mu, sigma, r, cf, s, g);
    pn = profit(Qn, mu, sigma, r, cf, s, g);
    pe = profit(Qe, mu, sigma, r, cf, s, g);
    fRows(i, :) = [fList(i), zf, Qt, Qn, Qe, ...
        1 - pn / pt, 1 - pe / pt, pe - pn];
end

% Spiral-down, population censored moments.
spRows = zeros(11, 5);
Q = Qtrue;
for t = 0:10
    [mMin, sdMin, pCens] = censmom(Q, mu, sigma);
    spRows(t + 1, :) = [t, Q, mMin, sdMin, pCens];
    Q = mMin + z * sdMin;
end

% Failure 1: extreme censoring, cap 30.
cp30 = 30 * ones(1, N);
sl30 = min(D, cp30);
cn30 = D >= cp30;
[m30, s30] = emfit(sl30, cn30, cp30, 50, [], 0);
Q30 = m30 + z * s30;
p30 = profit(Q30, mu, sigma, r, c, s, g);
fail30 = [mean(cn30), mean(sl30), std(sl30, 1), ...
    m30, s30, Q30, p30, 1 - p30 / profTrue];

% Failure 2: lognormal truth, normal EM.
sigL = sqrt(log(1 + (sigma / mu) ^ 2));
muL = log(mu) - sigL ^ 2 / 2;
Dl = exp(muL + sigL * norminv(u));
Dl = Dl(perm);
slL = min(Dl, capDay);
cnL = Dl >= capDay;
[mL, sL] = emfit(slL, cnL, capDay, 3000, [], 1e-11);
QtL = exp(muL + sigL * z);
QeL = mL + z * sL;
ptL = profitln(QtL, mu, muL, sigL, r, c, s, g);
peL = profitln(QeL, mu, muL, sigL, r, c, s, g);
failLn = [muL, sigL, mL, sL, QtL, QeL, ptL, peL, ...
    1 - peL / ptL];

% Failure 3: trending mu 80 -> 120, pooled EM.
muTrend = 80 + 40 * (0:N-1) / (N - 1);
shock = norminv(u);
shock = shock(perm);
Dt = muTrend + sigma * shock;
slT = min(Dt, capDay);
cnT = Dt >= capDay;
[mT, sT] = emfit(slT, cnT, capDay, 3000, [], 1e-11);
Qt2 = mT + z * sT;
Qcurr = 120 + sigma * z;
pT = profit(Qt2, 120, sigma, r, c, s, g);
pCurr = profit(Qcurr, 120, sigma, r, c, s, g);
failTrend = [mT, sT, Qt2, Qcurr, pT, pCurr, ...
    1 - pT / pCurr];

% Break-even caps by bisection on the population
% naive loss at a fixed cap.
capBE1 = breakeven(0.01, mu, sigma, z, profTrue, ...
    r, c, s, g);
capBE01 = breakeven(0.001, mu, sigma, z, profTrue, ...
    r, c, s, g);
gainEM = estRows(3, 4) - estRows(1, 4);
beRow = [capBE1, 1 - normcdf((capBE1 - mu) / sigma), ...
    capBE01, 1 - normcdf((capBE01 - mu) / sigma), ...
    gainEM, gainEM / profTrue, 10000 / gainEM];

pr([mu, sigma, N, caps, r, c, s, g, Cu, Co, fract, ...
    z, Qtrue, profTrue, profPI]);
pr([sum(cens), mean(cens), mean(sales), std(sales), ...
    std(sales, 1), sum(~cens), mean(sales(~cens)), ...
    std(sales(~cens)), mean(D), std(D, 1), ...
    min(sales), max(sales), max(D)]);
for i = 1:size(trace, 1)
    pr(trace(i, :));
end
for i = 1:5
    pr(estRows(i, :));
end
for i = 1:5
    pr(kmRows(i, :));
end
for i = 1:6
    pr(capRows(i, :));
end
for i = 1:5
    pr(fRows(i, :));
end
for i = 1:11
    pr(spRows(i, :));
end
pr(fail30);
pr(failLn);
pr(failTrend);
pr(beRow);
pr(estMu(1) < mu && estMu(2) < estMu(1) ...
    && abs(muEM - mu) < 1);
pr(estRows(1, 6) > 0.02 && estRows(3, 6) < 0.0001 ...
    && estRows(2, 6) > estRows(1, 6));
pr(kmRows(5, 2) == -1 && kmRows(4, 2) > 0);
pr(capRows(1, 9) > 0.2 && capRows(6, 9) < 0.001 ...
    && capRows(1, 10) < 0.001);
pr(spRows(11, 2) < spRows(1, 2) - 20 ...
    && spRows(11, 5) > 0.55);
pr(fail30(4) < 40 && fail30(5) < 5 ...
    && fail30(8) > 0.5);
pr(failLn(9) < 0.001 && failTrend(7) > 0.01);
pr(capBE1 < capBE01 && gainEM > 50);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function p = profit(Q, mu, sigma, r, c, s, g)
    zz = (Q - mu) / sigma;
    short = sigma * (normpdf(zz) ...
        - zz * (1 - normcdf(zz)));
    left = sigma * (normpdf(zz) + zz * normcdf(zz));
    p = r * (mu - short) + s * left - c * Q ...
        - g * short;
end

function p = profitln(Q, mu, muL, sigL, r, c, s, g)
    d = (log(Q) - muL) / sigL;
    emin = mu * normcdf(d - sigL) ...
        + Q * (1 - normcdf(d));
    p = r * emin + s * (Q - emin) - c * Q ...
        - g * (mu - emin);
end

function ll = censll(sales, cens, capDay, m, sg)
    ll = 0;
    for i = 1:numel(sales)
        if cens(i)
            ll = ll + log(1 - normcdf( ...
                (capDay(i) - m) / sg));
        else
            ll = ll + log(normpdf( ...
                (sales(i) - m) / sg) / sg);
        end
    end
end

function [m, sg, trace] = emfit(sales, cens, ...
        capDay, iters, traceIt, tol)
    m = mean(sales);
    sg = std(sales, 1);
    trace = zeros(numel(traceIt), 4);
    for it = 0:iters
        k = find(traceIt == it);
        if ~isempty(k)
            trace(k, :) = [it, m, sg, ...
                censll(sales, cens, capDay, m, sg)];
        end
        if it == iters
            break;
        end
        E = sales;
        E2 = sales .^ 2;
        for i = 1:numel(sales)
            if cens(i)
                a = (capDay(i) - m) / sg;
                lam = normpdf(a) / (1 - normcdf(a));
                ec = m + sg * lam;
                vc = sg ^ 2 * (1 + a * lam - lam ^ 2);
                E(i) = ec;
                E2(i) = vc + ec ^ 2;
            end
        end
        mNew = mean(E);
        sgNew = sqrt(max(mean(E2) - mNew ^ 2, 1e-12));
        if tol > 0 && abs(mNew - m) + abs(sgNew - sg) < tol
            m = mNew;
            sg = sgNew;
            break;
        end
        m = mNew;
        sg = sgNew;
    end
end

function [T, S, rmean] = kaplan(x, event)
    xs = sort(x);
    T = zeros(1, numel(x));
    S = ones(1, numel(x));
    k = 0;
    surv = 1;
    prevT = 0;
    rmean = 0;
    for i = 1:numel(xs)
        t = xs(i);
        if i > 1 && t == xs(i - 1)
            continue;
        end
        d = sum(x == t & event);
        if d == 0
            continue;
        end
        atRisk = sum(x >= t);
        rmean = rmean + surv * (t - prevT);
        surv = surv * (1 - d / atRisk);
        prevT = t;
        k = k + 1;
        T(k) = t;
        S(k) = surv;
    end
    rmean = rmean + surv * (max(x) - prevT);
    T = T(1:k);
    S = S(1:k);
end

function q = kmquant(T, S, p)
    q = -1;
    for i = 1:numel(T)
        if S(i) <= 1 - p
            q = T(i);
            return;
        end
    end
end

function [mMin, sdMin, pCens] = censmom(Q, mu, sigma)
    a = (Q - mu) / sigma;
    Phi = normcdf(a);
    phi = normpdf(a);
    mMin = mu - sigma * phi + (Q - mu) * (1 - Phi);
    e2 = (mu ^ 2 + sigma ^ 2) * Phi ...
        - sigma * (Q + mu) * phi + Q ^ 2 * (1 - Phi);
    sdMin = sqrt(max(e2 - mMin ^ 2, 0));
    pCens = 1 - Phi;
end

function cap = breakeven(target, mu, sigma, z, ...
        profTrue, r, c, s, g)
    lo = 50; hi = 300;
    for it = 1:80
        mid = (lo + hi) / 2;
        [mMin, sdMin] = censmom(mid, mu, sigma);
        Qn = mMin + z * sdMin;
        loss = 1 - profit(Qn, mu, sigma, r, c, s, g) ...
            / profTrue;
        if loss > target
            lo = mid;
        else
            hi = mid;
        end
    end
    cap = (lo + hi) / 2;
end
