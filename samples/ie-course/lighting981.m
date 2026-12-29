% Industrial lighting system design
% (step 981): the facilities and
% human-factors thread already
% holds warehouse slotting, ASRS,
% order picking, cross-docking,
% hoist scheduling, AGV design,
% belt conveyor design
% (conveyor977.m), NIOSH lifting,
% noise dose and WBGT heat stress,
% but no workflow asks the lighting
% design question -- what luminaire
% type, layout grid, mounting
% height, control system and
% maintenance policy hold a stated
% maintained illuminance over a
% stated floor at least whole-life
% cost, with spacing uniformity,
% glare, lighting power density
% and lumen depreciation all
% proven.  That absent mechanism
% is this workflow.  The other
% candidate topics were already
% built: line balancing
% (linebalance.m), warehouse
% slotting and COI (slotting.m),
% QAP layout (qaplayout.m),
% preventive maintenance
% (prevmaint.m) and FMEA (fmea.m).
%
% Method, textbook: the IES lumen
% (zonal cavity) method as in the
% IES Lighting Handbook and in
% Tompkins et al., Facilities
% Planning.  Room cavity ratio
% RCR = 5*h*(L+W)/(L*W) with h the
% mounting height above the
% workplane; coefficient of
% utilization CU interpolated
% linearly in RCR from the
% manufacturer-style table below
% (synthetic, stated plainly);
% maintained illuminance
% E = N*Phi*CU*LLF/A and initial
% illuminance with LLF = 1.  Light
% loss factor LLF = LLD*LDD: lamp
% lumen depreciation LLD linear to
% the group-relamp point (LED
% types rated L70, so 0.30 of
% lumens lost at rated life; the
% metal-halide type loses 0.45),
% luminaire dirt depreciation LDD
% an exponential approach to a
% 0.28 dirty-industrial asymptote
% over the cleaning interval.
% Uniformity by the IES spacing
% criterion: maximum spacing over
% mounting height at most the
% luminaire SC.  Glare against
% the EN 12464-1 limit UGR <= 22
% for medium machining, which
% also sets the 500 lux maintained
% target; UGR falls with mounting
% height by a labelled logarithmic
% approximation.  Lighting power
% density capped at a stated
% project limit of 8 W/m2.
% Expected shortfall below target
% from a normal loss function on
% delivered illuminance with a
% labelled CV of 0.07 (failures,
% dirt and depreciation variance
% around the maintained mean),
% priced at a synthetic
% productivity coefficient.
% Lighting heat interacts with
% HVAC: cooling-season fraction
% 0.55 at COP 3.2 adds energy,
% heating-season fraction 0.30
% at boiler efficiency 0.92 with
% a 0.35 credit factor offsets it.
%
% Instance, synthetic and stated
% plainly: machining hall 60 by
% 36 m, workplane 0.85 m, 90
% workers, 5000 operating hours
% a year, target 500 lux
% maintained and at most 800 lux
% (overlight cap).  Design menu,
% enumerated exactly: five
% luminaire types (LED highbay
% 150 W, LED highbay 100 W, LED
% linear trunking 70 W, premium
% narrow-optic LED 120 W, legacy
% metal halide 455 W system), eight
% column counts 6..18, six row
% counts 4..12, three mounting
% heights 5.5/6.5/7.5 m, three
% control systems (none,
% occupancy, daylight plus
% occupancy) and three
% maintenance policies (clean
% yearly and group-relamp at 0.6
% of rated life; clean every two
% years, relamp at 0.8; clean
% every four years, relamp at
% rated life).  6480 designs, so
% every design below is a proven
% optimum over the menu, not a
% heuristic.  Physical feasibility,
% always imposed: spacing ratio at
% most SC, UGR at most 22, LPD at
% most 8 W/m2.  Ties go to the
% first design in enumeration
% order (luminaire type outermost,
% maintenance policy innermost).
%
% Costs, synthetic coefficients
% stated in the tables below:
% luminaire and installation per
% unit by type, controls per unit
% plus fixed, fixed electrical
% work; annual energy with the
% HVAC interaction, cleaning per
% unit over the interval, spot
% failure replacement at 95 per
% event, maintenance at 1.5% of
% capital, and the shortfall
% productivity charge.  Group
% relamping at the policy life
% fraction, discounted inside the
% horizon.  Horizon 15 years at
% 7% discount.  NPV is capital
% plus annuity times annual cost
% plus relamp NPV.
%
% Labelled approximations,
% measured by the witness: the CU
% table and its linear RCR
% interpolation; LLD linear in
% life fraction; the LDD
% exponential dirt law; the UGR
% height law; normal shortfall
% with CV 0.07; control energy
% factors 0.82 and 0.68; the HVAC
% interaction fractions; failures
% as an expectation.  The witness
% simulates stochastic failures,
% dirt accumulation between
% cleanings, lumen depreciation
% between relamps and seasonal
% control factors month by month,
% and prices a dirtier hall and a
% lower realized CU.
%
% Parts: (A) designs -- least NPV
% meeting the target band, least
% capital, most illuminance under
% a 55k capital budget, least NPV
% strict (at least 575 lux,
% shortfall at most 2 lux), least
% NPV with shortfall price zero,
% dirty-proof redesign (dirt rate
% 1.6), redesign at 625 lux;
% sensitivity pairs; (B) ladders
% -- target scale, electricity
% price, operating hours, dirt
% rate, CU scale, shortfall
% price; (C) rivals -- textbook
% rule-of-thumb design, least
% capital, best 100 W LED, best
% linear trunking, best premium
% narrow-optic, best metal halide
% ignoring the LPD cap, best
% without controls, best lazy
% maintenance, chosen; (D) type,
% CU, mounting, control, policy
% and instance tables; (E) chosen
% summary with cost breakdown,
% illuminance and shortfall,
% energy, cashflow and one-at-a
% -time sensitivities; (F)
% single-dimension toggles from
% the chosen design; (G)
% robustness -- electricity
% doubled, 6500 hours, dirt rate
% 1.8, realized CU 0.88, capital
% 40% dearer, shortfall price
% tripled, life 0.6, target 575
% lux, each with redesign and
% regret; (H) ten best feasible
% designs; (I) enumeration
% identities; (J) capital-budget
% curve for most illuminance.
%
% Interpreter gap: Taraz has no
% lighting, lumen-method, CU or
% UGR builtin, so the IES model,
% the design enumeration and the
% searches are the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

