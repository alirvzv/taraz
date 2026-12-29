% Belt conveyor system design
% (step 977): the materials-handling
% thread already holds warehouse
% slotting, ASRS, order picking,
% cross-docking, hoist scheduling
% and AGV system design (agv973.m),
% and a conveyor appears only in
% passing inside other workflows;
% none of them asks the conveyor
% design question -- what belt
% width, belt speed, idler spacing,
% drive arrangement and belt class
% carry a stated bulk demand up a
% stated lift at least whole-life
% cost, with capacity headroom,
% belt tension, sag, idler load and
% motor size all proven.  That
% absent mechanism is this workflow.
% The other candidate topics were
% already built: line balancing
% (linebalance.m), warehouse
% slotting and COI (slotting.m),
% QAP layout (qaplayout.m) and
% preventive maintenance
% (prevmaint.m).
%
% Method, textbook: belt conveyor
% design as in CEMA, Belt Conveyors
% for Bulk Materials, and the DIN
% 22101 resistance method as
% presented in Tompkins et al.,
% Facilities Planning.  Loaded
% cross-section from three-roll
% troughing geometry (trough angle
% 35 deg, surcharge angle 20 deg,
% loaded belt width 0.9*B - 0.05,
% the CEMA edge distance) with an
% incline reduction factor; nominal
% capacity Qcap = 3600*A*v*rho.
% Resistance by DIN 22101:
% main resistance
% F_H = f*L*g*(mR + (2*mB + mL)*cos)
% with friction factor f = 0.022,
% slope resistance F_S = mL*g*H,
% secondary resistance from skirt
% and cleaners plus loading
% acceleration; effective tension
% Te is their sum and shaft power
% P = Te*v.  Maximum belt tension
% from the Euler capstan relation
% T1 = Te*e^(mu*alpha)/(e^(mu*alpha)
% - 1) with mu = 0.28 for a dusty
% lagged pulley; belt class checked
% at breaking strength over the
% CEMA safety factor (6.7 fabric,
% 5.0 steel cord).  Sag checked at
% 2% of idler spacing, idler load
% against a rating table, motor the
% next standard size above
% P/eta*1.15.  Expected spillage
% from a normal feed-rate loss
% function E[(X - Qcap)+] with feed
% CV 0.16, of which a labelled
% buffer fraction 0.05 actually
% spills, the rest being absorbed
% by the surge bin and feed gate.
%
% Instance, synthetic and stated
% plainly: crushed limestone,
% demand 850 t/h, bulk density
% 1.6 t/m3, lump 180 mm, conveyor
% length 260 m, lift 14 m, 4800
% operating hours a year.  Design
% menu, enumerated exactly: six
% belt widths 0.65..1.6 m, six belt
% speeds 1.6..5.0 m/s (standard
% series), four carry idler
% spacings 0.9..1.8 m, three drive
% arrangements (single head pulley
% 190 deg wrap, dual head pulleys
% 380 deg, head-and-tail 340 deg),
% four belt classes (EP400, EP630,
% ST1000, ST1600).  1728 designs,
% so every design below is a proven
% optimum over the menu, not a
% heuristic.  Physical feasibility,
% always imposed: tension
% utilisation at most 1, slack-side
% tension at least the sag minimum,
% idler load at most rating, speed
% at most the width table limit,
% motor at most 400 kW.  Service
% targets: fill ratio at most 0.92
% and expected spillage at most
% 9000 t/yr.  Ties go to the first
% design in enumeration order
% (width outermost, belt class
% innermost).
%
% Costs, synthetic coefficients
% stated in the tables below: belt
% per metre by width and class,
% idler sets by width, structure
% per metre by width, drive capital
% fixed plus per motor kW, fixed
% installation; annual energy,
% maintenance at 2% of capital,
% idler-failure downtime at 900
% per hour, spillage cleanup at 20
% per tonne, inspection labour, and
% a wear charge rising with speed
% and idler spacing and falling
% with width.  Belt replacement at
% a life that falls with speed and
% with tension utilisation above
% 0.55, discounted inside the
% horizon.  Horizon 15 years at 7%
% discount.  NPV is capital plus
% annuity times annual cost plus
% replacement NPV.
%
% Labelled approximations, measured
% by the witness: the geometric
% cross-section in place of the
% CEMA capacity tables; the incline
% factor 1 - 0.9*tan(delta); a
% single friction factor f for the
% whole conveyor; normal feed rate
% with buffer fraction 0.05 for
% spillage; belt life and wear
% laws; idler failures as an
% expectation.  The witness
% simulates stochastic feed with a
% finite surge bin and motor
% overload, and prices the friction
% factor at a cold, misaligned
% value.
%
% Parts: (A) designs -- least NPV
% meeting both targets, least
% capital, least spillage under a
% 700k capital budget, most
% capacity under a 2.2M NPV budget,
% least NPV with spillage cost
% zero, strict targets (fill at
% most 0.65, spillage at most
% 20 t/yr), high-friction-proof
% redesign (f = 0.032), redesign
% at 25% more demand; sensitivity
% pairs; (B) ladders -- demand
% scale, spillage cost, capital
% scale, fill cap, friction
% factor; (C) rivals -- textbook
% rule-of-thumb design, least
% capital, best dual drive, best
% head-and-tail, best steel-cord
% belt, best narrow belt, best
% fast belt, chosen; (D) width,
% speed, spacing, drive, class and
% instance tables; (E) chosen
% summary with cost breakdown,
% capacity and spillage, tension
% and power, energy, cashflow,
% demand grid and the rule row;
% (F) single-dimension toggles from
% the chosen design; (G) robustness
% -- demand +20%, demand -30%,
% spillage cost x3, capital +40%,
% friction f = 0.034, electricity
% doubled, feed CV 0.24, belt life
% x0.6, each with redesign and
% regret; (H) ten best feasible
% designs; (I) enumeration
% identities; (J) capital-budget
% curve for most capacity.
%
% Interpreter gap: Taraz has no
% conveyor, belt-capacity, DIN
% resistance or capstan builtin, so
% the CEMA/DIN model, the design
% enumeration and the searches are
% the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

