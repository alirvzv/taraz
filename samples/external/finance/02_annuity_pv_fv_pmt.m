% Annuity present/future value, mortgage payment, sinking-fund payment
A = 5000; i = 0.08; n = 10;
pv = A*((1+i)^n - 1)/(i*(1+i)^n);
fv = A*((1+i)^n - 1)/i;
pmt = 200000*0.005/(1 - 1.005^(-360));
sink = 100000*i/((1+i)^n - 1);
fprintf('%.10g\n', pv);
fprintf('%.10g\n', fv);
fprintf('%.10g\n', pmt);
fprintf('%.10g\n', sink);
