% Inventory control: EOQ, reorder point, safety stock
D = 12000; S = 75; H = 2.5;
Q = sqrt(2*D*S/H);
orders = D/Q;
cycle_days = 365/orders;
total_cost = (D/Q)*S + (Q/2)*H;
d_mean = 40; d_sd = 8; L = 5; z = 1.6448536269514722;
safety = z*d_sd*sqrt(L);
rop = d_mean*L + safety;
fprintf('%.10g\n', Q);
fprintf('%.10g\n', orders);
fprintf('%.10g\n', cycle_days);
fprintf('%.10g\n', total_cost);
fprintf('%.10g\n', safety);
fprintf('%.10g\n', rop);
