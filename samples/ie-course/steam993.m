% Industrial steam-system design
% (step 993): the facilities and
% utilities thread already holds
% warehouse slotting, ASRS, order
% picking, cross-docking, hoist
% scheduling, AGV design, belt
% conveyor design (conveyor977.m),
% elevator traffic (lift969.m),
% industrial lighting design
% (lighting981.m), compressed-air
% design (compair985.m), pumping-
% system design (pump989.m), NIOSH
% lifting, noise dose and WBGT heat
% stress, but no workflow asks the
% steam-system design question --
% what boiler type and unit count,
% at what steam pressure, with what
% distribution-main diameter, what
% trap/condensate/water-treatment
% programme and what blowdown and
% flash-steam heat recovery serve a
% stated process-heat demand at
% least whole-life cost, with steam
% temperature, main velocity and
% pressure drop, specific fuel use
% and capacity all proven.  That
% absent mechanism is this
% workflow.
%
% Method, textbook: the U.S. DOE
% Improving Steam System Performance
% sourcebook and ASME steam-table
% practice, with Tompkins et al.,
% Facilities Planning, for the
% utilities-design setting.  Steam
% properties at the four menu
% pressures are labelled steam-
% table values (saturation
% temperature, liquid and vapour
% enthalpy, specific volume).
% Process steam condensed follows
% the latent heat at the chosen
% pressure; the insulated main
% loses heat at a stated overall
% coefficient on pipe surface and
% that loss condenses extra steam;
% failed-trap leakage under the
% management programme inflates
% generation by 1/(1-leak).
% Boilers stage: the fewest units
% that cover generation run, at
% load fraction lf, with part-load
% efficiency etaFull*(1-c(1-lf)^2)
% (labelled curve).  Feedwater
% enthalpy mixes returned
% condensate at 85 C (hf 356 kJ/kg,
% labelled) with makeup at 15 C
% (63 kJ/kg) at the programme
% return fraction; blowdown is the
% feedwater fraction 1/COC at the
% programme cycles of concentration;
% recovery preheats feedwater by a
% stated fraction of blowdown heat
% above feedwater enthalpy plus a
% stated flash-steam term.
% Fuel power is mGen*(hg-hFeed)/eta.
% Main velocity at peak uses the
% specific volume; main pressure
% drop is Darcy friction with a
% stated factor 0.02 at peak
% density 1/vg.  Expected unmet
% generation at peak is a normal
% loss function on installed
% capacity with a labelled CV of
% 0.05, priced at a synthetic
% downtime coefficient.  Carbon
% factors are labelled: natural
% gas 0.202 and grid electricity
% 0.45 kg CO2 per kWh.
%
% Instance, synthetic and stated
% plainly: a process-heat duty of
% 6 MW in the mean state over five
% demand states (multipliers
% 0.45/0.70/1.00/1.20/1.40 with
% time shares 0.15/0.25/0.32/0.18/
% 0.10), 6000 operating hours a
% year, a 600 m distribution main,
% process steam at least 150 C,
% specific fuel use at most a
% stated project limit of 1.50 kW
% fuel per kW delivered, main
% velocity at peak at most 40 m/s
% and main pressure drop at peak
% at most 10% of steam pressure.
% Design menu, enumerated exactly:
% five boiler types (standard
% firetube 6 t/h at 80% full-load
% efficiency, premium firetube
% with economiser 8 t/h at 86%,
% watertube 12 t/h at 88%,
% electric 4 t/h at 98%, legacy
% worn 5 t/h at 72%), four unit
% counts 1..4, four steam
% pressures 3/5/10/15 bar absolute,
% four main diameters
% 150/200/250/300 mm, three
% management programmes (none:
% 12% trap leakage, 45% condensate
% return, 8 cycles; annual trap
% survey: 5%, 70%, 12; continuous
% monitoring: 2%, 85%, 16) and
% three heat-recovery options
% (none, blowdown heat exchanger,
% blowdown exchanger plus flash-
% steam recovery).  2880 designs,
% so every design below is a proven
% optimum over the menu, not a
% heuristic.  Physical feasibility,
% always imposed: saturation
% temperature at least 150 C,
% capacity at least peak
% generation, velocity and pressure
% drop inside the stated limits,
% specific fuel use at most 1.50
% (the legacy and no-programme
% rivals may ignore that cap; the
% small-main rival may ignore the
% velocity and pressure-drop caps).
% Ties go to the first design in
% enumeration order (boiler type
% outermost, heat recovery
% innermost).
%
% Costs, synthetic coefficients
% stated in the tables below:
% boiler and installation per unit
% by type, main per metre by
% diameter, programme and recovery
% capital and fixed boiler-house
% work; annual fuel or electricity,
% maintenance as a type fraction of
% capital plus programme and
% recovery fees, makeup water and
% treatment and disposal, expected
% failure cost (programme failure
% rate per unit-year times a stated
% event cost), the unmet-steam
% downtime charge and a carbon
% charge at the scenario price.
% Overhaul per unit at rated life
% hours times the programme life
% factor, discounted inside the
% horizon.  Horizon 15 years at 7%
% discount.  NPV is capital plus
% annuity times annual cost plus
% overhaul NPV.
%
% Labelled approximations,
% measured by the witness: the
% five-state demand profile;
% part-load efficiency curve;
% trap leakage as a generation
% fraction; feedwater mixing and
% flash-recovery terms; main heat
% loss at a frozen coefficient;
% Darcy factor 0.02; normal unmet
% steam with CV 0.05; programme
% failure rates.  The witness
% simulates minute-by-minute
% stochastic demand, boiler staging
% and capacity-limited delivery, and
% prices demand growth and
% insulation degradation.
%
% Parts: (A) designs -- least NPV
% feasible, least capital, most
% capacity margin under a 1.2M
% capital budget, least NPV strict
% (N-1 covers peak generation),
% least NPV with downtime and
% failure price zero, insulation-
% degraded redesign (main-loss
% scale 1.8), redesign at demand
% +25%; sensitivity pairs;
% (B) ladders -- demand scale, gas
% price, operating hours, main-loss
% scale, downtime and failure
% price, carbon price; (C) rivals
% -- rule-of-thumb design, least
% capital, best legacy ignoring the
% specific-fuel cap, best standard
% firetube, best electric, best
% without a management programme
% ignoring the cap, best without
% heat recovery, best main of
% 250 mm or less ignoring the
% velocity and pressure-drop caps,
% chosen; (D) type, pressure, pipe,
% programme, recovery, demand-state
% and instance tables; (E) chosen
% summary with cost breakdown,
% duty quantities, cashflow and
% one-at-a-time sensitivities;
% (F) single-dimension toggles from
% the chosen design; (G) robustness
% -- gas price doubled, 8000 hours,
% demand +15%, capital 40% dearer,
% downtime price tripled, life 0.6,
% main-loss scale 1.8, carbon price
% 80, each with redesign and
% regret; (H) ten best feasible
% designs; (I) enumeration
% identities; (J) capital-budget
% curve for most capacity margin.
%
% Interpreter gap: Taraz has no
% steam-table, boiler part-load,
% trap-leakage or blowdown builtin,
% so the DOE steam model, the
% design enumeration and the
% searches are the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

