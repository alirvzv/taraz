% Compressed-air system design
% (step 985): the facilities and
% utilities thread already holds
% warehouse slotting, ASRS, order
% picking, cross-docking, hoist
% scheduling, AGV design, belt
% conveyor design (conveyor977.m),
% elevator traffic (lift969.m),
% industrial lighting design
% (lighting981.m), NIOSH lifting,
% noise dose and WBGT heat stress,
% but no workflow asks the
% compressed-air design question --
% what compressor type and unit
% count, what header pressure
% setpoint, what receiver volume,
% what main pipe diameter and what
% leak-management programme serve
% a stated plant air demand at
% least whole-life cost, with
% capacity at peak, pressure at
% the farthest point of use,
% receiver ride-through and
% specific energy all proven.
% That absent mechanism is this
% workflow.  The other candidate
% topics were already built: line
% balancing (linebalance.m),
% warehouse slotting and COI
% (slotting.m), QAP layout
% (qaplayout.m), preventive
% maintenance (prevmaint.m) and
% FMEA (fmea.m).
%
% Method, textbook: the U.S. DOE
% Compressed Air Sourcebook and
% CAGI practice, with ISO 11011
% compressed-air energy assessment
% as the audit frame, and Tompkins
% et al., Facilities Planning, for
% the utilities-design setting.
% Generation must cover regulated
% demand, artificial demand (the
% unregulated share of demand grows
% with absolute pressure at the
% point of use), leaks (choked
% orifice flow, proportional to
% absolute header pressure) and
% dryer load.  Compressor rated
% power follows the adiabatic
% pressure law: specific power
% scales as ((p+1.013)/8.513)^0.286
% about the 7.5 bar(g) rating
% point, the (k-1)/k exponent for
% air.  Part-load power per type
% is a stated quadratic in load
% fraction whose constant term is
% the unload/idle share -- large
% for fixed-speed load/unload and
% legacy reciprocating machines,
% small for VSD machines; units
% share load equally under a
% master controller (labelled
% approximation).  Main pressure
% drop is the empirical turbulent
% law dp = K*L*Q^1.85/d^5, with K
% calibrated in the code so a
% 100 mm main drops 0.35 bar at
% 40 m3/min over 220 m; the dryer
% drops a further 0.15 bar.
% Receiver ride-through is the
% free air released between the
% header setpoint and a 6.15 bar(g)
% floor, V*(p-6.15)/1.013, divided
% by peak generation.  Expected
% unmet flow at peak is a normal
% loss function on peak generation
% with a labelled CV of 0.06,
% priced at a synthetic downtime
% coefficient.  Heat recovery
% credits 55% of compressor power
% in a 45% heating season at a
% stated gas-equivalent price over
% boiler efficiency 0.92.
%
% Instance, synthetic and stated
% plainly: a plant whose regulated
% demand is 34 m3/min in the mean
% state, over five demand states
% (multipliers 0.55/0.80/1.00/
% 1.18/1.35 with time shares
% 0.18/0.27/0.30/0.17/0.08), 6000
% operating hours a year, minimum
% 6.0 bar(g) at the farthest point
% of use, artificial-demand share
% 0.35, a 220 m main, specific
% energy capped at a stated
% project limit of 7.5 kW per
% m3/min delivered, and receiver
% ride-through of at least 0.20
% minutes at peak.  Design menu,
% enumerated exactly: five
% compressor types (VSD oil-flooded
% screw 15 m3/min, fixed-speed
% load/unload screw 15, two-stage
% VSD premium screw 18, oil-free
% VSD screw 12, legacy
% reciprocating 11), four unit
% counts 2..5, six header setpoints
% 6.5..9.0 bar(g), four receiver
% volumes 2/4/8/16 m3, four main
% diameters 80/100/125/150 mm and
% three leak programmes (none,
% annual survey, continuous
% monitoring; base leaks at
% 7 bar(g) of 6.0/3.5/2.0 m3/min).
% 5760 designs, so every design
% below is a proven optimum over
% the menu, not a heuristic.
% Physical feasibility, always
% imposed: installed capacity at
% least peak generation, use
% pressure at least the stated
% minimum, ride-through at least
% 0.20 min, specific energy at
% most 7.5 (the legacy rival may
% ignore that cap).  Ties go to
% the first design in enumeration
% order (compressor type outermost,
% leak programme innermost).
%
% Costs, synthetic coefficients
% stated in the tables below:
% compressor and installation per
% unit by type, receiver per m3,
% main pipe per metre by diameter,
% leak programme capital, fixed
% controls and dryer work; annual
% energy net of heat-recovery
% credit, maintenance as a type
% fraction of capital plus the
% leak programme fee, and the
% unmet-flow downtime charge.
% Overhaul per unit at rated life
% hours, discounted inside the
% horizon.  Horizon 15 years at
% 7% discount.  NPV is capital
% plus annuity times annual cost
% plus overhaul NPV.
%
% Labelled approximations,
% measured by the witness: the
% five-state demand profile; equal
% load sharing; quadratic part-load
% curves; the adiabatic specific-
% power exponent; artificial demand
% and leak pressure laws; the
% empirical pipe-drop law; normal
% unmet flow with CV 0.06; the
% heat-recovery fractions.  The
% witness simulates minute-by-
% minute stochastic demand, header
% pressure dynamics in the receiver
% and capacity-limited generation,
% and prices leak growth and a
% higher setpoint.
%
% Parts: (A) designs -- least NPV
% feasible, least capital, most
% capacity margin under a 300k
% capital budget, least NPV strict
% (N-1 covers peak, ride-through
% at least 0.40 min), least NPV
% with downtime price zero,
% leak-proof redesign (leak scale
% 1.6), redesign at demand +25%;
% sensitivity pairs; (B) ladders
% -- demand scale, electricity
% price, operating hours, leak
% scale, minimum use pressure,
% downtime price; (C) rivals --
% rule-of-thumb design, least
% capital, best VSD screw, best
% fixed-speed screw, best oil-free,
% best legacy ignoring the
% specific-energy cap, best
% without a leak programme, best
% at a setpoint of 8 bar(g) or
% more, chosen; (D) type, setpoint,
% receiver/pipe, leak-programme,
% demand-state and instance tables;
% (E) chosen summary with cost
% breakdown, pressures, energy,
% cashflow and one-at-a-time
% sensitivities; (F) single-
% dimension toggles from the chosen
% design; (G) robustness --
% electricity doubled, 8000 hours,
% leak scale 1.8, demand +15%,
% capital 40% dearer, downtime
% price tripled, life 0.6, minimum
% use pressure 6.5 bar(g), each
% with redesign and regret; (H) ten
% best feasible designs; (I)
% enumeration identities; (J)
% capital-budget curve for most
% capacity margin.
%
% Interpreter gap: Taraz has no
% compressed-air, compressor
% part-load, receiver or pipe-drop
% builtin, so the DOE/CAGI model,
% the design enumeration and the
% searches are the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

