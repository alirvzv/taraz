% Stopwatch elemental time study, Westinghouse
% performance rating, allowances, standard time,
% and incentive wage plans (straight piecework,
% Halsey, Rowan, Gantt task-and-bonus, Bedaux).
%
% The course set had worksamp.m (standard time
% from a ratio-delay sample) and learncurve.m,
% but no stopwatch study: no elemental observed
% times, no rating, no allowance conventions, no
% required-observations calculation, and no
% incentive plan comparison.  This is that
% workflow, end to end: study -> standard ->
% pay -> staffing.
%
% References: Barnes, Motion and Time Study;
% Niebel and Freivalds, Methods, Standards, and
% Work Design, for the Westinghouse rating
% system (skill, effort, conditions, consistency
% adjustments summed onto 1.00), allowance
% practice, the required-observations formula
% n = (z*s/(e*mean))^2, and the incentive plans.
% Plan definitions used here, stated exactly:
% shift T = 8 h, base rate R = 20 per hour,
% standard output Qstd units per shift, actual
% output Q = e*Qstd at efficiency e, standard
% hours allowed for the actual output S = 8e.
%   time wage:  160.
%   piecework:  160e (no guarantee).
%   Halsey:     160 + 0.50*R*max(S-8,0), the
%     time saved shared 50/50, day wage
%     guaranteed.
%   Rowan:      160 + R*8*max(S-8,0)/S, bonus
%     proportional to the fraction of standard
%     time saved, day wage guaranteed.
%   Gantt (variant defined here): 160 below
%     standard; at or above standard a 20
%     percent bonus on a piece rate, 192e.
%   Bedaux:     160 + 0.75*R*max(S-8,0); the
%     worker takes 75 percent of the value of
%     standard minutes saved (points), the
%     remaining 25 percent is the supervisor
%     share.  Algebraically Halsey with a 75/25
%     split; the table shows the equivalence.
%
% Data provenance, stated plainly: SYNTHETIC.
% Six elements (1 load part, 2 clamp and start,
% 3 machine cut, machine-controlled and so
% unrated, 4 deburr, 5 inspect, 6 unload and
% pack), 15 cycles, minutes.  Generated with
% NumPy default_rng seed 923: base means
% [0.42 0.28 1.85 0.55 0.34 0.47], coefficients
% of variation [0.07 0.09 0.012 0.11 0.13 0.08],
% a planted learning drift on the manual
% elements of [-0.005 -0.003 0 -0.007 -0.004
% -0.005] minutes per cycle, normal noise,
% rounded to hundredths; then element 4 cycle 9
% replaced by 1.65, a foreign element (dropped
% part) flagged by the analyst.  The realised
% matrix is embedded below and printed back;
% timestudy_witness.py regenerates it from the
% seed and asserts equality.  Because the drift
% is planted, the trend finding below proves
% the mechanics, not that real operators drift
% at this rate.  Rating adjustments and
% allowance components are scenario values
% assigned by analyst A, not measurements:
% allowances personal 5, basic fatigue 4,
% standing 2, force 3, delay 3, total 17
% percent.
%
% The standard.  Retained means (foreign cycle
% excluded) run 0.422, 0.283, 1.860, 0.564,
% 0.350, 0.465; ratings 1.14, 1.09, 1.00, 1.00,
% 1.13, 1.05; normal time 4.097 minutes
% (manual 2.237 + machine 1.860).  Standard
% time at 17 percent allowance is 4.793
% minutes, standard output 12.52 per hour and
% 100.14 per 480-minute shift, piece rate
% 1.598 per unit.  The observed retained cycle
% averaged 3.946 minutes, i.e. the operator
% worked at 103.8 percent of normal pace and
% 121.5 percent of standard output rate --
% rating plus allowance is the whole gap, and
% anyone who reads 121.5 percent as "the
% standard is loose" has confused the two.
%
% Sampling adequacy fails where it matters.
% For plus/minus 5 percent at 95 percent the
% required observations are [13 9 1 28 31 13]:
% deburr and inspect, the two most variable
% manual elements, need about twice the 15
% cycles taken, and their achieved precision
% is only about 7.0 and 7.1 percent.  The
% pooled normal-time estimate nevertheless has
% a 95 percent half-width of 1.49 percent if
% element means are independent -- but they are
% timed on the same operator in the same
% cycles, so pace correlation is the honest
% assumption: at manual-pair correlation 0.3
% the half-width is 2.09 percent, at 0.6 it is
% 2.54 percent.  Independence understates the
% uncertainty by up to 70 percent here.
%
% Honest failures.  (1) Judgment swamps
% sampling.  Analyst B, rating the same study
% 0.04 to 0.08 lower on the manual elements,
% gets normal time 2.93 percent lower and
% standard output 103.16 against 100.14 -- a
% disagreement twice the independent sampling
% half-width, from a component no sample size
% can shrink.  A uniform rating shift of plus
% or minus 0.10 moves standard output to 95.29
% or 105.51.  (2) Allowance convention swamps
% both.  The same normal time gives standard
% time 4.793 with allowance on normal time,
% 4.936 with allowance as a fraction of shift
% time (NT/(1-A), +3.0 percent), and 4.477 if
% allowance is applied to manual normal time
% only (-6.6 percent, on the argument that the
% machine element is already rest).  Three
% defensible conventions span 10 percent of
% standard output; the study's sampling error
% is 1.5.  (3) Data handling.  Including the
% foreign element inflates standard time 1.77
% percent; keeping only the fastest 10 cycles
% of each element (a temptation dressed as
% "representative cycles") deflates it 3.44
% percent, and the slowest 10 inflate it 6.13
% percent.  The median and the trimmed mean,
% by contrast, land within 0.09 percent of the
% retained mean -- robust estimators agree, so
% the retained mean is not the weak point.
% (4) Nonstationarity.  Total cycle time falls
% from a first-5 mean of 4.034 to a last-5 mean
% of 3.886 minutes, slope -0.0124 minutes per
% cycle, r = -0.46: the process being timed is
% learning during the study, so the pooled mean
% is already stale for the operator who was
% timed, and required-n formulas that assume
% iid cycles are formally invalid on this data.
% Extrapolating the slope is not the fix either;
% learning curves flatten, this line does not.
%
% Incentive plans at efficiency e.  At e = 1.2
% earnings are piecework 192.0, Rowan 186.7,
% Bedaux 184.0, Halsey 176.0, Gantt 230.4.  At
% e = 1.8 Rowan 231.1 still beats Halsey 224.0;
% they cross exactly at e = 2 (both 240.0),
% because Rowan's bonus share 1/e falls below
% Halsey's fixed one half there; at e = 3
% Halsey pays 320.0 and Rowan 266.7, asymptoting
% to 320 no matter how fast the worker goes --
% Rowan caps earnings at twice the day wage,
% which protects the firm from a loose standard
% and simultaneously kills the incentive exactly
% where output is highest.  Gantt jumps from
% 160 just below standard to 192 at standard, a
% 32 discontinuity for one unit, and its unit
% labour cost stays 20 percent above standard
% at every efficiency: the firm shares none of
% the productivity gain.  Below standard the
% guaranteed plans all pay 160 while piecework
% pays 96 at e = 0.6 -- the guarantee is
% insurance the firm funds, priced in the table
% as unit cost.  Marginal pay per +0.1 efficiency
% at e = 1.2: Gantt 19.2, piecework 16.0, Bedaux
% 12.0, Rowan 11.1, Halsey 8.0.
%
% A wrong standard is a pay policy.  With the
% standard set 15 percent loose, a worker at
% exactly true standard pace (true e = 1) earns
% piecework 184.0, Rowan 180.9, Bedaux 178.0,
% Halsey 172.0, Gantt 220.8 -- a permanent 15
% to 38 percent premium for standard work,
% which is why firms ratchet rates down after
% loose standards and why workers then restrict
% output.  With the standard 15 percent tight, a
% worker at true e = 1.2 earns piecework only
% 163.2, barely above the guarantee the plan
% does not even offer.  Rating error of the size
% analyst B represents (-2.9 percent) is a pay
% change of the same order, decided by judgment.
%
% Staffing from the standard.  At 100.14 units
% per operator-shift, demand 900, 1000 and 1200
% is met cheapest by hiring 9, 10 and 12
% operators (cost per unit 1.600, the piece
% rate, because the crew is almost exactly
% utilised); demand 1050 is met cheapest by 10
% operators plus 0.388 overtime hours each at
% 1.5x, cost 1716.50 against 1760 for an
% eleventh operator.  Method improvement is not
% automatically worth buying: cutting manual
% normal time 8 percent with a 6000 fixture
% saves 0.0698 per unit, 1744.75 a year at
% 25000 units, a 41.3-month payback; 12-month
% payback needs about 85961 units a year.
%
% Printed, in order: header row (elements,
% cycles, foreign element, foreign cycle,
% foreign value, shift minutes, wage rate, shift
% hours).  Then 90 data rows (element, cycle,
% minutes, foreign flag).  Then 6 rating rows
% (element, skill, effort, conditions,
% consistency, rating).  Then 6 element rows
% (element, retained n, mean all, sd all, mean
% retained, sd retained, min, max, CV, required
% n at 10/5/3 percent, achieved precision
% percent, rating, normal time, adequate at 5
% percent flag).  Then the allowance row
% (personal, basic fatigue, standing, force,
% delay, total) and the totals row (manual NT,
% machine NT, total NT, allowance, standard
% time, shift-basis ST, manual-only-allowance
% ST, output per hour, per shift, per shift
% shift-basis, per shift manual-only, observed
% retained cycle mean, observed efficiency
% percent, piece rate).  Then 3 confidence rows
% (manual correlation rho, SE of NT, 95 percent
% half-width, NT low, NT high, ST low, ST high,
% half-width percent of NT).  Then 6 analyst-B
% rows (element, rating A, rating B, NT A, NT B,
% NT difference) and the analyst-B total row
% (NT B, ST B, output B, NT difference percent).
% Then 9 rating-sensitivity rows (delta, NT, ST,
% output per shift, piecework earnings at 100
% units).  Then 11 allowance-sweep rows
% (allowance, ST, output per hour, per shift).
% Then 6 handling-scenario rows (id 1 retained,
% 2 include foreign, 3 fastest 10, 4 slowest 10,
% 5 median, 6 trimmed; NT, ST, output per shift,
% ST difference percent).  Then 6 element trend
% rows (element, first-5 retained mean, last-5,
% change percent, slope, intercept) and the
% total-cycle trend row (0, first-5, last-5,
% change percent, slope, intercept, r).  Then 13
% incentive rows (e, Q, time, piecework, Halsey,
% Rowan, Gantt, Bedaux earnings, then unit
% labour cost piecework, Halsey, Rowan, Gantt,
% Bedaux).  Then 3 crossover rows (e, piecework,
% Halsey, Rowan, Gantt, Bedaux) at e = 2, 2.5, 3,
% the marginal row (piecework, Halsey, Rowan,
% Gantt, Bedaux per +0.1 e at e = 1.2), and the
% discontinuity row (Gantt just below standard,
% Gantt at standard, jump, Rowan asymptote).
% Then 10 loose/tight rows (standard factor, true
% e, apparent e, piecework, Halsey, Rowan, Gantt,
% Bedaux).  Then 5 staffing rows for demand 1000
% (crew, regular output, overtime hours each,
% feasible flag, cost, cost per unit), 4 best-crew
% rows (demand, crew, overtime each, cost, cost
% per unit, regular output), 3 improvement rows
% (manual reduction, new ST, new output, saving
% per unit, annual saving, payback months,
% 12-month break-even volume), and 12 booleans.

