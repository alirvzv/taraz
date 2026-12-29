% Industrial pumping-system design
% (step 989): the facilities and
% utilities thread already holds
% warehouse slotting, ASRS, order
% picking, cross-docking, hoist
% scheduling, AGV design, belt
% conveyor design (conveyor977.m),
% elevator traffic (lift969.m),
% industrial lighting design
% (lighting981.m), compressed-air
% design (compair985.m), NIOSH
% lifting, noise dose and WBGT heat
% stress, but no workflow asks the
% pumping-system design question --
% what pump type and unit count,
% what control strategy, what
% discharge-main diameter, what
% suction-tank elevation and what
% condition-monitoring programme
% serve a stated process-water
% demand at least whole-life cost,
% with duty-point head, preferred
% operating region, NPSH margin,
% pipe velocity and specific energy
% all proven.  That absent
% mechanism is this workflow.  The
% other candidate topics were
% already built: line balancing
% (linebalance.m), warehouse
% slotting and COI (slotting.m),
% QAP layout (qaplayout.m),
% preventive maintenance
% (prevmaint.m) and FMEA (fmea.m).
%
% Method, textbook: the U.S. DOE
% Improving Pumping System
% Performance sourcebook and
% Hydraulic Institute practice
% (ANSI/HI 9.6.1 rotodynamic pump
% NPSH margin; the preferred
% operating region, POR, taken as
% 70-120% of best-efficiency-point
% flow, with the lower bound
% relaxed to 50% at peak here as a
% stated project limit), with
% Tompkins et al., Facilities
% Planning, for the utilities-
% design setting.  The system curve
% is static head plus Darcy-
% Weisbach friction, Hsys(Q) = Hst
% + K Q^2, K from the Haaland
% explicit Moody friction factor at
% mean flow (commercial-steel
% roughness 0.045 mm, labelled
% standard value), pipe length and
% a stated minor-loss coefficient.
% Each pump curve is the stated
% parabola H = H0 - a q^2 through
% the BEP with shutoff head
% H0 = 1.25 Hbep (labelled typical
% value); parallel units share flow
% equally.  Efficiency follows the
% stated parabola in homologous
% flow ratio x = q/(s Qbep),
% eta = etaBep * deg * (1 - c
% (x-1)^2), clipped to [0.15, 0.92],
% deg the monitoring programme's
% degradation factor.  Affinity
% laws give the VFD speed ratio
% s = sqrt((Ht + a q^2)/H0) for
% target head Ht, floored at a
% stated minimum speed 0.40;
% throttle control runs at s = 1
% and burns the excess head across
% a valve; differential-pressure
% VFD holds Ht = Hsys + 4 m;
% flow-following VFD holds
% Ht = Hsys; the staging variant
% also chooses the running-unit
% count per demand state to
% minimise power at speed at most
% 1.  Wire power is rho g Q H /
% (etaPump etaMotor etaDrive) with
% drive efficiency 0.97 - 0.03(1-s)
% for VFD controls, 1 for throttle.
% NPSHa is atmospheric head minus
% vapour-pressure head at 55 C
% (15.76 kPa, standard steam-table
% value) plus tank elevation minus
% suction-line Darcy loss;
% NPSHr(q) = NPSHrBep (q/Qbep)^2
% (labelled approximation); the
% margin NPSHa/NPSHr must reach a
% stated project minimum 1.35 in
% every demand state under the
% running-unit count the control
% law chooses -- under staging a
% mid-demand single-unit state can
% bind harder than peak, and the
% witness simulation checks exactly
% that failure mode.  Capacity flow Qcap is the
% closed-form pump/system
% intersection at full speed;
% expected unmet flow at peak is a
% normal loss function on Qcap with
% a labelled CV of 0.05, priced at
% a synthetic downtime coefficient.
% Water at 55 C: rho = 986 kg/m3,
% nu = 0.51e-6 m2/s (standard
% values, labelled).
%
% Instance, synthetic and stated
% plainly: a process-water duty of
% 420 m3/h in the mean state over
% five demand states (multipliers
% 0.45/0.70/1.00/1.20/1.40 with
% time shares 0.15/0.25/0.32/0.18/
% 0.10), 6000 operating hours a
% year, static head 26 m, a 450 m
% discharge main, specific energy
% capped at a stated project limit
% of 0.14 kWh/m3, discharge
% velocity at peak at most 3.2 m/s,
% and peak per-unit flow between
% 50% and 120% of BEP flow.
% Design menu, enumerated exactly:
% five pump types (standard end-
% suction 220 m3/h at 38 m,
% premium high-efficiency 240 at
% 40, split-case 450 at 42,
% multistage high-head 160 at 55,
% legacy worn 200 at 36), four
% unit counts 1..4, four controls
% (throttle, VFD differential-
% pressure, VFD flow-following,
% VFD flow-following with
% staging), four main diameters
% 200/250/300/350 mm, four tank
% elevations -2/0/2/4 m and three
% monitoring programmes (none,
% vibration routes, continuous
% condition monitoring).  3840
% designs, so every design below is
% a proven optimum over the menu,
% not a heuristic.  Physical
% feasibility, always imposed:
% capacity flow at least peak
% demand, NPSH margin at least
% 1.35, peak flow ratio in
% [0.50, 1.20], specific energy at
% most 0.14 (the throttle and
% legacy rivals may ignore that
% cap; the small-main rival may
% ignore the velocity cap).  Ties
% go to the first design in
% enumeration order (pump type
% outermost, monitoring programme
% innermost).
%
% Costs, synthetic coefficients
% stated in the tables below: pump
% and installation and control per
% unit by type and control, main
% pipe per metre by diameter, tank
% elevation work, monitoring
% capital and fixed pipework and
% electrical work; annual energy,
% maintenance as a type fraction of
% capital plus control and
% programme fees, expected failure
% cost (programme failure rate per
% unit-year times a stated event
% cost) and the unmet-flow downtime
% charge.  Overhaul per unit at
% rated life hours times the
% programme life factor, discounted
% inside the horizon.  Horizon 15
% years at 7% discount.  NPV is
% capital plus annuity times annual
% cost plus overhaul NPV.
%
% Labelled approximations,
% measured by the witness: the
% five-state demand profile; equal
% load sharing; parabolic pump and
% efficiency curves; shutoff ratio
% 1.25; friction factor frozen at
% mean flow; NPSHr quadratic in
% flow; normal unmet flow with CV
% 0.05; degradation and failure-rate
% programme factors.  The witness
% simulates minute-by-minute
% stochastic demand, control speed
% and staging, cavitation minutes
% (NPSHa below 1.1 NPSHr) and
% capacity shortfall, and prices
% fouling growth and demand growth.
%
% Parts: (A) designs -- least NPV
% feasible, least capital, most
% capacity margin under a 280k
% capital budget, least NPV strict
% (N-1 covers peak inside the POR,
% NPSH margin at least 1.80),
% least NPV with downtime and
% failure price zero, fouling-proof
% redesign (friction scale 1.6),
% redesign at demand +25%;
% sensitivity pairs; (B) ladders
% -- demand scale, electricity
% price, operating hours, fouling
% scale, static head, downtime and
% failure price; (C) rivals --
% rule-of-thumb design, least
% capital, best throttle ignoring
% the specific-energy cap, best
% standard end-suction, best legacy
% ignoring the cap, best without a
% monitoring programme, best
% differential-pressure VFD, best
% main of 250 mm or less ignoring
% the velocity cap, chosen; (D)
% type, control, pipe, tank,
% programme, demand-state and
% instance tables; (E) chosen
% summary with cost breakdown,
% duty quantities, cashflow and
% one-at-a-time sensitivities; (F)
% single-dimension toggles from
% the chosen design; (G) robustness
% -- electricity doubled, 8000
% hours, fouling scale 1.8, demand
% +15%, capital 40% dearer,
% downtime price tripled, life 0.6,
% static head 32 m, each with
% redesign and regret; (H) ten best
% feasible designs; (I) enumeration
% identities; (J) capital-budget
% curve for most capacity margin.
%
% Interpreter gap: Taraz has no
% pump-curve, NPSH, affinity-law or
% Darcy-Weisbach builtin, so the
% DOE/HI model, the design
% enumeration and the searches are
% the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

