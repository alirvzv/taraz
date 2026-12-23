A = [1 1; 1 2; 1 3; 1 4];
b = [1; 2; 2; 4];
x = A \ b;
for k = 1:length(x)
    fprintf('%.10g\n', x(k));
end
fprintf('%.10g\n', norm(A*x - b));
