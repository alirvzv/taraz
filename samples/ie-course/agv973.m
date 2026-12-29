% AGV system design (step 973): the
% materials-handling thread already
% holds warehouse slotting, ASRS,
% order picking, cross-docking and
% hoist scheduling, and an AGV appears
% only as the subject of a design
% FMEA (fmea.m); none of them asks
% the system-design question -- how
% many vehicles, of what class, on
% what guidepath, under what dispatch
% rule and charging strategy, meet
% the move demand at least whole-life
% cost.  That absent mechanism is
% this workflow.
%
% Method, textbook: the Egbelu and
% Tanchoco fleet-size estimation as
% presented in Tompkins et al.,
% Facilities Planning.  Expected
% loaded travel comes from the flow
% matrix and the guidepath distance
% matrix; expected empty travel
% depends on the dispatch rule
% (random assignment from the drop-off
% and pickup distributions, return to
% home stands, or nearest idle vehicle
% with an exact order-statistic
% expectation over the drop-off
% distribution).  Cycle time is
% loaded plus empty travel inflated
% by a congestion (blocking) factor
% 1 + beta*(N-1), beta by guidepath
% and dispatch rule, plus load and
% unload time.  Fleet utilisation is
% rho = Lambda*Tcycle/(3600*N*A*E)
% with A availability (reliability
% times charging availability) and
% E = 0.88 system efficiency, the
% Tompkins factors.  Mean waiting
% time for a vehicle is the Erlang-C
% (M/M/c) approximation with c = N
% servers.  End-of-shift charging
% availability is battery-limited:
% usable battery over shift energy
% per vehicle, capped at one.
%
% Instance, synthetic and stated
% plainly: eight stations on a
% 120 m by 60 m rectangular loop,
% perimeter 360 m, station positions
% along the loop in the table below;
% flow matrix F in moves per hour,
% total Lambda = 77 moves/h, two
% 8-hour shifts, 250 days a year.
% Service targets: utilisation at
% most 0.85 and mean waiting time at
% most 180 s.  Design menu,
% enumerated exactly: N = 2..10
% vehicles, four vehicle classes
% (speed 0.8/1.1/1.5/2.0 m/s), three
% guidepaths (unidirectional loop,
% bidirectional loop, unidirectional
% loop plus a shortcut chord between
% stations 3 and 7, distances by
% Floyd-Warshall), three dispatch
% rules (random, home-stand return
% to stations 1/4/6, nearest idle),
% three charging strategies
% (opportunity, battery swap,
% end-of-shift).  972 designs, so
% every design below is a proven
% optimum over the menu, not a
% heuristic.  Ties go to the first
% design in enumeration order
% (N outermost, charging innermost).
%
% Costs, synthetic coefficients
% stated in the tables below: vehicle
% capital and maintenance by class,
% supervision per vehicle-year,
% guidepath capital per metre and
% aisle floor area at rent 60 per
% m2-year, dispatch software and home
% stands, chargers or swap station,
% energy from vehicle-kilometres plus
% standby, and production-delay cost
% from mean waiting time at 12 per
% move-hour.  Horizon 12 years at 7%
% discount.  NPV is capital plus
% annuity times annual cost.
%
% Labelled approximations, measured
% by the witness: the congestion
% factor 1 + beta*(N-1) with beta a
% planning coefficient by guidepath
% and dispatch rule; nearest-idle
% empty travel with an assumed idle
% pool of ceil(0.35*N) vehicles whose
% locations follow the drop-off
% distribution; Erlang-C waiting with
% exponential service, while real
% cycle times are far less variable;
% home-return vehicles unavailable
% while returning, charged to the
% cycle time; end-of-shift charging
% availability as a simple energy
% ratio.  The witness simulates the
% unidirectional loop with
% car-following (minimum gap, no
% overtaking) under home-return,
% nearest-idle and random dispatch,
% and a saturated-backlog run for
% gross capacity.
%
% Parts: (A) designs -- least NPV
% meeting both targets, least capital
% meeting both, least waiting under
% a 900k capital budget, most
% capacity under a 3.2M NPV budget,
% least NPV with delay value zero,
% strict targets (rho <= 0.60,
% waiting <= 15 s), one-vehicle-out
% resilience (rho <= 0.75 with a
% vehicle down), redesign at 25% more
% demand; sensitivity pairs; (B)
% ladders -- demand scale, delay
% value, capital scale, utilisation
% cap, waiting cap; (C) rivals --
% Egbelu-formula fleet with random
% dispatch, least capital, best
% bidirectional, best shortcut, best
% random dispatch, best battery swap,
% best end-of-shift, chosen; (D)
% vehicle, guidepath, dispatch,
% charging, station and flow tables;
% (E) chosen summary with cost
% breakdown, cycle decomposition,
% capacity, one-vehicle-out, energy,
% Erlang-C tail, cashflow, demand
% grid and the Egbelu rule row; (F)
% single-dimension toggles from the
% chosen design; (G) robustness --
% demand +20%, demand -30%, delay
% value x3, capital +40%, congestion
% x2.5, load time +30%, rent and
% electricity doubled, each with
% redesign and regret; (H) ten best
% feasible designs; (I) enumeration
% identities; (J) capital-budget
% curve for most capacity.
%
% Interpreter gap: Taraz has no AGV,
% fleet-sizing, guidepath or
% dispatch builtin, so the Egbelu-
% Tanchoco model, the design
% enumeration and the searches are
% the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

