% Johnson rule for two-machine flow shop F2||Cmax
a = [3 5 1 6 7];
b = [6 2 2 6 5];
n = 5;
seq = zeros(1, n); scount = 0;
% S1: a<=b sorted by a ascending (selection by repeated scan)
used = zeros(1, n);
for rep = 1:n
  best = 0; bestVal = 1e100;
  for j = 1:n
    if used(j) == 0 && a(j) <= b(j) && a(j) < bestVal
      bestVal = a(j); best = j;
    end
  end
  if best > 0
    used(best) = 1; scount = scount + 1; seq(scount) = best;
  end
end
% S2: a>b sorted by b descending
for rep = 1:n
  best = 0; bestVal = -1;
  for j = 1:n
    if used(j) == 0 && a(j) > b(j) && b(j) > bestVal
      bestVal = b(j); best = j;
    end
  end
  if best > 0
    used(best) = 1; scount = scount + 1; seq(scount) = best;
  end
end
t1 = 0; t2 = 0; busy2 = 0;
for k = 1:n
  j = seq(k);
  t1 = t1 + a(j);
  if t2 < t1
    t2 = t1;
  end
  t2 = t2 + b(j);
  busy2 = busy2 + b(j);
  fprintf('%.10g\n', j);
end
fprintf('%.10g\n', t2);
fprintf('%.10g\n', t2 - busy2);
fprintf('%.10g\n', busy2/t2);
