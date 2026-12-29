% BasicMOST predetermined motion time system
% (PMTS): sequence models, index values, TMU,
% normal and standard time, method improvement
% priced exactly under budgets, and staffing.
%
% The course set had timestudy.m (stopwatch
% study with Westinghouse rating) and
% worksamp.m (ratio-delay sampling), but no
% predetermined time system: no sequence model,
% no index value, no TMU, and no standard built
% from a described method instead of an observed
% one.  This is that workflow, end to end:
% method description -> TMU -> standard ->
% improvement choice -> crew.
%
% References: Zandin, MOST Work Measurement
% Systems, for the BasicMOST sequence models
% and index-value table; Niebel and Freivalds,
% Methods, Standards, and Work Design, for PMTS
% practice and allowances.  The three BasicMOST
% sequence models used here, stated exactly:
%   General Move:    A B G A B P A
%   Controlled Move: A B G M X I A
%   Tool Use:        A B G A B P * A B P A
% where A is action distance, B body motion,
% G gain control, P placement, M move controlled,
% X process time, I alignment, and * the tool
% parameter (F fasten, M measure, R record in
% this job).  Each parameter takes an index
% value from the table 0, 1, 3, 6, 10, 16, 24,
% 32, 42, 54; TMU for an activity is the sum of
% its index values times 10 (the BasicMOST
% multiplier; MiniMOST uses 1, MaxiMOST 100),
% times its frequency per cycle.  One TMU is
% 0.00001 hour = 0.036 second.  No rating is
% applied: a PMTS normal time already describes
% the defined method at normal pace, which is
% the whole difference from a stopwatch study.
%
% Data provenance, stated plainly: SYNTHETIC.
% A twelve-activity electronics assembly and
% pack cell (housing, PCB, press seat, four
% screws got and driven, cover, clip alignment,
% two torque checks, label, scan-and-record,
% carton, carton pushed to conveyor once per
% four units).  Every index value, frequency,
% improvement effect and cost, the 15 percent
% allowance, the demand levels and the stopwatch
% comparison mean are round scenario numbers
% assigned for this workflow, not data-card
% readings from a real method; the sequence
% models, the index table, the multiplier and
% the TMU definition are the published system.
% Anyone who prices a real job from these index
% values has confused the demonstration with a
% data card.
%
% The standard.  The cycle totals 3857.5 TMU =
% 138.87 seconds = 2.3145 minutes normal time;
% at 15 percent allowance the standard time is
% 2.6617 minutes, 22.54 units per hour, 180.34
% per 480-minute shift.  Driving the four
% screws alone is 1080 TMU, 28.0 percent of the
% cycle, and the top three activities (screw
% driving, screw getting, torque checking) hold
% 48.74 percent -- frequency, not any single
% index, is what makes screw work dominate:
% one screw driven is 270 TMU, less than the
% 390 TMU scan-and-record done once.  By
% parameter, action distance A holds 1595 TMU
% (41.35 percent) and placement P 830 (21.52
% percent): nearly two thirds of this standard
% is reaching and placing, so layout, not tool
% speed, is the first lever, and the tool
% parameter itself is only 680 TMU (17.63
% percent) despite fastening being the visible
% work.
%
% Improvements.  Eight method changes, each
% stated as the new index row it produces, are
% priced alone and in exact best combinations
% under five budgets by subset enumeration.
% Alone, the automatic torque driver removes
% most (360 TMU for cost 50) but the screw
% presenter removes most per cost (160 TMU for
% 15, 10.67 per unit).  Exact optima: budget 20
% buys the presenter (160 TMU, cost 15), 40 adds
% the cover chute (280, 35), 60 swaps to tray
% plus driver (430, 60), 90 takes presenter,
% driver and chute (640, 85; standard time down
% to 2.2202 minutes, 27.02 units per hour), 140
% adds tray and fixed scanner (920, 133).
% Greedy by standalone reduction per cost at
% budget 90 takes presenter, driver and tray
% (cost 75, reduction 590) and then cannot
% afford the 20-cost cover chute: a gap of 50
% TMU (7.81 percent) behind exact, with 15
% budget units stranded -- the cheap tray blocks
% the chute the cover work needed.
%
% Sensitivity, and where the system is soft.
% (1) Index choice is the standard: shifting
% every nonzero index one table step up -- a
% systematic one-step analyst bias, the worst
% case, not a random error -- inflates the
% cycle to 7122.5 TMU (+84.64 percent); one
% step down deflates it to 1682.5 (-56.38
% percent).  The table is roughly geometric, so
% index judgement errors do not average out the
% way stopwatch noise does; they compound in
% one direction.  (2) Allowance convention is
% not cosmetic: standard time as normal/(1-a)
% instead of normal*(1+a) is 2.30 percent
% larger at a = 15 percent and 6.67 percent
% larger at 25 percent, with no method change
% at all.  (3) Screw count is a design lever:
% two screws instead of four cuts the cycle to
% 3117.5 TMU, six raises it to 4597.5, a swing
% of 1480 TMU from one fastener decision.
% (4) Against a synthetic stopwatch mean of
% 128.6 seconds rated 105, rated normal time is
% 135.03 seconds and the MOST normal time sits
% 2.84 percent above it -- close, but the
% agreement proves little: both numbers describe
% the same assumed method, and a method the
% operator does not actually follow makes the
% PMTS standard exact for a job nobody performs.
%
% Staffing.  At standard time 2.6617 minutes,
% demand 320/470/610/760/905 units per shift
% needs 851.7/1251.0/1623.6/2022.9/2408.8
% standard minutes, crews of 2/3/4/5/6, and
% utilisation 88.7/86.9/84.6/84.3/83.6 percent:
% the integer crew, not the standard, sets the
% slack, and at 905 units a sixth operator is
% bought for 3.6 percent more demand than five
% crews' 901.7-unit capacity.  Leave-one-out:
% removing screw driving alone would cut the
% standard to 1.9163 minutes; removing the
% carton push, done once per four units, only
% to 2.5944 -- frequency weighting is doing
% exactly what it should.
%
% Printed, in order: 16 header numbers
% (activities, improvements, budget, total TMU,
% normal seconds, normal minutes, allowance
% percent, standard minutes, standard seconds,
% units per hour, units per shift, peak TMU,
% peak activity, top-three share percent,
% action-distance share percent, MOST-vs-rated
% difference percent).  Then the 12-by-11 index
% matrix row by row (132, zero-padded past each
% sequence length).  Then twelve activity rows,
% eleven numbers each: index, type, parameters,
% frequency, index sum, TMU once, TMU per cycle,
% share percent, rank, seconds per cycle,
% cumulative Pareto share percent at its rank.
% Then the index table: ten rows of index value,
% TMU, seconds; then three multiplier rows
% (multiplier, total TMU, seconds) for Mini,
% Basic and Maxi.  Then eight parameter rows
% (code 1..8 for A B G P M X I tool, TMU, share
% percent, rank).  Then twelve Pareto rows
% (rank, activity, TMU, share, cumulative
% share).  Then the 8-by-11 improvement index
% matrix (88), then eight improvement rows, ten
% numbers each: index, activity, cost, old index
% sum, new index sum, reduction TMU, reduction
% seconds, reduction per cost, new total TMU,
% new standard minutes.  Then five budget rows,
% fourteen numbers each: budget, cost, reduction,
% total TMU, standard minutes, units per hour,
% then the eight selection flags.  Then the
% greedy selection flags (8) and six summary
% numbers: cost, reduction, total TMU, standard
% minutes, gap to exact, gap percent.  Then five
% allowance rows (percent, standard minutes,
% units per hour, units per shift, alternative
% standard minutes, alternative difference
% percent), five index-step rows (step, total
% TMU, seconds, standard minutes, units per
% hour, percent change), five screw-count rows
% (screws, total TMU, seconds, standard minutes,
% units per hour), five staffing rows (demand,
% standard minutes needed, crew, utilisation
% percent, slack minutes, units per crew
% member), eight stopwatch-comparison numbers
% (observed mean seconds, rating percent, rated
% normal seconds, MOST normal seconds, ratio,
% difference percent, observed standard seconds,
% MOST standard seconds), twelve leave-one-out
% rows (index, total TMU without, share removed
% percent, standard minutes without, units per
% hour without).  Finally ten boolean checks.

