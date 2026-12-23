% Bond price at two yields, yield at price 950, Macaulay duration
face = 1000; coup = 25; nper = 20;
p6 = 0; p4 = 0; durNum = 0;
for t = 1:nper
  cf = coup;
  if t == nper
    cf = coup + face;
  end
  p6 = p6 + cf/(1.03)^t;
  p4 = p4 + cf/(1.02)^t;
  durNum = durNum + (t/2)*cf/(1.03)^t;
end
dur = durNum/p6;
lo = 0; hi = 0.30;
for k = 1:200
  mid = (lo+hi)/2;
  pr = 0;
  for t = 1:nper
    cf = coup;
    if t == nper
      cf = coup + face;
    end
    pr = pr + cf/(1+mid/2)^t;
  end
  if pr > 950
    lo = mid;
  else
    hi = mid;
  end
end
ytm = (lo+hi)/2;
fprintf('%.10g\n', p6);
fprintf('%.10g\n', p4);
fprintf('%.10g\n', 50/p6);
fprintf('%.10g\n', ytm);
fprintf('%.10g\n', dur);
