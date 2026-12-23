% All-units quantity discount: evaluate each feasible EOQ / price break
lambda = 600; K = 8; I = 0.20;
prices = [0.30 0.29 0.28];
lows = [0 500 1000];
bestQ = 0; bestCost = 1e100; qeFirst = 0;
for j = 1:3
  qe = sqrt(2*K*lambda/(I*prices(j)));
  if j == 1
    qeFirst = qe;
  end
  if qe >= lows(j)
    q = qe;
  else
    q = lows(j);
  end
  if q < 500
    c = 0.30;
  elseif q < 1000
    c = 0.29;
  else
    c = 0.28;
  end
  cost = lambda*c + K*lambda/q + I*c*q/2;
  if cost < bestCost
    bestCost = cost; bestQ = q;
  end
end
q = 400; c = 0.30;
cost400 = lambda*c + K*lambda/q + I*c*q/2;
fprintf('%.10g\n', bestQ);
fprintf('%.10g\n', bestCost);
fprintf('%.10g\n', lambda/bestQ);
fprintf('%.10g\n', bestQ/lambda);
fprintf('%.10g\n', qeFirst);
fprintf('%.10g\n', cost400);
