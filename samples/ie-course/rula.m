% RULA (Rapid Upper Limb Assessment) posture
% risk workflow: twelve workstations scored end
% to end, exposure weighting by duration and
% crew, ergonomic interventions priced exactly
% under budgets, and sensitivity of the grand
% score to arm angle, neck angle, wrist angle,
% load and muscle use.
%
% The course set had reba.m (whole-body
% posture), niosh.m (lifting equation),
% anthro.m, wbgt.m and noisedose.m, but no
% upper-limb assessment: no Group A arm and
% wrist, no Group B neck, trunk and legs, no
% muscle-use and force additions to both
% groups, no grand score 1..7.  This is that
% workflow: observed angles and flags ->
% segment scores -> Table A and Table B ->
% muscle use and force added to each group ->
% Scores C and D -> Table C -> grand score
% 1..7 -> action level -> where the money goes.
%
% Reference: McAtamney and Corlett, "RULA: a
% survey method for the investigation of work-
% related upper limb disorders", Applied
% Ergonomics 24(2):91-99, 1993, for the segment
% bands, adjustment rules, Tables A, B and C
% and the action levels, all stated exactly:
%   Upper arm: -20..20 deg 1; extension over
%     20 or flexion 20-45 deg 2; flexion
%     45-90 deg 3; over 90 deg 4; +1 shoulder
%     raised, +1 abducted, -1 supported or
%     leaning (range 1..6).
%   Lower arm: flexion 60-100 deg 1, else 2;
%     +1 across midline or out to side (1..3).
%   Wrist: neutral 1; flexion or extension
%     0-15 deg 2; over 15 deg 3; +1 deviated
%     from midline (1..4).
%   Wrist twist: mainly mid-range 1, at or
%     near end of range 2.
%   Neck: flexion 0-10 deg 1; 10-20 deg 2;
%     over 20 deg 3; extension 4; +1 twisted,
%     +1 side-bent (1..6).
%   Trunk: upright or well supported 1;
%     flexion 0-20 deg 2; 20-60 deg 3; over
%     60 deg 4; +1 twisted, +1 side-bent (1..6).
%   Legs: supported and balanced 1, else 2.
%   Muscle use: +1 per group if mainly static
%     over 1 minute or repeated over 4/minute,
%     judged separately for Groups A and B.
%   Force/load, added to BOTH groups: under
%     2 kg intermittent 0; 2-10 kg intermittent
%     1; 2-10 kg static or repeated, or over
%     10 kg intermittent, 2; over 10 kg static
%     or repeated, or shock or rapid build-up,
%     3.  (Worksheets in circulation differ on
%     the over-10-kg intermittent cell, some
%     reading it as 3; the rule above is the
%     one this workflow adopts and states.)
% Posture Score A is Table A (upper arm, lower
% arm, wrist, wrist twist); Posture Score B is
% Table B (neck, trunk, legs); Score C is A
% plus muscle use A plus force; Score D is B
% plus muscle use B plus force; the grand
% score is Table C by Score C (capped at the
% 8+ row) against Score D (capped at the 7+
% column).  Action levels: 1-2 acceptable
% (level 1), 3-4 investigate further (2), 5-6
% investigate and change soon (3), 7
% investigate and change immediately (4).
%
% Data provenance, stated plainly: SYNTHETIC.
% Twelve seated and standing tasks (supported
% bench inspection, light assembly, board
% fitting, forward-reach assembly, overhead
% shelf, supported recline check, deep-bin
% pick, scan station, twisted conveyor
% transfer, low machine loading, one-leg reach
% fixture, worst-case maintenance reach).
% Every angle, flag, load, load mode, muscle
% flag, duration, crew size, intervention
% effect and cost is a round scenario number
% assigned for this workflow, not a field
% observation; the bands, tables and action
% levels are the published method.  Exposure
% weighting (grand score times minutes times
% workers, summed as score-person-minutes) is
% this workflow's prioritisation layer, not
% part of RULA itself, and it treats an
% ordinal score as if it were a ratio
% quantity -- a ranking device, not a dose.
% RULA scores one side of the body; this
% workflow scores the worse side of each task
% and says so, rather than averaging sides.
%
% The twelve grand scores run the full scale:
% 1, 2, 4, 6, 5, 1, 7, 3, 6, 5, 6, 7; mean
% 4.42, duration-weighted mean 4.07, exposure-
% weighted mean 3.73 over 3340 person-minutes
% and 12450 score-person-minutes.  Seven of
% twelve tasks score 5 or more (change soon
% or immediately) but they hold only 1145
% person-minutes (34.28 percent).  By action
% level the exposure splits 1400 / 4380 /
% 6005 / 665 across levels 1..4, so level 4
% (change immediately, both grand-7 tasks) is
% the SMALLEST slice at 665 (5.34 percent),
% while the single largest exposure is task 8,
% the scan station at grand score 3, 120
% minutes by 8 workers, 2880 score-person-
% minutes (23.13 percent) -- a task RULA calls
% merely "investigate further".  Worst posture
% and first money are different questions, and
% RULA alone answers only one.
%
% Interventions.  Eight workstation changes,
% each stated as the new observed row it
% produces, are priced alone and in exact best
% combinations under five budgets by subset
% enumeration, reduction measured in exposure.
% Alone, the hands-free scanner redesign (task
% 8, 3 -> 2) removes most, 960 for cost 51,
% and most per cost (18.82); the hoist for the
% grand-7 maintenance reach (7 -> 3) removes
% least per cost (100 for 60, 1.67) because
% almost nobody is exposed to it.  Exact
% optima: budget 20 buys the shelf lowering
% (300, cost 20), 40 the conveyor transfer fix
% (660, 40), 60 the scanner (960, 51), 90 the
% reach fixture plus the board fixture (1550,
% 90; exposure-weighted mean down from 3.73
% to 3.26), 140 adds the scanner (2420, 136;
% mean 3.00).  Greedy by standalone reduction
% per cost at budget 90 FAILS here: it takes
% the scanner first (best ratio), then only
% the shelf lowering still fits, reaching 1260
% at cost 71 -- 290 short of the exact 1550
% (18.71 percent gap), because the two
% 45-cost fixtures it blocked are worth more
% together than the scanner plus the leftover.
% Ratio order is not a knapsack.
%
% Sensitivity, and where the tables go soft.
% (1) Saturation: sweeping task 11's upper-arm
% angle from -30 to 90 degrees moves its upper
% score 3 -> 4 (the raised-shoulder flag is
% held) and Score C 7 -> 7 through 6, yet the
% grand score stays 6 at every angle to 90 and
% only reaches 7 at 105 -- a real postural
% improvement inside that range is invisible.
% Neck angle on task 9 is flatter still:
% flexion 0 to 40 degrees (neck score 1 -> 3)
% reads grand 6 throughout, because Table B's
% trunk-4 column is constant over neck 1..3;
% only extension (-10 degrees, neck 4) moves
% it, to 7 -- extension outranks any flexion.
% (2) Wrist angle on task 8, deviation held:
% 0 to 30 degrees (wrist score 2 -> 4) reads
% grand 3 throughout; the intervention wins
% only by removing angle AND deviation
% together (3 -> 2).  Either lever alone buys
% nothing on this task.
% (3) Force is added to both groups, so it
% double-counts: on task 4, a static load
% crossing from 1 kg to 2 kg moves force
% 0 -> 2 in Score C and Score D at once
% (5 -> 7 and 5 -> 7) and the grand score
% 6 -> 7 for one kilogram at the band edge;
% 2 to 10 kg static then changes nothing, and
% 11 kg (force 3) changes nothing either --
% Table C is already at its ceiling.
% (4) Muscle use is judged per group and the
% groups are not symmetric: on task 3 the
% four muscle combinations read grand 3, 4, 3,
% 4 -- muscle B alone crosses the action
% boundary, muscle A alone is invisible at
% this Table C cell.  Leave-one-task-out:
% removing task 8 RAISES the exposure-weighted
% mean from 3.73 to 4.02, because the largest
% exposure
% is a low score; removing task 11 drops it
% to 3.42.  The weighted mean is a statement
% about the task mix as much as about posture.
%
% Printed, in order: 16 header numbers (tasks,
% interventions, budget, mean grand score,
% duration-weighted mean, exposure-weighted
% mean, person-minutes, exposure, peak score,
% peak task, tasks at 5+, their person-minute
% share percent, tasks at 7, top exposure
% share percent, exact budget-90 reduction,
% its percent of exposure).  Then Table A
% (144, upper by lower rows, wrist by twist
% columns), Table B (72, neck rows, trunk by
% legs columns), Table C (56, Score C rows
% 1..8+, Score D columns 1..7+).  Then twelve
% task rows, twenty-one numbers each: index,
% upper, lower, wrist, twist, neck, trunk,
% legs, force, Posture A, Posture B, muscle
% A, muscle B, Score C, Score D, grand score,
% action level, minutes, workers, exposure,
% exposure share percent.  Then four action-
% level rows (level, low, high, tasks, person-
% minutes, exposure, exposure share percent),
% twelve exposure-Pareto rows (rank, task,
% exposure, share, cumulative share).  Then
% eight intervention rows, twelve numbers
% each: index, task, cost, old grand, new
% grand, score drop, exposure reduction,
% reduction per cost, new total exposure, new
% exposure-weighted mean, old level, new
% level.  Then five budget rows, fourteen
% numbers each: budget, cost, reduction, new
% exposure, new weighted mean, reduction
% percent, then the eight selection flags.
% Then the greedy flags (8) and six summary
% numbers: cost, reduction, new exposure, new
% weighted mean, gap to exact, gap percent.
% Then eleven upper-arm sweep rows for task 11
% (angle, upper score, Score C, Score D,
% grand), nine neck sweep rows for task 9
% (angle, neck score, Posture B, Score D,
% grand), nine wrist sweep rows for task 8
% (angle, wrist score, Posture A, Score C,
% grand), seven load sweep rows for task 4
% (kg, force, Score C, Score D, grand), four
% muscle-by-muscle rows for task 3 (muscle A,
% muscle B, Score C, Score D, grand), twelve
% leave-one-task-out rows (task, person-
% minutes without, exposure without, weighted
% mean without, change percent).  Finally ten
% boolean checks.

