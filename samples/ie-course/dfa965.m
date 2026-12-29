% Design for assembly (DFA) redesign
% portfolio (step 965): the quality
% and manufacturing thread already
% holds SPC, acceptance sampling,
% gauge R&R, process capability and
% tolerance stack-up (tol961.m), and
% the layout thread holds QAP / CRAFT
% (qaplayout.m); none of them asks
% the Boothroyd-Dewhurst question --
% how many parts must exist at all,
% what the assembly efficiency
% 3*Nmin/T is, and which redesign
% actions (part elimination,
% snap-fits, integration, error
% proofing) are worth their tooling
% once part cost, labour, defect and
% service consequences are priced.
% That absent mechanism is this
% workflow.
%
% Instance, synthetic and stated
% plainly: a benchtop air compressor
% with 24 parts (housing halves,
% motor, pump head, tank, manifold,
% cover, fan, harness, fasteners and
% fittings).  Part i has handling
% time PART_H(i) and insertion time
% PART_I(i) in seconds (synthetic,
% not Boothroyd-Dewhurst table
% values) and a flag PART_MIN(i) for
% the theoretical-minimum-part test
% (moves relative to neighbours, or
% must be a different material, or
% must be separate for assembly /
% service).  Baseline assembly time
% T0 = 158.3 s, Nmin = 8, so DFA
% efficiency = 3*Nmin/T0 = 15.16%.
% Fourteen redesign actions are on
% the menu; action i has tooling
% cost K(i) (one time), assembly
% time saving DT(i) s, unit part-
% cost saving DP(i) (negative when
% an integrated part costs more than
% the parts it replaces), defect-
% probability reduction DD(i),
% added expected service cost DS(i)
% per unit (integration makes repair
% dearer) and parts eliminated
% DN(i).  Actions: 1 snap-fit housing
% halves, 2 self-locating ribs,
% 3 integrated manifold, 4 bayonet
% cover, 5 combined motor mount,
% 6 poka-yoke keyed connector,
% 7 manifold quick couplings
% (requires 3), 8 captive fasteners,
% 9 ultrasonic-welded cover
% (conflicts 4), 10 standard bearing,
% 11 integrated fan shroud (requires
% 5), 12 kitting tray, 13 keyed
% wiring harness (conflicts 6),
% 14 sealed pump module.  Five pair
% interactions break additivity:
% overlaps 1-2 (-2.5 s), 5-11 (-2 s)
% and 1-4 (-1.5 s) double-count the
% same handling seconds, 3-7 share
% tooling (-4000) and add 0.06 unit
% saving, 10-12 add 0.0004 defect
% reduction.  Economics: volume
% V = 30000/yr, fully loaded labour
% w = 26/hr, defect cost cDef = 75,
% baseline defect probability
% p0 = 0.018, horizon H = 5 yr,
% discount r = 10%.  Unit saving
% u = DP + w*DT/3600 + cDef*DD - DS
% over the selected set (interaction
% adjusted); NPV = -K + A*V*u with
% annuity factor A = (1-(1+r)^-H)/r.
% All 2^14 = 16384 action subsets
% are enumerated exactly
% (vectorised), 5184 of them
% feasible under the prerequisite
% and conflict rules, so every
% design below is a proven optimum
% over the menu, not a heuristic.
% Ties go to the first subset in
% enumeration order (action 1
% varying fastest).
%
% Labelled approximations, measured
% by the witness: assembly-time
% spread from independent per-part
% CV = 0.22 with baseline part times
% scaled by Tch/T0 (normal-approx
% percentiles); Wright 90% learning
% curve normalised so unit time at
% cumulative 30000 equals Tch,
% average time by integral
% approximation; NPV under lognormal
% volume (CV = 0.35) by linear
% propagation and normal-approx
% P(NPV < 0).
%
% Parts: (A) designs -- max NPV,
% tooling budget <= 90000, payback
% <= 1.5 yr, efficiency >= 28%,
% parts <= 11, no service penalty,
% min time with NPV >= 0, low-volume
% (V = 12000) redesign; sensitivity
% pairs; (B) ladders -- volume,
% labour rate, tooling scale, defect
% cost, discount rate; (C) rivals --
% do nothing, maximal first-choice
% set, greedy by standalone NPV/K,
% greedy by time saving and greedy
% cheapest-first under the 90000
% budget, budget optimum, no-service
% optimum, chosen; (D) part table,
% action table, interaction table;
% (E) chosen summary with IRR,
% cashflow, time percentiles,
% learning curve, volume uncertainty;
% (F) every single-action toggle
% from the chosen set; (G) robustness
% -- volume -40%, labour -30%,
% tooling +50%, saving realisation
% 70%, service cost x3, defect cost
% halved, discount 18%, each with
% redesign and regret; (H) ten best
% portfolios; (I) enumeration
% identities; (J) budget curve.
%
% Interpreter gap: Taraz has no DFA
% efficiency, minimum-part or
% redesign-portfolio builtin, so the
% enumeration, portfolio economics
% and design searches are the code
% below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

