% Remanufacturing and product recovery (step 1023):
% the buy-back price for used cores and the grade
% disposition threshold, decided together.  The
% inventory thread already holds EOQ variants
% (eoq.m, eoqdisc.m, eoqshort.m), (s,S) and
% newsvendor stock (ssinv.m, newsvendor.m), MRP and
% Wagner-Whitin lot sizing (mrp.m, ww.m), aggregate
% planning (aggplan.m) and multi-echelon stock
% (twoechelon.m, clarkscarf.m) -- every one of them
% a forward flow.  No workflow runs the reverse
% flow: cores come back only if the firm pays for
% them, paying more brings back worse cores, and
% each returned core must be dispositioned --
% remanufactured on a capacity-limited line or
% salvaged.  That joint decision is absent, and
% is here.
%
% Model, per year, all data synthetic and stated
% below.  Serviceable demand D = 20000 units at
% price 600; a new unit costs cnew = 360 and fills
% whatever remanufacturing does not.  Offering a
% buy-back price a per core (menu 0:5:200, 41
% values, enumerated exactly) returns
%   Q(a) = Qmax (1 - exp(-a / a0)),
% Qmax = 14000, a0 = 70: returns saturate, the
% first money buys far more cores than the last.
% Inspection costs 15 per returned core and grades
% it 1 (best) to 5 (worst).  The grade mix worsens
% with a -- adverse selection: w_g(a) is proportional
% to w0_g exp(k_g a / 100) with k rising in g, so a
% generous buy-back disproportionately attracts the
% cores their owners know are poor.
%
% Disposition: grades up to a threshold t (0..5) may
% be attempted on the remanufacturing line; the rest
% are salvaged at once.  Grade g costs cg per
% attempt, succeeds with yield yg (a failed attempt
% is salvaged), salvages for sg if not attempted,
% and consumes hg line hours.  Line capacity is
% K = 7000 hours a year, allocated to attempted
% grades by value per hour, delta_g / hg, where
%   delta_g = yg (cnew - sg) - cg
% is the gain of attempting one grade-g core over
% salvaging it: a success displaces a new unit, a
% failure still salvages, the attempt costs cg.
% Cores are divisible (annual flows), so this
% fractional-knapsack allocation is exact.  The
% threshold is a commitment: a grade up to t is
% attempted whenever hours remain, even if a
% misreading of yield or cost has turned its delta
% negative -- that exposure is what the fragility
% table prices.  Note
% the priority order is NOT grade order: grade 3
% outranks grade 2 per hour, so a threshold on
% grade and a priority on hours are two different
% instruments and both are priced here.
%
% Profit is direct accounting: revenue on D units
% (any remanufactured surplus above D is valued at
% 200 a unit), minus new production, buy-back,
% inspection and attempt costs, plus all salvage.
% Carbon is reported beside profit, not inside it:
% 85 kg per new unit, 22 kg per attempt, 3 kg per
% returned core for collection and inspection; a
% carbon-price table then re-optimises (a, t) with
% the price internalised.  Fragility re-enumerates
% the whole menu under each misreading and records
% the regret of holding the base (a, t): yield
% 10 points low, new-unit cost 300 or 420, return
% pool half the estimate, returns twice as expensive
% to attract (a0 doubled), adverse selection twice
% as strong or absent, salvage values halved, and
% remanufacturing cost 20% high.
%
% Limits: demand and price are fixed (remanufactured
% units neither cannibalise nor expand the market);
% returns respond to this year's price with no lag
% from past sales; grade is observed perfectly at
% inspection; yields are independent of volume and
% of each other; no core inventory is carried
% between years, so a core not attempted is salvaged
% now; salvage prices do not fall when salvage
% volume rises.

D = 20000; price = 600; cnew = 360; insp = 15;
Qmax = 14000; a0 = 70; scale = 1; vexc = 200;
K = 7000;
cg = [90 170 180 270 350];
yg = [0.98 0.95 0.90 0.82 0.70];
sg = [45 38 30 22 15];
hg = [1.0 2.2 1.6 3.0 4.5];
w0 = [0.30 0.28 0.22 0.13 0.07];
kk = [-0.2 0 0.2 0.45 0.7];

delta = yg .* (cnew - sg) - cg;
[~, ord] = sort(delta ./ hg, 'descend');
for g = 1:5
    fprintf(['GRADE %d delta %.10g deltah %.10g ' ...
        'cg %.10g yg %.10g sg %.10g hg %.10g\n'], ...
        g, delta(g), delta(g) / hg(g), cg(g), ...
        yg(g), sg(g), hg(g));
end
fprintf('PRIORITY ord1 %d ord2 %d ord3 %d ord4 %d ord5 %d\n', ...
    ord(1), ord(2), ord(3), ord(4), ord(5));