Q0 = 420; HOURS0 = 6000;
DISC = 0.07; HOR = 15;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
NC = [1 2 3 4];
PD = [0.20 0.25 0.30 0.35];
PDC = [140 180 230 290];
ZV = [-2 0 2 4];
ZC = [0 6000 14000 24000];
% type rows: BEP flow m3/h, BEP
% head m, BEP efficiency, NPSHr at
% BEP m, unit cost, rated life h,
% efficiency-curve c, maintenance
% fraction of capital, installation
% per unit, overhaul per unit,
% motor efficiency
TYP = [220 240 450 160 200; ...
       38 40 42 55 36; ...
       0.78 0.84 0.86 0.72 0.62; ...
       4.5 4.0 5.5 3.5 6.0; ...
       18000 26000 42000 24000 11000; ...
       60000 70000 80000 65000 40000; ...
       0.55 0.45 0.40 0.65 0.80; ...
       0.030 0.028 0.026 0.034 0.050; ...
       4000 4500 7000 4000 3000; ...
       6000 7500 12000 8000 5000; ...
       0.93 0.945 0.95 0.92 0.90];
% control rows: capital per unit,
% annual fee per unit
CTRL = [0 6500 7500 9000; ...
        0 300 350 450];
% programme rows: degradation
% factor, failure rate per
% unit-year, capital, annual fee,
% life factor
POL = [0.94 0.98 1.0; ...
       0.35 0.18 0.10; ...
       0 8000 18000; ...
       0 3500 7000; ...
       0.8 1.0 1.15];
