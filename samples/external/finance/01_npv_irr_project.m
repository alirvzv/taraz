% Project cash flow: NPV at 10%, IRR by bisection, NPV at IRR, future worth
cf = [-20000 2000 2500 3500 -5000 6500 9500 9500 9500];
i = 0.10;
npv10 = 0;
for t = 0:8
  npv10 = npv10 + cf(t+1)/(1+i)^t;
end
lo = 0; hi = 1;
for k = 1:200
  mid = (lo+hi)/2;
  v = 0;
  for t = 0:8
    v = v + cf(t+1)/(1+mid)^t;
  end
  if v > 0
    lo = mid;
  else
    hi = mid;
  end
end
r = (lo+hi)/2;
npvIrr = 0;
for t = 0:8
  npvIrr = npvIrr + cf(t+1)/(1+r)^t;
end
fw = npv10*(1+i)^8;
fprintf('%.10g\n', npv10);
fprintf('%.10g\n', r);
fprintf('%.10g\n', npvIrr);
fprintf('%.10g\n', fw);
