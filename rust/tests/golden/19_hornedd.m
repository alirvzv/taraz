% Single-machine scheduling with release dates and
% preemption: 1 | r_j; pmtn | L_max.  Eight jobs, one
% machine, a job cannot start before its release time
% r(j) and may be preempted (resumed later without loss).
% Processing times p(j), due dates d(j), all in hours:
%
%   j    1  2  3  4  5  6  7  8
%   r(j) 0  2  0  4  7  9 11 13
%   p(j) 8  2  3  3  2  3  2  4
%   d(j) 9  5 20 14 12 25 24 30
%
% Objective: minimise the maximum lateness
%   L_max = max_j (C(j) - d(j))
% over completion times C(j).  A job released late with
% an early due date forces a choice: keep working on the
% job in hand (and be late on the new one), or preempt
% and serve the urgent job first.
%
% Horn's algorithm (Horn 1974; see Pinedo, Scheduling:
% Theory, Algorithms, and Systems, the 1|r_j; pmtn|L_max
% result): at every moment run the available job with
% the earliest due date, preempting when a newly released
% job has an earlier due date.  It is optimal for L_max
% among all preemptive schedules: whenever the machine
% is busy it processes a job of minimum due date among
% the released ones, and an exchange argument shows no
% preemptive schedule can finish the last job of any
% such "urgent set" earlier.  Here job 1 is a long job
% (p = 8, d = 9) that EDD starts at time 0 because it is
% the most urgent job available; job 2 is released at
% t = 2 with d = 5.  Nonpreemptive EDD cannot react and
% job 2 finishes 5 hours late; Horn preempts job 1,
% serves job 2 first, and the maximum lateness drops.
%
% This script runs Horn's rule, then the nonpreemptive
% EDD rule on the same instance (at each decision point
% the available job with the earliest due date, no
% preemption allowed), then a simple lower bound:
%   LB = max_j (r(j) + p(j) - d(j)),
% valid for every schedule, preemptive or not, because
% C(j) >= r(j) + p(j) always.
%
% Printed numbers, in order (the witness consumes
% exactly this sequence):
%   L_max of Horn's rule, the eight completion times,
%   the number of preemptions, L_max of nonpreemptive
%   EDD, its eight completion times, the lower bound,
%   and the index of a job attaining Horn's L_max.

r = [0 2 0 4 7 9 11 13];
p = [8 2 3 3 2 3 2 4];
d = [9 5 20 14 12 25 24 30];
n = length(p);

% ---- Horn's rule: preemptive EDD, event driven ----
rem = p;
C = zeros(1, n);
t = 0;
done = 0;
pieces = 0;
while done < n
    avail = (r <= t) & (rem > 0);
    if ~any(avail)
        t = min(r(rem > 0));
        avail = (r <= t) & (rem > 0);
    end
    cand = find(avail);
    j = cand(d(cand) == min(d(cand)));
    j = j(1);
    rel = r(r > t);
    if isempty(rel)
        nxt = Inf;
    else
        nxt = min(rel);
    end
    run = min(rem(j), nxt - t);
    rem(j) = rem(j) - run;
    t = t + run;
    pieces = pieces + 1;
    if rem(j) == 0
        C(j) = t;
        done = done + 1;
    end
end
Lpre = C - d;
Lmax_pre = max(Lpre);
jstar = find(Lpre == Lmax_pre);
jstar = jstar(1);
preemptions = pieces - n;

% ---- nonpreemptive EDD on the same instance ----
left = true(1, n);
C2 = zeros(1, n);
t = 0;
for k = 1:n
    avail = left & (r <= t);
    if ~any(avail)
        t = min(r(left));
        avail = left & (r <= t);
    end
    cand = find(avail);
    j = cand(d(cand) == min(d(cand)));
    j = j(1);
    t = t + p(j);
    C2(j) = t;
    left(j) = false;
end
Lmax_non = max(C2 - d);

LB = max(r + p - d);

disp(Lmax_pre);
disp(C);
disp(preemptions);
disp(Lmax_non);
disp(C2);
disp(LB);
disp(jstar);
