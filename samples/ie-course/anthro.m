% Anthropometric workstation design and the
% average-man fallacy: a workstation dimensioned
% at the 95th percentile on every body dimension
% does not accommodate 95 percent of workers, or
% 90 percent; with eight dimensions it
% accommodates about two workers in three.  This
% workflow prices that gap, finds the design
% percentile the economics actually choose, and
% shows which assumptions the accommodation
% promise silently rests on.
%
% The course set had lifting ergonomics
% (niosh.m) but no anthropometric accommodation
% design: no percentile design rules, no joint
% (multivariate) accommodation, no Daniels
% average-man calculation.  This is that
% workflow.
%
% References: Daniels (1952), "The average man?",
% for the finding that no pilot was average on
% all of ten dimensions; Pheasant and Haslegrave,
% Bodyspace, for percentile design rules
% (clearance for the large, reach for the small,
% adjustability for the range); Slepian (1962)
% for joint rectangle probabilities increasing
% in correlation.  All body dimensions, loadings
% and costs below are synthetic round numbers
% chosen for this workflow, not population data.
%
% Model.  Eight sitting-workstation dimensions
% (mm): popliteal height 440/30, sitting elbow
% height 240/28 and sitting eye height 790/40
% are adjustable (design range mu +/- k*sigma);
% thigh clearance 150/20, sitting knee height
% 540/35 and sitting hip breadth 360/35 are
% clearance dimensions (design value mu +
% k*sigma, accommodated if the worker is below
% it); buttock-popliteal length 480/35 and
% forward reach 700/50 are reach dimensions
% (design value mu - k*sigma, accommodated if
% the worker is above it).  Standardised
% dimensions share one size factor,
% Z_i = lambda_i*F + sqrt(1-lambda_i^2)*E_i, with
% loadings 0.50 to 0.85, so pairwise correlations
% lambda_i*lambda_j run 0.25 to 0.68.  Joint
% accommodation A(k) is the one-dimensional
% integral over F of the product of conditional
% per-dimension probabilities, evaluated by
% Simpson's rule on F in [-7, 7] with h = 0.005.
% Economics, all synthetic: 200 workers, design
% cost per station 350 + 160 k^2 (wider
% adjustment and clearance cost more), exclusion
% cost 1500 per unaccommodated worker-year.
% The witness recomputes every number
% independently: A(k) by adaptive quadrature and
% cross-checked against scipy's multivariate
% normal rectangle CDF and a seeded Monte Carlo,
% the optimum by minimize_scalar, required-k by
% brentq, the fit-count distribution by
% Poisson-binomial quadrature, and the marginal
% accommodation derivative by quadrature of its
% analytic integrand.
%
% The headline gap.  At k = norminv(0.95) =
% 1.6449 each adjustable dimension accommodates
% 90 percent univariately and each one-sided
% dimension 95 percent, yet jointly only
% A = 0.6471: 70.6 of 200 workers are excluded
% by at least one dimension of a "95th
% percentile" workstation.  Independence would
% predict 0.5641, so the positive size
% correlation rescues about 8 points (Slepian),
% but nowhere near the promised 95.  The
% fit-count distribution says the typical worker
% fits 7.45 of 8 dimensions and 0.6471 fit all
% eight; designing for the average worker
% (k = 0.5 tolerance) fits a mean of 4.60
% dimensions and all eight for only 1.55
% percent -- Daniels' point, priced.  Joint
% accommodation decays with dimension count at
% fixed k95: 0.9000, 0.8233, 0.7946, 0.7601,
% 0.7392, 0.7139, 0.6736, 0.6471 for one to eight
% dimensions; every added dimension is another
% way to exclude somebody.  Correlation is the
% only friend: scaling all loadings from 0 to
% their full values moves A(k95) from the
% independence product 0.5641 to 0.6471.
%
% What joint targets really require.  A joint
% 80 percent needs k = 1.9508 (the 97.4th
% percentile on every dimension), joint 90
% percent needs k = 2.2657 (98.8th), joint 95
% percent k = 2.5409 (99.4th) and joint 99 percent
% k = 3.0857.  The percentile printed on the
% drawing and the accommodation delivered differ
% by roughly one design sigma.
%
% The economics.  Total cost per worker-year,
% 350 + 160 k^2 + 1500 (1 - A(k)), is 1510 at the
% 90th-percentile design (k = 1.2816, A = 0.4014)
% and 1312 at the 95th (A = 0.6471); the optimum
% is k = 1.938, the 97.4th percentile, with
% A = 0.7948 and cost 1259, saving 53.5 per
% worker-year against the conventional 95th
% design -- the textbook percentile is not the
% economic one at these prices, and it errs on
% the stingy side.  The 99th-percentile design
% (k = 2.3263, A = 0.9135) costs 1346: past the
% optimum the quadratic design cost outruns the
% exclusion saving.  Marginal design cost per
% extra accommodated worker rises from 524
% (80th to 90th) through 692 (90th to 95th) and
% 1138 (95th to optimum) to 2231 (optimum to
% 99th).  A 50000 redesign
% programme that moves the fleet from the 90th
% to the 95th design saves 198 per worker-year,
% breaks even at 252 workers, and pays back in
% 1.26 years at 200 workers.
%
% The honest failures.  (1) Population mismatch:
% if the workforce is an equal mixture of two
% groups shifted -0.6 and +0.6 sigma on every
% dimension (a pooled population the nominal
% moments do not describe), the k95 design
% accommodates 0.5574 of the smaller group and
% 0.5114 of the larger, 0.5344 pooled -- eleven
% points below the promised 0.6471, the larger
% group hurt more because five of eight
% dimensions punish size.  Designing instead on
% the pooled moments (sd inflated by
% sqrt(1.36) = 1.166, effective k = 1.918)
% recovers 0.6983 and 0.6591, 0.6787 pooled,
% above the nominal promise:
% pooled-variance design is a blunt but real
% repair.  (2) Correlation misspecification:
% if the true loadings are 0.3 of those assumed,
% actual accommodation is 0.5644 against the
% promised 0.6471 -- the correlation dividend
% was spent before it was verified; assuming
% independence when the loadings are real makes
% the opposite error, underpromising by the same
% 8 points.  (3) Adjustability unused: if
% workers never adjust and the three adjustable
% dimensions sit at their median setting with
% only +/-0.35 sigma tolerance, accommodation
% collapses from 0.6471 to 0.0261; even if half
% the workforce adjusts properly it reaches only
% 0.3366.  The adjustment range on the drawing
% is not accommodation until somebody turns the
% knob.  (4) Clothing and shoes: standardised
% shifts of +0.8 (popliteal), +1.0 (thigh), +0.7
% (knee) and +0.5 (hip) sigma for shoes and
% clothing cut accommodation to 0.4125, and
% restoring 0.6471 needs k = 2.0307 (the 97.9th
% percentile) and 227 more design cost.  (5) Wrong
% family: if hip breadth is lognormal with the
% same mean and sd, its true 95th percentile is
% 420.29 against the normal design limit 417.57,
% univariate accommodation at the limit is
% 0.9427 not 0.9500, and joint accommodation
% falls only to 0.6427: family error is
% second-order here, unlike population,
% correlation, clothing and behaviour errors,
% which are first-order.
%
% Printed, in order: dimension count, workers,
% base design cost, quadratic design coefficient,
% exclusion cost, k95, grid low, grid high, grid
% step, grid points (10).  Then eight dimension
% rows, nine numbers each: index, mu, sigma,
% loading, type (0 adjustable, 1 clearance,
% 2 reach), design low in mm (-1 if unbounded),
% design high in mm (-1 if unbounded), univariate
% accommodation at k95, excluded per 200.  Then
% six policy rows (k = 0.25, 80th, 90th, 95th,
% optimum, 99th percentile), eleven numbers each:
% k, Phi(k), two-sided univariate, one-sided
% univariate, joint A, independence product,
% excluded workers, design cost, exclusion cost,
% total cost, marginal design cost per extra
% accommodated worker against the previous row
% (0 for the first).  Then nine optimum numbers:
% k*, Phi(k*), A(k*), total cost at k*, total
% cost at k95, saving per worker, fleet saving,
% marginal design cost 320 k*, marginal exclusion
% saving 1500 A'(k*).  Then four joint-target
% rows (0.80, 0.90, 0.95, 0.99), six numbers
% each: target, required k, Phi(k), A(k), design
% cost, total cost.  Then eight dimension-count
% rows, five numbers each: d, joint A of first d
% dimensions at k95, independence product, ratio,
% excluded per 200.  Then five correlation rows
% (loading scale 0, 0.25, 0.5, 0.75, 1), five
% numbers each: scale, mean pairwise correlation,
% joint A at k95, independence product, A minus
% independence.  Then fifteen fit-count numbers
% at k95: P(exactly j dimensions fit) for
% j = 0..8, mean fit count, variance, P(at least
% 6), P(at least 7), P(all 8), expected unfit
% dimensions.  Then six average-man numbers
% (k = 0.5): k, joint A, mean fit count, P(at
% least 6), P(at least 7), P(all 8).  Then
% thirteen mixture numbers: group shift, A of
% smaller group, A of larger group, pooled A,
% nominal A, pooled sd factor, effective k, A
% smaller under pooled design, A larger under
% pooled design, pooled A under pooled design,
% design cost at effective k, total cost of
% pooled design, nominal total cost.  Then two
% correlation-misspecification rows (assumed scale
% 1 true 0.3; assumed 0 true 1), eight numbers
% each: assumed scale, true scale, predicted A,
% actual A, predicted minus actual, that gap over
% actual, excluded predicted per 200, excluded
% actual per 200.  Then eight non-adjustment
% numbers: tolerance, A full adjustment, A no
% adjustment, A half adjustment, excluded no
% adjustment per 200, excluded full per 200, extra
% excluded, total cost with no adjustment.  Then
% four tolerance rows (0.15, 0.35, 0.6, 1.0), two
% numbers each: tolerance, A.  Then fifteen
% clothing numbers: the eight standardised
% shifts, A clothed, nominal A, drop, excluded
% clothed per 200, k restoring nominal A,
% Phi(that k), extra design cost of restoring.
% Then nine lognormal numbers: mu log, sigma log,
% normal design limit, true 95th percentile, true
% CDF at the limit, nominal univariate, joint A
% lognormal, joint A normal, joint drop.  Then
% six break-even numbers: programme cost, saving
% per worker 95th against 90th, break-even
% workforce, payback years at 200, saving per
% worker optimum against 95th, fleet saving
% optimum against 95th.  Finally ten boolean
% checks.