Q0 = 34; HOURS0 = 6000;
DISC = 0.07; HOR = 15;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
NC = [2 3 4 5];
PR = [6.5 7 7.5 8 8.5 9];
RV = [2 4 8 16];
PD = [80 100 125 150];
PDC = [95 120 155 195];
% type rows: unit capacity m3/min,
% specific power kW per m3/min at
% 7.5 bar(g), unit cost, rated
% life h, part-load curve a b c,
% maintenance fraction of capital,
% installation per unit, overhaul
% cost per unit
TYP = [15 15 18 12 11; ...
       6.1 6.3 5.7 7.0 7.8; ...
       42000 34000 58000 52000 26000; ...
       60000 60000 80000 50000 40000; ...
       0.08 0.28 0.06 0.10 0.35; ...
       0.86 0.72 0.88 0.84 0.65; ...
       0.06 0 0.06 0.06 0; ...
       0.03 0.03 0.028 0.04 0.05; ...
       6000 5500 7000 6500 4500; ...
       9000 8000 12000 11000 6000];
% leak programme rows: base leak
% m3/min at 7 bar(g), capital,
% annual fee
POL = [6.0 3.5 2.0; ...
       0 6000 14000; ...
       0 4500 9000];
PAR0 = [1 0.18 6000 1 1 1 1 6.0];
% PAR: demand scale, electricity
% price, hours, capital scale,
% leak scale, downtime price
% scale, life scale, minimum use
% pressure bar(g)

