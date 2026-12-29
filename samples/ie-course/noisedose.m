% Occupational noise dose: one shift, two
% regulators, and why passing OSHA is not the
% same as being safe.  The same eight-segment
% shift is 151 percent of the OSHA permissible
% dose and 864 percent of the NIOSH recommended
% dose; engineering controls that bring it into
% OSHA compliance still leave it at 242 percent
% of NIOSH, and a hearing protector worn half
% the time delivers 2.5 dB of its rated 9.
%
% The course set had lifting (niosh.m) and
% anthropometric design (anthro.m) but no noise
% exposure assessment: no dose integral, no
% exchange rate, no TWA, no source addition, no
% protector derating or wearing-time arithmetic.
% This is that workflow.
%
% References: OSHA 29 CFR 1910.95 (90 dBA
% criterion, 5 dB exchange rate, 80 dBA
% threshold, action level at 50 percent dose /
% 85 dBA TWA); NIOSH Criteria for a Recommended
% Standard: Occupational Noise Exposure (1998)
% (85 dBA criterion, 3 dB exchange rate, 80 dBA
% threshold); the protector derating rules of
% both bodies (OSHA: (NRR-7)/2 for A-weighted
% exposure; NIOSH: reduce NRR by 25 percent for
% earmuffs, 50 percent for formable earplugs).
% All segment levels, durations and control
% costs below are synthetic round numbers chosen
% for this workflow, not plant measurements.
%
% Model.  Eight shift segments (hours, dBA):
% press shop 2.0/95, grinding 1.5/98, assembly
% 2.0/82, welding 1.0/91, inspection 0.5/78,
% forklift aisle 0.5/88, compressor room
% 0.25/102, break area 0.25/70; total 8 h.
% Allowable duration at level L is
% T(L) = 8 / 2^((L - Lc)/q) with criterion Lc
% and exchange rate q; dose percent is
% 100 * sum(C_i / T_i) over segments at or above
% the 80 dBA threshold, and the 8-hour TWA is
% Lc + (q/log10(2)) * log10(dose/100).  The
% energy-average Leq,8h = 10*log10(sum(C_i *
% 10^(L_i/10))/8) over all segments, threshold
% or not, is printed beside both TWAs: it
% matches the NIOSH TWA to 0.003 dB, because a
% 3 dB exchange rate is (to 0.0103 dB) equal-
% energy trading, while the OSHA 5 dB rate
% systematically forgives loud short segments.
% The witness recomputes every number
% independently and cross-checks dose and
% time-to-100-percent by fine time-step
% simulation of the shift.
%
% The headline gap.  OSHA dose 150.68 percent,
% TWA 92.96 dBA; NIOSH dose 863.70 percent, TWA
% 94.33 dBA; Leq,8h 94.33 dBA.  The dose ratio
% is 5.73 while the TWA gap is only 1.38 dB --
% dose percent is an exponential scale and the
% two criteria sit at different points of it,
% so "151 versus 864" and "93.0 versus 94.3"
% are the same fact in two units, and only one
% of them sounds alarming.  Grinding alone is
% 56.84 OSHA dose points and 377.98 NIOSH
% points; grinding plus press are 72.84 percent
% of the acoustic energy and 72.94 percent of
% the NIOSH dose.  The NIOSH dose budget is
% exhausted 0.79 h into the shift (inside the
% press shop, before grinding starts); the OSHA
% budget lasts 3.32 h.  Inspection and break
% segments below the 80 dBA threshold contribute
% exactly zero dose under both rules while
% carrying 0.16 percent of the energy: the
% threshold is a bookkeeping convention, not
% silence.
%
% Controls, synthetic costs.  Enclosing the
% grinder (-10 dB, 18000) cuts OSHA dose to
% 108.05 and NIOSH to 523.22; press maintenance
% (-6 dB, 4000) to 122.44 and 674.71; rotation
% halving grinding and compressor time into
% assembly (2000) to 117.62 and 600.81.  All
% three together (24000) reach OSHA 68.07
% percent, TWA 87.23 -- compliant, below even
% the 90 criterion but still above the 85
% action level -- while NIOSH dose is 241.58
% percent, TWA 88.82.  Adding a compressor
% silencer (-15 dB) instead of rotation (30000)
% gives OSHA 65.38 and NIOSH 180.46.  No
% scenario priced here reaches the NIOSH
% criterion: at these levels compliance with
% the law and compliance with the health
% recommendation are different projects, roughly
% a factor 2.4 of dose apart after controls.
% Cost per OSHA dose point removed runs from
% 60.5 (rotation) and 141.7 (maintenance) to 422.2
% (enclosure): the cheapest dose is bought by
% moving people, the dearest by enclosing the
% loudest machine, which is also the only one
% that helps whoever stands there next.
%
% Sources and distance.  Four sources at one
% workstation, 92/88/85/78 dBA, combine to
% 94.14 dBA, not 343 and not 92: decibels add
% by power, the loudest source carries 61.07
% percent of the power, and removing the 78 dBA
% background changes the total by 0.11 dB while
% removing the 92 dBA press drops it 4.10 dB --
% silencing anything but the dominant source is
% nearly free of effect.  A second equal press
% would add 2.07 dB (two equal 90 dBA sources
% alone combine to 93.01).  The compressor at 102 dBA
% at 1 m falls 6.02 dB per doubling of distance
% (point-source inverse square), reaching 89.96
% at 4 m and 77.92 at 16 m, where its allowable
% NIOSH duration is 41.09 h: distance is the
% cheapest enclosure, when the floor plan
% allows it.
%
% Protectors and the wearing-time trap.  Plugs
% rated NRR 25 derate to 9.0 dB under the OSHA
% rule and 12.5 under NIOSH; muffs NRR 31 to
% 12.0 and 23.25.  Even the derated 9 dB, worn
% for the whole exposure, only holds if worn:
% at 99 percent wearing time the delivered
% benefit is 8.71 dB, at 95 percent 7.71, at
% 90 percent 6.71, at 80 percent 5.22 and at
% 50 percent 2.50 dB -- the unprotected minutes
% carry almost all the energy, so a protector
% in a pocket during the loud quarter-hour is
% arithmetically absent.  Protected TWA figures
% subtract derated attenuation from TWA, the
% standard approximation; they are not a
% spectral (octave-band) calculation.
%
% Honest failures.  (1) Exchange-rate politics:
% at criterion 85, moving the exchange rate
% from 3 to 5 dB cuts the reported dose from
% 863.70 to 301.35 percent without changing a
% single sound; the dose number is partly a
% policy choice wearing a lab coat.  The grid
% also shows TWA depends only on the exchange
% rate, not the criterion (94.33 at q = 3,
% 93.55 at q = 4, 92.96 at q = 5 for either
% criterion): the criterion rescales dose, the
% exchange rate sets the reported average.  (2)
% Threshold choice: raising the integration
% threshold from 80 to 90 dBA cuts OSHA dose
% from 150.68 to 137.69 and NIOSH from 863.70
% to 838.71, erasing the assembly and forklift
% segments from the record.  (3) Measurement
% error: a uniform +2 dB level error multiplies
% OSHA dose by 1.33 and NIOSH dose by 1.59
% (200.38 and 1372.99 percent); -2 dB divides
% by nearly the same, so a dosimeter survey
% near a limit cannot settle compliance without
% an uncertainty statement.  (4) Segment
% sensitivity: +3 dB on grinding alone adds
% 29.31 OSHA and 377.98 NIOSH dose points
% (NIOSH dose doubles its grinding term), while
% +3 dB on inspection adds 1.79 and 2.48
% (it crosses the 80 dBA threshold and enters
% the record): survey
% effort belongs on the loud segments, where a
% small level error is a large dose error.
%
% Printed, in order: segment count, total
% hours, OSHA criterion, OSHA exchange, NIOSH
% criterion, NIOSH exchange, threshold, workers
% (40), OSHA dose, OSHA TWA, NIOSH dose, NIOSH
% TWA, Leq8, max level (14).  Then eight
% segment rows, ten numbers each: index, hours,
% level, OSHA allowable hours, OSHA dose points,
% NIOSH allowable hours, NIOSH dose points,
% energy share percent, cumulative OSHA dose,
% cumulative NIOSH dose.  Then fourteen summary
% numbers: hours at or above 85/90/95, time to
% 100 percent dose OSHA and NIOSH, dose ratio
% NIOSH/OSHA, TWA gap, Leq minus NIOSH TWA,
% top-two energy share, top-two OSHA dose share,
% top-two NIOSH dose share, remaining allowable
% hours at 90 dBA after the shift (OSHA, negative
% = overdrawn), remaining at 85 (NIOSH), largest
% single-segment NIOSH dose share.  Then eight
% allowable-duration rows (80:5:115), four
% numbers each: level, OSHA hours, NIOSH hours,
% ratio.  Then four source rows, five numbers
% each: index, level, power share percent,
% combined level without it, reduction.  Then
% six combined-source numbers: combined level,
% combined with a second 92 dBA source, the
% increase, two equal 90 dBA sources, ten equal
% 90 dBA sources, background-corrected level
% (total 94.14, background 78).  Then five
% distance rows (1,2,4,8,16 m), six numbers
% each: distance, level, OSHA allowable hours,
% NIOSH allowable hours, OSHA dose points for
% 0.25 h, NIOSH dose points for 0.25 h.  Then
% six scenario rows (baseline, enclosure,
% maintenance, rotation, enclosure+maintenance+
% rotation, enclosure+maintenance+silencer),
% twelve numbers each: index, cost, OSHA dose,
% OSHA TWA, NIOSH dose, NIOSH TWA, OSHA dose
% points removed vs baseline, cost per point
% removed (0 baseline), OSHA TWA reduction, cost
% per dB (0 baseline), OSHA compliant flag,
% NIOSH compliant flag.  Then four protector
% rows, six numbers each: NRR, method (0 OSHA
% derating, 1 NIOSH), attenuation, protected
% OSHA TWA, protected NIOSH TWA, protected Leq.
% Then six wearing-time rows (0.5, 0.8, 0.9,
% 0.95, 0.99, 1), five numbers each: fraction
% worn, effective Leq at 9 dB attenuation,
% delivered benefit, energy-equivalent NIOSH
% dose, energy-equivalent OSHA dose.  Then six
% criterion/exchange rows (criterion 85,90 x
% exchange 3,4,5), four numbers each: criterion,
% exchange, dose, TWA.  Then four threshold rows
% (0,80,85,90), five numbers each: threshold,
% OSHA dose, OSHA TWA, NIOSH dose, NIOSH TWA.
% Then five level-shift rows (-2..2 dB), seven
% numbers each: shift, OSHA dose, OSHA TWA,
% NIOSH dose, NIOSH TWA, OSHA dose multiplier,
% NIOSH dose multiplier.  Then eight segment
% sensitivity rows (+3 dB on that segment), six
% numbers each: index, new OSHA dose, OSHA
% increase, new NIOSH dose, NIOSH increase, rank
% by NIOSH increase (1 = largest).  Then four
% overtime rows (82,88,95,102 dBA), five numbers
% each: level, OSHA dose points per extra hour,
% NIOSH points per extra hour, hours to add 50
% OSHA points, hours to add 50 NIOSH points.
% Then six weekly numbers: five-day OSHA dose,
% five-day NIOSH dose, four-day OSHA, four-day
% NIOSH, OSHA dose with 4 h Saturday overtime
% at 91 dBA added to the week, NIOSH same.
% Finally ten boolean checks.