PAR0 = [1 0.18 6000 1 1 1 1 26];
% PAR: demand scale, electricity
% price, hours, capital scale,
% fouling scale, downtime price
% scale, life scale, static head m

% Darcy-Weisbach coefficients at
% mean flow, Haaland friction
KP = zeros(1, 4);
FP = zeros(1, 4);
for pd = 1:4
  D = PD(pd);
  A = pi*D*D/4;
  v = Q0/(3600*A);
  Re = v*D/0.51e-6;
  f = (-1.8*log10((4.5e-5/D/3.7)^1.11 ...
      + 6.9/Re))^(-2);
  FP(pd) = f;
  KP(pd) = (f*450/D + 8) ...
      /(2*9.81*(3600*A)^2);
end
Ds = 0.30;
As = pi*Ds*Ds/4;
vs = Q0/(3600*As);
Res = vs*Ds/0.51e-6;
fs = (-1.8*log10((4.5e-5/Ds/3.7)^1.11 ...
    + 6.9/Res))^(-2);
KS = (fs*30/Ds + 4)/(2*9.81*(3600*As)^2);

% exact enumeration of the menu
% MET columns: ti nc ci pd zi pi
% N Qbep Hbep H0 acoef etaBep
% npshBep ccurve motor capexBase
% maintFrac lifeH overhaulTot deg
% failRate polAnnual lifefac Kpipe
% z ctrlAnnualTot pdiam
MET = zeros(3840, 27);
r = 0;
for ti = 1:5
  for nc = 1:4
    for ci = 1:4
      for pd = 1:4
        for zi = 1:4
          for pi = 1:3
            r = r + 1;
            n = NC(nc);
            Qb = TYP(1, ti);
            Hb = TYP(2, ti);
            H0 = 1.25*Hb;
            capexBase = n*(TYP(5, ti) ...
                + TYP(9, ti) ...
                + CTRL(1, ci)) ...
                + 450*PDC(pd) + ZC(zi) ...
                + POL(3, pi) + 7000;
            MET(r, :) = [ti nc ci pd ...
                zi pi n Qb Hb H0 ...
                (H0 - Hb)/Qb^2 ...
                TYP(3, ti) TYP(4, ti) ...
                TYP(7, ti) TYP(11, ti) ...
                capexBase TYP(8, ti) ...
                TYP(6, ti) ...
                n*TYP(10, ti) ...
                POL(1, pi) POL(2, pi) ...
                POL(4, pi) POL(5, pi) ...
                KP(pd) ZV(zi) ...
                n*CTRL(2, ci) PD(pd)];
          end
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, PAR0, ANN, KS);
feas0 = SC0(:, 20);
hdr = [5 4 4 4 4 3 nDes sum(feas0) ...
       Q0 HOURS0 ANN HOR DISC 26 ...
       0.14 1.35 450 55];
