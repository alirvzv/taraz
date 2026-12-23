p = [1 -6 11 -6];
r = sort(real(roots(p)));
for k = 1:length(r)
    fprintf('%.10g\n', r(k));
end
C = [0 0 6; 1 0 -11; 0 1 6];
e = sort(real(eig(C)));
for k = 1:length(e)
    fprintf('%.10g\n', e(k));
end