Spos = [0 38 82 120 168 205 252 308];
Xpos = [0 38 82 120 120 95 48 0];
Ypos = [0 0 0 0 48 60 60 52];
PER = 360;
F = [0 9 0 3 0 0 0 0; ...
     0 0 8 0 2 0 0 0; ...
     1 0 0 7 0 3 0 0; ...
     1.5 0 0 0 7 0 2 0; ...
     0 1 0 0 0 6 0 3; ...
     0 1.5 0 0 0 0 6 0; ...
     2 0 0 1 0 0 0 8; ...
     4 0 1 0 0 0 0 0];
% F(i,j): moves per hour station i to j
Lam = sum(sum(F));
pPick = sum(F, 2)/Lam;
qDrop = sum(F, 1)/Lam;
chord = sqrt((Xpos(3) - Xpos(7))^2 ...
           + (Ypos(3) - Ypos(7))^2);

VEH = [0.8 1.1 1.5 2.0; ...
       42000 58000 82000 118000; ...
       5200 6800 9200 13400; ...
       70 55 45 38; ...
       0.35 0.45 0.58 0.80; ...
       10 15 20 28; ...
       0.15 0.20 0.28 0.40];
% VEH rows: speed m/s, capital,
% maintenance/yr, load+unload s,
% kWh per vehicle-km, battery kWh,
% standby kW
GUI = [360 360 360 + chord; ...
       380 500 430; ...
       1.4 2.0 1.7; ...
       0.014 0.034 0.020];
% GUI rows: guidepath length m,
% capital per m, aisle width m,
% congestion beta; columns:
% unidirectional, bidirectional,
% loop plus shortcut
DMULT = [1.15 0.70 1.00];
% dispatch congestion multipliers:
% random, home return, nearest idle
VDELAY = 12; RENT = 60; ELEC = 0.22;
DISC = 0.07; HOR = 12;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
PAR0 = [1 VDELAY RENT 1 ELEC 1 1];
% PAR: demand scale, delay value,
% rent, capital scale, electricity
% price, congestion scale, load scale

% guidepath distance matrices
D1 = zeros(8, 8); D2 = zeros(8, 8);
D3 = zeros(8, 8);
for i = 1:8
  for j = 1:8
    ds = mod(Spos(j) - Spos(i), PER);
    D1(i, j) = ds;
    D2(i, j) = min(ds, PER - ds);
    D3(i, j) = ds;
  end
end
D3(3, 7) = min(D3(3, 7), chord);
D3(7, 3) = min(D3(7, 3), chord);
for kk = 1:8
  for i = 1:8
    for j = 1:8
      if D3(i, kk) + D3(kk, j) < D3(i, j)
        D3(i, j) = D3(i, kk) + D3(kk, j);
      end
    end
  end
end

% expected loaded / empty distances
DL = zeros(1, 3); DErand = zeros(1, 3);
DEhome = zeros(1, 3);
DEnear = zeros(3, 4);
homes = [1 4 6];
for g = 1:3
  if g == 1, D = D1; end
  if g == 2, D = D2; end
  if g == 3, D = D3; end
  DL(g) = sum(sum(F.*D))/Lam;
  DErand(g) = sum(sum((qDrop'*pPick').*D));
  ret = 0; dsp = 0;
  for b = 1:8
    ret = ret + qDrop(b) ...
        * min([D(b, homes(1)) ...
               D(b, homes(2)) ...
               D(b, homes(3))]);
    dsp = dsp + pPick(b) ...
        * min([D(homes(1), b) ...
               D(homes(2), b) ...
               D(homes(3), b)]);
  end
  DEhome(g) = ret + dsp;
  for kk = 1:4
    DEnear(g, kk) = nearDist(D, qDrop, ...
                             pPick, kk);
  end
