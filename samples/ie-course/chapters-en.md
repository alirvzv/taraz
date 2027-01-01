## Industrial Engineering course examples

Chapter-by-chapter worked examples, in the order of a typical IE
curriculum. Every block is executed by the test suite
(`python3 test_mr.py`), and the `assert` lines pin the
hand-computed answer, so an example cannot silently rot. Paste a
block into `./taraz` or a `.m` file and it runs as written.

### 1. Inventory control

EOQ for annual demand 10000, order cost 50, holding 2/unit/year is
`sqrt(2*10000*50/2) = 707.107`; the reorder point adds safety stock
`z*sigma*sqrt(L)`; the newsvendor critical fractile is
`cu/(cu+co) = 0.9`, so `Q = 100 + 20*norminv(0.9) = 125.63`.

```taraz
Q = eoq(10000, 50, 2);
assert(abs(Q - 707.1067811865476) < 1e-9);
[r, ss] = rop(20, 5, 4, 1.65);
assert(abs(ss - 1.65*4*sqrt(5)) < 1e-12);
assert(abs(r - (100 + ss)) < 1e-12);
[Qn, cf] = newsvendor(100, 20, 9, 1);
assert(abs(cf - 0.9) < 1e-12);
assert(abs(Qn - 125.63103131083337) < 1e-9);
disp([Q r Qn]);
```

### 2. Queueing theory

M/M/1 with lambda 8, mu 10: rho 0.8, L 4, Lq 3.2, W 0.5, Wq 0.4.
A second server drops the waiting probability (Erlang C) to
0.2286 and Wq to 0.0190.

```taraz
r = mm1(8, 10);
assert(max(abs(r - [0.8 4 3.2 0.5 0.4])) < 1e-12);
r2 = mmc(8, 10, 2);
assert(abs(r2(7) - erlangc(0.8, 2)) < 1e-12);
assert(abs(r2(5) - 0.01904761904761905) < 1e-12);
disp([r; r2(1:5)]);
```

### 3. Project scheduling (CPM/PERT)

Activities 1..4 with durations 3, 2, 4, 1 and predecessors
`-; 1; 1; 2,3`: the critical path 1-3-4 takes 8. PERT expected
times `(a+4m+b)/6` give the same network a mean and a sigma.

```taraz
[tbl, T, path] = cpm([3 2 4 1], [0 0; 1 0; 1 0; 2 3]);
assert(T == 8);
assert(all(path == [1 3 4]));
[tblp, Tp, pathp, sigma] = pert([2 1 3 1], [3 2 4 1], ...
                                [4 3 5 1], [0 0; 1 0; 1 0; 2 3]);
assert(abs(Tp - 8) < 1e-12);
assert(abs(sigma - sqrt(2)/3) < 1e-12);
disp(tbl);
```

### 4. Production planning (MRP, line balancing)

Ten units of item 1 in period 4 need 20 of item 2 (2 per unit)
and 60 of item 3 (3 per unit of item 2); with 5 of item 2 on
hand and one-period lead times the releases cascade backwards.
Takt for 450 available minutes and demand 90 is 5 minutes; the
line balances into stations of load at most the cycle time.

```taraz
[rel, rec, proj, gross] = mrp( ...
    [0 0 0 10 0 0; 0 0 0 0 0 0; 0 0 0 0 0 0], ...
    [0 2 0; 0 0 3; 0 0 0], [1 1 1], [0 5 0]);
assert(rel(1, 3) == 10);
assert(gross(2, 3) == 20);
assert(gross(3, 2) == 45);
assert(takt(450, 90) == 5);
[assign, loads, eff] = linebal([6 5 4 3 2], ...
                               [0 0; 1 0; 1 0; 2 3; 4 0], 10);
assert(max(loads) <= 10);
assert(abs(eff - 20/(10*length(loads))) < 1e-12);
disp(rel);
```

### 5. Scheduling

Johnson's rule orders the five two-machine jobs; SPT on one
machine minimises mean flow time, EDD minimises maximum lateness.

```taraz
[seq, Cmax] = johnson([3 6 5 7 4], [6 2 4 3 8]);
assert(Cmax == 27);
[seqs, tbls, mets] = jobsched([3 1 4 2], [6 4 9 5], 'spt');
assert(all(seqs == [2 4 1 3]));
[seqe, tble, mete] = jobsched([3 1 4 2], [6 4 9 5], 'edd');
assert(mete(4) <= mets(4));
disp(tbls);
```

### 6. Operations research (LP, transport, assignment, integer)

The classic LP optimum is x = [2;6], objective -36; forcing both
variables integer keeps it. The transport and assignment optima
below are the textbook ones for these tables.

