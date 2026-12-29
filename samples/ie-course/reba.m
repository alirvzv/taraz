% REBA (Rapid Entire Body Assessment) posture
% risk workflow: twelve workstations scored end
% to end, exposure weighting by duration and
% crew, ergonomic interventions priced exactly
% under budgets, and sensitivity of the score
% to angle, load, coupling and activity.
%
% The course set had niosh.m (lifting equation),
% anthro.m (anthropometric design), wbgt.m
% (heat stress) and noisedose.m, but no whole-
% body posture assessment: no segment scores,
% no Tables A/B/C, no action levels.  This is
% that workflow: observed angles and flags ->
% segment scores -> Score A and Score B ->
% Table C -> activity -> REBA 1..15 -> action
% level -> where the intervention money goes.
%
% Reference: Hignett and McAtamney, "Rapid
% entire body assessment (REBA)", Applied
% Ergonomics 31:201-205, 2000, for the segment
% bands, adjustment rules, Tables A, B and C
% and the decision table, all stated exactly:
%   Trunk: upright 1; flexion or extension
%     0-20 deg 2; flexion 20-60 or extension
%     over 20 deg 3; flexion over 60 deg 4;
%     +1 if twisted or side-bent (max 5).
%   Neck: flexion 0-20 deg 1; flexion over 20
%     or any extension 2; +1 twisted/side (3).
%   Legs: bilateral, walking or sitting 1;
%     unilateral or unstable 2; +1 knee
%     flexion 30-60 deg, +2 over 60 (max 4).
%   Load/force: under 5 kg 0; 5-10 kg 1; over
%     10 kg 2; +1 shock or rapid build-up.
%   Upper arm: -20..20 deg 1; extension over
%     20 or flexion 20-45 deg 2; flexion
%     45-90 deg 3; over 90 deg 4; +1 shoulder
%     raised, +1 abducted/rotated, -1 if
%     supported or leaning (range 1..6).
%   Lower arm: flexion 60-100 deg 1, else 2.
%   Wrist: flexion/extension 0-15 deg 1, over
%     15 deg 2; +1 deviated or twisted (max 3).
%   Coupling: good 0, fair 1, poor 2,
%     unacceptable 3.
%   Activity: +1 static over 1 minute, +1
%     repeated small motions over 4/minute,
%     +1 rapid large posture change or
%     unstable base.
% Score A is Table A (trunk, neck, legs) plus
% load; Score B is Table B (upper arm, lower
% arm, wrist) plus coupling; Score C is read
% from Table C by Score A against Score B;
% REBA is Score C plus activity, 1..15.
% Action levels: 1 negligible (level 0), 2-3
% low (1), 4-7 medium (2), 8-10 high (3),
% 11-15 very high (4).
%
% Data provenance, stated plainly: SYNTHETIC.
% Twelve warehouse and assembly tasks (bench
% inspection, light assembly, carton packing,
% twisted floor-pallet lift, overhead shelf,
% supported recline check, deep-bin pick,
% scan station, conveyor transfer with shock
% load, low machine loading, one-leg reach
% fixture, worst-case maintenance lift).  Every
% angle, flag, load, coupling grade, activity
% flag, duration, crew size, intervention
% effect and cost is a round scenario number
% assigned for this workflow, not a field
% observation; the bands, tables and decision
% levels are the published method.  Exposure
% weighting (REBA score times minutes times
% workers, summed as score-person-minutes) is
% this workflow's prioritisation layer, not
% part of REBA itself, and it treats an ordinal
% score as if it were a ratio quantity -- a
% ranking device, not a dose.
%
% The twelve scores run the full scale: 1, 2,
% 8, 14, 9, 4, 13, 3, 12, 7, 10, 15; mean
% 8.17, duration-weighted mean 7.01, exposure-
% weighted mean 5.87 over 3340 person-minutes
% and 19600 score-person-minutes.  Seven of
% twelve tasks score 8 or more (high or very
% high) but they hold only 1325 person-minutes
% (39.67 percent): the long, crewed, moderate
% tasks carry the exposure.  By action level
% the exposure splits 240 / 3960 / 1685 / 7900
% / 5815 across levels 0..4, so level 3 (high,
% 7900, 40.31 percent) outweighs level 4 (very
% high, 5815) -- the single worst posture,
% task 12 at REBA 15, is 25 minutes by one
% worker and only 375 score-person-minutes
% (1.91 percent), while task 11 (one-leg reach
% fixture, REBA 10, 80 minutes, 5 workers) is
% the exposure peak at 4000 (20.41 percent).
% Worst posture and first money are different
% questions, and REBA alone answers only one.
%
% Interventions.  Eight workstation changes,
% each stated as the new observed row it
% produces, are priced alone and in exact best
% combinations under five budgets by subset
% enumeration, reduction measured in exposure.
% Alone, the reach-fixture redesign (task 11,
% 10 -> 3) removes most, 2800 for cost 25, and
% also most per cost (112.0); the hoist for the
% REBA-15 maintenance lift (15 -> 5) removes
% least per cost (250 for 60, 4.17) because
% almost nobody is exposed to it.  Exact
% optima: budget 20 buys the packing-bench
% raise (1875, cost 18), 40 the fixture plus
% the wrist rest (3760, 37), 60 adds the bench
% (5635, 55), 90 adds the conveyor transfer
% fix (7395, 90; exposure-weighted mean down
% from 5.87 to 3.65), 140 adds the lift table
% (8610, 135; mean 3.29).  Greedy by standalone
% reduction per cost at budget 90 reaches the
% same 7395 at the same cost 90: here the
% ratios happen to order the winners first, so
% greedy is exact -- a property of these
% numbers, not of greedy.
%
% Sensitivity, and where the tables go soft.
% (1) Saturation: sweeping task 4's trunk angle
% from 0 to 90 degrees moves its trunk score
% 2 -> 5 and Score A 9 -> 12, yet REBA stays
% 14 at every angle -- Table C is already at
% its ceiling, so a real postural improvement
% that does not also cut load, coupling or
% activity is invisible in the score.  The same
% plateau appears in load: 0 to 20 kg moves
% Score A 10 -> 12 and REBA not at all.
% (2) Coupling on task 9: good -> fair raises
% REBA 11 -> 12, but fair, poor and
% unacceptable all read 12 -- Table C columns
% merge, so grip money past "fair" buys
% nothing on this task.  Activity, by contrast,
% is added after Table C and never saturates:
% each of the three flags is worth exactly one
% REBA point at every coupling grade.
% (3) Upper-arm angle on task 11 is the live
% lever: -30..120 degrees reads REBA 9, 8, 8,
% 8, 9, 9, 10, 10, 10, 10, 10 -- the neutral
% band is worth two points against the
% observed 85 degrees, which is why the
% fixture redesign wins.  Leave-one-task-out:
% removing task 11 drops the exposure-weighted
% mean to 5.31, removing the scan station
% (REBA 3, 120 minutes, 8 workers) raises it
% to 7.03 -- the weighted mean is a statement
% about the task mix as much as about posture.
%
% Printed, in order: 16 header numbers (tasks,
% interventions, budget, mean REBA, duration-
% weighted mean, exposure-weighted mean,
% person-minutes, exposure, peak REBA, peak
% task, tasks at 8+, their person-minute share
% percent, tasks at 11+, top exposure share
% percent, exact budget-90 reduction, its
% percent of exposure).  Then Table A (60,
% neck by legs by trunk), Table B (36, lower
% arm by wrist by upper arm), Table C (144,
% Score B rows by Score A columns).  Then
% twelve task rows, nineteen numbers each:
% index, trunk, neck, legs, load, upper arm,
% lower arm, wrist, coupling, Score A, Score
% B, Score C, activity, REBA, action level,
% minutes, workers, exposure, exposure share
% percent.  Then five action-level rows
% (level, low, high, tasks, person-minutes,
% exposure, exposure share percent), twelve
% exposure-Pareto rows (rank, task, exposure,
% share, cumulative share).  Then eight
% intervention rows, twelve numbers each:
% index, task, cost, old REBA, new REBA, score
% drop, exposure reduction, reduction per
% cost, new total exposure, new exposure-
% weighted mean, old level, new level.  Then
% five budget rows, fourteen numbers each:
% budget, cost, reduction, new exposure, new
% weighted mean, reduction percent, then the
% eight selection flags.  Then the greedy
% flags (8) and six summary numbers: cost,
% reduction, new exposure, new weighted mean,
% gap to exact, gap percent.  Then ten trunk-
% angle sweep rows for task 4 (angle, trunk
% score, Score A, Score C, REBA), eleven
% upper-arm sweep rows for task 11 (angle,
% upper score, Score B, Score C, REBA), seven
% load sweep rows for task 4 (kg, load score,
% Score A, Score C, REBA), sixteen coupling-
% by-activity rows for task 9 (coupling,
% activity, Score B, REBA), twelve leave-one-
% task-out rows (task, person-minutes without,
% exposure without, weighted mean without,
% change percent).  Finally ten boolean
% checks.

