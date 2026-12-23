% p-median facility location, p = 2 of 6 candidate sites, 8 demand nodes.
% Rectilinear distances; every pair enumerated, each demand node served
% by its nearer open site; minimise total weighted distance.
demandXY = [0 0; 0 20; 20 0; 20 20; 10 10; 30 10; 10 30; 30 30];
weight = [10 8 12 6 15 9 7 11];
candXY = [0 10; 10 0; 10 20; 20 10; 30 20; 20 30];
nd = 8; nc = 6;
dist = zeros(nd, nc);
for i = 1:nd
  for s = 1:nc
    dx = demandXY(i,1) - candXY(s,1);
    if dx < 0
      dx = -dx;
    end
    dy = demandXY(i,2) - candXY(s,2);
    if dy < 0
      dy = -dy;
    end
    dist(i,s) = dx + dy;
  end
end
bestCost = -1; secondCost = -1; bestA = 0; bestB = 0;
for a = 1:nc
  for b = a+1:nc
    c = 0;
    for i = 1:nd
      near = dist(i,a);
      if dist(i,b) < near
        near = dist(i,b);
      end
      c = c + weight(i)*near;
    end
    if bestCost < 0 || c < bestCost
      secondCost = bestCost;
      bestCost = c; bestA = a; bestB = b;
    elseif secondCost < 0 || c < secondCost
      secondCost = c;
    end
  end
end
bestSingle = -1; bestSingleSite = 0;
for s = 1:nc
  c = 0;
  for i = 1:nd
    c = c + weight(i)*dist(i,s);
  end
  if bestSingle < 0 || c < bestSingle
    bestSingle = c; bestSingleSite = s;
  end
end
fprintf('%.10g\n', bestCost);
fprintf('%.10g\n', bestA);
fprintf('%.10g\n', bestB);
fprintf('%.10g\n', secondCost);
fprintf('%.10g\n', bestSingle);
fprintf('%.10g\n', bestSingleSite);
fprintf('%.10g\n', bestSingle - bestCost);
