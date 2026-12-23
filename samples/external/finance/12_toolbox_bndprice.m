% Financial Toolbox probe: bndprice on a coupon date, accrued should be 0
[Price, AccruedInt] = bndprice(0.04, 0.05, '15-Jun-1997', '15-Jun-2002', 2, 0);
fprintf('%.10g\n', Price);
fprintf('%.10g\n', AccruedInt);
