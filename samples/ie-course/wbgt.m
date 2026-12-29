% Heat stress by WBGT and work-rest cycles:
% one 480-minute foundry-and-yard shift cut
% into twelve tasks, each with natural wet-
% bulb, globe and dry-bulb temperatures, a
% solar flag, a metabolic rate and a clothing
% adjustment.  Effective WBGT is compared
% with a metabolic screening limit, turned
% into an allowed work fraction, and eight
% controls (ventilation, radiant shielding,
% shade, mechanisation, lighter PPE,
% rescheduling, cooled rest area, hydration)
% are priced alone, in exact best combinations
% under five budgets, and by a greedy
% benefit-per-cost rule.  Seven of twelve
% tasks sit over their limit, five of them
% beyond even the 25-percent-work floor, and
% the shift keeps only 288.11 of its 480
% minutes as effective work.
%
% The course set had noise dose, the NIOSH
% lifting equation and anthropometry, but no
% thermal-environment workflow: no WBGT, no
% clothing adjustment, no work-rest fraction,
% no control selection against a heat index.
% This is that workflow.
%
% References: Yaglou and Minard (1957) for
% the WBGT index; ISO 7243:2017 for WBGT
% assessment of heat stress; NIOSH, Criteria
% for a Recommended Standard: Occupational
% Exposure to Heat and Hot Environments
% (2016); ACGIH TLVs for heat stress and
% strain, for the clothing-adjustment concept.
% The WBGT formulas are the classic ones:
% indoors 0.7*Tnwb + 0.3*Tg, outdoors with
% solar load 0.7*Tnwb + 0.2*Tg + 0.1*Tdb, and
% effective WBGT adds the clothing adjustment.
% Everything else numeric here is synthetic
% and labelled as such: all temperatures,
% durations, metabolic rates, clothing values,
% control effects and costs are round numbers
% chosen for this workflow, and the screening
% limit L(M) = 34 - 0.02*M degrees at
% metabolic rate M watts, with the limit at
% 25 percent work set 3.5 degrees higher and
% the allowed work fraction interpolated
% linearly between the two, is a simplified
% screening line invented for this workflow --
% it is not the ACGIH or NIOSH table and must
% not be used to clear a real worker.
%
% Model.  Tasks (minutes, Tnwb, Tg, Tdb,
% solar, metabolic W, clothing adj.): furnace
% tending (60,26,42,36,0,300,3), mould
% pouring (45,26,46,35,0,360,6), shakeout
% (45,25,40,33,0,330,3), grinding
% (60,24,34,31,0,240,3), inspection
% (45,23,29,28,0,150,0), forklift yard
% (45,25,43,37,1,180,0), manual pallet
% stacking (45,26,45,38,1,420,0), truck
% loading (30,26,44,37,1,390,0), maintenance
% (30,24,36,32,0,270,3), core making
% (30,23,32,29,0,210,0), rest room
% (30,21,24,24,0,100,0), paperwork
% (15,22,26,25,0,120,0).  Exceedance-minutes
% sum duration * max(0, effective WBGT - L);
% effective work minutes sum duration * f.
% Controls act additively on the tasks their
% mask covers, clothing floored at zero and
% metabolic rate floored at 80 W: ventilation
% (-1.5 Tnwb, -2 Tg indoors, cost 30),
% radiant shielding (-6 Tg, furnace tasks,
% 30), shade canopy (-8 Tg, -2 Tdb outdoors,
% 12), mechanised stacking (-140 W on the two
% manual yard tasks, 40), lighter PPE (-3
% clothing everywhere, 8), rescheduling heavy
% yard work to morning (-2 Tnwb, -6 Tg,
% -4 Tdb on those tasks, 5), cooled rest area
% (-2 Tnwb, -3 Tg on the rest task, 12),
% hydration programme (no index change, 4).
% Exact combinations maximise the reduction
% in exceedance-minutes under budget, ties
% broken by lower cost, by enumerating all
% 256 subsets.
%
% The shift.  Time-weighted WBGT is 28.36,
% effective 30.14 after clothing, at a
% time-weighted metabolic rate of 266.88 W
% whose screening limit is 28.66 -- so even
% the shift average is 1.48 degrees over its
% limit, and the average still hides the
% peak: mould pouring reaches effective
% 38.00, 7.86 above the average, and alone
% carries 504 of the 1567.5 exceedance-
% minutes (32.2 percent).  Seven tasks are
% over their limits; furnace tending, pouring,
% shakeout, stacking and loading exceed by
% more than 3.5 degrees, so the work fraction
% hits its 0.25 floor and still does not
% comply -- rest cycles alone cannot fix
% them, the index or the metabolic rate must
% move.  Grinding keeps f = 0.829 and
% maintenance 0.571; the other five tasks
% work unrestricted.  Effective work is
% 288.11 minutes, 191.89 lost to the cycle.
%
% Controls.  Alone, lighter PPE is the
% strongest buy: 558 exceedance-minutes
% removed for cost 8 (69.75 per unit),
% because three clothing degrees come off
% every covered task at once; rescheduling
% removes 225 for 5 (45.00 per unit);
% ventilation 345 for 30, shielding 270 for
% 30, mechanisation 210 for 40, shade 135
% for 12.  The cooled rest area and the
% hydration programme remove exactly zero
% exceedance-minutes: the index cannot see
% them.  Exact best combinations: budget 20
% buys PPE + rescheduling (cost 13, reduction
% 783.00), 40 adds shade (25, 909.00), 60
% swaps in shielding (55, 1179.00), 80 takes
% ventilation + shielding + PPE + rescheduling
% (73, 1200.75, exceedance down to 366.75,
% effective work up to 413.46, three tasks
% still over), 120 adds mechanisation (113,
% 1353.75, one task still over).  Greedy by
% standalone benefit per cost at budget 80
% takes PPE, rescheduling, ventilation and
% shade (cost 55) and then cannot afford
% shielding or mechanisation: reduction
% 1156.50, a gap of 44.25 (3.68 percent)
% behind exact, with 25 budget units stranded
% -- the cheap shade canopy blocks the
% shielding the furnace tasks needed.
%
% Sensitivity.  Wet-bulb is the lever the
% 0.7 weight promises: Tnwb +2 everywhere
% lifts exceedance-minutes from 1567.5 to
% 2044.5 (+30.4 percent) and cuts effective
% work to 253.36; +4 reaches 2548.5 and
% 222.49.  Metabolic-rate error moves the
% limit, not the index: scaling every rate
% by 0.8 drops exceedance to 1168.5 with six
% tasks over, by 1.2 raises it to 1981.5 with
% eight over -- a 20 percent estimating error,
% routine for metabolic tables, flips the
% compliance count at both ends.  An
% unacclimatised limit offset of -2.5 degrees
% raises exceedance to 2440.5 and cuts work
% to 228.04; +1 lowers it to 1264.5.  Clothing
% is load-bearing: zeroing every clothing
% adjustment drops effective TWA from 30.14
% to 28.36 and exceedance to 874.5, while
% +3 everywhere raises it to 2620.5 -- which
% is also why the PPE control looks so good:
% it spends the assumption, not the physics.
%
% Honest failures.  (1) Ranking tasks by
% dry-bulb temperature alone -- the number on
% the wall thermometer -- displaces ranks by
% 23 places in total, six at worst: forklift
% yard work is second-hottest by dry bulb
% (37) but eighth by effective WBGT (29.80,
% under its limit), while mould pouring is
% only fifth by dry bulb (35) and first by
% effective WBGT (38.00).  A dry-bulb rule
% sends the controls to the yard and leaves
% the pouring crew unprotected.  (2) The
% work-fraction floor is an artefact: five
% tasks sit at f = 0.25 and still exceed, so
% the model's own prescription does not
% achieve its own limit, and the 288.11
% effective minutes flatter a shift that in
% truth needs engineering controls before
% any cycle is drawn.  (3) The index is blind
% in both directions: hydration and a cooled
% rest area score exactly zero although both
% protect workers, and the additive clothing
% adjustment plus the invented screening line
% mean every compliance count here is exactly
% as good as those two assumptions -- the
% witness therefore checks the exact
% combination by brute-force enumeration and
% the greedy gap from recomputed values, not
% by trusting the script's search.
%
% Printed, in order: 14 header numbers
% (tasks, controls, budget, total minutes,
% TWA WBGT, TWA effective WBGT, TWA metabolic
% rate, limit at that rate, peak effective
% WBGT, peak task, exceedance-minutes,
% effective work minutes, lost minutes, tasks
% over limit).  Then twelve task rows, sixteen
% numbers each: index, minutes, Tnwb, Tg, Tdb,
% solar, metabolic rate, clothing adjustment,
% WBGT, effective WBGT, limit, signed
% exceedance, work fraction, rest minutes per
% hour, rank by effective WBGT, rank by dry
% bulb.  Then eight control rows, seven numbers
% each: index, dTnwb, dTg, dTdb, dMetabolic,
% dClothing, cost; then the 8-by-12 control
% mask row by row (96).  Then eight
% control-alone rows, nine numbers each: index,
% cost, TWA effective, peak effective,
% exceedance-minutes, reduction, effective work
% minutes, work gained, reduction per cost.
% Then five budget rows, fifteen numbers each:
% budget, cost, reduction, exceedance-minutes,
% effective work, peak effective, tasks over,
% then the eight selection flags.  Then the
% greedy selection flags (8) and six summary
% numbers: cost, reduction, exceedance-minutes,
% effective work, gap to exact, gap percent.
% Then five climate rows (Tnwb shift, TWA
% effective, peak, exceedance-minutes, work,
% tasks over), five metabolic-scale rows
% (scale, TWA metabolic, limit there,
% exceedance-minutes, work, tasks over, peak),
% four acclimatisation-offset rows (offset,
% exceedance-minutes, work, tasks over, TWA
% effective, peak), three clothing rows (mode
% -1 zeroed / 0 as-is / 1 plus three, TWA
% effective, peak, exceedance-minutes, work,
% tasks over).  Then twelve dry-bulb
% displacement rows (index, rank effective,
% rank dry bulb, signed displacement) and two
% summary numbers, total and maximum absolute
% displacement.  Then twelve leave-one-task-out
% rows (index, remaining minutes, TWA
% effective, peak, exceedance-minutes, work).
% Finally ten boolean checks.

