% Single machine: SPT total completion, EDD max lateness, Moore-Hodgson
p = [6 2 3 2 4];
d = [6 7 9 10 14];
n = 5;
% bubble sort copies by p (SPT) and by d (EDD), keeping pairs together
ps = p; ds = d;
for i = 1:n-1
  for j = 1:n-i
    if ps(j) > ps(j+1)
      tmp = ps(j); ps(j) = ps(j+1); ps(j+1) = tmp;
      tmp = ds(j); ds(j) = ds(j+1); ds(j+1) = tmp;
    end
  end
end
t = 0; sptTotal = 0;
for j = 1:n
  t = t + ps(j); sptTotal = sptTotal + t;
end
pe = p; de = d;
for i = 1:n-1
  for j = 1:n-i
    if de(j) > de(j+1)
      tmp = pe(j); pe(j) = pe(j+1); pe(j+1) = tmp;
      tmp = de(j); de(j) = de(j+1); de(j+1) = tmp;
    end
  end
end
t = 0; eddTotal = 0; lmax = -1000000;
for j = 1:n
  t = t + pe(j); eddTotal = eddTotal + t;
  if t - de(j) > lmax
    lmax = t - de(j);
  end
end
% Moore-Hodgson: scan EDD order, drop longest job when a due date is missed
retained = zeros(1, n); rcount = 0; rtotal = 0;
for j = 1:n
  rcount = rcount + 1;
  retained(rcount) = pe(j);
  rtotal = rtotal + pe(j);
  if rtotal > de(j)
    kmax = 1;
    for k = 2:rcount
      if retained(k) > retained(kmax)
        kmax = k;
      end
    end
    rtotal = rtotal - retained(kmax);
    for k = kmax:rcount-1
      retained(k) = retained(k+1);
    end
    rcount = rcount - 1;
  end
end
makespan = 0;
for j = 1:n
  makespan = makespan + p(j);
end
fprintf('%.10g\n', sptTotal);
fprintf('%.10g\n', eddTotal);
fprintf('%.10g\n', lmax);
fprintf('%.10g\n', n - rcount);
fprintf('%.10g\n', rcount);
fprintf('%.10g\n', rtotal);
fprintf('%.10g\n', makespan);
