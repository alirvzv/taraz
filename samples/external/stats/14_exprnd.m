rng(7); e=exprnd(2,10000,1);
fprintf('%.10g\n',mean(e));
fprintf('%.10g\n',var(e));
fprintf('%.10g\n',mean(e>2));
