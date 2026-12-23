A = magic(5);
B = A + A';
e = sort(eig(B), 'descend');
for k = 1:length(e)
    fprintf('%.10g\n', e(k));
end