nt = 12; nc = 8; budget = 80;
dur   = [60, 45, 45, 60, 45, 45, 45, 30, 30, 30, 30, 15];
tnwb  = [26, 26, 25, 24, 23, 25, 26, 26, 24, 23, 21, 22];
tg    = [42, 46, 40, 34, 29, 43, 45, 44, 36, 32, 24, 26];
tdb   = [36, 35, 33, 31, 28, 37, 38, 37, 32, 29, 24, 25];
solar = [0, 0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0];
met   = [300, 360, 330, 240, 150, 180, 420, 390, 270, 210, 100, 120];
cav   = [3, 6, 3, 3, 0, 0, 0, 0, 3, 0, 0, 0];
dMat  = [-1.5, -2, 0, 0, 0; ...
         0, -6, 0, 0, 0; ...
         0, -8, -2, 0, 0; ...
         0, 0, 0, -140, 0; ...
         0, 0, 0, 0, -3; ...
         -2, -6, -4, 0, 0; ...
         -2, -3, 0, 0, 0; ...
         0, 0, 0, 0, 0];
cost  = [30, 30, 12, 40, 8, 5, 12, 4];
mask  = [1,1,1,1,1,0,0,0,1,1,1,1; ...
         1,1,1,0,0,0,0,0,0,0,0,0; ...
         0,0,0,0,0,1,1,1,0,0,0,0; ...
         0,0,0,0,0,0,1,1,0,0,0,0; ...
         1,1,1,1,1,1,1,1,1,1,1,1; ...
         0,0,0,0,0,0,1,1,0,0,0,0; ...
         0,0,0,0,0,0,0,0,0,0,1,0; ...
         1,1,1,1,1,1,1,1,1,1,1,1];

