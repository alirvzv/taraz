% Assembly-line balancing: longest-task heuristic under precedence
times = [10 11 5 4 12 3 7 11 3];
n = 9;
pred = zeros(n, n);
pred(2,1) = 1; pred(3,2) = 1; pred(4,2) = 1; pred(5,1) = 1;
pred(6,3) = 1; pred(6,4) = 1; pred(7,6) = 1; pred(8,5) = 1;
pred(9,7) = 1; pred(9,8) = 1;
cycle = 480/40;
total = 0;
for j = 1:n
  total = total + times(j);
end
minStations = ceil(total/cycle);
assigned = zeros(1, n); done = 0; stations = 0;
stationTimes = zeros(1, n);
while done < n
  stations = stations + 1;
  remaining = cycle; stime = 0;
  searching = 1;
  while searching == 1
    best = 0; bestTime = -1;
    for j = 1:n
      if assigned(j) == 0 && times(j) <= remaining && times(j) > bestTime
        ok = 1;
        for q = 1:n
          if pred(j,q) == 1 && assigned(q) == 0
            ok = 0;
          end
        end
        if ok == 1
          best = j; bestTime = times(j);
        end
      end
    end
    if best == 0
      searching = 0;
    else
      assigned(best) = 1; done = done + 1;
      remaining = remaining - times(best);
      stime = stime + times(best);
    end
  end
  stationTimes(stations) = stime;
end
fprintf('%.10g\n', cycle);
fprintf('%.10g\n', total);
fprintf('%.10g\n', minStations);
fprintf('%.10g\n', stations);
fprintf('%.10g\n', total/(stations*cycle));
fprintf('%.10g\n', stations*cycle - total);
for s = 1:stations
  fprintf('%.10g\n', stationTimes(s));
end
