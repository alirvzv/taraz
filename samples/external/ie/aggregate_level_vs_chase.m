% Aggregate planning: chase (vary workforce) vs level (71 workers)
demand = [1600 1400 1200 1000 1500 1800];
perWorker = 20; wage = 2500; hireCost = 1000; layoffCost = 1500;
workers = 70; hires = 0; layoffs = 0; chaseCost = 0;
for t = 1:6
  need = demand(t)/perWorker;
  if need > workers
    hires = hires + (need - workers);
  else
    layoffs = layoffs + (workers - need);
  end
  workers = need;
  chaseCost = chaseCost + workers*wage;
end
chaseCost = chaseCost + hires*hireCost + layoffs*layoffCost;
levelWorkers = 71; production = levelWorkers*perWorker;
inv = 0; holdUnits = 0; backUnits = 0;
for t = 1:6
  inv = inv + production - demand(t);
  if inv > 0
    holdUnits = holdUnits + inv;
  else
    backUnits = backUnits - inv;
  end
end
levelCost = levelWorkers*6*wage + 1*hireCost + holdUnits*5 + backUnits*15;
fprintf('%.10g\n', chaseCost);
fprintf('%.10g\n', levelCost);
fprintf('%.10g\n', chaseCost - levelCost);
fprintf('%.10g\n', hires);
fprintf('%.10g\n', layoffs);
fprintf('%.10g\n', holdUnits);
fprintf('%.10g\n', backUnits);