LL = 60; WW = 36; WP = 0.85;
AREA = LL*WW; WORKERS = 90;
HOURS0 = 5000; DISC = 0.07; HOR = 15;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
NX = [6 8 9 10 11 12 14 18];
NY = [4 5 6 7 9 12];
MH = [5.5 6.5 7.5];
% type rows: lumens, system watts,
% luminaire cost, rated life h,
% spacing criterion SC, lumen
% depreciation fraction at rated
% life, group relamp cost per
% unit, UGR base at h = 4.65,
% failures per unit-year,
% installation per unit, cleaning
% cost per unit-event
TYP = [22500 15000 10500 20400 36000; ...
       150 100 70 120 455; ...
       260 190 150 340 180; ...
       60000 60000 50000 80000 15000; ...
       1.2 1.2 1.5 1.0 1.0; ...
       0.30 0.30 0.30 0.30 0.45; ...
       140 110 90 170 55; ...
       21 21 18 23 22.5; ...
       0.01 0.01 0.012 0.008 0.08; ...
       120 100 60 130 110; ...
       28 24 16 30 34];
% CU by type at RCR 0,2,4,6,8,10
CUT = [0.92 0.84 0.74 0.64 0.55 0.47; ...
       0.90 0.82 0.72 0.62 0.53 0.45; ...
       0.90 0.85 0.78 0.70 0.61 0.53; ...
       0.88 0.84 0.78 0.71 0.64 0.57; ...
       0.85 0.76 0.66 0.56 0.47 0.39];
% control rows: energy factor,
% cost per unit, fixed cost
CTL = [1.0 0.82 0.68; ...
       0 35 65; ...
       0 2000 6000];
