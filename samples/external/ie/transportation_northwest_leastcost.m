% Transportation initial solutions: northwest corner and least-cost
cost = [5 4 3; 8 4 3; 9 7 5];
supply0 = [100 300 300];
demand0 = [300 200 200];
supply = supply0; demand = demand0;
i = 1; j = 1; nwCost = 0; shipped = 0; nwAlloc = 0;
while i <= 3 && j <= 3
  if supply(i) < demand(j)
    q = supply(i);
  else
    q = demand(j);
  end
  nwCost = nwCost + q*cost(i,j);
  shipped = shipped + q; nwAlloc = nwAlloc + 1;
  supply(i) = supply(i) - q;
  demand(j) = demand(j) - q;
  if supply(i) == 0
    i = i + 1;
  end
  if j <= 3 && demand(j) == 0
    j = j + 1;
  end
end
supply = supply0; demand = demand0;
lcCost = 0; lcAlloc = 0; remaining = 700;
while remaining > 0
  bestCost = 1e100; bi = 1; bj = 1;
  for r = 1:3
    for c = 1:3
      if supply(r) > 0 && demand(c) > 0 && cost(r,c) < bestCost
        bestCost = cost(r,c); bi = r; bj = c;
      end
    end
  end
  if supply(bi) < demand(bj)
    q = supply(bi);
  else
    q = demand(bj);
  end
  lcCost = lcCost + q*cost(bi,bj);
  lcAlloc = lcAlloc + 1;
  supply(bi) = supply(bi) - q;
  demand(bj) = demand(bj) - q;
  remaining = remaining - q;
end
fprintf('%.10g\n', nwCost);
fprintf('%.10g\n', lcCost);
fprintf('%.10g\n', shipped);
fprintf('%.10g\n', nwAlloc);
fprintf('%.10g\n', lcAlloc);