sel0 = zeros(1, nc);
base = metricsSel(sel0, dur, tnwb, tg, tdb, solar, met, cav, ...
                  dMat, mask, 0, 0);
% base = [twaWbgt, twaEff, twaMet, peak, peakI, exc, work, over]
totDur = sum(dur);
eff = zeros(1, nt); wb = zeros(1, nt);
for i = 1:nt
    wb(i) = wbgtOf(tnwb(i), tg(i), tdb(i), solar(i));
    eff(i) = wb(i) + cav(i);
end
pr([nt, nc, budget, totDur, base(1), base(2), base(3), ...
    limOf(base(3)), base(4), base(5), base(6), base(7), ...
    totDur - base(7), base(8)]);

for i = 1:nt
    L = limOf(met(i));
    f = fracOf(eff(i), met(i), 0);
    pr([i, dur(i), tnwb(i), tg(i), tdb(i), solar(i), met(i), ...
        cav(i), wb(i), eff(i), L, eff(i) - L, f, 60 * (1 - f), ...
        rankOf(eff, i), rankOf(tdb, i)]);
end

for j = 1:nc
    pr([j, dMat(j, 1), dMat(j, 2), dMat(j, 3), dMat(j, 4), ...
        dMat(j, 5), cost(j)]);
end
for j = 1:nc
    for i = 1:nt
        pr(mask(j, i));
    end