nt = 12; ni = 8; budget = 90;
% input columns: upperAngle shoulderRaised
% abducted supported lowerAngle crossMidline
% wristAngle wristDev twistEnd neckAngle
% neckTwist neckSide trunkAngle trunkTwist
% trunkSide legs loadKg loadMode muscleA
% muscleB minutes workers
% loadMode: 0 intermittent, 1 static or
% repeated, 2 shock or rapid build-up
inp = [10,0,0,0,80,0,0,0,1,5,0,0,0,0,0,1,1,0,0,0,60,4; ...
       15,0,0,0,75,0,0,0,1,8,0,0,0,0,0,1,1,0,1,0,90,6; ...
       30,0,0,0,70,0,10,1,1,25,0,0,10,0,0,1,1,0,1,1,75,5; ...
       50,0,0,0,50,0,20,0,1,25,0,0,35,0,0,1,1,0,1,1,45,3; ...
       100,0,0,0,30,0,10,0,1,-5,0,0,0,0,0,1,1,0,0,0,50,2; ...
       -30,0,0,1,90,0,0,0,1,5,0,0,0,0,0,1,1,0,0,0,40,2; ...
       70,1,1,0,40,1,25,1,2,35,0,1,55,1,1,2,8,1,1,1,35,2; ...
       20,0,0,0,85,0,20,1,1,5,0,0,5,0,0,1,1,0,1,0,120,8; ...
       40,1,0,0,65,0,18,0,1,28,0,0,25,1,0,1,1,0,1,0,55,4; ...
       65,0,0,0,75,0,0,0,1,15,0,0,65,0,0,1,1,0,1,0,65,3; ...
       85,1,0,0,45,0,22,1,1,18,0,0,5,0,0,2,5,0,1,0,80,5; ...
       110,1,1,0,30,1,35,1,2,45,1,1,80,1,1,2,18,2,1,1,25,1];