PART_H = [4.2 3.6 2.8 5.1 3.2 2.4 1.8 1.8 ...
          1.8 1.8 2.1 2.1 2.6 1.5 1.5 3.9 ...
          2.9 2.2 1.6 1.6 4.6 3.4 2.7 1.9];
PART_I = [6.8 5.4 4.6 7.9 4.8 3.6 2.7 2.7 ...
          2.7 2.7 3.1 3.1 3.9 2.2 2.2 5.6 ...
          4.3 3.3 2.4 2.4 6.9 5.1 4.0 2.8];
PART_MIN = [1 1 1 1 1 0 0 0 0 0 0 0 ...
            0 0 0 1 0 0 0 0 1 1 0 0];
T0 = sum(PART_H + PART_I);
N0 = 24; Nmin = sum(PART_MIN);
eff0 = 3*Nmin/T0;

KK = [22000 9000 38000 14000 16000 7000 ...
      24000 5000 20000 6000 22000 4000 ...
      11000 42000];
DTa = [9 6 12 7 5 4.5 8 3.5 10 5 7 2.5 6 11];
DPa = [0.35 0.10 0.45 0.05 0.30 0.02 0.25 ...
       0.08 0.30 0.55 0.20 0.00 0.12 0.55];
DDa = [0.0010 0.0006 0.0012 0.0005 0.0003 ...
       0.0014 0.0007 0.0004 0.0006 0.0002 ...
       0.0009 0.0003 0.0018 0.0005];
DSa = [0 0 0.28 0 0.06 0 0.12 0 0.18 0 ...
       0.10 0 0.02 0.30];
DNa = [2 1 3 1 1 0 1 0 2 0 1 0 1 2];
ACT = [KK; DTa; DPa; DDa; DSa; DNa];
INTA = [1 3 5 10 1];
INTB = [2 7 11 12 4];
INTDT = [-2.5 0 -2 0 -1.5];
INTDP = [0 0.06 0 0 0];
INTDD = [0 0 0 0.0004 0];
INTDS = [0 0 0 0 0];
INTK = [0 -4000 0 0 0];
INT = [INTA; INTB; INTDT; INTDP; INTDD; ...
       INTDS; INTK];

Vol = 30000; w = 26; cDef = 75;
r = 0.10; H = 5; p0 = 0.018;
Aann = (1 - (1 + r)^(-H))/r;
nC = 16384;

% exact enumeration of all subsets,
% vectorised; action 1 fastest
idx = (0:nC - 1)';
X = zeros(nC, 14);
for j = 1:14
    X(:, j) = mod(floor(idx/(2^(j - 1))), 2);
end
KT = X*KK'; DTT = X*DTa'; DPT = X*DPa';
DDT = X*DDa'; DST = X*DSa'; DNT = X*DNa';
for q = 1:5
    m = X(:, INTA(q)).*X(:, INTB(q));
    KT = KT + m*INTK(q);
    DTT = DTT + m*INTDT(q);
    DPT = DPT + m*INTDP(q);
    DDT = DDT + m*INTDD(q);
    DST = DST + m*INTDS(q);
end
viol0 = X(:, 7).*(1 - X(:, 3)) ...
      + X(:, 11).*(1 - X(:, 5)) ...
      + X(:, 4).*X(:, 9) ...
      + X(:, 6).*X(:, 13);
FEAS = (viol0 == 0)*1;
ENUM = [KT DTT DPT DDT DST DNT FEAS];
uAll = DPT + w*DTT/3600 + cDef*DDT - DST;
npvAll = -KT + Aann*Vol*uAll;

hdr = [N0 Nmin T0 eff0 14 Vol w cDef r H p0 ...
       nC sum(FEAS) Aann];
