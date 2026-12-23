% Assembly-line balancing by Ranked Positional Weight (RPW):
% RPW(task) = own time + times of all successors; assign in RPW order
% to the earliest station that respects precedence and cycle time.
times = [6 4 5 7 3 6 4 5 2 8];
n = 10;
pred = zeros(n, n);
pred(2,1) = 1; pred(3,1) = 1; pred(4,2) = 1; pred(5,3) = 1;
pred(6,4) = 1; pred(6,5) = 1; pred(7,6) = 1; pred(8,3) = 1;
pred(9,7) = 1; pred(9,8) = 1; pred(10,9) = 1;
% transitive successors by repeated reachability expansion
reach = pred';   % reach(i,j)=1 if j is a direct successor of i
for k = 1:n
  for i = 1:n
    for j = 1:n
      if reach(i,k) == 1 && reach(k,j) == 1
        reach(i,j) = 1;
      end
    end
  end
end
rpw = zeros(1, n);
for i = 1:n
  rpw(i) = times(i);
  for j = 1:n
    if reach(i,j) == 1
      rpw(i) = rpw(i) + times(j);
    end
  end
end
% rank tasks by decreasing RPW, ties by lower task number (bubble sort)
order = 1:n;
for i = 1:n-1
  for j = 1:n-i
    if rpw(order(j)) < rpw(order(j+1))
      tmp = order(j); order(j) = order(j+1); order(j+1) = tmp;
    end
  end
end
cycle = 420/35;
total = 0;
for j = 1:n
  total = total + times(j);
end
minStations = ceil(total/cycle);
assigned = zeros(1, n); done = 0; stations = 0;
stationLoad = zeros(1, n);
while done < n
  stations = stations + 1;
  load = 0;
  progressed = 1;
  while progressed == 1
    progressed = 0;
    for r = 1:n
      j = order(r);
      if assigned(j) == 0 && load + times(j) <= cycle
        ok = 1;
        for q = 1:n
          if pred(j,q) == 1 && assigned(q) == 0
            ok = 0;
          end
        end
        if ok == 1
          assigned(j) = 1; done = done + 1;
          load = load + times(j);
          progressed = 1;
        end
      end
    end
  end
  stationLoad(stations) = load;
end
fprintf('%.10g\n', cycle);
fprintf('%.10g\n', total);
fprintf('%.10g\n', minStations);
fprintf('%.10g\n', stations);
fprintf('%.10g\n', total/(stations*cycle));
fprintf('%.10g\n', stations*cycle - total);
for s = 1:stations
  fprintf('%.10g\n', stationLoad(s));
end
fprintf('%.10g\n', rpw(order(1)));
fprintf('%.10g\n', order(1));