na = 12; ni = 8; budget = 90;
typ  = [1, 1, 2, 1, 3, 1, 2, 3, 1, 3, 1, 2];
npar = [7, 7, 7, 7, 11, 7, 7, 11, 7, 11, 7, 7];
freq = [1, 1, 1, 4, 4, 1, 1, 2, 1, 1, 1, 0.25];
idx = [6,0,1,6,0,3,0,0,0,0,0; ...
       3,0,1,3,0,6,0,0,0,0,0; ...
       3,0,1,3,6,3,0,0,0,0,0; ...
       3,0,1,3,0,3,0,0,0,0,0; ...
       3,0,1,3,0,6,10,3,0,1,0; ...
       6,3,1,6,0,6,0,0,0,0,0; ...
       3,0,3,6,3,10,0,0,0,0,0; ...
       3,0,1,3,0,3,6,3,0,1,0; ...
       3,0,3,3,0,10,0,0,0,0,0; ...
       6,0,1,6,0,3,16,6,0,1,0; ...
       10,6,3,10,3,6,0,0,0,0,0; ...
       6,3,1,16,10,3,0,0,0,0,0];
% parameter codes: A1 B2 G3 P4 M5 X6 I7 tool8
code = [1,2,3,1,2,4,1,0,0,0,0; ...
        1,2,3,1,2,4,1,0,0,0,0; ...
        1,2,3,5,6,7,1,0,0,0,0; ...
        1,2,3,1,2,4,1,0,0,0,0; ...
        1,2,3,1,2,4,8,1,2,4,1; ...
        1,2,3,1,2,4,1,0,0,0,0; ...
        1,2,3,5,6,7,1,0,0,0,0; ...
        1,2,3,1,2,4,8,1,2,4,1; ...
        1,2,3,1,2,4,1,0,0,0,0; ...
        1,2,3,1,2,4,8,1,2,4,1; ...
        1,2,3,1,2,4,1,0,0,0,0; ...
        1,2,3,5,6,7,1,0,0,0,0];
