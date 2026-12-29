% Ambulance stationing by the exact hypercube model
% (step 1003): the location thread already holds
% p-median, p-center, maximal covering, set-covering
% location, hub location and UFLP, and the queueing
% thread holds M/M/c (erlangc.m), M/M/c/K (mmck.m),
% Erlang-A abandonment, Jackson networks and MVA --
% but no workflow joins the two: where units sit
% decides who is dispatched, dispatch decides each
% unit's busy fraction, and the busy fractions decide
% how often the nearest unit is unavailable.  That
% joint mechanism is Larson's hypercube queueing
% model (Larson, 1974), and it is absent here.
%
% Model: n distinguishable ambulances at fixed
% stations, m demand zones.  Calls from zone j arrive
% as a Poisson stream of rate lam(j) per hour; service
% (travel out, on scene, hospital, clear) is
% exponential with mean 1/mu = 50 minutes, the same
% for every unit -- a labelled simplification.  Each
% zone has a fixed preference list, nearest station
% first by the travel-time matrix T(i,j) in minutes;
% a call takes the highest-preference free unit.  If
% every unit is busy the call leaves the district
% (mutual aid from a neighbour); that all-busy
% probability is reported, not hidden, and response
% times are conditional on a district unit answering.
%
% Method: exact continuous-time Markov chain on the
% 2^n busy/free subsets -- feasible because n is
% small; for a city fleet the state space explodes
% and Larson's approximate hypercube equations (or
% simulation) replace the exact solve, which is the
% honest limit of this workflow.  The generator Q is
% built state by state and the stationary vector pi
% solves pi*Q = 0, sum(pi) = 1 by one linear solve.
% From pi: each unit's busy fraction rho(i), the
% dispatch probabilities f(i,j) (unit i answers a
% zone-j call), expected response time per zone, the
% demand-weighted mean, the worst zone, and the
% share of answered calls reached within 8 minutes.
%
% Two identities audit the solve from outside the
% model: the all-busy probability must equal the
% Erlang-B loss formula B(a,n) with offered load
% a = sum(lam)/mu (the count of busy units is a
% birth-death process whatever the dispatch rule),
% and sum(rho) must equal a*(1-B).  The textbook
% independence approximation -- every unit busy
% independently with the mean busy fraction -- is
% computed beside the exact answer so its error is
% measured, not asserted.
%
% Decisions, each re-solved exactly, never trusted
% from the base case: (1) relocate unit 4 to a site
% nearer the remote zone 6 but farther from zones
% 4-5 -- efficiency (mean, 8-minute coverage) against
% equity (worst zone); (2) demand grows 30 percent;
% (3) one unit out of service for a shift.  All data
% are synthetic and stated in the code; travel times
% are deterministic, so congestion, time-of-day
% demand and hospital handover queues are outside
% the model and named as such in the note.

lam = [0.55 0.42 0.38 0.30 0.22 0.15];   % calls/hour
mu = 1.2;                                % services/hour
TA = [ 4  7 10 14 18 22;
       8  5  8 12 15 19;
      13 10  6  8 11 15;
      19 16 13  9  7 10];                % minutes
TB = TA;
TB(4, :) = [16 14 11 12 10 6];           % relocated unit 4

m = 6;
nscen = 4;
meanResp = zeros(1, nscen);
worstResp = zeros(1, nscen);
cov8sys = zeros(1, nscen);
blockP = zeros(1, nscen);