Q0 = 6; HOURS0 = 6000;
DISC = 0.07; HOR = 15;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
NC = [1 2 3 4];
PD = [0.15 0.20 0.25 0.30];
PDC = [260 340 430 540];
% type rows: unit capacity t/h,
% full-load efficiency, part-load
% curve c, unit cost, rated life h,
% maintenance fraction of capital,
% installation per unit, overhaul
% per unit, fuel index (0 gas,
% 1 electric)
TYP = [6 8 12 4 5; ...
       0.80 0.86 0.88 0.98 0.72; ...
       0.10 0.08 0.06 0.01 0.14; ...
       180000 260000 420000 ...
           120000 90000; ...
       80000 90000 100000 60000 ...
           50000; ...
       0.030 0.028 0.026 0.015 ...
           0.050; ...
       30000 35000 50000 15000 ...
           20000; ...
       25000 30000 45000 8000 ...
           18000; ...
       0 0 0 1 0];
% pressure rows: bar absolute,
% saturation temperature C, hf
% kJ/kg, hg kJ/kg, vg m3/kg
% (labelled steam-table values)
PRT = [3 5 10 15; ...
       133.5 151.8 179.9 198.3; ...
       561.5 640.3 762.8 844.9; ...
       2725.3 2748.7 2778.1 2796.4; ...
       0.6058 0.3749 0.1944 0.1312];
