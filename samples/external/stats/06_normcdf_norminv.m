p=normcdf([-1 1]);
fprintf('%.10g\n',p(2)-p(1));
fprintf('%.10g\n',norminv(0.975));
fprintf('%.10g\n',norminv(0.9,70,10));
fprintf('%.10g\n',normcdf(85,70,10));
fprintf('%.10g\n',normpdf(0));
