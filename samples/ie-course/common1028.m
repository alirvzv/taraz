% Component commonality under a redesign budget
% (step 1028): which component families should be
% commonalised across products, and which kept
% dedicated?  The inventory thread already holds
% pooling of stock across locations (riskpool.m,
% transship.m, twoechelon.m) and joint replenishment
% (jointrep.m), but no workflow prices the design
% decision itself: one common part pools the demand
% of every product and kills SKUs, yet the common
% part is over-specified for most products (unit-cost
% penalty), often slower to source (longer lead
% time), and commonalising a family costs one-time
% redesign money that must compete for one budget.
% After Baker, Magazine and Nuttle, "The effect of
% commonality on safety stock in a simple inventory
% model", Management Science (1986), and Eynan and
% Rosenblatt, "Component commonality effects on
% inventory costs", IIE Transactions (1996); the
% pooling term is the square-root law.
%
% Model, all data synthetic and stated below.  K = 6
% products with demand shares 30/24/18/13/9/6 percent
% share G = 9 component families; every product uses
% one unit of every family.  Family g has total annual
% mean demand Dtot, demand coefficient of variation
% cv (product i: mean Dtot*share(i), annual demand
% std cv*mean), dedicated unit cost c, common-part
% unit-cost penalty pen (common unit cost c*(1+pen)),
% dedicated lead time ld days, common lead time lc
% days, and one-time redesign investment inv
% (thousand dollars).  Product demands within a
% family are equicorrelated with correlation rho:
% pooled annual demand std is sqrt(V0 + rho*V1) with
% V0 = sum sigma(i)^2 and V1 = (sum sigma(i))^2 - V0,
% so rho = 1 pools nothing.  Safety stock at cycle
% service level 95% (z = norminv(0.95)) is
% z * (demand std) * sqrt(lead/365), summed over
% products when dedicated, once on the pooled std
% when common.  Annual cost of a family is purchase
% Dtot*unitcost + holding 0.25*unitcost*safetyStock
% + 4000 per SKU-year (procurement, quality,
% obsolescence administration): K SKUs dedicated,
% 1 SKU common.  Saving(g) = dedicated cost - common
% cost may be negative: commonality is not a virtue
% in itself.  The decision is the subset of families
% to commonalise maximising total annual saving
% subject to sum inv <= B = 60 (thousand dollars),
% solved exactly by enumerating all 2^9 = 512
% subsets; families are coupled only through the
% budget, which is exactly where thumb rules fail.
%
% Thumb rules priced on the same numbers: commonalise
% nothing, commonalise everything (infeasible here:
% it spends 148 against a budget of 60, and its
% saving is printed anyway), greedy by saving per
% redesign dollar, greedy by raw saving, and the
% unconstrained set of all positive-saving families.
% The budget curve re-solves exactly at budgets
% 0:10:80 and 92 (92 funds every positive family).
% Each family also prints rhoStar, the demand
% correlation at which its saving is exactly zero
% (closed form; below 0 it never pays at any
% feasible correlation, above 1 it pays even when
% demands move together), with the saving at rho = 0
% and rho = 1 beside it: pooling is a bet on
% correlation, and rhoStar prices that bet.
%
% Fragility, each scenario re-enumerated exactly
% under the same budget, the base subset held fixed
% and its regret against re-optimising recorded:
%   rho truly 0.6 or 0 (correlation misread),
%   demand CV truly 0.6x or 1.5x the estimate,
%   unit-cost penalty truly double,
%   common lead time truly 1.5x,
%   service level truly 99% instead of 95%,
%   SKU administration truly half the estimate --
%   the term that dominates the decomposition, so
%   the one whose misreading must be priced.
% Limits: demand is normal and stationary, one
% common part serves all products (no partial
% commonality across a subset of products), cycle
% stock and order quantities are not re-optimised,
% quality and warranty effects of a shared part
% (one defect now hits every product) are outside
% the model, and the redesign investment is a hard
% budget, not amortised into the annual cost --
% payback is printed so the reader can judge it.

shares = [0.30 0.24 0.18 0.13 0.09 0.06];
K = 6; G = 9;
% Dtot, cv, c, pen, ld, lc, inv (k$)
DATA = [12000 0.55  42 0.04 30 45 18;
         8000 0.80  18 0.10 21 35 12;
        20000 0.25   9 0.06 14 28  9;
         5000 1.10  65 0.15 45 60 26;
        15000 0.40  25 0.03 30 40 15;
         3000 0.90 120 0.20 60 75 30;
        25000 0.18   6 0.08 10 21  7;
         9000 0.65  33 0.07 25 38 20;
         6500 0.50  50 0.05 35 50 11];
F = 4000; irate = 0.25; rho0 = 0.10;
z95 = norminv(0.95); B = 60;