end

% exact enumeration of the menu
% MET columns: N ci g di ki dL dE
% travel0 load congCoef emove
% capexBase maint sup area kwhkm
% standbyKwh dispAnn chgAnn usable
% distSum guideCapex vehCapexTot
% chgCapex dispCapex
MET = zeros(972, 25);
r = 0;
for N = 2:10
  for ci = 1:4
    for g = 1:3
      for di = 1:3
        for ki = 1:3
          r = r + 1;
          dL = DL(g);
          if di == 1, dE = DErand(g); end
          if di == 2, dE = DEhome(g); end
          if di == 3
            kIdle = -floor(-0.35*N);
            dE = DEnear(g, kIdle);
          end
          distSum = dL + dE;
          dispCapex = 0; dispAnn = 0;
          if di == 2
            dispCapex = 18000; dispAnn = 600;
          end
          if di == 3
            dispCapex = 35000 + 2500*N;
            dispAnn = 4200;
          end
          if ki == 1
            nChg = floor((N + 2)/3);
            chgCapex = nChg*14000;
            chgAnn = nChg*900;
          elseif ki == 2
            chgCapex = 95000 + 6500*N;
            chgAnn = 6000 + 1100*N;
          else
            chgCapex = 4500*N;
            chgAnn = 350*N;
          end
          guideCapex = GUI(1, g)*GUI(2, g);
          vehCapexTot = N*VEH(2, ci);
          capexBase = vehCapexTot ...
              + guideCapex + dispCapex ...
              + chgCapex;
          MET(r, :) = [N ci g di ki dL dE ...
              distSum/VEH(1, ci) ...
              VEH(4, ci) ...
              GUI(4, g)*DMULT(di) ...
              distSum/1000*VEH(5, ci) ...
              capexBase N*VEH(3, ci) ...
              N*11000 GUI(1, g)*GUI(3, g) ...
              VEH(5, ci) ...
              N*VEH(7, ci)*16*250 ...
              dispAnn chgAnn ...
              0.8*VEH(6, ci) distSum ...
              guideCapex vehCapexTot ...
              chgCapex dispCapex];
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, PAR0, Lam, ANN);
feas0 = (SC0(:, 1) <= 0.85) ...
      .* (SC0(:, 2) <= 180);
hdr = [8 PER Lam nDes sum(feas0) ANN ...
       HOR DISC 0.85 180 Lam*16*250 ...
       VDELAY RENT chord];
for j = 1:14, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj rhoMax wqMax capexMax
% npvMax rhoN1Max gReq diReq kiReq]
% obj 1 min NPV, 2 min capital,
% 3 min waiting, 4 max capacity
% req 0 any, else index
% row: [mode N ci g di ki dL dE
% tcyc rho wq cap capex NPV A]
desRows = zeros(8, 15);
for mode = 1:8
  PAR = PAR0;
  CON = [1 0.85 180 1e18 1e18 1e18 0 0 0];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON(1) = 3; CON(4) = 900000;
  end
  if mode == 4
    CON = [4 9 99999 1e18 3200000 ...
           1e18 0 0 0];
  end
  if mode == 5, PAR(2) = 0; end
  if mode == 6, CON(2) = 0.60; CON(3) = 15; end
  if mode == 7, CON(6) = 0.75; end
  if mode == 8, PAR(1) = 1.25; end
  d = searchCalc(MET, PAR, CON, Lam, ANN);
  row = [mode d];
  desRows(mode, :) = row;
  for j = 1:15, k = k + 1; V_(k) = row(j); end
end
desCh = desRows(1, 2:6);
idxCh = findDesign(MET, desCh);
capexCh = desRows(1, 13);
npvCh = desRows(1, 14);
rhoCh = desRows(1, 10);
wqCh = desRows(1, 11);

% sensitivity pairs (demand, delay)
% row: [dscale vdelay N ci g di ki
% capex NPV rho wq]
pairs = [0.85 20; 1.15 5; 1.3 20; 0.7 5];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1); PAR(2) = pairs(a, 2);
  CON = [1 0.85 180 1e18 1e18 1e18 0 0 0];
  d = searchCalc(MET, PAR, CON, Lam, ANN);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:5) d(12) d(13) d(9) d(10)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value N ci g di ki capex NPV
