// Scilab side of the head-to-head. Same workloads/sizes as bench_matlab.m:
// 1 warmup + 5 timed reps, median (timer()). Setup outside timing.
// Note: Scilab fft() and sort() semantics match; struct via list of structs.

function m = med5(ts)
  ts = gsort(ts, "g", "i");
  m = ts(3);
endfunction

A = rand(1000,1000); B = rand(1000,1000);
C = A*B; chk = sum(C);
ts = zeros(1,5);
for r = 1:5
  timer(); C = A*B; ts(r) = timer();
end
mprintf("RESULT matmul1000 %f %f\n", med5(ts), chk);

A = rand(1000,1000); b = rand(1000,1);
x = A\b; chk = norm(A*x-b);
ts = zeros(1,5);
for r = 1:5
  timer(); x = A\b; ts(r) = timer();
end
mprintf("RESULT solve1000 %f %e\n", med5(ts), chk);

v = rand(1,1000000);
w = gsort(v, "g", "i"); chk = w(1)+w($);
ts = zeros(1,5);
for r = 1:5
  timer(); w = gsort(v, "g", "i"); ts(r) = timer();
end
mprintf("RESULT sort1e6 %f %f\n", med5(ts), chk);

sizes = [1024, 65536, 1048576, 1000000];
inners = [200, 20, 1, 1];
for k = 1:4
  v = rand(1, sizes(k));
  y = fft(v); chk = abs(y(1));
  ts = zeros(1,5);
  for r = 1:5
    timer();
    for j = 1:inners(k)
      y = fft(v);
    end
    ts(r) = timer()/inners(k);
  end
  mprintf("RESULT fft%d %f %f\n", sizes(k), med5(ts), chk);
end

a = 1:1000000;
s = 0; for i = 1:1000000; s = s+a(i); end
chk = s;
ts = zeros(1,5);
for r = 1:5
  timer(); s = 0; for i = 1:1000000; s = s+a(i); end; ts(r) = timer();
end
mprintf("RESULT loop1e6 %f %.1f\n", med5(ts), chk);

s = ""; for i = 1:10000; s = s+"x"; end
chk = length(s);
ts = zeros(1,5);
for r = 1:5
  timer();
  s = ""; for i = 1:10000; s = s+"x"; end
  u = convstr(s, "u"); p = strindex(u, "XXXX");
  ts(r) = timer();
end
mprintf("RESULT string10k %f %d\n", med5(ts), chk);

v = rand(1,10000);
t = list();
for i = 1:10000; t($+1) = struct("a", v(i), "b", v(i)*2); end
chk = 0; for i = 1:10000; chk = chk + t(i).a; end
ts = zeros(1,5);
for r = 1:5
  timer();
  t = list();
  for i = 1:10000; t($+1) = struct("a", v(i), "b", v(i)*2); end
  sm = 0; for i = 1:10000; sm = sm + t(i).a; end
  ts(r) = timer();
end
mprintf("RESULT struct10k %f %.1f\n", med5(ts), chk);
exit