mu = [440 240 480 150 540 700 790 360];
sd = [30 28 35 20 35 50 40 35];
lam = [0.8 0.6 0.75 0.55 0.85 0.7 0.75 0.5];
typ = [0 0 2 1 1 2 0 1];
nDim = 8; nWork = 200;
cBase = 350; cAdj = 160; pExcl = 1500;
k95 = norminv(0.95);
shift0 = zeros(1, 8);

% Simpson grid over the size factor F.
fLo = -7; fHi = 7; h = 0.005;
F = fLo:h:fHi;
nGrid = numel(F);
w = zeros(1, nGrid);
for i = 1:nGrid
    if i == 1 || i == nGrid
        w(i) = 1;
    elseif mod(i, 2) == 0
        w(i) = 4;
    else
        w(i) = 2;
    end
end
wPhi = w * (h / 3) .* normpdf(F);

a95 = jointA(k95, lam, typ, shift0, -1, 8, inf, F, wPhi);

% Economic optimum by golden-section search.
gr = (sqrt(5) - 1) / 2;
lo = 0.1; hi = 3.5;
x1 = hi - gr * (hi - lo);
x2 = lo + gr * (hi - lo);
f1 = totCost(x1, lam, typ, F, wPhi, cBase, cAdj, pExcl);
f2 = totCost(x2, lam, typ, F, wPhi, cBase, cAdj, pExcl);
for it = 1:120
    if f1 > f2
        lo = x1; x1 = x2; f1 = f2;
        x2 = lo + gr * (hi - lo);
        f2 = totCost(x2, lam, typ, F, wPhi, ...
            cBase, cAdj, pExcl);
    else
        hi = x2; x2 = x1; f2 = f1;
        x1 = hi - gr * (hi - lo);
        f1 = totCost(x1, lam, typ, F, wPhi, ...
            cBase, cAdj, pExcl);
    end