% programme rows: trap-leakage
% fraction, condensate return
% fraction, cycles of
% concentration, capital, annual
% fee, failure rate per unit-year,
% life factor
POL = [0.12 0.05 0.02; ...
       0.45 0.70 0.85; ...
       8 12 16; ...
       0 25000 55000; ...
       0 9000 18000; ...
       0.30 0.16 0.09; ...
       0.85 1.0 1.1];
% recovery rows: blowdown heat
% recovery fraction, flash-steam
% fraction, capital, annual fee
REC = [0 0.70 0.70; ...
       0 0 0.06; ...
       0 18000 42000; ...
       0 1200 2500];
PAR0 = [1 0.045 6000 1 1 1 1 0];
% PAR: demand scale, gas price
% per kWh, hours, capital scale,
% downtime and failure price scale,
% life scale, main-loss scale,
% carbon price per tonne

% exact enumeration of the menu
% MET columns: ti nc pri pd pi ri
% n capUnit etaFull cpart fuelIdx
% maintFrac lifeH overhaulTot
% capexBase leak ret coc polAnnual
% failRate lifefac bdrec flash
% recAnnual P Tsat hf hg vg pdiam
MET = zeros(2880, 30);
r = 0;
for ti = 1:5
  for nc = 1:4
    for pri = 1:4
      for pd = 1:4
        for pi = 1:3
          for ri = 1:3
            r = r + 1;
            n = NC(nc);
            capexBase = n*(TYP(4, ti) ...
                + TYP(7, ti)) ...
                + 600*PDC(pd) ...
                + POL(4, pi) ...
                + REC(3, ri) + 25000;
            MET(r, :) = [ti nc pri pd ...
                pi ri n TYP(1, ti) ...
                TYP(2, ti) TYP(3, ti) ...
                TYP(9, ti) TYP(6, ti) ...
                TYP(5, ti) ...
                n*TYP(8, ti) capexBase ...
                POL(1, pi) POL(2, pi) ...
                POL(3, pi) POL(5, pi) ...
                POL(6, pi) POL(7, pi) ...
                REC(1, ri) REC(2, ri) ...
                REC(4, ri) PRT(1, pri) ...
                PRT(2, pri) PRT(3, pri) ...
                PRT(4, pri) PRT(5, pri) ...
                PD(pd)];
          end
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, PAR0, ANN);
feas0 = SC0(:, 22);
hdr = [5 4 4 4 3 3 nDes sum(feas0) ...
       Q0 HOURS0 ANN HOR DISC 150 ...
       1.50 600 40 0.10];
for j = 1:18, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj specMax capexMax
% npvMax tiReq piReq riReq strict
% pdMax dpFracMax velMax tsatMin]
% obj 1 min NPV, 2 min capital,
% 3 max capacity margin;
% req 0 any, else exact index;
% pdMax 0 any, else main index at
% most that
% row: [mode des(6) mpeak fuelMW
% capex NPV deficit spec]
desRows = zeros(7, 13);
for mode = 1:7
  PAR = PAR0;
  CON = [1 1.50 1e18 1e18 0 0 0 0 ...
         0 0.10 40 150];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON = [3 1.50 1200000 1e18 0 0 ...
           0 0 0 0.10 40 150];
  end
  if mode == 4, CON(8) = 1; end
  if mode == 5, PAR(5) = 0; end
  if mode == 6, PAR(7) = 1.8; end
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
mpeakCh = desRows(1, 8);
defCh = desRows(1, 12);

% sensitivity pairs (demand scale,
% gas price)
% row: [dscale gas des(6) mpeak
% capex NPV deficit]
pairs = [0.9 0.09; 1.1 0.0225; ...
         1.25 0.09; 0.8 0.0225];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1);
  PAR(2) = pairs(a, 2);
  CON = [1 1.50 1e18 1e18 0 0 0 0 ...
         0 0.10 40 150];
  d = searchCalc(MET, PAR, CON, ANN);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:6) d(7) d(9) d(10) d(11)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value des(6) mpeak capex