nt = 12; ni = 8; budget = 90;
% input columns: trunkAngle trunkTwist neckAngle
% neckTwist legsBase kneeAngle loadKg shock
% upperAngle shoulderRaised abducted supported
% lowerAngle wristAngle wristDev coupling
% actStatic actRepeat actRapid minutes workers
inp = [0,0,10,0,1,0,2,0,10,0,0,0,80,5,0,0,0,0,0,60,4; ...
       15,0,15,0,1,10,4,0,30,0,0,0,70,10,0,0,0,1,0,90,6; ...
       35,0,25,0,1,15,7,0,50,0,0,0,55,20,0,1,0,1,0,75,5; ...
       70,1,30,1,2,45,14,1,70,1,1,0,40,25,1,2,0,1,1,45,3; ...
       45,0,20,0,1,35,9,0,100,1,0,0,110,10,0,1,1,0,0,50,2; ...
       -25,0,-10,0,1,0,3,0,-30,0,0,1,90,0,0,0,1,0,0,40,2; ...
       55,1,35,0,2,70,12,0,60,0,1,0,50,30,1,3,0,0,1,35,2; ...
       10,0,5,0,1,0,1,0,15,0,0,0,85,20,1,0,0,1,0,120,8; ...
       25,1,28,1,1,20,6,1,40,1,0,0,65,18,0,2,0,1,1,55,4; ...
       65,0,40,0,1,25,8,0,35,0,0,0,75,12,0,1,1,0,0,65,3; ...
       5,0,18,0,2,40,5,0,85,1,1,0,45,22,1,1,0,1,0,80,5; ...
       80,1,45,1,2,80,18,1,110,1,1,0,30,35,1,3,1,1,1,25,1];