% policy rows: cleaning interval
% years, relamp life fraction
POL = [1 2 4; 0.6 0.8 1.0];
PAR0 = [1 0.18 5000 1 1 1 1 1];
% PAR: target scale, electricity
% price, hours, capital scale,
% dirt rate, CU scale, shortfall
% price scale, life scale

% CU and RCR by type and mounting
CU = zeros(5, 3); RCRv = zeros(1, 3);
for mi = 1:3
  h = MH(mi) - WP;
  rcr = 5*h*(LL + WW)/AREA;
  RCRv(mi) = rcr;
  seg = floor(rcr/2);
  if seg > 4, seg = 4; end
  frac = (rcr - 2*seg)/2;
  for ti = 1:5
    CU(ti, mi) = CUT(ti, seg + 1) ...
        *(1 - frac) ...
        + CUT(ti, seg + 2)*frac;
  end
end

% exact enumeration of the menu
% MET columns: ti xi yi mi ci pi
% nx ny N lumens watts cu rcr sr
% ugr lld clean rf dep P lpd
% capexBase ctrlFactor cleanCost
% spot relYearsBase relCostTot
% phys sc
MET = zeros(6480, 29);
r = 0;
for ti = 1:5
  for xi = 1:8
    for yi = 1:6
      for mi = 1:3
        for ci = 1:3
          for pi = 1:3
            r = r + 1;
            nx = NX(xi); ny = NY(yi);
            N = nx*ny;
            h = MH(mi) - WP;
            sr = max(LL/nx, WW/ny)/h;
            ugr = TYP(8, ti) ...
                - 3*log(h/4.65)/log(2);
            lld = 1 - TYP(6, ti)*POL(2, pi);
            P = N*TYP(2, ti)/1000;
            lpd = P*1000/AREA;
            % phys: spacing and glare
            % only; LPD is a separate
            % constraint so the legacy
            % rival can ignore it
            phys = (sr <= TYP(5, ti)) ...
                * (ugr <= 22);
            capexBase = N*(TYP(3, ti) ...
                + CTL(2, ci) ...
                + TYP(10, ti)) ...
                + CTL(3, ci) + 8000;
            MET(r, :) = [ti xi yi mi ci pi ...
                nx ny N TYP(1, ti) ...
                TYP(2, ti) CU(ti, mi) ...
                RCRv(mi) sr ugr lld ...
                POL(1, pi) POL(2, pi) ...
                TYP(6, ti) P lpd ...
                capexBase CTL(1, ci) ...
                N*TYP(11, ti)/POL(1, pi) ...
                N*TYP(9, ti)*95 ...
                TYP(4, ti)*POL(2, pi) ...
                N*TYP(7, ti) phys ...
                TYP(5, ti)];
          end
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, PAR0, ANN);
feas0 = (SC0(:, 20) == 1) ...
      .* (SC0(:, 4) <= 8) ...
      .* (SC0(:, 1) >= 500) ...
      .* (SC0(:, 1) <= 800);
hdr = [5 8 6 3 3 3 nDes sum(feas0) ...
       LL WW AREA HOURS0 ANN HOR DISC ...
       500 800 WORKERS];
for j = 1:18, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj Elo Ehi capexMax
% npvMax tiReq ciReq piReq miReq
% defMax lpdMax]
% obj 1 min NPV, 2 min capital,
% 3 max illuminance
% req 0 any, else exact index
% row: [mode des(6) E P capex NPV
% deficit lpd]
desRows = zeros(7, 13);
for mode = 1:7
  PAR = PAR0;
  CON = [1 500 800 1e18 1e18 ...
         0 0 0 0 1e9 8];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON = [3 0 1200 55000 1e18 ...
           0 0 0 0 1e9 8];
  end
  if mode == 4
    CON(2) = 575; CON(10) = 2;
  end
  if mode == 5, PAR(7) = 0; end
  if mode == 6, PAR(5) = 1.6; end
  if mode == 7
    PAR(1) = 1.25;
    CON(2) = 625; CON(3) = 1000;
  end
  d = searchCalc(MET, PAR, CON, ANN);
  row = [mode d];
  desRows(mode, :) = row;
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end
desCh = desRows(1, 2:7);
idxCh = findDesign(MET, desCh);
capexCh = desRows(1, 10);
npvCh = desRows(1, 11);
Ech = desRows(1, 8);
defCh = desRows(1, 12);