C = [2.0 1.5 2.0 1.0 0.5 0.5 0.25 0.25];
L = [95 98 82 91 78 88 102 70];
critO = 90; exchO = 5; critN = 85; exchN = 3;
thr = 80; nWork = 40;
doseO = dosePct(C, L, critO, exchO, thr);
doseN = dosePct(C, L, critN, exchN, thr);
twaO = twaOf(doseO, critO, exchO);
twaN = twaOf(doseN, critN, exchN);
leq = leqOf(C, L);

segDoseO = zeros(1, 8); segDoseN = zeros(1, 8);
eShare = zeros(1, 8);
eTot = sum(C .* 10.^(L / 10));
for i = 1:8
    if L(i) >= thr
        segDoseO(i) = 100 * C(i) / allowH(L(i), critO, exchO);
        segDoseN(i) = 100 * C(i) / allowH(L(i), critN, exchN);
    end
    eShare(i) = 100 * C(i) * 10^(L(i) / 10) / eTot;
end

pr([8, sum(C), critO, exchO, critN, exchN, thr, ...
    nWork, doseO, twaO, doseN, twaN, leq, max(L)]);
cumO = 0; cumN = 0;
for i = 1:8
    cumO = cumO + segDoseO(i);
    cumN = cumN + segDoseN(i);
    pr([i, C(i), L(i), allowH(L(i), critO, exchO), ...
        segDoseO(i), allowH(L(i), critN, exchN), ...
        segDoseN(i), eShare(i), cumO, cumN]);