BW = [0.65 0.8 1.0 1.2 1.4 1.6];
VS = [1.6 2.0 2.5 3.15 4.0 5.0];
SPC = [0.9 1.2 1.5 1.8];
VMAX = [2.5 3.15 4.0 4.0 5.0 5.0];
Q0 = 850; RHO = 1.6; L = 260; H = 14;
DEL = atan2(H, L); G = 9.81;
HOURS = 4800; DISC = 0.07; HOR = 15;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
% belt class rows: breaking N/mm,
% safety factor, mass kg/m per m
% width, cost per m per m width,
% base life years
CLS = [400 630 1000 1600; ...
       6.7 6.7 5.0 5.0; ...
       14 18 26 34; ...
       300 440 780 1120; ...
       8 9 12 14];
% drive rows: mu*alpha, efficiency,
% fixed capital, capital per kW
DRV = [0.28*190*pi/180 ...
       0.28*380*pi/180 ...
       0.28*340*pi/180; ...
       0.92 0.90 0.91; ...
       38000 68000 62000; ...
       160 190 185];
MOTOR = [30 37 45 55 75 90 110 132 ...
         160 200 250 315 400];
PAR0 = [1 20 1 0.14 0.022 0.16 1];
% PAR: demand scale, spillage cost,
% capital scale, electricity price,
% friction factor, feed CV,
% belt-life scale

% loaded cross-section by width
AREA = zeros(1, 6);
for bi = 1:6
  bw = 0.9*BW(bi) - 0.05;
  lr = bw/3;
  top = lr*(1 + 2*cos(35*pi/180));
  dep = lr*sin(35*pi/180);
  AREA(bi) = ((lr + top)/2*dep ...
      + top*top*tan(20*pi/180)/4) ...
      * (1 - 0.9*tan(DEL));
end

