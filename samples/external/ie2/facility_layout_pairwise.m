% Facility layout: material-handling cost = sum over dept pairs flow*distance
% 6 departments, 6 locations on a 2x3 grid, rectilinear distances.
% Pairwise-exchange improvement: repeatedly apply the best dept swap.
flow = [0 80 10 5 20 0; 80 0 60 0 10 15; 10 60 0 0 5 40; ...
        5 0 0 0 70 10; 20 10 5 70 0 55; 0 15 40 10 55 0];
dist = [0 10 20 20 30 40; 10 0 10 30 20 30; 20 10 0 40 30 20; ...
        20 30 40 0 10 20; 30 20 30 10 0 10; 40 30 20 20 10 0];
assign = [4 1 6 3 5 2];   % assign(dept) = location
n = 6;
initial = 0;
for i = 1:n
  for j = i+1:n
    initial = initial + flow(i,j)*dist(assign(i),assign(j));
  end
end
current = initial;
bestFirstCost = -1; bestFirstI = 0; bestFirstJ = 0;
steps = 0;
improving = 1;
while improving == 1
  bestCost = current; bestI = 0; bestJ = 0;
  for i = 1:n
    for j = i+1:n
      trial = assign;
      tmp = trial(i); trial(i) = trial(j); trial(j) = tmp;
      c = 0;
      for a = 1:n
        for b = a+1:n
          c = c + flow(a,b)*dist(trial(a),trial(b));
        end
      end
      if c < bestCost
        bestCost = c; bestI = i; bestJ = j;
      end
    end
  end
  if bestI == 0
    improving = 0;
  else
    if steps == 0
      bestFirstCost = bestCost; bestFirstI = bestI; bestFirstJ = bestJ;
    end
    tmp = assign(bestI); assign(bestI) = assign(bestJ); assign(bestJ) = tmp;
    current = bestCost;
    steps = steps + 1;
  end
end
fprintf('%.10g\n', initial);
fprintf('%.10g\n', bestFirstCost);
fprintf('%.10g\n', initial - bestFirstCost);
fprintf('%.10g\n', bestFirstI);
fprintf('%.10g\n', bestFirstJ);
fprintf('%.10g\n', current);
fprintf('%.10g\n', steps);
fprintf('%.10g\n', (initial - current)/initial);