end

h85 = 0; h90 = 0; h95 = 0;
for i = 1:8
    if L(i) >= 85
        h85 = h85 + C(i);
    end
    if L(i) >= 90
        h90 = h90 + C(i);
    end
    if L(i) >= 95
        h95 = h95 + C(i);
    end
end
t100O = timeTo100(C, L, critO, exchO, thr);
t100N = timeTo100(C, L, critN, exchN, thr);
pr([h85, h90, h95, t100O, t100N, doseN / doseO, ...
    twaN - twaO, leq - twaN, top2(eShare), ...
    100 * top2(segDoseO) / doseO, ...
    100 * top2(segDoseN) / doseN, ...
    (1 - doseO / 100) * allowH(90, critO, exchO), ...
    (1 - doseN / 100) * allowH(85, critN, exchN), ...
    100 * max(segDoseN) / doseN]);

for lev = 80:5:115
    pr([lev, allowH(lev, critO, exchO), ...
        allowH(lev, critN, exchN), ...
        allowH(lev, critO, exchO) ...
        / allowH(lev, critN, exchN)]);
end

src = [92 88 85 78];
comb = combineDb(src);
for i = 1:4
    rest = src;
    rest(i) = [];
    without = combineDb(rest);
    pr([i, src(i), 100 * 10^(src(i) / 10) ...
        / sum(10.^(src / 10)), without, comb - without]);