% exact enumeration of the menu
% MET columns: ti nc pr rv pd pi
% n press V d capUnit capTot sp
% a b c capexBase maintFrac lifeH
% overhaulTot leakL0 polAnnual
MET = zeros(5760, 22);
r = 0;
for ti = 1:5
  for nc = 1:4
    for pr = 1:6
      for rv = 1:4
        for pd = 1:4
          for pi = 1:3
            r = r + 1;
            n = NC(nc);
            capexBase = n*(TYP(3, ti) ...
                + TYP(9, ti)) ...
                + RV(rv)*1400 ...
                + 220*PDC(pd) ...
                + POL(2, pi) + 9000;
            MET(r, :) = [ti nc pr rv ...
                pd pi n PR(pr) RV(rv) ...
                PD(pd) TYP(1, ti) ...
                n*TYP(1, ti) ...
                TYP(2, ti) TYP(5, ti) ...
                TYP(6, ti) TYP(7, ti) ...
                capexBase TYP(8, ti) ...
                TYP(4, ti) ...
                n*TYP(10, ti) ...
                POL(1, pi) POL(3, pi)];
          end
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, PAR0, ANN);
feas0 = SC0(:, 19);
hdr = [5 4 6 4 4 3 nDes sum(feas0) ...
       Q0 HOURS0 ANN HOR DISC 6.0 ...
       7.5 0.20 0.35 220];
for j = 1:18, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj rideMin specMax
% capexMax npvMax tiReq piReq
% defMax n1flag prMinIdx]
% obj 1 min NPV, 2 min capital,
% 3 max capacity margin
% req 0 any, else exact index;
% prMinIdx 0 any, else setpoint
% index at least that
% row: [mode des(6) qpeak Pavg
% capex NPV deficit spec]
desRows = zeros(7, 13);
for mode = 1:7
  PAR = PAR0;
  CON = [1 0.20 7.5 1e18 1e18 ...
         0 0 1e9 0 0];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON = [3 0.20 7.5 300000 1e18 ...
           0 0 1e9 0 0];
  end
  if mode == 4
    CON(2) = 0.40; CON(9) = 1;
  end
  if mode == 5, PAR(6) = 0; end
  if mode == 6, PAR(5) = 1.6; end
  if mode == 7, PAR(1) = 1.25; end
  d = searchCalc(MET, PAR, CON, ANN);
  row = [mode d];
  desRows(mode, :) = row;
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end
desCh = desRows(1, 2:7);
idxCh = findDesign(MET, desCh);
capexCh = desRows(1, 10);
npvCh = desRows(1, 11);
qpkCh = desRows(1, 8);
defCh = desRows(1, 12);

% sensitivity pairs (demand scale,
% electricity price)
% row: [dscale elec des(6) qpeak
% capex NPV deficit]
pairs = [0.9 0.27; 1.1 0.09; ...
         1.25 0.27; 0.8 0.09];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1);
  PAR(2) = pairs(a, 2);
  CON = [1 0.20 7.5 1e18 1e18 ...
         0 0 1e9 0 0];
  d = searchCalc(MET, PAR, CON, ANN);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:6) d(7) d(9) d(10) d(11)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value des(6) qpeak capex
% NPV deficit]
ladVals = [0.8 0.9 1 1.1 1.25; ...
           0 0.09 0.18 0.27 0.36; ...
           3000 4500 6000 7500 9000; ...
           0.5 0.75 1 1.5 2; ...
           5.5 5.75 6 6.25 6.5; ...
           0 0.5 1 2 3];
