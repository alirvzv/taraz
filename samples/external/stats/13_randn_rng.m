rng(42); x=randn(10000,1);
fprintf('%.10g\n',mean(x));
fprintf('%.10g\n',std(x));
fprintf('%.10g\n',mean(abs(x)<1));
fprintf('%.10g\n',mean(x.^2));