for j = 1:14, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% row: [mode x(14) K T eff parts u
%       annual NPV payback p]
desRows = zeros(8, 24);
for mode = 1:8
    Vv = Vol; cmode = 0; bound = 0; obj = 1;
    if mode == 2, cmode = 1; bound = 90000; end
    if mode == 3, cmode = 2; bound = 1.5; end
    if mode == 4, cmode = 3; bound = 0.28; end
    if mode == 5, cmode = 4; bound = 11; end
    if mode == 6, cmode = 5; end
    if mode == 7, cmode = 6; obj = 2; end
    if mode == 8, Vv = 12000; end
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vv, w, cDef, r, H, 1, 1, 1, ...
                   cmode, bound, obj);
    row = [mode d];
    desRows(mode, :) = row;
    for j = 1:24, k = k + 1; V_(k) = row(j); end
end
xCh = desRows(1, 2:15);
Kch = desRows(1, 16); Tch = desRows(1, 17);
effCh = desRows(1, 18); partsCh = desRows(1, 19);
uCh = desRows(1, 20); annCh = desRows(1, 21);
npvCh = desRows(1, 22); pbCh = desRows(1, 23);
pCh = desRows(1, 24);
xBud = desRows(2, 2:15);
xNoServ = desRows(6, 2:15);

% sensitivity pairs (V, w)
% row: [V w x(14) K eff NPV]
pairs = [15000 26; 50000 18; 30000 40; 12000 16];
for a = 1:4
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   pairs(a, 1), pairs(a, 2), ...
                   cDef, r, H, 1, 1, 1, 0, 0, 1);
    row = [pairs(a, 1) pairs(a, 2) d(1:14) ...
           d(15) d(17) d(21)];
    for j = 1:19, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value x(14) K NPV]
ladV = [8000 15000 30000 50000 80000];
for a = 1:5
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   ladV(a), w, cDef, r, H, ...
                   1, 1, 1, 0, 0, 1);
    row = [ladV(a) d(1:14) d(15) d(21)];
    for j = 1:17, k = k + 1; V_(k) = row(j); end
end
ladW = [12 18 26 36 48];
for a = 1:5
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vol, ladW(a), cDef, r, H, ...
                   1, 1, 1, 0, 0, 1);
    row = [ladW(a) d(1:14) d(15) d(21)];
    for j = 1:17, k = k + 1; V_(k) = row(j); end
end
ladK = [0.5 0.75 1 1.5 2];
for a = 1:5
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vol, w, cDef, r, H, ...
                   ladK(a), 1, 1, 0, 0, 1);
    row = [ladK(a) d(1:14) d(15) d(21)];
    for j = 1:17, k = k + 1; V_(k) = row(j); end
end
ladC = [0 40 75 150 300];
for a = 1:5
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vol, w, ladC(a), r, H, ...
                   1, 1, 1, 0, 0, 1);
    row = [ladC(a) d(1:14) d(15) d(21)];
    for j = 1:17, k = k + 1; V_(k) = row(j); end
end
ladR = [0.04 0.08 0.10 0.16 0.22];
for a = 1:5
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vol, w, cDef, ladR(a), H, ...
                   1, 1, 1, 0, 0, 1);
    row = [ladR(a) d(1:14) d(15) d(21)];
    for j = 1:17, k = k + 1; V_(k) = row(j); end
end

% ---------- (C) rivals ----------
% kind 1 do nothing, 2 maximal
% first-choice, 3 greedy NPV/K under
% budget, 4 greedy time saving under
% budget, 5 greedy cheapest under
% budget, 6 budget optimum,
% 7 no-service optimum, 8 chosen
% row: [kind x(14) K T eff parts u
%       NPV payback]
rivX = zeros(8, 14);
rivX(2, :) = [1 1 1 1 1 0 1 1 0 1 1 1 1 1];
rivX(3, :) = greedyCalc(1, 90000, ACT, INT, ...
                        T0, Nmin, N0, p0, Vol, ...
                        w, cDef, r, H);
rivX(4, :) = greedyCalc(2, 90000, ACT, INT, ...
                        T0, Nmin, N0, p0, Vol, ...
                        w, cDef, r, H);
rivX(5, :) = greedyCalc(3, 90000, ACT, INT, ...
                        T0, Nmin, N0, p0, Vol, ...
                        w, cDef, r, H);
