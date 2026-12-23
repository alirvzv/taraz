% Financial Toolbox probe: documented amortize mortgage and payper loan
[Principal, Interest, Balance, Payment] = amortize(0.12/12, 360, 100000);
p2 = payper(0.1175/12, 36, 9000, 0, 0);
fprintf('%.10g\n', Payment);
fprintf('%.10g\n', Interest(1));
fprintf('%.10g\n', Principal(1));
fprintf('%.10g\n', Balance(12));
fprintf('%.10g\n', Balance(360));
fprintf('%.10g\n', p2);
