rng(3); q=poissrnd(4,10000,1);
fprintf('%.10g\n',mean(q));
fprintf('%.10g\n',var(q));
fprintf('%.10g\n',mean(q==0));