% Base family economics.
SAVE = zeros(1, G); SSD = zeros(1, G); SSC = zeros(1, G);
COSTD = zeros(1, G); COSTC = zeros(1, G);
INV = zeros(1, G); RHOSTAR = zeros(1, G);
SAVE0 = zeros(1, G); SAVE1 = zeros(1, G);
for g = 1:G
    Dtot = DATA(g, 1); cv = DATA(g, 2); c = DATA(g, 3);
    pen = DATA(g, 4); ld = DATA(g, 5); lc = DATA(g, 6);
    INV(g) = DATA(g, 7);
    sig = cv * Dtot * shares;
    sumSig = sum(sig); V0 = sum(sig .^ 2);
    V1 = sumSig^2 - V0;
    cc = c * (1 + pen);
    ssd = z95 * sumSig * sqrt(ld / 365);
    ssc = z95 * sqrt(V0 + rho0 * V1) * sqrt(lc / 365);
    costd = Dtot * c + irate * c * ssd + K * F;
    costc = Dtot * cc + irate * cc * ssc + F;
    SAVE(g) = costd - costc;
    SSD(g) = ssd; SSC(g) = ssc;
    COSTD(g) = costd; COSTC(g) = costc;
    % Break-even correlation, closed form.
    A = costd - Dtot * cc - F;
    if A <= 0
        RHOSTAR(g) = -1;
    else
        RHOSTAR(g) = ((A / (irate * cc * z95 ...
            * sqrt(lc / 365)))^2 - V0) / V1;
    end
    SAVE0(g) = costd - Dtot * cc - F - irate * cc ...
        * z95 * sqrt(V0) * sqrt(lc / 365);
    SAVE1(g) = costd - Dtot * cc - F - irate * cc ...
        * z95 * sumSig * sqrt(lc / 365);
    fprintf(['FAM %d Dtot %.10g cv %.10g c %.10g ' ...
        'pen %.10g ld %.10g lc %.10g inv %.10g ' ...
        'save %.10g ssd %.10g ssc %.10g costd %.10g ' ...
        'costc %.10g rhoStar %.10g saveRho0 %.10g ' ...
        'saveRho1 %.10g\n'], g, Dtot, cv, c, pen, ld, ...
        lc, INV(g), SAVE(g), ssd, ssc, costd, costc, ...
        RHOSTAR(g), SAVE0(g), SAVE1(g));
end
dedTotal = sum(COSTD);

% Scenario savings: 8 scenarios x 9 families.
RHO_S = [0.10 0.60 0.00 0.10 0.10 0.10 0.10 0.10 0.10];
CV_S  = [1 1 1 0.6 1.5 1 1 1 1];
PEN_S = [1 1 1 1 1 2 1 1 1];
LC_S  = [1 1 1 1 1 1 1.5 1 1];
Z_S   = [z95 z95 z95 z95 z95 z95 z95 norminv(0.99) z95];
F_S   = [1 1 1 1 1 1 1 1 0.5];
SCENSAVE = zeros(9, G);
for s = 1:9
    for g = 1:G
        Dtot = DATA(g, 1); cv = DATA(g, 2) * CV_S(s);
        c = DATA(g, 3); pen = DATA(g, 4) * PEN_S(s);
        ld = DATA(g, 5); lc = DATA(g, 6) * LC_S(s);
        sig = cv * Dtot * shares;
        sumSig = sum(sig); V0 = sum(sig .^ 2);
        V1 = sumSig^2 - V0;
        cc = c * (1 + pen);
        ssd = Z_S(s) * sumSig * sqrt(ld / 365);
        ssc = Z_S(s) * sqrt(V0 + RHO_S(s) * V1) ...
            * sqrt(lc / 365);
        Fs = F * F_S(s);
        SCENSAVE(s, g) = (Dtot * c + irate * c * ssd ...
            + K * Fs) - (Dtot * cc + irate * cc * ssc + Fs);
    end
end

% Exact subset optimisation, one generic enumeration
% for the base optimum, the budget curve and every
% scenario.  Task 1: base at B.  Tasks 2..11: base
% savings at the budget curve.  Tasks 12..19:
% scenarios 1..9 at B.
BUDGETS = [0 10 20 30 40 50 60 70 80 92];
bestMask = zeros(1, 20); bestSave = zeros(1, 20);
bestInv = zeros(1, 20);
for task = 1:20
    if task == 1
        sv = SAVE; bud = B;
    elseif task <= 11
        sv = SAVE; bud = BUDGETS(task - 1);
    else
        sv = SCENSAVE(task - 11, :); bud = B;
    end
    bm = 0; bs = 0; bi = 0;
    for mask = 0:511
        ssum = 0; isum = 0;
        for g = 1:G
            if mod(floor(mask / 2^(g - 1)), 2) == 1
                ssum = ssum + sv(g);
                isum = isum + INV(g);
            end
        end
        if isum <= bud && ssum > bs
            bs = ssum; bm = mask; bi = isum;
        end
    end
    bestMask(task) = bm; bestSave(task) = bs;
    bestInv(task) = bi;
