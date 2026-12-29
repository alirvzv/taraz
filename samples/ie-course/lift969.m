% Elevator (lift) traffic analysis
% and group design (step 969): the
% facilities thread already holds
% layout QAP/CRAFT (qaplayout.m),
% warehouse slotting / ASRS / picking
% and DFA redesign (dfa965.m), but
% none of them asks the vertical-
% transportation question -- how many
% cars, of what capacity and speed,
% under what control, does a building
% need so that the up-peak interval
% and handling capacity meet their
% targets at least whole-life cost.
% That absent mechanism is this
% workflow.
%
% Method, textbook: Barney's up-peak
% round-trip-time model (Barney and
% dos Santos, Elevator Traffic
% Analysis; CIBSE Guide D).  For N
% floors above the main terminal and
% P passengers per trip, the probable
% number of stops is
% S = N*(1 - (1 - 1/N)^P) and the
% probable highest reversal floor is
% H = N - sum_{i=1}^{N-1} (i/N)^P.
% Round trip time
% RTT = 2*H*tv + (S + 1)*ts + 2*P*tp
% with tv the single-floor transit
% time at rated speed, ts the stop
% time (door cycle plus acceleration
% / deceleration loss v/a) and tp the
% passenger transfer time.  Interval
% INT = RTT/L for L cars and 5-minute
% handling capacity
% HC = 300*P*L/RTT, reported as
% percent of building population.
% P is taken as 80% of rated capacity
% under conventional control and 90%
% under destination control, the
% usual planning convention.
%
% Instance, synthetic and stated
% plainly: a 20-floor office above
% the lobby, floor height 3.6 m,
% 50 persons per floor, population
% 1000.  Service targets: interval
% at most 35 s and handling capacity
% at least 12% of population in
% 5 minutes, the CIBSE Guide D office
% band.  Design menu, enumerated
% exactly: L = 3..9 cars, rated
% capacity 10/13/16/21/26 persons,
% rated speed 1.0/1.6/2.5/3.5 m/s,
% standard or wide door (door cycle
% 4.8/5.0 s, transfer 1.25/0.95 s),
% conventional or destination
% control, and no zoning or zoning
% split after floor 10 or 14 (cars
% allocated in proportion to zone
% population; the high zone travels
% express past the low zone).
% 1520 designs, 312 of them meeting
% both service targets, so every
% design below is a proven optimum
% over the menu, not a heuristic.
% Ties go to the first design in
% enumeration order (L outermost,
% zoning innermost).
%
% Costs, synthetic coefficients
% stated in the tables below: car
% capital cost by capacity and speed
% class plus door and destination-
% control premiums and a zoning
% premium; core area (shaft plus
% lobby share) at rent 650 per m2
% per year; maintenance per car-year
% by class; energy from car-kilometres
% (journeys 3.5 per person per day,
% 250 days, mean load 55% of P) plus
% standby power; waiting cost from
% mean waiting time approximated as
% 0.575*INT (half the interval times
% a 1.15 bunching factor) at value of
% time 22 per hour.  Horizon 20 years
% at 6% discount.  NPV is capital
% plus annuity times annual cost.
%
% Labelled approximations, measured
% by the witness: destination control
% is modelled as a 0.72 stop factor
% on S (a planning assumption, not a
% standard value; robustness case 6
% degrades it to 0.85); tv = floor
% height / rated speed with the whole
% acceleration loss loaded into ts;
% mean waiting time 0.575*INT, which
% knows nothing about queueing when
% demand approaches handling
% capacity; RTT spread from analytic
% Var(S) and Var(H) with covariance
% ignored.  The witness simulates
% single trips (destinations,
% acceleration-profile travel,
% lognormal transfer and door times)
% and a batch-service lobby queue
% under a headway dispatch rule.
%
% Parts: (A) designs -- least NPV
% meeting both targets, least capital
% meeting both, least interval under
% a 1.4M capital budget, most handling
% capacity under a 3.6M NPV budget,
% unconstrained least NPV, strict
% targets (30 s, 14%), one-car-out
% resilience (interval <= 38 s and
% capacity >= 10.5% with a car down),
% redesign at 25% more population;
% sensitivity pairs; (B) ladders --
% population per floor, value of
% time, capital scale, handling-
% capacity target, interval target;
% (C) rivals -- rule-of-thumb design
% (5 cars of 16 persons at 2.5 m/s,
% conventional), least capital,
% best without destination control,
% best zoned, most capacity under
% budget, least interval under
% budget, unconstrained, chosen;
% (D) capacity, speed, door/control
% and zoning tables; (E) chosen
% summary with cost breakdown, RTT
% variance and percentiles, cashflow,
% demand headroom, one-car-out and
% energy rows; (F) single-dimension
% toggles from the chosen design;
% (G) robustness -- population +20%,
% hybrid working, value of time x2,
% capital +40%, destination-control
% stop factor degraded, transfer time
% +30%, rent and electricity doubled,
% each with redesign and regret;
% (H) ten best feasible designs;
% (I) enumeration identities;
% (J) capital-budget curve for most
% handling capacity.
%
% Interpreter gap: Taraz has no
% elevator-traffic, round-trip-time
% or handling-capacity builtin, so
% the Barney model, the design
% enumeration and the searches are
% the code below.
%
% Output is numbers only, in the
% order the witness consumes them.