end
comb2 = combineDb([src, 92]);
pr([comb, comb2, comb2 - comb, combineDb([90 90]), ...
    combineDb(90 * ones(1, 10)), ...
    10 * log10(10^(comb / 10) - 10^(78 / 10))]);

for r = [1 2 4 8 16]
    lev = 102 - 20 * log10(r);
    pr([r, lev, allowH(lev, critO, exchO), ...
        allowH(lev, critN, exchN), ...
        100 * 0.25 / allowH(lev, critO, exchO), ...
        100 * 0.25 / allowH(lev, critN, exchN)]);
end

% Scenarios: rows of C and L per scenario.
Csc = zeros(6, 8); Lsc = zeros(6, 8);
cost = [0 18000 4000 2000 24000 30000];
for s = 1:6
    Csc(s, :) = C;
    Lsc(s, :) = L;
end
Lsc(2, 2) = 88;                    % enclosure
Lsc(3, 1) = 89;                    % maintenance
Csc(4, 2) = 0.75; Csc(4, 7) = 0.125;
Csc(4, 3) = 2.875;                 % rotation
Lsc(5, 2) = 88; Lsc(5, 1) = 89;
Csc(5, 2) = 0.75; Csc(5, 7) = 0.125;
Csc(5, 3) = 2.875;                 % all three
Lsc(6, 2) = 88; Lsc(6, 1) = 89;
Lsc(6, 7) = 87;                    % + silencer
scenDoseO = zeros(1, 6); scenDoseN = zeros(1, 6);
for s = 1:6
    dO = dosePct(Csc(s, :), Lsc(s, :), critO, exchO, thr);
    dN = dosePct(Csc(s, :), Lsc(s, :), critN, exchN, thr);
    scenDoseO(s) = dO; scenDoseN(s) = dN;
    removed = doseO - dO;
    tRed = twaO - twaOf(dO, critO, exchO);
    cpp = 0; cpd = 0;
    if s > 1
        cpp = cost(s) / removed;
        cpd = cost(s) / tRed;
    end
    pr([s, cost(s), dO, twaOf(dO, critO, exchO), dN, ...
        twaOf(dN, critN, exchN), removed, cpp, tRed, ...
        cpd, dO <= 100, dN <= 100]);
end

nrr = [25 31 25 31];
meth = [0 0 1 1];
att = [(25 - 7) / 2, (31 - 7) / 2, 25 * 0.5, 31 * 0.75];
for i = 1:4
    pr([nrr(i), meth(i), att(i), twaO - att(i), ...
        twaN - att(i), leq - att(i)]);
end

wearBenefit = zeros(1, 6);
fr = [0.5 0.8 0.9 0.95 0.99 1];
for i = 1:6
    f = fr(i);
    eff = 10 * log10(f * 10^((leq - 9) / 10) ...
        + (1 - f) * 10^(leq / 10));
    wearBenefit(i) = leq - eff;
    pr([f, eff, leq - eff, ...
        100 * 2^((eff - critN) / exchN), ...
        100 * 2^((eff - critO) / exchO)]);
