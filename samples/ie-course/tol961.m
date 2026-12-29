% Statistical tolerance stack-up and
% allocation (step 961): the quality
% and manufacturing thread already
% holds SPC, acceptance sampling in
% many forms, gauge R&R (gagerandr.m)
% and process-capability material,
% and the layout thread holds QAP /
% CRAFT (qaplayout.m); none of them
% stacks component tolerances into an
% assembly, allocates tolerance grades
% across components against machining
% cost and defect cost, or prices the
% worst-case (guaranteed
% interchangeability) guarantee
% against statistical (RSS)
% tolerancing.  That absent mechanism
% is this workflow.
%
% Instance, synthetic and stated
% plainly: an axial stack of 7
% components in a gearbox (housing
% depth, bearing width, gear hub,
% spacer, shaft shoulder, retaining
% ring, cover plate).  Component i
% has nominal NOM(i), sensitivity
% SENS(i) (how much of its deviation
% reaches the assembly gap), loosest
% half-tolerance T0(i), base cost
% BASE(i) and premium scale PSCALE(i).
% Four tolerance grades are offered
% per component: grade g multiplies
% the half-tolerance by FAC(g) =
% [1 0.65 0.4 0.22] and adds premium
% PSCALE(i)*PREM(g), PREM =
% [0 4 10 22], to the unit cost.
% The process for a grade is centred
% normal with sigma_i = t_i/3, i.e.
% the grade tolerance is a +-3 sigma
% process window (Cpk = 1 against its
% own drawing tolerance).  Assembly
% deviation Y is the sensitivity-
% weighted sum of component
% deviations, so sd(Y) is the RSS
% stack sqrt(sum (SENS(i)*t_i/3)^2)
% and the worst-case stack is
% WC = sum SENS(i)*t_i.  The gap
% specification is |Y| <= T with
% T = 0.21 mm; yield is the normal
% probability of meeting it.  A
% defective assembly costs cS = 3000
% (rework, retest, delay and warranty
% expectation, synthetic), annual
% volume N = 40000.  Expected unit
% cost = component cost + cS*(1-yield).
% All 4^7 = 16384 grade combinations
% are enumerated exactly (vectorised),
% so every design below is a proven
% optimum over the grade menu, not a
% heuristic.  Ties go to the first
% combination in enumeration order
% (component 1 grade varying fastest).
%
% A 100%-inspection alternative is
% priced: inspection ci = 10 per unit
% detects det = 0.98 of defects,
% detected defects are reworked for
% cR = 1000, escapes still cost cS,
% so the effective defect cost under
% inspection is det*cR + (1-det)*cS
% = 1040 plus ci on every unit.
%
% Parts: (A) designs -- joint optimum,
% yield >= 99.9%, yield >= 99.99%,
% worst-case <= T, worst-case <= 1.5T,
% component budget <= 195, inspection
% forced, tighter spec T = 0.17;
% sensitivity pairs; (B) ladders --
% defect cost, spec, premium scale,
% uniform grade, annual precision-
% equipment fee if any grade >= 3 is
% used, inspection price; (C) rivals
% -- all loose, all tight, uniform
% grade 2, equal-tolerance allocation
% (each SENS(i)*t_i nearest T/7),
% equal-RSS allocation (nearest
% T/sqrt(7)), worst-case optimum,
% inspection optimum, chosen;
% (D) grade table and chosen
% component table with variance and
% worst-case shares; (E) assembly
% distribution percentiles, spec
% multiples, capability summary;
% (F) every single-step grade move
% from the chosen design (marginal
% analysis); (G) robustness -- sigma
% inflation, mean shift, common-cause
% correlation, uniform (non-normal)
% deviations, defect-cost and premium
% surprises, each with redesign and
% regret; (H) ten cheapest designs;
% (I) enumeration identities;
% (J) yield curve over spec width.
% Correlation and uniform cases use
% labelled variance formulas
% (equicorrelated variance; uniform
% deviation on +-t_i has variance
% t_i^2/3 = 3*(t_i/3)^2, yield then by
% normal approximation); the witness
% measures both by seeded simulation
% of the actual stack.
%
% Interpreter gap: Taraz has no
% tolerance stack-up, RSS allocation
% or grade-menu optimisation builtin,
% so the enumeration, stack statistics
% and design searches are the code
% below.
%
% Output is numbers only, in the
% order the witness consumes them.

V = zeros(1, 4000);
k = 0;