% sensitivity pairs (target scale,
% electricity price)
% row: [tscale elec des(6) E capex
% NPV deficit]
pairs = [0.85 0.27; 1.15 0.09; ...
         1.3 0.27; 0.7 0.09];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1);
  PAR(2) = pairs(a, 2);
  CON = [1 500*PAR(1) 800*PAR(1) ...
         1e18 1e18 0 0 0 0 1e9 8];
  d = searchCalc(MET, PAR, CON, ANN);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:6) d(7) d(9) d(10) d(11)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value des(6) E capex NPV
% deficit]
ladVals = [0.7 0.85 1 1.15 1.3; ...
           0 0.09 0.18 0.27 0.36; ...
           2000 3500 5000 6500 8000; ...
           0.5 0.75 1 1.5 2; ...
           0.85 0.92 1 1.05 1.1; ...
           0 0.5 1 2 3];
for lad = 1:6
  for a = 1:5
    PAR = PAR0;
    val = ladVals(lad, a);
    if lad == 1, PAR(1) = val; end
    if lad == 2, PAR(2) = val; end
    if lad == 3, PAR(3) = val; end
    if lad == 4, PAR(5) = val; end
    if lad == 5, PAR(6) = val; end
    if lad == 6, PAR(7) = val; end
    CON = [1 500*PAR(1) 800*PAR(1) ...
           1e18 1e18 0 0 0 0 1e9 8];
    d = searchCalc(MET, PAR, CON, ANN);
    row = [val d(1:6) d(7) d(9) ...
           d(10) d(11)];
    for j = 1:11, k = k + 1; V_(k) = row(j); end
  end
end

% ---------- (C) rivals ----------
% row: [kind des(6) E capex NPV
% deficit lpd]
% kind 1 rule of thumb: type 1 at
% 6.5 m, no controls, policy 2,
% smallest grid whose count meets
% the lumen-method requirement at
% an assumed LLF of 0.72
Nreq = -floor(-500*AREA ...
    /(TYP(1, 1)*CU(1, 2)*0.72));
bestN = 1e9; ruleDes = [1 1 1 2 1 2];
for xi = 1:8
  for yi = 1:6
    if NX(xi)*NY(yi) >= Nreq ...
        && NX(xi)*NY(yi) < bestN
      bestN = NX(xi)*NY(yi);
      ruleDes = [1 xi yi 2 1 2];
    end
  end
end
for kind = 1:9
  CON = [1 500 800 1e18 1e18 ...
         0 0 0 0 1e9 8];
  if kind == 1
    ix = findDesign(MET, ruleDes);
    d = rowOf(MET, SC0, ix);
  elseif kind == 9
    d = rowOf(MET, SC0, idxCh);
  else
    if kind == 2, CON(1) = 2; end
    if kind == 3, CON(6) = 2; end
    if kind == 4, CON(6) = 3; end
    if kind == 5, CON(6) = 4; end
    if kind == 6
      CON(6) = 5; CON(11) = 1e9;
    end
    if kind == 7, CON(7) = 1; end
    if kind == 8, CON(8) = 3; end
    d = searchCalc(MET, PAR0, CON, ANN);
  end
  row = [kind d];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% type row: [ti lumens watts
% efficacy cost life SC UGRbase
% failRate]
for ti = 1:5
  row = [ti TYP(1, ti) TYP(2, ti) ...
      TYP(1, ti)/TYP(2, ti) ...
      TYP(3, ti) TYP(4, ti) ...
      TYP(5, ti) TYP(8, ti) ...
      TYP(9, ti)];
  for j = 1:9, k = k + 1; V_(k) = row(j); end
end
% CU table, type-major
for ti = 1:5
  for j = 1:6
    k = k + 1; V_(k) = CUT(ti, j);
  end
