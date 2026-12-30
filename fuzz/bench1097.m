% Lane-5 competitor point re-measure 2026-12-30a (step 1097): Octave arm.
% One round per process invocation; identical MATLAB syntax to the Taraz
% workloads (string g, sort g, sortrows g, cell e/f). Each workload is
% repeated in-process (string x5, sort x3, sortrows x3, cell x9) and the
% median reported, matching the in-process repetition the Julia arm had
% in notes e/g; rounds interleave across arms in the orchestrator.
% CPU via cputime, wall via tic/toc. Input data read from the shared
% binary files the Python orchestrator wrote (column-major doubles).
args = argv();
vec_bin = args{1};
rows_bin = args{2};

fid = fopen(vec_bin, 'r'); v = fread(fid, [1, 1000000], 'double'); fclose(fid);
fid = fopen(rows_bin, 'r'); A = fread(fid, [100000, 3], 'double'); fclose(fid);
fid = fopen(args{3}, 'r'); la = fread(fid, [1, 1000000], 'double'); fclose(fid);
fid = fopen(args{4}, 'r'); MA = fread(fid, [1000, 1000], 'double'); fclose(fid);
fid = fopen(args{5}, 'r'); MB = fread(fid, [1000, 1000], 'double'); fclose(fid);
fid = fopen(args{6}, 'r'); fx = fread(fid, [1, 1048576], 'double'); fclose(fid);

% warmup: function loading must not land inside a timed arm
s = ''; for i = 1:10; s = [s 'x']; end; u = upper(s); p = strfind(u, 'XXXX');
w = sort([3 1 2]); B = sortrows([2 1; 1 2]);
c = cell(1, 10); for i = 1:10; c{i} = i; end;
s2 = 0; for i = 1:10; s2 = s2 + c{i}; end;
s3 = 0; for i = 1:100; s3 = s3 + la(i); end; C0 = MA(1:10,1:10) * MB(1:10,1:10); y0 = fft(fx(1:1024));

tc = zeros(1, 5); tw = zeros(1, 5);
for r = 1:5
  c0 = cputime(); t0 = tic();
  s = ''; for i = 1:10000; s = [s 'x']; end; u = upper(s); p = strfind(u, 'XXXX');
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT string10k %.9f %.9f %d,%d,%d\n', median(tc), median(tw), ...
       length(u), p(1), numel(p));

tc = zeros(1, 3); tw = zeros(1, 3);
for r = 1:3
  c0 = cputime(); t0 = tic();
  w = sort(v);
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT sort1000000 %.9f %.9f %.17g,%.17g,%d\n', median(tc), ...
       median(tw), w(1), w(end), issorted(w));

tc = zeros(1, 3); tw = zeros(1, 3);
for r = 1:3
  c0 = cputime(); t0 = tic();
  B = sortrows(A);
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT sortrows100000x3 %.9f %.9f %.17g,%.17g,%d\n', median(tc), ...
       median(tw), B(1, 1), B(end, 1), issorted(B(:, 1)));

tc = zeros(1, 9); tw = zeros(1, 9);
for r = 1:9
  c0 = cputime(); t0 = tic();
  c = cell(1, 2000); for i = 1:2000; c{i} = i; end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT cell_build2000 %.9f %.9f %d,%d,%d\n', median(tc), ...
       median(tw), numel(c), c{1}, c{2000});

tc = zeros(1, 9); tw = zeros(1, 9);
for r = 1:9
  c0 = cputime(); t0 = tic();
  s = 0; for i = 1:2000; s = s + c{i}; end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT cell_read2000 %.9f %.9f %d\n', median(tc), median(tw), s);

tc = zeros(1, 3); tw = zeros(1, 3);
for r = 1:3
  c0 = cputime(); t0 = tic();
  s = 0; for i = 1:1000000; s = s + la(i); end;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT loop_indexed1000000 %.9f %.9f %d\n', median(tc), median(tw), s);

tc = zeros(1, 3); tw = zeros(1, 3);
for r = 1:3
  c0 = cputime(); t0 = tic();
  C = MA * MB;
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT matmul1000 %.9f %.9f %.7g,%.7g\n', median(tc), median(tw), C(1,1), trace(C));

tc = zeros(1, 3); tw = zeros(1, 3);
for r = 1:3
  c0 = cputime(); t0 = tic();
  y = fft(fx);
  tc(r) = cputime() - c0; tw(r) = toc(t0);
end
printf('RESULT fft1048576 %.9f %.9f %.7g,%.7g\n', median(tc), median(tw), abs(y(2)), abs(y(1001)));