V_ = zeros(1, 4000);
k = 0;

CFG = [20 3.6 3.5 250];
% CFG: N floors, floor height,
% journeys per person-day, days/yr
TAB = [10 13 16 21 26; ...
       150000 165000 182000 212000 248000; ...
       5.5 6.5 7.8 9.8 12.0; ...
       9500 10200 11000 12800 15000];
% TAB rows: capacity persons, capital
% per car, shaft area m2, maintenance
SPD = [1.0 1.6 2.5 3.5; ...
       0 18000 42000 78000; ...
       0 800 1800 3400];
% SPD rows: speed m/s, capital
% premium, maintenance premium
DOR = [4.8 5.0; 1.25 0.95; 0 7000];
% DOR rows: door cycle s, transfer
% s per passenger, capital premium
% columns: standard, wide
CTL = [1.0 0.72; 0.80 0.90; ...
       0 28000; 650 420; 0 1200];
% CTL rows: stop factor, fill factor,
% capital premium, standby W,
% maintenance premium; columns:
% conventional, destination control
POPF = 50; VOT = 22; RENT = 650;
ELEC = 0.22; DISC = 0.06; HOR = 20;
ANN = (1 - (1 + DISC)^(-HOR))/DISC;
PAR0 = [POPF VOT RENT 1 ELEC DISC ...
        0.72 1];
% PAR: popf, value of time, rent,
% capital scale, electricity price,
% discount, destination stop factor,
% transfer-time scale

% exact enumeration of the menu
MET = zeros(1520, 30);
r = 0;
for L = 3:9
  for ci = 1:5
    for si = 1:4
      for di = 1:2
        for ki = 1:2
          for zii = 1:3
            zi = zii - 1;
            if zi == 0 || L >= 4
              r = r + 1;
              MET(r, :) = evalDesign( ...
                L, ci, si, di, ki, zi, ...
                CFG, TAB, SPD, DOR, CTL);
            end
          end
        end
      end
    end
  end
end
nDes = r;
SC0 = scenCalc(MET, CFG, PAR0);
feas0 = (SC0(:, 1) <= 35) ...
      .* (SC0(:, 3) >= 12);
hdr = [CFG(1) CFG(2) POPF ...
       CFG(1)*POPF nDes sum(feas0) ...
       ANN HOR DISC 12 35 ...
       CFG(1)*POPF*CFG(3)*CFG(4) ...
       VOT RENT];
for j = 1:14, k = k + 1; V_(k) = hdr(j); end