end
% mounting row: [mi mh h rcr
% CU type1..5]
for mi = 1:3
  row = [mi MH(mi) MH(mi) - WP ...
      RCRv(mi) CU(1, mi) CU(2, mi) ...
      CU(3, mi) CU(4, mi) CU(5, mi)];
  for j = 1:9, k = k + 1; V_(k) = row(j); end
end
% control row: [ci factor perUnit
% fixed]
for ci = 1:3
  row = [ci CTL(1, ci) CTL(2, ci) ...
      CTL(3, ci)];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% policy row: [pi cleanYears
% relampFrac lddBase llfType1]
for pi = 1:3
  ldd = 1 - 0.28 ...
      *(1 - exp(-POL(1, pi)/1.8));
  row = [pi POL(1, pi) POL(2, pi) ...
      ldd (1 - 0.30*POL(2, pi))*ldd];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% instance row
row = [LL WW AREA WP WORKERS ...
    HOURS0 500 800 Nreq ANN];
for j = 1:10, k = k + 1; V_(k) = row(j); end

% ---------- (E) chosen summary ----
ch = SC0(idxCh, :);
% row: [E E0 P lpd sr ugr cu llf
% deficit capex NPV annual energy
% relYears N]
row = [ch(1) ch(2) ch(3) ch(4) ...
    ch(5) ch(6) ch(7) ch(8) ch(9) ...
    ch(10) ch(11) ch(12) ch(13) ...
    ch(19) MET(idxCh, 9)];
for j = 1:15, k = k + 1; V_(k) = row(j); end
% capital breakdown: [luminaires
% controls install fixed]
tiCh = desCh(1); ciCh = desCh(5);
Nch = MET(idxCh, 9);
row = [Nch*TYP(3, tiCh) ...
    Nch*CTL(2, ciCh) + CTL(3, ciCh) ...
    Nch*TYP(10, tiCh) 8000];
for j = 1:4, k = k + 1; V_(k) = row(j); end
% annual breakdown: [energy
% cleaning spot maintenance
% shortfall]
row = [ch(13) ch(14) ch(15) ...
    ch(16) ch(17)];
for j = 1:5, k = k + 1; V_(k) = row(j); end
% cashflow row per year 0..15:
% [year cost discounted cumNPV]
cum = 0;
for yr = 0:15
  cost = 0;
  if yr == 0, cost = ch(10); end
  if yr >= 1, cost = ch(12); end
  % group relamp years, fractional
  % timing kept in the NPV term;
  % here whole-year events only
  if yr >= 1 ...
      && abs(yr/ch(19) ...
      - round(yr/ch(19))) < 1e-9 ...
      && yr < 15
    cost = cost + MET(idxCh, 27);
  end
  dsc = cost*(1 + DISC)^(-yr);
  cum = cum + dsc;
  row = [yr cost dsc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% one-at-a-time sensitivities of
% the chosen design
% row: [case E NPV deficit feas]
for cs = 1:8
  PAR = PAR0;
  if cs == 1, PAR(2) = 0.36; end
  if cs == 2, PAR(3) = 6500; end
  if cs == 3, PAR(5) = 1.8; end
  if cs == 4, PAR(6) = 0.88; end
  if cs == 5, PAR(4) = 1.4; end
  if cs == 6, PAR(7) = 3; end
  if cs == 7, PAR(8) = 0.6; end
  if cs == 8, PAR(1) = 1.15; end
  SCc = scenCalc(MET, PAR, ANN);
  feasC = (SCc(idxCh, 20) == 1) ...
      * (SCc(idxCh, 4) <= 8) ...
      * (SCc(idxCh, 1) ...
      >= 500*PAR(1)) ...
      * (SCc(idxCh, 1) ...
      <= 800*PAR(1));
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 11) SCc(idxCh, 9) ...
      feasC];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end