% Table A rows (upper-1)*3+lower, columns
% (wrist-1)*2+twist
TA = [1,2,2,2,2,3,3,3; 2,2,2,2,3,3,3,3; ...
      2,3,3,3,3,3,4,4; 2,3,3,3,3,4,4,4; ...
      3,3,3,3,3,4,4,4; 3,4,4,4,4,4,5,5; ...
      3,3,4,4,4,4,5,5; 3,4,4,4,4,4,5,5; ...
      4,4,4,4,4,4,5,5; 4,4,4,4,4,5,5,5; ...
      4,4,4,4,4,5,5,5; 4,4,4,5,5,5,6,6; ...
      5,5,5,5,5,6,6,7; 5,6,6,6,6,7,7,7; ...
      6,6,6,7,7,7,7,8; 7,7,7,7,7,8,8,9; ...
      8,8,8,8,8,9,9,9; 9,9,9,9,9,9,9,9];
% Table B rows neck 1..6, columns
% (trunk-1)*2+legs
TB = [1,3,2,3,3,4,5,5,6,6,7,7; ...
      2,3,2,3,4,5,5,5,6,7,7,7; ...
      3,3,3,4,4,5,5,6,6,7,7,7; ...
      5,5,5,6,6,7,7,7,7,7,8,8; ...
      7,7,7,7,7,8,8,8,8,8,8,8; ...
      8,8,8,8,8,8,8,9,9,9,9,9];