end

redAlone = zeros(1, nc); rpc = zeros(1, nc);
for j = 1:nc
    sel = zeros(1, nc); sel(j) = 1;
    m = metricsSel(sel, dur, tnwb, tg, tdb, solar, met, cav, ...
                   dMat, mask, 0, 0);
    redAlone(j) = base(6) - m(6);
    rpc(j) = redAlone(j) / cost(j);
    pr([j, cost(j), m(2), m(4), m(6), redAlone(j), m(7), ...
        m(7) - base(7), rpc(j)]);
end

best80 = zeros(1, 14);
for B = [20, 40, 60, 80, 120]
    bb = bestFor(B, base(6), dur, tnwb, tg, tdb, solar, met, ...
                 cav, dMat, mask, cost);
    if B == 80
        best80 = bb;
    end
    pr(bb(1:7));
    pr(bb(8:15));
end

% Greedy by standalone reduction per cost, positive only.
order = zeros(1, nc); used = zeros(1, nc);
for k = 1:nc
    bj = 1; bv = -1;
    for j = 1:nc
        if used(j) == 0 && rpc(j) > bv
            bv = rpc(j); bj = j;
        end
    end
    order(k) = bj; used(bj) = 1;
end
gsel = zeros(1, nc); gcost = 0;
for k = 1:nc
    j = order(k);
    if redAlone(j) > 0 && gcost + cost(j) <= budget
        gsel(j) = 1; gcost = gcost + cost(j);
    end
end
gm = metricsSel(gsel, dur, tnwb, tg, tdb, solar, met, cav, ...
                dMat, mask, 0, 0);
gred = base(6) - gm(6);
gap = best80(3) - gred;
pr(gsel);
pr([gcost, gred, gm(6), gm(7), gap, 100 * gap / best80(3)]);

climExc4 = 0;
for d = [0, 1, 2, 3, 4]
    m = metricsSel(sel0, dur, tnwb + d, tg, tdb, solar, met, ...
                   cav, dMat, mask, 0, 0);
    if d == 4
        climExc4 = m(6);
    end
    pr([d, m(2), m(4), m(6), m(7), m(8)]);
end

metOverLo = 0; metOverHi = 0;
for s = [0.8, 0.9, 1.0, 1.1, 1.2]
    m = metricsSel(sel0, dur, tnwb, tg, tdb, solar, met * s, ...
                   cav, dMat, mask, 0, 0);
    if s < 0.85
        metOverLo = m(8);
    end
    if s > 1.15
        metOverHi = m(8);
    end
    pr([s, m(3), limOf(m(3)), m(6), m(7), m(8), m(4)]);
end

for off = [-2.5, -1, 0, 1]
    m = metricsSel(sel0, dur, tnwb, tg, tdb, solar, met, cav, ...
                   dMat, mask, off, 0);
    pr([off, m(6), m(7), m(8), m(2), m(4)]);
end

for mode = [-1, 0, 1]
    if mode < 0
        cav2 = zeros(1, nt);
    elseif mode > 0
        cav2 = cav + 3;
    else
        cav2 = cav;
    end
    m = metricsSel(sel0, dur, tnwb, tg, tdb, solar, met, cav2, ...
                   dMat, mask, 0, 0);
    pr([mode, m(2), m(4), m(6), m(7), m(8)]);
end

dispTot = 0; dispMax = 0;
for i = 1:nt
    d = rankOf(tdb, i) - rankOf(eff, i);
    dispTot = dispTot + abs(d);
    if abs(d) > dispMax
        dispMax = abs(d);
    end
    pr([i, rankOf(eff, i), rankOf(tdb, i), d]);
end
pr([dispTot, dispMax]);

