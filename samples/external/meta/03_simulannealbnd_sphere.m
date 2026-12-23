rng(42);
[x,fval]=simulannealbnd(@(x) x(1)^2+x(2)^2,[1 1],[-5 -5],[5 5]);
fprintf('%.10g\n', fval);
