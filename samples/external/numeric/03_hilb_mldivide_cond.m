H = hilb(5);
b = H * ones(5,1);
x = H \ b;
for k = 1:length(x)
    fprintf('%.10g\n', x(k));
end
fprintf('%.10g\n', cond(H));
