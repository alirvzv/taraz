A = [1 1 0; 0 0 2; 0 0 -1];
E = expm(A);
for i = 1:3
    for j = 1:3
        fprintf('%.10g\n', E(i,j));
    end
end