% ---------- (F) toggles ----------
% row: [id feasFlag des(6) E NPV
% dNPV deficit]; flag -1 invalid,
% 0 infeasible, 1 feasible
tog = zeros(12, 6);
for id = 1:12
  d = desCh;
  if id == 1, d(1) = 2; end
  if id == 2, d(1) = 3; end
  if id == 3, d(1) = 4; end
  if id == 4, d(1) = 5; end
  if id == 5, d(2) = d(2) - 1; end
  if id == 6, d(2) = d(2) + 1; end
  if id == 7, d(3) = d(3) - 1; end
  if id == 8, d(3) = d(3) + 1; end
  if id == 9, d(4) = d(4) - 1; end
  if id == 10, d(4) = d(4) + 1; end
  if id == 11, d(5) = d(5) - 1; end
  if id == 12, d(6) = d(6) + 1; end
  tog(id, :) = d;
end
for id = 1:12
  d = tog(id, :);
  valid = d(1) >= 1 && d(1) <= 5 ...
      && d(2) >= 1 && d(2) <= 8 ...
      && d(3) >= 1 && d(3) <= 6 ...
      && d(4) >= 1 && d(4) <= 3 ...
      && d(5) >= 1 && d(5) <= 3 ...
      && d(6) >= 1 && d(6) <= 3;
  if valid
    ix = findDesign(MET, d);
    feasT = (SC0(ix, 20) == 1) ...
        * (SC0(ix, 4) <= 8) ...
        * (SC0(ix, 1) >= 500) ...
        * (SC0(ix, 1) <= 800);
    row = [id feasT d SC0(ix, 1) ...
        SC0(ix, 11) ...
        SC0(ix, 11) - npvCh ...
        SC0(ix, 9)];
  else
    row = [id -1 d 0 0 0 0];
  end
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness -------
% row: [case chosenE chosenNPV
% chosenFeas des(6) redesignNPV
% regret chosenDeficit]
for cs = 1:8
  PAR = PAR0;
  if cs == 1, PAR(2) = 0.36; end
  if cs == 2, PAR(3) = 6500; end
  if cs == 3, PAR(5) = 1.8; end
  if cs == 4, PAR(6) = 0.88; end
  if cs == 5, PAR(4) = 1.4; end
  if cs == 6, PAR(7) = 3; end
  if cs == 7, PAR(8) = 0.6; end
  if cs == 8, PAR(1) = 1.15; end
  SCc = scenCalc(MET, PAR, ANN);
  feasC = (SCc(idxCh, 20) == 1) ...
      * (SCc(idxCh, 4) <= 8) ...
      * (SCc(idxCh, 1) ...
      >= 500*PAR(1)) ...
      * (SCc(idxCh, 1) ...
      <= 800*PAR(1));
  CON = [1 500*PAR(1) 800*PAR(1) ...
         1e18 1e18 0 0 0 0 1e9 8];
  d = searchCalc(MET, PAR, CON, ANN);
  row = [cs SCc(idxCh, 1) ...
      SCc(idxCh, 11) feasC d(1:6) ...
      d(10) SCc(idxCh, 11) - d(10) ...
      SCc(idxCh, 9)];
  for j = 1:13, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) top ten ----------