% Table C rows Score C 1..8 (8 = 8+), columns
% Score D 1..7 (7 = 7+)
TC = [1,2,3,3,4,5,5; 2,2,3,4,4,5,5; ...
      3,3,3,4,4,5,6; 3,3,3,4,5,6,6; ...
      4,4,4,5,6,7,7; 4,4,5,6,6,7,7; ...
      5,5,6,6,7,7,7; 5,5,6,7,7,7,7];

res = zeros(nt, 15);
for i = 1:nt
    res(i, :) = scoreRow(inp(i, :), TA, TB, TC);
end
grand = res(:, 15)';
expo = zeros(1, nt); pm = zeros(1, nt);
for i = 1:nt
    pm(i) = inp(i, 21) * inp(i, 22);
    expo(i) = grand(i) * pm(i);
end
totPm = sum(pm); totExpo = sum(expo);
wMean = totExpo / totPm;
durMean = 0;
for i = 1:nt
    durMean = durMean + grand(i) * inp(i, 21);
end
durMean = durMean / sum(inp(:, 21)');
peak = 0; peakI = 1; n5 = 0; pm5 = 0; n7 = 0;
topExpo = 0;
for i = 1:nt
    if grand(i) > peak
        peak = grand(i); peakI = i;
    end
    if grand(i) >= 5
        n5 = n5 + 1; pm5 = pm5 + pm(i);
    end
    if grand(i) >= 7
        n7 = n7 + 1;
    end
    if expo(i) > topExpo
        topExpo = expo(i);
    end
end

impTask = [4, 7, 11, 9, 5, 3, 12, 8];
impCost = [45, 30, 45, 40, 20, 45, 60, 51];
impNew = [30,0,0,0,75,0,10,0,1,15,0,0,10,0,0,1,1,0,1,1,45,3; ...
          40,0,0,0,75,0,10,0,1,15,0,0,15,0,0,1,1,0,1,1,35,2; ...
          40,0,0,0,80,0,10,0,1,18,0,0,5,0,0,1,5,0,1,0,80,5; ...
          25,0,0,0,65,0,10,0,1,15,0,0,10,0,0,1,1,0,1,0,55,4; ...
          40,0,0,0,80,0,0,0,1,5,0,0,0,0,0,1,1,0,0,0,50,2; ...
          15,0,0,0,70,0,0,0,1,8,0,0,0,0,0,1,1,0,1,1,75,5; ...
          30,0,0,0,70,0,10,0,1,15,0,0,15,0,0,1,1,0,1,1,25,1; ...
          20,0,0,0,85,0,0,0,1,5,0,0,5,0,0,1,1,0,1,0,120,8];
red = zeros(1, ni); newGrand = zeros(1, ni);
for j = 1:ni
    r = scoreRow(impNew(j, :), TA, TB, TC);
    newGrand(j) = r(15);
    a = impTask(j);
    red(j) = (grand(a) - newGrand(j)) * pm(a);
end
bb90 = bestFor(90, red, impCost);

pr([nt, ni, budget, sum(grand) / nt, durMean, wMean, ...
    totPm, totExpo, peak, peakI, n5, 100 * pm5 / totPm, ...
    n7, 100 * topExpo / totExpo, bb90(3), ...
    100 * bb90(3) / totExpo]);

for r = 1:18
    for c = 1:8
        pr(TA(r, c));
    end
end
for r = 1:6
    for c = 1:12
        pr(TB(r, c));
    end
end
for r = 1:8
    for c = 1:7
        pr(TC(r, c));
    end
end

for i = 1:nt
    pr([i, res(i, 1), res(i, 2), res(i, 3), res(i, 4), ...
        res(i, 5), res(i, 6), res(i, 7), res(i, 8), ...
        res(i, 9), res(i, 10), res(i, 11), res(i, 12), ...
        res(i, 13), res(i, 14), grand(i), ...
        levelOf(grand(i)), inp(i, 21), inp(i, 22), ...
        expo(i), 100 * expo(i) / totExpo]);
end

lvlLo = [1, 3, 5, 7]; lvlHi = [2, 4, 6, 7];
for L = 1:4
    cnt = 0; lpm = 0; lex = 0;
    for i = 1:nt
        if levelOf(grand(i)) == L
            cnt = cnt + 1; lpm = lpm + pm(i);
            lex = lex + expo(i);
        end
    end
    pr([L, lvlLo(L), lvlHi(L), cnt, lpm, lex, ...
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
    pr([j, a, impCost(j), grand(a), newGrand(j), ...
        grand(a) - newGrand(j), red(j), ...
        red(j) / impCost(j), ne, ne / totPm, ...
        levelOf(grand(a)), levelOf(newGrand(j))]);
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

for ua = -30:15:120
    x = inp(11, :); x(1) = ua;
    r = scoreRow(x, TA, TB, TC);
    pr([ua, r(1), r(13), r(14), r(15)]);
end
neckDegs = [-10, 0, 5, 10, 15, 20, 25, 30, 40];
for k = 1:9
    x = inp(9, :); x(10) = neckDegs(k);
    r = scoreRow(x, TA, TB, TC);
    pr([neckDegs(k), r(5), r(10), r(14), r(15)]);
end
wristDegs = [0, 1, 5, 10, 15, 16, 20, 25, 30];
for k = 1:9
    x = inp(8, :); x(7) = wristDegs(k);
    r = scoreRow(x, TA, TB, TC);
    pr([wristDegs(k), r(3), r(9), r(13), r(15)]);
end
kgs = [1, 2, 6, 10, 11, 15, 20];
for k = 1:7
    x = inp(4, :); x(17) = kgs(k); x(18) = 1;
    r = scoreRow(x, TA, TB, TC);
    pr([kgs(k), r(8), r(13), r(14), r(15)]);
end
for ma = 0:1
    for mb = 0:1
        x = inp(3, :); x(19) = ma; x(20) = mb;
        r = scoreRow(x, TA, TB, TC);
        pr([ma, mb, r(13), r(14), r(15)]);
    end
end

for i = 1:nt
    lpm = totPm - pm(i); lex = totExpo - expo(i);
    pr([i, lpm, lex, lex / lpm, ...
        100 * (lex / lpm / wMean - 1)]);
end

pr(peak == 7 && n7 == 2 && min(grand) == 1);
pr(n5 == 7 && 100 * pm5 / totPm > 34 && ...
   100 * pm5 / totPm < 35);
pr(topExpo == expo(8) && grand(8) == 3);
pr(bb90(3) == 1550 && bb90(2) == 90);
pr(gred == 1260 && gcost == 71 && bb90(3) - gred == 290);
pr(red(8) > red(3) && red(8) / impCost(8) > ...
   red(3) / impCost(3));
pr(wMean > 3.72 && wMean < 3.74 && totExpo == 12450);
pr(grand(7) == 7 && grand(12) == 7 && grand(4) == 6);
pr(levelOf(2) == 1 && levelOf(4) == 2 && ...
   levelOf(6) == 3 && levelOf(7) == 4);
pr(res(12, 13) == 13 && res(12, 14) == 12);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function L = levelOf(s)
    if s <= 2
        L = 1;
    elseif s <= 4
        L = 2;
    elseif s <= 6
        L = 3;
    else
        L = 4;
    end
end

function r = scoreRow(x, TA, TB, TC)
    ua = x(1);
    if ua >= -20 && ua <= 20
        upper = 1;
    elseif ua < -20 || ua <= 45
        upper = 2;
    elseif ua <= 90
        upper = 3;
    else
        upper = 4;
    end
    upper = upper + x(2) + x(3) - x(4);
    if upper < 1
        upper = 1;
    end
    if upper > 6
        upper = 6;
    end
    if x(5) >= 60 && x(5) <= 100
        lower = 1;
    else
        lower = 2;
    end
    lower = lower + x(6);
    if x(7) == 0
        wrist = 1;
    elseif abs(x(7)) <= 15
        wrist = 2;
    else
        wrist = 3;
    end
    wrist = wrist + x(8);
    twist = x(9);
    if x(10) < 0
        neck = 4;
    elseif x(10) <= 10
        neck = 1;
    elseif x(10) <= 20
        neck = 2;
    else
        neck = 3;
    end
    neck = neck + x(11) + x(12);
    if x(13) == 0
        trunk = 1;
    elseif x(13) <= 20
        trunk = 2;
    elseif x(13) <= 60
        trunk = 3;
    else
        trunk = 4;
    end
    trunk = trunk + x(14) + x(15);
    legs = x(16);
    kg = x(17); mode = x(18);
    if mode == 2 || (kg > 10 && mode == 1)
        force = 3;
    elseif kg > 10 || (kg >= 2 && kg <= 10 && mode == 1)
        force = 2;
    elseif kg >= 2 && kg <= 10
        force = 1;
    else
        force = 0;
    end
    postA = TA((upper - 1) * 3 + lower, ...
               (wrist - 1) * 2 + twist);
    postB = TB(neck, (trunk - 1) * 2 + legs);
    scoreC = postA + x(19) + force;
    scoreD = postB + x(20) + force;
    rowC = scoreC;
    if rowC > 8
        rowC = 8;
    end
    colD = scoreD;
    if colD > 7
        colD = 7;
    end
    grand = TC(rowC, colD);
    r = [upper, lower, wrist, twist, neck, trunk, ...
         legs, force, postA, postB, x(19), x(20), ...
         scoreC, scoreD, grand];
end

function r = rankTie(v, j)
    r = 1;
    for k = 1:numel(v)
        if v(k) > v(j) + 1e-9 || ...
           (abs(v(k) - v(j)) <= 1e-9 && k < j)
            r = r + 1;
        end
    end
    % rankTie ends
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