X = [0.39 0.46 0.49 0.37 0.43 0.45 0.40 0.42 0.47 0.44 0.36 0.45 0.42 0.38 0.40; ...
     0.27 0.30 0.29 0.28 0.28 0.24 0.32 0.26 0.29 0.31 0.27 0.26 0.27 0.30 0.30; ...
     1.84 1.85 1.91 1.85 1.88 1.83 1.84 1.83 1.84 1.81 1.85 1.89 1.87 1.92 1.89; ...
     0.49 0.74 0.56 0.61 0.55 0.58 0.43 0.61 1.65 0.59 0.53 0.48 0.63 0.56 0.53; ...
     0.43 0.35 0.39 0.32 0.39 0.39 0.37 0.25 0.31 0.33 0.36 0.28 0.37 0.40 0.31; ...
     0.51 0.51 0.49 0.50 0.44 0.47 0.49 0.44 0.44 0.54 0.45 0.41 0.48 0.40 0.41];
comp = [0.06 0.05 0.02 0.01; 0.03 0.05 0.00 0.01; ...
        0.00 0.00 0.00 0.00; 0.03 0.02 -0.03 -0.02; ...
        0.06 0.02 0.02 0.03; 0.03 0.02 0.00 0.00];
ratingB = [1.06 1.03 1.00 0.96 1.05 1.01];
allowComp = [0.05 0.04 0.02 0.03 0.03];
shiftMin = 480; wage = 20; shiftH = 8;