NOM = [42 18 26.5 6 35 2.5 12];
SENS = [1 1 0.8 1 0.6 1 0.5];
T0 = [0.16 0.10 0.14 0.08 0.18 0.06 0.20];
BASE = [38 24 31 9 44 5 27];
PSCALE = [2.4 0.6 1.1 0.25 2.2 0.2 1.6];
FAC = [1 0.65 0.4 0.22];
PREM = [0 4 10 22];
T = 0.21; cS = 3000; N = 40000;
ci = 10; det = 0.98; cR = 1000;
effInsp = det*cR + (1 - det)*cS;
baseSum = sum(BASE);
nC = 16384;

TOL = zeros(7, 4); COST = zeros(7, 4);
for i = 1:7
    for g = 1:4
        TOL(i, g) = T0(i)*FAC(g);
        COST(i, g) = BASE(i) + PSCALE(i)*PREM(g);
    end
end

% exact enumeration of all grade
% combinations, vectorised
idx = (0:nC - 1)';
G = zeros(nC, 7);
for j = 1:7
    G(:, j) = mod(floor(idx/(4^(j - 1))), 4) + 1;
end
COMP = zeros(nC, 1); PREMV = zeros(nC, 1);
VARV = zeros(nC, 1); SDSUMV = zeros(nC, 1);
WCV = zeros(nC, 1); NG3 = zeros(nC, 1);
for j = 1:7
    for g = 1:4
        mask = (G(:, j) == g)*1;
        COMP = COMP + mask*COST(j, g);
        PREMV = PREMV + mask*(PSCALE(j)*PREM(g));
        sg = SENS(j)*TOL(j, g)/3;
        VARV = VARV + mask*sg^2;
        SDSUMV = SDSUMV + mask*sg;
        WCV = WCV + mask*SENS(j)*TOL(j, g);
        if g >= 3
            NG3 = NG3 + mask;
        end
    end
end
ANY3 = (NG3 > 0)*1;
ENUM = [COMP PREMV VARV SDSUMV WCV ANY3 NG3];
sdAll = sqrt(VARV);
yAll = normcdf(T./sdAll) - normcdf((-T)./sdAll);
totAll = COMP + cS*(1 - yAll);

hdr = [7 4 T cS N ci det cR baseSum nC];
for j = 1:10, k = k + 1; V(k) = hdr(j); end

% ---------- (A) designs ----------
% row: [mode grades(7) comp sd yield
%       ppm WC RSS total annual insp]
% designCalc row is [grades comp sd
% yield ppm WC RSS total]
desRows = zeros(8, 17);
for mode = 1:8
    eff = cS; Tv = T; cmode = 0; bound = 0;
    ciV = 0; insp = 0;
    if mode == 2, cmode = 1; bound = 0.999; end
    if mode == 3, cmode = 1; bound = 0.9999; end
    if mode == 4, cmode = 2; bound = T; end
    if mode == 5, cmode = 2; bound = 1.5*T; end
    if mode == 6, cmode = 3; bound = 195; end
    if mode == 7
        eff = effInsp; ciV = ci; insp = 1;
    end
    if mode == 8, Tv = 0.17; end
    d = designCalc(ENUM, G, baseSum, eff, Tv, ...
                   1, 0, 0, cmode, bound, 1, ciV, 0);
    row = [mode d(1:7) d(8) d(9) d(10) d(11) ...
           d(12) d(13) d(14) d(14)*N insp];
    desRows(mode, :) = row;
    for j = 1:17, k = k + 1; V(k) = row(j); end
end
gradesCh = desRows(1, 2:8);
compCh = desRows(1, 9); sdCh = desRows(1, 10);
yCh = desRows(1, 11); wcCh = desRows(1, 13);
totCh = desRows(1, 15);
premCh = compCh - baseSum;
gradesWC = desRows(4, 2:8);
gradesInsp = desRows(7, 2:8);

% sensitivity pairs (cS, T)
% row: [cS T grades(7) comp yield total]
pairs = [800 0.21; 6000 0.21; ...
         1500 0.17; 6000 0.25];
for a = 1:4
    d = designCalc(ENUM, G, baseSum, pairs(a, 1), ...
                   pairs(a, 2), 1, 0, 0, 0, 0, 1, 0, 0);
    row = [pairs(a, 1) pairs(a, 2) d(1:7) ...
           d(8) d(10) d(14)];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end