```taraz
[x, fval, exitflag] = linprog([-3; -5], [1 0; 0 2; 3 2], ...
                              [4; 12; 18]);
assert(max(abs(x - [2; 6])) < 1e-9);
assert(abs(fval + 36) < 1e-9);
[xi, fvali] = intprog([-3; -5], 'all', [1 0; 0 2; 3 2], ...
                      [4; 12; 18]);
assert(all(xi == [2; 6]));
[X, total] = transport([8 6 10; 9 12 13; 14 9 16], ...
                       [20 30 25], [10 35 30]);
assert(total == 735);
[pairs, totala] = assignment([9 2 7; 6 4 3; 5 8 1]);
assert(totala == 9);
disp(X);
```

### 7. Demand forecasting

A two-period moving average of 10, 12, 14, 16 forecasts 15 next;
exponential smoothing with alpha 0.5 forecasts 14.25.

```taraz
[f, mae, rmse] = movavg([10 12 14 16], 2);
assert(f(end) == 15);
[fe, maee, rmsee] = expsmooth([10 12 14 16], 0.5);
assert(abs(fe(end) - 14.25) < 1e-12);
disp([f(end) fe(end)]);
```

### 8. Quality control

X-bar/R limits for subgroups of 3, a p-chart whose fourth
subgroup (20 defectives of 100) is out of control, and process
capability against specification limits 4 and 16.

```taraz
[tbl, xlim, rlim, sigma] = xbarr([10 11 9; 10 10 11; 9 10 10]);
assert(abs(xlim(2) - 10) < 1e-12);
[tblp, pbar] = pchart([2 3 1 20], 100);
assert(abs(pbar - 0.065) < 1e-12);
assert(tblp(4, 5) == 1);
[idx, mu] = capability([8 9 10 11 12], 4, 16);
assert(mu == 10);
assert(idx(2) > 1);
[s, c] = pareto([40 25 15 10 10], {'A', 'B', 'C', 'D', 'E'});
assert(c(2) == 65);
```

### 9. Reliability

Weibull survival at t = eta/2 with beta 2 is `exp(-0.25)`;
MTBF 10000/8 = 1250; a 2-out-of-3 system of 0.9 components is
`3*0.9^2*0.1 + 0.9^3 = 0.972`.

```taraz
[R, hazard] = wblrel(500, 1000, 2);
assert(abs(R - exp(-0.25)) < 1e-12);
[m, lambda] = mtbf(10000, 8);
assert(m == 1250);
assert(abs(sysrel([0.9 0.9 0.9], 2) - 0.972) < 1e-12);
assert(abs(sysrel([0.9 0.9], 'parallel') - 0.99) < 1e-12);
disp([R m]);
```

### 10. Decision analysis

EMV picks the gamble (EV 0.6*100 - 0.4*20 = 52) over the sure
30, and perfect information is worth 72 - 52 = 20. The AHP matrix below is
perfectly consistent, so CR is 0 and the weights are 4/7, 2/7, 1/7.

```taraz
[ev, best, evpi, eol] = emv([100, -20; 30 30], [0.6 0.4]);
assert(best == 1);
assert(abs(evpi - 20) < 1e-12);
[w, lambdaMax, CI, CR] = ahp([1 2 4; 0.5 1 2; 0.25 0.5 1]);
assert(max(abs(w - [4/7; 2/7; 1/7])) < 1e-12);
assert(abs(CR) < 1e-12);
disp(ev);
```

### 11. Simulation

Monte Carlo estimates `E[U^2] = 1/3` with a seeded stream, and
the discrete-event queue replays three customers exactly:
arrivals at 0, 1, 2 with service 2 on one server wait 0, 1, 2.

```taraz
rng(1);
[est, se, ci] = montecarlo(@(u) u.^2, 10000);
assert(abs(est - 1/3) < 4*se);
[tbl, stats] = desqueue([0 1 1], [2 2 2], 1);
assert(all(tbl(:, 5) == [0; 1; 2]));
assert(stats.meanWait == 1);
disp([est stats.meanWait]);
```

### 12. Design of experiments and response surfaces

A full factorial in two factors, its ANOVA, and a central
composite design fitted to a quadratic whose stationary point
is a maximum at (1, 0).

```taraz
D = fullfact([2 2]);
assert(all(size(D) == [4 2]));
% Gholam (step 1514): MATLAB's anovan default model is
% 'linear' (2 p-values here); 'full' adds the interaction.
[p, tbl] = anovan([10 12 14 16 11 13 15 17], [ff2n(2); ff2n(2)], 'model', 'full');
assert(length(p) == 3);
X = ccdesign(2);
mdl = rsmfit(X, 10 + 2*X(:,1) - X(:,1).^2 - 2*X(:,2).^2);
assert(abs(mdl.RSquared - 1) < 1e-9);
assert(max(abs(mdl.StationaryPoint - [1 0])) < 1e-9);
disp(mdl.Nature);
```