% ---------- (A) designs ----------
% CON: [obj intMax hcMin capexMax
% npvMax intN1Max hcN1Min zoneReq
% ctrlReq]; obj 1 min NPV, 2 min
% capital, 3 min interval, 4 max HC%
% zoneReq -1 any, 0 unzoned, 1 zoned
% ctrlReq 0 any, else control index
% row: [mode L ci si di ki zi P S H
% RTT INT HC HCpct capex NPV awt
% INTn1 HCn1pct]
desRows = zeros(8, 19);
for mode = 1:8
  PAR = PAR0;
  CON = [1 35 12 1e18 1e18 1e18 0 -1 0];
  if mode == 2, CON(1) = 2; end
  if mode == 3
    CON(1) = 3; CON(4) = 1400000;
  end
  if mode == 4
    CON = [4 35 0 1e18 3600000 ...
           1e18 0 -1 0];
  end
  if mode == 5
    CON = [1 999 0 1e18 1e18 1e18 ...
           0 -1 0];
  end
  if mode == 6, CON(2) = 30; CON(3) = 14; end
  if mode == 7
    CON(6) = 38; CON(7) = 10.5;
  end
  if mode == 8, PAR(1) = 62.5; end
  d = searchCalc(MET, CFG, PAR, CON);
  row = [mode d];
  desRows(mode, :) = row;
  for j = 1:19, k = k + 1; V_(k) = row(j); end
end
desCh = desRows(1, 2:7);
idxCh = findDesign(MET, desCh);
capexCh = desRows(1, 15);
npvCh = desRows(1, 16);
intCh = desRows(1, 12);
hcpCh = desRows(1, 14);