% Full menu: buy-back price by disposition threshold.
amenu = 0:5:200; na = 41;
PROF = zeros(na, 6); CO2 = zeros(na, 6);
for ai = 1:na
    for t = 0:5
        [p, ~, ~, ~, ~, ~, ~, ~, co2] = reman_eval( ...
            amenu(ai), t, K, D, price, cnew, insp, ...
            Qmax, a0, scale, vexc, cg, yg, sg, hg, w0, kk);
        PROF(ai, t + 1) = p;
        CO2(ai, t + 1) = co2;
    end
end

% Optimum; ties break to the smallest a, then the
% smallest t, so a threshold the capacity never
% reaches is never reported as the decision.  The
% runner-up is the best profit at a different
% buy-back price, so the t-tie at the optimum does
% not masquerade as a rival policy.
bestP = -1e18; bestA = 0; bestT = 0;
for ai = 1:na
    for t = 0:5
        if PROF(ai, t + 1) > bestP + 1e-6
            bestP = PROF(ai, t + 1);
            bestA = amenu(ai); bestT = t;
        end
    end
end
secondP = -1e18;
for ai = 1:na
    for t = 0:5
        if amenu(ai) ~= bestA ...
                && PROF(ai, t + 1) > secondP
            secondP = PROF(ai, t + 1);
        end
    end
end
baseline = D * (price - cnew);
[~, Q, w, att, succ, newU, salv, hours, co2] = ...
    reman_eval(bestA, bestT, K, D, price, cnew, insp, ...
    Qmax, a0, scale, vexc, cg, yg, sg, hg, w0, kk);
co2base = D * 85;
fprintf(['OPT a %.10g t %d profit %.10g second %.10g ' ...
    'baseline %.10g gain %.10g Q %.10g succ %.10g ' ...
    'newUnits %.10g attTotal %.10g hours %.10g ' ...
    'salv %.10g remanShare %.10g returnRate %.10g ' ...
    'yieldOverall %.10g co2 %.10g co2base %.10g ' ...
    'co2savePct %.10g\n'], bestA, bestT, bestP, ...
    secondP, baseline, bestP - baseline, Q, succ, ...
    newU, sum(att), hours, salv, succ / D, Q / D, ...
    succ / sum(att), co2, co2base, ...
    100 * (co2base - co2) / co2base);
fprintf(['MIX w1 %.10g w2 %.10g w3 %.10g w4 %.10g ' ...
    'w5 %.10g cores1 %.10g cores2 %.10g cores3 %.10g ' ...
    'cores4 %.10g cores5 %.10g\n'], w(1), w(2), w(3), ...
    w(4), w(5), Q * w(1), Q * w(2), Q * w(3), ...
    Q * w(4), Q * w(5));
fprintf(['ATT att1 %.10g att2 %.10g att3 %.10g ' ...
    'att4 %.10g att5 %.10g\n'], att(1), att(2), ...
    att(3), att(4), att(5));

% Named thresholds, each at its own best buy-back
% price, plus two fixed folk policies: pay 100 and
% attempt everything, and salvage-only at its best.
for t = 0:5
    bp = -1e18; ba = 0;
    for ai = 1:na
        if PROF(ai, t + 1) > bp + 1e-6
            bp = PROF(ai, t + 1); ba = amenu(ai);
        end
    end
    fprintf('NAMED t %d bestA %.10g profit %.10g\n', ...
        t, ba, bp);
end
ai100 = 21;   % a = 100 on the menu
fprintf(['FOLK a100t5 %.10g a100t3 %.10g a0 %.10g ' ...
    'a200t5 %.10g\n'], PROF(ai100, 6), PROF(ai100, 4), ...
    PROF(1, 1), PROF(na, 6));

% Flatness in a at the optimal threshold, and the
% last menu price that still beats doing nothing.
bai = bestA / 5 + 1;
lastGood = 0;
for ai = 1:na
    if PROF(ai, bestT + 1) >= baseline
        lastGood = amenu(ai);
    end
end
fprintf(['FLAT minus %.10g best %.10g plus %.10g ' ...
    'lastGoodA %.10g\n'], PROF(bai - 1, bestT + 1), ...
    bestP, PROF(bai + 1, bestT + 1), lastGood);

% Capacity: re-optimised (a, t) at each line size,
% so the shadow value of an hour is read off the
% re-optimised profit, not asserted.
for Kx = [5000 6000 7000 8000 9000 11000 1000000000]
    bp = -1e18; ba = 0; bt = 0;
    for ai = 1:na
        for t = 0:5
            [p, ~, ~, ~, ~, ~, ~, ~, ~] = reman_eval( ...
                amenu(ai), t, Kx, D, price, cnew, insp, ...
                Qmax, a0, scale, vexc, cg, yg, sg, hg, ...
                w0, kk);
            if p > bp + 1e-6
                bp = p; ba = amenu(ai); bt = t;
            end
        end
    end
    fprintf(['CAP K %.10g bestA %.10g bestT %d ' ...
        'profit %.10g\n'], Kx, ba, bt, bp);