tab = [0, 1, 3, 6, 10, 16, 24, 32, 42, 54];
allow = 0.15;

tmu = zeros(1, na); isum = zeros(1, na);
for i = 1:na
    s = 0;
    for k = 1:11
        s = s + idx(i, k);
    end
    isum(i) = s;
    tmu(i) = 10 * s * freq(i);
end
tot = sum(tmu);
normSec = tot * 0.036;
normMin = normSec / 60;
stdMin = normMin * (1 + allow);
peak = 0; peakI = 1;
for i = 1:na
    if tmu(i) > peak
        peak = tmu(i); peakI = i;
    end
end
top3 = 0;
for i = 1:na
    if rankTie(tmu, i) <= 3
        top3 = top3 + tmu(i);
    end
end
parTmu = zeros(1, 8);
for i = 1:na
    for k = 1:11
        if code(i, k) > 0
            parTmu(code(i, k)) = parTmu(code(i, k)) + ...
                10 * idx(i, k) * freq(i);
        end
    end
end
obsMean = 128.6; rating = 105;
ratedSec = obsMean * rating / 100;

pr([na, ni, budget, tot, normSec, normMin, ...
    100 * allow, stdMin, stdMin * 60, 60 / stdMin, ...
    480 / stdMin, peak, peakI, 100 * top3 / tot, ...
    100 * parTmu(1) / tot, ...
    100 * (normSec / ratedSec - 1)]);