for j = 1:18, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj marginMin specMax
% capexMax npvMax tiReq piReq
% defMax strict ciReq pdMax velMax]
% obj 1 min NPV, 2 min capital,
% 3 max capacity margin
% req 0 any, else exact index;
% pdMax 0 any, else main index at
% most that
% row: [mode des(6) Qpeak Pavg
% capex NPV deficit spec]
desRows = zeros(7, 13);
for mode = 1:7
  PAR = PAR0;
  CON = [1 1.35 0.14 1e18 1e18 ...
         0 0 1e9 0 0 0 3.2];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON = [3 1.35 0.14 280000 1e18 ...
           0 0 1e9 0 0 0 3.2];
  end
  if mode == 4
    CON(2) = 1.80; CON(9) = 1;
  end
  if mode == 5, PAR(6) = 0; end
  if mode == 6, PAR(5) = 1.6; end
  if mode == 7, PAR(1) = 1.25; end
  d = searchCalc(MET, PAR, CON, ANN, KS);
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
% row: [dscale elec des(6) Qpeak
% capex NPV deficit]
pairs = [0.9 0.27; 1.1 0.09; ...
         1.25 0.27; 0.8 0.09];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1);
  PAR(2) = pairs(a, 2);
  CON = [1 1.35 0.14 1e18 1e18 ...
         0 0 1e9 0 0 0 3.2];
  d = searchCalc(MET, PAR, CON, ANN, KS);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:6) d(7) d(9) d(10) d(11)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value des(6) Qpeak capex
