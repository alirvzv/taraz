A = [1 0 1; -1 -2 0; 0 1 -1];
s = svd(A);
for k = 1:length(s)
    fprintf('%.10g\n', s(k));
end
s2 = svd(magic(6));
for k = 1:length(s2)
    fprintf('%.10g\n', s2(k));
end