A = 0;
for k = 1:5
    A = A + allowComp(k);
end

nRet = zeros(1, 6); meanAll = zeros(1, 6);
sdAll = zeros(1, 6); meanRet = zeros(1, 6);
sdRet = zeros(1, 6); minRet = zeros(1, 6);
maxRet = zeros(1, 6); rating = zeros(1, 6);
NT = zeros(1, 6); nReq5 = zeros(1, 6);
for i = 1:6
    excl = 0;
    if i == 4
        excl = 9;
    end
    st = elemStats(X, i, excl);
    nRet(i) = st(1); meanAll(i) = st(2);
    sdAll(i) = st(3); meanRet(i) = st(4);
    sdRet(i) = st(5); minRet(i) = st(6);
    maxRet(i) = st(7);
    r = 1;
    for k = 1:4
        r = r + comp(i, k);
    end
    rating(i) = r;
    NT(i) = meanRet(i) * r;
    nReq5(i) = ceil((1.96 * sdRet(i) / ...
        (0.05 * meanRet(i)))^2);
end
NTman = 0; NTtot = 0;
for i = 1:6
    NTtot = NTtot + NT(i);
    if i ~= 3
        NTman = NTman + NT(i);
    end
end
ST = NTtot * (1 + A);
STshift = NTtot / (1 - A);
STman = NT(3) + NTman * (1 + A);
Qstd = shiftMin / ST;
obsSum = 0; obsN = 0;
for j = 1:15
    if j ~= 9
        cyc = 0;
        for i = 1:6
            cyc = cyc + X(i, j);
        end
        obsSum = obsSum + cyc;
        obsN = obsN + 1;
    end