% NPV deficit]
ladVals = [0.8 0.9 1 1.1 1.25; ...
           0 0.09 0.18 0.27 0.36; ...
           3000 4500 6000 7500 9000; ...
           0.7 1 1.3 1.6 2; ...
           20 23 26 29 32; ...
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
    CON = [1 1.35 0.14 1e18 1e18 ...
           0 0 1e9 0 0 0 3.2];
    d = searchCalc(MET, PAR, CON, ANN, KS);
    row = [val d(1:6) d(7) d(9) ...
           d(10) d(11)];
    for j = 1:11, k = k + 1; V_(k) = row(j); end
  end
end

% ---------- (C) rivals ----------
% row: [kind des(6) Qpeak Pavg
% capex NPV deficit spec]
% kind 1 rule of thumb: split-case
% pair sized for peak plus 30%
% (2 x 450 m3/h BEP against 588
% peak), fixed-speed throttle,
% main by 2.5 m/s at peak rounded
% to the menu (300 mm), tank at
% grade, no monitoring programme
ruleDes = [3 2 1 3 2 1];
for kind = 1:9
  CON = [1 1.35 0.14 1e18 1e18 ...
         0 0 1e9 0 0 0 3.2];
  if kind == 1
    ix = findDesign(MET, ruleDes);
    d = rowOf(MET, SC0, ix);
  elseif kind == 9
    d = rowOf(MET, SC0, idxCh);
  else
    if kind == 2, CON(1) = 2; end
    if kind == 3
      CON(10) = 1; CON(3) = 1e9;
    end
    if kind == 4, CON(6) = 1; end
    if kind == 5
      CON(6) = 5; CON(3) = 1e9;
    end
    if kind == 6, CON(7) = 1; end
    if kind == 7, CON(10) = 2; end
    if kind == 8
      CON(11) = 2; CON(12) = 1e9;
    end
    d = searchCalc(MET, PAR0, CON, ANN, KS);
  end
  row = [kind d];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% type row: [ti Qbep Hbep etaBep
% npshBep cost life c maintFrac
% motor]
for ti = 1:5
  row = [ti TYP(1, ti) TYP(2, ti) ...
      TYP(3, ti) TYP(4, ti) ...
      TYP(5, ti) TYP(6, ti) ...
      TYP(7, ti) TYP(8, ti) ...
      TYP(11, ti)];
  for j = 1:10, k = k + 1; V_(k) = row(j); end
end
% control row: [ci capexUnit
% annualUnit dpMargin staging]
for ci = 1:4
  row = [ci CTRL(1, ci) CTRL(2, ci) ...
      4*(ci == 2) (ci == 4)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% pipe row: [pd D costPerM Kpipe
% friction velPeak]
for pd = 1:4
  row = [pd PD(pd) PDC(pd) KP(pd) ...
      FP(pd) ...
      Q0*1.4/(3600*3.14159265358979 ...
      *PD(pd)^2/4)];
  for j = 1:6, k = k + 1; V_(k) = row(j); end
end
% tank row: [zi z cost npshaAtPeak]
for zi = 1:4
  row = [zi ZV(zi) ZC(zi) ...
      101325/(986*9.81) ...
      - 15760/(986*9.81) + ZV(zi) ...
      - KS*(Q0*1.4)^2];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% programme row: [pi deg failRate
% capex annual lifefac]
for pi = 1:3
  row = [pi POL(1, pi) POL(2, pi) ...
      POL(3, pi) POL(4, pi) ...
      POL(5, pi)];
  for j = 1:6, k = k + 1; V_(k) = row(j); end
end
% demand state row: [s mult share
% flow]
MULT = [0.45 0.70 1.00 1.20 1.40];
WSH = [0.15 0.25 0.32 0.18 0.10];
for s = 1:5
  row = [s MULT(s) WSH(s) ...
      Q0*MULT(s)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% instance row
row = [Q0 HOURS0 ANN 26 0.14 ...
    1.35 450 sum(MULT.*WSH) ...
    KS 3.2];
for j = 1:10, k = k + 1; V_(k) = row(j); end

% ---------- (E) chosen summary ----
ch = SC0(idxCh, :);
% row: [Qpeak Qmean Pavg spec
% margin xpk deficit capex NPV
% annual energyKwh Qcap HsysPk
% npsha npshr]
row = [ch(1) ch(2) ch(3) ch(4) ...
    ch(5) ch(6) ch(7) ch(8) ch(9) ...
    ch(10) ch(3)*HOURS0 ch(15) ...
    ch(16) ch(17) ch(18)];
for j = 1:15, k = k + 1; V_(k) = row(j); end
% capital breakdown: [pumps
% controls pipe tank programme
% fixed] -- five slots: pumps and
% controls combined per unit is
% split here
tiCh = desCh(1); ciCh = desCh(3);
piCh = desCh(6);
nCh = MET(idxCh, 7);
row = [nCh*(TYP(5, tiCh) ...
        + TYP(9, tiCh) ...
        + CTRL(1, ciCh)) ...
    450*PDC(desCh(4)) ...
    ZC(desCh(5)) POL(3, piCh) 7000];
for j = 1:5, k = k + 1; V_(k) = row(j); end
% annual breakdown: [energy maint
% failure downtime]
row = [ch(11) ch(12) ch(13) ...
    ch(14)];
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
      && abs(yr/ch(19) ...
          - round(yr/ch(19))) < 1e-9 ...
      && yr < 15
    cost = cost + MET(idxCh, 19);
  end
  dsc = cost*(1 + DISC)^(-yr);
  cum = cum + dsc;
  row = [yr cost dsc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% one-at-a-time sensitivities of
% the chosen design
% row: [case Qpeak NPV deficit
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
  if cs == 8, PAR(8) = 32; end
  SCc = scenCalc(MET, PAR, ANN, KS);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 9) SCc(idxCh, 7) ...
      SCc(idxCh, 20)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end

% ---------- (F) toggles ----------
% row: [id feasFlag des(6) Qpeak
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
  if id == 8, d(4) = d(4) - 1; end
  if id == 9, d(4) = d(4) + 1; end
  if id == 10, d(5) = d(5) + 1; end
  if id == 11, d(6) = d(6) - 1; end
  if id == 12, d(6) = d(6) + 1; end
  tog(id, :) = d;
end
for id = 1:12
  d = tog(id, :);
  valid = d(1) >= 1 && d(1) <= 5 ...
      && d(2) >= 1 && d(2) <= 4 ...
      && d(3) >= 1 && d(3) <= 4 ...
      && d(4) >= 1 && d(4) <= 4 ...
      && d(5) >= 1 && d(5) <= 4 ...
      && d(6) >= 1 && d(6) <= 3;
  if valid
    ix = findDesign(MET, d);
    row = [id SC0(ix, 20) d ...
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
  if cs == 8, PAR(8) = 32; end
  SCc = scenCalc(MET, PAR, ANN, KS);
  CON = [1 1.35 0.14 1e18 1e18 ...
         0 0 1e9 0 0 0 3.2];
  d = searchCalc(MET, PAR, CON, ANN, KS);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 9) SCc(idxCh, 20) ...
      d(1:6) d(10) ...
      SCc(idxCh, 9) - d(10) ...
      SCc(idxCh, 7)];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) top ten ----------
% row: [rank des(6) capex NPV
% dNPV Qpeak deficit]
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
% NPVch QpkCh defCh]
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
% maxQcapAll minSpecFeas]
row = [min(feasNpv) max(feasNpv) ...
    min(SC0(feas0 == 1, 1)) ...
    max(SC0(feas0 == 1, 1)) ...
    min(SC0(feas0 == 1, 8)) ...
    max(SC0(:, 15)) ...
    min(SC0(feas0 == 1, 4))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -----
% most capacity margin under a
% capital budget
% row: [budget des(6) capex NPV
% Qpeak deficit]
buds = [200000 240000 280000 ...
        320000 380000 450000];
for a = 1:6
  CON = [3 1.35 0.14 buds(a) 1e18 ...
         0 0 1e9 0 0 0 3.2];
  d = searchCalc(MET, PAR0, CON, ANN, KS);
  row = [buds(a) d(1:6) d(9) ...
      d(10) d(7) d(11)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function SC = scenCalc(MET, PAR, ANN, KS)
    % scenario metrics for every
    % design; columns: Qpeak Qmean
    % Pavg spec margin xpk deficit
    % capex NPV annual energy maint
    % failure downtime Qcap HsysPk
    % npsha npshr overhaulYears feas
    % velPeak
    dscale = PAR(1); elec = PAR(2);
    hours = PAR(3); kscale = PAR(4);
    foul = PAR(5); penscale = PAR(6);
    lifescale = PAR(7);
    hst = PAR(8);
    Q0 = 420;
    MULT = [0.45 0.70 1.00 1.20 1.40];
    WSH = [0.15 0.25 0.32 0.18 0.10];
    n = MET(:, 7);
    ci = MET(:, 3);
    Qb = MET(:, 8);
    H0 = MET(:, 10);
    acoef = MET(:, 11);
    K = MET(:, 24)*foul;
    marginMin = 1e9*ones(3840, 1);
    Pavg = zeros(3840, 1);
    Qmean = zeros(3840, 1);
    Qpeak = zeros(3840, 1);
    HsysPk = zeros(3840, 1);
    for s = 1:5
      Q = Q0*MULT(s)*dscale;
      Hsys = hst + K*Q^2;
      Ht = Hsys + 4*(ci == 2);
      % all installed units running
      q = Q./n;
      sv = sqrt(max(Ht + acoef.*q.^2, 0) ...
          ./H0);
      se = max(sv, 0.40);
      se = se.*(ci ~= 1) + (ci == 1);
      H = se.^2.*H0 - acoef.*q.^2;
      x = q./(se.*Qb);
      eta = MET(:, 12).*MET(:, 20) ...
          .*(1 - MET(:, 14).*(x - 1).^2);
      eta = min(max(eta, 0.15), 0.92);
      ed = (ci == 1) ...
          + (ci ~= 1).*(0.97 - 0.03*(1 - se));
      P = 986*9.81*(Q/3600).*H ...
          ./(1000*eta.*MET(:, 15).*ed);
      % staging control: best running
      % count at speed at most 1
      Pbest = 1e18*ones(3840, 1);
      rbest = n;
      for r = 1:4
        qr = Q/r;
        svr = sqrt(max(Ht ...
            + acoef*qr^2, 0)./H0);
        ser = max(svr, 0.40);
        Hr = ser.^2.*H0 - acoef*qr^2;
        xr = qr./(ser.*Qb);
        etar = MET(:, 12).*MET(:, 20) ...
            .*(1 - MET(:, 14) ...
            .*(xr - 1).^2);
        etar = min(max(etar, 0.15), 0.92);
        edr = 0.97 - 0.03*(1 - ser);
        Pr = 986*9.81*(Q/3600).*Hr ...
            ./(1000*etar.*MET(:, 15).*edr);
        valid = (ci == 4).*(r <= n) ...
            .*(svr <= 1);
        upd = valid.*(Pr < Pbest);
        rbest = rbest.*(1 - upd) ...
            + r*upd;
        Pbest = Pbest.*(1 - valid) ...
            + min(Pbest, Pr).*valid;
      end
      P = P.*(ci ~= 4) ...
          + (ci == 4).*(Pbest.*(Pbest < 1e17) ...
          + P.*(Pbest >= 1e17));
      rrun = n.*(ci ~= 4) ...
          + rbest.*(ci == 4);
      npshaS = 101325/(986*9.81) ...
          - 15760/(986*9.81) ...
          + MET(:, 25) - KS*Q^2;
      npshrS = MET(:, 13) ...
          .*((Q./rrun)./Qb).^2;
      marginMin = min(marginMin, ...
          npshaS./npshrS);
      Pavg = Pavg + WSH(s)*P;
      Qmean = Qmean + WSH(s)*Q;
      if s == 5
        Qpeak = Q*ones(3840, 1);
        HsysPk = Hsys;
      end
    end
    spec = Pavg./Qmean;
    xpk = (Qpeak./n)./Qb;
    Qcap = sqrt(max(H0 - hst, 0) ...
        ./(acoef./n.^2 + K));
    sig = 0.05*Qpeak;
    z = (Qcap - Qpeak)./sig;
    phi = exp(-z.^2/2)/sqrt(2*pi);
    Phi = 0.5*(1 + erf(z/sqrt(2)));
    deficit = sig.*(phi ...
        - z.*(1 - Phi));
    npsha = 101325/(986*9.81) ...
        - 15760/(986*9.81) + MET(:, 25) ...
        - KS*Qpeak.^2;
    npshr = MET(:, 13).*xpk.^2;
    margin = marginMin;
    vel = Qpeak ...
        ./(3600*pi*MET(:, 27).^2/4);
    capex = kscale*MET(:, 16);
    energy = Pavg*hours*elec;
    maint = MET(:, 17).*capex ...
        + MET(:, 22) + MET(:, 26);
    failure = n.*MET(:, 21)*9000 ...
        *penscale;
    downtime = deficit*hours*1.8 ...
        *penscale;
    annual = energy + maint + failure ...
        + downtime;
    oy = MET(:, 18).*MET(:, 23) ...
        *lifescale/hours;
    rr = 1.07.^(-oy);
    nrep = floor(14.999./oy);
    repNPV = MET(:, 19).*rr ...
        .*(1 - rr.^nrep)./(1 - rr);
    repNPV = repNPV.*(nrep > 0);
    NPV = capex + ANN*annual + repNPV;
    feas = (Qcap >= Qpeak) ...
        .*(margin >= 1.35) ...
        .*(xpk <= 1.20).*(xpk >= 0.50) ...
        .*(spec <= 0.14).*(vel <= 3.2);
    SC = [Qpeak Qmean Pavg spec ...
        margin xpk deficit capex NPV ...
        annual energy maint failure ...
        downtime Qcap HsysPk npsha ...
        npshr oy feas vel];
end

function d = searchCalc(MET, PAR, CON, ANN, KS)
    % exact optimum over the menu
    % under CON; returns the
    % 12-column design row
    SC = scenCalc(MET, PAR, ANN, KS);
    viol = (SC(:, 15) < SC(:, 1))*1 ...
        + (SC(:, 5) < CON(2))*1 ...
        + (SC(:, 6) > 1.20)*1 ...
        + (SC(:, 6) < 0.50)*1 ...
        + (SC(:, 4) > CON(3))*1 ...
        + (SC(:, 21) > CON(12))*1 ...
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
    if CON(10) > 0
      viol = viol ...
          + (MET(:, 3) ~= CON(10))*1;
    end
    if CON(11) > 0
      viol = viol ...
          + (MET(:, 4) > CON(11))*1;
    end
    if CON(9) > 0
      n = MET(:, 7);
      Qcap1 = sqrt(max(MET(:, 10) ...
          - PAR(8), 0) ...
          ./(MET(:, 11)./max(n - 1, 1).^2 ...
          + MET(:, 24)*PAR(5)));
      viol = viol + (n < 2)*1 ...
          + (Qcap1 < SC(:, 1))*1 ...
          + (SC(:, 6).*n./max(n - 1, 1) ...
          > 1.20)*1;
    end
    if CON(1) == 1
      score = -SC(:, 9);
    elseif CON(1) == 2
      score = -SC(:, 8);
    else
      score = SC(:, 15) - SC(:, 1);
    end
    [v, ix] = max(score ...
        - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [des(6) Qpeak Pavg capex
    % NPV deficit spec]
    d = [MET(ix, 1:6) SC(ix, 1) ...
        SC(ix, 3) SC(ix, 8) ...
        SC(ix, 9) SC(ix, 7) ...
        SC(ix, 4)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:3840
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