rivX(6, :) = xBud;
rivX(7, :) = xNoServ;
rivX(8, :) = xCh;
for kind = 1:8
    e = evalSet(rivX(kind, :), ACT, INT, T0, ...
                Nmin, N0, p0, Vol, w, cDef, ...
                r, H, 1, 1, 1);
    row = [kind rivX(kind, :) e(1) e(9) e(10) ...
           e(11) e(7) e(8) e(12)];
    for j = 1:22, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% part table
% row: [i handling insertion total
%       minFlag sharePct]
for i = 1:24
    tot = PART_H(i) + PART_I(i);
    row = [i PART_H(i) PART_I(i) tot ...
           PART_MIN(i) 100*tot/T0];
    for j = 1:6, k = k + 1; V_(k) = row(j); end
end
% action table, standalone economics
% row: [i K dt dp dd ds dn u annual
%       npvAlone payback]
for i = 1:14
    xi = zeros(1, 14); xi(i) = 1;
    e = evalSet(xi, ACT, INT, T0, Nmin, N0, p0, ...
                Vol, w, cDef, r, H, 1, 1, 1);
    row = [i KK(i) DTa(i) DPa(i) DDa(i) DSa(i) ...
           DNa(i) e(7) Vol*e(7) e(8) e(12)];
    for j = 1:11, k = k + 1; V_(k) = row(j); end
end
% interaction table
% row: [a b ddt ddp ddd dds dK]
for q = 1:5
    row = [INTA(q) INTB(q) INTDT(q) INTDP(q) ...
           INTDD(q) INTDS(q) INTK(q)];
    for j = 1:7, k = k + 1; V_(k) = row(j); end
end

% ---------- (E) chosen summary ----------
% IRR by bisection on -K + ann*A(rr,H)
lo = 0; hi = 3;
for it = 1:80
    mid = (lo + hi)/2;
    Am = (1 - (1 + mid)^(-H))/mid;
    if -Kch + annCh*Am > 0
        lo = mid;
    else
        hi = mid;
    end
end
irrCh = (lo + hi)/2;
% time-spread approximation: per-part
% CV 0.22, baseline times scaled
scaleT = Tch/T0;
sdTime = 0.22*scaleT*sqrt(sum((PART_H ...
         + PART_I).^2));
% summary row: [T eff parts K u annual
% NPV payback IRR p defectsPerYear
% defectCostPerYear sdTime]
row = [Tch effCh partsCh Kch uCh annCh npvCh ...
       pbCh irrCh pCh Vol*pCh Vol*pCh*cDef ...
       sdTime];
for j = 1:13, k = k + 1; V_(k) = row(j); end
% cashflow row: [year cf discCf cumDisc]
cum = 0;
for yr = 0:5
    cf = annCh;
    if yr == 0, cf = -Kch; end
    disc = cf/((1 + r)^yr);
    cum = cum + disc;
    row = [yr cf disc cum];
    for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% time percentile row: [p Tapprox]
ps = [0.01 0.05 0.25 0.5 0.75 0.95 0.99];
for a = 1:7
    row = [ps(a) Tch + sdTime*norminv(ps(a))];
    for j = 1:2, k = k + 1; V_(k) = row(j); end
end
% learning row: [N avgTimeApprox
% unitTimeAtN], Wright 90%
bL = log(0.9)/log(2);
t1 = Tch*(30000^(-bL));
Ns = [1000 5000 15000 30000 60000 150000];
for a = 1:6
    Nn = Ns(a);
    avgA = t1*(Nn^(bL + 1) - 1)/((bL + 1)*Nn);
    row = [Nn avgA t1*Nn^bL];
    for j = 1:3, k = k + 1; V_(k) = row(j); end
end
% volume-uncertainty row: [cvV npvMean
% npvSd pNegNormalApprox]
cvV = 0.35;
npvSd = Aann*uCh*cvV*Vol;
row = [cvV npvCh npvSd normcdf(-npvCh/npvSd)];
for j = 1:4, k = k + 1; V_(k) = row(j); end

% ---------- (F) single toggles ----------
% row: [i inChosen feasible dK dT
%       dEff dNPV newNPV]
for i = 1:14
    cand = xCh;
    cand(i) = 1 - cand(i);
    e = evalSet(cand, ACT, INT, T0, Nmin, N0, ...
                p0, Vol, w, cDef, r, H, 1, 1, 1);
    if e(14) == 0
        row = [i xCh(i) 0 0 0 0 0 npvCh];
    else
        row = [i xCh(i) 1 e(1) - Kch ...
               e(9) - Tch e(10) - effCh ...
               e(8) - npvCh e(8)];
    end
    for j = 1:8, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness ----------