end
obsMean = obsSum / obsN;
pieceRate = wage * ST / 60;

pr([6, 15, 4, 9, 1.65, shiftMin, wage, shiftH]);
for i = 1:6
    for j = 1:15
        flag = 0;
        if i == 4 && j == 9
            flag = 1;
        end
        pr([i, j, X(i, j), flag]);
    end
end
for i = 1:6
    pr([i, comp(i, 1), comp(i, 2), comp(i, 3), ...
        comp(i, 4), rating(i)]);
end
for i = 1:6
    cv = sdRet(i) / meanRet(i);
    prec = 100 * 1.96 * sdRet(i) / ...
        (sqrt(nRet(i)) * meanRet(i));
    pr([i, nRet(i), meanAll(i), sdAll(i), ...
        meanRet(i), sdRet(i), minRet(i), ...
        maxRet(i), cv, ...
        ceil((1.96 * sdRet(i) / (0.10 * meanRet(i)))^2), ...
        nReq5(i), ...
        ceil((1.96 * sdRet(i) / (0.03 * meanRet(i)))^2), ...
        prec, rating(i), NT(i), nReq5(i) <= nRet(i)]);
end
pr([allowComp, A]);
pr([NTman, NT(3), NTtot, A, ST, STshift, STman, ...
    60 / ST, Qstd, shiftMin / STshift, ...
    shiftMin / STman, obsMean, 100 * ST / obsMean, ...
    pieceRate]);

