% Straight-line vs fixed declining-balance depreciation
cost = 15000; salv = 1500; life = 5;
sl = (cost - salv)/life;
book3 = cost - 3*sl;
rate = 1 - (salv/cost)^(1/life);
book = cost; tot = 0; d1 = 0; d2 = 0;
for t = 1:life
  d = book*rate;
  if t == 1
    d1 = d;
  end
  if t == 2
    d2 = d;
  end
  tot = tot + d;
  book = book - d;
end
fprintf('%.10g\n', sl);
fprintf('%.10g\n', book3);
fprintf('%.10g\n', rate);
fprintf('%.10g\n', d1);
fprintf('%.10g\n', d2);
fprintf('%.10g\n', book);
fprintf('%.10g\n', tot);