for lad = 1:6
  for a = 1:5
    PAR = PAR0;
    val = ladVals(lad, a);
    if lad == 1, PAR(1) = val; end
    if lad == 2, PAR(2) = val; end
    if lad == 3, PAR(3) = val; end
    if lad == 4, PAR(5) = val; end
    if lad == 5, PAR(8) = val; end
    if lad == 6, PAR(6) = val; end
    CON = [1 0.20 7.5 1e18 1e18 ...
           0 0 1e9 0 0];
    d = searchCalc(MET, PAR, CON, ANN);
    row = [val d(1:6) d(7) d(9) ...
           d(10) d(11)];
    for j = 1:11, k = k + 1; V_(k) = row(j); end
  end
end

% ---------- (C) rivals ----------
% row: [kind des(6) qpeak Pavg
% capex NPV deficit spec]
% kind 1 rule of thumb: fixed-
% speed screw sized for mean
% demand plus 30% (four 15 m3/min
% units), 7.5 bar(g) setpoint,
% receiver by the 1 m3 per
% 10 m3/min rule rounded to the
% menu (4 m3), 100 mm main, no
% leak programme
ruleDes = [2 3 3 2 2 1];
for kind = 1:9
  CON = [1 0.20 7.5 1e18 1e18 ...
         0 0 1e9 0 0];
  if kind == 1
    ix = findDesign(MET, ruleDes);
    d = rowOf(MET, SC0, ix);
  elseif kind == 9
    d = rowOf(MET, SC0, idxCh);
  else
    if kind == 2, CON(1) = 2; end
    if kind == 3, CON(6) = 1; end
    if kind == 4, CON(6) = 2; end
    if kind == 5, CON(6) = 4; end
    if kind == 6
      CON(6) = 5; CON(3) = 1e9;
    end
    if kind == 7, CON(7) = 1; end
    if kind == 8, CON(10) = 4; end
    d = searchCalc(MET, PAR0, CON, ANN);
  end
  row = [kind d];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% type row: [ti capUnit sp
% ratedP at 7.5 bar(g) cost life
% a b c maintFrac]
for ti = 1:5
  row = [ti TYP(1, ti) TYP(2, ti) ...
      TYP(1, ti)*TYP(2, ti) ...
      TYP(3, ti) TYP(4, ti) ...
      TYP(5, ti) TYP(6, ti) ...
      TYP(7, ti) TYP(8, ti)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
% setpoint row: [pr press artf
% leakFactor specFactor]
for pr = 1:6
  p = PR(pr);
  row = [pr p ...
      0.65 + 0.35*(p + 1.013)/7.013 ...
      (p + 1.013)/8.013 ...
      ((p + 1.013)/8.513)^0.286];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% receiver row: [rv V cost
% freeAirAt1bar]
for rv = 1:4
  row = [rv RV(rv) RV(rv)*1400 ...
      RV(rv)/1.013];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% pipe row: [pd d costPerM
% dropAt40]
KPIPE = 0.35*100^5/(220*40^1.85);
for pd = 1:4
  row = [pd PD(pd) PDC(pd) ...
      KPIPE*220*40^1.85/PD(pd)^5];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% leak programme row: [pi leakL0
% capex annual leakAtChosenPress]
for pi = 1:3
  row = [pi POL(1, pi) POL(2, pi) ...
      POL(3, pi) POL(1, pi) ...
      *(MET(idxCh, 8) + 1.013)/8.013];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% demand state row: [s mult share
% regulatedFlow]
MULT = [0.55 0.80 1.00 1.18 1.35];
WSH = [0.18 0.27 0.30 0.17 0.08];
for s = 1:5
  row = [s MULT(s) WSH(s) ...
      Q0*MULT(s)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% instance row
row = [Q0 HOURS0 ANN 6.0 7.5 ...
    0.20 0.35 220 sum(MULT.*WSH) ...
    KPIPE];
for j = 1:10, k = k + 1; V_(k) = row(j); end

% ---------- (E) chosen summary ----
ch = SC0(idxCh, :);
% row: [qpeak qmean Pavg spec
% puse ride deficit capex NPV
% annual energyKwh capTot margin
% dp qleak]
row = [ch(1) ch(2) ch(3) ch(4) ...
    ch(5) ch(6) ch(7) ch(8) ch(9) ...
    ch(10) ch(3)*HOURS0 ...
    MET(idxCh, 12) ch(14) ch(15) ...
    ch(16)];
for j = 1:15, k = k + 1; V_(k) = row(j); end
% capital breakdown: [compressors
% receiver pipe leakProg fixed]
tiCh = desCh(1); piCh = desCh(6);
nCh = MET(idxCh, 7);
row = [nCh*(TYP(3, tiCh) ...
        + TYP(9, tiCh)) ...
    MET(idxCh, 9)*1400 ...
    220*PDC(desCh(5)) ...
    POL(2, piCh) 9000];
for j = 1:5, k = k + 1; V_(k) = row(j); end
% annual breakdown: [energyNet
% heatCredit maint downtime]
row = [ch(11) ch(20) ch(12) ...
    ch(13)];
for j = 1:4, k = k + 1; V_(k) = row(j); end
% cashflow row per year 0..15:
% [year cost discounted cumNPV]
cum = 0;
for yr = 0:15
  cost = 0;
  if yr == 0, cost = ch(8); end
  if yr >= 1, cost = ch(10); end
  % overhaul years, fractional
  % timing kept in the NPV term;
  % here whole-year events only
  if yr >= 1 ...
      && abs(yr/ch(18) ...
      - round(yr/ch(18))) < 1e-9 ...
      && yr < 15
    cost = cost + MET(idxCh, 20);
  end
  dsc = cost*(1 + DISC)^(-yr);
  cum = cum + dsc;
  row = [yr cost dsc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% one-at-a-time sensitivities of
% the chosen design
% row: [case qpeak NPV deficit
% feas]
for cs = 1:8
  PAR = PAR0;
  if cs == 1, PAR(2) = 0.36; end
  if cs == 2, PAR(3) = 8000; end
  if cs == 3, PAR(5) = 1.8; end
  if cs == 4, PAR(1) = 1.15; end
  if cs == 5, PAR(4) = 1.4; end
  if cs == 6, PAR(6) = 3; end
  if cs == 7, PAR(7) = 0.6; end
  if cs == 8, PAR(8) = 6.5; end
  SCc = scenCalc(MET, PAR, ANN);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 9) SCc(idxCh, 7) ...
      SCc(idxCh, 19)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end

% ---------- (F) toggles ----------
% row: [id feasFlag des(6) qpeak
% NPV dNPV deficit]; flag -1
% invalid, 0 infeasible, 1 feasible
tog = zeros(12, 6);
for id = 1:12
  d = desCh;
  if id == 1, d(1) = 1; end
  if id == 2, d(1) = 2; end
  if id == 3, d(1) = 4; end
  if id == 4, d(1) = 5; end
  if id == 5, d(2) = d(2) - 1; end
  if id == 6, d(2) = d(2) + 1; end
  if id == 7, d(3) = d(3) - 1; end
  if id == 8, d(3) = d(3) + 1; end
  if id == 9, d(4) = d(4) - 1; end
  if id == 10, d(5) = d(5) - 1; end
  if id == 11, d(5) = d(5) + 1; end
  if id == 12, d(6) = d(6) - 1; end
  tog(id, :) = d;
end
for id = 1:12
  d = tog(id, :);
  valid = d(1) >= 1 && d(1) <= 5 ...
      && d(2) >= 1 && d(2) <= 4 ...
      && d(3) >= 1 && d(3) <= 6 ...
      && d(4) >= 1 && d(4) <= 4 ...
      && d(5) >= 1 && d(5) <= 4 ...
      && d(6) >= 1 && d(6) <= 3;
  if valid
    ix = findDesign(MET, d);
    row = [id SC0(ix, 19) d ...
        SC0(ix, 1) SC0(ix, 9) ...
        SC0(ix, 9) - npvCh ...
        SC0(ix, 7)];
  else
    row = [id -1 d 0 0 0 0];
  end
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness -------
% row: [case chosenQpeak chosenNPV
% chosenFeas des(6) redesignNPV
% regret chosenDeficit]
for cs = 1:8
  PAR = PAR0;
  if cs == 1, PAR(2) = 0.36; end
  if cs == 2, PAR(3) = 8000; end
  if cs == 3, PAR(5) = 1.8; end
  if cs == 4, PAR(1) = 1.15; end
  if cs == 5, PAR(4) = 1.4; end
  if cs == 6, PAR(6) = 3; end
  if cs == 7, PAR(7) = 0.6; end
  if cs == 8, PAR(8) = 6.5; end
  SCc = scenCalc(MET, PAR, ANN);
  CON = [1 0.20 7.5 1e18 1e18 ...
         0 0 1e9 0 0];
  d = searchCalc(MET, PAR, CON, ANN);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 9) SCc(idxCh, 19) ...
      d(1:6) d(10) ...
      SCc(idxCh, 9) - d(10) ...
      SCc(idxCh, 7)];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) top ten ----------