for scen = 1:nscen
    if scen == 2
        Tfull = TB;
    else
        Tfull = TA;
    end
    if scen == 3
        lamS = 1.3 * lam;
    else
        lamS = lam;
    end
    if scen == 4
        nact = 3;                        % unit 4 down
    else
        nact = 4;
    end
    T = Tfull(1:nact, :);
    [~, pref] = sort(T, 1);              % pref(:,j) list
    N = 2^nact;
    Q = zeros(N, N);
    for s = 0:N-1
        for j = 1:m
            for r = 1:nact
                k = pref(r, j);
                if bitand(s, 2^(k-1)) == 0
                    Q(s+1, s + 2^(k-1) + 1) = ...
                        Q(s+1, s + 2^(k-1) + 1) + lamS(j);
                    break;
                end
            end
        end
        for k = 1:nact
            if bitand(s, 2^(k-1)) > 0
                Q(s+1, s - 2^(k-1) + 1) = ...
                    Q(s+1, s - 2^(k-1) + 1) + mu;
            end
        end
    end
    for s = 1:N
        Q(s, s) = -sum(Q(s, :));
    end
    A = Q';
    A(N, :) = ones(1, N);
    rhs = zeros(N, 1);
    rhs(N) = 1;
    pi = A \ rhs;

    rho = zeros(1, nact);
    for s = 0:N-1
        for k = 1:nact
            if bitand(s, 2^(k-1)) > 0
                rho(k) = rho(k) + pi(s+1);
            end
        end
    end
    block = pi(N);
    f = zeros(nact, m);
    for s = 0:N-1
        for j = 1:m
            for r = 1:nact
                k = pref(r, j);
                if bitand(s, 2^(k-1)) == 0
                    f(k, j) = f(k, j) + pi(s+1);
                    break;
                end
            end
        end
    end
    ET = sum(f .* T, 1) / (1 - block);
    cov8 = sum(f .* (T <= 8), 1) / (1 - block);
    meanResp(scen) = sum(lamS .* ET) / sum(lamS);
    worstResp(scen) = max(ET);
    cov8sys(scen) = sum(lamS .* cov8) / sum(lamS);
    blockP(scen) = block;

    fprintf('SCEN %d nact %d block %.10g mean %.10g worst %.10g cov8 %.10g\n', ...
        scen, nact, block, meanResp(scen), ...
        worstResp(scen), cov8sys(scen));
    fprintf('RHO %d', scen);
    for k = 1:nact
        fprintf(' %.10g', rho(k));
    end
    fprintf('\nET %d', scen);
    for j = 1:m
        fprintf(' %.10g', ET(j));
    end
    fprintf('\nCOV8 %d', scen);
    for j = 1:m
        fprintf(' %.10g', cov8(j));
    end
    fprintf('\nF1 %d', scen);            % first-choice share
    for j = 1:m
        fprintf(' %.10g', f(pref(1, j), j));
    end
    fprintf('\n');
    if scen == 1
        rhoA = rho;
        fA = f;
        prefA = pref;
    end
end

% Outside audit: Erlang-B and mean busy count.
a = sum(lam) / mu;
B = 1;
for k = 1:4
    B = a * B / (k + a * B);
end
fprintf('ERLANG a %.10g B %.10g meanBusy %.10g sumRhoA %.10g\n', ...
    a, B, a * (1 - B), sum(rhoA));

% Independence approximation beside the exact answer.
rhobar = sum(rhoA) / 4;
blockInd = rhobar^4;
ETind = zeros(1, m);
for j = 1:m
    acc = 0;
    for r = 1:4
        acc = acc + rhobar^(r-1) * (1 - rhobar) ...
            * TA(prefA(r, j), j);
    end
    ETind(j) = acc / (1 - blockInd);
end
fprintf('IND rhobar %.10g block %.10g mean %.10g\n', ...
    rhobar, blockInd, sum(lam .* ETind) / sum(lam));
fprintf('ETIND');
for j = 1:m
    fprintf(' %.10g', ETind(j));
end
fprintf('\n');

% Decision: relocation judged on mean and coverage
% (efficiency) and worst zone (equity), separately.
fprintf('DECIDE meanA %.10g meanB %.10g worstA %.10g worstB %.10g covA %.10g covB %.10g\n', ...
    meanResp(1), meanResp(2), worstResp(1), ...
    worstResp(2), cov8sys(1), cov8sys(2));
fprintf('GROW blockBase %.10g blockGrow %.10g meanGrow %.10g\n', ...
    blockP(1), blockP(3), meanResp(3));
fprintf('DOWN block %.10g mean %.10g worst %.10g\n', ...
    blockP(4), meanResp(4), worstResp(4));