end
kStar = (lo + hi) / 2;
aStar = jointA(kStar, lam, typ, shift0, -1, 8, inf, F, wPhi);
costStar = cBase + cAdj * kStar^2 + pExcl * (1 - aStar);
cost95 = cBase + cAdj * k95^2 + pExcl * (1 - a95);
derivA = (jointA(kStar + 1e-4, lam, typ, shift0, -1, ...
    8, inf, F, wPhi) - jointA(kStar - 1e-4, lam, typ, ...
    shift0, -1, 8, inf, F, wPhi)) / 2e-4;

% Dimension rows.
dimRows = zeros(8, 9);
for i = 1:8
    dLo = -1; dHi = -1;
    if typ(i) == 0
        dLo = mu(i) - k95 * sd(i);
        dHi = mu(i) + k95 * sd(i);
        uni = 2 * normcdf(k95) - 1;
    elseif typ(i) == 1
        dHi = mu(i) + k95 * sd(i);
        uni = normcdf(k95);
    else
        dLo = mu(i) - k95 * sd(i);
        uni = normcdf(k95);
    end
    dimRows(i, :) = [i, mu(i), sd(i), lam(i), typ(i), ...
        dLo, dHi, uni, nWork * (1 - uni)];
end

% Policy rows.
kPol = [0.25, norminv(0.8), norminv(0.9), k95, ...
    kStar, norminv(0.99)];