% Confidence interval for NT, pace correlation.
varMean = zeros(1, 6);
for i = 1:6
    varMean(i) = (rating(i) * sdRet(i))^2 / nRet(i);
end
rhos = [0, 0.3, 0.6];
halfRel0 = 0;
for ri = 1:3
    rho = rhos(ri);
    v = 0;
    for i = 1:6
        v = v + varMean(i);
    end
    for i = 1:6
        for j = i + 1:6
            if i ~= 3 && j ~= 3
                v = v + 2 * rho * rating(i) * sdRet(i) * ...
                    rating(j) * sdRet(j) / ...
                    sqrt(nRet(i) * nRet(j));
            end
        end
    end
    se = sqrt(v);
    half = 1.96 * se;
    if ri == 1
        halfRel0 = 100 * half / NTtot;
    end
    pr([rho, se, half, NTtot - half, NTtot + half, ...
        (NTtot - half) * (1 + A), ...
        (NTtot + half) * (1 + A), 100 * half / NTtot]);
end

% Analyst B.
NTBtot = 0;
for i = 1:6
    ntB = meanRet(i) * ratingB(i);
    NTBtot = NTBtot + ntB;
    pr([i, rating(i), ratingB(i), NT(i), ntB, ...
        ntB - NT(i)]);
end
analystDiffPct = 100 * (NTBtot - NTtot) / NTtot;
pr([NTBtot, NTBtot * (1 + A), ...
    shiftMin / (NTBtot * (1 + A)), analystDiffPct]);

% Rating sensitivity.
outMinus = 0; outPlus = 0;
for di = 1:9
    delta = (-100 + 25 * (di - 1)) / 1000;
    nt = NT(3);
    for i = 1:6
        if i ~= 3
            nt = nt + meanRet(i) * (rating(i) + delta);
        end
    end
    stD = nt * (1 + A);
    if di == 1
        outMinus = shiftMin / stD;
    end
    if di == 9
        outPlus = shiftMin / stD;
    end
    pr([delta, nt, stD, shiftMin / stD, ...
        100 * wage * stD / 60]);
end

% Allowance sweep.
for ai = 1:11
    a = 3 * (ai - 1) / 100;
    stA = NTtot * (1 + a);
    pr([a, stA, 60 / stA, shiftMin / stA]);
end

% Handling scenarios.
scenST = zeros(1, 6);
for sid = 1:6
    nt = 0;
    for i = 1:6
        excl = 0;
        if i == 4
            excl = 9;
        end
        if sid == 1
            m = meanRet(i);
        elseif sid == 2
            m = meanAll(i);
        elseif sid == 3
            s = sortedRow(X, i, 0);
            acc = 0;
            for k = 1:10
                acc = acc + s(k);
            end
            m = acc / 10;
        elseif sid == 4
            s = sortedRow(X, i, 0);
            acc = 0;
            for k = 6:15
                acc = acc + s(k);
            end
            m = acc / 10;
        elseif sid == 5
            s = sortedRow(X, i, excl);
            if nRet(i) == 15
                m = s(8);
            else
                m = (s(7) + s(8)) / 2;
            end
        else
            m = (meanRet(i) * nRet(i) - minRet(i) - ...
                maxRet(i)) / (nRet(i) - 2);
        end
        nt = nt + m * rating(i);
    end
    stS = nt * (1 + A);
    scenST(sid) = stS;
    pr([sid, nt, stS, shiftMin / stS, ...
        100 * (stS - ST) / ST]);
end