% case 1 as designed, 2 volume -40%,
% 3 labour -30%, 4 tooling +50%,
% 5 realisation 70%, 6 service x3,
% 7 defect cost halved, 8 discount 18%
% row: [case npvChosenAct npvRedesign
%       regret xRedesign(14)]
for cs = 1:8
    Vv = Vol; wv = w; cv = cDef; rv = r;
    ksv = 1; realv = 1; servv = 1;
    if cs == 2, Vv = 18000; end
    if cs == 3, wv = 18.2; end
    if cs == 4, ksv = 1.5; end
    if cs == 5, realv = 0.7; end
    if cs == 6, servv = 3; end
    if cs == 7, cv = 37.5; end
    if cs == 8, rv = 0.18; end
    e = evalSet(xCh, ACT, INT, T0, Nmin, N0, p0, ...
                Vv, wv, cv, rv, H, ksv, realv, ...
                servv);
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vv, wv, cv, rv, H, ksv, ...
                   realv, servv, 0, 0, 1);
    row = [cs e(8) d(21) d(21) - e(8) d(1:14)];
    for j = 1:18, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) ten best ----------
% row: [rank x(14) K NPV gap]
npvWork = npvAll - 1e12*(1 - FEAS);
bestNpv = max(npvWork);
secondGap = 0;
for rk = 1:10
    [v, ix] = max(npvWork);
    if rk == 2, secondGap = bestNpv - v; end
    row = [rk X(ix, :) KT(ix) v bestNpv - v];
    for j = 1:18, k = k + 1; V_(k) = row(j); end
    npvWork(ix) = -1e18;
end

% ---------- (I) identities ----------
% row: [nCombos feasCount npvPosCount
% within1pct within5pct secondGap Kch
% NPVch Tch effCh partsCh pCh annCh
% pbCh]
feasNpv = npvAll(FEAS == 1);
row = [nC sum(FEAS) sum((feasNpv > 0)*1) ...
       sum((feasNpv >= 0.99*bestNpv)*1) ...
       sum((feasNpv >= 0.95*bestNpv)*1) ...
       secondGap Kch npvCh Tch effCh partsCh ...
       pCh annCh pbCh];
for j = 1:14, k = k + 1; V_(k) = row(j); end
% extremes row: [maxNPV minNPVFeas
% maxEffFeas minTFeas maxDTFeas
% maxUFeas feasBudget90 feasEff28]
TAll = T0 - DTT;
effAll = 3*Nmin./TAll;
row = [bestNpv min(feasNpv) ...
       max(effAll(FEAS == 1)) ...
       min(TAll(FEAS == 1)) ...
       max(DTT(FEAS == 1)) ...
       max(uAll(FEAS == 1)) ...
       sum(((KT <= 90000).*(FEAS == 1))*1) ...
       sum(((effAll >= 0.28).*(FEAS == 1))*1)];
for j = 1:8, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve ----------
% row: [budget x(14) Kused NPV eff]
buds = [0 30000 60000 90000 120000 150000 ...
        200000];
