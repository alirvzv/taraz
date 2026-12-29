% Head-to-head benchmark, MATLAB-syntax side (Taraz interpreter + GNU Octave run
% this exact file). Each workload: 1 warmup + 5 timed reps, median reported.
% Setup (random inputs) is outside the timed region. Output lines:
%   RESULT <name> <median_seconds> <checksum>
% Checksums only prove the work happened; inputs are unseeded rand.

% --- matmul 1000x1000 ---
A = rand(1000); B = rand(1000);
C = A * B; chk = sum(C(:));
ts = zeros(1,5);
for r = 1:5
  tic; C = A * B; ts(r) = toc;
end
fprintf('RESULT matmul1000 %.6f %.6f\n', median(ts), chk);

% --- linear solve 1000 ---
A = rand(1000); b = rand(1000,1);
x = A \ b; chk = norm(A*x - b);
ts = zeros(1,5);
for r = 1:5
  tic; x = A \ b; ts(r) = toc;
end
fprintf('RESULT solve1000 %.6f %.6e\n', median(ts), chk);

% --- sort 1e6 ---
v = rand(1,1000000);
w = sort(v); chk = w(1) + w(end);
ts = zeros(1,5);
for r = 1:5
  tic; w = sort(v); ts(r) = toc;
end
fprintf('RESULT sort1e6 %.6f %.6f\n', median(ts), chk);

% --- FFT sizes (inner repeats for small sizes, divided out) ---
sizes = [1024, 65536, 1048576, 1000000];
inners = [200, 20, 1, 1];
names = {'fft1024','fft65536','fft1048576','fft1000000'};
for k = 1:4
  v = rand(1, sizes(k));
  y = fft(v); chk = abs(y(1));
  ts = zeros(1,5);
  for r = 1:5
    tic;
    for j = 1:inners(k)
      y = fft(v);
    end
    ts(r) = toc / inners(k);
  end
  fprintf('RESULT %s %.6f %.6f\n', names{k}, median(ts), chk);
end

% --- interpreter scalar for-loop 1e6 ---
a = 1:1000000;
s = 0; for i = 1:1000000; s = s + a(i); end
chk = s;
ts = zeros(1,5);
for r = 1:5
  tic; s = 0; for i = 1:1000000; s = s + a(i); end; ts(r) = toc;
end
fprintf('RESULT loop1e6 %.6f %.1f\n', median(ts), chk);

% --- string ops: build 10000-char by concat, upper, search ---
s = ''; for i = 1:10000; s = [s 'x']; end
chk = length(s);
ts = zeros(1,5);
for r = 1:5
  tic;
  s = ''; for i = 1:10000; s = [s 'x']; end
  u = upper(s); p = strfind(u, 'XXXX');
  ts(r) = toc;
end
fprintf('RESULT string10k %.6f %d\n', median(ts), chk);

% --- struct array 10000, field sum ---
v = rand(1,10000);
t = struct('a', 0, 'b', 0);
for i = 1:10000; t(i).a = v(i); t(i).b = v(i)*2; end
chk = sum([t.a]);
ts = zeros(1,5);
for r = 1:5
  tic;
  t = struct('a', 0, 'b', 0);
  for i = 1:10000; t(i).a = v(i); t(i).b = v(i)*2; end
  sm = sum([t.a]);
  ts(r) = toc;
end
fprintf('RESULT struct10k %.6f %.1f\n', median(ts), chk);