% ---------- (B) ladders ----------
% defect-cost ladder, redesign
% row: [cS grades(7) comp yield ppm total]
cSs = [200 400 800 1600 3000 6000];
for a = 1:6
    d = designCalc(ENUM, G, baseSum, cSs(a), T, ...
                   1, 0, 0, 0, 0, 1, 0, 0);
    row = [cSs(a) d(1:7) d(8) d(10) d(11) d(14)];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end
% spec ladder, redesign
% row: [T grades(7) comp yield ppm total]
Ts = [0.15 0.18 0.21 0.24 0.27 0.30];
for a = 1:6
    d = designCalc(ENUM, G, baseSum, cS, Ts(a), ...
                   1, 0, 0, 0, 0, 1, 0, 0);
    row = [Ts(a) d(1:7) d(8) d(10) d(11) d(14)];
    for j = 1:12, k = k + 1; V(k) = row(j); end
end
% premium-scale ladder, redesign
% row: [scale grades(7) comp yield total]
scales = [0.5 0.75 1 1.5 2];
for a = 1:5
    d = designCalc(ENUM, G, baseSum, cS, T, ...
                   1, 0, 0, 0, 0, scales(a), 0, 0);
    row = [scales(a) d(1:7) d(8) d(10) d(14)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end
% uniform-grade ladder
% row: [g comp sd yield ppm WC RSS total]
for g = 1:4
    e = evalRow(TOL, COST, SENS, g*ones(1, 7), ...
                cS, T, 0);
    row = [g e];
    for j = 1:8, k = k + 1; V(k) = row(j); end
end
% annual precision-equipment fee if
% any grade >= 3 is used, redesign
% row: [fee feePerUnit grades(7) yield total]
fees = [0 4000 20000 200000];
for a = 1:4
    d = designCalc(ENUM, G, baseSum, cS, T, ...
                   1, 0, 0, 0, 0, 1, 0, fees(a)/N);
    row = [fees(a) fees(a)/N d(1:7) d(10) d(14)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end
% inspection-price ladder, inspection
% forced, redesign
% row: [ci grades(7) comp yield total]
cis = [0 3 6 10 20];
for a = 1:5
    d = designCalc(ENUM, G, baseSum, effInsp, T, ...
                   1, 0, 0, 0, 0, 1, cis(a), 0);
    row = [cis(a) d(1:7) d(8) d(10) d(14)];
    for j = 1:11, k = k + 1; V(k) = row(j); end
end

% ---------- (C) rivals ----------
% kind 1 all loose, 2 all tight,
% 3 uniform grade 2, 4 equal-tolerance
% allocation, 5 equal-RSS allocation,
% 6 worst-case optimum, 7 inspection
% optimum, 8 chosen
% row: [kind grades(7) comp sd yield
%       ppm WC total insp]
eqTol = zeros(1, 7); eqRss = zeros(1, 7);
for i = 1:7
    bestT = 1e18; bestR = 1e18;
    for g = 1:4
        effT = SENS(i)*TOL(i, g);
        dT = abs(log(effT/(T/7)));
        if dT < bestT
            bestT = dT; eqTol(i) = g;
        end
        dR = abs(log(effT/(T/sqrt(7))));
        if dR < bestR
            bestR = dR; eqRss(i) = g;
        end
    end
end
rivGrades = [ones(1, 7); 4*ones(1, 7); ...
             2*ones(1, 7); eqTol; eqRss; ...
             gradesWC; gradesInsp; gradesCh];
for kind = 1:8
    eff = cS; ciV = 0; insp = 0;
    if kind == 7
        eff = effInsp; ciV = ci; insp = 1;
    end
    e = evalRow(TOL, COST, SENS, ...
                rivGrades(kind, :), eff, T, ciV);
    row = [kind rivGrades(kind, :) e(1) e(2) ...
           e(3) e(4) e(5) e(7) insp];
    for j = 1:15, k = k + 1; V(k) = row(j); end
end

% ---------- (D) component tables ----------
% grade table
% row: [i g tol cost premium sigma
%       effTol var]
for i = 1:7
    for g = 1:4
        sg = SENS(i)*TOL(i, g)/3;
        row = [i g TOL(i, g) COST(i, g) ...
               PSCALE(i)*PREM(g) sg ...
               SENS(i)*TOL(i, g) sg^2];
        for j = 1:8, k = k + 1; V(k) = row(j); end
    end
end
% chosen component table
% row: [i nominal sens grade tol cost
%       sigma var varSharePct wcSharePct]
varCh = sdCh^2;
for i = 1:7
    g = gradesCh(i);
    sg = SENS(i)*TOL(i, g)/3;
    row = [i NOM(i) SENS(i) g TOL(i, g) ...
           COST(i, g) sg sg^2 ...
           100*sg^2/varCh ...
           100*SENS(i)*TOL(i, g)/wcCh];
    for j = 1:10, k = k + 1; V(k) = row(j); end
end

% ---------- (E) distribution ----------
% percentiles of assembly deviation
% row: [p Yp]
ps = [0.001 0.01 0.05 0.25 0.5 0.75 ...
      0.95 0.99 0.999];
for a = 1:9
    row = [ps(a) sdCh*norminv(ps(a))];
    for j = 1:2, k = k + 1; V(k) = row(j); end
end
% spec multiples at chosen design
% row: [mult spec yield ppm defectCost]
mults = [0.5 0.75 1 1.25 1.5 2];
for a = 1:6
    spec = mults(a)*T;
    y = normcdf(spec/sdCh) - normcdf(-spec/sdCh);
    row = [mults(a) spec y (1 - y)*1e6 ...
           cS*(1 - y)];
    for j = 1:5, k = k + 1; V(k) = row(j); end
end
% summary row: [sd z cpk ppm
% defectsPerYear defectCostYear
% compCostYear totalYear WC RSS WC/T]
row = [sdCh T/sdCh T/(3*sdCh) (1 - yCh)*1e6 ...
       N*(1 - yCh) N*cS*(1 - yCh) N*compCh ...
       N*totCh wcCh 3*sdCh wcCh/T];
for j = 1:11, k = k + 1; V(k) = row(j); end

% ---------- (F) single-step moves ----------
% row: [i dir newGrade feasible dComp
%       dSd dYield dDefectCost dTotal
%       newTotal]
for i = 1:7
    for dd = 1:2
        dirn = -1;
        if dd == 2, dirn = 1; end
        gNew = gradesCh(i) + dirn;
        if gNew < 1 || gNew > 4
            row = [i dirn gNew 0 0 0 0 0 0 totCh];
        else
            gr = gradesCh;
            gr(i) = gNew;
            e = evalRow(TOL, COST, SENS, gr, ...
                        cS, T, 0);
            row = [i dirn gNew 1 e(1) - compCh ...
                   e(2) - sdCh e(3) - yCh ...
                   cS*((1 - e(3)) - (1 - yCh)) ...
                   e(7) - totCh e(7)];
        end
        for j = 1:10, k = k + 1; V(k) = row(j); end
    end
end

% ---------- (G) robustness ----------
% case 1 as designed, 2 sigma x1.25,
% 3 mean shift +0.05, 4 correlation
% rho = 0.3, 5 uniform deviations
% (variance x3, normal-approx yield),
% 6 defect cost actually 6000,
% 7 premiums actually x1.5
% row: [case yieldAct ppmAct totalAct
%       totalRedesign regret
%       gradesRedesign(7)]
for cs = 1:7
    eff = cS; vf = 1; rho = 0; mu = 0;
    premScale = 1; compAdd = 0;
    if cs == 2, vf = 1.5625; end
    if cs == 3, mu = 0.05; end
    if cs == 4, rho = 0.3; end
    if cs == 5, vf = 3; end
    if cs == 6, eff = 6000; end
    if cs == 7
        premScale = 1.5; compAdd = 0.5*premCh;
    end
    e = evalScen(TOL, COST, SENS, gradesCh, ...
                 eff, T, vf, rho, mu, compAdd);
    d = designCalc(ENUM, G, baseSum, eff, T, ...
                   vf, rho, mu, 0, 0, premScale, ...
                   0, 0);
    row = [cs e(3) (1 - e(3))*1e6 e(4) d(14) ...
           e(4) - d(14) d(1:7)];
    for j = 1:13, k = k + 1; V(k) = row(j); end
end

% ---------- (H) ten cheapest ----------
% row: [rank grades(7) comp sd yield
%       ppm WC total gapToBest]
totWork = totAll;
bestTot = min(totAll);
secondGap = 0;
for r = 1:10
    [v, ix] = min(totWork);
    if r == 2, secondGap = v - bestTot; end
    row = [r G(ix, :) COMP(ix) sdAll(ix) ...
           yAll(ix) (1 - yAll(ix))*1e6 ...
           WCV(ix) v v - bestTot];
    for j = 1:15, k = k + 1; V(k) = row(j); end
    totWork(ix) = 1e18;
end

% ---------- (I) identities ----------
% row: [nCombos feasYield999
% feasYield9999 feasWC feasWC15
% within1pct within01pct secondGap
% baseSum compChosen defectPerUnit
% totalChosen annualChosen WCchosen
% RSSchosen sdChosen yieldChosen
% ppmChosen]
row = [nC sum((yAll >= 0.999)*1) ...
       sum((yAll >= 0.9999)*1) ...
       sum((WCV <= T)*1) ...
       sum((WCV <= 1.5*T)*1) ...
       sum((totAll <= 1.01*bestTot)*1) ...
       sum((totAll <= 1.001*bestTot)*1) ...
       secondGap baseSum compCh ...
       cS*(1 - yCh) totCh totCh*N wcCh ...
       3*sdCh sdCh yCh (1 - yCh)*1e6];
for j = 1:18, k = k + 1; V(k) = row(j); end
% extremes row: [minComp maxYield
% minWC maxWC minSd maxSd minTotal
% maxTotal]
row = [min(COMP) max(yAll) min(WCV) ...
       max(WCV) min(sdAll) max(sdAll) ...
       min(totAll) max(totAll)];
for j = 1:8, k = k + 1; V(k) = row(j); end

% ---------- (J) yield curve ----------
% row: [spec yield ppm total]
for a = 0:8
    spec = 0.10 + 0.02*a;
    y = normcdf(spec/sdCh) - normcdf(-spec/sdCh);
    row = [spec y (1 - y)*1e6 ...
           compCh + cS*(1 - y)];
    for j = 1:4, k = k + 1; V(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V(j)); end

function d = designCalc(ENUM, G, baseSum, eff, ...
                        Tv, vf, rho, mu, cmode, ...
                        bound, premScale, ciV, ...
                        feeUnit)
    % exact optimum over all 16384
    % grade combinations; cmode 1 yield
    % >= bound, 2 WC <= bound, 3 comp
    % <= bound; d = [grades comp sd
    % yield ppm WC RSS total]
    comp = baseSum + premScale*ENUM(:, 2);
    varS = vf*((1 - rho)*ENUM(:, 3) ...
           + rho*(ENUM(:, 4).*ENUM(:, 4)));
    sdS = sqrt(varS);
    y = normcdf((Tv - mu)./sdS) ...
        - normcdf((-Tv - mu)./sdS);
    total = comp + ciV + eff*(1 - y) ...
            + feeUnit*ENUM(:, 6);
    viol = zeros(length(total), 1);
    if cmode == 1
        viol = (y < bound)*1;
    elseif cmode == 2
        viol = (ENUM(:, 5) > bound)*1;
    elseif cmode == 3
        viol = (comp > bound)*1;
    end
    [best, ix] = min(total + 1e12*viol);
    d = [G(ix, :) comp(ix) sdS(ix) y(ix) ...
         (1 - y(ix))*1e6 ENUM(ix, 5) ...
         3*sdS(ix) total(ix)];
end

function e = evalRow(TOL, COST, SENS, grades, ...
                     eff, Tv, ciV)
    % e = [comp sd yield ppm WC RSS total]
    comp = 0; var = 0; wc = 0;
    for i = 1:7
        g = grades(i);
        comp = comp + COST(i, g);
        sg = SENS(i)*TOL(i, g)/3;
        var = var + sg^2;
        wc = wc + SENS(i)*TOL(i, g);
    end
    sd = sqrt(var);
    y = normcdf(Tv/sd) - normcdf(-Tv/sd);
    e = [comp sd y (1 - y)*1e6 wc 3*sd ...
         comp + ciV + eff*(1 - y)];
end

function e = evalScen(TOL, COST, SENS, grades, ...
                      eff, Tv, vf, rho, mu, ...
                      compAdd)
    % e = [comp sd yield total] under a
    % robustness scenario
    comp = compAdd; var = 0; sdsum = 0;
    for i = 1:7
        g = grades(i);
        comp = comp + COST(i, g);
        sg = SENS(i)*TOL(i, g)/3;
        var = var + sg^2;
        sdsum = sdsum + sg;
    end
    sd = sqrt(vf*((1 - rho)*var + rho*sdsum^2));
    y = normcdf((Tv - mu)/sd) ...
        - normcdf((-Tv - mu)/sd);
    e = [comp sd y comp + eff*(1 - y)];
end