% rho wq]
ladD = [0.7 0.85 1 1.15 1.3];
for a = 1:5
  PAR = PAR0; PAR(1) = ladD(a);
  CON = [1 0.85 180 1e18 1e18 1e18 0 0 0];
  d = searchCalc(MET, PAR, CON, Lam, ANN);
  row = [ladD(a) d(1:5) d(12) d(13) ...
         d(9) d(10)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladV = [0 5 12 30 80];
for a = 1:5
  PAR = PAR0; PAR(2) = ladV(a);
  CON = [1 0.85 180 1e18 1e18 1e18 0 0 0];
  d = searchCalc(MET, PAR, CON, Lam, ANN);
  row = [ladV(a) d(1:5) d(12) d(13) ...
         d(9) d(10)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladK = [0.6 0.8 1 1.4 2];
for a = 1:5
  PAR = PAR0; PAR(4) = ladK(a);
  CON = [1 0.85 180 1e18 1e18 1e18 0 0 0];
  d = searchCalc(MET, PAR, CON, Lam, ANN);
  row = [ladK(a) d(1:5) d(12) d(13) ...
         d(9) d(10)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladR = [0.60 0.65 0.70 0.75 0.85];
for a = 1:5
  CON = [1 ladR(a) 180 1e18 1e18 1e18 ...
         0 0 0];
  d = searchCalc(MET, PAR0, CON, Lam, ANN);
  row = [ladR(a) d(1:5) d(12) d(13) ...
         d(9) d(10)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladW = [15 25 40 70 180];
for a = 1:5
  CON = [1 0.85 ladW(a) 1e18 1e18 1e18 ...
         0 0 0];
  d = searchCalc(MET, PAR0, CON, Lam, ANN);
  row = [ladW(a) d(1:5) d(12) d(13) ...
         d(9) d(10)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end

% ---------- (C) rivals ----------
% Egbelu rule: fleet from the random-
% dispatch cycle time of vehicle
% class 2 on the unidirectional loop,
% no congestion inflation, target
% utilisation 0.85
T0rule = (DL(1) + DErand(1))/VEH(1, 2) ...
       + VEH(4, 2);
Arule = 0.96*0.97;
ratioRule = Lam*T0rule ...
          / (3600*Arule*0.88*0.85);
Nrule = -floor(-ratioRule);
% kind 1 Egbelu rule, 2 least capital,
% 3 best bidirectional, 4 best
% shortcut, 5 best random dispatch,
% 6 best battery swap, 7 best
% end-of-shift, 8 chosen
% row: [kind design row]
rivDes = zeros(8, 5);
rivDes(1, :) = [Nrule 2 1 1 1];
rivDes(2, :) = desRows(2, 2:6);
CON = [1 0.85 180 1e18 1e18 1e18 2 0 0];
d = searchCalc(MET, PAR0, CON, Lam, ANN);
rivDes(3, :) = d(1:5);
CON = [1 0.85 180 1e18 1e18 1e18 3 0 0];
d = searchCalc(MET, PAR0, CON, Lam, ANN);
rivDes(4, :) = d(1:5);
CON = [1 0.85 180 1e18 1e18 1e18 0 1 0];
d = searchCalc(MET, PAR0, CON, Lam, ANN);
rivDes(5, :) = d(1:5);
CON = [1 0.85 180 1e18 1e18 1e18 0 0 2];
d = searchCalc(MET, PAR0, CON, Lam, ANN);
rivDes(6, :) = d(1:5);
CON = [1 0.85 180 1e18 1e18 1e18 0 0 3];
d = searchCalc(MET, PAR0, CON, Lam, ANN);
rivDes(7, :) = d(1:5);
rivDes(8, :) = desCh;
for kind = 1:8
  ix = findDesign(MET, rivDes(kind, :));
  d = rowOf(MET, SC0, ix);
  row = [kind d];
  for j = 1:15, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% vehicle row: [ci speed capital
% maintenance loadTime kwhPerKm
% battery standby]
for ci = 1:4
  row = [ci VEH(1, ci) VEH(2, ci) ...
         VEH(3, ci) VEH(4, ci) ...
         VEH(5, ci) VEH(6, ci) ...
         VEH(7, ci)];
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end
% guidepath row: [g length costPerM
% aisle beta dL dErand dEhome
% dEnearK2]
for g = 1:3
  row = [g GUI(1, g) GUI(2, g) ...
         GUI(3, g) GUI(4, g) DL(g) ...
         DErand(g) DEhome(g) ...
         DEnear(g, 2)];
  for j = 1:9, k = k + 1; V_(k) = row(j); end
end
% dispatch row: [di congestionMult
% capexFixed capexPerVehicle annual]
dispTab = [1 1.15 0 0 0; ...
           2 0.70 18000 0 600; ...
           3 1.00 35000 2500 4200];
for di = 1:3
  row = dispTab(di, :);
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% charging row: [ki achgConst
% capexAtN6 annualAtN6]; end-of-shift
% achgConst is the cap 1, the actual
% value is battery-limited
chgTab = [1 0.97 28000 1800; ...
          2 0.995 134000 12600; ...
          3 1 27000 2100];
for ki = 1:3
  row = chgTab(ki, :);
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% station row: [i s x y pickupProb
% dropProb flowOut flowIn]
for i = 1:8
  row = [i Spos(i) Xpos(i) Ypos(i) ...
         pPick(i) qDrop(i) ...
         sum(F(i, :)) sum(F(:, i))];
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end
% flow matrix rows
for i = 1:8
  row = F(i, :);
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end

% ---------- (E) chosen summary ----------
mCh = MET(idxCh, :);
annualCh = SC0(idxCh, 5);
movesYr = Lam*16*250;
vehkm = movesYr*mCh(21)/1000;
kwhVar = vehkm*mCh(16);
kwhTot = kwhVar + mCh(17);
energyC = kwhTot*ELEC;
rentC = mCh(15)*RENT;
delayC = movesYr*wqCh/3600*VDELAY;
% summary row: [N ci g di ki dL dE
% tcyc rho wq cap capex annual NPV
% A achg]
row = [desCh mCh(6) mCh(7) ...
       SC0(idxCh, 7) rhoCh wqCh ...
       SC0(idxCh, 3) capexCh annualCh ...
       npvCh SC0(idxCh, 8) ...
       SC0(idxCh, 12)];
for j = 1:16, k = k + 1; V_(k) = row(j); end
% annual breakdown row: [maint sup
% rent energy delay dispAnn chgAnn
% annual]
row = [mCh(13) mCh(14) rentC energyC ...
       delayC mCh(18) mCh(19) annualCh];
for j = 1:8, k = k + 1; V_(k) = row(j); end
% NPV breakdown row: [capex maintNPV
% supNPV rentNPV energyNPV delayNPV
% otherNPV NPV]
row = [capexCh ANN*mCh(13) ANN*mCh(14) ...
       ANN*rentC ANN*energyC ...
       ANN*delayC ...
       ANN*(mCh(18) + mCh(19)) npvCh];
for j = 1:8, k = k + 1; V_(k) = row(j); end
% cycle row: [dL dE travel0 congFactor
% travelCongested loadTime tcyc]
congCh = SC0(idxCh, 13);
row = [mCh(6) mCh(7) mCh(8) congCh ...
       mCh(8)*congCh mCh(9) ...
       SC0(idxCh, 7)];
for j = 1:7, k = k + 1; V_(k) = row(j); end
% capacity row: [Lambda cap rho
% capMinusLambda wq responseApprox]
respCh = wqCh + mCh(7)/VEH(1, desCh(2)) ...
         * congCh;
row = [Lam SC0(idxCh, 3) rhoCh ...
       SC0(idxCh, 3) - Lam wqCh respCh];
for j = 1:6, k = k + 1; V_(k) = row(j); end
% one-vehicle-out row: [rho1 wq1 cap1]
row = [SC0(idxCh, 9) SC0(idxCh, 10) ...
       SC0(idxCh, 11)];
for j = 1:3, k = k + 1; V_(k) = row(j); end
% energy row: [vehkm kwhVar kwhStandby
% kwhTotal energyCost emove
% eshiftPerVehicle usableBattery achg]
eshiftCh = Lam*16/desCh(1)*mCh(11);
row = [vehkm kwhVar mCh(17) kwhTot ...
       energyC mCh(11) eshiftCh ...
       mCh(20) SC0(idxCh, 12)];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% Erlang-C row: [offeredLoad C
% P(wait>60) P(wait>180) wqP50 wqP90
% wqP99]; tail P(Wq>t) =
% C*exp(-(c*mu-Lambda)*t), t in hours
aCh = SC0(idxCh, 15);
cCh = SC0(idxCh, 14);
muCh = 3600*SC0(idxCh, 8)*0.88 ...
       / SC0(idxCh, 7);
drain = desCh(1)*muCh - Lam;
pw60 = cCh*exp(-drain*60/3600);
pw180 = cCh*exp(-drain*180/3600);
ps = [0.5 0.9 0.99];
wqPct = [0 0 0];
for a = 1:3
  if cCh > 1 - ps(a)
    wqPct(a) = -log((1 - ps(a))/cCh) ...
               / drain*3600;
  end
end
row = [aCh cCh pw60 pw180 wqPct];
for j = 1:7, k = k + 1; V_(k) = row(j); end
% cashflow row: [year cf discCf cum]
cum = 0;
for yr = 0:12
  cf = annualCh;
  if yr == 0, cf = capexCh; end
  disc = cf/((1 + DISC)^yr);
  cum = cum + disc;
  row = [yr cf disc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% demand grid row: [dscale rho wq NPV]
% for the chosen design
gridD = [0.8 1 1.1 1.2 1.3];
for a = 1:5
  PAR = PAR0; PAR(1) = gridD(a);
  SCg = scenCalc(MET, PAR, Lam, ANN);
  row = [gridD(a) SCg(idxCh, 1) ...
         SCg(idxCh, 2) SCg(idxCh, 6)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% Egbelu rule row: [T0 A E ratio Nrule]
row = [T0rule Arule 0.88 ratioRule Nrule];
for j = 1:5, k = k + 1; V_(k) = row(j); end

% ---------- (F) single toggles ----------
% 1 N-1, 2 N+1, 3 N+2, 4 class+1,
% 5 class-1, 6 guidepath bidirectional,
% 7 guidepath shortcut, 8 dispatch
% random, 9 dispatch nearest,
% 10 charging swap, 11 charging
% end-of-shift, 12 N-1 with class+1
% row: [id valid feasible dCapex dNPV
% dRho dWq newNPV]
for tid = 1:12
  des = desCh;
  if tid == 1, des(1) = des(1) - 1; end
  if tid == 2, des(1) = des(1) + 1; end
  if tid == 3, des(1) = des(1) + 2; end
  if tid == 4, des(2) = des(2) + 1; end
  if tid == 5, des(2) = des(2) - 1; end
  if tid == 6, des(3) = 2; end
  if tid == 7, des(3) = 3; end
  if tid == 8, des(4) = 1; end
  if tid == 9, des(4) = 3; end
  if tid == 10, des(5) = 2; end
  if tid == 11, des(5) = 3; end
  if tid == 12
    des(1) = des(1) - 1; des(2) = des(2) + 1;
  end
  valid = 1;
  if des(1) < 2 || des(1) > 10, valid = 0; end
  if des(2) < 1 || des(2) > 4, valid = 0; end
  if valid == 0
    row = [tid 0 0 0 0 0 0 npvCh];
  else
    ix = findDesign(MET, des);
    d = rowOf(MET, SC0, ix);
    svc = 0;
    if d(9) <= 0.85 && d(10) <= 180
      svc = 1;
    end
    row = [tid 1 svc d(12) - capexCh ...
           d(13) - npvCh d(9) - rhoCh ...
           d(10) - wqCh d(13)];
  end
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness ----------
% case 1 as designed, 2 demand +20%,
% 3 demand -30%, 4 delay value x3,
% 5 capital +40%, 6 congestion x2.5,
% 7 load time +30%, 8 rent and
% electricity doubled
% row: [case npvChosen rhoChosen
% wqChosen npvRedesign regret
% N ci g di ki rhoRed wqRed]
for cs = 1:8
  PAR = PAR0;
  if cs == 2, PAR(1) = 1.2; end
  if cs == 3, PAR(1) = 0.7; end
  if cs == 4, PAR(2) = 36; end
  if cs == 5, PAR(4) = 1.4; end
  if cs == 6, PAR(6) = 2.5; end
  if cs == 7, PAR(7) = 1.3; end
  if cs == 8
    PAR(3) = 120; PAR(5) = 0.44;
  end
  SCs = scenCalc(MET, PAR, Lam, ANN);
  CON = [1 0.85 180 1e18 1e18 1e18 0 0 0];
  d = searchCalc(MET, PAR, CON, Lam, ANN);
  row = [cs SCs(idxCh, 6) SCs(idxCh, 1) ...
         SCs(idxCh, 2) d(13) ...
         SCs(idxCh, 6) - d(13) d(1:5) ...
         d(9) d(10)];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) ten best feasible --
% row: [rank N ci g di ki capex NPV
% gap rho wq]
npvWork = SC0(:, 6) + 1e15*(1 - feas0);
secondGap = 0;
for rk = 1:10
  [v, ix] = min(npvWork);
  if rk == 2, secondGap = v - npvCh; end
  d = rowOf(MET, SC0, ix);
  row = [rk d(1:5) d(12) d(13) ...
         d(13) - npvCh d(9) d(10)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
  npvWork(ix) = 1e18;
end

% ---------- (I) identities ----------
% row: [nDesigns nFeas within1pct
% within5pct secondGap capexCh NPVch
% rhoCh wqCh]
feasNpv = SC0(feas0 == 1, 6);
row = [nDes sum(feas0) ...
       sum((feasNpv <= 1.01*npvCh)*1) ...
       sum((feasNpv <= 1.05*npvCh)*1) ...
       secondGap capexCh npvCh rhoCh ...
       wqCh];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% extremes row: [minNPVfeas
% maxNPVfeas minRhoFeas minWqFeas
% minCapexFeas maxCapAll minRhoAll]
row = [min(feasNpv) max(feasNpv) ...
       min(SC0(feas0 == 1, 1)) ...
       min(SC0(feas0 == 1, 2)) ...
       min(SC0(feas0 == 1, 4)) ...
       max(SC0(:, 3)) min(SC0(:, 1))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -------
% most capacity under a capital
% budget, no service targets
% row: [budget N ci g di ki capex NPV
% rho wq cap]
buds = [500000 650000 800000 950000 ...
        1100000 1400000];
for a = 1:6
  CON = [4 9 99999 buds(a) 1e18 1e18 ...
         0 0 0];
  d = searchCalc(MET, PAR0, CON, Lam, ANN);
  row = [buds(a) d(1:5) d(12) d(13) ...
         d(9) d(10) d(11)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function e = nearDist(D, qDrop, pPick, kk)
    % expected distance from the nearest
    % of kk idle vehicles located by the
    % drop-off distribution, averaged
    % over the pickup distribution
    e = 0;
    for i = 1:8
      dists = D(:, i);
      for a = 1:7
        for b = 1:8 - a
          if dists(b) > dists(b + 1)
            tmp = dists(b);
            dists(b) = dists(b + 1);
            dists(b + 1) = tmp;
          end
        end
      end
      uniq = zeros(1, 8);
      m = 0;
      for a = 1:8
        if a == 1 || dists(a) ~= dists(a - 1)
          m = m + 1;
          uniq(m) = dists(a);
        end
      end
      prev = 0; ei = 0;
      for t = 1:m
        v = uniq(t);
        probGe = 0;
        for a = 1:8
          if D(a, i) >= v
            probGe = probGe + qDrop(a);
          end
        end
        ei = ei + (v - prev)*probGe^kk;
        prev = v;
      end
      e = e + pPick(i)*ei;
    end
end

function SC = scenCalc(MET, PAR, Lam, ANN)
    % scenario metrics for every design
    % columns: rho wq cap capexScaled
    % annual NPV tcyc A rhoN1 wqN1
    % capN1 achg congFactor erlangC
    % offeredLoad
    dscale = PAR(1); vdelay = PAR(2);
    rent = PAR(3); kscale = PAR(4);
    elec = PAR(5); betaScale = PAR(6);
    loadScale = PAR(7);
    lam = Lam*dscale;
    N = MET(:, 1); ki = MET(:, 5);
    cong = 1 + betaScale*MET(:, 10) ...
           .*(N - 1);
    tcyc = MET(:, 8).*cong ...
         + MET(:, 9)*loadScale;
    eshift = lam*16./N.*MET(:, 11);
    achgEos = MET(:, 20)./eshift;
    achgEos = achgEos.*(achgEos <= 1) ...
            + 1*(achgEos > 1);
    achg = 0.97*(ki == 1)*1 ...
         + 0.995*(ki == 2)*1 ...
         + achgEos.*(ki == 3);
    A = 0.96*achg;
    rho = lam*tcyc./(3600*N.*A*0.88);
    cap = lam./rho;
    aLoad = lam*tcyc./(3600*A*0.88);
    mu = 3600*A*0.88./tcyc;
    erl = erlangCalc(N, aLoad, mu, lam);
    wq = erl(:, 1);
    % one vehicle out
    N1 = N - 1;
    cong1 = 1 + betaScale*MET(:, 10) ...
            .*(N - 2);
    tcyc1 = MET(:, 8).*cong1 ...
          + MET(:, 9)*loadScale;
    eshift1 = lam*16./N1.*MET(:, 11);
    achgEos1 = MET(:, 20)./eshift1;
    achgEos1 = achgEos1.*(achgEos1 <= 1) ...
             + 1*(achgEos1 > 1);
    achg1 = 0.97*(ki == 1)*1 ...
          + 0.995*(ki == 2)*1 ...
          + achgEos1.*(ki == 3);
    A1 = 0.96*achg1;
    rho1 = lam*tcyc1./(3600*N1.*A1*0.88);
    cap1 = lam./rho1;
    a1 = lam*tcyc1./(3600*A1*0.88);
    mu1 = 3600*A1*0.88./tcyc1;
    erl1 = erlangCalc(N1, a1, mu1, lam);
    wq1 = erl1(:, 1);
    movesYr = lam*16*250;
    capexS = kscale*MET(:, 12);
    annual = MET(:, 13) + MET(:, 14) ...
        + MET(:, 15)*rent ...
        + (movesYr*MET(:, 21)/1000 ...
           .*MET(:, 16) + MET(:, 17)) ...
          * elec ...
        + movesYr*wq/3600*vdelay ...
        + MET(:, 18) + MET(:, 19);
    NPV = capexS + ANN*annual;
    SC = [rho wq cap capexS annual NPV ...
          tcyc A rho1 wq1 cap1 achg cong ...
          erl(:, 2) aLoad];
end

function out = erlangCalc(cVec, aVec, ...
                           muVec, lam)
    % Erlang-C mean waiting seconds and
    % delay probability, offered load
    % capped at 0.999*c and waiting
    % capped at 7200 s
    aa = aVec - (aVec - 0.999*cVec) ...
         .*((aVec > 0.999*cVec)*1);
    b = aVec*0 + 1;
    for kk = 1:10
      nb = aa.*b./(kk + aa.*b);
      upd = (kk <= cVec)*1;
      b = b.*(1 - upd) + nb.*upd;
    end
    rhoA = aa./cVec;
    C = b./(1 - rhoA.*(1 - b));
    lamEff = lam*aa./aVec;
    wq = C./(cVec.*muVec - lamEff)*3600;
    wq = wq.*(wq <= 7200) ...
       + 7200*(wq > 7200);
    out = [wq C];
end

function d = searchCalc(MET, PAR, CON, ...
                        Lam, ANN)
    % exact optimum over the menu under
    % the constraint row CON; returns
    % the 14-column design row
    SC = scenCalc(MET, PAR, Lam, ANN);
    viol = (SC(:, 1) > CON(2))*1 ...
         + (SC(:, 2) > CON(3))*1 ...
         + (SC(:, 4) > CON(4))*1 ...
         + (SC(:, 6) > CON(5))*1 ...
         + (SC(:, 9) > CON(6))*1;
    if CON(7) > 0
      viol = viol + (MET(:, 3) ~= CON(7))*1;
    end
    if CON(8) > 0
      viol = viol + (MET(:, 4) ~= CON(8))*1;
    end
    if CON(9) > 0
      viol = viol + (MET(:, 5) ~= CON(9))*1;
    end
    if CON(1) == 1
      score = -SC(:, 6);
    elseif CON(1) == 2
      score = -SC(:, 4);
    elseif CON(1) == 3
      score = -SC(:, 2);
    else
      score = SC(:, 3);
    end
    [v, ix] = max(score ...
                  - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [N ci g di ki dL dE tcyc rho
    % wq cap capex NPV A]
    d = [MET(ix, 1:5) MET(ix, 6) ...
         MET(ix, 7) SC(ix, 7) SC(ix, 1) ...
         SC(ix, 2) SC(ix, 3) SC(ix, 4) ...
         SC(ix, 6) SC(ix, 8)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:972
      if MET(r, 1) == des(1) ...
         && MET(r, 2) == des(2) ...
         && MET(r, 3) == des(3) ...
         && MET(r, 4) == des(4) ...
         && MET(r, 5) == des(5)
        ix = r;
        break;
      end
    end
end