% sensitivity pairs (popf, vot)
% row: [popf vot L ci si di ki zi
% capex NPV INT HCpct]
pairs = [42 12; 58 22; 50 50; 68 12];
for a = 1:4
  PAR = PAR0;
  PAR(1) = pairs(a, 1); PAR(2) = pairs(a, 2);
  CON = [1 35 12 1e18 1e18 1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR, CON);
  row = [pairs(a, 1) pairs(a, 2) ...
         d(1:6) d(14) d(15) d(11) d(13)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
end

% ---------- (B) ladders ----------
% row: [value L ci si di ki zi capex
% NPV INT HCpct]
ladPop = [35 42 50 58 68];
for a = 1:5
  PAR = PAR0; PAR(1) = ladPop(a);
  CON = [1 35 12 1e18 1e18 1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR, CON);
  row = [ladPop(a) d(1:6) d(14) d(15) ...
         d(11) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end
ladVot = [0 12 22 50 90];
for a = 1:5
  PAR = PAR0; PAR(2) = ladVot(a);
  CON = [1 35 12 1e18 1e18 1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR, CON);
  row = [ladVot(a) d(1:6) d(14) d(15) ...
         d(11) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end
ladK = [0.6 0.8 1 1.4 2];
for a = 1:5
  PAR = PAR0; PAR(4) = ladK(a);
  CON = [1 35 12 1e18 1e18 1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR, CON);
  row = [ladK(a) d(1:6) d(14) d(15) ...
         d(11) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end
ladHc = [11 12 13 14 15];
for a = 1:5
  CON = [1 35 ladHc(a) 1e18 1e18 ...
         1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR0, CON);
  row = [ladHc(a) d(1:6) d(14) d(15) ...
         d(11) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end
ladInt = [40 35 30 25 20];
for a = 1:5
  CON = [1 ladInt(a) 12 1e18 1e18 ...
         1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR0, CON);
  row = [ladInt(a) d(1:6) d(14) d(15) ...
         d(11) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

% ---------- (C) rivals ----------
% kind 1 rule of thumb, 2 least
% capital, 3 best conventional,
% 4 best zoned, 5 most capacity under
% NPV budget, 6 least interval under
% capital budget, 7 unconstrained,
% 8 chosen; row: [kind design row]
rivDes = zeros(8, 6);
rivDes(1, :) = [5 3 3 1 1 0];
rivDes(2, :) = desRows(2, 2:7);
CON = [1 35 12 1e18 1e18 1e18 0 -1 1];
d = searchCalc(MET, CFG, PAR0, CON);
rivDes(3, :) = d(1:6);
CON = [1 35 12 1e18 1e18 1e18 0 1 0];
d = searchCalc(MET, CFG, PAR0, CON);
rivDes(4, :) = d(1:6);
rivDes(5, :) = desRows(4, 2:7);
rivDes(6, :) = desRows(3, 2:7);
rivDes(7, :) = desRows(5, 2:7);
rivDes(8, :) = desCh;
for kind = 1:8
  ix = findDesign(MET, rivDes(kind, :));
  d = rowOf(MET, SC0, ix);
  row = [kind d];
  for j = 1:19, k = k + 1; V_(k) = row(j); end
end

% ---------- (D) tables ----------
% capacity row: [ci CC Pconv Pdcs
% shaft capital maintenance]
for ci = 1:5
  row = [ci TAB(1, ci) ...
         0.80*TAB(1, ci) 0.90*TAB(1, ci) ...
         TAB(3, ci) TAB(2, ci) ...
         TAB(4, ci)];
  for j = 1:7, k = k + 1; V_(k) = row(j); end
end
% speed row: [si v tv tsStd tsWide
% capitalPremium maintPremium]
for si = 1:4
  row = [si SPD(1, si) ...
         CFG(2)/SPD(1, si) ...
         DOR(1, 1) + SPD(1, si)/0.9 ...
         DOR(1, 2) + SPD(1, si)/0.9 ...
         SPD(2, si) SPD(3, si)];
  for j = 1:7, k = k + 1; V_(k) = row(j); end
end
% door/control row: [type idx param1
% param2 capitalPremium]; type 1 door
% (cycle, transfer), type 2 control
% (stop factor, fill factor)
for di = 1:2
  row = [1 di DOR(1, di) DOR(2, di) ...
         DOR(3, di)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
for ki = 1:2
  row = [2 ki CTL(1, ki) CTL(2, ki) ...
         CTL(3, ki)];
  for j = 1:5, k = k + 1; V_(k) = row(j); end
end
% zoning row: [zi split LlowAtL5
% LhighAtL5 popLow popHigh]
splits = [0 10 14];
for zii = 1:3
  zi = zii - 1; split = splits(zii);
  if zi == 0
    row = [0 0 5 0 1000 0];
  else
    Ll = round(5*split/CFG(1));
    if Ll < 1, Ll = 1; end
    if Ll > 4, Ll = 4; end
    row = [zi split Ll 5 - Ll ...
           split*POPF ...
           (CFG(1) - split)*POPF];
  end
  for j = 1:6, k = k + 1; V_(k) = row(j); end
end

% ---------- (E) chosen summary ----------
mCh = MET(idxCh, :);
Pch = mCh(7); SconvCh = mCh(8);
Sch = mCh(9); Hch = mCh(10);
RTTch = mCh(11); HCch = mCh(13);
awtCh = SC0(idxCh, 7);
annualCh = SC0(idxCh, 5);
% summary row: [P Sconv S H tv ts tp
% RTT INT HC HCpct awt capex core
% annual NPV]
row = [Pch SconvCh Sch Hch mCh(24) ...
       mCh(22) mCh(23) RTTch intCh ...
       HCch hcpCh awtCh capexCh ...
       mCh(15) annualCh npvCh];
for j = 1:16, k = k + 1; V_(k) = row(j); end
journeys = CFG(1)*POPF*CFG(3)*CFG(4);
rentC = mCh(15)*RENT;
maintC = mCh(16);
kwhTot = mCh(17) + mCh(18);
energyC = kwhTot*ELEC;
waitC = journeys*awtCh/3600*VOT;
% annual breakdown row: [rent maint
% energy wait annual]
row = [rentC maintC energyC waitC ...
       annualCh];
for j = 1:5, k = k + 1; V_(k) = row(j); end
% NPV breakdown row: [capex rentNPV
% maintNPV energyNPV waitNPV NPV]
row = [capexCh ANN*rentC ANN*maintC ...
       ANN*energyC ANN*waitC npvCh];
for j = 1:6, k = k + 1; V_(k) = row(j); end
% RTT variance row: [VarSconv VarH
% sdRTT]; Var(S) from stop-indicator
% pairs, Var(H) from the maximum
% distribution, covariance ignored
Nn = CFG(1);
p1 = 1 - (1 - 1/Nn)^Pch;
p2 = 1 - 2*(1 - 1/Nn)^Pch ...
     + (1 - 2/Nn)^Pch;
varS = Nn*p1*(1 - p1) ...
     + Nn*(Nn - 1)*(p2 - p1^2);
EH2 = 0;
for i = 1:Nn
  EH2 = EH2 + (2*i - 1) ...
        *(1 - ((i - 1)/Nn)^Pch);
end
varH = EH2 - Hch^2;
sfCh = CTL(1, desCh(5));
sdRTT = sqrt((sfCh*mCh(22))^2*varS ...
        + (2*mCh(24))^2*varH ...
        + 2*Pch*(0.35*mCh(23))^2 ...
        + (Sch + 1)*(0.1*mCh(30))^2);
row = [varS varH sdRTT];
for j = 1:3, k = k + 1; V_(k) = row(j); end
% RTT percentile row: [p RTTapprox]
ps = [0.01 0.05 0.25 0.5 0.75 0.95 0.99];
for a = 1:7
  row = [ps(a) RTTch + sdRTT*norminv(ps(a))];
  for j = 1:2, k = k + 1; V_(k) = row(j); end
end
% cashflow row: [year cf discCf cum]
cum = 0;
for yr = 0:20
  cf = annualCh;
  if yr == 0, cf = capexCh; end
  disc = cf/((1 + DISC)^yr);
  cum = cum + disc;
  row = [yr cf disc cum];
  for j = 1:4, k = k + 1; V_(k) = row(j); end
end
% headroom row: [demandPct demandPax
% HC marginPax marginPct utilisation]
demPax = 0.12*CFG(1)*POPF;
row = [12 demPax HCch HCch - demPax ...
       100*(HCch - demPax)/demPax ...
       demPax/HCch];
for j = 1:6, k = k + 1; V_(k) = row(j); end
% one-car-out row: [INTn1 HCn1
% HCn1pct INT HCpct]
row = [SC0(idxCh, 8) SC0(idxCh, 12) ...
       SC0(idxCh, 9) intCh hcpCh];
for j = 1:5, k = k + 1; V_(k) = row(j); end
% energy row: [kwhVar kwhStandby
% kwhTotal energyCost journeys
% waitHoursPerYear]
row = [mCh(17) mCh(18) kwhTot energyC ...
       journeys journeys*awtCh/3600];
for j = 1:6, k = k + 1; V_(k) = row(j); end

% ---------- (F) single toggles ----------
% 1 L-1, 2 L+1, 3 L+2, 4 capacity+1,
% 5 capacity+2, 6 speed-1, 7 speed-2,
% 8 door flip, 9 control flip,
% 10 zoning split 10, 11 zoning
% split 14, 12 L-1 with capacity+1
% row: [id valid serviceFeas dCapex
% dNPV dINT dHCpct newNPV]
for tid = 1:12
  des = desCh;
  if tid == 1, des(1) = des(1) - 1; end
  if tid == 2, des(1) = des(1) + 1; end
  if tid == 3, des(1) = des(1) + 2; end
  if tid == 4, des(2) = des(2) + 1; end
  if tid == 5, des(2) = des(2) + 2; end
  if tid == 6, des(3) = des(3) - 1; end
  if tid == 7, des(3) = des(3) - 2; end
  if tid == 8, des(4) = 3 - des(4); end
  if tid == 9, des(5) = 3 - des(5); end
  if tid == 10, des(6) = 1; end
  if tid == 11, des(6) = 2; end
  if tid == 12
    des(1) = des(1) - 1; des(2) = des(2) + 1;
  end
  valid = 1;
  if des(1) < 3 || des(1) > 9, valid = 0; end
  if des(2) < 1 || des(2) > 5, valid = 0; end
  if des(3) < 1 || des(3) > 4, valid = 0; end
  if des(6) > 0 && des(1) < 4, valid = 0; end
  if valid == 0
    row = [tid 0 0 0 0 0 0 npvCh];
  else
    ix = findDesign(MET, des);
    d = rowOf(MET, SC0, ix);
    svc = 0;
    if d(11) <= 35 && d(13) >= 12
      svc = 1;
    end
    row = [tid 1 svc d(14) - capexCh ...
           d(15) - npvCh d(11) - intCh ...
           d(13) - hcpCh d(15)];
  end
  for j = 1:8, k = k + 1; V_(k) = row(j); end
end

% ---------- (G) robustness ----------
% case 1 as designed, 2 population
% +20%, 3 hybrid working popf 35,
% 4 value of time x2, 5 capital
% +40%, 6 destination stop factor
% 0.85, 7 transfer time +30%,
% 8 rent and electricity doubled
% row: [case npvChosen INTchosen
% HCpctChosen npvRedesign regret
% L ci si di ki zi INTred HCpctRed];
% regret is negative when the chosen
% design itself breaks a service
% target under the scenario: minus
% the price of restoring service
for cs = 1:8
  PAR = PAR0;
  if cs == 2, PAR(1) = 60; end
  if cs == 3, PAR(1) = 35; end
  if cs == 4, PAR(2) = 44; end
  if cs == 5, PAR(4) = 1.4; end
  if cs == 6, PAR(7) = 0.85; end
  if cs == 7, PAR(8) = 1.3; end
  if cs == 8
    PAR(3) = 1300; PAR(5) = 0.44;
  end
  SCs = scenCalc(MET, CFG, PAR);
  npvChosen = SCs(idxCh, 6);
  CON = [1 35 12 1e18 1e18 1e18 0 -1 0];
  d = searchCalc(MET, CFG, PAR, CON);
  row = [cs npvChosen SCs(idxCh, 1) ...
         SCs(idxCh, 3) d(15) ...
         npvChosen - d(15) d(1:6) ...
         d(11) d(13)];
  for j = 1:14, k = k + 1; V_(k) = row(j); end
end

% ---------- (H) ten best feasible --
% row: [rank L ci si di ki zi capex
% NPV gap INT HCpct]
npvWork = SC0(:, 6) ...
        + 1e15*(1 - feas0);
secondGap = 0;
for rk = 1:10
  [v, ix] = min(npvWork);
  if rk == 2, secondGap = v - npvCh; end
  d = rowOf(MET, SC0, ix);
  row = [rk d(1:6) d(14) d(15) ...
         d(15) - npvCh d(11) d(13)];
  for j = 1:12, k = k + 1; V_(k) = row(j); end
  npvWork(ix) = 1e18;
end

% ---------- (I) identities ----------
% row: [nDesigns nFeas within1pct
% within5pct secondGap capexCh NPVch
% INTch HCpctCh]
feasNpv = SC0(feas0 == 1, 6);
row = [nDes sum(feas0) ...
       sum((feasNpv <= 1.01*npvCh)*1) ...
       sum((feasNpv <= 1.05*npvCh)*1) ...
       secondGap capexCh npvCh intCh ...
       hcpCh];
for j = 1:9, k = k + 1; V_(k) = row(j); end
% extremes row: [minNPVfeas
% maxNPVfeas minINTfeas maxHCpctFeas
% minCapexFeas maxHCpctAll minINTall]
row = [min(feasNpv) max(feasNpv) ...
       min(SC0(feas0 == 1, 1)) ...
       max(SC0(feas0 == 1, 3)) ...
       min(SC0(feas0 == 1, 4)) ...
       max(SC0(:, 3)) min(SC0(:, 1))];
for j = 1:7, k = k + 1; V_(k) = row(j); end

% ---------- (J) budget curve -------
% most handling capacity with
% interval <= 35 s under a capital
% budget; row: [budget L ci si di ki
% zi capex NPV INT HCpct]
buds = [900000 1050000 1200000 ...
        1350000 1500000 1800000];
for a = 1:6
  CON = [4 35 0 buds(a) 1e18 1e18 ...
         0 -1 0];
  d = searchCalc(MET, CFG, PAR0, CON);
  row = [buds(a) d(1:6) d(14) d(15) ...
         d(11) d(13)];
  for j = 1:11, k = k + 1; V_(k) = row(j); end
end

for j = 1:k, fprintf('%.10g\n', V_(j)); end

function m = evalDesign(L, ci, si, di, ...
                        ki, zi, CFG, ...
                        TAB, SPD, DOR, CTL)
    % one design row of MET; columns:
    % L ci si di ki zi P Sconv1 S1 H1
    % RTT1 INT HC capex core maint
    % kwhVar kwhStandby awt INTn1 HCn1
    % ts tp tv Sconv2 H2 RTT2 L1 L2
    % doorCycle
    Nn = CFG(1); FH = CFG(2);
    CC = TAB(1, ci);
    P = CTL(2, ki)*CC;
    tv = FH/SPD(1, si);
    doorCycle = DOR(1, di);
    tp = DOR(2, di);
    ts = doorCycle + SPD(1, si)/0.9;
    sf = CTL(1, ki);
    split = 0;
    if zi == 1, split = 10; end
    if zi == 2, split = 14; end
    if zi == 0
        Nz = [Nn 0]; base = [0 0];
        Lz = [L 0];
    else
        Ll = round(L*split/Nn);
        if Ll < 1, Ll = 1; end
        if Ll > L - 1, Ll = L - 1; end
        Nz = [split Nn - split];
        base = [0 split];
        Lz = [Ll L - Ll];
    end
    Sconv = [0 0]; Sz = [0 0];
    Hz = [0 0]; RTTz = [0 0];
    INT = 0; HC = 0; hTravel = 0;
    for z = 1:2
        if Lz(z) > 0
            Sconv(z) = Nz(z) ...
                *(1 - (1 - 1/Nz(z))^P);
            Sz(z) = sf*Sconv(z);
            ssum = 0;
            for i = 1:Nz(z) - 1
                ssum = ssum ...
                    + (i/Nz(z))^P;
            end
            Hz(z) = Nz(z) - ssum;
            RTTz(z) = 2*(base(z) + Hz(z))*tv ...
                + (Sz(z) + 1)*ts + 2*P*tp;
            INTz = RTTz(z)/Lz(z);
            if INTz > INT, INT = INTz; end
            HC = HC + 300*P*Lz(z)/RTTz(z);
            hTravel = hTravel ...
                + (base(z) + Hz(z)) ...
                  *Nz(z)/Nn;
        end
    end
    % one car out: worst single outage
    INTn1 = 0; HCn1 = 1e18;
    for z = 1:2
        if Lz(z) > 0
            INTa = 0; HCa = 0;
            for zz = 1:2
                Lzz = Lz(zz);
                if zz == z, Lzz = Lzz - 1; end
                if Lzz > 0
                    INTzz = RTTz(zz)/Lzz;
                    if INTzz > INTa
                        INTa = INTzz;
                    end
                    HCa = HCa + 300*P*Lzz ...
                          /RTTz(zz);
                elseif Lz(zz) > 0
                    INTa = 999;
                end
            end
            if INTa > INTn1, INTn1 = INTa; end
            if HCa < HCn1, HCn1 = HCa; end
        end
    end
    capex = L*(TAB(2, ci) + SPD(2, si) ...
            + DOR(3, di) + CTL(3, ki));
    if zi > 0, capex = capex + 60000; end
    core = L*(TAB(3, ci) + 5);
    maint = L*(TAB(4, ci) + SPD(3, si) ...
            + CTL(5, ki));
    journeysRef = Nn*50*CFG(3)*CFG(4);
    tripsRef = journeysRef/(P*0.55);
    carkm = tripsRef*2*hTravel*FH/1000;
    kwhVar = carkm*(0.55 + 0.012*CC);
    kwhStandby = L*CTL(4, ki)*8760 ...
                 /1000*0.55;
    awt = 0.575*INT;
    m = [L ci si di ki zi P Sconv(1) ...
         Sz(1) Hz(1) RTTz(1) INT HC ...
         capex core maint kwhVar ...
         kwhStandby awt INTn1 HCn1 ts ...
         tp tv Sconv(2) Hz(2) RTTz(2) ...
         Lz(1) Lz(2) doorCycle];
end

function SC = scenCalc(MET, CFG, PAR)
    % scenario metrics for every design
    % columns: INT HC HCpct capexScaled
    % annual NPV awt INTn1 HCn1pct
    % RTT1scenario S1effective HCn1
    popf = PAR(1); vot = PAR(2);
    rent = PAR(3); kscale = PAR(4);
    elec = PAR(5); disc = PAR(6);
    sfDCS = PAR(7); tpScale = PAR(8);
    Nn = CFG(1);
    P = MET(:, 7); ts = MET(:, 22);
    tp = MET(:, 23);
    sfBase = 1 - 0.28*(MET(:, 5) == 2)*1;
    sfScen = 1 - (1 - sfDCS) ...
             *(MET(:, 5) == 2)*1;
    dRTT1 = (sfScen - sfBase) ...
            .*MET(:, 8).*ts ...
            + 2*P.*tp*(tpScale - 1);
    dRTT2 = (sfScen - sfBase) ...
            .*MET(:, 25).*ts ...
            + 2*P.*tp*(tpScale - 1);
    RTT1 = MET(:, 11) + dRTT1;
    RTT2 = MET(:, 27) + dRTT2;
    L1 = MET(:, 28); L2 = MET(:, 29);
    L2safe = L2 + (L2 == 0)*1;
    has2 = (L2 > 0)*1;
    INT1 = RTT1./L1;
    INT2 = RTT2./L2safe.*has2;
    INT = INT1 + (INT2 - INT1) ...
          .*(INT2 > INT1)*1;
    HC = 300*P.*L1./RTT1 ...
         + 300*P.*L2./(RTT2 + (1 - has2)*1) ...
           .*has2;
    HCpct = 100*HC/(Nn*popf);
    % one car out under the scenario
    L1m = L1 - 1;
    L1mSafe = L1m + (L1m == 0)*1;
    INTa1 = RTT1./L1mSafe ...
            + 999*(L1m == 0)*1;
    INTa = INTa1 + (INT2 - INTa1) ...
           .*(INT2 > INTa1)*1;
    HCa = 300*P.*L1m./RTT1 ...
          + 300*P.*L2./(RTT2 + (1 - has2)*1) ...
            .*has2;
    L2m = L2 - 1;
    L2mSafe = L2m + (L2m == 0)*1;
    INTb2 = RTT2./L2mSafe.*has2 ...
            + 999*(has2.*(L2m == 0))*1;
    INTb = INT1 + (INTb2 - INT1) ...
           .*(INTb2 > INT1)*1;
    HCb = 300*P.*L1./RTT1 ...
          + 300*P.*(L2m.*has2) ...
            ./(RTT2 + (1 - has2)*1).*has2;
    INTn1 = INTa.*(1 - has2) ...
            + (INTa + (INTb - INTa) ...
               .*(INTb > INTa)*1).*has2;
    HCn1 = HCa.*(1 - has2) ...
           + (HCa + (HCb - HCa) ...
              .*(HCb < HCa)*1).*has2;
    HCn1pct = 100*HCn1/(Nn*popf);
    awt = 0.575*INT;
    journeys = Nn*popf*CFG(3)*CFG(4);
    capexS = kscale*MET(:, 14);
    annual = MET(:, 15)*rent + MET(:, 16) ...
        + (MET(:, 17)*popf/50 ...
           + MET(:, 18))*elec ...
        + journeys*awt/3600*vot;
    annF = (1 - (1 + disc)^(-20))/disc;
    NPV = capexS + annF*annual;
    S1eff = MET(:, 8).*sfScen;
    SC = [INT HC HCpct capexS annual ...
          NPV awt INTn1 HCn1pct RTT1 ...
          S1eff HCn1];
end

function d = searchCalc(MET, CFG, PAR, CON)
    % exact optimum over the menu under
    % the constraint row CON; returns
    % the 19-column design row
    SC = scenCalc(MET, CFG, PAR);
    viol = (SC(:, 1) > CON(2))*1 ...
         + (SC(:, 3) < CON(3))*1 ...
         + (SC(:, 4) > CON(4))*1 ...
         + (SC(:, 6) > CON(5))*1 ...
         + (SC(:, 8) > CON(6))*1 ...
         + (SC(:, 9) < CON(7))*1;
    if CON(8) == 0
        viol = viol + (MET(:, 6) > 0)*1;
    elseif CON(8) == 1
        viol = viol + (MET(:, 6) == 0)*1;
    end
    if CON(9) > 0
        viol = viol ...
             + (MET(:, 5) ~= CON(9))*1;
    end
    if CON(1) == 1
        score = -SC(:, 6);
    elseif CON(1) == 2
        score = -SC(:, 4);
    elseif CON(1) == 3
        score = -SC(:, 1);
    else
        score = SC(:, 3);
    end
    [v, ix] = max(score ...
                  - 1e15*(viol > 0)*1);
    d = rowOf(MET, SC, ix);
end

function d = rowOf(MET, SC, ix)
    % d = [L ci si di ki zi P S H RTT
    % INT HC HCpct capex NPV awt INTn1
    % HCn1pct]
    d = [MET(ix, 1:6) MET(ix, 7) ...
         SC(ix, 11) MET(ix, 10) ...
         SC(ix, 10) SC(ix, 1) SC(ix, 2) ...
         SC(ix, 3) SC(ix, 4) SC(ix, 6) ...
         SC(ix, 7) SC(ix, 8) SC(ix, 9)];
end

function ix = findDesign(MET, des)
    ix = 0;
    for r = 1:1520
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