% row: [rank des(6) capex NPV
% dNPV qpeak deficit]
npvWork = SC0(:, 9) ...
    + 1e15*(1 - feas0);
secondGap = 0;
for rk = 1:10
  [v, ix] = min(npvWork);
  if rk == 2, secondGap = v - npvCh; end
  d = rowOf(MET, SC0, ix);
  row = [rk d(1:6) d(9) d(10) ...
      d(10) - npvCh d(7) d(11)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
  npvWork(ix) = 1e18;
end

% ---------- (I) identities -------
% row: [nDesigns nFeas within1pct
% within5pct secondGap capexCh
% NPVch qpkCh defCh]
feasNpv = SC0(feas0 == 1, 9);
row = [nDes sum(feas0) ...
    sum((feasNpv <= 1.01*npvCh)*1) ...
    sum((feasNpv <= 1.05*npvCh)*1) ...
    secondGap capexCh npvCh qpkCh ...
    defCh];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% extremes row: [minNPVfeas
% maxNPVfeas minQpeakFeas
% maxQpeakFeas minCapexFeas
% maxCapAll minSpecFeas]
row = [min(feasNpv) max(feasNpv) ...
    min(SC0(feas0 == 1, 1)) ...
    max(SC0(feas0 == 1, 1)) ...
    min(SC0(feas0 == 1, 8)) ...
    max(MET(:, 12)) ...
    min(SC0(feas0 == 1, 4))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -----
% most capacity margin under a
% capital budget
% row: [budget des(6) capex NPV
% qpeak deficit]
buds = [200000 240000 280000 ...
        320000 380000 450000];
for a = 1:6
  CON = [3 0.20 7.5 buds(a) 1e18 ...
         0 0 1e9 0 0];
  d = searchCalc(MET, PAR0, CON, ANN);
  row = [buds(a) d(1:6) d(9) ...
      d(10) d(7) d(11)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function SC = scenCalc(MET, PAR, ANN)
    % scenario metrics for every
    % design; columns: qpeak qmean
    % Pavg spec puse ride deficit
    % capex NPV annual energyNet
    % maint downtime margin dp
    % qleak artf overhaulYears feas
    % heatCredit
    dscale = PAR(1); elec = PAR(2);
    hours = PAR(3); kscale = PAR(4);
    leakscale = PAR(5);
    penscale = PAR(6);
    lifescale = PAR(7);
    pmin = PAR(8);
    Q0 = 34;
    MULT = [0.55 0.80 1.00 1.18 1.35];
    WSH = [0.18 0.27 0.30 0.17 0.08];
    KPIPE = 0.35*100^5/(220*40^1.85);
    n = MET(:, 7); press = MET(:, 8);
    V = MET(:, 9); d = MET(:, 10);
    capTot = MET(:, 12);
    artf = 0.65 ...
        + 0.35*(press + 1.013)/7.013;
    qleak = MET(:, 21)*leakscale ...
        .*(press + 1.013)/8.013;
    prated = MET(:, 11).*MET(:, 13) ...
        .*((press + 1.013)/8.513) ...
        .^0.286;
    Pavg = zeros(5760, 1);
    qmean = zeros(5760, 1);
    qpeak = zeros(5760, 1);
    for s = 1:5
      q = Q0*MULT(s)*dscale*artf ...
          + qleak;
      f = q./capTot;
      P = n.*prated.*(MET(:, 14) ...
          + MET(:, 15).*f ...
          + MET(:, 16).*f.^2) ...
          + 0.035*q;
      Pavg = Pavg + WSH(s)*P;
      qmean = qmean + WSH(s)*q;
      if s == 5, qpeak = q; end
    end
    spec = Pavg./qmean;
    dp = KPIPE*220*qpeak.^1.85 ...
        ./d.^5;
    puse = press - dp - 0.15;
    ride = V.*(press - 6.15) ...
        ./(1.013*qpeak);
    sig = 0.06*qpeak;
    z = (capTot - qpeak)./sig;
    phi = exp(-z.^2/2)/sqrt(2*pi);
    Phi = 0.5*(1 + erf(z/sqrt(2)));
    deficit = sig.*(phi ...
        - z.*(1 - Phi));
    capex = kscale*MET(:, 17);
    heatCredit = 0.55*0.45 ...
        *(Pavg - 0.035*qmean) ...
        *hours*0.04/0.92;
    energyNet = Pavg*hours*elec ...
        - heatCredit;
    maint = MET(:, 18).*capex ...
        + MET(:, 22);
    downtime = deficit*hours*2.2 ...
        *penscale;
    annual = energyNet + maint ...
        + downtime;
    oy = MET(:, 19)*lifescale/hours;
    rr = 1.07.^(-oy);
    nrep = floor(14.999./oy);
    repNPV = MET(:, 20).*rr ...
        .*(1 - rr.^nrep)./(1 - rr);
    repNPV = repNPV.*(nrep > 0);
    NPV = capex + ANN*annual + repNPV;
    feas = (capTot >= qpeak) ...
        .*(puse >= pmin) ...
        .*(ride >= 0.20) ...
        .*(spec <= 7.5);
    SC = [qpeak qmean Pavg spec ...
        puse ride deficit capex NPV ...
        annual energyNet maint ...
        downtime capTot - qpeak dp ...
        qleak artf oy feas ...
        heatCredit];
end

function d = searchCalc(MET, PAR, CON, ANN)
    % exact optimum over the menu
    % under CON; returns the
    % 12-column design row
    SC = scenCalc(MET, PAR, ANN);
    viol = (MET(:, 12) < SC(:, 1))*1 ...
        + (SC(:, 5) < PAR(8))*1 ...
        + (SC(:, 6) < CON(2))*1 ...
        + (SC(:, 4) > CON(3))*1 ...
        + (SC(:, 8) > CON(4))*1 ...
        + (SC(:, 9) > CON(5))*1 ...
        + (SC(:, 7) > CON(8))*1;
    if CON(6) > 0
      viol = viol ...
          + (MET(:, 1) ~= CON(6))*1;
    end
    if CON(7) > 0
      viol = viol ...
          + (MET(:, 6) ~= CON(7))*1;
    end
    if CON(9) > 0
      viol = viol ...
          + (MET(:, 12) - MET(:, 11) ...
          < SC(:, 1))*1;
    end
    if CON(10) > 0
      viol = viol ...
          + (MET(:, 3) < CON(10))*1;
    end
    if CON(1) == 1
      score = -SC(:, 9);
    elseif CON(1) == 2
      score = -SC(:, 8);
    else
      score = SC(:, 14);
    end
    [v, ix] = max(score ...
        - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [des(6) qpeak Pavg capex
    % NPV deficit spec]
    d = [MET(ix, 1:6) SC(ix, 1) ...
        SC(ix, 3) SC(ix, 8) ...
        SC(ix, 9) SC(ix, 7) ...
        SC(ix, 4)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:5760
      if MET(r, 1) == des(1) ...
          && MET(r, 2) == des(2) ...
          && MET(r, 3) == des(3) ...
          && MET(r, 4) == des(4) ...
          && MET(r, 5) == des(5) ...
          && MET(r, 6) == des(6)
        ix = r;
        break;
      end
    end
end