% Trend per element and total cycle.
for i = 1:6
    excl = 0;
    if i == 4
        excl = 9;
    end
    seq = zeros(1, 15); cnt = 0;
    for j = 1:15
        if j ~= excl
            cnt = cnt + 1;
            seq(cnt) = X(i, j);
        end
    end
    f5 = 0; l5 = 0;
    for k = 1:5
        f5 = f5 + seq(k);
        l5 = l5 + seq(cnt - 5 + k);
    end
    f5 = f5 / 5; l5 = l5 / 5;
    sl = slopeOf(X, i, excl);
    pr([i, f5, l5, 100 * (l5 - f5) / f5, sl(1), sl(2)]);
end
totSeq = zeros(1, 15); totCyc = zeros(1, 15);
cnt = 0;
for j = 1:15
    if j ~= 9
        cyc = 0;
        for i = 1:6
            cyc = cyc + X(i, j);
        end
        cnt = cnt + 1;
        totSeq(cnt) = cyc;
        totCyc(cnt) = j;
    end
end
f5 = 0; l5 = 0;
for k = 1:5
    f5 = f5 + totSeq(k);
    l5 = l5 + totSeq(cnt - 5 + k);
end
f5 = f5 / 5; l5 = l5 / 5;
slT = linFit(totCyc, totSeq, cnt);
pr([0, f5, l5, 100 * (l5 - f5) / f5, slT(1), ...
    slT(2), slT(3)]);

% Incentive table.
for ei = 1:13
    e = (60 + 10 * (ei - 1)) / 100;
    Q = e * Qstd;
    w = earn(e);
    pr([e, Q, w(1), w(2), w(3), w(4), w(5), w(6), ...
        w(2) / Q, w(3) / Q, w(4) / Q, w(5) / Q, ...
        w(6) / Q]);
end
crossE = [2, 2.5, 3];
for ci = 1:3
    w = earn(crossE(ci));
    pr([crossE(ci), w(2), w(3), w(4), w(5), w(6)]);
end
pr([160 * 0.1, 80 * 0.1, 160 / 1.2^2 * 0.1, ...
    192 * 0.1, 120 * 0.1]);
w1 = earn(1);
pr([160, w1(5), w1(5) - 160, 320]);

% Loose / tight standard.
factors = [0.85, 0.925, 1, 1.075, 1.15];
loosePiece = 0;
for fi = 1:5
    for ti = 1:2
        eTrue = 1;
        if ti == 2
            eTrue = 1.2;
        end
        eApp = factors(fi) * eTrue;
        w = earn(eApp);
        if fi == 5 && ti == 1
            loosePiece = w(2);
        end
        pr([factors(fi), eTrue, eApp, w(2), w(3), ...
            w(4), w(5), w(6)]);
    end
end

% Staffing: demand 1000 table, then best crews.
for c = 8:12
    reg = c * Qstd;
    ot = (1000 - reg) / (c * Qstd / shiftH);
    if ot < 0
        ot = 0;
    end
    cost = c * wage * shiftH + c * ot * 1.5 * wage;
    pr([c, reg, ot, ot <= 2, cost, cost / 1000]);
end
demands = [900, 1000, 1050, 1200];
bestCrew1050 = 0; bestOt1050 = 0;
for di = 1:4
    D = demands(di);
    bestCost = 1e18; bestC = 0; bestOt = 0;
    bestReg = 0;
    for c = 6:14
        reg = c * Qstd;
        ot = (D - reg) / (c * Qstd / shiftH);
        if ot < 0
            ot = 0;
        end
        if ot <= 2
            cost = c * wage * shiftH + ...
                c * ot * 1.5 * wage;
            if cost < bestCost
                bestCost = cost; bestC = c;
                bestOt = ot; bestReg = reg;
            end
        end
    end
    if di == 3
        bestCrew1050 = bestC;
        bestOt1050 = bestOt;
    end
    pr([D, bestC, bestOt, bestCost, bestCost / D, ...
        bestReg]);
end

