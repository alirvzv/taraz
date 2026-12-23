% Financial Toolbox probe: documented pvvar example and irr
cf = [-10000 2000 1500 3000 3800 5000];
pv = pvvar(cf, 0.08);
r = irr(cf);
fprintf('%.10g\n', pv);
fprintf('%.10g\n', r);