% Table A rows (neck-1)*4+legs, columns trunk 1..5
TA = [1,2,2,3,4; 2,3,4,5,6; 3,4,5,6,7; 4,5,6,7,8; ...
      1,3,4,5,6; 2,4,5,6,7; 3,5,6,7,8; 4,6,7,8,9; ...
      3,4,5,6,7; 3,5,6,7,8; 5,6,7,8,9; 6,7,8,9,9];
% Table B rows (lower-1)*3+wrist, columns upper 1..6
TB = [1,1,3,4,6,7; 2,2,4,5,7,8; 2,3,5,5,8,8; ...
      1,2,4,5,7,8; 2,3,5,6,8,9; 3,4,5,7,8,9];
% Table C rows Score B 1..12, columns Score A 1..12
TC = [1,1,2,3,4,6,7,8,9,10,11,12; ...
      1,2,3,4,4,6,7,8,9,10,11,12; ...
      1,2,3,4,4,6,7,8,9,10,11,12; ...
      2,3,3,4,5,7,8,9,10,11,11,12; ...
      3,4,4,5,6,8,9,10,10,11,12,12; ...
      3,4,5,6,7,8,9,10,10,11,12,12; ...
      4,5,6,7,8,9,9,10,11,11,12,12; ...
      5,6,7,8,8,9,10,10,11,12,12,12; ...
      6,6,7,8,9,10,10,10,11,12,12,12; ...
      7,7,8,9,9,10,11,11,12,12,12,12; ...
      7,7,8,9,9,10,11,11,12,12,12,12; ...
      7,8,8,9,9,10,11,11,12,12,12,12];

res = zeros(nt, 13);
for i = 1:nt
    res(i, :) = scoreRow(inp(i, :), TA, TB, TC);
end
reba = res(:, 13)';
expo = zeros(1, nt); pm = zeros(1, nt);
for i = 1:nt
    pm(i) = inp(i, 20) * inp(i, 21);
    expo(i) = reba(i) * pm(i);
end
totPm = sum(pm); totExpo = sum(expo);
wMean = totExpo / totPm;
durMean = 0;
for i = 1:nt
    durMean = durMean + reba(i) * inp(i, 20);