% row: [rank des(6) capex NPV
% dNPV E deficit]
npvWork = SC0(:, 11) + 1e15*(1 - feas0);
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
% NPVch Ech defCh]
feasNpv = SC0(feas0 == 1, 11);
row = [nDes sum(feas0) ...
    sum((feasNpv <= 1.01*npvCh)*1) ...
    sum((feasNpv <= 1.05*npvCh)*1) ...
    secondGap capexCh npvCh Ech ...
    defCh];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% extremes row: [minNPVfeas
% maxNPVfeas minEfeas maxEfeas
% minCapexFeas maxEall minLPDfeas]
row = [min(feasNpv) max(feasNpv) ...
    min(SC0(feas0 == 1, 1)) ...
    max(SC0(feas0 == 1, 1)) ...
    min(SC0(feas0 == 1, 10)) ...
    max(SC0(:, 1)) ...
    min(SC0(feas0 == 1, 4))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -----
% most illuminance under a capital
% budget, no service band
% row: [budget des(6) capex NPV E
% deficit]
buds = [30000 40000 50000 60000 ...
        75000 90000];
for a = 1:6
  CON = [3 0 1200 buds(a) 1e18 ...
         0 0 0 0 1e9 8];
  d = searchCalc(MET, PAR0, CON, ANN);
  row = [buds(a) d(1:6) d(9) ...
      d(10) d(7) d(11)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function SC = scenCalc(MET, PAR, ANN)
    % scenario metrics for every
    % design; columns: E E0 P lpd
    % sr ugr cu llf deficit capex
    % NPV annual energy cleaning
    % spot maintenance shortfall
    % relampNPV relYears phys
    tscale = PAR(1); elec = PAR(2);
    hours = PAR(3); kscale = PAR(4);
    dirt = PAR(5); cuscale = PAR(6);
    penscale = PAR(7);
    lifescale = PAR(8);
    AREA = 2160; WORKERS = 90;
    N = MET(:, 9);
    cu = MET(:, 12)*cuscale;
    ldd = 1 - 0.28*dirt ...
        *(1 - exp(-MET(:, 17)/1.8));
    llf = MET(:, 16).*ldd;
    E0 = N.*MET(:, 10).*cu/AREA;
    E = E0.*llf;
    P = MET(:, 20); lpd = MET(:, 21);
    tgt = 500*tscale;
    sig = 0.07*E;
    z = (E - tgt)./sig;
    phi = exp(-z.^2/2)/sqrt(2*pi);
    Phi = 0.5*(1 + erf(z/sqrt(2)));
    deficit = sig.*(phi ...
        - z.*(1 - Phi));
    capex = kscale*MET(:, 22);
    hvac = 1 + 0.55/3.2 ...
        - 0.30/0.92*0.35;
    energy = P*hours.*MET(:, 23) ...
        *elec*hvac;
    cleaning = MET(:, 24);
    spot = MET(:, 25);
    maint = 0.015*capex;
    shortfall = deficit*WORKERS ...
        *hours*0.0004*penscale;
    annual = energy + cleaning ...
        + spot + maint + shortfall;
    relYears = MET(:, 26)*lifescale ...
        /hours;
    rr = 1.07.^(-relYears);
    nrep = floor(14.999./relYears);
    repNPV = MET(:, 27).*rr ...
        .*(1 - rr.^nrep)./(1 - rr);
    repNPV = repNPV.*(nrep > 0);
    NPV = capex + ANN*annual + repNPV;
    SC = [E E0 P lpd MET(:, 14) ...
        MET(:, 15) cu llf deficit ...
        capex NPV annual energy ...
        cleaning spot maint ...
        shortfall repNPV relYears ...
        MET(:, 28)];
end

function d = searchCalc(MET, PAR, CON, ANN)
    % exact optimum over the menu
    % under CON; returns the
    % 13-column design row
    SC = scenCalc(MET, PAR, ANN);
    viol = (SC(:, 20) == 0)*1 ...
        + (SC(:, 1) < CON(2))*1 ...
        + (SC(:, 1) > CON(3))*1 ...
        + (SC(:, 10) > CON(4))*1 ...
        + (SC(:, 11) > CON(5))*1 ...
        + (SC(:, 9) > CON(10))*1 ...
        + (SC(:, 4) > CON(11))*1;
    if CON(6) > 0
      viol = viol ...
          + (MET(:, 1) ~= CON(6))*1;
    end
    if CON(7) > 0
      viol = viol ...
          + (MET(:, 5) ~= CON(7))*1;
    end
    if CON(8) > 0
      viol = viol ...
          + (MET(:, 6) ~= CON(8))*1;
    end
    if CON(9) > 0
      viol = viol ...
          + (MET(:, 4) ~= CON(9))*1;
    end
    if CON(1) == 1
      score = -SC(:, 11);
    elseif CON(1) == 2
      score = -SC(:, 10);
    else
      score = SC(:, 1);
    end
    [v, ix] = max(score ...
        - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [des(6) E P capex NPV
    % deficit lpd]
    d = [MET(ix, 1:6) SC(ix, 1) ...
        SC(ix, 3) SC(ix, 10) ...
        SC(ix, 11) SC(ix, 9) ...
        SC(ix, 4)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:6480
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