for i = 1:na
    for k = 1:11
        pr(idx(i, k));
    end
end

for i = 1:na
    r = rankTie(tmu, i);
    cum = 0;
    for j = 1:na
        if rankTie(tmu, j) <= r
            cum = cum + tmu(j);
        end
    end
    pr([i, typ(i), npar(i), freq(i), isum(i), ...
        10 * isum(i), tmu(i), 100 * tmu(i) / tot, r, ...
        tmu(i) * 0.036, 100 * cum / tot]);
end

for k = 1:10
    pr([tab(k), 10 * tab(k), 10 * tab(k) * 0.036]);
end
mult = [1, 10, 100];
for k = 1:3
    t = tot / 10 * mult(k);
    pr([mult(k), t, t * 0.036]);
end

for c = 1:8
    pr([c, parTmu(c), 100 * parTmu(c) / tot, ...
        rankTie(parTmu, c)]);
end

for r = 1:na
    for i = 1:na
        if rankTie(tmu, i) == r
            cum = 0;
            for j = 1:na
                if rankTie(tmu, j) <= r
                    cum = cum + tmu(j);
                end
            end
            pr([r, i, tmu(i), 100 * tmu(i) / tot, ...
                100 * cum / tot]);
        end
    end
end

impAct = [1, 2, 4, 5, 6, 7, 9, 10];
impCost = [18, 10, 15, 50, 20, 26, 30, 38];
impNew = [3,0,1,3,0,3,0,0,0,0,0; ...
          1,0,1,1,0,3,0,0,0,0,0; ...
          1,0,1,1,0,3,0,0,0,0,0; ...
          3,0,1,3,0,3,6,1,0,1,0; ...
          3,0,1,3,0,3,0,0,0,0,0; ...
          3,0,3,3,3,3,0,0,0,0,0; ...
          3,0,1,3,0,3,0,0,0,0,0; ...
          3,0,1,3,0,1,6,3,0,1,0];
red = zeros(1, ni); newSum = zeros(1, ni);
for j = 1:ni
    s = 0;
    for k = 1:11
        s = s + impNew(j, k);
    end
    newSum(j) = s;
    a = impAct(j);
    red(j) = tmu(a) - 10 * s * freq(a);
end

for j = 1:ni
    for k = 1:11
        pr(impNew(j, k));
    end
end
for j = 1:ni
    a = impAct(j);
    nt = tot - red(j);
    pr([j, a, impCost(j), isum(a), newSum(j), red(j), ...
        red(j) * 0.036, red(j) / impCost(j), nt, ...
        nt * 0.036 / 60 * (1 + allow)]);
end

budgets = [20, 40, 60, 90, 140];
bestRed90 = 0;
for b = 1:5
    bb = bestFor(budgets(b), red, impCost);
    if budgets(b) == 90
        bestRed90 = bb(3);
    end
    nt = tot - bb(3);
    sm = nt * 0.036 / 60 * (1 + allow);
    pr([bb(1), bb(2), bb(3), nt, sm, 60 / sm]);
    for j = 1:ni
        pr(bb(3 + j));
    end
end

% greedy by standalone reduction per cost
gsel = zeros(1, ni); gcost = 0; gred = 0;
done = zeros(1, ni);
for step = 1:ni
    bj = 0; br = -1;
    for j = 1:ni
        if done(j) == 0 && red(j) / impCost(j) > br
            br = red(j) / impCost(j); bj = j;
        end
    end
    done(bj) = 1;
    if gcost + impCost(bj) <= budget
        gsel(bj) = 1;
        gcost = gcost + impCost(bj);
        gred = gred + red(bj);
    end
end
for j = 1:ni
    pr(gsel(j));