polRows = zeros(6, 11);
for i = 1:6
    k = kPol(i);
    A = jointA(k, lam, typ, shift0, -1, 8, inf, F, wPhi);
    ind = indepProd(k, typ, 8);
    dCost = cBase + cAdj * k^2;
    marg = 0;
    if i > 1
        marg = (dCost - polRows(i - 1, 8)) ...
            / (A - polRows(i - 1, 5));
    end
    polRows(i, :) = [k, normcdf(k), 2 * normcdf(k) - 1, ...
        normcdf(k), A, ind, nWork * (1 - A), dCost, ...
        pExcl * (1 - A), dCost + pExcl * (1 - A), marg];
end

% Joint-target rows.
targets = [0.8 0.9 0.95 0.99];
tgtRows = zeros(4, 6);
for i = 1:4
    kReq = kForTarget(targets(i), lam, typ, shift0, F, wPhi);
    A = jointA(kReq, lam, typ, shift0, -1, 8, inf, F, wPhi);
    dCost = cBase + cAdj * kReq^2;
    tgtRows(i, :) = [targets(i), kReq, normcdf(kReq), A, ...
        dCost, dCost + pExcl * (1 - A)];
end

% Dimension-count rows.
cntRows = zeros(8, 5);
for d = 1:8
    A = jointA(k95, lam, typ, shift0, -1, d, inf, F, wPhi);
    ind = indepProd(k95, typ, d);
    cntRows(d, :) = [d, A, ind, A / ind, nWork * (1 - A)];
end

% Correlation-scale rows.
meanPair = 0; pairCount = 0;
for i = 1:8
    for j = i + 1:8
        meanPair = meanPair + lam(i) * lam(j);
        pairCount = pairCount + 1;
    end
end
meanPair = meanPair / pairCount;
ind95 = indepProd(k95, typ, 8);
corrRows = zeros(5, 5);
scales = [0 0.25 0.5 0.75 1];
for i = 1:5
    t = scales(i);
    A = jointA(k95, t * lam, typ, shift0, -1, 8, inf, ...
        F, wPhi);
    corrRows(i, :) = [t, t^2 * meanPair, A, ind95, ...
        A - ind95];
end

% Fit-count distribution at k95 and at k = 0.5.
dist95 = fitDist(k95, lam, typ, F, wPhi);
meanFit = sum((0:8) .* dist95);
varFit = sum(((0:8) - meanFit).^2 .* dist95);
fitRow = [dist95, meanFit, varFit, sum(dist95(7:9)), ...
    sum(dist95(8:9)), dist95(9), 8 - meanFit];
distAvg = fitDist(0.5, lam, typ, F, wPhi);
avgRow = [0.5, jointA(0.5, lam, typ, shift0, -1, 8, ...
    inf, F, wPhi), sum((0:8) .* distAvg), ...
    sum(distAvg(7:9)), sum(distAvg(8:9)), distAvg(9)];