end

for crit = [85 90]
    for exch = [3 4 5]
        d = dosePct(C, L, crit, exch, thr);
        pr([crit, exch, d, twaOf(d, crit, exch)]);
    end
end

thrDoseO = zeros(1, 4);
ths = [0 80 85 90];
for i = 1:4
    dO = dosePct(C, L, critO, exchO, ths(i));
    dN = dosePct(C, L, critN, exchN, ths(i));
    thrDoseO(i) = dO;
    pr([ths(i), dO, twaOf(dO, critO, exchO), dN, ...
        twaOf(dN, critN, exchN)]);
end

shiftMultN = zeros(1, 5);
for s = -2:2
    dO = dosePct(C, L + s, critO, exchO, thr);
    dN = dosePct(C, L + s, critN, exchN, thr);
    shiftMultN(s + 3) = dN / doseN;
    pr([s, dO, twaOf(dO, critO, exchO), dN, ...
        twaOf(dN, critN, exchN), dO / doseO, dN / doseN]);
end

incN = zeros(1, 8);
sensO = zeros(1, 8); sensN = zeros(1, 8);
for i = 1:8
    L2 = L; L2(i) = L2(i) + 3;
    sensO(i) = dosePct(C, L2, critO, exchO, thr);
    sensN(i) = dosePct(C, L2, critN, exchN, thr);
    incN(i) = sensN(i) - doseN;
end
for i = 1:8
    rank = 1 + sum(incN > incN(i));
    pr([i, sensO(i), sensO(i) - doseO, sensN(i), ...
        incN(i), rank]);
end

for lev = [82 88 95 102]
    rO = 100 / allowH(lev, critO, exchO);
    rN = 100 / allowH(lev, critN, exchN);
    pr([lev, rO, rN, 50 / rO, 50 / rN]);
end

pr([5 * doseO, 5 * doseN, 4 * doseO, 4 * doseN, ...
    5 * doseO + 100 * 4 / allowH(91, critO, exchO), ...
    5 * doseN + 100 * 4 / allowH(91, critN, exchN)]);

pr(doseO > 100 && doseN > 800);
pr(abs(leq - twaN) < 0.01 && twaN > twaO + 1);
pr(t100N < 1 && t100O > 3 && t100O < 4);
pr(comb > 94 && comb < 94.3 ...
    && comb - combineDb([88 85 78]) > 4);
pr(scenDoseO(5) <= 100 && scenDoseN(5) > 200);
pr(scenDoseN(6) > 100 && scenDoseO(6) < scenDoseO(5));
pr(wearBenefit(1) < 3 && abs(wearBenefit(6) - 9) < 1e-9);
pr(thrDoseO(4) < thrDoseO(2) - 10);
pr(shiftMultN(5) > 1.5 && shiftMultN(1) < 0.7);
pr(incN(2) == max(incN) && incN(2) > 300);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function T = allowH(lev, crit, exch)
    T = 8 / 2^((lev - crit) / exch);
end

function d = dosePct(C, L, crit, exch, thr)
    d = 0;
    for i = 1:numel(C)
        if L(i) >= thr
            d = d + 100 * C(i) / allowH(L(i), crit, exch);
        end
    end
end

function t = twaOf(d, crit, exch)
    t = crit + (exch / log10(2)) * log10(d / 100);
end

function e = leqOf(C, L)
    e = 10 * log10(sum(C .* 10.^(L / 10)) / sum(C));
end

function c = combineDb(v)
    c = 10 * log10(sum(10.^(v / 10)));
end

function s = top2(v)
    m1 = max(v);
    rest = v;
    idx = find(v == m1, 1);
    rest(idx) = [];
    s = m1 + max(rest);
end

function t = timeTo100(C, L, crit, exch, thr)
    cum = 0; t = 0;
    for i = 1:numel(C)
        rate = 0;
        if L(i) >= thr
            rate = 100 / allowH(L(i), crit, exch);
        end
        if rate > 0 && cum + rate * C(i) >= 100
            t = t + (100 - cum) / rate;
            return;
        end
        cum = cum + rate * C(i);
        t = t + C(i);
    end
    t = -1;
end