end
durMean = durMean / sum(inp(:, 20)');
peak = 0; peakI = 1; n8 = 0; pm8 = 0; n11 = 0;
topExpo = 0;
for i = 1:nt
    if reba(i) > peak
        peak = reba(i); peakI = i;
    end
    if reba(i) >= 8
        n8 = n8 + 1; pm8 = pm8 + pm(i);
    end
    if reba(i) >= 11
        n11 = n11 + 1;
    end
    if expo(i) > topExpo
        topExpo = expo(i);
    end
end

impTask = [4, 7, 11, 9, 5, 3, 12, 8];
impCost = [45, 30, 25, 35, 20, 18, 60, 12];
impNew = [20,0,15,0,1,10,14,0,40,0,0,0,75,10,0,1,0,1,0,45,3; ...
          25,0,20,0,1,15,12,0,40,0,0,0,75,10,0,1,0,0,1,35,2; ...
          5,0,18,0,1,0,5,0,40,0,0,0,80,10,0,0,0,1,0,80,5; ...
          10,0,15,0,1,20,6,0,25,0,0,0,65,10,0,1,0,1,0,55,4; ...
          15,0,20,0,1,35,9,0,45,0,0,0,80,10,0,0,1,0,0,50,2; ...
          15,0,15,0,1,15,7,0,35,0,0,0,75,10,0,0,0,1,0,75,5; ...
          30,0,20,0,1,20,4,0,50,0,0,0,70,15,0,1,1,1,0,25,1; ...
          10,0,5,0,1,0,1,0,15,0,0,0,85,8,0,0,0,1,0,120,8];
red = zeros(1, ni); newReba = zeros(1, ni);
for j = 1:ni
    r = scoreRow(impNew(j, :), TA, TB, TC);
    newReba(j) = r(13);
    a = impTask(j);
    red(j) = (reba(a) - newReba(j)) * pm(a);
end
bb90 = bestFor(90, red, impCost);

pr([nt, ni, budget, sum(reba) / nt, durMean, wMean, ...
    totPm, totExpo, peak, peakI, n8, 100 * pm8 / totPm, ...
    n11, 100 * topExpo / totExpo, bb90(3), ...
    100 * bb90(3) / totExpo]);

for r = 1:12
    for c = 1:5
        pr(TA(r, c));
    end
end
for r = 1:6
    for c = 1:6
        pr(TB(r, c));
    end
end
for r = 1:12
    for c = 1:12
        pr(TC(r, c));
    end
end

for i = 1:nt
    pr([i, res(i, 1), res(i, 2), res(i, 3), res(i, 4), ...
        res(i, 5), res(i, 6), res(i, 7), res(i, 8), ...
        res(i, 9), res(i, 10), res(i, 11), res(i, 12), ...
        reba(i), levelOf(reba(i)), inp(i, 20), ...
        inp(i, 21), expo(i), 100 * expo(i) / totExpo]);
end

lvlLo = [1, 2, 4, 8, 11]; lvlHi = [1, 3, 7, 10, 15];
for L = 0:4
    cnt = 0; lpm = 0; lex = 0;
    for i = 1:nt
        if levelOf(reba(i)) == L
            cnt = cnt + 1; lpm = lpm + pm(i);
            lex = lex + expo(i);
        end
    end
    pr([L, lvlLo(L + 1), lvlHi(L + 1), cnt, lpm, lex, ...
        100 * lex / totExpo]);
end

for r = 1:nt
    for i = 1:nt
        if rankTie(expo, i) == r
            cum = 0;
            for j = 1:nt
                if rankTie(expo, j) <= r
                    cum = cum + expo(j);
                end
            end
            pr([r, i, expo(i), 100 * expo(i) / totExpo, ...
                100 * cum / totExpo]);
        end
    end
end

for j = 1:ni
    a = impTask(j);
    ne = totExpo - red(j);
    pr([j, a, impCost(j), reba(a), newReba(j), ...
        reba(a) - newReba(j), red(j), red(j) / impCost(j), ...
        ne, ne / totPm, levelOf(reba(a)), ...
        levelOf(newReba(j))]);
end

budgets = [20, 40, 60, 90, 140];
for b = 1:5
    bb = bestFor(budgets(b), red, impCost);
    ne = totExpo - bb(3);
    pr([bb(1), bb(2), bb(3), ne, ne / totPm, ...
        100 * bb(3) / totExpo]);
    for j = 1:ni
        pr(bb(3 + j));
    end
end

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
ge = totExpo - gred;
pr([gcost, gred, ge, ge / totPm, bb90(3) - gred, ...
    100 * (bb90(3) - gred) / bb90(3)]);

for ta = 0:10:90
    x = inp(4, :); x(1) = ta;
    r = scoreRow(x, TA, TB, TC);
    pr([ta, r(1), r(9), r(11), r(13)]);
end
for ua = -30:15:120
    x = inp(11, :); x(9) = ua;
    r = scoreRow(x, TA, TB, TC);
    pr([ua, r(5), r(10), r(11), r(13)]);
end
kgs = [0, 4, 5, 10, 11, 15, 20];
for k = 1:7
    x = inp(4, :); x(7) = kgs(k);
    r = scoreRow(x, TA, TB, TC);
    pr([kgs(k), r(4), r(9), r(11), r(13)]);
end
for coup = 0:3
    for act = 0:3
        x = inp(9, :); x(16) = coup;
        x(17) = 0; x(18) = 0; x(19) = 0;
        if act >= 1
            x(17) = 1;
        end
        if act >= 2
            x(18) = 1;
        end
        if act >= 3
            x(19) = 1;
        end
        r = scoreRow(x, TA, TB, TC);
        pr([coup, act, r(10), r(13)]);
    end
end

for i = 1:nt
    lpm = totPm - pm(i); lex = totExpo - expo(i);
    pr([i, lpm, lex, lex / lpm, ...
        100 * (lex / lpm / wMean - 1)]);
end

pr(peakI == 12 && peak == 15 && min(reba) == 1);
pr(n8 == 7 && n11 == 4);
pr(topExpo == expo(11) && expo(11) > expo(3));
pr(bb90(3) == 7395 && bb90(2) == 90);
pr(gred == bb90(3) && gcost == 90);
pr(red(3) > red(6) && red(3) / impCost(3) > ...
   red(7) / impCost(7));
pr(wMean > 5.86 && wMean < 5.88 && totExpo == 19600);
pr(reba(4) == 14 && reba(7) == 13 && reba(9) == 12);
pr(levelOf(1) == 0 && levelOf(7) == 2 && ...
   levelOf(11) == 4);
pr(100 * pm8 / totPm > 39 && 100 * pm8 / totPm < 40);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function L = levelOf(s)
    if s <= 1
        L = 0;
    elseif s <= 3
        L = 1;
    elseif s <= 7
        L = 2;
    elseif s <= 10
        L = 3;
    else
        L = 4;
    end
end

function r = scoreRow(x, TA, TB, TC)
    ta = x(1);
    if ta == 0
        trunk = 1;
    elseif abs(ta) <= 20
        trunk = 2;
    elseif ta > 60
        trunk = 4;
    else
        trunk = 3;
    end
    trunk = trunk + x(2);
    if x(3) >= 0 && x(3) <= 20
        neck = 1;
    else
        neck = 2;
    end
    neck = neck + x(4);
    if x(6) >= 30 && x(6) <= 60
        kneeAdd = 1;
    elseif x(6) > 60
        kneeAdd = 2;
    else
        kneeAdd = 0;
    end
    legs = x(5) + kneeAdd;
    if x(7) < 5
        load = 0;
    elseif x(7) <= 10
        load = 1;
    else
        load = 2;
    end
    load = load + x(8);
    ua = x(9);
    if ua >= -20 && ua <= 20
        upper = 1;
    elseif ua < -20 || ua <= 45
        upper = 2;
    elseif ua <= 90
        upper = 3;
    else
        upper = 4;
    end
    upper = upper + x(10) + x(11) - x(12);
    if upper < 1
        upper = 1;
    end
    if x(13) >= 60 && x(13) <= 100
        lower = 1;
    else
        lower = 2;
    end
    if abs(x(14)) <= 15
        wrist = 1;
    else
        wrist = 2;
    end
    wrist = wrist + x(15);
    coup = x(16);
    scoreA = TA((neck - 1) * 4 + legs, trunk) + load;
    scoreB = TB((lower - 1) * 3 + wrist, upper) + coup;
    scoreC = TC(scoreB, scoreA);
    act = x(17) + x(18) + x(19);
    r = [trunk, neck, legs, load, upper, lower, ...
         wrist, coup, scoreA, scoreB, scoreC, act, ...
         scoreC + act];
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