% exact enumeration of the menu
% MET columns: bi vi si di ci B v a
% area cap mL0 mB mR allow beltC
% idlerC structC driveFixed
% drivePerKw eta mua nIdl wearBase
% idlLoad0 sagCoef
% mL0/id lLoad0 at nominal demand;
% scenario code rescales by demand
MET = zeros(1728, 25);
r = 0;
for bi = 1:6
  for vi = 1:6
    for si = 1:4
      for di = 1:3
        for ci = 1:4
          r = r + 1;
          b = BW(bi); v = VS(vi);
          a = SPC(si);
          cap = 3600*AREA(bi)*v*RHO;
          mL0 = Q0/(3.6*v);
          mB = CLS(3, ci)*b;
          mR = (9 + 14*b)/a ...
             + (7 + 10*b)/3;
          allow = CLS(1, ci)/CLS(2, ci) ...
                * b*1000;
          beltC = CLS(4, ci)*b*2*L*1.02;
          ncarry = -floor(-L/a);
          nret = -floor(-L/3);
          idlerC = ncarry*(110 + 200*b) ...
                 + nret*(85 + 150*b);
          structC = (380 + 520*b)*L;
          wearBase = Q0*HOURS/1e6*5200 ...
              * (v/2.5)^1.8 * (1/b)^0.8 ...
              * (a/1.2)^1.2;
          idlLoad0 = (mB + mL0)*a*G ...
                   / (1800 + 1400*b);
          sagCoef = a*G/(8*0.02);
          MET(r, :) = [bi vi si di ci ...
              b v a AREA(bi) cap mL0 mB ...
              mR allow beltC idlerC ...
              structC DRV(3, di) ...
              DRV(4, di) DRV(2, di) ...
              DRV(1, di) ncarry + nret ...
              wearBase idlLoad0 sagCoef];
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, PAR0, CLS, MOTOR, ...
               ANN);
feas0 = (SC0(:, 16) == 1) ...
      .* (SC0(:, 2) <= 0.92) ...
      .* (SC0(:, 6) <= 9000);
hdr = [6 6 4 3 4 nDes sum(feas0) Q0 ...
       L H RHO HOURS ANN HOR DISC ...
       0.92 9000 DEL];
for j = 1:18, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj fillMax spillMax
% capexMax npvMax diReq ciMin
% biMax viMin]
% obj 1 min NPV, 2 min capital,
% 3 min spillage, 4 max capacity
% req 0 any, else index/bound
% row: [mode bi vi si di ci cap fill
% P motor util capex NPV spill]
desRows = zeros(8, 14);
for mode = 1:8
  PAR = PAR0;
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON(1) = 3; CON(4) = 700000;
  end
  if mode == 4
    CON = [4 9 1e12 1e18 2200000 ...
           0 0 0 0];
  end
  if mode == 5, PAR(2) = 0; end
  if mode == 6
    CON(2) = 0.65; CON(3) = 20;
  end
  if mode == 7, PAR(5) = 0.032; end
  if mode == 8, PAR(1) = 1.25; end
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [mode d];
  desRows(mode, :) = row;
  for j = 1:14, k = k + 1; V_(k) = row(j); end
end
desCh = desRows(1, 2:6);
idxCh = findDesign(MET, desCh);
capexCh = desRows(1, 12);
npvCh = desRows(1, 13);
fillCh = desRows(1, 8);
spillCh = desRows(1, 14);