% NPV deficit]
ladVals = [0.8 0.9 1 1.1 1.25; ...
           0 0.0225 0.045 0.09 0.18; ...
           3000 4500 6000 7500 9000; ...
           0.5 1 1.5 2 3; ...
           0 0.5 1 2 3; ...
           0 25 50 80 150];
for lad = 1:6
  for a = 1:5
    PAR = PAR0;
    val = ladVals(lad, a);
    if lad == 1, PAR(1) = val; end
    if lad == 2, PAR(2) = val; end
    if lad == 3, PAR(3) = val; end
    if lad == 4, PAR(7) = val; end
    if lad == 5, PAR(5) = val; end
    if lad == 6, PAR(8) = val; end
    CON = [1 1.50 1e18 1e18 0 0 0 0 ...
           0 0.10 40 150];
    d = searchCalc(MET, PAR, CON, ANN);
    row = [val d(1:6) d(7) d(9) ...
           d(10) d(11)];
    for j = 1:11, k = k + 1; V_(k) = row(j); end
  end
end

% ---------- (C) rivals ----------
% row: [kind des(6) mpeak fuelMW
% capex NPV deficit spec]
% kind 1 rule of thumb: standard
% firetube trio sized for peak
% plus 30% (3 x 6 t/h against a
% peak generation near 17 t/h at
% that design's own leakage), the
% default 10 bar, main by the
% 25 m/s rule rounded to the menu
% (250 mm), no management
% programme, no heat recovery
ruleDes = [1 3 3 3 1 1];
for kind = 1:9
  CON = [1 1.50 1e18 1e18 0 0 0 0 ...
         0 0.10 40 150];
  if kind == 1
    ix = findDesign(MET, ruleDes);
    d = rowOf(MET, SC0, ix);
  elseif kind == 9
    d = rowOf(MET, SC0, idxCh);
  else
    if kind == 2, CON(1) = 2; end
    if kind == 3
      CON(5) = 5; CON(2) = 1e9;
    end
    if kind == 4, CON(5) = 1; end
    if kind == 5, CON(5) = 4; end
    if kind == 6
      CON(6) = 1; CON(2) = 1e9;
    end
    if kind == 7, CON(7) = 1; end
    if kind == 8
      CON(9) = 3; CON(10) = 1e9;
      CON(11) = 1e9;
    end
    d = searchCalc(MET, PAR0, CON, ANN);
  end
  row = [kind d];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% type row: [ti capUnit etaFull
% cpart cost life maintFrac fuelIdx]
for ti = 1:5
  row = [ti TYP(1, ti) TYP(2, ti) ...
      TYP(3, ti) TYP(4, ti) ...
      TYP(5, ti) TYP(6, ti) ...
      TYP(9, ti)];
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end
% pressure row: [pri P Tsat hf hg
% vg hfg]
for pri = 1:4
  row = [pri PRT(1, pri) ...
      PRT(2, pri) PRT(3, pri) ...
      PRT(4, pri) PRT(5, pri) ...
      PRT(4, pri) - PRT(3, pri)];
  for j = 1:7, k = k + 1; V_(k) = row(j); end
end
% pipe row: [pd D costPerM
% pipeCapex]
for pd = 1:4
  row = [pd PD(pd) PDC(pd) ...
      600*PDC(pd)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% programme row: [pi leak ret coc
% capex annual failRate lifefac]
for pi = 1:3
  row = [pi POL(1, pi) POL(2, pi) ...
      POL(3, pi) POL(4, pi) ...
      POL(5, pi) POL(6, pi) ...
      POL(7, pi)];
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end
% recovery row: [ri bdrec flash
% capex annual]
for ri = 1:3
  row = [ri REC(1, ri) REC(2, ri) ...
      REC(3, ri) REC(4, ri)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% demand state row: [s mult share
% heat MW]
MULT = [0.45 0.70 1.00 1.20 1.40];
WSH = [0.15 0.25 0.32 0.18 0.10];
for s = 1:5
  row = [s MULT(s) WSH(s) ...
      Q0*MULT(s)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% instance row
row = [Q0 HOURS0 ANN 150 1.50 ...
    600 40 0.10 sum(MULT.*WSH) ...
    0.045];
for j = 1:10, k = k + 1; V_(k) = row(j); end

% ---------- (E) chosen summary ----
ch = SC0(idxCh, :);
% row: [mpeak Qmean fuelMW spec
% vel dp deficit capex NPV annual
% co2t makeup cap loadpk Tsat]
row = [ch(1) ch(2) ch(3) ch(4) ...
    ch(5) ch(6) ch(7) ch(8) ch(9) ...
    ch(10) ch(17) ch(18) ch(19) ...
    ch(20) MET(idxCh, 26)];
for j = 1:15, k = k + 1; V_(k) = row(j); end
% capital breakdown: [boilers and
% installation pipe programme
% recovery fixed]
tiCh = desCh(1); piCh = desCh(5);
riCh = desCh(6);
nCh = MET(idxCh, 7);
row = [nCh*(TYP(4, tiCh) ...
        + TYP(7, tiCh)) ...
    600*PDC(desCh(4)) ...
    POL(4, piCh) REC(3, riCh) 25000];
for j = 1:5, k = k + 1; V_(k) = row(j); end
% annual breakdown: [energy maint
% water failure downtime carbon]
row = [ch(11) ch(12) ch(13) ...
    ch(14) ch(15) ch(16)];
for j = 1:6, k = k + 1; V_(k) = row(j); end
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
      && abs(yr/ch(21) ...
          - round(yr/ch(21))) < 1e-9 ...
      && yr < 15
    cost = cost + MET(idxCh, 14);
  end
  dsc = cost*(1 + DISC)^(-yr);
  cum = cum + dsc;
  row = [yr cost dsc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% one-at-a-time sensitivities of
% the chosen design
% row: [case mpeak NPV deficit
% feas]
for cs = 1:8
  PAR = PAR0;
  if cs == 1, PAR(2) = 0.09; end
  if cs == 2, PAR(3) = 8000; end
  if cs == 3, PAR(1) = 1.15; end
  if cs == 4, PAR(4) = 1.4; end
  if cs == 5, PAR(5) = 3; end
  if cs == 6, PAR(6) = 0.6; end
  if cs == 7, PAR(7) = 1.8; end
  if cs == 8, PAR(8) = 80; end
  SCc = scenCalc(MET, PAR, ANN);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 9) SCc(idxCh, 7) ...
      SCc(idxCh, 22)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end

% ---------- (F) toggles ----------
% row: [id feasFlag des(6) mpeak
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
  if id == 10, d(4) = d(4) + 1; end
  if id == 11, d(5) = d(5) - 1; end
  if id == 12, d(6) = d(6) - 1; end
  tog(id, :) = d;
end
for id = 1:12
  d = tog(id, :);
  valid = d(1) >= 1 && d(1) <= 5 ...
      && d(2) >= 1 && d(2) <= 4 ...
      && d(3) >= 1 && d(3) <= 4 ...
      && d(4) >= 1 && d(4) <= 4 ...
      && d(5) >= 1 && d(5) <= 3 ...
      && d(6) >= 1 && d(6) <= 3;
  if valid
    ix = findDesign(MET, d);
    row = [id SC0(ix, 22) d ...
        SC0(ix, 1) SC0(ix, 9) ...
        SC0(ix, 9) - npvCh ...
        SC0(ix, 7)];
  else
    row = [id -1 d 0 0 0 0];
  end
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness -------
% row: [case chosenMpeak chosenNPV
% chosenFeas des(6) redesignNPV
% regret chosenDeficit]
for cs = 1:8
  PAR = PAR0;
  if cs == 1, PAR(2) = 0.09; end
  if cs == 2, PAR(3) = 8000; end
  if cs == 3, PAR(1) = 1.15; end
  if cs == 4, PAR(4) = 1.4; end
  if cs == 5, PAR(5) = 3; end
  if cs == 6, PAR(6) = 0.6; end
  if cs == 7, PAR(7) = 1.8; end
  if cs == 8, PAR(8) = 80; end
  SCc = scenCalc(MET, PAR, ANN);
  CON = [1 1.50 1e18 1e18 0 0 0 0 ...
         0 0.10 40 150];
  d = searchCalc(MET, PAR, CON, ANN);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 9) SCc(idxCh, 22) ...
      d(1:6) d(10) ...
      SCc(idxCh, 9) - d(10) ...
      SCc(idxCh, 7)];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) top ten ----------
% row: [rank des(6) capex NPV
% dNPV mpeak deficit]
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
% NPVch mpeakCh defCh]
feasNpv = SC0(feas0 == 1, 9);
row = [nDes sum(feas0) ...
    sum((feasNpv <= 1.01*npvCh)*1) ...
    sum((feasNpv <= 1.05*npvCh)*1) ...
    secondGap capexCh npvCh ...
    mpeakCh defCh];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% extremes row: [minNPVfeas
% maxNPVfeas minMpeakFeas
% maxMpeakFeas minCapexFeas
% maxCapAll minSpecFeas]
row = [min(feasNpv) max(feasNpv) ...
    min(SC0(feas0 == 1, 1)) ...
    max(SC0(feas0 == 1, 1)) ...
    min(SC0(feas0 == 1, 8)) ...
    max(SC0(:, 19)) ...
    min(SC0(feas0 == 1, 4))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -----
% most capacity margin under a
% capital budget
% row: [budget des(6) capex NPV
% mpeak deficit]
buds = [900000 1000000 1200000 ...
        1400000 1700000 2000000];
for a = 1:6
  CON = [3 1.50 buds(a) 1e18 0 0 ...
         0 0 0 0.10 40 150];
  d = searchCalc(MET, PAR0, CON, ANN);
  row = [buds(a) d(1:6) d(9) ...
      d(10) d(7) d(11)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function SC = scenCalc(MET, PAR, ANN)
    % scenario metrics for every
    % design; columns: mpeak Qmean
    % fuelMW spec vel dp deficit
    % capex NPV annual energy maint
    % water failure downtime carbon
    % co2t makeup cap loadpk oy feas
    dscale = PAR(1); gas = PAR(2);
    hours = PAR(3); kscale = PAR(4);
    penscale = PAR(5);
    lifescale = PAR(6);
    lossscale = PAR(7);
    carbon = PAR(8);
    Q0 = 6;
    MULT = [0.45 0.70 1.00 1.20 1.40];
    WSH = [0.15 0.25 0.32 0.18 0.10];
    n = MET(:, 7);
    capUnit = MET(:, 8);
    hfg = MET(:, 28) - MET(:, 27);
    qloss = pi*MET(:, 30)*0.9 ...
        .*(MET(:, 26) - 25)*600 ...
        /1000*lossscale;
    mloss = qloss*3.6./hfg;
    fuelMW = zeros(2880, 1);
    makeupRate = zeros(2880, 1);
    Qmean = 0;
    mpeak = zeros(2880, 1);
    vel = zeros(2880, 1);
    dp = zeros(2880, 1);
    for s = 1:5
      Q = Q0*MULT(s)*dscale;
      muse = Q*3600./hfg;
      mgen = (muse + mloss) ...
          ./(1 - MET(:, 16));
      rrun = min(n, max(1, ...
          ceil(mgen./capUnit ...
          - 1e-12)));
      lf = mgen./(rrun.*capUnit);
      eta = MET(:, 9) ...
          .*(1 - MET(:, 10) ...
          .*(1 - lf).^2);
      beta = 1./MET(:, 18);
      mfeed = mgen./(1 - beta);
      mbd = mfeed - mgen;
      hfw = (MET(:, 17).*muse*356 ...
          + (mfeed - MET(:, 17) ...
          .*muse)*63)./mfeed;
      hfw2 = hfw + (MET(:, 22).*mbd ...
          .*(MET(:, 27) - hfw) ...
          + MET(:, 23).*MET(:, 17) ...
          .*muse.*hfg*0.5)./mfeed;
      fuelkW = mgen*1000/3600 ...
          .*(MET(:, 28) - hfw2)./eta;
      fuelMW = fuelMW ...
          + WSH(s)*fuelkW/1000;
      makeupRate = makeupRate ...
          + WSH(s)*max(mfeed ...
          - MET(:, 17).*muse, 0);
      Qmean = Qmean + WSH(s)*Q;
      if s == 5
        mpeak = mgen;
        vel = (mgen*1000/3600) ...
            .*MET(:, 29) ...
            ./(pi*MET(:, 30).^2/4);
        dp = 0.02*(600./MET(:, 30)) ...
            .*(1./MET(:, 29)) ...
            .*vel.^2/2/1e5;
      end
    end
    QmeanV = Qmean*ones(2880, 1);
    spec = fuelMW./QmeanV;
    cap = n.*capUnit;
    sig = 0.05*mpeak;
    z = (cap - mpeak)./sig;
    phi = exp(-z.^2/2)/sqrt(2*pi);
    Phi = 0.5*(1 + erf(z/sqrt(2)));
    deficit = sig.*(phi ...
        - z.*(1 - Phi));
    loadpk = mpeak./cap;
    capex = kscale*MET(:, 15);
    price = gas*(MET(:, 11) == 0) ...
        + 0.18*(MET(:, 11) == 1);
    energy = fuelMW*1000*hours.*price;
    co2fac = 0.202*(MET(:, 11) == 0) ...
        + 0.45*(MET(:, 11) == 1);
    co2t = fuelMW*1000*hours ...
        .*co2fac/1000;
    carbonCost = co2t*carbon;
    makeup = makeupRate*hours;
    water = makeup*2.2;
    maint = MET(:, 12).*capex ...
        + MET(:, 19) + MET(:, 24);
    failure = n.*MET(:, 20)*15000 ...
        *penscale;
    downtime = deficit*hours*220 ...
        *penscale;
    annual = energy + maint + water ...
        + failure + downtime ...
        + carbonCost;
    oy = MET(:, 13).*MET(:, 21) ...
        *lifescale/hours;
    rr = 1.07.^(-oy);
    nrep = floor(14.999./oy);
    repNPV = MET(:, 14).*rr ...
        .*(1 - rr.^nrep)./(1 - rr);
    repNPV = repNPV.*(nrep > 0);
    NPV = capex + ANN*annual + repNPV;
    feas = (MET(:, 26) >= 150) ...
        .*(spec <= 1.50) ...
        .*(cap >= mpeak) ...
        .*(vel <= 40) ...
        .*(dp <= 0.10*MET(:, 25));
    SC = [mpeak QmeanV fuelMW spec ...
        vel dp deficit capex NPV ...
        annual energy maint water ...
        failure downtime carbonCost ...
        co2t makeup cap loadpk oy ...
        feas];
end

function d = searchCalc(MET, PAR, CON, ANN)
    % exact optimum over the menu
    % under CON; returns the
    % 12-column design row
    SC = scenCalc(MET, PAR, ANN);
    viol = (SC(:, 19) < SC(:, 1))*1 ...
        + (SC(:, 4) > CON(2))*1 ...
        + (SC(:, 5) > CON(11))*1 ...
        + (SC(:, 6) ...
            > CON(10)*MET(:, 25))*1 ...
        + (MET(:, 26) < CON(12))*1 ...
        + (SC(:, 8) > CON(3))*1 ...
        + (SC(:, 9) > CON(4))*1;
    if CON(5) > 0
      viol = viol ...
          + (MET(:, 1) ~= CON(5))*1;
    end
    if CON(6) > 0
      viol = viol ...
          + (MET(:, 5) ~= CON(6))*1;
    end
    if CON(7) > 0
      viol = viol ...
          + (MET(:, 6) ~= CON(7))*1;
    end
    if CON(9) > 0
      viol = viol ...
          + (MET(:, 4) > CON(9))*1;
    end
    if CON(8) > 0
      viol = viol ...
          + (MET(:, 7) < 2)*1 ...
          + ((MET(:, 7) - 1) ...
              .*MET(:, 8) ...
              < SC(:, 1))*1;
    end
    if CON(1) == 1
      score = -SC(:, 9);
    elseif CON(1) == 2
      score = -SC(:, 8);
    else
      score = SC(:, 19) - SC(:, 1);
    end
    [v, ix] = max(score ...
        - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [des(6) mpeak fuelMW capex
    % NPV deficit spec]
    d = [MET(ix, 1:6) SC(ix, 1) ...
        SC(ix, 3) SC(ix, 8) ...
        SC(ix, 9) SC(ix, 7) ...
        SC(ix, 4)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:2880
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
