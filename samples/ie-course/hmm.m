% Hidden Markov model for machine-health monitoring:
% a machine is healthy or degraded, the state is not
% observed, and only a vibration symbol (low, nominal,
% high) is recorded each shift.  Which regime was the
% machine in, when did it switch, what happens next,
% and what goes wrong if the dynamics are ignored or
% the parameters are fitted to one short history?
%
% The course set had observed Markov chains
% (markov.m), MDPs (mdp.m), Kalman filtering for
% continuous states (kalman.m) and survival models
% (survival.m), but no hidden-state workflow: no
% forward-backward smoothing, no Viterbi decoding,
% no Baum-Welch estimation.  This is that workflow.
%
% References: Baum and Petrie (1966) and Baum et al.
% (1970) for the forward-backward recursions and the
% EM re-estimation; Viterbi (1967) for the most
% likely path; Rabiner (1989), "A tutorial on hidden
% Markov models", for the scaled recursions used
% here.
%
% Model.  State 1 healthy, state 2 degraded.
% Transition matrix A = [0.92 0.08; 0.15 0.85], so
% the mean dwell is 12.5 shifts healthy and 6.67
% degraded, and the stationary distribution is
% [0.6522 0.3478].  Emission matrix over symbols
% 1, 2, 3 (low, nominal, high vibration)
% B = [0.70 0.25 0.05; 0.10 0.35 0.55]: a high
% reading is 11 times likelier when degraded, a low
% reading 7 times likelier when healthy.  Initial
% distribution pi = [0.9 0.1].  One synthetic history
% of T = 16 shifts is decoded; the true path (six
% healthy shifts, then degraded from shift 7) and
% the observations are printed first, including a
% single high spike at shift 5 while still healthy.
% The parameters and the history are synthetic,
% chosen for this workflow.  The witness recomputes
% every number by enumerating all 2^16 = 65536 state
% paths (exact integer weights for the headline
% quantities), sharing no recursion with this script.
%
% Decoding.  The log-likelihood of the history is
% -15.4340.  Both Viterbi and posterior (smoothed)
% decoding place the switch at shift 5, two shifts
% early: the spike at shift 5 plus the high readings
% from shift 7 onward pull the smoothed probability
% of degraded at shifts 5 and 6 to 0.584 and 0.562,
% just over half.  Accuracy against the true path is
% 14/16 = 0.875 for both decoders, and the Viterbi
% path carries only 0.4081 of the posterior mass:
% the single best explanation is not even half the
% story, which is exactly what the smoothed
% probabilities say and a hard path hides.  Filtering
% (past only) and smoothing (whole history) differ
% by up to 0.4437 in the degraded probability, at
% shift 6 (filtered 0.1178, smoothed 0.5615): in
% real time the spike is ambiguous, in hindsight
% the later high readings convict it.  The expected
% posterior accuracy is 0.9300, an expected 1.1204
% decoding errors, and the expected number of
% switches is 1.2895 against the one true switch.
%
% Ignoring the dynamics.  A planner who treats the
% symbols as independent draws from the stationary
% mixture [0.4913 0.2848 0.2239] and classifies each
% shift on its own gets log-likelihood -19.2935,
% 3.86 worse, and accuracy 12/16 = 0.75: the spike
% is called degraded, the nominal readings at shifts
% 10, 11 and 15 are called healthy.  Persistence is
% the information; deleting it deletes the regime.
%
% Fitting to one history.  Baum-Welch from a
% perturbed start (A = [0.8 0.2; 0.3 0.7],
% B = [0.5 0.3 0.2; 0.2 0.3 0.5], pi = [0.5 0.5])
% raises the log-likelihood monotonically from
% -17.0861 to -11.2637 in 15 iterations, well above
% the -15.4340 of the parameters that generated the
% regime story.  The fitted model is degenerate:
% degraded becomes absorbing (A(2,1) = 3.3e-12) and
% the emission rows acquire numerical zeros.
% Sixteen shifts cannot identify eleven free
% parameters; EM finds a sharper story than the
% truth and the likelihood rewards it.  Decoded
% accuracy under the fitted parameters is even
% 16/16 in sample, so the damage is invisible until
% the model is asked about recovery from degraded,
% which it now calls impossible.
%
% Sensitivity and mis-specification.  The profile
% log-likelihood over the healthy-to-degraded rate
% a12 rises from -17.3449 at a12 = 0.01 to a peak
% near a12 = 0.32, four times the true 0.08: one
% observed switch in six healthy shifts is weak
% evidence and the likelihood knows it.  Assuming no
% persistence at all (A = [0.5 0.5; 0.5 0.5]) costs
% 2.19 log-likelihood points yet decodes 15/16,
% better than the true parameters on this history:
% accuracy on 16 shifts is too coarse to grade a
% model, the likelihood is not.  Swapping the
% emission rows (labelling the regimes backwards)
% keeps a middling log-likelihood of -16.3653 while
% decoding accuracy collapses to 2/16 = 0.125, the
% label-switching trap in miniature.
%
% Printed, in order: T (1); observations (16); true
% path (16); pi (2), A rows (4), B rows (6);
% stationary distribution (2), mean dwells (2),
% stationary symbol mixture (3); log-likelihood,
% naive iid log-likelihood, Viterbi log-probability,
% Viterbi posterior share, expected posterior
% accuracy, expected number of decoding errors,
% expected transition counts xi summed over time
% (4, row-major), expected number of switches (11);
% Viterbi path (16), posterior path (16), naive path
% (16); smoothed P(degraded) per shift (16),
% filtered P(degraded) per shift (16), smoothed
% entropy per shift in nats (16), naive posterior
% P(degraded) per shift (16), maximum absolute
% filtering-versus-smoothing difference (1);
% accuracies of Viterbi, posterior and naive
% decoding (3); next-shift state distribution (2),
% next-shift symbol distribution (3), P(degraded)
% at T+2, T+3, T+4, T+8 (4); Baum-Welch
% log-likelihoods at iterations 0 to 15 (16), fitted
% pi (2), fitted A rows (4), fitted B rows (6),
% fitted posterior and Viterbi accuracies (2);
% sensitivity rows for a12 in [0.01 0.02 0.04 0.08
% 0.12 0.16 0.24 0.32 0.48], four numbers each: a12,
% log-likelihood, smoothed P(degraded) at shift 6,
% smoothed P(degraded) at shift 16; two
% mis-specification rows (no persistence, swapped
% emissions), four numbers each: log-likelihood,
% Viterbi accuracy, posterior accuracy, smoothed
% P(degraded) at shift 16; finally eight boolean
% checks.

