% Single-machine scheduling: SPT vs EDD on 8 jobs.
% Mean flow time, mean tardiness, max tardiness, number of tardy jobs.
p = [7 3 9 4 6 2 8 5];
d = [12 8 20 10 15 6 18 14];
n = 8;
results = zeros(2, 4);
for rule = 1:2
  key = zeros(1, n);
  for j = 1:n
    if rule == 1
      key(j) = p(j);       % SPT
    else
      key(j) = d(j);       % EDD
    end
  end
  order = 1:n;
  for i = 1:n-1
    for j = 1:n-i
      if key(order(j)) > key(order(j+1))
        tmp = order(j); order(j) = order(j+1); order(j+1) = tmp;
      end
    end
  end
  t = 0; sumC = 0; sumT = 0; maxT = 0; nTardy = 0;
  for r = 1:n
    j = order(r);
    t = t + p(j);
    sumC = sumC + t;
    tard = t - d(j);
    if tard < 0
      tard = 0;
    end
    sumT = sumT + tard;
    if tard > maxT
      maxT = tard;
    end
    if tard > 0
      nTardy = nTardy + 1;
    end
  end
  results(rule,1) = sumC/n;
  results(rule,2) = sumT/n;
  results(rule,3) = maxT;
  results(rule,4) = nTardy;
end
makespan = 0;
for j = 1:n
  makespan = makespan + p(j);
end
for rule = 1:2
  for k = 1:4
    fprintf('%.10g\n', results(rule,k));
  end
end
fprintf('%.10g\n', makespan);
