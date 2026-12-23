rng(42);
[x,fval]=particleswarm(@(x) sum(x.^2),2,[-5 -5],[5 5]);
fprintf('%.10g\n', fval);