% Failure 1: two-group mixture population.
delta = 0.6;
aSmall = jointA(k95, lam, typ, -delta * ones(1, 8), ...
    -1, 8, inf, F, wPhi);
aLarge = jointA(k95, lam, typ, delta * ones(1, 8), ...
    -1, 8, inf, F, wPhi);
poolFactor = sqrt(1 + delta^2);
kEff = k95 * poolFactor;
aSmallP = jointA(kEff, lam, typ, -delta * ones(1, 8), ...
    -1, 8, inf, F, wPhi);
aLargeP = jointA(kEff, lam, typ, delta * ones(1, 8), ...
    -1, 8, inf, F, wPhi);
mixRow = [delta, aSmall, aLarge, (aSmall + aLarge) / 2, ...
    a95, poolFactor, kEff, aSmallP, aLargeP, ...
    (aSmallP + aLargeP) / 2, cBase + cAdj * kEff^2, ...
    cBase + cAdj * kEff^2 ...
    + pExcl * (1 - (aSmallP + aLargeP) / 2), cost95];

% Failure 2: correlation misspecification.
aWeak = jointA(k95, 0.3 * lam, typ, shift0, -1, 8, inf, ...
    F, wPhi);
corrMiss = zeros(2, 8);
corrMiss(1, :) = [1, 0.3, a95, aWeak, a95 - aWeak, ...
    (a95 - aWeak) / aWeak, nWork * (1 - a95), ...
    nWork * (1 - aWeak)];
corrMiss(2, :) = [0, 1, ind95, a95, ind95 - a95, ...
    (ind95 - a95) / a95, nWork * (1 - ind95), ...
    nWork * (1 - a95)];

% Failure 3: adjustability unused.
aNoAdj = jointA(k95, lam, typ, shift0, 0.35, 8, inf, ...
    F, wPhi);
noAdjRow = [0.35, a95, aNoAdj, (a95 + aNoAdj) / 2, ...
    nWork * (1 - aNoAdj), nWork * (1 - a95), ...
    nWork * (a95 - aNoAdj), ...
    cBase + cAdj * k95^2 + pExcl * (1 - aNoAdj)];
tolRows = zeros(4, 2);
tols = [0.15 0.35 0.6 1.0];
for i = 1:4
    tolRows(i, :) = [tols(i), jointA(k95, lam, typ, ...
        shift0, tols(i), 8, inf, F, wPhi)];
end

% Failure 4: clothing and shoe shifts.
clothShift = [0.8 0 0 1.0 0.7 0 0 0.5];
aCloth = jointA(k95, lam, typ, clothShift, -1, 8, inf, ...
    F, wPhi);
kRestore = kForTarget(a95, lam, typ, clothShift, F, wPhi);
clothRow = [clothShift, aCloth, a95, a95 - aCloth, ...
    nWork * (1 - aCloth), kRestore, normcdf(kRestore), ...
    cAdj * (kRestore^2 - k95^2)];

% Failure 5: lognormal hip breadth.
sigL = sqrt(log(1 + (sd(8) / mu(8))^2));
muL = log(mu(8)) - sigL^2 / 2;
limN = mu(8) + k95 * sd(8);
hipBound = (log(limN) - muL) / sigL;
aLogn = jointA(k95, lam, typ, shift0, -1, 8, hipBound, ...
    F, wPhi);
lognRow = [muL, sigL, limN, exp(muL + sigL * k95), ...
    normcdf(hipBound), normcdf(k95), aLogn, a95, ...
    a95 - aLogn];

% Break-even of the redesign programme.
save95v90 = polRows(3, 10) - polRows(4, 10);
beRow = [50000, save95v90, 50000 / save95v90, ...
    50000 / (nWork * save95v90), cost95 - costStar, ...
    nWork * (cost95 - costStar)];

pr([nDim, nWork, cBase, cAdj, pExcl, k95, fLo, fHi, ...
    h, nGrid]);
for i = 1:8
    pr(dimRows(i, :));
end
for i = 1:6
    pr(polRows(i, :));
end
pr([kStar, normcdf(kStar), aStar, costStar, cost95, ...
    cost95 - costStar, nWork * (cost95 - costStar), ...
    2 * cAdj * kStar, pExcl * derivA]);
for i = 1:4
    pr(tgtRows(i, :));
end
for d = 1:8
    pr(cntRows(d, :));