end
gtot = tot - gred;
pr([gcost, gred, gtot, ...
    gtot * 0.036 / 60 * (1 + allow), ...
    bestRed90 - gred, ...
    100 * (bestRed90 - gred) / bestRed90]);

allows = [5, 10, 15, 20, 25];
for k = 1:5
    a = allows(k) / 100;
    sm = normMin * (1 + a);
    alt = normMin / (1 - a);
    pr([allows(k), sm, 60 / sm, 480 / sm, alt, ...
        100 * (alt / sm - 1)]);
end

for d = -2:2
    t = 0;
    for i = 1:na
        s = 0;
        for k = 1:11
            s = s + stepVal(tab, idx(i, k), d);
        end
        t = t + 10 * s * freq(i);
    end
    sm = t * 0.036 / 60 * (1 + allow);
    pr([d, t, t * 0.036, sm, 60 / sm, ...
        100 * (t / tot - 1)]);
end

for f = 2:6
    t = tot + (f - 4) * (10 * isum(4) + 10 * isum(5));
    sm = t * 0.036 / 60 * (1 + allow);
    pr([f, t, t * 0.036, sm, 60 / sm]);
end

demand = [320, 470, 610, 760, 905];
for k = 1:5
    need = demand(k) * stdMin;
    crew = ceil(need / 480);
    pr([demand(k), need, crew, ...
        100 * need / (crew * 480), crew * 480 - need, ...
        demand(k) / crew]);
end

pr([obsMean, rating, ratedSec, normSec, ...
    normSec / ratedSec, 100 * (normSec / ratedSec - 1), ...
    ratedSec * (1 + allow), stdMin * 60]);

for i = 1:na
    nt = tot - tmu(i);
    sm = nt * 0.036 / 60 * (1 + allow);
    pr([i, nt, 100 * tmu(i) / tot, sm, 60 / sm]);
end

pr(peakI == 5 && peak > 1000);
pr(100 * top3 / tot > 48 && 100 * top3 / tot < 49);
pr(parTmu(1) > parTmu(4) && parTmu(4) > parTmu(8));
pr(bestRed90 == 640 && gred == 590);
pr(bestRed90 - gred == 50 && budget - gcost == 15);
pr(normSec / ratedSec > 1.02 && normSec / ratedSec < 1.03);
pr(tot > 3800 && tot < 3900 && stdMin > 2.66);
pr(red(4) > red(8) && red(3) / impCost(3) > red(2) / impCost(2));
pr(ceil(905 * stdMin / 480) == 6 && 5 * 480 / stdMin < 905);
pr(100 * parTmu(1) / tot > 41 && 100 * parTmu(1) / tot < 42);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function r = rankTie(v, j)
    r = 1;
    for k = 1:numel(v)
        if v(k) > v(j) + 1e-9 || ...
           (abs(v(k) - v(j)) <= 1e-9 && k < j)
            r = r + 1;
        end
    end
end

function w = stepVal(tab, v, d)
    if v == 0
        w = 0;
        return;
    end
    pos = 1;
    for k = 1:10
        if tab(k) == v
            pos = k;
        end
    end
    pos = pos + d;
    if pos < 1
        pos = 1;
    end
    if pos > 10
        pos = 10;
    end
    w = tab(pos);
end

function bb = bestFor(B, red, cost)
    nc = numel(cost);
    bestRed = -1; bestCost = 0; bestSel = zeros(1, nc);
    for codeN = 0:255
        sel = zeros(1, nc); c = 0; r = 0;
        for j = 1:nc
            sel(j) = mod(floor(codeN / 2^(j - 1)), 2);
            c = c + sel(j) * cost(j);
            r = r + sel(j) * red(j);
        end
        if c > B
            continue;
        end
        if r > bestRed + 1e-9 || ...
           (abs(r - bestRed) <= 1e-9 && c < bestCost)
            bestRed = r; bestCost = c; bestSel = sel;
        end
    end
    bb = [B, bestCost, bestRed, bestSel];
end