% sensitivity pairs (demand, spill
% cost) row: [dscale spillcost bi vi
% si di ci capex NPV fill spill]
pairs = [0.85 40; 1.15 10; 1.3 40; ...
         0.7 10];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1);
  PAR(2) = pairs(a, 2);
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:5) d(11) d(12) d(7) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value bi vi si di ci capex
% NPV fill spill]
ladD = [0.7 0.85 1 1.15 1.3];
for a = 1:5
  PAR = PAR0; PAR(1) = ladD(a);
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [ladD(a) d(1:5) d(11) d(12) ...
         d(7) d(13)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladS = [0 10 20 60 150];
for a = 1:5
  PAR = PAR0; PAR(2) = ladS(a);
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [ladS(a) d(1:5) d(11) d(12) ...
         d(7) d(13)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladK = [0.6 0.8 1 1.4 2];
for a = 1:5
  PAR = PAR0; PAR(3) = ladK(a);
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [ladK(a) d(1:5) d(11) d(12) ...
         d(7) d(13)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladF = [0.60 0.70 0.80 0.92 1.0];
for a = 1:5
  CON = [1 ladF(a) 9000 1e18 1e18 ...
         0 0 0 0];
  d = searchCalc(MET, PAR0, CON, CLS, ...
                 MOTOR, ANN);
  row = [ladF(a) d(1:5) d(11) d(12) ...
         d(7) d(13)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
ladR = [0.014 0.018 0.022 0.028 0.034];
for a = 1:5
  PAR = PAR0; PAR(5) = ladR(a);
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [ladR(a) d(1:5) d(11) d(12) ...
         d(7) d(13)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end

% ---------- (C) rivals ----------
% rule of thumb: smallest width
% whose capacity at v = 2.5 m/s is
% at least 1.25x demand, spacing
% 1.2 m, single drive, cheapest
% class that is tension-feasible
biRule = 6;
for bi = 1:6
  if 3600*AREA(bi)*2.5*RHO >= 1.25*Q0 ...
     && biRule == 6
    biRule = bi;
  end
end
ciRule = 4;
for ci = 1:4
  ix = findDesign(MET, [biRule 3 2 1 ci]);
  if SC0(ix, 16) == 1 && ciRule == 4
    ciRule = ci;
  end
end
% kind 1 rule, 2 least capital,
% 3 best dual, 4 best head-tail,
% 5 best steel cord, 6 best narrow,
% 7 best fast, 8 chosen
rivDes = zeros(8, 5);
rivDes(1, :) = [biRule 3 2 1 ciRule];
rivDes(2, :) = desRows(2, 2:6);
CON = [1 0.92 9000 1e18 1e18 2 0 0 0];
d = searchCalc(MET, PAR0, CON, CLS, ...
               MOTOR, ANN);
rivDes(3, :) = d(1:5);
CON = [1 0.92 9000 1e18 1e18 3 0 0 0];
d = searchCalc(MET, PAR0, CON, CLS, ...
               MOTOR, ANN);
rivDes(4, :) = d(1:5);
CON = [1 0.92 9000 1e18 1e18 0 3 0 0];
d = searchCalc(MET, PAR0, CON, CLS, ...
               MOTOR, ANN);
rivDes(5, :) = d(1:5);
CON = [1 0.92 9000 1e18 1e18 0 0 2 0];
d = searchCalc(MET, PAR0, CON, CLS, ...
               MOTOR, ANN);
rivDes(6, :) = d(1:5);
CON = [1 0.92 9000 1e18 1e18 0 0 0 4];
d = searchCalc(MET, PAR0, CON, CLS, ...
               MOTOR, ANN);
rivDes(7, :) = d(1:5);
rivDes(8, :) = desCh;
for kind = 1:8
  ix = findDesign(MET, rivDes(kind, :));
  d = rowOf(MET, SC0, ix);
  row = [kind d];
  for j = 1:14, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% width row: [bi B area capAt2.5
% vmax idlerRating structPerM]
for bi = 1:6
  row = [bi BW(bi) AREA(bi) ...
         3600*AREA(bi)*2.5*RHO ...
         VMAX(bi) 1800 + 1400*BW(bi) ...
         380 + 520*BW(bi)];
  for j = 1:7, k = k + 1; V_(k) = row(j); end
end
% speed row: [vi v mL0]
for vi = 1:6
  row = [vi VS(vi) Q0/(3.6*VS(vi))];
  for j = 1:3, k = k + 1; V_(k) = row(j); end
end
% spacing row: [si a ncarry nret]
for si = 1:4
  row = [si SPC(si) -floor(-L/SPC(si)) ...
         -floor(-L/3)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% drive row: [di mua eta fixed
% perKw capstanFactor]
for di = 1:3
  e1 = exp(DRV(1, di));
  row = [di DRV(1, di) DRV(2, di) ...
         DRV(3, di) DRV(4, di) ...
         e1/(e1 - 1)];
  for j = 1:6, k = k + 1; V_(k) = row(j); end
end
% class row: [ci breaking safety
% massPerM costPerM baseLife
% allowAtB1]
for ci = 1:4
  row = [ci CLS(1, ci) CLS(2, ci) ...
         CLS(3, ci) CLS(4, ci) ...
         CLS(5, ci) ...
         CLS(1, ci)/CLS(2, ci)*1000];
  for j = 1:7, k = k + 1; V_(k) = row(j); end
end
% instance row: [Q rho L H deltaDeg
% hours lumpMm troughDeg
% surchargeDeg mu f]
row = [Q0 RHO L H DEL*180/pi HOURS 180 ...
       35 20 0.28 0.022];
for j = 1:11, k = k + 1; V_(k) = row(j); end

% ---------- (E) chosen summary ----------
mCh = MET(idxCh, :);
annualCh = SC0(idxCh, 12);
% summary row: [bi vi si di ci cap
% fill P motor util capex annual
% NPV spill life]
row = [desCh SC0(idxCh, 1) fillCh ...
       SC0(idxCh, 3) SC0(idxCh, 4) ...
       SC0(idxCh, 5) capexCh annualCh ...
       npvCh spillCh SC0(idxCh, 15)];
for j = 1:15, k = k + 1; V_(k) = row(j); end
% annual breakdown row: [energy
% maint downtime spillCost labour
% wear annual]
row = [SC0(idxCh, 7) SC0(idxCh, 8) ...
       SC0(idxCh, 9) SC0(idxCh, 10) ...
       30000 SC0(idxCh, 11) annualCh];
for j = 1:7, k = k + 1; V_(k) = row(j); end
% NPV breakdown row: [capex
% energyNPV maintNPV downtimeNPV
% spillNPV labourWearNPV replaceNPV
% NPV]
row = [capexCh ANN*SC0(idxCh, 7) ...
       ANN*SC0(idxCh, 8) ...
       ANN*SC0(idxCh, 9) ...
       ANN*SC0(idxCh, 10) ...
       ANN*(30000 + SC0(idxCh, 11)) ...
       SC0(idxCh, 14) npvCh];
for j = 1:8, k = k + 1; V_(k) = row(j); end
% capital breakdown row: [belt
% idlers structure drive install
% capex]
driveCh = mCh(18) + mCh(19)*SC0(idxCh, 4);
row = [mCh(15) mCh(16) mCh(17) driveCh ...
       60000 capexCh];
for j = 1:6, k = k + 1; V_(k) = row(j); end
% capacity row: [Q cap fill headroom
% spill excessRaw zScore]
sigCh = 0.16*Q0;
zCh = (SC0(idxCh, 1) - Q0)/sigCh;
row = [Q0 SC0(idxCh, 1) fillCh ...
       SC0(idxCh, 1)/Q0 - 1 spillCh ...
       spillCh/(0.05*HOURS) zCh];
for j = 1:7, k = k + 1; V_(k) = row(j); end
% tension row: [Te T1 T2 allow util
% sagMin idlLoad Pshaft motor]
row = [SC0(idxCh, 17) SC0(idxCh, 18) ...
       SC0(idxCh, 19) mCh(14) ...
       SC0(idxCh, 5) SC0(idxCh, 20) ...
       SC0(idxCh, 21) SC0(idxCh, 3) ...
       SC0(idxCh, 4)];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% resistance row: [FH FS FN Te mL mB
% mR]
FHch = 0.022*L*G*(mCh(13) ...
     + (2*mCh(12) + mCh(11))*cos(DEL));
FSch = mCh(11)*G*H;
FNch = 1200*mCh(6) + Q0/3.6*mCh(7);
row = [FHch FSch FNch SC0(idxCh, 17) ...
       mCh(11) mCh(12) mCh(13)];
for j = 1:7, k = k + 1; V_(k) = row(j); end
% energy row: [Pshaft eta Pelec kWhYr
% energyCost specificKwhPerTonne]
row = [SC0(idxCh, 3) mCh(20) ...
       SC0(idxCh, 3)/mCh(20) ...
       SC0(idxCh, 3)/mCh(20)*HOURS ...
       SC0(idxCh, 7) ...
       SC0(idxCh, 3)/mCh(20)/Q0];
for j = 1:6, k = k + 1; V_(k) = row(j); end
% cashflow row: [year cf discCf cum]
% replacement years excluded; cf is
% capital then annual cost
cum = 0;
for yr = 0:15
  cf = annualCh;
  if yr == 0, cf = capexCh; end
  disc = cf/((1 + DISC)^yr);
  cum = cum + disc;
  row = [yr cf disc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% demand grid row: [dscale fill spill
% util NPV] for the chosen design
gridD = [0.8 1 1.1 1.2 1.3];
for a = 1:5
  PAR = PAR0; PAR(1) = gridD(a);
  SCg = scenCalc(MET, PAR, CLS, MOTOR, ...
                 ANN);
  row = [gridD(a) SCg(idxCh, 2) ...
         SCg(idxCh, 6) SCg(idxCh, 5) ...
         SCg(idxCh, 13)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% rule row: [biRule ciRule capRule
% capAtChosenWidth25]
row = [biRule ciRule ...
       3600*AREA(biRule)*2.5*RHO ...
       3600*AREA(desCh(1))*2.5*RHO];
for j = 1:4, k = k + 1; V_(k) = row(j); end

% ---------- (F) single toggles ----------
% 1 width-1, 2 width+1, 3 speed-1,
% 4 speed+1, 5 spacing-1,
% 6 spacing+1, 7 single drive,
% 8 dual drive, 9 class+1,
% 10 class-1, 11 width-1 speed+1,
% 12 width+1 speed-1
% row: [id valid feasible dCapex
% dNPV dFill dSpill newNPV]
for tid = 1:12
  des = desCh;
  if tid == 1, des(1) = des(1) - 1; end
  if tid == 2, des(1) = des(1) + 1; end
  if tid == 3, des(2) = des(2) - 1; end
  if tid == 4, des(2) = des(2) + 1; end
  if tid == 5, des(3) = des(3) - 1; end
  if tid == 6, des(3) = des(3) + 1; end
  if tid == 7, des(4) = 1; end
  if tid == 8, des(4) = 2; end
  if tid == 9, des(5) = des(5) + 1; end
  if tid == 10, des(5) = des(5) - 1; end
  if tid == 11
    des(1) = des(1) - 1; des(2) = des(2) + 1;
  end
  if tid == 12
    des(1) = des(1) + 1; des(2) = des(2) - 1;
  end
  valid = 1;
  if des(1) < 1 || des(1) > 6, valid = 0; end
  if des(2) < 1 || des(2) > 6, valid = 0; end
  if des(3) < 1 || des(3) > 4, valid = 0; end
  if des(5) < 1 || des(5) > 4, valid = 0; end
  if valid == 0
    row = [tid 0 0 0 0 0 0 npvCh];
  else
    ix = findDesign(MET, des);
    d = rowOf(MET, SC0, ix);
    svc = 0;
    if SC0(ix, 16) == 1 && d(7) <= 0.92 ...
       && d(13) <= 9000
      svc = 1;
    end
    row = [tid 1 svc d(11) - capexCh ...
           d(12) - npvCh d(7) - fillCh ...
           d(13) - spillCh d(12)];
  end
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness ----------
% case 1 as designed, 2 demand +20%,
% 3 demand -30%, 4 spillage cost x3,
% 5 capital +40%, 6 friction 0.034,
% 7 electricity doubled, 8 feed CV
% 0.24, 9 belt life x0.6
% row: [case npvChosen fillChosen
% spillChosen utilChosen
% npvRedesign regret bi vi si di ci
% fillRed spillRed]
for cs = 1:9
  PAR = PAR0;
  if cs == 2, PAR(1) = 1.2; end
  if cs == 3, PAR(1) = 0.7; end
  if cs == 4, PAR(2) = 60; end
  if cs == 5, PAR(3) = 1.4; end
  if cs == 6, PAR(5) = 0.034; end
  if cs == 7, PAR(4) = 0.28; end
  if cs == 8, PAR(6) = 0.24; end
  if cs == 9, PAR(7) = 0.6; end
  SCs = scenCalc(MET, PAR, CLS, MOTOR, ...
                 ANN);
  CON = [1 0.92 9000 1e18 1e18 0 0 0 0];
  d = searchCalc(MET, PAR, CON, CLS, ...
                 MOTOR, ANN);
  row = [cs SCs(idxCh, 13) ...
         SCs(idxCh, 2) SCs(idxCh, 6) ...
         SCs(idxCh, 5) d(12) ...
         SCs(idxCh, 13) - d(12) d(1:5) ...
         d(7) d(13)];
  for j = 1:14, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) ten best feasible --
% row: [rank bi vi si di ci capex
% NPV gap fill spill]
npvWork = SC0(:, 13) + 1e15*(1 - feas0);
secondGap = 0;
for rk = 1:10
  [v, ix] = min(npvWork);
  if rk == 2, secondGap = v - npvCh; end
  d = rowOf(MET, SC0, ix);
  row = [rk d(1:5) d(11) d(12) ...
         d(12) - npvCh d(7) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
  npvWork(ix) = 1e18;
end

% ---------- (I) identities ----------
% row: [nDesigns nFeas within1pct
% within5pct secondGap capexCh NPVch
% fillCh spillCh]
feasNpv = SC0(feas0 == 1, 13);
row = [nDes sum(feas0) ...
       sum((feasNpv <= 1.01*npvCh)*1) ...
       sum((feasNpv <= 1.05*npvCh)*1) ...
       secondGap capexCh npvCh fillCh ...
       spillCh];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% extremes row: [minNPVfeas
% maxNPVfeas minFillFeas
% minSpillFeas minCapexFeas
% maxCapAll minUtilFeas]
row = [min(feasNpv) max(feasNpv) ...
       min(SC0(feas0 == 1, 2)) ...
       min(SC0(feas0 == 1, 6)) ...
       min(SC0(feas0 == 1, 23)) ...
       max(SC0(:, 1)) ...
       min(SC0(feas0 == 1, 5))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -------
% most capacity under a capital
% budget, no service targets
% row: [budget bi vi si di ci capex
% NPV fill spill cap]
buds = [480000 550000 620000 700000 ...
        800000 950000];
for a = 1:6
  CON = [4 9 1e12 buds(a) 1e18 0 0 0 0];
  d = searchCalc(MET, PAR0, CON, CLS, ...
                 MOTOR, ANN);
  row = [buds(a) d(1:5) d(11) d(12) ...
         d(7) d(13) d(6)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function SC = scenCalc(MET, PAR, CLS, ...
                       MOTOR, ANN)
    % scenario metrics for every design
    % columns: cap fill Pshaft motor
    % util spillT energy maint
    % downtime spillCost wear annual
    % NPV replaceNPV life physFeas Te
    % T1 T2 sagMin idlLoad annualNoSpill
    % capex
    dscale = PAR(1); spillcost = PAR(2);
    kscale = PAR(3); elec = PAR(4);
    f = PAR(5); cv = PAR(6);
    lifeScale = PAR(7);
    Q0 = 850; L = 260; H = 14;
    G = 9.81; HOURS = 4800;
    DEL = atan2(H, L);
    q = Q0*dscale;
    b = MET(:, 6); v = MET(:, 7);
    cap = MET(:, 10);
    fill = q./cap;
    mL = MET(:, 11)*dscale;
    mB = MET(:, 12); mR = MET(:, 13);
    FH = f*L*G*(mR + (2*mB + mL) ...
         * cos(DEL));
    FS = mL*G*H;
    FN = 1200*b + q/3.6*v;
    Te = FH + FS + FN;
    Pshaft = Te.*v/1000;
    eta = MET(:, 20);
    Preq = Pshaft./eta*1.15;
    motor = Preq*0 + 999;
    for mi = 1:13
      upd = (motor == 999) ...
          .* (MOTOR(mi) >= Preq);
      motor = motor.*(1 - upd) ...
            + MOTOR(mi)*upd;
    end
    e1 = exp(MET(:, 21));
    sagMin = (mB + mL).*MET(:, 25);
    % slack-side tension is the larger
    % of the capstan minimum and the
    % sag minimum; the take-up sets it
    T2 = Te./(e1 - 1);
    T2 = T2.*(T2 >= sagMin) ...
       + sagMin.*(T2 < sagMin);
    T1 = Te + T2;
    util = T1./MET(:, 14);
    idlLoad = (mB + mL).*MET(:, 8)*G ...
            ./ (1800 + 1400*b);
    vmax = [2.5 3.15 4.0 4.0 5.0 5.0];
    vmaxVec = b*0;
    for bi2 = 1:6
      vmaxVec = vmaxVec ...
          + (MET(:, 1) == bi2)*vmax(bi2);
    end
    phys = (util <= 1) .* (T2 >= sagMin) ...
         .* (idlLoad <= 1) ...
         .* (v <= vmaxVec) ...
         .* (motor <= 400);
    % spillage: normal loss function
    sig = cv*q;
    z = (cap - q)/sig;
    phi = exp(-z.^2/2)/sqrt(2*pi);
    Phi = 0.5*(1 + erf(z/sqrt(2)));
    excess = sig*(phi - z.*(1 - Phi));
    spillT = 0.05*excess*HOURS;
    capex = kscale*(MET(:, 15) ...
          + MET(:, 16) + MET(:, 17) ...
          + MET(:, 18) + MET(:, 19) ...
            .*motor + 60000);
    energy = Pshaft./eta*HOURS*elec;
    maint = 0.02*capex;
    fails = MET(:, 22)*0.012;
    downtime = fails*2.5*900;
    spillCost = spillT*spillcost;
    wear = MET(:, 23)*dscale;
    annual = energy + maint + downtime ...
           + spillCost + 30000 + wear;
    % belt life and replacement NPV
    baseLife = b*0;
    for ci2 = 1:4
      baseLife = baseLife ...
          + (MET(:, 5) == ci2)*CLS(5, ci2);
    end
    over = util - 0.55;
    over = over.*(over > 0);
    life = baseLife.*(2.5./v).^0.5 ...
         .* exp(-2.4*over)*lifeScale;
    life = life.*(life >= 2) ...
         + 2*(life < 2);
    life = life.*(life <= 15) ...
         + 15*(life > 15);
    rr = 1.07.^(-life);
    nrep = floor(14.999./life);
    repNPV = MET(:, 15).*rr ...
           .*(1 - rr.^nrep)./(1 - rr);
    repNPV = repNPV.*(nrep > 0);
    NPV = capex + ANN*annual + repNPV;
    SC = [cap fill Pshaft motor util ...
          spillT energy maint downtime ...
          spillCost wear annual NPV ...
          repNPV life phys Te T1 T2 ...
          sagMin idlLoad ...
          annual - spillCost capex];
end

function d = searchCalc(MET, PAR, CON, ...
                        CLS, MOTOR, ANN)
    % exact optimum over the menu under
    % the constraint row CON; returns
    % the 13-column design row
    SC = scenCalc(MET, PAR, CLS, MOTOR, ...
                  ANN);
    viol = (SC(:, 16) == 0)*1 ...
         + (SC(:, 2) > CON(2))*1 ...
         + (SC(:, 6) > CON(3))*1 ...
         + (SC(:, 23) > CON(4))*1 ...
         + (SC(:, 13) > CON(5))*1;
    if CON(6) > 0
      viol = viol + (MET(:, 4) ~= CON(6))*1;
    end
    if CON(7) > 0
      viol = viol + (MET(:, 5) < CON(7))*1;
    end
    if CON(8) > 0
      viol = viol + (MET(:, 1) > CON(8))*1;
    end
    if CON(9) > 0
      viol = viol + (MET(:, 2) < CON(9))*1;
    end
    if CON(1) == 1
      score = -SC(:, 13);
    elseif CON(1) == 2
      score = -SC(:, 23);
    elseif CON(1) == 3
      score = -SC(:, 6);
    else
      score = SC(:, 1);
    end
    [v, ix] = max(score ...
                  - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [bi vi si di ci cap fill
    % Pshaft motor util capex NPV
    % spillT]
    d = [MET(ix, 1:5) SC(ix, 1) ...
         SC(ix, 2) SC(ix, 3) SC(ix, 4) ...
         SC(ix, 5) SC(ix, 23) SC(ix, 13) ...
         SC(ix, 6)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:1728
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
