% Job-shop priority simulation with a struct array of jobs
% (step 999): discrete-event simulation of one machine,
% three job classes, nonpreemptive priority vs FCFS on the
% SAME arrival trace, checked against Cobham (1954) and
% Pollaczek-Khinchine mean waits.
%
% Why a struct array: in simulation coursework each entity
% (job, customer, part) carries named attributes, and the
% MATLAB idiom is a struct array jobs(i).arrival /
% .service / .priority / .wait. Measured 2026-12-29
% (notes/COMPETITOR-BENCH-2026-12-29-fa.md) Taraz built a
% 10,000-element struct array 87x slower than Octave
% (220.6 s); this workflow is the course-shaped workload
% behind that number, kept as a regression witness while
% the struct path is repaired. Entities are built in one
% struct() call from cell arrays (the preallocation idiom
% MATLAB teaches for struct arrays), the event loop reads
% and writes fields per job, and statistics use field
% concatenation [jobs.wait] with logical masks.
%
% Model (synthetic teaching data, not a measured shop):
%   class k = 1 urgent, 2 normal, 3 background
%   lam = arrival rate     [0.40 0.35 0.20]  jobs/hour
%   ms  = mean service     [0.50 0.80 1.10]  hours, exponential
%   rho_k = lam_k*ms_k = [0.20 0.28 0.22], rho = 0.70
% Analytic truth (independent of the simulation):
%   W0 = (1/2)*sum lam_k*E[S_k^2], E[S_k^2] = 2*ms_k^2
%      = 0.566 hour mean residual service.
%   Nonpreemptive priority (Cobham): with sigma_k the
%   cumulative load of classes 1..k,
%     Wq_k = W0 / ((1-sigma_{k-1})*(1-sigma_k))
%          = [0.7075, 1.3606, 3.6282] hours.
%   FCFS (Pollaczek-Khinchine): Wq = W0/(1-rho) = 1.8867
%   hours for every class. Priority therefore cuts urgent
%   waiting by ~63% and pays for it on background jobs,
%   while the load-weighted mean wait is discipline-free
%   (work conservation): sum rho_k*Wq_k is the same.
%
% Simulation: N = 5000 jobs, rng(999) seeded so the trace
% reproduces exactly; arrivals are a Poisson process of
% total rate 0.95 split by class shares lam/0.95 (thinning),
% service exponential per class. The first 1000 jobs are
% warm-up and excluded from the reported means. Both
% disciplines run on the identical struct-array trace, so
% the comparison is paired, not two independent samples.
% Every job is printed (arrival service priority waitP
% waitF) so an independent witness can replay both event
% disciplines exactly and recompute every statistic.

rng(999);
N = 5000;
warm = 1000;
lam = [0.40 0.35 0.20];
ms = [0.50 0.80 1.10];
lamTot = sum(lam);
rho = lam .* ms;
rhoTot = sum(rho);
W0 = 0.5 * sum(lam .* 2 .* ms .^ 2);
sigma = cumsum(rho);
WqP = zeros(1, 3);
for k = 1:3
  if k == 1
    sPrev = 0;
  else
    sPrev = sigma(k - 1);
  end
  WqP(k) = W0 / ((1 - sPrev) * (1 - sigma(k)));
end
WqF = W0 / (1 - rhoTot);

% --- generate the trace, build the struct array in one call
inter = -log(rand(N, 1)) / lamTot;
arrival = cumsum(inter);
u = rand(N, 1);
share = lam / lamTot;
pri = ones(N, 1);
pri(u >= share(1)) = 2;
pri(u >= share(1) + share(2)) = 3;
serv = zeros(N, 1);
for k = 1:3
  idx = (pri == k);
  serv(idx) = -log(rand(sum(idx), 1)) * ms(k);
end
jobs = struct('arrival', num2cell(arrival.'), ...
              'service', num2cell(serv.'), ...
              'priority', num2cell(pri.'), ...
              'wait', num2cell(zeros(1, N)), ...
              'start', num2cell(zeros(1, N)), ...
              'depart', num2cell(zeros(1, N)));

% --- discrete-event loop, nonpreemptive priority
% waiting holds indices of arrived, unstarted jobs in
% arrival order; at each departure the smallest priority
% number wins, ties keep arrival order (first minimum).
t = 0;
nextIdx = 1;
waiting = [];
done = 0;
while done < N
  while nextIdx <= N && jobs(nextIdx).arrival <= t
    waiting(end + 1) = nextIdx;
    nextIdx = nextIdx + 1;
  end
  if isempty(waiting)
    t = jobs(nextIdx).arrival;
  else
    pos = 1;
    bestPri = jobs(waiting(1)).priority;
    for j = 2:numel(waiting)
      pj = jobs(waiting(j)).priority;
      if pj < bestPri
        bestPri = pj;
        pos = j;
      end
    end
    i = waiting(pos);
    waiting(pos) = [];
    jobs(i).start = t;
    jobs(i).wait = t - jobs(i).arrival;
    jobs(i).depart = t + jobs(i).service;
    t = jobs(i).depart;
    done = done + 1;
  end
end
waitP = [jobs.wait];
departP = [jobs.depart];

% --- same trace under FCFS: start = max(arrival, prev depart)
% in arrival order, written back into the same struct array.
prevDepart = 0;
for i = 1:N
  st = max(jobs(i).arrival, prevDepart);
  jobs(i).start = st;
  jobs(i).wait = st - jobs(i).arrival;
  jobs(i).depart = st + jobs(i).service;
  prevDepart = jobs(i).depart;
end
waitF = [jobs.wait];

% --- statistics after warm-up, by field concatenation + masks
priAll = [jobs.priority];
keep = (warm + 1):N;
fprintf('JOBSHOP999 N %d warm %d rho %.6f W0 %.6f\n', ...
        N, warm, rhoTot, W0);
fprintf('ANALYTIC WqP %.6f %.6f %.6f WqF %.6f\n', ...
        WqP(1), WqP(2), WqP(3), WqF);
for k = 1:3
  mask = keep(priAll(keep) == k);
  fprintf('CLASS %d n %d simWqP %.6f simWqF %.6f\n', ...
          k, numel(mask), mean(waitP(mask)), mean(waitF(mask)));
end
busy = sum([jobs.service]);
fprintf('UTIL %.6f MAKESPAN %.6f\n', busy / max(departP), max(departP));
fprintf('TRACE %d\n', N);
for i = 1:N
  fprintf('%.10g %.10g %d %.10g %.10g\n', ...
          jobs(i).arrival, jobs(i).service, jobs(i).priority, ...
          waitP(i), waitF(i));
end