for a = 1:7
    d = designCalc(ENUM, X, T0, Nmin, N0, p0, ...
                   Vol, w, cDef, r, H, 1, 1, 1, ...
                   1, buds(a), 1);
    row = [buds(a) d(1:14) d(15) d(21) d(17)];
    for j = 1:18, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function d = designCalc(ENUM, X, T0, Nmin, ...
                        N0, p0, Vol, w, cDef, ...
                        r, H, kscale, real, ...
                        serv, cmode, bound, obj)
    % exact optimum over all 16384
    % subsets; cmode 1 K <= bound,
    % 2 payback <= bound, 3 eff >=
    % bound, 4 parts <= bound, 5 no
    % service penalty, 6 NPV >= 0;
    % obj 1 max NPV, 2 max time saving;
    % d = [x(14) K T eff parts u annual
    % NPV payback p]
    KT = ENUM(:, 1); DTT = ENUM(:, 2);
    DPT = ENUM(:, 3); DDT = ENUM(:, 4);
    DST = ENUM(:, 5); DNT = ENUM(:, 6);
    FEAS = ENUM(:, 7);
    Aann = (1 - (1 + r)^(-H))/r;
    u = DPT + w*real*DTT/3600 ...
        + cDef*real*DDT - serv*DST;
    npv = -kscale*KT + Aann*Vol*u;
    T = T0 - DTT;
    eff = 3*Nmin./T;
    parts = N0 - DNT;
    viol = (FEAS == 0)*1;
    if cmode == 1
        viol = viol + (KT > bound)*1;
    elseif cmode == 2
        viol = viol + (KT > bound*Vol*u)*1;
    elseif cmode == 3
        viol = viol + (eff < bound)*1;
    elseif cmode == 4
        viol = viol + (parts > bound)*1;
    elseif cmode == 5
        viol = viol + (DST > 0)*1;
    elseif cmode == 6
        viol = viol + (npv < 0)*1;
    end
    score = npv;
    if obj == 2, score = DTT; end
    [best, ix] = max(score - 1e12*(viol > 0)*1);
    pb = -1;
    if u(ix) > 0, pb = KT(ix)/(Vol*u(ix)); end
    d = [X(ix, :) KT(ix) T(ix) eff(ix) ...
         parts(ix) u(ix) Vol*u(ix) npv(ix) ...
         pb p0 - DDT(ix)];
end

function e = evalSet(x, ACT, INT, T0, Nmin, ...
                     N0, p0, Vol, w, cDef, r, ...
                     H, kscale, real, serv)
    % e = [K DT DP DD DS DN u NPV T eff
    % parts payback p feasible]
    K = sum(x.*ACT(1, :));
    DT = sum(x.*ACT(2, :));
    DP = sum(x.*ACT(3, :));
    DD = sum(x.*ACT(4, :));
    DS = sum(x.*ACT(5, :));
    DN = sum(x.*ACT(6, :));
    for q = 1:5
        if x(INT(1, q)) == 1 && x(INT(2, q)) == 1
            DT = DT + INT(3, q);
            DP = DP + INT(4, q);
            DD = DD + INT(5, q);
            DS = DS + INT(6, q);
            K = K + INT(7, q);
        end
    end
    feas = 1;
    if x(7) == 1 && x(3) == 0, feas = 0; end
    if x(11) == 1 && x(5) == 0, feas = 0; end
    if x(4) == 1 && x(9) == 1, feas = 0; end
    if x(6) == 1 && x(13) == 1, feas = 0; end
    Aann = (1 - (1 + r)^(-H))/r;
    u = DP + w*real*DT/3600 ...
        + cDef*real*DD - serv*DS;
    npv = -kscale*K + Aann*Vol*u;
    T = T0 - DT;
    pb = -1;
    if u > 0, pb = K/(Vol*u); end
    e = [K DT DP DD DS DN u npv T 3*Nmin/T ...
         N0 - DN pb p0 - DD feas];
end

function x = greedyCalc(keyType, budget, ACT, ...
                        INT, T0, Nmin, N0, p0, ...
                        Vol, w, cDef, r, H)
    % greedy addition under a tooling
    % budget; keyType 1 standalone
    % NPV/K, 2 time saving, 3 cheapest
    % tooling; ties to smallest index;
    % only feasible additions that fit
    % the budget are considered
    keys = zeros(1, 14);
    for i = 1:14
        xi = zeros(1, 14); xi(i) = 1;
        e = evalSet(xi, ACT, INT, T0, Nmin, N0, ...
                    p0, Vol, w, cDef, r, H, ...
                    1, 1, 1);
        if keyType == 1
            keys(i) = e(8)/ACT(1, i);
        elseif keyType == 2
            keys(i) = ACT(2, i);
        else
            keys(i) = -ACT(1, i);
        end
    end
    x = zeros(1, 14);
    for step = 1:14
        bestKey = -1e18; bestI = 0;
        for i = 1:14
            if x(i) == 0
                cand = x; cand(i) = 1;
                e = evalSet(cand, ACT, INT, T0, ...
                            Nmin, N0, p0, Vol, w, ...
                            cDef, r, H, 1, 1, 1);
                if e(14) == 1 && e(1) <= budget ...
                        && keys(i) > bestKey
                    bestKey = keys(i);
                    bestI = i;
                end
            end
        end
        if bestI == 0, break; end
        x(bestI) = 1;
    end
end