end

% Carbon price internalised, per tonne, re-optimised
% over the same menu from the stored profit and CO2.
for cp = [0 40 80 160 800]
    bp = -1e18; ba = 0; bt = 0; bco2 = 0;
    for ai = 1:na
        for t = 0:5
            p = PROF(ai, t + 1) - cp * CO2(ai, t + 1) / 1000;
            if p > bp + 1e-6
                bp = p; ba = amenu(ai); bt = t;
                bco2 = CO2(ai, t + 1);
            end
        end
    end
    fprintf(['CARBON cp %.10g bestA %.10g bestT %d ' ...
        'netProfit %.10g co2 %.10g\n'], cp, ba, bt, ...
        bp, bco2);
end

% Fragility scenarios.  Each row of SC is a code;
% the parameter change is applied to fresh copies.
% 1 base, 2 yield -0.10, 3 cnew 300, 4 cnew 420,
% 5 Qmax halved, 6 a0 doubled, 7 adverse x2,
% 8 adverse none, 9 salvage halved, 10 cg +20%.
for s = 1:10
    ygS = yg; cnewS = cnew; QmaxS = Qmax; a0S = a0;
    scaleS = scale; sgS = sg; cgS = cg;
    if s == 2
        ygS = max(yg - 0.10, 0);
    elseif s == 3
        cnewS = 300;
    elseif s == 4
        cnewS = 420;
    elseif s == 5
        QmaxS = Qmax / 2;
    elseif s == 6
        a0S = a0 * 2;
    elseif s == 7
        scaleS = 2;
    elseif s == 8
        scaleS = 0;
    elseif s == 9
        sgS = sg / 2;
    elseif s == 10
        cgS = cg * 1.2;
    end
    bp = -1e18; ba = 0; bt = 0; baseP = 0;
    for ai = 1:na
        for t = 0:5
            [p, ~, ~, ~, ~, ~, ~, ~, ~] = reman_eval( ...
                amenu(ai), t, K, D, price, cnewS, insp, ...
                QmaxS, a0S, scaleS, vexc, cgS, ygS, sgS, ...
                hg, w0, kk);
            if p > bp + 1e-6
                bp = p; ba = amenu(ai); bt = t;
            end
            if amenu(ai) == bestA && t == bestT
                baseP = p;
            end
        end
    end
    fprintf(['SCEN %d bestA %.10g bestT %d ' ...
        'bestProfit %.10g baseProfit %.10g ' ...
        'regret %.10g\n'], s, ba, bt, bp, baseP, ...
        bp - baseP);
end

% Identities that must hold whatever the menu says.
fprintf(['IDENT mixSum %.10g Q0 %.10g succNew %.10g ' ...
    'hoursSlack %.10g delta5 %.10g w5at0 %.10g ' ...
    'w5at200 %.10g\n'], sum(w), ...
    Qmax * (1 - exp(0)), succ + newU, K - hours, ...
    delta(5), w0(5), ...
    w0(5) * exp(kk(5) * 2) / sum(w0 .* exp(kk * 2)));

function [profit, Q, w, att, succ, newU, salv, ...
        hours, co2] = reman_eval(a, t, K, D, price, ...
        cnew, insp, Qmax, a0, scale, vexc, cg, yg, ...
        sg, hg, w0, kk)
    % One (buy-back price, threshold) pair by direct
    % accounting.  Capacity hours go to attempted
    % grades in delta-per-hour order.
    if a == 0
        Q = 0;
    else
        Q = Qmax * (1 - exp(-a / a0));
    end
    w = w0 .* exp(scale * kk * a / 100);
    w = w / sum(w);
    cores = Q * w;
    delta = yg .* (cnew - sg) - cg;
    [~, ord] = sort(delta ./ hg, 'descend');
    att = zeros(1, 5);
    rem = K;
    for j = 1:5
        g = ord(j);
        if g <= t
            att(g) = min(cores(g), rem / hg(g));
            rem = rem - att(g) * hg(g);
        end
    end
    succ = sum(att .* yg);
    newU = max(D - succ, 0);
    exc = max(succ - D, 0);
    salv = sum((cores - att) .* sg) ...
        + sum(att .* (1 - yg) .* sg);
    profit = price * min(succ + newU, D) + vexc * exc ...
        - cnew * newU - a * Q - insp * Q ...
        - sum(att .* cg) + salv;
    hours = K - rem;
    co2 = newU * 85 + sum(att) * 22 + Q * 3;
end