% Method improvement payback.
reds = [0.04, 0.08, 0.12];
payback8 = 0;
for ri = 1:3
    stNew = (NT(3) + NTman * (1 - reds(ri))) * (1 + A);
    saveUnit = wage * (ST - stNew) / 60;
    annual = saveUnit * 25000;
    payback = 6000 / (annual / 12);
    if ri == 2
        payback8 = payback;
    end
    pr([reds(ri), stNew, shiftMin / stNew, saveUnit, ...
        annual, payback, 6000 / saveUnit]);
end

w18 = earn(1.8); w30 = earn(3);
pr(nReq5(4) > 15 && nReq5(5) > 15);
pr(ST > 4.79 && ST < 4.80 && Qstd > 100);
pr(abs(analystDiffPct) > halfRel0);
pr(scenST(2) > ST * 1.015);
pr(scenST(3) < ST * 0.97);
pr(abs(scenST(5) - ST) / ST < 0.002);
pr(slT(1) < -0.01 && slT(3) < -0.4);
pr(w18(4) > w18(3) && w30(4) < w30(3));
pr(abs(w1(5) - 192) < 1e-9);
pr(abs(loosePiece - 184) < 1e-9);
pr(bestCrew1050 == 10 && bestOt1050 > 0);
pr(payback8 > 36);

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end

function r = elemStats(X, i, excl)
    nAll = 15; sumAll = 0;
    for j = 1:15
        sumAll = sumAll + X(i, j);
    end
    meanA = sumAll / nAll;
    ssA = 0;
    for j = 1:15
        ssA = ssA + (X(i, j) - meanA)^2;
    end
    nR = 0; sumR = 0; mn = 1e18; mx = -1e18;
    for j = 1:15
        if j ~= excl
            nR = nR + 1;
            sumR = sumR + X(i, j);
            if X(i, j) < mn
                mn = X(i, j);
            end
            if X(i, j) > mx
                mx = X(i, j);
            end
        end
    end
    meanR = sumR / nR;
    ssR = 0;
    for j = 1:15
        if j ~= excl
            ssR = ssR + (X(i, j) - meanR)^2;
        end
    end
    r = [nR, meanA, sqrt(ssA / (nAll - 1)), meanR, ...
        sqrt(ssR / (nR - 1)), mn, mx];
end

function s = sortedRow(X, i, excl)
    s = zeros(1, 15); cnt = 0;
    for j = 1:15
        if j ~= excl
            cnt = cnt + 1;
            s(cnt) = X(i, j);
        end
    end
    for a = 1:cnt - 1
        for b = a + 1:cnt
            if s(b) < s(a)
                tmp = s(a); s(a) = s(b); s(b) = tmp;
            end
        end
    end
end

function r = slopeOf(X, i, excl)
    xs = zeros(1, 15); ys = zeros(1, 15); cnt = 0;
    for j = 1:15
        if j ~= excl
            cnt = cnt + 1;
            xs(cnt) = j;
            ys(cnt) = X(i, j);
        end
    end
    f = linFit(xs, ys, cnt);
    r = [f(1), f(2)];
end

function r = linFit(xs, ys, cnt)
    sx = 0; sy = 0; sxx = 0; sxy = 0; syy = 0;
    for k = 1:cnt
        sx = sx + xs(k); sy = sy + ys(k);
        sxx = sxx + xs(k)^2;
        sxy = sxy + xs(k) * ys(k);
        syy = syy + ys(k)^2;
    end
    den = cnt * sxx - sx^2;
    slope = (cnt * sxy - sx * sy) / den;
    inter = (sy - slope * sx) / cnt;
    corr = (cnt * sxy - sx * sy) / ...
        sqrt(den * (cnt * syy - sy^2));
    r = [slope, inter, corr];
end

function w = earn(e)
    saved = 8 * e - 8;
    if saved < 0
        saved = 0;
    end
    halsey = 160 + 0.5 * 20 * saved;
    rowan = 160;
    if e > 1
        rowan = 160 + 20 * 8 * (e - 1) / e;
    end
    gantt = 160;
    if e >= 1
        gantt = 192 * e;
    end
    bedaux = 160 + 0.75 * 20 * saved;
    w = [160, 160 * e, halsey, rowan, gantt, bedaux];
end