end

optMask = bestMask(1); optSave = bestSave(1);
optInv = bestInv(1);
nOpt = 0;
for g = 1:G
    if mod(floor(optMask / 2^(g - 1)), 2) == 1
        nOpt = nOpt + 1;
    end
end
fprintf(['OPT mask %d saving %.10g invest %.10g ' ...
    'totalCost %.10g dedicatedTotal %.10g ' ...
    'payback %.10g nOpt %d\n'], optMask, optSave, ...
    optInv, dedTotal - optSave, dedTotal, ...
    optInv * 1000 / optSave, nOpt);

% Thumb rules.  Greedy orders by selection sort.
ruleMask = zeros(1, 5); ruleSave = zeros(1, 5);
ruleInv = zeros(1, 5);
ruleMask(2) = 511;
ruleSave(2) = sum(SAVE); ruleInv(2) = sum(INV);
for rule = 3:4
    key = zeros(1, G);
    for g = 1:G
        if rule == 3
            key(g) = SAVE(g) / INV(g);
        else
            key(g) = SAVE(g);
        end
    end
    ord = 1:G;
    for a = 1:G
        for b = a + 1:G
            if key(ord(b)) > key(ord(a))
                tmp = ord(a); ord(a) = ord(b);
                ord(b) = tmp;
            end
        end
    end
    m = 0; ssum = 0; isum = 0;
    for a = 1:G
        g = ord(a);
        if SAVE(g) > 0 && isum + INV(g) <= B
            m = m + 2^(g - 1);
            ssum = ssum + SAVE(g);
            isum = isum + INV(g);
        end
    end
    ruleMask(rule) = m; ruleSave(rule) = ssum;
    ruleInv(rule) = isum;
end
m = 0; ssum = 0; isum = 0;
for g = 1:G
    if SAVE(g) > 0
        m = m + 2^(g - 1);
        ssum = ssum + SAVE(g); isum = isum + INV(g);
    end
end
ruleMask(5) = m; ruleSave(5) = ssum; ruleInv(5) = isum;
for rule = 1:5
    fprintf('RULE %d mask %d saving %.10g invest %.10g\n', ...
        rule, ruleMask(rule), ruleSave(rule), ...
        ruleInv(rule));
end

% Decomposition of the optimum saving: purchase
% penalty paid, safety-stock holding saved, SKU
% administration saved.
purchPen = 0; holdSaved = 0;
for g = 1:G
    if mod(floor(optMask / 2^(g - 1)), 2) == 1
        purchPen = purchPen + DATA(g, 1) * DATA(g, 3) ...
            * DATA(g, 4);
        holdSaved = holdSaved + irate * (DATA(g, 3) ...
            * SSD(g) - DATA(g, 3) * (1 + DATA(g, 4)) ...
            * SSC(g));
    end
end
skuSaved = nOpt * (K - 1) * F;
fprintf(['DECOMP purchPen %.10g holdSaved %.10g ' ...
    'skuSaved %.10g saving %.10g\n'], purchPen, ...
    holdSaved, skuSaved, ...
    -purchPen + holdSaved + skuSaved);

for t = 1:10
    fprintf(['BUDGET %.10g mask %d saving %.10g ' ...
        'invest %.10g\n'], BUDGETS(t), ...
        bestMask(t + 1), bestSave(t + 1), ...
        bestInv(t + 1));
end

for s = 1:9
    held = 0;
    for g = 1:G
        if mod(floor(optMask / 2^(g - 1)), 2) == 1
            held = held + SCENSAVE(s, g);
        end
    end
    fprintf(['SCEN %d optMask %d optSaving %.10g ' ...
        'heldSaving %.10g regret %.10g\n'], s, ...
        bestMask(s + 11), bestSave(s + 11), held, ...
        bestSave(s + 11) - held);
end

% Outside identities: square-root law at equal
% sigmas, no pooling at rho = 1 (family 1), the
% normal loss function at z95, service recovery.
sigEq = 100;
sqrtLaw = sqrt(K * sigEq^2) / (K * sigEq);
sig1 = DATA(1, 2) * DATA(1, 1) * shares;
V01 = sum(sig1 .^ 2); V11 = sum(sig1)^2 - V01;
rho1Ratio = sqrt(V01 + V11) / sum(sig1);
lossZ = normpdf(z95) - z95 * (1 - normcdf(z95));
fprintf(['IDENT z95 %.10g z99 %.10g phiZ95 %.10g ' ...
    'lossZ95 %.10g sqrtLawRatio %.10g invSqrtK %.10g ' ...
    'rho1Ratio %.10g service %.10g\n'], z95, ...
    norminv(0.99), normpdf(z95), lossZ, sqrtLaw, ...
    1 / sqrt(K), rho1Ratio, normcdf(z95));