T = 16;
obs = [1 1 1 1 3 1 3 3 3 2 2 3 3 3 2 3];
truePath = [1 1 1 1 1 1 2 2 2 2 2 2 2 2 2 2];
pi0 = [0.9 0.1];
A = [0.92 0.08; 0.15 0.85];
B = [0.70 0.25 0.05; 0.10 0.35 0.55];

stat = [A(2, 1), A(1, 2)] / (A(1, 2) + A(2, 1));
dwell = [1 / (1 - A(1, 1)), 1 / (1 - A(2, 2))];
mix = stat * B;

[gamma, filt, loglik, xiSum] = fb(A, B, pi0, obs);
[vitPath, vitLogp] = vit(A, B, pi0, obs);
postPath = zeros(1, T);
expAccSum = 0;
for t = 1:T
    [bv, bi] = max(gamma(t, :));
    postPath(t) = bi;
    expAccSum = expAccSum + bv;
end
naivePath = zeros(1, T);
naivePost2 = zeros(1, T);
naiveLL = 0;
for t = 1:T
    naiveLL = naiveLL + log(mix(obs(t)));
    naivePost2(t) = stat(2) * B(2, obs(t)) / mix(obs(t));
    [bv, bi] = max(stat .* B(:, obs(t))');
    naivePath(t) = bi;
end
gamma2 = gamma(:, 2)';
filt2 = filt(:, 2)';
entropy = zeros(1, T);
for t = 1:T
    g = gamma2(t);
    entropy(t) = -(g * log(g) + (1 - g) * log(1 - g));
end
maxDiff = max(abs(gamma2 - filt2));
vitAcc = sum(vitPath == truePath) / T;
postAcc = sum(postPath == truePath) / T;
naiveAcc = sum(naivePath == truePath) / T;

% Prediction from the smoothed final distribution.
pNextState = gamma(T, :) * A;
pNextSym = pNextState * B;
ahead = zeros(1, 4);
ks = [2 3 4 8];
for i = 1:4
    Ak = eye(2);
    for j = 1:ks(i)
        Ak = Ak * A;
    end
    ahead(i) = (gamma(T, :) * Ak)(2);
end

% Baum-Welch from a perturbed start, 15 updates.
Aw = [0.8 0.2; 0.3 0.7];
Bw = [0.5 0.3 0.2; 0.2 0.3 0.5];
piw = [0.5 0.5];
bwLL = zeros(1, 16);
for it = 1:16
    [gw, fw, llw, xiw] = fb(Aw, Bw, piw, obs);
    bwLL(it) = llw;
    if it < 16
        piw = gw(1, :);
        Aw = xiw ./ (sum(xiw, 2) * ones(1, 2));
        Bnew = zeros(2, 3);
        for t = 1:T
            Bnew(:, obs(t)) = Bnew(:, obs(t)) + gw(t, :)';
        end
        Bw = Bnew ./ (sum(Bnew, 2) * ones(1, 3));
    end
end
bwPostPath = zeros(1, T);
for t = 1:T
    [bv, bi] = max(gw(t, :));
    bwPostPath(t) = bi;
end
[bwVitPath, bwVitLogp] = vit(Aw, Bw, piw, obs);
bwPostAcc = sum(bwPostPath == truePath) / T;
bwVitAcc = sum(bwVitPath == truePath) / T;

% Sensitivity of the likelihood to a12.
a12List = [0.01 0.02 0.04 0.08 0.12 0.16 0.24 0.32 0.48];
sensRows = zeros(numel(a12List), 4);
for i = 1:numel(a12List)
    a12 = a12List(i);
    As = [1 - a12, a12; 0.15 0.85];
    [gs, fs, lls, xis] = fb(As, B, pi0, obs);
    sensRows(i, :) = [a12, lls, gs(6, 2), gs(T, 2)];
end

% Mis-specification: no persistence, swapped rows.
misRows = zeros(2, 4);
Am = [0.5 0.5; 0.5 0.5];
[gm, fm, llm, xim] = fb(Am, B, stat, obs);
[vm, lvm] = vit(Am, B, stat, obs);
pm = zeros(1, T);
for t = 1:T
    [bv, bi] = max(gm(t, :));
    pm(t) = bi;
end
misRows(1, :) = [llm, sum(vm == truePath) / T, ...
    sum(pm == truePath) / T, gm(T, 2)];
Bm = [B(2, :); B(1, :)];
[gm, fm, llm, xim] = fb(A, Bm, pi0, obs);
[vm, lvm] = vit(A, Bm, pi0, obs);
for t = 1:T
    [bv, bi] = max(gm(t, :));
    pm(t) = bi;
end
misRows(2, :) = [llm, sum(vm == truePath) / T, ...
    sum(pm == truePath) / T, gm(T, 2)];

pr(T);
pr(obs);
pr(truePath);
pr(pi0);
pr(A(1, :));
pr(A(2, :));
pr(B(1, :));
pr(B(2, :));
pr(stat);
pr(dwell);
pr(mix);
pr([loglik, naiveLL, vitLogp, exp(vitLogp - loglik), ...
    expAccSum / T, T - expAccSum]);
pr(xiSum(1, :));
pr(xiSum(2, :));
pr(xiSum(1, 2) + xiSum(2, 1));
pr(vitPath);
pr(postPath);
pr(naivePath);
pr(gamma2);
pr(filt2);
pr(entropy);
pr(naivePost2);
pr(maxDiff);
pr([vitAcc, postAcc, naiveAcc]);
pr(pNextState);
pr(pNextSym);
pr(ahead);
pr(bwLL);
pr(piw);
pr(Aw(1, :));
pr(Aw(2, :));
pr(Bw(1, :));
pr(Bw(2, :));
pr([bwPostAcc, bwVitAcc]);
for i = 1:size(sensRows, 1)
    pr(sensRows(i, :));
end
for i = 1:2
    pr(misRows(i, :));
end
pr(vitAcc > naiveAcc);
pr(bwLL(16) > bwLL(1));
pr(bwLL(16) > loglik);
pr(Aw(2, 1) < 0.01);
pr(gamma2(T) > 0.95);
pr(maxDiff > 0.05);
pr(sensRows(8, 2) > sensRows(1, 2));
pr(naiveLL < loglik);

function [gamma, filt, loglik, xiSum] = fb(A, B, pi0, obs)
    % Scaled forward-backward (Rabiner 1989).
    T = numel(obs);
    alpha = zeros(T, 2);
    c = zeros(1, T);
    alpha(1, :) = pi0 .* B(:, obs(1))';
    c(1) = sum(alpha(1, :));
    alpha(1, :) = alpha(1, :) / c(1);
    for t = 2:T
        alpha(t, :) = (alpha(t - 1, :) * A) ...
            .* B(:, obs(t))';
        c(t) = sum(alpha(t, :));
        alpha(t, :) = alpha(t, :) / c(t);
    end
    loglik = sum(log(c));
    beta = zeros(T, 2);
    beta(T, :) = [1 1];
    for t = T - 1:-1:1
        beta(t, :) = (A * (B(:, obs(t + 1)) ...
            .* beta(t + 1, :)'))' / c(t + 1);
    end
    gamma = alpha .* beta;
    gamma = gamma ./ (sum(gamma, 2) * ones(1, 2));
    filt = alpha;
    xiSum = zeros(2, 2);
    for t = 1:T - 1
        xi = zeros(2, 2);
        for i = 1:2
            for j = 1:2
                xi(i, j) = alpha(t, i) * A(i, j) ...
                    * B(j, obs(t + 1)) * beta(t + 1, j) ...
                    / c(t + 1);
            end
        end
        xi = xi / sum(sum(xi));
        xiSum = xiSum + xi;
    end
end

function [path, logp] = vit(A, B, pi0, obs)
    % Viterbi in log space.
    T = numel(obs);
    delta = zeros(T, 2);
    psi = zeros(T, 2);
    delta(1, :) = log(pi0) + log(B(:, obs(1))');
    for t = 2:T
        for j = 1:2
            cand = delta(t - 1, :)' + log(A(:, j));
            [bv, bi] = max(cand);
            delta(t, j) = bv + log(B(j, obs(t)));
            psi(t, j) = bi;
        end
    end
    [logp, last] = max(delta(T, :));
    path = zeros(1, T);
    path(T) = last;
    for t = T - 1:-1:1
        path(t) = psi(t + 1, path(t + 1));
    end
end

function pr(v)
    for i = 1:numel(v)
        fprintf('%.10g\n', v(i));
    end
end
