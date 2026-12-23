x=[120 185 240 310 420 560 730 980 1350 1900];
[mu,sg]=lognfit(x);
fprintf('%.10g\n',mu);
fprintf('%.10g\n',sg);
fprintf('%.10g\n',exp(mu));
fprintf('%.10g\n',exp(mu+sg^2/2));
fprintf('%.10g\n',1-logncdf(1000,mu,sg));