looPeak2 = 0;
for i = 1:nt
    m = metricsSel(sel0, dur, tnwb, tg, tdb, solar, met, cav, ...
                   dMat, mask, 0, i);
    if i == 2
        looPeak2 = m(4);
    end
    pr([i, totDur - dur(i), m(2), m(4), m(6), m(7)]);
end

floorCount = 0;
for i = 1:nt
    if fracOf(eff(i), met(i), 0) <= 0.25
        floorCount = floorCount + 1;
    end
end
pr(base(5) == 2 && base(4) > 37.9);
pr(base(8) == 7 && base(2) > limOf(base(3)));
pr(base(6) > 1500 && base(7) < 300 && floorCount == 5);
pr(rpc(5) > 60 && rpc(5) > rpc(6) && rpc(6) > rpc(1));
pr(redAlone(7) == 0 && redAlone(8) == 0);
pr(gap > 40 && best80(3) > gred);
pr(climExc4 > 1.6 * base(6));
pr(metOverLo == 6 && metOverHi == 8);
pr(dispTot == 23 && dispMax == 6);
pr(looPeak2 < 34 && best80(7) == 3);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function w = wbgtOf(tn, tgl, td, solar)
    if solar > 0
        w = 0.7 * tn + 0.2 * tgl + 0.1 * td;
    else
        w = 0.7 * tn + 0.3 * tgl;
    end
end

function L = limOf(m)
    L = 34 - 0.02 * m;
end

function f = fracOf(e, m, off)
    L = limOf(m) + off;
    if e <= L
        f = 1;
    elseif e >= L + 3.5
        f = 0.25;
    else
        f = 1 - 0.75 * (e - L) / 3.5;
    end
end

function r = rankOf(v, j)
    r = 1;
    for k = 1:numel(v)
        if v(k) > v(j) + 1e-9
            r = r + 1;
        end
    end
end

function m = metricsSel(sel, dur, tnwb, tg, tdb, solar, met, ...
                        cav, dMat, mask, off, skip)
    nt = numel(dur); nc = numel(sel);
    tot = 0; sW = 0; sE = 0; sM = 0;
    peak = -1e9; peakI = 1; exc = 0; work = 0; over = 0;
    for i = 1:nt
        if i == skip
            continue;
        end
        tn = tnwb(i); tgl = tg(i); td = tdb(i);
        mm = met(i); cv = cav(i);
        for j = 1:nc
            if sel(j) > 0 && mask(j, i) > 0
                tn = tn + dMat(j, 1);
                tgl = tgl + dMat(j, 2);
                td = td + dMat(j, 3);
                mm = mm + dMat(j, 4);
                if mm < 80
                    mm = 80;
                end
                cv = cv + dMat(j, 5);
                if cv < 0
                    cv = 0;
                end
            end
        end
        w = wbgtOf(tn, tgl, td, solar(i));
        e = w + cv;
        tot = tot + dur(i);
        sW = sW + dur(i) * w;
        sE = sE + dur(i) * e;
        sM = sM + dur(i) * mm;
        if e > peak
            peak = e; peakI = i;
        end
        ex = e - (limOf(mm) + off);
        if ex > 0
            exc = exc + dur(i) * ex;
            over = over + 1;
        end
        work = work + dur(i) * fracOf(e, mm, off);
    end
    m = [sW / tot, sE / tot, sM / tot, peak, peakI, exc, ...
         work, over];
end

function bb = bestFor(B, baseExc, dur, tnwb, tg, tdb, solar, ...
                      met, cav, dMat, mask, cost)
    nc = numel(cost);
    bestRed = -1; bestCost = 0; bestSel = zeros(1, nc);
    bestM = zeros(1, 8);
    for code = 0:255
        sel = zeros(1, nc); c = 0;
        for j = 1:nc
            sel(j) = mod(floor(code / 2^(j - 1)), 2);
            c = c + sel(j) * cost(j);
        end
        if c > B
            continue;
        end
        m = metricsSel(sel, dur, tnwb, tg, tdb, solar, met, ...
                       cav, dMat, mask, 0, 0);
        red = baseExc - m(6);
        if red > bestRed + 1e-9 || ...
           (abs(red - bestRed) <= 1e-9 && c < bestCost)
            bestRed = red; bestCost = c; bestSel = sel;
            bestM = m;
        end
    end
    bb = [B, bestCost, bestRed, bestM(6), bestM(7), ...
          bestM(4), bestM(8), bestSel];
end