end
for i = 1:5
    pr(corrRows(i, :));
end
pr(fitRow);
pr(avgRow);
pr(mixRow);
for i = 1:2
    pr(corrMiss(i, :));
end
pr(noAdjRow);
for i = 1:4
    pr(tolRows(i, :));
end
pr(clothRow);
pr(lognRow);
pr(beRow);
pr(a95 > 0.6 && a95 < 0.7 && ind95 < a95 - 0.05);
pr(tgtRows(2, 2) > 2.2 && tgtRows(2, 3) > 0.98);
mono = 1;
for d = 2:8
    if cntRows(d, 2) >= cntRows(d - 1, 2)
        mono = 0;
    end
end
pr(mono == 1 && cntRows(1, 2) > 0.89);
pr(corrRows(5, 3) > corrRows(1, 3) + 0.05 ...
    && abs(corrRows(1, 3) - ind95) < 1e-9);
pr(costStar < cost95 && kStar > k95 ...
    && abs(2 * cAdj * kStar - pExcl * derivA) < 1);
pr(mixRow(4) < a95 - 0.08 && aLarge < aSmall ...
    && mixRow(10) > a95);
pr(aNoAdj < 0.05 && (a95 + aNoAdj) / 2 < a95 * 0.6);
pr(aCloth < a95 - 0.2 && kRestore > 2 ...
    && (a95 - aLogn) < 0.01 && aLogn < a95);
pr(abs(sum(dist95) - 1) < 1e-9 ...
    && abs(dist95(9) - a95) < 1e-9 && meanFit > 7);
pr(avgRow(2) < 0.05 && avgRow(3) < 5);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function A = jointA(k, lam, typ, shift, adjTol, dUse, ...
        hipBound, F, wPhi)
    p = ones(size(F));
    for i = 1:dUse
        a = -inf; b = inf;
        if typ(i) == 0
            kk = k;
            if adjTol >= 0
                kk = adjTol;
            end
            a = -kk; b = kk;
        elseif typ(i) == 1
            b = k;
        else
            a = -k;
        end
        if i == 8 && hipBound < inf
            b = hipBound;
        end
        a = a - shift(i);
        b = b - shift(i);
        s = sqrt(1 - lam(i)^2);
        p = p .* (normcdf((b - lam(i) * F) / s) ...
            - normcdf((a - lam(i) * F) / s));
    end
    A = sum(wPhi .* p);
end

function c = totCost(k, lam, typ, F, wPhi, cBase, ...
        cAdj, pExcl)
    A = jointA(k, lam, typ, zeros(1, 8), -1, 8, inf, ...
        F, wPhi);
    c = cBase + cAdj * k^2 + pExcl * (1 - A);
end

function ind = indepProd(k, typ, dUse)
    ind = 1;
    for i = 1:dUse
        if typ(i) == 0
            ind = ind * (2 * normcdf(k) - 1);
        else
            ind = ind * normcdf(k);
        end
    end
end

function kReq = kForTarget(target, lam, typ, shift, ...
        F, wPhi)
    lo = 0; hi = 4;
    for it = 1:80
        mid = (lo + hi) / 2;
        A = jointA(mid, lam, typ, shift, -1, 8, inf, ...
            F, wPhi);
        if A < target
            lo = mid;
        else
            hi = mid;
        end
    end
    kReq = (lo + hi) / 2;
end

function dist = fitDist(k, lam, typ, F, wPhi)
    dp = zeros(numel(F), 9);
    dp(:, 1) = 1;
    for i = 1:8
        a = -inf; b = inf;
        if typ(i) == 0
            a = -k; b = k;
        elseif typ(i) == 1
            b = k;
        else
            a = -k;
        end
        s = sqrt(1 - lam(i)^2);
        p = normcdf((b - lam(i) * F) / s) ...
            - normcdf((a - lam(i) * F) / s);
        p = p.';
        for j = i:-1:1
            dp(:, j + 1) = dp(:, j + 1) .* (1 - p) ...
                + dp(:, j) .* p;
        end
        dp(:, 1) = dp(:, 1) .* (1 - p);
    end
    dist = zeros(1, 9);
    for j = 1:9
        dist(j) = sum(wPhi .* dp(:, j).');
    end
end
