A = pascal(3);
u = [3; 1; 4];
x = A \ u;
z = linsolve(A, u);
for k = 1:length(x)
    fprintf('%.10g\n', x(k));
end
for k = 1:length(z)
    fprintf('%.10g\n', z(k));
end
